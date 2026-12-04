import streamlit as st

def render():
    st.title('EduFlow | Personalized AI Tutor')
    from shared.services import MODE
    if MODE == 'mock': st.info('Development mode: all generated content is mock data, not actual PDF analysis.')
    st.write('Upload course material, study a summary, take a quiz and review feedback.')
    st.write('Current level:',st.session_state.level)
