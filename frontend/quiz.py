import streamlit as st
from shared import services

def render():
    st.header('AI Quiz')
    if not st.session_state.material_text:
        st.info('Upload material first.'); return
    if st.button('Generate quiz'):
        try:
            with st.spinner('Generating...'): quiz=services.generate_quiz(st.session_state.material_text,st.session_state.level,2)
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
