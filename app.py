
import streamlit as st
from shared.state import initialize
from frontend import dashboard, upload, summary, quiz, results
from shared.services import MODE

st.set_page_config(
    page_title="EduFlow | AI Learning Studio",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize()

pages = {
    "Dashboard": dashboard,
    "Upload": upload,
    "Summary": summary,
    "Quiz": quiz,
    "Results": results,
}

labels = {
    "Dashboard": "Overview",
    "Upload": "Course material",
    "Summary": "Study summary",
    "Quiz": "Practice quiz",
    "Results": "Results & feedback",
}

with st.sidebar:
    st.markdown(
        """
        <div class="ef-brand">
            <div class="ef-brand-icon">
                <svg viewBox="0 0 48 48" width="30" height="30"
                     fill="none">
                    <path d="M8 13Q16 9 24 17Q32 9 40 13V34
                             Q32 30 24 38Q16 30 8 34Z M24 17V38"
                          stroke="#FFFBF4" stroke-width="2.2"
                          stroke-linejoin="round"/>
                    <path d="M37 3V11M33 7H41"
                          stroke="#DCC49B" stroke-width="1.8"
                          stroke-linecap="round"/>
                </svg>
            </div>
            <div>
                <div class="ef-brand-name">EduFlow.</div>
                <div class="ef-brand-tag">AI LEARNING STUDIO</div>
            </div>
        </div>
        <div class="ef-nav-label">WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        list(pages),
        format_func=lambda value: labels[value],
        key="eduflow_navigation",
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="ef-sidebar-divider"></div>
        """,
        unsafe_allow_html=True,
    )

    if MODE == "real":
        st.markdown(
            """
            <div class="ef-mode-card">
                <div class="ef-mode-title">
                    <span class="ef-live-dot"></span>
                    Live AI mode
                </div>
                <div class="ef-mode-caption">
                    Powered by Gemini
                </div>
                <div class="ef-mode-caption">
                    Personalized learning
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning("Mock mode - sample data only")

pages[page].render()
