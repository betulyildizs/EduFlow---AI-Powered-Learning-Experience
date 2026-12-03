import streamlit as st
from shared import services

def render():
    st.header('AI Summary')
    if not st.session_state.material_text:
        st.info('Upload material first.'); return
    if st.button('Generate summary'):
        try:
            with st.spinner('Generating...'): st.session_state.summary_text=services.generate_summary(st.session_state.material_text,st.session_state.level)
        except Exception as exc: st.error(str(exc))
    if st.session_state.summary_text: st.write(st.session_state.summary_text)
