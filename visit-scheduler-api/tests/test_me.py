# Standard Library
import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, patch

# lib.firebase は import 時に秘密鍵を読み Firebase に接続するため、テストでは差し替える
fake_firebase = ModuleType("lib.firebase")
fake_firebase.get_db_client = MagicMock()
with patch.dict(sys.modules, {"lib.firebase": fake_firebase}):
    # First Party Library
    from router import user as user_router

# First Party Library
from schema.user import AppUserCreate

REQUEST = SimpleNamespace(state=SimpleNamespace(uid="uid-1"))
BODY = {"user_name": "a", "display_name": "b", "email": "a@example.com"}


class SignupTest(unittest.TestCase):
    def setUp(self):
        self.dao = MagicMock()
        patcher = patch.object(user_router, "app_user_dao", self.dao)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_role_in_request_is_ignored(self):
        self.dao.get_by_id.return_value = None
        body = AppUserCreate.model_validate({**BODY, "role": "dev"})
        response = user_router.create_app_user(REQUEST, body)
        self.assertEqual(response.status_code, 204)
        created = self.dao.create.call_args.args[0]
        self.assertEqual((created.id, created.role), ("uid-1", "user"))

    def test_existing_user_is_not_overwritten(self):
        self.dao.get_by_id.return_value = object()
        response = user_router.create_app_user(REQUEST, AppUserCreate(**BODY))
        self.assertEqual(response.status_code, 409)
        self.dao.create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
