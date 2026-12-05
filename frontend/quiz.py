import streamlit as st
from shared import services

def render():
    st.header('AI Quiz')
    if not st.session_state.material_text:
        st.info('Upload material first.'); return
    topic = st.text_input(
        'Focus topic (optional)',
        help='Leave empty to use the full document.'
    )
    count = st.selectbox(
        'Number of questions',
        [2, 3, 5, 10] if services.MODE == 'real' else [2]
    )
    if st.button('Generate quiz'):
        try:
            with st.spinner('Generating...'):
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
                        limit=5
                    )
                    if not hits:
                        raise ValueError('No relevant passages found.')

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
            st.session_state.quiz=quiz
            st.session_state.quiz_version+=1
            st.session_state.feedback=None
        except Exception as exc: st.error(str(exc))
    if not st.session_state.quiz: return
    answers={}
    for q in st.session_state.quiz:
        selected=st.radio(q['prompt'],list(range(len(q['options']))),format_func=lambda i, options=q['options']:options[i],index=None,key=f"quiz_{st.session_state.quiz_version}_{q['id']}")
        if selected is not None: answers[q['id']]=selected
    st.progress(len(answers)/len(st.session_state.quiz))
    if st.button('Submit quiz',disabled=len(answers)!=len(st.session_state.quiz)):
        try:
            st.session_state.feedback=services.evaluate_quiz(st.session_state.quiz,answers,st.session_state.level)
            st.success('Quiz submitted. Open Results.')
        except Exception as exc: st.error(str(exc))
