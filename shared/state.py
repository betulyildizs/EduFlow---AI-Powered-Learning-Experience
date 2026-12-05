import streamlit as st

def initialize():
    defaults={'level':'Beginner','material_text':'','filename':'','summary_text':'','quiz':[],'feedback':None,'quiz_version':0}
    defaults.update({
        'material_pdf': None,
        'retrieval_index': None,
        'retrieval_document_id': None
    })
    for key,value in defaults.items():
        if key not in st.session_state: st.session_state[key]=value

def reset_outputs():
    st.session_state.summary_text=''
    st.session_state.quiz=[]
    st.session_state.feedback=None
    st.session_state.quiz_version+=1
