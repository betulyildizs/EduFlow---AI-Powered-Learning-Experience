import streamlit as st

def render():
    st.title('EduFlow | Personalized AI Tutor')
    st.info('Development mode: all generated content is mock data, not actual PDF analysis.')
    st.write('Upload course material, study a summary, take a quiz and review feedback.')
    st.write('Current level:',st.session_state.level)
