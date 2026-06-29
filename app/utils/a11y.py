"""
A11Y 체크 도구 브라우저 검사 연동 헬퍼 (자동 검사용은 아님)
"""
import streamlit as st

# A11Y static CSS 적용
CSS_PATH = "app/static/css/custom.css"
CSS_CONTENT = """
/* GovPay-Zip A11Y + 반응형 CSS — see custom.css */

:root {
  --gvz-blue: #003478;
  --gvz-blue-light: #004aad;
  --gvz-red: #dc3545;
  --gvz-green: #28a745;
  --gvz-bg: #fafaf8;
  --gvz-surface: #ffffff;
  --gvz-text: #1f2937;
  --gvz-text-muted: #555555;
  --gvz-border: #e5e5e5;
  --font: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
  --radius: 10px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: var(--font);
  font-size: 15px;
  line-height: 1.6;
  color: var(--gvz-text);
  background: var(--gvz-bg);
  -webkit-font-smoothing: antialiased;
  word-break: keep-all;
}

/* 모바일 베이스 */
@media (max-width: 374px) {
  body { font-size: 14px; }
  .stApp { padding: 0 0 2rem; }
  button, .stButton > button {
    min-height: 44px !important;
    padding: 0.65rem 1.2rem !important;
    font-size: 15px !important;
    border-radius: var(--radius) !important;
  }
  .stTextInput > div > div > input,
  .stSelectbox > label + div > div > select {
    font-size: 14px !important;
    min-height: 44px !important;
    padding: 0.5rem 0.75rem !important;
    border-radius: 8px !important;
  }
  .streamlit-expanderDetails { font-size: 14px !important; }
  .stExpander { margin-bottom: 0.5rem !important; }
}

/* 데스크탑 */
@media (min-width: 768px) {
  body { font-size: 16px; }
  .stApp { padding: 2rem; }
  .stExpander { margin-bottom: 0.75rem !important; }
  .stButton > button { font-size: 16px !important; padding: 0.75rem 1.5rem !important; }
  .streamlit-expanderDetails { font-size: 15px !important; }
}

/* 큰 화면 */
@media (min-width: 1440px) {
  .stApp { max-width: 1200px; margin: 0 auto; }
}

/* A11Y 포커스 */
button:focus-visible,
.stTextInput input:focus-visible,
.stSelectbox select:focus-visible,
a:focus-visible {
  outline: 3px solid var(--gvz-blue-light) !important;
  outline-offset: 2px !important;
}

/* 뱃지 */
span.w-font-weight-bold {
  font-weight: 700;
}
span.st-js-jcZ4i:has(.st-emoji-cache) {
  font-weight: 700;
}

/* 호버 */
.stButton > button:hover { opacity: 0.95; }
.stLink > a:hover { color: var(--gvz-blue) !important; }

/* 링크 접근성 */
a[role="link"]:not(.stLink a):not(.stButton):not(.stDecorativeLink) {
  text-decoration: underline;
  text-underline-offset: 3px;
}
"""

def inject_css() -> None:
    """페이지 상단에 커스텀 CSS 주입. main.py 최상단 또는 st.set_page_config 뒤에 호출."""
    st.markdown(f"<style>{CSS_CONTENT}</style>", unsafe_allow_html=True)


def inject_aria_labels(form_keys: dict[str, str]) -> None:
    """
    대화형 Streamlit 요소에 aria-label을 JS로 삽입.
    form_keys: {st_element_key: aria_label_text}
    주의: Streamlit의 실제 DOM 구조 변경 시 업데이트가 필요할 수 있음.
          MVP에서는 st.button/st.text_input에 직접 속성 부여하는 것이 더 안전.
    """
    # MVP에서는 streamlit이 자동으로 대부분 처리하므로 생략
    pass


def add_skip_link(page_title: str = "정책자금 알리미") -> None:
    """스크린리더를 위한 skip navigation 링크 삽입."""
    st.markdown(f"""
    <a href="#main-content" style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;">
      본문 바로가기
    </a>
    <a id="main-content" style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;"></a>
    """, unsafe_allow_html=True)
