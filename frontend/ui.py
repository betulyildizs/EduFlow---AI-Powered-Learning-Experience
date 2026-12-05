"""Frontend-only visual styling and layout helpers for EduFlow."""

from html import escape
import streamlit as st
from shared.services import MODE


def apply_theme() -> None:
    """Apply clean, accessible academic styling without hiding native Streamlit controls."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1080px;
        }
        .eduflow-banner {
            padding: 1.25rem 1.5rem;
            border-radius: 12px;
            border: 1px solid rgba(128, 128, 128, 0.25);
            background: linear-gradient(135deg, rgba(37, 99, 235, 0.08), rgba(16, 185, 129, 0.06));
            margin-bottom: 1.25rem;
        }
        .eduflow-banner h1 {
            margin: 0 0 0.35rem 0;
            font-size: 1.85rem;
            font-weight: 700;
        }
        .eduflow-banner p {
            margin: 0;
            opacity: 0.88;
            font-size: 1rem;
        }
        .eduflow-pill {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            border: 1px solid rgba(128, 128, 128, 0.3);
            margin-right: 0.4rem;
        }
        .eduflow-step-card {
            padding: 1rem;
            border-radius: 10px;
            border: 1px solid rgba(128, 128, 128, 0.22);
            height: 100%;
        }
        .eduflow-step-num {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            opacity: 0.7;
            margin-bottom: 0.25rem;
        }
        .eduflow-step-title {
            font-size: 1.02rem;
            font-weight: 600;
            margin-bottom: 0.35rem;
        }
        .eduflow-step-desc {
            font-size: 0.88rem;
            opacity: 0.85;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_context_bar() -> None:
    """Display current mode, proficiency level, and loaded document status."""
    mode_label = "Mock Mode (Sample Data)" if MODE == "mock" else "Real LLM Mode"
    doc_label = st.session_state.filename if st.session_state.filename else "No PDF loaded"
    st.markdown(
        f"""
        <div style="margin-bottom: 1rem;">
            <span class="eduflow-pill">Mode: {mode_label}</span>
            <span class="eduflow-pill">Level: {st.session_state.level}</span>
            <span class="eduflow-pill">Document: {escape(doc_label)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
