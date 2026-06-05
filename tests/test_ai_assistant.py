from ai.assistant import ReadOnlyAssistant


def test_read_only_assistant_routes_snapshot_question():
    snapshot = {
        "savings": [{"amount": 1000000}],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [{"balance": 300000}],
        "cashflow": {"income": {"급여": 1000000}, "expense": {"생활비": 500000}},
        "simulation": {"years": 1},
    }
    assistant = ReadOnlyAssistant()
    answer = assistant.answer(snapshot, "내 순자산이 얼마야?", current_year=2030)
    assert answer.intent == "snapshot_summary"
    assert answer.tool_name == "snapshot_summary"
    assert "현재 순자산은 ₩700,000입니다." in answer.response


def test_read_only_assistant_adds_policy_suffix_for_advice():
    snapshot = {
        "savings": [{"amount": 100000}],
        "real_estate": [],
        "investments": [],
        "pension": [],
        "loans": [{"type": "마이너스통장", "balance": 80, "credit_limit": 100}],
        "cashflow": {"income": {"급여": 100}, "expense": {"생활비": 95}},
        "simulation": {"years": 1},
    }
    assistant = ReadOnlyAssistant()
    answer = assistant.answer(snapshot, "어디부터 줄이고 우선해야 해?", current_year=2030)
    assert answer.intent == "advisory_summary"
    assert "검토 포인트" in answer.response
