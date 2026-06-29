"""
Component: 공유 버튼 + URL 복사
"""
import streamlit as st
from app.utils.url_helper import encode_profile
from app.utils.session_helper import get_profile


def show_share_button() -> None:
    """공유 버튼. 프로필 해시를 URL로 인코딩."""
    prof = get_profile()
    if prof is None:
        st.caption("프로필이 저장되지 않았습니다. 먼저 혜택을 확인하세요.")
        return

    import json as _json
    profile_dict = {
        "age": prof.age,
        "region": prof.region,
        "household": prof.household,
        "job": prof.job,
        "income": prof.income,
    }

    token = encode_profile(profile_dict)
    share_url = f"{st.get_option('browser.serverAddress')}/share?token={token}"

    st.divider()
    st.subheader("🔗 혜택 공유하기")
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**내 혜택 모음**: `{share_url}`")
    with col2:
        if st.button("클립보드 복사", use_container_width=True):
            import subprocess
            subprocess.run(["clip", share_url], capture_output=True)
            st.toast("URL을 복사했습니다. 다른 분께 공유해 보세요.", icon="✅")

    st.caption("공유받은 사람은 별도 가입 없이 혜택 결과를 볼 수 있습니다.")
