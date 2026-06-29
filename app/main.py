#!/usr/bin/env python3
"""
GovPay-Zip: 정책자금 알리미
Streamlit 메인 라우터 — / 랜딩 + 네비게이션
"""
import streamlit as st

# CSS 주입 (페이지 설정 직후 반드시 실행)
with open("app/static/css/custom.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(
    page_title="정책자금 알리미 — 내 정부지원금 찾기",
    page_icon="🏛️",
    layout="wide",  # 반응형 카드는 wide 레이아웃이 효율적
)

# ─── 상수 ────────────────────────────────────────────────────────────────────

PAGES = {
    "landing": "app/main.py",
    "explore": "app/pages/explore.py",
    "result": "app/pages/result.py",
    "profile": "app/pages/profile.py",
    "share": "app/pages/shared_view.py",
    "privacy": "app/pages/privacy.py",
    "source": "app/pages/source.py",
}


def main():
    st.logo(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/8/82/Government_of_South_Korea_sign.svg/640px-Government_of_South_Korea_sign.svg.png",
        size="small",
    )

    # 세션 상태 초기화
    if "page" not in st.session_state:
        st.session_state.page = "landing"

    page = st.session_state.page

    # query_params 기반 라우팅도 처리
    if st.query_params.get("privacy"):
        st.switch_page(PAGES["privacy"])
        return
    if st.query_params.get("source"):
        st.switch_page(PAGES["source"])
        return
    if st.query_params.get("token"):
        st.switch_page(PAGES["share"])

    if page == "landing":
        show_landing()
    elif page == "explore":
        st.switch_page(PAGES["explore"])
    elif page == "result":
        st.switch_page(PAGES["result"])
    elif page == "profile":
        st.switch_page(PAGES["profile"])
    elif page == "share":
        st.switch_page(PAGES["share"])
    else:
        show_landing()


def show_landing():
    st.title("🏛️ 정책자금 알리미")
    st.markdown("**내 상황 입력하면 30초 안에 받을 수 있는 정부 지원금 전체가 뜹니다.**")

    st.info("""
    > 💡 보조금24, 복지로 등 정부 공공데이터를 기반으로 맞춤 혜택을 실행합니다.
    > 금액·마감·신청링크까지 한 번에 보여칩니다.
    > **35세·서울·1인가구·프리랜서** → 평균 7~17건 혜택 매칭
    """, icon="💡")

    st.subheader("어떻게 작동하나요?")
    c1, c2, c3 = st.columns(3)
    c1.markdown("1️⃣ 10초 프로필 입력\n(가계부보다 쉬움)")
    c2.markdown("2️⃣ 맞춤 혜택 7~17건 표시\n(금액·마감·링크 포함)")
    c3.markdown("3️⃣ 공유 + 마감 임박 알림\n(내 몫 찾아서 받기)")

    st.divider()

    c_left, c_right = st.columns([3, 1])
    if c_left.button("내 지원금 바로 찾기", type="primary", use_container_width=True):
        st.session_state.page = "explore"
        st.rerun()

    c_right.markdown("정부 공식 데이터만\n(CC0 공공데이터 기반)")

    st.divider()

    st.subheader("이미 추천받은 사람들의 평균 결과")
    st.markdown("""
    - **34세 서울 프리랜서**: 청년월세+국민취업+교통비+4대보험 = 연 최대 720만원
    - **72세 경기도 노인부부**: 기초연금(33만원/mo) + 노인돌봄 + 노인일자리 = 연 400만원+
    - **2인가족 대전 30대**: 첫만남이용권 200만원 + 부모급여 100만원/mo + 자녀장려금 70만원
    """)

    st.divider()
    st.caption("공공데이터 출처: 행정안전부 보조금24 / 한국사회보장정보원 중앙부처복지서비스 → CC0 라이선스")

    nav_bar = """
    <div style="display:flex; gap:12px; justify-content:center; margin-top:24px; font-size:14px; color:#555;">
        <a href="?privacy" target="_blank">🔒 개인정보처리방침</a>
        <a href="?source" target="_blank">📎 공공데이터 출처</a>
    </div>
    """
    st.markdown(nav_bar, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
