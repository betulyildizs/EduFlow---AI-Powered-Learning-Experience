
"""EduFlow - Warm Editorial frontend design system."""

from html import escape
import streamlit as st
from shared.services import MODE


def apply_theme():
    st.markdown("""
    <style>

    :root {
        --cream: #F6EFE3;
        --ivory: #FFFBF4;
        --cashmere: #E9DDCA;
        --sand: #C9B69D;
        --petrol: #005B57;
        --petrol-dark: #004743;
        --gold: #B38D54;
        --ink: #263B35;
        --muted: #756B5C;
        --line: #E4D8C6;
        --sage: #E1EBE2;
        --rose: #F4E2D8;
    }

    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: var(--cream);
        color: var(--ink);
        font-family: "Inter", "Segoe UI", sans-serif;
    }

    [data-testid="stHeader"] {
        background: var(--cream);
    }

    .block-container {
        max-width: 1320px;
        padding: 2.5rem 3rem 4rem;
    }

    h1, h2, h3, h4 {
        color: var(--ink) !important;
        font-weight: 700 !important;
        letter-spacing: -0.035em;
    }

    [data-testid="stMain"] h1 {
        font-size: 2.35rem !important;
        line-height: 1.15;
    }

    [data-testid="stMain"] h2 {
        font-size: 1.55rem !important;
    }

    [data-testid="stMain"] h3 {
        font-size: 1.15rem !important;
    }

    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] li {
        color: var(--ink);
        line-height: 1.65;
    }

    [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: var(--cashmere);
        border-right: 1px solid #DDCFBB;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2 {
        color: var(--petrol) !important;
        font-size: 1.8rem !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: var(--ink);
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 8px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] > label {
        padding: 12px 15px;
        border-radius: 12px;
        border: 1px solid transparent;
        transition: background .18s ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
        background: rgba(255,251,244,.65);
    }

    [data-testid="stSidebar"] label:has(input:checked) {
        background: var(--petrol) !important;
    }

    [data-testid="stSidebar"] label:has(input:checked) p,
    [data-testid="stSidebar"] label:has(input:checked) span {
        color: #FFFBF4 !important;
    }

    /* CARDS */

    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stVerticalBlock"][style*="border"] {
        background: var(--ivory);
        border: 1px solid var(--line) !important;
        border-radius: 22px !important;
        box-shadow: 0 5px 20px rgba(75,57,31,.035);
    }

    [data-testid="stMetric"] {
        background: var(--ivory);
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 20px;
        min-height: 120px;
        box-shadow: 0 4px 16px rgba(75,57,31,.035);
    }

    [data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-size: .85rem !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--petrol) !important;
        font-weight: 700;
        font-size: clamp(1.05rem, 1.8vw, 1.65rem) !important;
        letter-spacing: -.04em;
    }

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button {
        border: 1px solid var(--line);
        background: var(--ivory);
        color: var(--petrol);
        border-radius: 12px !important;
        min-height: 46px;
        padding: .65rem 1.25rem;
        font-weight: 600;
        transition: all .18s ease;
    }

    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: var(--petrol) !important;
        border: 1px solid var(--petrol) !important;
        color: white !important;
        box-shadow: 0 4px 10px rgba(0,91,87,.12);
    }

    .stButton > button[kind="primary"] p,
    .stButton > button[data-testid="stBaseButton-primary"] p {
        color: #FFFBF4 !important;
    }

    .stButton > button:not(:disabled):hover {
        border-color: var(--petrol);
        box-shadow: 0 5px 15px rgba(0,91,87,.12);
        transform: translateY(-1px);
    }

    .stButton > button[kind="primary"]:not(:disabled):hover {
        background: var(--petrol-dark) !important;
    }

    .stButton > button:disabled {
        opacity: .45;
        cursor: not-allowed;
        box-shadow: none;
    }

    button:focus-visible,
    input:focus-visible {
        outline: 2px solid var(--petrol);
        outline-offset: 3px;
    }

    /* INPUTS */

    [data-testid="stMain"] [data-baseweb="input"],
    [data-testid="stMain"] [data-baseweb="select"] > div,
    [data-testid="stMain"] [data-baseweb="textarea"] {
        background: #FFFDF8 !important;
        border-radius: 12px !important;
        border-color: var(--line) !important;
        color: var(--ink) !important;
    }

    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea {
        color: var(--ink) !important;
        caret-color: var(--petrol);
    }

    [data-testid="stMain"] input::placeholder,
    [data-testid="stMain"] textarea::placeholder {
        color: #817666 !important;
    }

    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="menu"] {
        background: var(--ivory) !important;
        color: var(--ink) !important;
    }

    [data-baseweb="popover"] [role="option"] {
        color: var(--ink) !important;
    }

    /* FILE UPLOADER */

    [data-testid="stFileUploaderDropzone"] {
        background: #F3EADC !important;
        color: var(--ink);
        border: 2px dashed #C9B69D;
        border-radius: 20px !important;
        padding: 2rem;
    }

    [data-testid="stFileUploaderDropzone"] button {
        border-radius: 10px;
        background: var(--ivory);
        color: var(--petrol);
        border-color: var(--sand);
    }

    /* QUIZ ANSWERS */

    [data-testid="stMain"] .stRadio [role="radiogroup"] {
        gap: 9px;
    }

    [data-testid="stMain"] .stRadio [role="radiogroup"] > label {
        background: #F8F2E8;
        border: 1px solid var(--line);
        border-radius: 13px;
        padding: 14px 16px;
        transition: background .15s ease;
    }

    [data-testid="stMain"] .stRadio label:has(input:checked) {
        background: var(--sage);
        border-color: var(--petrol);
    }

    [data-testid="stMain"] .stRadio label:hover {
        border-color: var(--petrol);
    }

    /* FEEDBACK & PROGRESS */

    [data-testid="stAlert"] {
        border-radius: 15px !important;
    }

    [data-testid="stAlert"] p {
        color: var(--ink) !important;
    }

    [data-testid="stAlertContainer"][kind="success"] {
        background: var(--sage);
    }

    [data-testid="stAlertContainer"][kind="warning"] {
        background: var(--rose);
    }

    [data-testid="stProgress"] [role="progressbar"] > div {
        background: var(--petrol) !important;
    }

    hr {
        border-color: var(--line) !important;
        margin: 1.5rem 0 !important;
    }

    /* SHARED PAGE HEADER */

    .eduflow-page-header {
        padding: 4px 0 18px;
    }

    .eduflow-eyebrow {
        color: #82683F;
        text-transform: uppercase;
        letter-spacing: .16em;
        font-size: .72rem;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .eduflow-page-header h1 {
        margin: 0 0 10px;
    }

    .eduflow-page-header p {
        color: var(--muted) !important;
        margin: 0;
        max-width: 680px;
        font-size: .96rem;
    }

    /* DASHBOARD HERO */

    .eduflow-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 28px;
        background: var(--ivory);
        border: 1px solid var(--line);
        border-radius: 26px;
        padding: 35px;
        margin: 5px 0 22px;
        box-shadow: 0 8px 25px rgba(75,57,31,.045);
    }

    .eduflow-banner h2 {
        color: var(--petrol) !important;
        font-size: clamp(1.55rem, 3vw, 2.25rem) !important;
        margin: 0 0 12px;
    }

    .eduflow-banner p {
        color: var(--muted) !important;
        font-size: .95rem;
        max-width: 560px;
        margin: 0;
    }

    .eduflow-hero-art {
        background: var(--cashmere);
        border-radius: 50%;
        width: 156px;
        height: 156px;
        flex: 0 0 156px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: inset 0 0 0 12px rgba(255,251,244,.35);
    }

    .eduflow-hero-art svg {
        width: 92px;
        height: 92px;
    }

    /* CONTEXT BAR */

    .eduflow-context {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 20px;
    }

    .eduflow-pill {
        display: inline-flex;
        align-items: center;
        padding: 7px 13px;
        background: #EDE3D3;
        border: 1px solid #DED0BC;
        border-radius: 999px;
        color: var(--ink);
        font-size: .78rem;
        font-weight: 600;
        max-width: 100%;
        overflow-wrap: anywhere;
    }

    .eduflow-pill-live {
        color: var(--petrol);
        background: var(--sage);
        border-color: #CBDECE;
    }

    .eduflow-mode-dot {
        height: 7px;
        width: 7px;
        margin-right: 7px;
        border-radius: 50%;
        background: currentColor;
    }

    /* LEARNING JOURNEY */

    .eduflow-step-card {
        background: var(--ivory);
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 23px 20px;
        min-height: 178px;
        box-shadow: 0 4px 14px rgba(75,57,31,.035);
    }

    .eduflow-step-num {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 37px;
        height: 37px;
        background: var(--cashmere);
        color: var(--petrol);
        font-size: .84rem;
        font-weight: 700;
        border-radius: 11px;
        margin-bottom: 15px;
    }

    .eduflow-step-title {
        color: var(--ink);
        font-size: 1.04rem;
        font-weight: 700;
        margin-bottom: 7px;
    }

    .eduflow-step-desc {
        color: var(--muted) !important;
        font-size: .84rem;
        line-height: 1.6;
    }

    /* SCORE RING */

    .eduflow-score-card {
        background: var(--ivory);
        border: 1px solid var(--line);
        border-radius: 23px;
        padding: 22px;
        text-align: center;
        min-height: 220px;
    }

    .eduflow-score-ring {
        width: 145px;
        height: 145px;
        margin: 0 auto 12px;
        padding: 10px;
        border-radius: 50%;
        background: conic-gradient(
            var(--petrol) var(--score),
            var(--cashmere) 0
        );
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .eduflow-score-inner {
        width: 100%;
        height: 100%;
        background: var(--ivory);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
    }

    .eduflow-score-value {
        color: var(--petrol);
        font-size: 2rem;
        font-weight: 750;
        letter-spacing: -.05em;
    }

    .eduflow-score-label {
        color: var(--muted);
        font-size: .72rem;
    }

    .eduflow-score-caption {
        color: var(--ink);
        font-weight: 600;
        font-size: .9rem;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1.5rem 1rem 3rem;
        }

        .eduflow-banner {
            padding: 24px;
            flex-direction: column;
            align-items: flex-start;
        }

        .eduflow-hero-art {
            display: none;
        }

        .eduflow-step-card {
            min-height: 130px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .stButton > button,
        .stRadio label {
            transition: none !important;
            transform: none !important;
        }
    }

    
    /* FINAL SIDEBAR AND LAYOUT REFINEMENTS */

    [data-testid="stSidebar"] {
        min-width: 240px;
        max-width: 270px;
    }

    [data-testid="stSidebarContent"] {
        padding-top: 1.4rem;
    }

    .ef-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 0 28px;
    }

    .ef-brand-icon {
        width: 45px;
        height: 45px;
        flex-shrink: 0;
        background: #005B57;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .ef-brand-name {
        font-size: 1.65rem;
        color: #005B57;
        font-weight: 800;
        letter-spacing: -.055em;
        line-height: 1.1;
    }

    .ef-brand-tag {
        font-size: .58rem;
        color: #756B5C;
        letter-spacing: .12em;
        margin-top: 5px;
    }

    .ef-nav-label {
        font-size: .68rem;
        color: #756B5C;
        font-weight: 700;
        letter-spacing: .14em;
        margin: 10px 0 8px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        width: 100%;
        gap: 7px;
        display: flex;
        flex-direction: column;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        display: flex !important;
        width: 100% !important;
        box-sizing: border-box;
        padding: 13px 16px !important;
        min-height: 45px;
        border-radius: 12px !important;
        margin: 0 !important;
        cursor: pointer;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #005B57 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p {
        font-size: .87rem;
        font-weight: 550;
        margin: 0;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
        color: #FFFBF4 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        opacity: 0;
        width: 0 !important;
        min-width: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:focus-within {
        outline: 2px solid #005B57;
        outline-offset: 2px;
    }

    .ef-sidebar-divider {
        border-top: 1px solid #D5C5AF;
        margin: 18px 0;
    }

    .ef-mode-card {
        background: #F6EFE3;
        border: 1px solid #DED0BC;
        border-radius: 15px;
        padding: 17px;
    }

    .ef-mode-title {
        color: #005B57;
        font-size: .88rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
    }

    .ef-live-dot {
        width: 8px;
        height: 8px;
        background: #005B57;
        border-radius: 50%;
        display: inline-block;
    }

    .ef-mode-caption {
        font-size: .75rem;
        color: #756B5C;
        line-height: 1.8;
    }

    .block-container {
        padding-top: 1.6rem !important;
        padding-bottom: 2rem !important;
    }

    .eduflow-page-header {
        padding-bottom: 4px;
    }

    .eduflow-page-header h1 {
        margin-bottom: 4px !important;
        padding-bottom: 0 !important;
    }

    .eduflow-page-header p {
        margin-bottom: 0 !important;
    }

    .eduflow-context {
        margin-bottom: 6px;
    }

    .eduflow-banner {
        padding: 24px 28px;
        margin: 0 0 4px;
    }

    .eduflow-banner h2 {
        padding-top: 0 !important;
        margin: 0 0 8px !important;
    }

    .eduflow-hero-art {
        width: 116px;
        height: 116px;
        flex: 0 0 116px;
    }

    .eduflow-hero-art svg {
        width: 76px;
        height: 76px;
    }

    [data-testid="stMetric"] {
        min-height: 100px;
        padding: 16px;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.25rem !important;
    }

    .eduflow-step-card {
        min-height: 145px;
        padding: 17px;
    }

    .eduflow-step-num {
        width: 32px;
        height: 32px;
        margin-bottom: 10px;
    }

    hr {
        margin: .7rem 0 !important;
    }

    @media (max-width: 768px) {
        [data-testid="stSidebar"] {
            max-width: none;
        }

        .block-container {
            padding: 1rem !important;
        }

        .eduflow-hero-art {
            display: none;
        }
    }


    /* EDUFLOW FINAL VISUAL POLISH */

    /* Rounded vanilla cards */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlockBorderWrapper"]),
    [data-testid="stVerticalBlock"][style*="border"] {
        border-radius: 20px !important;
        background-color: #FFFBF4 !important;
        border-color: #E4D8C6 !important;
    }

    /* Full-width sidebar navigation */
    [data-testid="stSidebar"] [data-testid="stRadio"],
    [data-testid="stSidebar"] [role="radiogroup"] {
        width: 100% !important;
        align-items: stretch !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        width: 100% !important;
        max-width: none !important;
        min-height: 46px;
        border-radius: 12px !important;
        padding: 12px 14px !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        position: absolute !important;
        opacity: 0 !important;
        pointer-events: none;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label::before {
        content: "";
        display: inline-block;
        width: 8px;
        height: 8px;
        margin-right: 13px;
        border: 1.5px solid #8B9689;
        border-radius: 3px;
        flex-shrink: 0;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before {
        background: #FFFBF4;
        border-color: #FFFBF4;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #005B57 !important;
        color: #FFFBF4 !important;
    }

    /* Accessible keyboard focus */
    [data-testid="stSidebar"] label:focus-within {
        outline: 2px solid #005B57;
        outline-offset: 3px;
    }

    /* Readable secondary text */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] span,
    .stCaption {
        color: #756B5C !important;
        opacity: 1 !important;
    }

    /* Cream input surfaces */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: #FFFBF4 !important;
        border: 1px solid #D9CBB7 !important;
        border-radius: 12px !important;
    }

    /* Feedback surfaces */
    [data-testid="stAlert"],
    [data-testid="stAlertContainer"] {
        border-radius: 14px !important;
    }

    [data-testid="stAlertContainer"][kind="success"],
    [data-testid="stAlert"]:has([data-testid="stAlertContainer"][kind="success"]) {
        background: #E1EBE2 !important;
        color: #005B57 !important;
    }

    [data-testid="stAlertContainer"][kind="warning"],
    [data-testid="stAlert"]:has([data-testid="stAlertContainer"][kind="warning"]) {
        background: #F4E2D8 !important;
        color: #694737 !important;
    }

    [data-testid="stAlertContainer"][kind="info"] {
        background: #E8EDE4 !important;
    }

    [data-testid="stAlert"] p {
        line-height: 1.75;
    }

    /* Better question text and mathematical content */
    [data-testid="stMarkdownContainer"] code {
        color: #005B57;
        background: #EEE5D5;
        border-radius: 5px;
        padding: 2px 6px;
        white-space: normal;
        overflow-wrap: anywhere;
    }

    /* Compact visual rhythm */
    .eduflow-step-card {
        min-height: 135px;
        height: 100%;
    }

    .eduflow-page-header {
        padding-top: 8px;
    }

    .eduflow-score-card {
        box-shadow: 0 5px 18px rgba(75,57,31,.04);
    }


    /* NAVIGATION FIX */

    [data-testid="stSidebar"] [data-testid="stRadio"],
    [data-testid="stSidebar"] [role="radiogroup"] {
        width: 100% !important;
        align-items: stretch !important;
    }

    [data-testid="stSidebar"] [data-baseweb="radio"] {
        width: 100% !important;
        max-width: none !important;
        box-sizing: border-box !important;
    }

    [data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {
        display: none !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label::before {
        display: none !important;
        content: none !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        width: 100% !important;
        max-width: none !important;
        padding: 13px 16px !important;
        min-height: 46px;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #005B57 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
        color: #FFFBF4 !important;
    }

    [data-testid="stSidebar"] label:focus-within:not(:focus-visible) {
        outline-offset: 2px;
    }

</style>
    """, unsafe_allow_html=True)


def render_page_header(section, title, description):
    st.markdown(
        f"""
        <div class="eduflow-page-header">
            <div class="eduflow-eyebrow">{escape(section)}</div>
            <h1>{escape(title)}</h1>
            <p>{escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_context_bar():
    live = MODE == "real"
    mode = "Live AI mode" if live else "Mock mode / Sample data"
    mode_class = "eduflow-pill-live" if live else ""
    level = escape(str(st.session_state.level))
    document = escape(str(
        st.session_state.filename or "No PDF loaded"
    ))

    st.markdown(
        f"""
        <div class="eduflow-context">
            <span class="eduflow-pill {mode_class}">
                <span class="eduflow-mode-dot"></span>{mode}
            </span>
            <span class="eduflow-pill">Level: {level}</span>
            <span class="eduflow-pill">Document: {document}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_score_ring(score, correct, total):
    value = max(0.0, min(100.0, float(score)))

    st.markdown(
        f"""
        <div class="eduflow-score-card">
            <div class="eduflow-score-ring"
                 style="--score: {value:.2f}%"
                 role="img"
                 aria-label="Quiz score {value:.1f} percent">
                <div class="eduflow-score-inner">
                    <div class="eduflow-score-value">
                        {value:.1f}%
                    </div>
                    <div class="eduflow-score-label">Quiz score</div>
                </div>
            </div>
            <div class="eduflow-score-caption">
                {int(correct)} of {int(total)} correct answers
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
