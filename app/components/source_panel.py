"""
Component: 출처 투명성 패널 (✓ 펼치기)
"""
import streamlit as st


def show_source_panel() -> None:
    """모든 혜택 카드 하단에 출처 패널 렌더링."""
    with st.expander("📎 공공데이터 출처 확인", expanded=False):
        st.markdown("""
        모든 혜택은 다음 행정안전부 공공데이터를 기반으로 합니다.

        - **행정안전부 공공서비스 정보 (보조금24)**: https://www.data.go.kr/data/15113968/openapi.do
        - **한국사회보장정보원 중앙부처복지서비스**: https://www.data.go.kr/data/15090532/openapi.do
        - **라이선스**: CC0 (공공누리 제0유형)

        금액·마감·대상은 대상자 선정 심사 과정에서 달라질 수 있습니다.
        반드시 공식 홈페이지 또는 담당 기관에 최종 확인하세요.
        """)
