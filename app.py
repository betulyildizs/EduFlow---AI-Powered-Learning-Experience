import streamlit as st
from shared.state import initialize
from frontend import dashboard, upload, summary, quiz, results
st.set_page_config(page_title='EduFlow',layout='wide')
initialize()
from shared.services import MODE
if MODE == 'mock': st.sidebar.warning('MOCK MODE — no real LLM')
else: st.sidebar.info('REAL LLM MODE')
pages={'Dashboard':dashboard,'Upload':upload,'Summary':summary,'Quiz':quiz,'Results':results}
page=st.sidebar.radio('Navigation',list(pages))
pages[page].render()
