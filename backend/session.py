"""Owner 1: per-session answer-key storage."""

from contextlib import contextmanager
from contextvars import ContextVar

_cli_keys = ContextVar("eduflow_cli_keys", default=None)

@contextmanager
def evaluation_session():
    token = _cli_keys.set({})
    try:
        yield
    finally:
        _cli_keys.reset(token)

def _store():
    keys = _cli_keys.get()
    if keys is not None:
        return keys
    import streamlit as st
    return st.session_state.setdefault('_real_answer_keys',{})
