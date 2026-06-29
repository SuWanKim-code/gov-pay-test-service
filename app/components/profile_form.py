"""
Component: 프로필 입력 폼 (10초 프로필 작성기)
"""
import streamlit as st
from datetime import date
from app.utils.session_helper import set_profile, get_profile
from app.engine.matcher import Profile, normalize_region, normalize_household, normalize_job


def calc_age(birth_year: int) -> int:
    """생년 → 만 나이 근사."""
    today = date.today()
    # 한국 만 나이 기준: 생일이 지나야 +1
    return today.year - birth_year


REGIONS = [
    "서울", "부산", "대구", "인천", "광주", "대전", "울산",
    "세종", "경기도", "강원도", "충청북도", "충청남도",
    "전라북도", "전라남도", "경상북도", "경상남도", "제주", "전국",
]
HOUSEHOLDS = ["1인가구", "부부+자녀", "한부모", "다문화", "노인부부"]
JOBS = ["직장인", "프리랜서", "소상공인", "학생",
        "구직자", "전업주부", "연금수급자", "특수고용", "무직"]


def show_profile_form() -> None:
    st.title("1️⃣ 10초 프로필 작성기")
    st.caption("정부 지원금 맞춤 추천의 시작. 5가지만 알려주세요.")

    with st.form("profile_form", clear_on_submit=False):
        st.subheader("기본 정보")

        birth_year = st.number_input(
            "생년",
            min_value=1920,
            max_value=2025,
            value=1992,
            help="만 나이가 자동 계산됩니다. (생일 미입력 시 연중 기준으로 계산)",
        )
        age = calc_age(birth_year)

        col1, col2 = st.columns(2)
        with col1:
            region = st.selectbox(
                "거주 지역",
                REGIONS,
            )
        with col2:
            household = st.selectbox(
                "가구형태",
                HOUSEHOLDS,
            )

        st.divider()

        income_input = st.text_input(
            "월 소득 (만원, 선택)",
            placeholder="예: 280",
            help="모를 경우 비워두세요. 중위소득 기준 혜택만 최대치로 추천합니다.",
        )
        income = None
        if income_input.strip():
            try:
                income = float(income_input.strip())
            except ValueError:
                st.warning("숫자로 입력해 주세요.")

        job = st.selectbox(
            "직업 / 고용형태",
            JOBS,
        )

        submitted = st.form_submit_button("🔍 내 지원금 찾기 →", type="primary", use_container_width=True)

        if submitted:
            profile = Profile(
                age=age,
                region=normalize_region(region),
                household=normalize_household(household),
                income=income,
                job=normalize_job(job),
            )
            set_profile(profile)
            # 페이지로 전환 (결과 표시)
            from app.pages.explore import show_explore
            show_explore()


def show_age_badge(birth_year: int) -> str:
    """나이 배시용 텍스트."""
    age = calc_age(birth_year)
    return f"만 {age}세"
