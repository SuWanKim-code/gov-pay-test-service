"""
Component: 혜택 카드 렌더러
- 매칭 결과 리스트를 카드 형태로 표시
- 마감 임박 뱃지, 금액 우선 정렬, 출처 펼치기
"""
import streamlit as st
from app.engine.matcher import Benefit


def show_benefit_cards(results: list[Benefit], viewer_name: str = "본인") -> None:
    """
    혜택 카드 리스트 렌더.
    viewer_name: "본인" (본인) 또는 공유 뷰어 이름
    """
    if not results:
        st.info("👆 조건에 매칭되는 혜택이 없습니다.\n\n기준이나 지역을 다르게 해보세요.")
        return

    # 필터링 (만료 제외 옵션)
    active = [b for b in results if not b.is_expired]
    expired = [b for b in results if b.is_expired]

    st.header(f"📋 {viewer_name}님의 혜택")
    st.caption(f"총 {len(active) + len(expired)}건 중 현재 신청 가능한 {len(active)}건")

    if active:
        st.divider()
        for i, b in enumerate(active, 1):
            with st.expander(
                f"{i}. {b.name}  |  {b.agency}",
                expanded=False,
            ):
                _render_detail(b)

    if expired:
        st.divider()
        st.warning(f"🔴 이미 마감된 혜택 {len(expired)}건은 대상에서 제외했습니다.")
        with st.expander("만료된 혜택 목록 (참고용)", expanded=False):
            for b in expired:
                st.markdown(f"**{b.name}** — {b.amount}")
                st.caption(f"마감: {b.deadline}")


def _render_detail(b: Benefit) -> None:
    """개별 혜택 상세 카드 렌더."""
    st.markdown(f"### {b.name}")
    st.caption(f"소관기관: {b.agency} | 유형: {b.support_type}")

    col_a, col_b = st.columns(2)
    with col_a:
        st.info(f"**지원내용**: {b.amount}")
    with col_b:
        if b.deadline_note:
            if b.is_urgent:
                st.error(f"**마감**: {b.deadline_note}")
            else:
                st.write(f"**마감**: {b.deadline_note}")
        else:
            st.caption("상시 신청 가능")

    if b.income_criteria:
        st.caption(f"대상조건: {b.income_criteria}")

    if b.apply_url:
        st.link_button("공식 사이트에서 신청하기 →", b.apply_url)
    elif b.contact:
        st.code(f"문의처: {b.contact}")

    st.markdown("---")
    st.caption(f"출처: {b.source} | 키워드: {', '.join(b.keywords)}")
