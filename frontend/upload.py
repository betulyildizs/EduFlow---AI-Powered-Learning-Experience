import streamlit as st
from shared import services
from shared.state import reset_outputs
from frontend.ui import apply_theme, render_context_bar, render_page_header

LEVEL_DESCRIPTIONS = {
    'Beginner': 'Focuses on core definitions, foundational intuition, and direct factual recall.',
    'Intermediate': 'Emphasizes conceptual connections, mechanisms, and applied understanding.',
    'Advanced': 'Covers technical nuances, trade-offs, assumptions, and analytical evaluation.',
}


def _on_level_change() -> None:
    new_level = st.session_state.upload_level_select
    if new_level != st.session_state.level:
        had_outputs = bool(
            st.session_state.summary_text
            or st.session_state.quiz
            or st.session_state.feedback is not None
        )
        st.session_state.level = new_level
        reset_outputs()
        st.session_state.upload_level_notice = (new_level, had_outputs)


def render():
    apply_theme()
    render_page_header('01 / Course material', 'Start your learning journey.', 'Choose your proficiency level and upload a readable course PDF.')
    render_context_bar()

    levels = ['Beginner', 'Intermediate', 'Advanced']
    with st.container(border=True):
        st.subheader('1. Select Proficiency Level')
        level = st.selectbox(
            'Student Level',
            levels,
            index=levels.index(st.session_state.level),
            key='upload_level_select',
            on_change=_on_level_change,
        )
        st.caption(LEVEL_DESCRIPTIONS[level])
        notice_level = st.session_state.pop('upload_level_notice', None)
        if notice_level:
            updated_level, had_outputs = notice_level
            message = f'Level updated to **{updated_level}**.'
            if had_outputs:
                message += ' Previous summary, quiz and feedback have been cleared.'
            st.info(message)

    with st.container(border=True):
        st.subheader('2. Upload PDF Document')
        file = st.file_uploader(
            'Choose a readable PDF file',
            type=['pdf'],
            key='upload_pdf_widget',
            help='Empty, encrypted, or image-only scanned PDFs will be rejected.',
        )
        if st.button('Process Material', type='primary', disabled=file is None, key='upload_process_btn'):
            try:
                raw_bytes = file.getvalue()
                with st.spinner('Extracting and validating PDF text...'):
                    text = services.extract_text(raw_bytes)
                st.session_state.material_text = text
                st.session_state.material_pdf = raw_bytes
                st.session_state.retrieval_index = None
                st.session_state.retrieval_document_id = None
                st.session_state.filename = file.name
                reset_outputs()
                label = 'Material loaded (mock mode).' if services.MODE == 'mock' else 'Material processed successfully.'
                st.success(f"{label} Extracted {len(text):,} characters from **{file.name}**.")
            except Exception as exc:
                st.error(str(exc))

    if st.session_state.material_text:
        st.divider()
        st.subheader('Active Material')
        st.write(f"**Filename:** `{st.session_state.filename}` ({len(st.session_state.material_text):,} characters)")
        with st.expander('Preview Extracted Text'):
            preview = st.session_state.material_text[:2000]
            if len(st.session_state.material_text) > 2000:
                preview += '\n\n... [truncated for preview]'
            st.text(preview)
        st.info('**Next Step:** Open **Summary** or **Quiz** from the left sidebar.')
