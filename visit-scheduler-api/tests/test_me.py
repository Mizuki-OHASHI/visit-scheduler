# Standard Library
import sys
import unittest
from datetime import datetime
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, patch

# Third Party Library
from pydantic import ValidationError

# lib.firebase は import 時に秘密鍵を読み Firebase に接続するため、テストでは差し替える
fake_firebase = ModuleType("lib.firebase")
fake_firebase.get_db_client = MagicMock()
with patch.dict(sys.modules, {"lib.firebase": fake_firebase}):
    # First Party Library
    from router import user as user_router

# First Party Library
from schema.user import AppUser, AppUserCreate, AppUserUpdate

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


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.dao = MagicMock()
        patcher = patch.object(user_router, "app_user_dao", self.dao)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.actor = AppUser(
            id="uid-1", created_at=datetime(2026, 1, 1), role="user", **BODY
        )
        self.request = SimpleNamespace(state=SimpleNamespace(actor=self.actor))

    def test_only_display_name_is_updated(self):
        body = AppUserUpdate.model_validate(
            {"display_name": " 新しい名前　", "role": "dev", "email": "x@example.com"}
        )
        result = user_router.update_app_user(self.request, body)
        self.dao.update.assert_called_once_with(result, ["display_name"])
        self.assertEqual(
            result.model_dump(),
            {**self.actor.model_dump(), "display_name": "新しい名前"},
        )
        self.assertEqual(self.actor.display_name, "b")

    def test_invalid_display_name(self):
        for name in ["", "  　", "あ" * 31]:
            with self.assertRaises(ValidationError, msg=repr(name)):
                AppUserUpdate(display_name=name)
            with self.assertRaises(ValidationError, msg=repr(name)):
                AppUserCreate(**{**BODY, "display_name": name})
        self.assertEqual(len(AppUserUpdate(display_name="あ" * 30).display_name), 30)

    def test_saved_user_with_long_name_is_readable(self):
        data = {**self.actor.model_dump(), "display_name": "あ" * 50}
        self.assertEqual(AppUser.model_validate(data).display_name, "あ" * 50)


if __name__ == "__main__":
    unittest.main()
