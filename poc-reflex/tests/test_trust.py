"""F0 신뢰도 토대 — 필드 단위 출처/확신도 파생 + _meta 헬퍼 + 마이그레이션."""

from poc_reflex import trust


# ─── field_status: 누락(MISSING) ───
def test_required_field_empty_is_missing():
    """필수 필드가 빈 값이면 '누락'."""
    row = {"maturity_date": "", "_meta": {}}
    assert trust.field_status("loans", row, "maturity_date", today="2026-06-05") == "누락"


def test_stale_overrides_source_when_value_present():
    """값이 있고 updated_at이 임계(부동산 30일)를 넘으면 source 무관하게 '오래됨'."""
    row = {
        "market_value": 500_000_000,
        "_meta": {"market_value": {"source": "확인됨", "updated_at": "2026-04-20"}},
    }
    # 2026-04-20 → 2026-06-05 = 46일 > 30
    assert trust.field_status("real_estate", row, "market_value", today="2026-06-05") == "오래됨"


def test_fresh_value_returns_stored_source():
    """임계 안의 신선한 값은 저장된 source를 그대로 반환."""
    row = {
        "amount": 1_000,
        "_meta": {"amount": {"source": "미확인", "updated_at": "2026-06-01"}},
    }
    # savings 임계 90일, 4일 경과 → 신선
    assert trust.field_status("savings", row, "amount", today="2026-06-05") == "미확인"


def test_non_required_empty_has_no_status():
    """비필수 필드가 비어 있으면 뱃지 없음(빈 문자열)."""
    row = {"note": "", "_meta": {}}
    assert trust.field_status("savings", row, "note", today="2026-06-05") == ""


# ─── _meta 헬퍼: stamp / get (meta_helper) ───
def test_stamp_field_meta_sets_source_and_date():
    """stamp_field_meta는 _meta[field]에 source/updated_at을 기록하고 값은 불변."""
    row = {"amount": 1_000}
    trust.stamp_field_meta(row, "amount", source="확인됨", updated_at="2026-06-05")
    assert row["_meta"]["amount"] == {"source": "확인됨", "updated_at": "2026-06-05"}
    assert row["amount"] == 1_000  # 산술 값 불변


def test_get_field_meta_defaults_when_absent():
    """_meta가 없으면 get_field_meta는 빈 dict 반환(예외 없음)."""
    assert trust.get_field_meta({"amount": 1}, "amount") == {}


# ─── normalize_meta: 로드 시 멱등 백필(마이그레이션) ───
def test_normalize_seeds_unconfirmed_for_valued_fields_only():
    """_meta 없는 행: 값 있는 필드만 '미확인' 시드, 빈 필드는 미시드(누락 유지)."""
    rows = [{"amount": 1_000, "maturity_date": "", "note": ""}]
    out = trust.normalize_meta(rows, seed_date="2026-06-05")
    assert out[0]["_meta"]["amount"] == {"source": "미확인", "updated_at": "2026-06-05"}
    assert "maturity_date" not in out[0]["_meta"]
    assert "note" not in out[0]["_meta"]
    # 빈 필수 필드는 여전히 파생 '누락'
    assert trust.field_status("savings", out[0], "maturity_date", today="2026-06-05") == "누락"


def test_normalize_is_idempotent_preserving_existing_meta():
    """이미 _meta가 있는 필드는 건드리지 않는다(멱등)."""
    rows = [{"amount": 1_000, "_meta": {"amount": {"source": "확인됨", "updated_at": "2026-01-01"}}}]
    out = trust.normalize_meta(rows, seed_date="2026-06-05")
    assert out[0]["_meta"]["amount"] == {"source": "확인됨", "updated_at": "2026-01-01"}


# ─── #1: 숫자 필수 필드의 0은 '빈 값'(누락) ───
def test_required_numeric_zero_is_missing():
    """필수 숫자 필드의 기본값 0은 '아직 입력 안 됨'이므로 누락."""
    row = {"amount": 0, "_meta": {}}
    assert trust.field_status("savings", row, "amount", today="2026-06-05") == "누락"


def test_normalize_skips_zero_but_keeps_false():
    """normalize: 0은 빈 값이라 미시드(→누락 유지), 그러나 bool False는 실제 값이라 시드."""
    rows = [{"balance": 0, "is_owner_resident": False}]
    out = trust.normalize_meta(rows, seed_date="2026-06-05")
    assert "balance" not in out[0]["_meta"]
    assert trust.field_status("loans", out[0], "balance", today="2026-06-05") == "누락"
    assert out[0]["_meta"]["is_owner_resident"]["source"] == "미확인"


# ─── #3: 경계/방어 가드 ───
def test_exactly_threshold_age_is_not_stale():
    """정확히 임계일(부동산 30일) 경과는 아직 오래됨 아님(> 비교)."""
    row = {"market_value": 1, "_meta": {"market_value": {"source": "확인됨", "updated_at": "2026-05-06"}}}
    # 2026-05-06 → 2026-06-05 = 정확히 30일
    assert trust.field_status("real_estate", row, "market_value", today="2026-06-05") == "확인됨"


def test_malformed_updated_at_falls_back_to_source():
    """깨진 날짜 문자열은 크래시 없이 저장 source로 폴백."""
    row = {"amount": 1, "_meta": {"amount": {"source": "확인됨", "updated_at": "oops"}}}
    assert trust.field_status("savings", row, "amount", today="2026-06-05") == "확인됨"
