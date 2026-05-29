"""MongoDB 백엔드 접근 레이어.

리포 루트의 `db.py`(Streamlit 앱과 공유하는 MongoDB 매퍼)를 Reflex 패키지에서
import 할 수 있게 해주는 얇은 shim.

`db.py`는 리포 루트(이 패키지의 3단계 상위)에 단일 모듈로 존재한다.
uv 워크스페이스가 venv는 공유하지만 리포 루트를 sys.path에 올려주지는 않으므로,
여기서 한 번만 경로를 보강한 뒤 get_data / save_data / get_history 를 재노출한다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import db as _db  # noqa: E402  (리포 루트 db.py)

get_data = _db.get_data
save_data = _db.save_data
get_history = _db.get_history
current_user_id = _db.current_user_id

__all__ = ["get_data", "save_data", "get_history", "current_user_id"]
