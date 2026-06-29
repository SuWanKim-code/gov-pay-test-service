"""
Page: /share — URL 해시 뷰어 (비회원)
공유받은 프로필로 혜택 결과를 표시.
"""
import streamlit as st
from app.utils.url_helper import decode_profile
from app.engine.matcher import run_matching_engine, Benefit
from app.engine.matcher import _enrich_results
from app.components.benefit_cards import show_benefit_cards
from app.components.source_panel import show_source_panel
from app.engine.matcher import Profile


def show_shared_view() -> None:
    # Streamlit 공유 URL: /share/{token} — query_param으로 처리
    token = st.query_params.get("token") or st.query_params.get("")

    if not token:
        st.error("공유 링크가 잘못되었습니다.")
        st.caption("정확한 공유 URL을 복사하여 다시 접속해 주세요.")
        return

    profile_data = decode_profile(token)

    if profile_data is None:
        st.error("공유 링크가 만료되었거나 잘못된 형식입니다.")
        return

    age = profile_data.get("age")
    if age is None:
        st.error("프로필 데이터가 올바르지 않습니다.")
        return
    try:
        age = int(age)
    except (ValueError, TypeError):
        st.error("나이 정보가 올바르지 않습니다.")
        return

    prof = Profile(
        age=age,
        region=profile_data.get("region", "전국"),
        household=profile_data.get("household", "1인가구"),
        income=profile_data.get("income"),
        job=profile_data.get("job", "무직"),
    )

    st.title("📦 공유받은 정부 혜택")
    st.caption(f"프로필: 만 {age}세 | {prof.region} | {prof.household} | {prof.job}")

    try:
        raw_results: list[Benefit] = run_matching_engine(prof)
        results = _enrich_results(raw_results)
    except Exception as e:
        st.error(f"혜택 조회 중 오류가 발생했습니다: {e}")
        return

    if not results:
        st.info("조건에 매칭되는 혜택이 없습니다.")
        return

    show_benefit_cards(results, viewer_name="공유자")
    show_source_panel()

    st.divider()
    st.caption("⚠️ 본 결과는 공공데이터 기준 자동 매칭 참고용입니다.")


if __name__ == "__main__":
    show_shared_view()
