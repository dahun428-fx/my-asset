"""F0 신뢰도 토대 — 필드 단위 출처/확신도.

행 dict에 사이드카 ``_meta`` 맵으로 필드별 ``source``/``updated_at`` 를 저장하고,
``누락``/``오래됨`` 은 읽기 시 파생한다. 기존 ``row[field]`` 산술은 건드리지 않는다.

상세 설계: ``docs/screen-planning-v1-spec.md`` §3, ``tasks/f0-trust-foundation-plan.md``.
"""

from __future__ import annotations

from datetime import date

# ─── source 어휘 (저장값) ───
CONFIRMED = "확인됨"
UNCONFIRMED = "미확인"
ESTIMATED = "추정"
IMPORTED = "가져옴"
# ─── 파생 상태 ───
MISSING = "누락"
STALE = "오래됨"

# 누락 판정용 필수 필드 (도메인별)
REQUIRED_FIELDS: dict[str, list[str]] = {
    "savings": ["amount", "maturity_date"],
    "real_estate": ["market_value", "acquired_date"],
    "investments": ["current_price", "quantity"],
    "pension": ["balance"],
    "loans": ["balance", "interest_rate", "maturity_date"],
    "goals": ["target_amount", "target_date"],
}

# 오래됨 임계 (일): 가격성 30 / 잔액성 90
STALE_THRESHOLD_DAYS: dict[str, int] = {
    "real_estate": 30,
    "investments": 30,
    "savings": 90,
    "pension": 90,
    "loans": 90,
    "goals": 90,
}


def _is_empty(value) -> bool:
    """빈 값 판정: 빈 문자열·None·숫자 0. bool(True/False)은 실제 값으로 본다.

    숫자 필드의 기본값이 0이므로(_DEFAULT_ROWS), 0은 '아직 입력 안 됨'으로 취급해
    필수 숫자 필드의 누락을 감지한다. 상환 완료 잔액(0) 등은 삭제 전제(스펙 결정 a).
    """
    if isinstance(value, bool):
        return False
    return value in ("", None) or value == 0


def _days_between(start: str, end: str) -> int | None:
    """``YYYY-MM-DD`` 두 날짜의 일수 차이. 파싱 불가 시 None."""
    try:
        return (date.fromisoformat(end) - date.fromisoformat(start)).days
    except (ValueError, TypeError):
        return None


def get_field_meta(row: dict, field: str) -> dict:
    """행의 ``_meta[field]`` 를 반환. 없으면 빈 dict (예외 없음)."""
    return row.get("_meta", {}).get(field, {})


def stamp_field_meta(row: dict, field: str, source: str, updated_at: str) -> None:
    """``_meta[field]`` 에 source/updated_at 을 기록한다. ``row[field]`` 값은 건드리지 않는다."""
    meta = row.setdefault("_meta", {})
    meta[field] = {"source": source, "updated_at": updated_at}


def normalize_meta(rows: list[dict], seed_date: str) -> list[dict]:
    """기존 데이터에 ``_meta`` 를 멱등 백필한다(마이그레이션).

    ``_meta`` 가 없는 필드 중 값이 있는 것만 ``미확인`` 으로 시드한다.
    빈 필드는 시드하지 않아 ``field_status`` 의 파생 ``누락`` 판정을 유지한다.
    이미 ``_meta`` 가 있는 필드는 건드리지 않는다.
    """
    for row in rows:
        meta = row.setdefault("_meta", {})
        for field, value in row.items():
            if field == "_meta" or field in meta or _is_empty(value):
                continue
            meta[field] = {"source": UNCONFIRMED, "updated_at": seed_date}
    return rows


def field_status(domain: str, row: dict, field: str, today: str) -> str:
    """필드의 표시용 신뢰도 상태를 파생한다.

    우선순위: 누락(값없음+필수) > 오래됨(값있음+임계초과) > 저장 source.
    """
    value = row.get(field, "")
    required = field in REQUIRED_FIELDS.get(domain, [])
    if _is_empty(value):
        return MISSING if required else ""

    meta = get_field_meta(row, field)
    updated_at = meta.get("updated_at", "")
    threshold = STALE_THRESHOLD_DAYS.get(domain)
    age = _days_between(updated_at, today)
    if threshold is not None and age is not None and age > threshold:
        return STALE
    return meta.get("source", "")
