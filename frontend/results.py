import streamlit as st

def render():
    st.header('Results & Feedback')
    result=st.session_state.feedback
    if result is None: st.info('Complete a quiz first.'); return
    st.metric('Score',f"{result['score']:.0f}%")
    st.write(f"Correct: {result['correct']} / {result['total']}")
    for item in result['details']:
        st.write(item['prompt'], 'Correct' if item['is_correct'] else 'Incorrect')
        st.write(item.get('feedback') or item['explanation'])
    st.write(result['recommendation'])
    st.write('Recommended level:',result['next_level'])
    if st.button('Apply recommended level and start again'):
        st.session_state.level=result['next_level']
        from shared.state import reset_outputs
        reset_outputs()
        st.rerun()
