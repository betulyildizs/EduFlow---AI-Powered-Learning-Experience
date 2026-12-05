
import streamlit as st
from html import escape
from shared.services import MODE
from frontend.ui import (
    apply_theme,
    render_context_bar,
    render_page_header,
)


def render():
    apply_theme()

    render_page_header(
        "EduFlow / AI Learning Studio",
        "Learning, reimagined.",
        "Your personal space to understand, practice and grow.",
    )

    render_context_bar()

    st.markdown(
        """
        <div class="eduflow-banner">
            <div>
                <div class="eduflow-eyebrow">
                    Personalized AI tutor
                </div>
                <h2>Make knowledge yours.</h2>
                <p>
                    Transform your course PDFs into personalized
                    study notes, adaptive quizzes and targeted
                    feedback. Learn smarter, at your own pace.
                </p>
            </div>
            <div class="eduflow-hero-art">
                <svg viewBox="0 0 100 100" fill="none"
                     xmlns="http://www.w3.org/2000/svg">
                    <path d="M15 28 Q33 20 50 34
                             Q67 20 85 28 V73
                             Q67 64 50 79 Q33 64 15 73 Z"
                          fill="#FFFBF4"
                          stroke="#005B57"
                          stroke-width="2.5"
                          stroke-linejoin="round"/>
                    <path d="M50 34V79"
                          stroke="#005B57"
                          stroke-width="2.5"/>
                    <path d="M25 39L40 43 M25 49L40 53
                             M60 43L75 39 M60 53L75 49"
                          stroke="#B38D54"
                          stroke-width="2"
                          stroke-linecap="round"/>
                    <path d="M79 5V19 M72 12H86"
                          stroke="#B38D54"
                          stroke-width="2.5"
                          stroke-linecap="round"/>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if MODE == "mock":
        st.info(
            "Development mode: generated content uses fixed "
            "sample data rather than live PDF analysis."
        )


    if not st.session_state.material_text:
        target = "Upload"
        action = "Upload course material"
    elif not st.session_state.summary_text:
        target = "Summary"
        action = "Generate study summary"
    elif st.session_state.feedback is None:
        target = "Quiz"
        action = "Continue to practice"
    else:
        target = "Results"
        action = "Review your results"

    def open_next_page():
        st.session_state.eduflow_navigation = target

    st.button(
        action,
        type="primary",
        key="dashboard_next_step",
        on_click=open_next_page,
    )

    st.subheader("Your learning space")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Student level", st.session_state.level)

    with c2:
        st.metric(
            "Course material",
            "Ready" if st.session_state.material_text else "Pending",
        )

    with c3:
        st.metric(
            "Study summary",
            "Ready" if st.session_state.summary_text else "Pending",
        )

    with c4:
        if st.session_state.feedback is not None:
            status = f"{st.session_state.feedback['score']:.0f}%"
        elif st.session_state.quiz:
            status = f"{len(st.session_state.quiz)} questions"
        else:
            status = "Pending"

        st.metric("Quiz status", status)

    st.divider()
    st.subheader("Your learning journey")

    steps = [
        ("01", "Upload", "Choose your level and upload course material."),
        ("02", "Understand", "Explore personalized AI study notes."),
        ("03", "Practice", "Test your knowledge with adaptive quizzes."),
        ("04", "Improve", "Review feedback and discover your next level."),
    ]

    for col, (num, title, desc) in zip(st.columns(4), steps):
        with col:
            st.markdown(
                f"""
                <div class="eduflow-step-card">
                    <div class="eduflow-step-num">{num}</div>
                    <div class="eduflow-step-title">{title}</div>
                    <p class="eduflow-step-desc">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    with st.container(border=True):
        st.subheader("Continue your journey")

        if not st.session_state.material_text:
            st.write(
                "Start by uploading a course PDF. "
                "Select Upload in the sidebar."
            )

        elif not st.session_state.summary_text and not st.session_state.quiz:
            st.write(
                "Your course material is ready. "
                "Select Summary or Quiz to begin."
            )

        elif st.session_state.feedback is None:
            st.write(
                "Ready to put your knowledge into practice? "
                "Continue to Quiz."
            )

        else:
            st.write(
                "Your feedback is ready. Open Results "
                "to review your performance and next level."
            )
