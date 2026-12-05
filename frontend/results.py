import streamlit as st
from shared.state import reset_outputs
from frontend.ui import apply_theme, render_context_bar, render_page_header, render_score_ring


def _resolve_option_text(item: dict, quiz_lookup: dict, index_key: str, option_key: str) -> str | None:
    if item.get(option_key) is not None:
        return str(item[option_key])
    idx = item.get(index_key)
    q = quiz_lookup.get(item.get('id'))
    if isinstance(idx, int) and q and 0 <= idx < len(q.get('options', [])):
        return str(q['options'][idx])
    return None


def render():
    apply_theme()
    render_page_header('04 / Results and feedback', 'Every answer is a step forward.', 'Review your performance and discover your recommended next level.')
    render_context_bar()

    result = st.session_state.feedback
    if result is None:
        st.info('No quiz results available yet. Complete and submit a quiz on the **Quiz** page first.')
        return

    quiz_lookup = {q['id']: q for q in st.session_state.quiz if isinstance(q, dict) and 'id' in q}

    c1, c2 = st.columns([1, 1.5])

    with c1:
        render_score_ring(
            result['score'],
            result['correct'],
            result['total'],
        )

    with c2:
        st.metric(
            'Correct Answers',
            f"{result['correct']} / {result['total']}",
        )
        st.metric(
            'Recommended Next Level',
            result['next_level'],
        )

    st.info(f"**Tutor Recommendation:** {result['recommendation']}")

    st.divider()
    st.subheader('Question-by-Question Review')

    for idx, item in enumerate(result['details'], start=1):
        is_correct = bool(item.get('is_correct'))
        badge = '✅ Correct' if is_correct else '❌ Incorrect'
        topic_label = f" · `{item['topic']}`" if item.get('topic') else ''

        with st.container(border=True):
            st.markdown(f"**Question {idx} — {badge}**{topic_label}")
            st.write(item.get('prompt', ''))

            selected_text = _resolve_option_text(item, quiz_lookup, 'selected_index', 'selected_option')
            correct_text = _resolve_option_text(item, quiz_lookup, 'correct_index', 'correct_option')

            if selected_text is not None:
                st.write(f"- **Your Answer:** {selected_text}")
            if not is_correct and correct_text is not None:
                st.write(f"- **Correct Answer:** {correct_text}")

            feedback_text = item.get('feedback') or item.get('explanation', '')
            if feedback_text:
                if is_correct:
                    st.success(feedback_text)
                else:
                    st.warning(feedback_text)

    st.divider()
    with st.container(border=True):
        st.subheader('Adaptive Next Step')
        st.write(
            f"Based on your score of **{result['score']:.0f}%**, your recommended level is "
            f"**{result['next_level']}**."
        )
        def start_new_cycle():
            st.session_state.level = result['next_level']
            reset_outputs()
            st.session_state.eduflow_navigation = 'Quiz'

        st.button(
            f"Apply Recommended Level ({result['next_level']}) & Start New Cycle",
            type='primary',
            key='results_apply_level_btn',
            on_click=start_new_cycle,
        )
