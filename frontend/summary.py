import streamlit as st
from shared import services
from frontend.ui import apply_theme, render_context_bar, render_page_header


def render():
    apply_theme()
    render_page_header('02 / Study notes', 'Understand the essentials.', 'Explore a personalized summary tailored to your learning level.')
    render_context_bar()

    if not st.session_state.material_text:
        st.info('No course material loaded yet. Please go to **Upload** in the left sidebar first.')
        return

    with st.container(border=True):
        st.write(
            f"Generate a structured study summary for **{st.session_state.filename}** "
            f"tailored to **{st.session_state.level}** level."
        )
        btn_label = 'Regenerate Summary' if st.session_state.summary_text else 'Generate Summary'
        if st.button(btn_label, type='primary', key='summary_generate_btn'):
            try:
                with st.spinner(f'Generating {st.session_state.level} summary...'):
                    st.session_state.summary_text = services.generate_summary(
                        st.session_state.material_text,
                        st.session_state.level,
                    )
            except Exception as exc:
                st.error(str(exc))

    if st.session_state.summary_text:
        st.divider()
        with st.container(border=True):
            st.markdown(st.session_state.summary_text)
        st.info('**Next Step:** Ready to test your knowledge? Select **Quiz** in the left sidebar.')
