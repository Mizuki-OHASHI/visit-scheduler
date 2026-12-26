# Standard Library
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from unittest.mock import MagicMock, patch

# First Party Library
from dao.optimize_config import OptimizeConfigDao, clear_optimize_config_cache
from dao.schedule import ScheduleMasterDao, clear_schedule_master_cache
from dao.user import VisitUserDao, clear_visit_user_cache
from router import visit_user as visit_user_router
from schema.common import Common
from schema.user import VisitUser


def new_members(count: int):
    return [
        VisitUser(
            id=f"id-{time.perf_counter_ns()}-{i}",
            name=f"メンバー{i}",
            last_visit=date(2026, 1, 1),
            entry_cohort=11,
            gender="female",
            driver_level="unable",
            responsible_tasks=[],
            app_user_id=None,
            created_at=datetime(2026, 1, 1),
        )
        for i in range(count)
    ]


class SlowVisitUserDao:
    """読み込みと書き込みに時間がかかる DAO"""

    def __init__(self):
        self.saved = []

    def get_all(self):
        time.sleep(0.02)
        return list(self.saved)

    def create_many(self, visit_users):
        time.sleep(0.05)
        self.saved.extend(visit_users)

    def update(self, visit_user):
        raise AssertionError("更新は発生しないはず")


class MemberSyncTest(unittest.TestCase):
    def sync(self, dao, times=1):
        common_dao = MagicMock()
        common_dao.get_common.return_value = Common(task_list=[])
        with (
            patch.object(visit_user_router, "visit_user_dao", dao),
            patch.object(visit_user_router, "common_dao", common_dao),
            patch.object(
                visit_user_router,
                "get_member_from_spreadsheet",
                side_effect=lambda _: new_members(3),
            ),
            ThreadPoolExecutor(times) as pool,
        ):
            futures = [
                pool.submit(visit_user_router.sync_member_from_spreadsheet, "sheet")
                for _ in range(times)
            ]
            return [f.result() for f in futures]

    def test_simultaneous_sync_does_not_duplicate(self):
        dao = SlowVisitUserDao()
        results = self.sync(dao, times=3)
        self.assertEqual(len(dao.saved), 3)
        self.assertEqual(sorted(r.added for r in results), [0, 0, 3])

    def test_sync_stops_when_members_cannot_be_read(self):
        clear_visit_user_cache()
        db = MagicMock()
        collection = db.collection.return_value
        collection.count.return_value.get.return_value = [[MagicMock(value=3)]]
        collection.list_documents.side_effect = ConnectionError("firestore")
        with self.assertRaises(ConnectionError):
            self.sync(VisitUserDao(db))
        collection.document.assert_not_called()


class ReadFailureTest(unittest.TestCase):
    def test_get_all_does_not_hide_errors(self):
        """読み込みの失敗を「0 件」として返さない"""
        for dao_class, clear_cache in [
            (VisitUserDao, clear_visit_user_cache),
            (ScheduleMasterDao, clear_schedule_master_cache),
            (OptimizeConfigDao, clear_optimize_config_cache),
        ]:
            clear_cache()
            db = MagicMock()
            collection = db.collection.return_value
            collection.count.return_value.get.return_value = [[MagicMock(value=3)]]
            collection.list_documents.side_effect = ConnectionError("firestore")
            with self.assertRaises(ConnectionError, msg=dao_class.__name__):
                dao_class(db).get_all()


if __name__ == "__main__":
    unittest.main()
