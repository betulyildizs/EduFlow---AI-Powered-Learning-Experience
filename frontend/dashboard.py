import streamlit as st
from shared.services import MODE
from frontend.ui import apply_theme, render_context_bar


def render():
    apply_theme()
    st.markdown(
        """
        <div class="eduflow-banner">
            <h1>EduFlow — Personalized AI Tutor</h1>
            <p>Turn your course PDFs into level-adapted study summaries, grounded quizzes, and targeted feedback.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_context_bar()

    if MODE == 'mock':
        st.info(
            'Development Mode (`EDUFLOW_MODE=mock`): Generated summaries, questions, and feedback '
            'use fixed sample data rather than live PDF analysis.'
        )

    st.subheader('Current Session Status')
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric('Student Level', st.session_state.level)
    with col2:
        st.metric('Course Material', st.session_state.filename or 'Not uploaded')
    with col3:
        st.metric('Study Summary', 'Ready' if st.session_state.summary_text else 'Pending')
    with col4:
        if st.session_state.feedback is not None:
            quiz_status = f"{st.session_state.feedback['score']:.0f}%"
        elif st.session_state.quiz:
            quiz_status = f"{len(st.session_state.quiz)} Qs Ready"
        else:
            quiz_status = 'Pending'
        st.metric('Quiz Status', quiz_status)

    st.divider()
    st.subheader('How EduFlow Works')
    steps = [
        ('Step 1', 'Upload Material', 'Select your proficiency level and upload a readable PDF lecture document.'),
        ('Step 2', 'AI Summary', 'Generate a structured Markdown summary tailored to your current level.'),
        ('Step 3', 'Adaptive Quiz', 'Practice with full-document or topic-focused multiple-choice questions.'),
        ('Step 4', 'Feedback & Leveling', 'Review question explanations, weak topics, and your recommended next level.'),
    ]
    cols = st.columns(4)
    for col, (num, title, desc) in zip(cols, steps):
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
    if not st.session_state.material_text:
        st.info('**Next Step:** Select **Upload** in the left sidebar to load your course PDF.')
    elif not st.session_state.summary_text and not st.session_state.quiz:
        st.success('**Next Step:** Your material is ready. Select **Summary** or **Quiz** in the left sidebar.')
    elif st.session_state.feedback is None:
        st.success('**Next Step:** Select **Quiz** in the left sidebar to test your understanding.')
    else:
        st.success('**Next Step:** Select **Results** in the left sidebar to review your feedback and level recommendation.')
