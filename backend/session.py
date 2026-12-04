"""Owner 1: per-session answer-key storage."""

def _store():
    import streamlit as st
    return st.session_state.setdefault('_real_answer_keys',{})
