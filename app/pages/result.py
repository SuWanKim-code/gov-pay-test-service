"""
Page: /result — 혜택 결과 화면
프로필 제출 후 호출됨.
"""
import streamlit as st
from datetime import datetime, date
from app.components.benefit_cards import show_benefit_cards
from app.components.share_button import show_share_button
from app.components.source_panel import show_source_panel
from app.engine.matcher import run_matching_engine, Benefit, check_deadline
from app.utils.session_helper import get_profile, get_results, set_results


def show_result() -> None:
    """결과 페이지 메인."""
    profile = get_profile()
    if profile is None:
        st.switch_page("app/pages/explore.py")
        return

    st.title("🏛️ 정책자금 알리미 — 결과")
    st.caption(f"프로필: 만 {profile.age}세 | {profile.region} | {profile.household} | {profile.job}")

    # 매칭 실행
    try:
        raw_results: list[Benefit] = run_matching_engine(profile)
    except Exception as e:
        st.error(f"매칭 중 오류가 발생했습니다: {e}")
        st.caption("잠시 후 다시 시도해 주세요.")
        return

    results = _enrich_results(raw_results)
    set_results(results)

    if not results:
        st.info("👆 조건에 매칭되는 혜택이 없습니다.\n\n기준이나 지역을 다르게 해보세요.")
        return

    show_benefit_cards(results, viewer_name="본인")
    show_share_button()
    show_source_panel()

    st.divider()
    st.caption("⚠️ 본 결과는 공공데이터 기준 자동 매칭 참고용입니다. 실제 자격·금액은 심사 과정에서 달라질 수 있습니다.")


def _enrich_results(raw_results: list[Benefit]) -> list[Benefit]:
    """만료/긴급 상태 계산 후 능동 객체로 반환."""
    active = []
    expired = []
    for b in raw_results:
        is_expired, is_urgent, deadline_note = check_deadline(b.deadline, b.deadline_type)
        b.is_expired = is_expired
        b.is_urgent = is_urgent
        b.deadline_note = deadline_note
        if is_expired:
            expired.append(b)
        else:
            active.append(b)

    # 정렬: 금액 높으면 ↑, 긴급하면 ↑
    def sort_key(b: Benefit) -> tuple:
        try:
            import re
            first_num = int(re.search(r'(\d+)', str(b.amount)).group(1))
        except:
            first_num = 0
        return (-first_num, -b.is_urgent)

    active.sort(key=sort_key)

    return active + expired
