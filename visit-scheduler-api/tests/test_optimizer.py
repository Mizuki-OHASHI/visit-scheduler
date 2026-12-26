# Standard Library
import unittest
from datetime import date, datetime

# First Party Library
from lib.optimizer.main import run_visit_schedule_optimizer
from schema.optimize_config import OptimizeConfig, OptimizeConfigByCandidate
from schema.schedule import ScheduleMaster, ScheduleWithConfig
from schema.user import VisitUser, VisitUserSchedule

CHOUSEISAN_ID = "0" * 32
CANDIDATE = date(2026, 11, 7)


def optimize(members, gender_consideration, member_count=4):
    """members: (名前, 性別, 入会期) のリスト。全員が候補日に ◯ と回答したものとする"""
    visit_users = [
        VisitUser(
            id=name,
            name=name,
            last_visit=date(2026, 10, 1),
            entry_cohort=cohort,
            gender=gender,
            driver_level="advanced",
            responsible_tasks=[],
            app_user_id=None,
            created_at=datetime(2026, 1, 1),
        )
        for name, gender, cohort in members
    ]
    schedule = ScheduleWithConfig(
        schedule_master=ScheduleMaster(
            chouseisan_id=CHOUSEISAN_ID,
            title="テスト",
            candidates=[CANDIDATE],
            merge_with=[],
        ),
        optimize_config=OptimizeConfig(
            chouseisan_id=CHOUSEISAN_ID,
            entry_cohort_constraint=[],
            driver_level_constraint=3,
            basic_member_count_constraint=member_count,
            gender_consideration=gender_consideration,
            candidate_constraints=[
                OptimizeConfigByCandidate(
                    candidate=CANDIDATE,
                    group="A",
                    tasks=[],
                    irregular_member_count_constraint=None,
                )
            ],
        ),
        optimized_schedule=None,
    )
    answers = {
        user.name: [VisitUserSchedule(candidate=CANDIDATE, status="preferred")]
        for user in visit_users
    }
    result = run_visit_schedule_optimizer(schedule, visit_users, answers)
    if result.optimized_schedule is None:
        return None
    return set(result.optimized_schedule.schedule[0].member)


MEN = [(f"m{i}", "male", 9) for i in range(3)]


class GenderConsiderationTest(unittest.TestCase):
    def test_off(self):
        self.assertIn("w10", optimize(MEN + [("w10", "female", 10)], []))

    def test_member_is_not_alone(self):
        """10 期の女性が 1 人だけ、という組み合わせは選ばれない"""
        self.assertNotIn("w10", optimize(MEN + [("w10", "female", 10)], [10]))

    def test_other_cohort_counts_as_companion(self):
        members = MEN[:2] + [("w10", "female", 10), ("w9", "female", 9)]
        self.assertEqual(optimize(members, [10]), {"m0", "m1", "w10", "w9"})

    def test_cohort_out_of_scope_may_be_alone(self):
        self.assertIn("w9", optimize(MEN + [("w9", "female", 9)], [10]))

    def test_applies_to_men(self):
        women = [(f"w{i}", "female", 9) for i in range(3)]
        self.assertNotIn("m10", optimize(women + [("m10", "male", 10)], [10]))


if __name__ == "__main__":
    unittest.main()
