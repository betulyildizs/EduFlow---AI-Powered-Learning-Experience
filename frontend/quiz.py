import streamlit as st
from shared import services
from frontend.ui import apply_theme, render_context_bar, render_page_header


def render():
    apply_theme()
    render_page_header('03 / Practice', 'Put your knowledge to the test.', 'Practice with full-document or topic-focused AI questions.')
    render_context_bar()

    if not st.session_state.material_text:
        st.info('No course material loaded yet. Please go to **Upload** in the left sidebar first.')
        return

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            topic = st.text_input(
                'Focus topic (optional)',
                placeholder='e.g., Backpropagation, Normalization, Memory Management...',
                help='Leave empty to generate questions across the full document.',
                key='quiz_focus_topic_input',
            )
        with col2:
            count = st.selectbox(
                'Number of questions',
                [2, 3, 5, 10] if services.MODE == 'real' else [2],
                key='quiz_count_select',
            )

        btn_label = 'Generate New Quiz' if st.session_state.quiz else 'Generate Quiz'
        if st.button(btn_label, type='primary', key='quiz_generate_btn'):
            try:
                with st.spinner('Preparing personalized quiz...'):
                    material = st.session_state.material_text
                    if topic.strip() and services.MODE == 'real':
                        from backend.document import DocumentIndex
                        if st.session_state.retrieval_index is None:
                            index = DocumentIndex()
                            document_id = index.index_pdf(
                                st.session_state.material_pdf
                            )
                            st.session_state.retrieval_index = index
                            st.session_state.retrieval_document_id = document_id

                        hits = st.session_state.retrieval_index.search(
                            st.session_state.retrieval_document_id,
                            topic.strip(),
                            limit=5,
                        )
                        # Reject topics with insufficient semantic relevance.
                        relevance_threshold = 0.30

                        if not hits or max(
                            float(hit["score"]) for hit in hits
                        ) < relevance_threshold:
                            raise ValueError(
                                "Topic not found in your material. "
                                "Please enter a related topic or leave "
                                "the field empty for a full-document quiz."
                            )

                        hits = [
                            hit for hit in hits
                            if float(hit["score"]) >= relevance_threshold
                        ]

                        material = "\n\n".join(
                            hit["text"] for hit in hits
                        )
                        pages = sorted({hit["page"] for hit in hits})
                        st.info(
                            'Retrieved PDF pages: ' +
                            ', '.join(map(str, pages))
                        )

                    quiz = services.generate_quiz(
                        material, st.session_state.level, count
                    )
                st.session_state.quiz = quiz
                st.session_state.quiz_version += 1
                st.session_state.feedback = None
            except Exception as exc:
                st.error(str(exc))

    if not st.session_state.quiz:
        return

    st.divider()
    st.subheader(f"Questions ({len(st.session_state.quiz)})")
    answers = {}
    for idx, q in enumerate(st.session_state.quiz, start=1):
        with st.container(border=True):
            topic_badge = f" · `{q['topic']}`" if q.get('topic') else ''
            st.markdown(f"**Question {idx}**{topic_badge}")
            st.write(q['prompt'])
            selected = st.radio(
                f"Options for Question {idx}",
                list(range(len(q['options']))),
                format_func=lambda i, options=q['options']: options[i],
                index=None,
                key=f"quiz_{st.session_state.quiz_version}_{q['id']}",
                label_visibility='collapsed',
            )
            if selected is not None:
                answers[q['id']] = selected

    answered = len(answers)
    total = len(st.session_state.quiz)
    st.progress(answered / total, text=f"Completion: {answered} of {total} questions answered")

    if st.button(
        'Submit Quiz',
        type='primary',
        disabled=answered != total,
        key=f"quiz_submit_{st.session_state.quiz_version}",
    ):
        try:
            st.session_state.feedback = services.evaluate_quiz(
                st.session_state.quiz,
                answers,
                st.session_state.level,
            )
            st.success('Quiz submitted! Select **Results** in the left sidebar to view your score and feedback.')
        except Exception as exc:
            st.error(str(exc))
