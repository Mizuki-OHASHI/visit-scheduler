# Standard Library
import sys
from types import ModuleType
from unittest.mock import MagicMock

# First Party Library
# インポートパスの追加 (src/__init__.py を参照)
import src  # noqa: F401

# lib.firebase は import 時に秘密鍵を読み Firebase に接続するため、テストでは差し替える
fake_firebase = ModuleType("lib.firebase")
fake_firebase.get_db_client = MagicMock()  # type: ignore[attr-defined]
sys.modules["lib.firebase"] = fake_firebase
