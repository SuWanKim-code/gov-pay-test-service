"""
Utility: Streamlit session_state 관리
- gvz_ prefix 사용 (GovPayZip)
"""
import streamlit as st
from dataclasses import asdict
from app.engine.matcher import Profile


# ─── 세션 키 상수 ─────────────────────────────────────────────────────────────

SESSION_KEY_PROFILE = "gvz_profile"
SESSION_KEY_RESULTS = "gvz_results"
SESSION_KEY_PAGE = "gvz_page"


# ─── 프로필 ───────────────────────────────────────────────────────────────────

def set_profile(profile: Profile) -> None:
    """프로필을 세션에 저장 (session_state)."""
    st.session_state[SESSION_KEY_PROFILE] = asdict(profile)


def get_profile() -> Profile | None:
    """세션에서 프로필을 복원 반환. 없을 시 None."""
    raw = st.session_state.get(SESSION_KEY_PROFILE)
    if raw is None:
        return None
    return Profile(**raw)


def clear_profile() -> None:
    """세션 프로필 삭제."""
    st.session_state[SESSION_KEY_PROFILE] = None


# ─── 결과 ──────────────────────────────────────────────────────────────────────

def set_results(results: list[dict]) -> None:
    """매칭 결과를 세션에 저장."""
    st.session_state[SESSION_KEY_RESULTS] = results


def get_results() -> list[dict] | None:
    """세션에서 매칭 결과 반환. 없을 시 None."""
    return st.session_state.get(SESSION_KEY_RESULTS)


def clear_results() -> None:
    """세션 결과 삭제."""
    st.session_state[SESSION_KEY_RESULTS] = None


# ─── 페이지 상태 ──────────────────────────────────────────────────────────────

def set_page(page: str) -> None:
    """현재 페이지를 세션에 기록."""
    st.session_state[SESSION_KEY_PAGE] = page


def get_page() -> str:
    """현재 페이지 반환. 기본값 'landing'."""
    return st.session_state.get(SESSION_KEY_PAGE, "landing")
