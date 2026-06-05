"""My Asset — Reflex 풀 마이그레이션 메인 엔트리.

라우팅:
  /              자산현황 (dashboard)
  /savings       예적금
  /real-estate   부동산
  /investments   투자자산
  /pension       연금자산
  /loans         대출/부채
  /cashflow      월별현금흐름
  /simulation    자산시뮬레이션
  /goals         목표관리
  /history       연도별 이력
"""

from __future__ import annotations

import reflex as rx

from .components import page_layout
from .pages import (
    cashflow,
    dashboard,
    goals,
    history,
    investments,
    loans,
    pension,
    real_estate,
    savings,
    simulation,
)
from .state import State
from .styles import COLOR_CANVAS, COLOR_INK


def _wrap(content_fn, page_name: str, route: str):
    def page():
        # State.theme_mode 기반 dynamic theme appearance
        return rx.theme(
            page_layout(content_fn(), page_name, route),
            appearance=rx.cond(State.theme_mode == "dark", "dark", "light"),
            # editorial teal — Radix `jade`가 가장 가까움 (스타일 토큰 #0f766e와 정합)
            accent_color="jade",
            gray_color="sand",
            radius="medium",
            scaling="100%",
        )

    return page


app = rx.App(
    theme=rx.theme(
        appearance="light",
        accent_color="blue",
        gray_color="slate",
        radius="medium",
        scaling="100%",
    ),
    style={
        "font_family": '"SF Pro Text", "IBM Plex Sans KR", "Pretendard", system-ui, sans-serif',
        "color": COLOR_INK,
        "background_color": COLOR_CANVAS,
    },
)

_ON_LOAD = State.load_from_db

app.add_page(_wrap(dashboard.page, "자산현황", "/"), route="/", title="My Asset — 자산현황", on_load=_ON_LOAD)
app.add_page(_wrap(savings.page, "예적금", "/savings"), route="/savings", title="My Asset — 예적금", on_load=_ON_LOAD)
app.add_page(_wrap(real_estate.page, "부동산", "/real-estate"), route="/real-estate", title="My Asset — 부동산", on_load=_ON_LOAD)
app.add_page(_wrap(investments.page, "투자자산", "/investments"), route="/investments", title="My Asset — 투자자산", on_load=_ON_LOAD)
app.add_page(_wrap(pension.page, "연금자산", "/pension"), route="/pension", title="My Asset — 연금자산", on_load=_ON_LOAD)
app.add_page(_wrap(loans.page, "대출/부채", "/loans"), route="/loans", title="My Asset — 대출/부채", on_load=_ON_LOAD)
app.add_page(_wrap(cashflow.page, "월별현금흐름", "/cashflow"), route="/cashflow", title="My Asset — 현금흐름", on_load=_ON_LOAD)
app.add_page(_wrap(simulation.page, "자산시뮬레이션", "/simulation"), route="/simulation", title="My Asset — 시뮬레이션", on_load=_ON_LOAD)
app.add_page(_wrap(goals.page, "목표관리", "/goals"), route="/goals", title="My Asset — 목표", on_load=_ON_LOAD)
app.add_page(_wrap(history.page, "연도별 이력", "/history"), route="/history", title="My Asset — 이력", on_load=_ON_LOAD)
