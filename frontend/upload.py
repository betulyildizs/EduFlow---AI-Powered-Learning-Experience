import streamlit as st
from shared import services
from shared.state import reset_outputs

def render():
    st.header('Upload material')
    level=st.selectbox('Student level',['Beginner','Intermediate','Advanced'],index=['Beginner','Intermediate','Advanced'].index(st.session_state.level))
    if level != st.session_state.level:
        st.session_state.level=level
        reset_outputs()
    file=st.file_uploader('Course material (PDF)',type=['pdf'])
    if st.button('Process material',disabled=file is None):
        try:
            with st.spinner('Processing...'): text=services.extract_text(file.getvalue())
            st.session_state.material_text=text
            st.session_state.material_pdf=file.getvalue()
            st.session_state.retrieval_index=None
            st.session_state.retrieval_document_id=None
            st.session_state.filename=file.name
            reset_outputs()
            st.success('Material loaded (mock).' if services.MODE == 'mock' else 'Material loaded.')
        except Exception as exc: st.error(str(exc))
    if st.session_state.filename: st.write('Current material:',st.session_state.filename)
