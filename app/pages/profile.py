"""
Page: /profile — 내 프로필 저장/수정 + 재추천
"""
import streamlit as st
from app.utils.session_helper import get_profile, set_profile, clear_profile
from app.engine.matcher import Profile, normalize_region, normalize_job, normalize_household
from app.components.profile_form import REGIONS, HOUSEHOLDS, JOBS


def show_profile_page() -> None:
    st.title("👤 내 프로필")

    profile = get_profile()

    if profile is None:
        st.info("아직 프로필이 저장되지 않았습니다.\n홈 화면에서 프로필을 입력해 주세요.")
        if st.button("프로필 작성하러 가기 →", use_container_width=True):
            st.switch_page("app/pages/explore.py")
        return

    st.caption(f"현재 프로필: 만 {profile.age}세 | {profile.region} | {profile.household} | {profile.job or '선택 안 함'}")

    with st.form("edit_profile"):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("기본 정보")
            st.write(f"**만 나이**: {profile.age}세")
            region = st.selectbox(
                "거주 지역", REGIONS,
                index=REGIONS.index(profile.region) if profile.region in REGIONS else 0,
            )
        with col2:
            household = st.selectbox(
                "가구형태", HOUSEHOLDS,
                index=HOUSEHOLDS.index(profile.household) if profile.household in HOUSEHOLDS else 0,
            )

        job = st.selectbox(
            "직업 / 고용형태", JOBS,
            index=JOBS.index(profile.job) if profile.job in JOBS else 0,
        )

        submitted = st.form_submit_button("프로필 저장", type="primary")

        if submitted:
            updated = Profile(
                age=profile.age,
                region=normalize_region(region),
                household=normalize_household(household),
                income=profile.income,
                job=normalize_job(job),
            )
            set_profile(updated)
            st.success("프로필이 저장되었습니다.")
            st.rerun()

    st.divider()

    col_save, col_reset = st.columns(2)
    with col_save:
        if st.button("혜택 다시 찾기", use_container_width=True):
            st.switch_page("app/pages/explore.py")
    with col_reset:
        if st.button("프로필 초기화", type="secondary", use_container_width=True):
            clear_profile()
            st.info("프로필이 초기화되었습니다.")
            st.rerun()


if __name__ == "__main__":
    show_profile_page()
