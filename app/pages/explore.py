"""
Page: /explore — 프로필 작성기 (폼 전용)
"""
import streamlit as st
from app.components.profile_form import show_profile_form


def show_explore() -> None:
    """/explore 페이지 진입 시 호출."""
    show_profile_form()
