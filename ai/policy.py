"""Policy gate for read-only finance assistant responses."""

from __future__ import annotations


def apply_policy(intent: str, response: str) -> str:
    if intent == "advisory_summary":
        return (
            response
            + "\n\n참고: 이 답변은 내부 데이터 기준의 검토 포인트이며, 투자·대출·세무 판단을 확정적으로 대신하지 않습니다."
        )
    return response
