"""BIOVA Theme & Custom CSS Component
Provides responsive styling matching the design system for both desktop and mobile.
Carefully scoped to avoid overriding Streamlit's internal icon fonts.
"""

import re
from functools import lru_cache
import streamlit as st
from services.config import (
    COLOR_BG,
    COLOR_CARD,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    COLOR_HIGHLIGHT,
    COLOR_BORDER,
    COLOR_TEXT,
    COLOR_ERROR,
    COLOR_WHITE,
)


@lru_cache(maxsize=4)
def _minify_css(css: str) -> str:
    """Strip comments and redundant whitespace (~20% less data on every rerun)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    return re.sub(r"\s*([{};])\s*", r"\1", css)


def apply_theme():
    """Injects custom CSS to style the Streamlit app to match BIOVA UI specifications.
    Includes responsive breakpoints for desktop (>768px) and mobile (<=768px).
    Font selectors are scoped to avoid breaking Material Icons/Symbols used by Streamlit.
    """
    # The ~220 KB stylesheet only needs to be sent once per script run. app.py
    # resets this flag at the start of every run; views that call
    # apply_theme() again in the same run are skipped (no duplicate payload).
    if st.session_state.get("_biova_theme_applied"):
        return
    st.session_state["_biova_theme_applied"] = True
    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {{
        --biova-font: "Plus Jakarta Sans", "Segoe UI", sans-serif;
        --biova-forest: #203E30;
        --biova-leaf: #568967;
        --biova-sage: #BBDD9C;
        --biova-light: #EFF8DF;
        --biova-cream: #F9F7EB;
        --biova-gold: #F7C957;
        --biova-space-8: 8px;
        --biova-space-12: 12px;
        --biova-space-14: 14px;
        --biova-space-16: 16px;
        --biova-space-20: 20px;
        --biova-space-24: 24px;
        --biova-space-30: 30px;
        --biova-space-32: 32px;
        --biova-radius-card: 22px;
        --biova-radius-category-card: 26px;
        --biova-radius-small: 16px;
        --biova-radius-button: 14px;
        --biova-shadow-card: 0 6px 18px rgba(32,62,48,.08);
        --biova-page-background: #E1E2DD;
    }}

    html, body {{
        max-width:100%;
        min-width:0;
        font-family:var(--biova-font) !important;
        font-size:16px;
        line-height:1.55;
    }}
    .stApp,
    [data-testid="stAppViewContainer"] {{
        max-width:100%;
        min-width:0;
        background:var(--biova-page-background) !important;
        background-attachment:fixed;
        font-family:var(--biova-font) !important;
        overflow-y:auto !important;
        -webkit-overflow-scrolling:touch;
    }}
    .stApp div[data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] :not(span[class*="material"]):not([data-testid="stIconMaterial"]) {{
        font-family:var(--biova-font) !important;
    }}
    /* Target only specific Streamlit text containers */
    .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6, .stMarkdown li, .stMarkdown span,
    .stText, .stCode,
    .stRadio label span,
    .stSelectbox label span,
    .stTextInput label span,
    .stTextArea label span,
    .stNumberInput label span,
    .stAlert p, .stAlert span,
    div.stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button {{
        font-family:var(--biova-font) !important;
    }}
    .stMarkdown h1 {{
        font-size:34px !important;
        line-height:1.2 !important;
    }}
    .stMarkdown h2 {{
        font-size:28px !important;
        line-height:1.25 !important;
    }}
    .stMarkdown h3 {{
        font-size:22px !important;
        line-height:1.25 !important;
    }}
    .stMarkdown h4 {{
        font-size:22px !important;
        line-height:1.25 !important;
    }}
    .stMarkdown p,
    .stMarkdown li {{
        font-size:16px !important;
        line-height:1.55 !important;
    }}

    /* ===== PROTECT ICON FONTS =====
       Ensure Material Icons / Symbols are never overridden.
       These selectors restore the correct icon font on internal
       Streamlit elements that render glyphs.
    */
    [data-testid="stIconMaterial"],
    span[class*="material-icons"],
    span[class*="material-symbols"],
    .material-icons,
    .material-symbols-rounded,
    .material-symbols-outlined,
    [data-testid="stFileUploader"] button span[class*="material"],
    [data-testid="stFileUploader"] button span[aria-hidden="true"],
    .stTextInput span[class*="material"],
    .stTextInput button span,
    [data-testid="stPasswordInput"] button span,
    [data-testid="baseButton-headerNoPadding"] span,
    button[kind="icon"] span {{
        font-family: 'Material Symbols Rounded', 'Material Icons', 'Material Icons Round', 'Material Symbols Outlined', sans-serif !important;
        font-style: normal !important;
        font-weight: normal !important;
        -webkit-font-feature-settings: 'liga' !important;
        font-feature-settings: 'liga' !important;
    }}

    /* ===== HIDE STREAMLIT CHROME ===== */
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 0px !important;
        visibility: hidden !important;
    }}
    footer {{
        visibility: hidden !important;
        display: none !important;
    }}
    #MainMenu {{
        visibility: hidden !important;
    }}
    [data-testid="stToolbar"] {{
        display: none !important;
    }}

    /* ===== RESPONSIVE CONTAINER ===== */
    /* Desktop default */
    .block-container {{
        max-width: 390px !important;
        width: 100% !important;
        min-width: 0 !important;
        box-sizing: border-box !important;
        padding-top: 24px !important;
        padding-bottom: 48px !important;
        padding-left: 24px !important;
        padding-right: 24px !important;
        margin: 0 auto !important;
    }}

    /* Tablet: keep the same mobile-sized app composition. */
    @media (min-width: 600px) and (max-width: 1023px) {{
        .block-container {{
            max-width: 360px !important;
            padding-left: 12px !important;
            padding-right: 12px !important;
        }}
        [data-testid="stHorizontalBlock"] {{
            gap: 10px !important;
        }}
        [data-testid="stColumn"] {{
            min-width: 0 !important;
        }}
    }}

    /* Actual phone viewport: use the available screen width. */
    @media (max-width: 599px) {{
        .block-container {{
            max-width: 100% !important;
            padding-top: 20px !important;
            padding-bottom: 40px !important;
            padding-left: 16px !important;
            padding-right: 16px !important;
        }}
    }}
    @media (max-width: 767px) {{
        .stMarkdown h1 {{ font-size:28px !important; }}
        .stMarkdown h2 {{ font-size:24px !important; }}
        .stMarkdown h3 {{ font-size:20px !important; }}
        .stMarkdown h4 {{ font-size:18px !important; }}
        .stMarkdown p,
        .stMarkdown li {{ font-size:15px !important; }}
    }}

    /* Large desktop (>= 1200px) */
    @media (min-width: 1200px) {{
        .block-container {{
            max-width: 390px !important;
            padding-left: 16px !important;
            padding-right: 16px !important;
        }}
    }}

    .st-key-biova-back-navigation {{
        width: max-content;
        max-width: 100%;
        margin-bottom: 8px;
    }}
    .st-key-biova-back-navigation [data-testid="stHorizontalBlock"] {{
        width: max-content;
        max-width: 100%;
        flex-wrap: nowrap !important;
        align-items: center;
        gap: 8px !important;
    }}
    .st-key-biova-back-navigation [data-testid="stColumn"]:first-child {{
        flex: 0 0 28px !important;
        width: 28px !important;
        min-width: 28px !important;
    }}
    .st-key-biova-back-navigation [data-testid="stColumn"]:nth-child(2) {{
        flex: 0 1 auto !important;
        width: auto !important;
        min-width: 0 !important;
    }}
    .st-key-biova-back-navigation [data-testid="stColumn"]:last-child {{
        display: none !important;
    }}
    .st-key-biova-back-navigation div.stButton > button {{
        min-height: 42px !important;
        padding: 8px 14px !important;
        border-radius: 12px !important;
        white-space: normal !important;
    }}

    /* ===== STANDARD CARDS ===== */
    .biova-card {{
        background-color: {COLOR_CARD};
        border: 1.5px solid {COLOR_BORDER};
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 2px 6px rgba(38, 60, 43, 0.05);
        box-sizing: border-box;
        max-width: 100%;
        min-width: 0;
        overflow-wrap: anywhere;
        transition: transform 200ms ease, box-shadow 200ms ease, border-color 200ms ease;
    }}
    @media (hover: hover) and (pointer: fine) {{
        .biova-card:hover {{
            transform: translateY(-3px);
            border-color: #558B65;
            box-shadow: 0 8px 18px rgba(32, 62, 48, 0.10);
        }}
    }}

    .st-key-biova-panorama-banner {{
        border:1px solid rgba(187,221,156,.28);
        background:linear-gradient(115deg,var(--biova-forest) 0%,#355D45 55%,var(--biova-leaf) 100%);
        color: #FFFFFF !important;
        border-radius:var(--biova-radius-card);
        padding:24px;
        margin:16px auto;
        box-shadow:var(--biova-shadow-card);
        animation:biovaPanoramaFade 260ms ease-out;
        gap:0;
    }}
    .st-key-biova-panorama-banner [data-testid="stHorizontalBlock"] {{
        display:grid !important;
        grid-template-columns:minmax(0, 1fr) minmax(0, 0.9fr);
        align-items:center;
        gap:28px;
    }}
    .st-key-biova-panorama-banner [data-testid="stColumn"] {{
        width:auto !important;
        min-width:0 !important;
        flex:none !important;
    }}
    .st-key-biova-panorama-banner [data-testid="stColumn"]:first-child {{
        align-self:stretch;
    }}
    .stVerticalBlock.st-key-biova-panorama-copy[data-testid="stVerticalBlock"] {{
        display:flex;
        flex-direction:column;
        justify-content:center;
        align-items:flex-start;
        gap:16px;
        height:100%;
        min-width:0;
    }}
    .st-key-biova-panorama-copy [data-testid="stElementContainer"] {{
        width:100%;
    }}
    .biova-panorama-text {{
        display:flex;
        flex-direction:column;
        align-items:flex-start;
        gap:8px;
    }}
    .st-key-biova-panorama-copy .biova-panorama-title {{
        margin:0;
        color:#FFF9EB;
        font-size:24px !important;
        line-height:1.25;
        font-weight:800;
    }}
    .st-key-biova-panorama-copy .biova-panorama-description {{
        max-width:520px;
        margin:0;
        color:rgba(255,249,235,.88);
        font-size:16px !important;
        line-height:1.5;
    }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button {{
        width:max-content !important;
        max-width:100%;
        height:48px;
        min-height:48px;
        padding:0 24px !important;
        border:1px solid #F7C957 !important;
        border-radius:12px !important;
        background:#F7C957 !important;
        color:#203E30 !important;
        box-shadow:0 4px 12px rgba(164,125,34,.15);
        transition:background-color 200ms ease, box-shadow 200ms ease;
    }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button:hover {{
        border-color:#B88925 !important;
        background:#EAB83F !important;
        box-shadow:0 7px 16px rgba(164,125,34,.20);
    }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button:focus-visible {{
        outline:3px solid rgba(255,249,235,.88) !important;
        outline-offset:3px;
    }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama {{
        width:max-content !important;
        max-width:100%;
    }}
    .biova-panorama-art {{
        position:relative;
        height:190px;
        max-height:190px;
        width:100%;
        overflow:hidden;
        border-radius:16px;
        background:linear-gradient(180deg,rgba(187,221,156,.12),rgba(255,249,235,.04));
        opacity:0.96;
        transition:opacity 200ms ease;
    }}
    .biova-panorama-art__sun {{
        position:absolute;
        top:17%;
        right:20%;
        width:34px;
        height:34px;
        border-radius:50%;
        background:#F7C957;
        box-shadow:none;
    }}
    .biova-panorama-art__ridge {{
        position:absolute;
        display:block;
        clip-path:polygon(0 100%,18% 58%,34% 72%,52% 30%,68% 58%,82% 24%,100% 100%);
    }}
    .biova-panorama-art__ridge--back {{
        right:-3%;
        bottom:26%;
        width:94%;
        height:60%;
        background:#568967;
        opacity:.82;
    }}
    .biova-panorama-art__ridge--front {{
        left:-6%;
        bottom:-10%;
        width:112%;
        height:62%;
        background:#8FB87C;
        opacity:.96;
    }}
    .biova-panorama-art__water {{
        position:absolute;
        left:10%;
        bottom:-2%;
        width:58%;
        height:20%;
        border-radius:50% 50% 0 0;
        background:rgba(232,239,227,.32);
        opacity:.72;
    }}
    @keyframes biovaPanoramaFade {{
        from {{ opacity:0; }}
        to {{ opacity:1; }}
    }}
    .biova-leaderboard {{
        max-width:760px;
        margin:0 auto;
    }}
    .biova-leaderboard-row {{
        box-sizing:border-box;
        width:100%;
        max-width:760px;
        min-height:56px;
        display:grid;
        grid-template-columns:42px minmax(0,1fr) max-content;
        align-items:center;
        gap:12px;
        margin:0 auto 6px;
        padding:8px 14px;
        border:1px solid rgba(53,93,69,.10);
        border-radius:12px;
        background:#FFFDF7;
    }}
    .biova-leaderboard-row--alternate {{
        background:#F0F5E9;
    }}
    .biova-leaderboard-row--top3 {{
        border-color:rgba(247,201,87,.48);
        background:#FFF8E3;
    }}
    .biova-leaderboard-row--me {{
        border-color:#8FB87C;
        background:#E8F0D8;
    }}
    .biova-leaderboard-stars,
    .biova-leaderboard-my-rank {{
        display:flex;
        align-items:center;
    }}
    .biova-leaderboard-rank {{
        width:42px;
        min-width:42px;
        display:flex;
        justify-content:center;
        align-items:center;
        color:#203E30;
        font-size:14px;
        font-weight:850;
    }}
    .biova-leaderboard-name {{
        min-width:0;
        overflow:hidden;
        color:#203E30;
        font-size:15px;
        font-weight:750;
        text-overflow:ellipsis;
        white-space:nowrap;
    }}
    .biova-leaderboard-stars {{
        gap:5px;
        color:#203E30;
        font-size:15px;
        font-weight:850;
        white-space:nowrap;
    }}
    .biova-leaderboard-my-rank {{
        min-height:50px;
        justify-content:space-between;
        gap:10px;
        margin:8px auto 12px;
        padding:8px 10px;
        border:1px solid #BFCFBA;
        border-radius:12px;
        background:#E8EFE3;
        color:#203E30;
        font-size:14px;
    }}
    .biova-leaderboard-heading {{
        margin:0 auto 20px;
        text-align:center;
    }}
    .biova-leaderboard-heading__icon {{
        margin-bottom:8px;
    }}
    .biova-leaderboard-heading h2 {{
        margin:0;
        font-size:24px !important;
        font-weight:800;
        line-height:1.25;
    }}
    .biova-leaderboard-heading p {{
        margin:8px 0 0;
        color:#526258;
        font-size:16px !important;
        line-height:1.5;
    }}
    .biova-leaderboard-my-stars {{
        display:flex;
        align-items:center;
        gap:5px;
        font-weight:850;
        white-space:nowrap;
    }}
    @media (max-width:767px) {{
        .st-key-biova-panorama-banner {{
            padding:24px;
        }}
        .st-key-biova-panorama-banner [data-testid="stHorizontalBlock"] {{
            grid-template-columns:minmax(0,1fr);
            gap:16px;
        }}
        .st-key-biova-panorama-banner [data-testid="stColumn"] {{
            width:100% !important;
        }}
        .stVerticalBlock.st-key-biova-panorama-copy[data-testid="stVerticalBlock"] {{
            height:auto;
        }}
        .biova-leaderboard-row {{
            grid-template-columns:36px minmax(0,1fr) max-content;
            gap:8px;
            padding:8px 10px;
        }}
        .biova-panorama-art {{
            height:150px;
            max-height:190px;
        }}
    }}

    /* ===== BUNDLED 3D ICONS ===== */
    .biova-icon {{
        display: inline-block;
        flex: 0 0 auto;
        object-fit: contain;
        vertical-align: middle;
    }}
    .biova-icon--nav {{ margin: 0 auto 2px; }}
    .biova-icon--category {{ margin: 0; }}
    .biova-icon--reward {{ margin-right: 5px; }}
    .biova-icon--button {{ margin-right: 6px; }}
    .biova-icon--heading {{ margin-bottom: 4px; }}
    .biova-icon-fallback {{
        display: inline-flex;
        flex: 0 0 auto;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
        background: {COLOR_HIGHLIGHT};
        color: {COLOR_PRIMARY};
        font-weight: 800;
        vertical-align: middle;
    }}
    .biova-field-label {{
        display: flex;
        align-items: center;
        gap: 8px;
        margin: 0 0 6px;
        color: {COLOR_PRIMARY};
        font-size: 14px;
        font-weight: 800;
    }}
    .biova-icon-action {{
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 44px;
    }}
    .st-key-biova-content-back [data-testid="stVerticalBlock"] {{
        align-items:flex-start;
        gap:0;
    }}
    .st-key-biova-content-back [data-testid="stElementContainer"] {{
        width:max-content !important;
        flex:0 0 auto !important;
    }}
    .st-key-biova-content-back div.stButton > button {{
        width:max-content !important;
        height:40px !important;
        min-height:40px !important;
        padding:0 16px !important;
        border:1px solid #A9C4AC !important;
        border-radius:12px !important;
        background:#FFF9EB !important;
        color:#203E30 !important;
        box-shadow:none !important;
        font-size:14px !important;
        font-weight:600 !important;
        line-height:1 !important;
        transition:background-color 200ms ease, border-color 200ms ease, color 200ms ease !important;
    }}
    .st-key-biova-content-back div.stButton > button:hover {{
        border-color:#A9C4AC !important;
        background:#E4F0D8 !important;
        color:#203E30 !important;
        box-shadow:none !important;
    }}

    /* ===== BUTTON STYLING ===== */
    div.stButton > button {{
        width: 100%;
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
        min-height:46px !important;
        border-radius: var(--biova-radius-button) !important;
        border: none !important;
        padding: 10px 24px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 2px 5px rgba(38, 60, 43, 0.12) !important;
        cursor: pointer !important;
    }}

    div.stButton > button:active,
    .stFormSubmitButton > button:active {{
        transform: scale(0.99) !important;
    }}
    div.stButton > button:focus-visible,
    .stFormSubmitButton > button:focus-visible {{
        outline: 3px solid rgba(241, 198, 91, 0.75) !important;
        outline-offset: 2px !important;
    }}

    div.stButton > button:hover {{
        background-color: #3F5A40 !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(38, 60, 43, 0.2) !important;
    }}

    div.stButton > button:active {{
        transform: translateY(0px);
    }}

    /* Secondary / Outline Button */
    div.stButton > button[kind="secondary"] {{
        background-color: {COLOR_CARD} !important;
        color: {COLOR_PRIMARY} !important;
        border: 1.8px solid {COLOR_PRIMARY} !important;
        box-shadow: none !important;
    }}

    div.stButton > button[kind="secondary"]:hover {{
        background-color: #E2E1D4 !important;
        color: {COLOR_PRIMARY} !important;
    }}

    /* ===== FORM INPUTS ===== */
    .stTextInput [data-testid="stTextInputRootElement"] {{
        background-color: {COLOR_WHITE} !important;
        border: 1.2px solid {COLOR_BORDER} !important;
        border-radius: 14px !important;
    }}

    .stTextInput > div > div > input {{
        background-color: transparent !important;
        border: 0 !important;
        border-radius: 14px !important;
        color: {COLOR_TEXT} !important;
        padding: 10px 14px !important;
        font-size: 15px !important;
        font-family: var(--biova-font) !important;
    }}

    .stTextInput [data-testid="stTextInputRootElement"]:focus-within {{
        border-color: {COLOR_SECONDARY} !important;
        box-shadow: 0 0 0 1px {COLOR_SECONDARY} !important;
    }}

    /* ===== AUTH FORMS ===== */
    [data-testid="stForm"] {{
        box-sizing: border-box !important;
        margin-bottom: 12px;
        padding: 18px !important;
        background-color: {COLOR_CARD} !important;
        border: 1.5px solid {COLOR_BORDER} !important;
        border-radius: 18px !important;
        max-width: 480px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }}

    /* ===== PASSWORD INPUT — keep toggle icon usable ===== */
    /* Give password field extra right padding so text doesn't collide with the eye icon */
    .stTextInput input[type="password"] {{
        padding-right: 42px !important;
    }}
    /* Password visibility toggle button positioning */
    [data-testid="stPasswordInput"] button,
    .stTextInput button[kind="icon"] {{
        position: absolute !important;
        right: 4px !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        min-height: unset !important;
        width: 36px !important;
        height: 36px !important;
        padding: 6px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    [data-testid="stPasswordInput"] [data-testid="stTextInputRootElement"] {{
        position: relative;
    }}
    [data-testid="stPasswordInput"] > div,
    .stTextInput > div > div {{
        min-height: 44px;
    }}

    /* ===== FORM SUBMIT BUTTON ===== */
    .stFormSubmitButton > button {{
        width: 100% !important;
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
        min-height:46px !important;
        border-radius: var(--biova-radius-button) !important;
        border: none !important;
        padding: 10px 24px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        box-shadow: 0 2px 5px rgba(38, 60, 43, 0.12) !important;
    }}

    .stFormSubmitButton > button:hover {{
        background-color: #3F5A40 !important;
        color: #FFFFFF !important;
    }}

    /* ===== FILE UPLOADER — preserve native icons & functionality ===== */
    [data-testid="stFileUploader"] label span {{
        font-family: var(--biova-font) !important;
    }}
    /* Do NOT restyle the uploader button's internal icon span —
       let Streamlit render the upload icon with its own Material font. */
    [data-testid="stFileUploader"] section {{
        border: 1.5px dashed {COLOR_BORDER} !important;
        border-radius: 14px !important;
        padding: 14px !important;
        background-color: {COLOR_WHITE} !important;
    }}

    /* ===== CAMERA INPUT ===== */
    [data-testid="stCameraInput"] > div {{
        border-radius: 14px !important;
        overflow: hidden;
    }}

    /* ===== RADIO BUTTONS ===== */
    .stRadio > div[role="radiogroup"] > label {{
        background-color: {COLOR_CARD} !important;
        border: 1.5px solid {COLOR_BORDER} !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 6px !important;
        cursor: pointer !important;
        transition: all 0.15s ease !important;
    }}
    .stRadio > div[role="radiogroup"] > label:hover {{
        border-color: {COLOR_SECONDARY} !important;
        background-color: #E2E1D4 !important;
    }}
    .stRadio > div[role="radiogroup"] > label[data-checked="true"] {{
        border-color: {COLOR_PRIMARY} !important;
        background-color: {COLOR_HIGHLIGHT} !important;
    }}

    /* ===== DOWNLOAD BUTTON ===== */
    .stDownloadButton > button {{
        width: 100% !important;
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
        border-radius: 24px !important;
        border: none !important;
        padding: 10px 24px !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }}
    .stDownloadButton > button:hover {{
        background-color: #3F5A40 !important;
    }}

    /* ===== WELCOME DECORATIVE CIRCLES ===== */
    .welcome-decor-container {{
        position: relative;
        height: 90px;
        margin-bottom: 10px;
        overflow: hidden;
    }}
    .circle-large {{
        position: absolute;
        width: 120px;
        height: 120px;
        background-color: {COLOR_PRIMARY};
        border-radius: 50%;
        top: -45px;
        left: -35px;
        opacity: 0.95;
    }}
    .circle-medium {{
        position: absolute;
        width: 60px;
        height: 60px;
        background-color: {COLOR_SECONDARY};
        border-radius: 50%;
        top: -15px;
        left: 45%;
        opacity: 0.85;
    }}
    .circle-small {{
        position: absolute;
        width: 85px;
        height: 85px;
        background-color: {COLOR_PRIMARY};
        border-radius: 50%;
        top: -25px;
        right: -25px;
        opacity: 0.95;
    }}

    /* ===== BADGES ===== */
    .biova-badge {{
        display: inline-block;
        background-color: {COLOR_HIGHLIGHT};
        color: {COLOR_PRIMARY};
        font-weight: 700;
        font-size: 12px;
        padding: 4px 12px;
        border-radius: 12px;
        margin-bottom: 8px;
    }}

    /* ===== QUIZ PROGRESS DOTS ===== */
    .quiz-dot-row {{
        display: flex;
        gap: 8px;
        justify-content: center;
        align-items: center;
        margin-bottom: 16px;
    }}
    .quiz-dot {{
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 13px;
        background-color: {COLOR_CARD};
        border: 1.5px solid {COLOR_BORDER};
        color: {COLOR_TEXT};
    }}
    .quiz-dot.active {{
        background-color: {COLOR_PRIMARY};
        border-color: {COLOR_PRIMARY};
        color: #FFFFFF;
    }}
    .quiz-dot.done {{
        background-color: {COLOR_SECONDARY};
        border-color: {COLOR_SECONDARY};
        color: #FFFFFF;
    }}

    /* Quiz question layout, scoped so other radio controls keep their theme. */
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-question {{
        width:100% !important; max-width:100% !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-question-kicker {{
        margin:18px 0 20px !important; color:#4A6648 !important;
        font-size:clamp(18px, 3.2vw, 30px) !important; font-weight:750 !important;
        line-height:1.2 !important; text-align:left !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-dot-row {{
        justify-content:flex-start !important; gap:clamp(12px, 3.2vw, 30px) !important;
        margin:0 0 clamp(28px, 5.5vw, 52px) !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-dot {{
        flex:0 0 auto !important; width:clamp(36px, 6vw, 54px) !important;
        height:clamp(36px, 6vw, 54px) !important; border:0 !important;
        background:#F9F7EB !important; color:#203E30 !important;
        font-size:clamp(16px, 3vw, 24px) !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-dot.active {{
        background:#4A6648 !important; color:#F9F7EB !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-dot.done {{
        background:#4A6648 !important; color:#F9F7EB !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .quiz-question-text {{
        box-sizing:border-box !important; width:calc(100% - 12px) !important;
        margin:0 auto clamp(28px, 5.5vw, 54px) !important; color:#203E30 !important;
        font-size:clamp(18px, 3.7vw, 30px) !important; font-weight:500 !important;
        line-height:1.25 !important; text-align:left !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [data-testid="stButton"] > button {{
        position:relative !important; box-sizing:border-box !important;
        display:flex !important; align-items:center !important; justify-content:flex-start !important;
        width:100% !important; min-width:0 !important; min-height:clamp(72px, 12.8vw, 120px) !important;
        margin:0 !important; padding:14px 0 !important;
        border:1.5px solid #4A6648 !important; border-radius:clamp(24px, 4.5vw, 44px) !important;
        background:#F9F7EB !important; color:#203E30 !important; box-shadow:none !important;
        font-size:clamp(16px, 3.8vw, 34px) !important; text-align:left !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options {{
        box-sizing:border-box !important; width:100% !important; padding:0 !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [class*="st-key-biova-quiz-option-"] {{
        box-sizing:border-box !important; width:calc(100% - clamp(16px, 6.4vw, 60px)) !important;
        margin:0 auto clamp(14px, 3.2vw, 30px) !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [data-testid="stButton"] {{
        box-sizing:border-box !important; width:100% !important; margin:0 !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [data-testid="stButton"] > button::before {{
        content:"" !important; position:absolute !important; left:clamp(18px, 3.2vw, 30px) !important;
        top:50% !important; width:clamp(30px, 5.5vw, 48px) !important;
        height:clamp(30px, 5.5vw, 48px) !important; box-sizing:border-box !important;
        border:1.5px solid #4A6648 !important; border-radius:50% !important;
        background:#F9F7EB !important; transform:translateY(-50%) !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [data-testid="stButton"] > button p {{
        position:absolute !important; left:clamp(62px, 18vw, 110px) !important;
        right:clamp(18px, 3.2vw, 30px) !important; top:50% !important;
        margin:0 !important; transform:translateY(-50%) !important;
        color:#203E30 !important; text-align:left !important;
        font-size:clamp(16px, 3.8vw, 34px) !important; font-weight:500 !important; line-height:1.25 !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [class*="st-key-biova-quiz-option-"][class*="-selected"] [data-testid="stButton"] > button {{
        border-color:#4A6648 !important; background:#4A6648 !important; color:#F9F7EB !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [class*="st-key-biova-quiz-option-"][class*="-selected"] [data-testid="stButton"] > button::before {{
        border:7px solid #F9F7EB !important; background:#4A6648 !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-answer-options [class*="st-key-biova-quiz-option-"][class*="-selected"] [data-testid="stButton"] > button p {{
        color:#F9F7EB !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-quiz-actions [data-testid="stButton"] > button {{
        min-height:clamp(52px, 9.5vw, 90px) !important; border:0 !important; border-radius:14px !important;
        background:#4A6648 !important; color:#F9F7EB !important;
        font-size:clamp(18px, 3.8vw, 32px) !important; font-weight:600 !important;
    }}

    /* ===== DISCUSSION BOX ===== */
    .discussion-box {{
        background-color: {COLOR_HIGHLIGHT};
        border-left: 4px solid {COLOR_PRIMARY};
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 14px;
        margin-bottom: 14px;
    }}

    /* ===== BOTTOM NAVIGATION ===== */
    .st-key-biova-bottom-nav [data-testid="stHorizontalBlock"] {{
        background-color: var(--biova-cream);
        border: 1px solid var(--biova-forest);
        border-radius: var(--biova-radius-small);
        margin-top: 24px;
        margin-bottom: 10px;
        padding: 8px;
        gap: 8px !important;
        flex-wrap: nowrap !important;
        box-sizing: border-box;
    }}
    .st-key-biova-bottom-nav [data-testid="stHorizontalBlock"] [data-testid="stColumn"] {{
        min-width: 0 !important;
        flex: 1 1 0% !important;
    }}
    .st-key-biova-bottom-nav [data-testid="stHorizontalBlock"] .biova-icon--nav {{
        display: block;
        margin: 0 auto 1px;
    }}
    .st-key-biova-bottom-nav [data-testid="stHorizontalBlock"] .biova-icon-action {{
        min-height: 23px;
    }}
    .st-key-nav_dashboard div.stButton > button,
    .st-key-nav_learn div.stButton > button,
    .st-key-nav_leaderboard div.stButton > button,
    .st-key-nav_profile div.stButton > button {{
        width: 100% !important;
        min-height: 48px !important;
        padding: 6px 4px !important;
        border: 1.5px solid {COLOR_PRIMARY} !important;
        border-radius: 14px !important;
        box-shadow: none !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        white-space: normal !important;
    }}
    .st-key-nav_dashboard div.stButton > button[kind="primary"],
    .st-key-nav_learn div.stButton > button[kind="primary"],
    .st-key-nav_leaderboard div.stButton > button[kind="primary"],
    .st-key-nav_profile div.stButton > button[kind="primary"] {{
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
    }}
    .st-key-nav_dashboard div.stButton > button[kind="secondary"],
    .st-key-nav_learn div.stButton > button[kind="secondary"],
    .st-key-nav_leaderboard div.stButton > button[kind="secondary"],
    .st-key-nav_profile div.stButton > button[kind="secondary"] {{
        background-color: {COLOR_CARD} !important;
        color: {COLOR_PRIMARY} !important;
    }}

    /* ===== ERROR TEXT ===== */
    .biova-error {{
        color: {COLOR_ERROR};
        font-weight: 600;
        font-size: 13px;
        margin-top: 4px;
    }}

    /* ===== UTILITY CLASSES ===== */
    .text-center {{
        text-align: center;
    }}

    /* ===== ALERTS / INFO MESSAGES ===== */
    .stAlert {{
        border-radius: 14px !important;
    }}
    .stAlert p, .stAlert span {{
        font-family: var(--biova-font) !important;
    }}
    .stCaption,
    [data-testid="stCaptionContainer"] {{
        font-family:var(--biova-font) !important;
        font-size:14px !important;
        line-height:1.4 !important;
    }}

    /* ===== TABS ===== */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
    }}
    .stTabs [data-baseweb="tab"] {{
        font-family: var(--biova-font) !important;
        font-weight: 700 !important;
        border-radius: 12px 12px 0 0 !important;
    }}

    /* ===== MOBILE RESPONSIVE TUNING ===== */
    @media (max-width: 768px) {{
        div.stButton > button {{
            padding: 10px 16px !important;
            font-size: 15px !important;
            min-height: 46px !important;
        }}

        .st-key-biova-bottom-nav [data-testid="stHorizontalBlock"] {{
            gap: 6px !important;
            padding: 6px 4px;
        }}
        .st-key-nav_dashboard div.stButton > button,
        .st-key-nav_learn div.stButton > button,
        .st-key-nav_leaderboard div.stButton > button,
        .st-key-nav_profile div.stButton > button {{
            min-height: 46px !important;
            padding: 4px 2px !important;
            font-size: 14px !important;
            white-space: normal !important;
            min-width: 0 !important;
        }}
        .st-key-biova-bottom-nav .biova-icon--nav {{
            width: 22px !important;
            height: 22px !important;
        }}

        [data-testid="stHorizontalBlock"] {{
            gap: 8px !important;
        }}

        .quiz-dot {{
            width: 28px;
            height: 28px;
            font-size: 12px;
        }}

        .welcome-decor-container {{
            height: 70px;
        }}
        .circle-large {{
            width: 100px;
            height: 100px;
            top: -40px;
            left: -30px;
        }}
        .circle-medium {{
            width: 50px;
            height: 50px;
        }}
        .circle-small {{
            width: 70px;
            height: 70px;
            top: -20px;
            right: -20px;
        }}
    }}

    /* ===== NO HORIZONTAL OVERFLOW ===== */
    .block-container,
    [data-testid="stVerticalBlock"],
    [data-testid="stHorizontalBlock"],
    [data-testid="column"],
    [data-testid="stIFrame"],
    .stMarkdown {{
        max-width: 100%;
        min-width: 0;
        box-sizing: border-box;
    }}
    .biova-icon,
    .stImage img,
    iframe, svg, model-viewer {{
        max-width: 100%;
        box-sizing: border-box;
    }}

    /* ===== REUSABLE ICON SYSTEM ===== */
    .biova-icon-input {{ width:22px !important; height:22px !important; object-fit:contain; }}
    .biova-icon-category {{ width:64px !important; height:64px !important; object-fit:contain; }}
    .biova-icon-result {{ width:104px !important; height:104px !important; object-fit:contain; }}
    .biova-icon-medal {{ width:32px !important; height:32px !important; object-fit:contain; }}
    .biova-icon--nav {{ width:22px !important; height:22px !important; object-fit:contain; }}
    .biova-mascot {{ object-fit:contain; width:300px; max-width:100%; }}
    .biova-icon-enter {{
        animation: biova-icon-enter 400ms ease-out both;
    }}
    @keyframes biova-icon-enter {{
        from {{ opacity: 0; transform: translateY(8px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    .biova-animal-result-icon {{
        width:104px;
        height:104px;
        margin: 0 auto 8px;
        display:flex;
        align-items:center;
        justify-content:center;
    }}

    /* ===== NATURE HERO ===== */
    .biova-welcome-copy {{
        max-width: 520px;
        text-align: left;
    }}
    .biova-welcome-copy h1 {{
        color: {COLOR_PRIMARY};
        font-size: 42px;
        line-height: 1.08;
        letter-spacing: -0.8px;
        margin: 8px 0 6px;
        font-weight: 900;
    }}
    .biova-welcome-copy h2 {{
        color: {COLOR_SECONDARY};
        font-size: 21px;
        margin: 0 0 14px;
        font-weight: 800;
    }}
    .biova-welcome-copy p {{
        color: #66776C;
        font-size: 16px;
        line-height: 1.55;
        margin: 0 0 14px;
    }}
    .biova-kicker {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        color: {COLOR_PRIMARY};
        font-size: 13px;
        font-weight: 900;
        letter-spacing: 1px;
        text-transform: uppercase;
    }}
    .biova-kicker span {{
        color: {COLOR_SECONDARY};
        font-weight: 700;
    }}
    .biova-mobile-greeting {{
        display: none;
    }}

    /* ===== WELCOME MASCOT (responsive + soft glow) ===== */
    .biova-welcome-mascot {{
        position: relative;
        isolation: isolate;
        width: min(100%, clamp(220px, 70vw, 360px));
        aspect-ratio: 390 / 277;
        height: auto;
        max-height: 42svh;
        max-width: 100%;
        margin: 0 auto;
        display: flex;
        align-items: flex-end;
        justify-content: center;
        animation: biova-float 3.6s ease-in-out infinite alternate;
    }}
    .biova-welcome-mascot::before {{
        content: "";
        position: absolute;
        z-index: -1;
        left: 50%;
        top: 10%;
        width: 120%;
        height: 85%;
        translate: -50% 0;
        background: radial-gradient(
            ellipse at center,
            rgba(187, 221, 156, .70) 0%,
            rgba(187, 221, 156, .32) 45%,
            transparent 72%
        );
        filter: blur(18px);
        pointer-events: none;
    }}
    .biova-welcome-mascot img {{
        width: 100%;
        height: 100%;
        max-width: 100%;
        object-fit: contain;
        display: block;
    }}
    .biova-login-mascot {{
        display:flex;
        align-items:center;
        justify-content:center;
        margin:2px 0 8px;
    }}
    .biova-login-mascot__image {{
        width:112px !important;
        height:112px !important;
        object-fit:contain;
    }}
    .biova-auth-heading {{
        margin:0 auto 14px !important;
    }}
    @keyframes biova-float {{
        from {{ transform: translateY(0); }}
        to {{ transform: translateY(-7px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        .biova-welcome-mascot {{
            animation: none;
        }}
        .biova-icon-enter,
        [data-testid="stMainBlockContainer"],
        [data-testid="stVerticalBlock"],
        .biova-card,
        div.stButton > button,
        .stFormSubmitButton > button {{
            animation: none !important;
            transition: none !important;
        }}
    }}

    /* ===== COMPACT LANGUAGE SWITCHER ===== */
    [data-testid="stSegmentedControl"] button {{
        min-height: 36px !important;
        padding: 6px 10px !important;
    }}

    /* ===== AUTH ===== */
    .biova-login-divider {{
        max-width: 480px;
        height: 24px;
        margin: 8px auto 10px;
        display: grid;
        grid-template-columns: 1fr auto 1fr;
        align-items: center;
        gap: 10px;
        color: #66776C;
        font-size: 12px;
    }}
    .biova-login-divider span {{
        height: 1px;
        background: {COLOR_BORDER};
    }}
    .biova-google-logo {{
        height: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
    }}
    .biova-header-user {{
        display:flex;
        align-items:center;
        gap:14px;
        height:64px;
        min-height:64px;
        max-height:64px;
        min-width:0;
        font-family:var(--biova-font) !important;
    }}
    .biova-header-user-text {{
        display:flex;
        flex-direction:column;
        justify-content:center;
        gap:2px;
        margin:0;
        min-width:0;
    }}
    .biova-header-avatar {{
        width:52px;
        height:52px;
        border-radius:50%;
        background:#858585;
        display:flex;
        align-items:center;
        justify-content:center;
        flex:0 0 52px;
    }}
    .biova-header-avatar img {{
        box-sizing:border-box;
        width:44px;
        height:44px;
        max-width:44px;
        max-height:44px;
        border-radius:50%;
        object-fit:cover;
        border:0;
        transition:transform 180ms ease, box-shadow 180ms ease;
    }}
    .biova-header-caption {{
        margin:0;
        font-size:14px;
        color:#2F302F;
        line-height:1.3;
        white-space:nowrap;
        overflow:hidden;
        text-overflow:ellipsis;
        font-family:var(--biova-font) !important;
    }}
    .biova-header-name {{
        margin:0;
        font-size:16px;
        font-weight:800;
        color:{COLOR_PRIMARY};
        line-height:1.2;
        overflow:hidden;
        text-overflow:ellipsis;
        white-space:nowrap;
        font-family:var(--biova-font) !important;
    }}
    .st-key-biova-header {{
        width:100%;
        box-sizing:border-box;
        min-height:66px;
        margin:0 auto 16px;
        padding:9px 20px;
        border:1px solid rgba(86,137,103,.16);
        border-radius:var(--biova-radius-small);
        background:linear-gradient(120deg, rgba(255,255,255,.82), rgba(187,221,156,.20));
        box-shadow:var(--biova-shadow-card);
        backdrop-filter:blur(8px);
    }}
    .stVerticalBlock.st-key-biova-header[data-testid="stVerticalBlock"] {{
        display:flex;
        flex-direction:row;
        flex-wrap:nowrap;
        align-items:center;
        justify-content:space-between;
        gap:12px;
    }}
    .stVerticalBlock.st-key-biova-header[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child {{
        box-sizing:border-box;
        display:flex;
        flex:1 1 auto;
        align-items:center;
        width:auto;
        height:48px;
        min-height:48px;
        max-height:48px;
        min-width:0;
        margin:0;
    }}
    .stVerticalBlock.st-key-biova-header[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child {{
        box-sizing:border-box;
        display:flex;
        flex:0 0 auto;
        align-items:center;
        justify-content:flex-end;
        width:max-content;
        height:48px;
        min-height:48px;
        max-height:48px;
        max-width:100%;
        min-width:0;
        margin:0;
    }}
    .st-key-biova-public-header {{
        width:100%;
        margin:0 auto 12px;
        gap:0;
    }}
    .st-key-biova-public-header [data-testid="stHorizontalBlock"] {{
        width:100%;
        align-items:center;
        justify-content:space-between;
        flex-wrap:nowrap !important;
    }}
    .st-key-biova-public-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {{
        flex:1 1 0% !important;
        min-width:0 !important;
    }}
    .st-key-biova-public-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
        flex:0 0 104px !important;
        width:104px !important;
        min-width:104px !important;
        align-items:center;
    }}
    .st-key-biova-public-header [data-testid="stElementContainer"] {{
        width:max-content !important;
        height:48px;
        flex:0 0 auto !important;
        display:flex;
        align-items:center;
    }}
    .st-key-biova-public-header [data-testid="stSegmentedControl"] {{
        width:104px;
        height:48px;
    }}
    .st-key-biova-public-header [data-testid="stSegmentedControl"] button {{
        box-sizing:border-box;
        width:48px !important;
        height:48px !important;
        min-height:48px !important;
        padding:0 !important;
    }}
    .st-key-biova-public-header [class*="st-key-biova_language_control_"] {{
        min-height:0;
        width:104px;
        min-width:104px;
    }}
    @media (hover:hover) and (pointer:fine) {{
        .biova-header-avatar img:hover {{
            transform:scale(1.04);
            box-shadow:0 3px 10px rgba(32,62,48,.18);
        }}
    }}
    .stVerticalBlock.st-key-biova-header-actions[data-testid="stVerticalBlock"] {{
        width:max-content;
        max-width:100%;
        min-width:0;
        flex:0 0 auto;
        height:48px;
        min-height:48px;
        max-height:48px;
        margin:0;
        display:flex;
        flex-direction:row;
        flex-wrap:nowrap;
        align-items:center;
        justify-content:flex-end;
        gap:8px;
    }}
    .st-key-biova-header-actions [data-testid="stElementContainer"] {{
        width:auto !important;
        box-sizing:border-box;
        height:48px;
        min-height:48px;
        max-height:48px;
        margin:0;
        flex:0 0 auto !important;
        display:flex !important;
        align-items:center !important;
        justify-content:center;
    }}
    .biova-header-stars {{
        box-sizing:border-box;
        height:52px;
        min-height:52px;
        max-height:52px;
        width:max-content;
        margin:0;
        border-radius:999px;
        padding:0 16px;
        display:inline-flex;
        align-items:center;
        justify-content:center;
        vertical-align:middle;
        gap:8px;
        background:transparent;
        border:0;
        box-shadow:none;
        font-weight:700;
        color:#111111;
        font-size:16px;
        white-space:nowrap;
        font-family:var(--biova-font) !important;
    }}
    .biova-header-stars .biova-icon--reward {{
        width:18px !important;
        height:18px !important;
        flex:0 0 18px;
        margin-right:0;
        filter:brightness(0);
    }}
    .biova-star-count {{
        display:inline-block;
        min-width:12px;
        text-align:center;
    }}
    .biova-star-count.is-changing {{
        animation:biovaStarPop 220ms ease-out;
    }}
    [class*="st-key-biova_language_control_"] {{
        width:104px;
        min-width:104px;
        margin-left:0;
    }}
    [class*="st-key-biova_language_control_"] [data-testid="stSegmentedControl"] {{
        width:104px;
        height:48px;
        min-height:48px;
        display:flex;
        gap:8px;
        border:0;
        border-radius:12px;
        background:transparent;
        box-shadow:none;
    }}
    [class*="st-key-biova_language_control_"] button {{
        box-sizing:border-box;
        flex:0 0 48px;
        width:48px;
        height:48px !important;
        min-height:48px !important;
        max-height:48px !important;
        padding:0 !important;
        margin:0 !important;
        border:1px solid #BFCFBA !important;
        border-radius:10px !important;
        background:#E8EFE3 !important;
        color:#203E30 !important;
        font-size:14px !important;
        font-weight:700 !important;
        line-height:1 !important;
        display:flex;
        align-items:center;
        justify-content:center;
        text-align:center !important;
        transition:
            background-color 220ms ease,
            color 220ms ease,
            border-color 220ms ease,
            box-shadow 220ms ease;
    }}
    [class*="st-key-biova_language_control_"] button[aria-pressed="true"],
    [class*="st-key-biova_language_control_"] button[aria-selected="true"],
    [class*="st-key-biova_language_control_"] button[data-selected="true"] {{
        border-color:#203E30 !important;
        background:#4A6648 !important;
        color:#FFFFFF !important;
        box-shadow:none;
    }}
    [class*="st-key-biova_language_control_"] [role="radiogroup"] {{
        width:104px;
        height:48px;
        display:flex;
        gap:8px;
    }}
    [class*="st-key-biova_language_control_"] [role="radio"] {{
        box-sizing:border-box;
        flex:0 0 48px;
        width:48px;
        height:48px !important;
        min-height:48px !important;
        max-height:48px !important;
        margin:0 !important;
        display:flex !important;
        align-items:center;
        justify-content:center;
        border:1px solid #BFCFBA !important;
        border-radius:10px !important;
        background:#E8EFE3 !important;
        color:#203E30 !important;
        font-size:14px !important;
        font-weight:700 !important;
        transition:
            background-color 220ms ease,
            color 220ms ease,
            border-color 220ms ease,
            box-shadow 220ms ease;
    }}
    [class*="st-key-biova_language_control_"] [role="radio"][aria-checked="true"] {{
        border-color:#203E30 !important;
        background:#4A6648 !important;
        color:#FFFFFF !important;
    }}
    [class*="st-key-biova_language_control_"] [role="radio"] p {{
        margin:0 !important;
        color:inherit !important;
        font-weight:700 !important;
        text-align:center !important;
    }}
    .st-key-biova-welcome-header {{
        width:100%;
        margin-bottom:16px;
    }}
    .st-key-biova-welcome-header [data-testid="stHorizontalBlock"] {{
        display:flex !important;
        flex-direction:row !important;
        flex-wrap:nowrap !important;
        align-items:center !important;
        justify-content:space-between;
    }}
    .st-key-biova-welcome-header [data-testid="stColumn"]:first-child {{
        flex:1 1 0% !important;
        min-width:0 !important;
    }}
    .st-key-biova-welcome-header [data-testid="stColumn"]:last-child {{
        flex:0 0 104px !important;
        width:104px !important;
        min-width:104px !important;
    }}
    @keyframes biovaStarPop {{
        0% {{ transform:scale(.88); }}
        70% {{ transform:scale(1.12); }}
        100% {{ transform:scale(1); }}
    }}
    @media (max-width:767px) {{
        .st-key-biova-header [data-testid="stHorizontalBlock"] {{
            align-items:center !important;
            gap:8px !important;
        }}
        .st-key-biova-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {{
            flex:1 1 auto !important;
            width:auto !important;
            min-width:0 !important;
        }}
        .st-key-biova-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            flex:0 0 max-content !important;
            width:max-content !important;
            max-width:100% !important;
            min-width:max-content !important;
        }}
        .st-key-biova-header {{
            min-height:58px;
            margin-bottom:16px;
            padding:7px 10px;
        }}
        .biova-header-avatar,
        .biova-header-avatar img {{
            width:44px !important;
            height:44px !important;
        }}
        .biova-header-name {{ font-size:15px; }}
        .biova-header-caption {{ font-size:12px; }}
        .biova-header-stars {{
            height:48px;
            padding:0 8px;
            gap:6px;
            font-size:14px;
        }}
        [class*="st-key-biova_language_control_"] {{
            width:104px;
            min-width:104px;
        }}
        [class*="st-key-biova_language_control_"] button {{
            box-sizing:border-box;
            width:48px !important;
            height:48px !important;
            min-height:48px !important;
            padding:0 !important;
        }}
    }}
    @media (max-width:380px) {{
        .st-key-biova-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            flex-basis:max-content !important;
            width:max-content !important;
            min-width:max-content !important;
        }}
        [class*="st-key-biova_language_control_"],
        [class*="st-key-biova_language_control_"] [data-testid="stSegmentedControl"],
        [class*="st-key-biova_language_control_"] [role="radiogroup"] {{
            width:88px;
            min-width:88px;
        }}
        [class*="st-key-biova_language_control_"] button,
        [class*="st-key-biova_language_control_"] [role="radio"] {{
            width:40px !important;
            flex-basis:40px !important;
        }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        .st-key-biova-header,
        .biova-star-count,
        .biova-header-avatar img,
        .st-key-biova-profile-card,
        .biova-profile-stat,
        .biova-profile-activity,
        [class*="st-key-biova_language_control_"] button {{
            animation:none !important;
            transition:none !important;
        }}
    }}
    .st-key-biova-header {{
        background:transparent !important;
        border:0 !important;
        box-shadow:none !important;
        padding:0 !important;
        margin:0 0 16px !important;
    }}
    .stVerticalBlock.st-key-biova-header[data-testid="stVerticalBlock"] {{
        display:block !important; width:100% !important; min-height:72px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-header {{
        position:relative !important; top:-45px !important;
    }}
    .biova-header-row {{
        display:flex !important; align-items:center !important; justify-content:space-between !important;
        gap:12px !important; width:min(740px, calc(100vw - 40px)) !important;
        max-width:740px !important; min-height:96px !important; padding-top:24px !important;
        margin:0 auto !important; box-sizing:border-box !important; position:relative !important; top:6px !important;
    }}
    .biova-header-avatar {{
        width:64px !important; height:64px !important; min-width:64px !important;
        overflow:hidden !important; border:0 !important; border-radius:50% !important; background:transparent !important;
    }}
    .biova-header-photo {{
        display:block !important; width:64px !important; height:64px !important;
        object-fit:cover !important; border:0 !important; border-radius:50% !important;
    }}
    .biova-header-user-text {{
        display:flex !important; flex-direction:column !important; justify-content:center !important;
        flex:1 1 auto !important; gap:2px !important; min-width:0 !important; overflow:hidden !important;
    }}
    .biova-header-caption {{
        display:block !important; color:#2F302F !important; font-size:14px !important;
        line-height:1.3 !important; white-space:nowrap !important;
    }}
    .biova-header-name {{
        display:block !important; color:#4A6648 !important; font-size:22px !important;
        font-weight:800 !important; line-height:1.25 !important; white-space:nowrap !important;
        overflow:hidden !important; text-overflow:ellipsis !important;
    }}
    .biova-header-stars {{
        flex:0 0 auto !important; display:flex !important; align-items:center !important;
        justify-content:center !important; gap:9px !important; width:max-content !important;
        min-width:0 !important; padding:0 !important; box-sizing:border-box !important;
        margin:0 clamp(16px, 5vw, 24px) 0 auto !important; border:0 !important; border-radius:0 !important;
        background:transparent !important; box-shadow:none !important;
        color:#111111 !important; white-space:nowrap !important;
    }}
    .biova-header-star-icon {{
        display:block !important; width:26px !important; height:26px !important; object-fit:contain !important;
    }}
    .biova-header-stars span {{
        display:block !important; color:#111111 !important; font-size:20px !important;
        font-weight:600 !important; line-height:1.3 !important;
    }}
    .stVerticalBlock.st-key-biova-header[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child {{
        box-sizing:border-box !important; display:block !important;
        flex:1 1 auto !important; width:100% !important; max-width:100% !important;
        min-width:0 !important;
    }}
    .biova-header-name {{ color:#4A6648 !important; font-size:22px; font-weight:800; line-height:1.25; }}
    .st-key-biova-home-nav {{ margin:0 0 16px !important; }}
    .st-key-biova-home-nav [data-testid="stHorizontalBlock"] {{
        display:flex !important; flex-wrap:nowrap !important; gap:6px !important; width:100%;
    }}
    .st-key-biova-home-nav [data-testid="stColumn"] {{
        min-width:0 !important; flex:1 1 0% !important; width:0 !important;
    }}
    .st-key-biova-home-nav [data-testid="stButton"] button,
    .st-key-home_nav_dashboard button,
    .st-key-home_nav_learn button,
    .st-key-home_nav_leaderboard button,
    .st-key-home_nav_profile button {{
	        width:100% !important; min-width:0 !important; min-height:44px !important;
	        padding:10px 10px !important;
	        border:0 !important;
	        border-radius:999px !important;
	        background:#F9F7EB !important;
	        color:#203E30 !important;
	        box-shadow:none !important;
	        font-size:15px !important;
	        font-weight:700 !important;
	        white-space:nowrap !important;
        transition:background-color .2s ease, color .2s ease, box-shadow .2s ease !important;
    }}
    .st-key-home_nav_dashboard [data-testid="stButton"] button[kind="primary"],
    .st-key-home_nav_learn [data-testid="stButton"] button[kind="primary"],
    .st-key-home_nav_leaderboard [data-testid="stButton"] button[kind="primary"],
    .st-key-home_nav_profile [data-testid="stButton"] button[kind="primary"] {{
        background:#4A6648 !important; color:#FFFFFF !important;
    }}
    @media (hover:hover) {{ .st-key-biova-home-nav [data-testid="stButton"] button:hover {{
        background:#4A6648 !important; color:#FFFFFF !important; box-shadow:0 0 9px rgba(74,102,72,.22) !important;
    }} }}
    .st-key-biova-home-nav [data-testid="stButton"] button:active {{
        background:#4A6648 !important; color:#FFFFFF !important; box-shadow:0 0 9px rgba(74,102,72,.22) !important;
    }}
    .biova-home-heading {{
        margin:0 0 16px;
        padding-top:0;
    }}
    .biova-home-heading h2 {{
        margin:0;
        font-size:clamp(20px, 6vw, 25px) !important;
        font-weight:800;
        line-height:1.2;
        letter-spacing:-.6px;
        white-space:nowrap;
    }}
    .biova-home-heading p {{
        margin:12px 0 0;
        color:#526258;
        font-size:16px !important;
        line-height:1.5;
    }}
    .st-key-biova-home-categories [data-testid="stHorizontalBlock"] {{
        align-items:stretch;
        gap:var(--biova-space-24) !important;
    }}
    .st-key-biova-home-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        min-width:0 !important;
        width:auto !important;
        flex:1 1 0% !important;
    }}
    .st-key-biova-learning-categories [data-testid="stHorizontalBlock"] {{
        align-items:stretch;
        gap:var(--biova-space-24) !important;
    }}
    .st-key-biova-learning-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        min-width:0 !important;
        width:50% !important;
        flex:1 1 0% !important;
    }}
    .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
        box-sizing:border-box;
        display:grid;
        grid-template-rows:minmax(124px,1fr) auto;
        align-items:stretch;
        min-width:0;
        width:100%;
        height:100%;
        min-height:0;
        row-gap:var(--biova-space-24);
        padding:var(--biova-space-30);
        border:1px solid rgba(86,137,103,.30);
        border-radius:var(--biova-radius-category-card);
        box-shadow:var(--biova-shadow-card);
        animation:biovaCardEntrance 350ms ease-out both;
        transition:transform 220ms ease, box-shadow 220ms ease;
    }}
    .st-key-home-card-hewan {{
        border-color:var(--biova-sage);
        background:linear-gradient(135deg,#EFF8DF 0%,#D8EDC1 100%);
    }}
    .st-key-home-card-tumbuhan {{
        border-color:#355D45;
        background:linear-gradient(135deg,#203E30 0%,#497D56 100%);
    }}
    .st-key-home-card-tumbuhan .biova-home-card__title h3 {{
        color:#FFF9EB;
    }}
    .st-key-home-card-tumbuhan .biova-home-card__title p {{
        color:rgba(255,249,235,.90);
    }}
    .st-key-home_explore_hewan div.stButton > button,
    .st-key-home_explore_tumbuhan div.stButton > button {{
        box-sizing:border-box;
        height:48px !important;
        min-height:48px !important;
        padding:0 16px !important;
        border:1px solid rgba(143,184,124,.72) !important;
        border-radius:12px !important;
        background:#FFF9EB !important;
        color:#203E30 !important;
        font-size:15px !important;
        font-weight:800 !important;
        white-space:normal !important;
        transition:transform 200ms ease, box-shadow 200ms ease, background-color 200ms ease, border-color 200ms ease !important;
    }}
    .st-key-home_explore_hewan div.stButton > button:hover,
    .st-key-home_explore_tumbuhan div.stButton > button:hover {{
        border-color:#568967 !important;
        background:#EFF8DF !important;
        box-shadow:0 4px 12px rgba(32,62,48,.10);
    }}
    .st-key-home_explore_hewan div.stButton > button:focus-visible,
    .st-key-home_explore_tumbuhan div.stButton > button:focus-visible {{
        outline:3px solid #203E30 !important;
        outline-offset:3px;
    }}
    .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child,
    .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child {{
        display:flex;
        align-items:center;
        min-width:0;
    }}
    .stVerticalBlock.st-key-home-card-actions-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-home-card-actions-tumbuhan[data-testid="stVerticalBlock"] {{
        display:flex;
        flex-direction:column;
        justify-content:flex-end;
        width:100%;
        min-width:0;
    }}
    .biova-home-card__head {{
        display:grid;
        grid-template-columns:124px minmax(0,1fr);
        align-items:stretch;
        gap:20px;
        min-width:0;
    }}
    .biova-home-card__illustration {{
        width:124px;
        height:124px;
        display:flex;
        align-items:center;
        justify-content:center;
        border:1px solid rgba(143,184,124,.35);
        border-radius:18px;
        background:rgba(255,249,235,.66);
    }}
    .st-key-home-card-tumbuhan .biova-home-card__illustration {{
        border-color:rgba(255,249,235,.24);
        background:rgba(255,249,235,.10);
    }}
    .biova-home-card__illustration img {{
        width:112px !important;
        height:112px !important;
        max-width:112px;
        max-height:112px;
        object-fit:contain;
        animation:biovaFloat 4.5s ease-in-out infinite;
    }}
    .biova-home-card__title {{
        min-width:0;
        box-sizing:border-box;
        display:grid;
        grid-template-columns:minmax(0,1fr);
        align-content:start;
        row-gap:var(--biova-space-12);
        padding-top:4px;
    }}
    .biova-home-card__title h3 {{
        margin:0;
        color:{COLOR_PRIMARY};
        font-size:22px !important;
        font-weight:800;
        line-height:1.2;
    }}
    .biova-home-card__title p {{
        margin:0;
        color:#526258;
        font-size:16px !important;
        line-height:1.5;
    }}
    .biova-page-heading {{
        margin:0 0 var(--biova-space-16);
    }}
    .biova-page-heading h2 {{
        margin:0;
        color:var(--biova-forest);
        font-size:28px !important;
        font-weight:800;
        line-height:1.25;
    }}
    .biova-page-heading p {{
        margin:var(--biova-space-8) 0 0;
        color:#526258;
        font-size:16px !important;
        line-height:1.55;
    }}
    .biova-selection-pill {{
        display:inline-flex;
        align-items:center;
        min-height:32px;
        margin:0 0 var(--biova-space-16);
        padding:4px 12px;
        border:1px solid rgba(86,137,103,.28);
        border-radius:999px;
        background:rgba(255,255,255,.66);
        color:var(--biova-forest);
        font-size:14px;
        font-weight:700;
        line-height:1.3;
    }}
    .stVerticalBlock.st-key-learn-card-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-learn-card-tumbuhan[data-testid="stVerticalBlock"] {{
        box-sizing:border-box;
        display:flex;
        flex-direction:column;
        height:100%;
        min-width:0;
        min-height:0;
        gap:var(--biova-space-24);
        padding:var(--biova-space-30);
        border:1px solid rgba(86,137,103,.28);
        border-radius:var(--biova-radius-category-card);
        box-shadow:var(--biova-shadow-card);
        color:var(--biova-forest);
    }}
    .st-key-learn-card-hewan {{
        background:linear-gradient(135deg,#EFF8DF 0%,#D8EDC1 100%);
    }}
    .st-key-learn-card-tumbuhan {{
        border-color:rgba(255,249,235,.24);
        background:linear-gradient(135deg,#203E30 0%,#497D56 100%);
        color:#FFF9EB;
    }}
    .stVerticalBlock.st-key-learn-actions-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-learn-actions-tumbuhan[data-testid="stVerticalBlock"] {{
        display:grid;
        grid-template-columns:minmax(0,1fr);
        grid-auto-rows:minmax(58px,auto);
        align-content:end;
        width:100%;
        row-gap:var(--biova-space-14);
        margin-top:auto;
    }}
    .biova-learn-card__header {{
        display:grid;
        grid-template-columns:124px minmax(0,1fr);
        align-items:center;
        gap:var(--biova-space-20);
        flex-shrink:0;
        min-height:124px;
    }}
    .biova-learn-card__illustration {{
        width:124px;
        height:124px;
        display:flex;
        align-items:center;
        justify-content:center;
        border-radius:var(--biova-radius-small);
        background:rgba(255,249,235,.72);
    }}
    .st-key-learn-card-tumbuhan .biova-learn-card__illustration {{
        background:rgba(255,249,235,.12);
    }}
    .biova-learn-card__illustration img {{
        width:112px !important;
        height:112px !important;
        object-fit:contain;
    }}
    .biova-learn-card__copy {{
        display:flex;
        flex-direction:column;
        gap:var(--biova-space-12);
        min-width:0;
        overflow-wrap:anywhere;
    }}
    .biova-learn-card__copy h3 {{
        margin:0;
        color:var(--biova-forest);
        font-size:22px !important;
        font-weight:800;
        line-height:1.25;
    }}
    .biova-learn-card__copy p {{
        margin:0;
        color:#40584A;
        font-size:15px !important;
        line-height:1.5;
    }}
    .st-key-learn-card-tumbuhan .biova-learn-card__copy h3,
    .st-key-learn-card-tumbuhan .biova-learn-card__copy p {{
        color:#FFF9EB;
    }}
    @media (min-width:768px) and (max-width:1023px) {{
        .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
            grid-template-rows:minmax(112px,1fr) auto;
            padding:24px;
        }}
        .biova-home-card__head {{
            grid-template-columns:112px minmax(0,1fr);
            gap:16px;
        }}
        .biova-home-card__illustration {{
            width:112px;
            height:112px;
        }}
        .biova-home-card__illustration img {{
            width:100px !important;
            height:100px !important;
        }}
        .stVerticalBlock.st-key-learn-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-learn-card-tumbuhan[data-testid="stVerticalBlock"] {{
            padding:24px;
        }}
        .biova-learn-card__header {{
            grid-template-columns:112px minmax(0,1fr);
            gap:16px;
            min-height:112px;
        }}
        .biova-learn-card__illustration {{
            width:112px;
            height:112px;
        }}
        .biova-learn-card__illustration img {{
            width:100px !important;
            height:100px !important;
        }}
    }}
    .st-key-learn-card-hewan div.stButton > button,
    .st-key-learn-card-tumbuhan div.stButton > button {{
        box-sizing:border-box;
        height:58px !important;
        min-height:58px !important;
        padding:8px 16px !important;
        border:1px solid rgba(143,184,124,.62) !important;
        border-radius:var(--biova-radius-button) !important;
        background:var(--biova-cream) !important;
        color:var(--biova-forest) !important;
        font-size:15px !important;
        font-weight:700 !important;
        line-height:1.2 !important;
        display:flex;
        align-items:center;
        justify-content:center;
        text-align:center;
        white-space:normal !important;
    }}
    .st-key-learn-card-hewan div.stButton > button:hover,
    .st-key-learn-card-tumbuhan div.stButton > button:hover {{
        border-color:var(--biova-leaf) !important;
        background:#E8F0D8 !important;
        color:var(--biova-forest) !important;
    }}
    @media (max-width:767px) {{
        .biova-home-heading {{ margin:0 0 8px; }}
        .biova-home-heading h2 {{ font-size:clamp(20px, 6vw, 25px) !important; }}
        .biova-page-heading h2 {{ font-size:25px !important; }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"],
        .st-key-biova-learning-categories [data-testid="stHorizontalBlock"] {{
            flex-wrap:wrap !important;
            gap:var(--biova-space-24) !important;
        }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
        .st-key-biova-learning-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            flex:none !important;
            width:100% !important;
        }}
        .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
            grid-template-rows:minmax(100px,auto) auto;
            height:auto;
            min-height:0;
            padding:20px;
        }}
        .biova-home-card__head {{
            grid-template-columns:100px minmax(0,1fr);
            gap:16px;
        }}
        .biova-home-card__illustration {{
            width:100px;
            height:100px;
        }}
        .biova-home-card__illustration img {{
            width:92px !important;
            height:92px !important;
        }}
        .biova-home-card__title h3 {{ font-size:21px !important; }}
        .biova-home-card__title p {{ font-size:15px !important; }}
        .stVerticalBlock.st-key-learn-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-learn-card-tumbuhan[data-testid="stVerticalBlock"] {{
            height:auto;
            min-height:0;
            padding:20px;
        }}
        .biova-learn-card__header {{
            grid-template-columns:100px minmax(0,1fr);
            min-height:100px;
            gap:16px;
        }}
        .biova-learn-card__illustration {{
            width:100px;
            height:100px;
        }}
        .biova-learn-card__illustration img {{
            width:92px !important;
            height:92px !important;
        }}
        .biova-learn-card__copy h3 {{ font-size:21px !important; }}
        .biova-learn-card__copy p {{ font-size:15px !important; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        .st-key-home-card-hewan,
        .st-key-home-card-tumbuhan,
        .st-key-home_explore_hewan button,
        .st-key-home_explore_tumbuhan button,
        .biova-home-card__illustration img {{
            animation:none !important;
            transition:none !important;
        }}
    }}
    .st-key-biova-profile-card {{
        display:flex !important; flex-direction:column !important; align-items:stretch !important;
        box-sizing:border-box; width:100% !important; min-width:0 !important;
        max-width:860px;
        margin:0 auto var(--biova-space-16);
        padding:20px;
        border:1px solid #4A6648;
        border-radius:24px;
        background:#E6E3D7;
        color:#263B28;
        box-shadow:0 4px 12px rgba(38,59,40,.06);
        animation:biovaProfileEnter 260ms ease-out both;
        transition:all .2s ease;
        gap:16px !important;
    }}
    .biova-profile-header-spacer {{ height:64px !important; width:100% !important; }}
    .st-key-biova-profile-top {{ width:100% !important; min-width:0 !important; margin:0 !important; }}
    .biova-profile-main {{
        text-align:left;
        margin:0 !important;
    }}
    .st-key-biova-profile-top [data-testid="stHorizontalBlock"] {{
        display:flex !important; flex-wrap:nowrap !important; align-items:center !important;
        justify-content:space-between !important; gap:10px !important; width:100% !important;
    }}
    .st-key-biova-profile-top [data-testid="stColumn"]:first-child {{
        flex:0 0 62px !important; width:62px !important; min-width:62px !important;
    }}
    .st-key-biova-profile-top [data-testid="stColumn"]:nth-child(2) {{
        flex:1 1 auto !important; width:auto !important; min-width:0 !important;
    }}
    .st-key-biova-profile-top [data-testid="stColumn"]:last-child {{
        flex:0 0 104px !important; width:104px !important; min-width:0 !important;
    }}
    .st-key-biova-profile-top [data-testid="stColumn"]:first-child [data-testid="stElementContainer"] {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:62px !important; min-width:62px !important;
    }}
    .st-key-biova-profile-top [data-testid="stColumn"]:nth-child(2) [data-testid="stElementContainer"] {{
        width:100% !important; min-width:0 !important;
    }}
    .biova-profile-avatar-wrap {{
        position:relative;
        width:124px;
        height:124px;
        margin:0 auto 6px;
    }}
    .biova-profile-avatar {{
        box-sizing:border-box;
        width:62px;
        height:62px;
        display:flex;
        align-items:center;
        justify-content:center;
        overflow:hidden;
        border:0;
        border-radius:50%;
        background:transparent;
        box-shadow:none;
    }}
    .biova-profile-avatar img {{
        display:block;
        width:100% !important;
        height:100% !important;
        border-radius:50%;
        object-fit:cover;
    }}
    .biova-profile-leaderboard {{
        box-sizing:border-box !important; width:100% !important; margin:18px 0 4px !important;
        padding:16px 14px 10px !important; border:1px solid #4A6648 !important;
        border-radius:22px !important; background:#E8E5D9 !important; color:#203E30 !important;
    }}
    .biova-profile-leaderboard h3 {{
        margin:0 0 12px !important; color:#203E30 !important; text-align:center !important;
        font-size:clamp(18px, 5vw, 23px) !important; font-weight:850 !important; line-height:1.2 !important;
    }}
    .biova-profile-leader-list {{ display:flex !important; flex-direction:column !important; width:100% !important; }}
    .biova-profile-leader-row {{
        box-sizing:border-box !important; display:grid !important;
        grid-template-columns:30px 44px minmax(0, 1fr) max-content !important;
        align-items:center !important; gap:10px !important; min-height:58px !important;
        padding:6px 2px !important; border-bottom:1px solid #C8D7C6 !important;
    }}
    .biova-profile-leader-row:last-child {{ border-bottom:0 !important; }}
    .biova-profile-leader-rank {{ color:#203E30 !important; font-size:17px !important; font-weight:750 !important; }}
    .biova-profile-leader-avatar {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:42px !important; height:42px !important; overflow:hidden !important;
        border:0 !important; border-radius:50% !important; background:#D8D8D3 !important;
        color:#4A6648 !important; font-size:13px !important; font-weight:750 !important;
    }}
    .biova-profile-leader-avatar img {{
        display:block !important; width:100% !important; height:100% !important;
        border:0 !important; border-radius:50% !important; object-fit:cover !important;
    }}
    .biova-profile-leader-name {{
        min-width:0 !important; overflow:hidden !important; color:#4A6648 !important;
        font-size:15px !important; font-weight:700 !important; text-overflow:ellipsis !important; white-space:nowrap !important;
    }}
    .biova-profile-leader-stars {{
        display:flex !important; align-items:center !important; gap:4px !important;
        color:#203E30 !important; font-size:15px !important; font-weight:750 !important;
    }}
    .biova-profile-leader-stars img {{ width:22px !important; height:22px !important; object-fit:contain !important; }}
    .biova-profile-main h2 {{
        display:block !important; margin:0 !important; padding:0 !important;
        color:#263B28 !important; font-size:clamp(18px, 5vw, 24px) !important;
        line-height:1.12 !important; overflow-wrap:anywhere;
    }}
    .st-key-biova-profile-top .biova-profile-email {{
        display:block !important; margin:1px 0 0 !important; padding:0 !important;
        position:static !important; color:#526258 !important;
        font-size:clamp(10px, 3vw, 13px) !important; line-height:1.25 !important;
        overflow:hidden !important; text-overflow:ellipsis !important; white-space:nowrap !important;
    }}
    .st-key-profile_photo_edit_toggle div.stButton > button {{
        position:relative !important; top:7px !important;
        width:100% !important;
        min-height:38px !important; height:38px !important;
        padding:4px 5px !important;
        border:1px solid #4A6648 !important;
        border-radius:999px !important;
        background:#4A6648 !important;
        color:#F9F7EB !important;
        font-size:11px !important; font-weight:750 !important; line-height:1 !important;
        white-space:nowrap !important;
    }}
    .st-key-profile_photo_edit_toggle div.stButton > button p {{
        margin:0 !important; text-align:center !important; line-height:1.15 !important;
        font-size:11px !important; white-space:nowrap !important;
        overflow:visible !important; text-overflow:clip !important;
    }}
    .st-key-biova-profile-photo-editor {{
        width:100%;
        max-width:640px;
        margin:0 auto;
        padding:var(--biova-space-16);
        border:1px solid #4A6648;
        border-radius:16px;
        background:#E6E3D7;
        color:#263B28;
        transition:all .2s ease;
    }}
    .st-key-biova-profile-photo-editor [data-testid="stImage"] {{
        display:flex !important; justify-content:center !important; width:100% !important;
    }}
    .st-key-biova-profile-photo-editor [data-testid="stImage"] img {{
        max-width:min(256px, 100%) !important; height:auto !important;
        border-radius:16px !important; object-fit:cover !important;
    }}
    .st-key-biova-profile-upload-control {{ margin-top:18px !important; }}
    .biova-profile-stats,
    .biova-profile-activity {{
        max-width:860px;
        margin:0 auto var(--biova-space-16);
    }}
    .biova-profile-stat-grid {{
        display:grid;
        grid-template-columns:minmax(0,1fr);
        gap:16px;
    }}
    .biova-profile-stat {{
        position:relative;
        top:3px;
        box-sizing:border-box;
        min-width:0;
        width:100%;
        min-height:58px;
        display:flex;
        align-items:center;
        justify-content:flex-start;
        margin-top:12px !important;
        padding:6px 54px 6px 72px;
        border:0;
        border-radius:999px;
        background:#F9F7EB;
        box-shadow:none;
        animation:biovaProfileEnter 260ms ease-out both;
        transition:all .2s ease;
    }}
    .biova-profile-stat__icon {{
        position:absolute;
        left:22px;
        width:36px;
        height:36px;
        flex:0 0 36px;
        display:flex;
        align-items:center;
        justify-content:center;
        border:0;
        border-radius:0;
        background:transparent;
        transition:all .2s ease;
    }}
    .biova-profile-stat__icon img {{
        width:30px !important;
        height:30px !important;
        object-fit:contain !important;
    }}
    .biova-profile-stat__copy {{
        position:absolute !important;
        left:72px !important;
        min-width:0 !important;
        display:flex !important;
        flex-direction:row !important;
        align-items:center !important;
        justify-content:flex-start !important;
    }}
    .biova-profile-stat__copy span {{
        color:#263B28;
        font-size:14px;
        font-weight:700;
        line-height:1.25;
        overflow-wrap:anywhere;
    }}
    .biova-profile-stat__copy strong {{
        color:#263B28;
        font-size:25px;
        line-height:1.05;
        overflow-wrap:anywhere;
    }}
    .st-key-btn_logout div.stButton > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:flex-start !important; width:100% !important; min-height:58px !important;
        margin-top:24px !important; margin-bottom:4px !important;
        padding:10px 18px 10px 72px !important; border:0 !important; border-radius:999px !important;
        background:#F8E1E1 !important; color:#263B28 !important;
        font-size:25px !important; font-weight:800 !important;
        text-align:left !important; box-shadow:none !important;
    }}
    .st-key-btn_logout div.stButton > button::before {{
        content:""; position:absolute !important; left:22px !important; top:50% !important;
        width:24px !important; height:24px !important; transform:translateY(-50%) !important;
        background:center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23E65D5D' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M13 4h6v16h-6'/%3E%3Cpath d='M3 12h12m-4-4 4 4-4 4'/%3E%3C/svg%3E") !important;
    }}
    .st-key-btn_logout div.stButton > button p {{
        position:absolute !important; left:72px !important; top:50% !important;
        width:calc(100% - 88px) !important; margin:0 !important;
        transform:translateY(-50%) !important; text-align:left !important;
    }}
    .biova-profile-activity {{
        box-sizing:border-box;
        padding:16px;
        border:1px solid #4A6648;
        border-radius:20px;
        background:#E6E3D7;
        box-shadow:0 4px 12px rgba(38,59,40,.06);
        animation:biovaProfileEnter 260ms ease-out both;
        transition:all .2s ease;
    }}
    .biova-profile-activity__heading {{
        display:flex;
        align-items:center;
        gap:8px;
        margin-bottom:12px;
    }}
    .biova-profile-activity__heading h3 {{
        margin:0;
        color:#263B28;
        font-size:22px;
        font-weight:850;
    }}
    .biova-profile-activity__items {{
        display:grid;
        grid-template-columns:repeat(3,minmax(0,1fr));
        gap:var(--biova-space-8);
    }}
    .biova-profile-activity__item {{
        min-width:0;
        display:flex;
        align-items:center;
        gap:8px;
        padding:var(--biova-space-8);
        border:1px solid rgba(74,102,72,.5);
        border-radius:14px;
        background:#F9F7EB;
        transition:all .2s ease;
    }}
    .biova-profile-activity__item span {{
        min-width:0;
        flex:1 1 auto;
        color:#526258;
        font-size:13px;
        line-height:1.35;
        overflow-wrap:anywhere;
    }}
    .biova-profile-activity__item strong {{
        flex:0 0 auto;
        color:#263B28;
        font-size:14px;
    }}
    @media (hover:hover) and (pointer:fine) {{
        .st-key-biova-profile-card:hover,
        .biova-profile-stat:hover,
        .biova-profile-activity:hover {{
            border-color:#4A6648 !important;
            box-shadow:0 0 12px rgba(74,102,72,.32) !important;
            transform:translateY(-2px);
        }}
        .biova-profile-activity__item:hover {{
            border-color:#4A6648 !important;
            box-shadow:0 0 10px rgba(74,102,72,.24) !important;
        }}
    }}
    .st-key-biova-profile-card:active,
    .biova-profile-stat:active,
    .biova-profile-activity:active {{ transform:scale(.99); }}
    @keyframes biovaProfileEnter {{
        from {{ opacity:0; transform:translateY(6px); }}
        to {{ opacity:1; transform:translateY(0); }}
    }}
    @media (max-width:767px) {{
        [data-testid="stHorizontalBlock"] {{
            flex-wrap:wrap;
        }}
        .st-key-biova-profile-card {{
            padding:14px !important;
            border-radius:20px !important;
        }}
        .biova-profile-avatar {{
            width:62px;
            height:62px;
        }}
        .st-key-biova-profile-photo-editor {{
            padding:10px;
        }}
        .biova-profile-stats,
        .biova-profile-activity {{
            margin-bottom:var(--biova-space-12);
        }}
        .biova-profile-stat-grid {{
            grid-template-columns:1fr;
            gap:var(--biova-space-8);
        }}
        .biova-profile-stat {{
            padding:var(--biova-space-12) var(--biova-space-16);
            border-radius:999px;
        }}
        .biova-profile-activity {{
            padding:var(--biova-space-16);
        }}
        .biova-profile-activity__items {{
            grid-template-columns:1fr;
            gap:var(--biova-space-8);
        }}
    }}
    @media (max-width:360px) {{
        .st-key-biova-profile-card {{ padding:10px !important; }}
        .st-key-biova-profile-top [data-testid="stColumn"]:first-child {{
            flex-basis:50px !important; width:50px !important; min-width:50px !important;
        }}
        .st-key-biova-profile-top [data-testid="stColumn"]:last-child {{
            flex-basis:88px !important; width:88px !important;
        }}
        .st-key-biova-profile-top [data-testid="stColumn"]:first-child [data-testid="stElementContainer"] {{
            width:50px !important; min-width:50px !important;
        }}
        .biova-profile-avatar {{ width:50px !important; height:50px !important; }}
        .st-key-profile_photo_edit_toggle div.stButton > button {{
            padding:5px !important; font-size:9px !important;
        }}
        .biova-profile-stat {{ gap:10px !important; padding:6px 10px 6px 60px !important; }}
        .biova-profile-stat__icon {{ width:40px !important; height:40px !important; flex-basis:40px !important; }}
        .biova-profile-stat__copy {{ left:60px !important; }}
        .st-key-btn_logout div.stButton > button {{ padding-left:60px !important; }}
        .st-key-btn_logout div.stButton > button p {{
            left:60px !important; width:calc(100% - 72px) !important;
        }}
    }}
    .st-key-biova-material-collection [data-testid="stHorizontalBlock"] {{
        flex-wrap:wrap !important;
        gap:var(--biova-space-20) !important;
    }}
    .st-key-biova-material-collection [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        min-width:0 !important;
    }}
    [class*="st-key-collection-card-"] > [data-testid="stVerticalBlock"] {{
        align-items:center;
        gap:8px;
    }}
    [class*="st-key-collection-card-"] [data-testid="stIFrame"] {{
        width:100% !important;
        border:0 !important;
    }}
    [class*="st-key-collection-card-"] div.stButton > button {{
        min-height:46px !important;
        padding:8px 14px !important;
        font-size:14px !important;
    }}
    @media (min-width:768px) and (max-width:1024px) {{
        .st-key-biova-material-collection [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            flex:0 0 calc(50% - 10px) !important;
            width:calc(50% - 10px) !important;
        }}
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child,
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            display:none !important;
        }}
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2),
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {{
            flex:0 0 calc(50% - 10px) !important;
            width:calc(50% - 10px) !important;
        }}
    }}
    @media (max-width:767px) {{
        .st-key-biova-material-collection [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            flex:0 0 100% !important;
            width:100% !important;
        }}
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child,
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            display:none !important;
        }}
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2),
        .st-key-biova-material-row-last [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {{
            flex:0 0 100% !important;
            width:100% !important;
        }}
    }}
    .biova-nature-card {{
        min-height:210px;
        height:100%;
        box-sizing:border-box;
        text-align:center;
        padding:16px 12px;
        margin-bottom:8px;
        border:1.5px solid {COLOR_BORDER};
        border-radius:20px;
        background:linear-gradient(145deg,#FFFFFF,#F1F6E8);
        box-shadow:0 4px 12px rgba(32,62,48,.06);
        transition:transform 220ms ease, box-shadow 220ms ease, border-color 220ms ease;
    }}
    .biova-nature-card.active {{
        border-color:{COLOR_SECONDARY};
        background:linear-gradient(145deg,#FFFFFF,#EAF3DF);
    }}
    .biova-nature-card-icon {{
        height:96px;
        display:flex;
        align-items:center;
        justify-content:center;
        margin-bottom:6px;
    }}
    .biova-nature-card-title {{
        min-height:44px;
        color:{COLOR_PRIMARY};
        font-size:15px;
        font-weight:900;
        line-height:1.35;
    }}
    .biova-nature-card-badge {{
        color:#66776C;
        font-size:12px;
        margin-top:5px;
    }}
    [data-testid="stMainBlockContainer"],
    [data-testid="stVerticalBlock"] {{
        animation: biova-page-enter 300ms ease-out both;
    }}
    @keyframes biova-page-enter {{
        from {{ opacity:0; transform:translateY(8px); }}
        to {{ opacity:1; transform:translateY(0); }}
    }}
    @media (hover:hover) and (pointer:fine) {{
        .biova-nature-card:hover {{
            transform:translateY(-4px) scale(1.01);
            border-color:#568967;
            box-shadow:0 10px 22px rgba(32,62,48,.12);
        }}
    }}
    .stTextInput [data-testid="stTextInputRootElement"] {{
        min-height: 50px !important;
    }}
    .stTextInput input {{
        min-height: 48px !important;
        font-size: 15px !important;
    }}
    [data-testid="stForm"] [data-testid="InputInstructions"] {{
        display: none !important;
    }}
    .st-key-btn_google_login button {{
        position: relative !important;
        background: #FFFFFF !important;
        color: {COLOR_PRIMARY} !important;
        border: 1.5px solid {COLOR_BORDER} !important;
        border-radius: 14px !important;
        box-shadow: none !important;
        padding-left: 52px !important;
    }}
    .st-key-btn_google_login button::before {{
        content: "G";
        position: absolute;
        left: 22px;
        top: 50%;
        transform: translateY(-50%);
        width: 20px;
        height: 20px;
        display:flex;
        align-items:center;
        justify-content:center;
        border-radius:50%;
        background:
            conic-gradient(#4285F4 0 25%, #34A853 25% 50%, #FBBC05 50% 75%, #EA4335 75%);
        color:#FFFFFF;
        font-family:Arial,sans-serif;
        font-size:13px;
        font-weight:800;
        box-shadow: inset 0 0 0 5px #FFFFFF;
    }}

    .biova-lesson-heading {{
        margin: 4px 0 12px;
        text-align:center;
    }}
    .biova-lesson-heading span {{
        color:{COLOR_SECONDARY};
        font-size:12px;
        font-weight:800;
        letter-spacing:.8px;
        text-transform:uppercase;
    }}
    .biova-lesson-heading h2 {{
        margin:2px 0 0;
        color:{COLOR_PRIMARY};
        font-size:22px;
    }}
    .biova-detail-heading {{
        min-height:48px;
    }}
    .biova-detail-heading span {{
        color:{COLOR_SECONDARY};
        font-size:12px;
        font-weight:900;
        letter-spacing:.6px;
    }}
    .biova-detail-heading h2 {{
        margin:2px 0 0;
        color:{COLOR_PRIMARY};
        font-size:21px;
    }}
    @keyframes biovaCardEntrance {{
        from {{ opacity:0; transform:translateY(8px); }}
        to {{ opacity:1; transform:translateY(0); }}
    }}
    @keyframes biovaFloat {{
        0%,100% {{ transform:translateY(0); }}
        50% {{ transform:translateY(-3px); }}
    }}
    @media (max-width: 767px) {{
        .block-container {{
            padding-top: 16px !important;
            padding-right: 16px !important;
            padding-bottom: 40px !important;
            padding-left: 16px !important;
        }}
        .biova-card {{
            padding: 16px;
            margin-bottom: 12px;
            border-radius: 18px;
        }}
        .st-key-biova-back-navigation {{
            margin-bottom: 4px;
        }}
        .st-key-biova-back-navigation [data-testid="stHorizontalBlock"] {{
            gap: 8px !important;
        }}
        .biova-icon-input {{ width:20px !important; height:20px !important; }}
        .biova-icon-nav {{ width:24px !important; height:24px !important; }}
        .biova-icon-category {{ width:56px !important; height:56px !important; }}
        .biova-icon-result {{ width:88px !important; height:88px !important; }}
        .biova-icon-medal {{ width:28px !important; height:28px !important; }}
        .biova-mascot {{ width:180px; }}
        .block-container {{
            padding-left: 16px !important;
            padding-right: 16px !important;
        }}
        .biova-welcome-copy {{
            text-align: left;
            margin: 0 auto;
            width: 100%;
            max-width: 314px;
            padding: 0;
        }}
        .biova-kicker,
        .biova-welcome-copy p {{
            display: none;
        }}
        .biova-mobile-greeting {{
            display: block;
            color: #294332;
            font-size: 20px;
            line-height: 1.25;
            margin-top: 2px;
        }}
        .biova-welcome-copy h1 {{
            font-size: 29px;
            line-height: 1.12;
            margin: 0;
        }}
        .biova-welcome-copy h2 {{
            font-size: 29px;
            line-height: 1.12;
            margin: 0;
        }}
        .biova-welcome-copy p {{
            font-size: 13px;
            line-height: 1.4;
            margin: 0 auto 12px;
        }}
        .st-key-btn_welcome_login,
        .st-key-btn_welcome_register {{
            width: 100%;
            margin: 0;
        }}
        .biova-login-mascot {{
            margin:0 0 8px;
        }}
        .biova-login-mascot__image {{
            width:92px !important;
            height:92px !important;
        }}
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] {{
            position: relative;
            min-height: calc(100svh - 106px);
            flex-direction: column;
            justify-content: space-between;
            gap: 0 !important;
        }}
                .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {{
            order: 2;
            position: relative;
            flex: none !important;
            width: 100% !important;
            min-width: 0 !important;
            min-height: 0;
            margin-top: auto;
            overflow: visible;
            display: block;
            padding-top: 16px;
            margin-left: -16px;
            width: calc(100% + 32px) !important;
        }}
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child [data-testid="stElementContainer"] {{
            position: static;
            width: 100% !important;
        }}
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child img {{
            display: block;
            width: 100% !important;
            height: auto !important;
            max-width: 100%;
            margin: 0 auto;
            object-fit: contain;
        }}
        .st-key-biova-welcome-content .biova-welcome-mascot {{
            width: 100vw;
            max-width: none;
            aspect-ratio: 390 / 277;
            max-height: none;
            top: 24px;
        }}
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            order: 1;
            flex: 0 0 auto !important;
            width: 100% !important;
            min-width: 0 !important;
            padding-top: clamp(90px, 14svh, 120px);
        }}
    }}
    @media (min-width: 1024px) {{
        .st-key-biova-welcome-content {{
            min-height: calc(100vh - 112px);
            justify-content: center;
        }}
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] {{
            align-items: center !important;
            gap: clamp(32px, 5vw, 72px) !important;
        }}
        .biova-welcome-mascot,
        .biova-welcome-mascot img {{
            width: clamp(320px, 34vw, 420px);
        }}
        .biova-welcome-copy {{
            max-width: 560px;
        }}
        .biova-welcome-copy h1 {{
            font-size: clamp(42px, 3.2vw, 52px) !important;
            line-height: 1.12 !important;
        }}
        .biova-welcome-copy h2 {{
            font-size: clamp(22px, 2vw, 28px) !important;
            line-height: 1.3;
        }}
        .biova-welcome-copy p {{
            font-size: 18px !important;
        }}
        .st-key-btn_welcome_login div.stButton > button,
        .st-key-btn_welcome_register div.stButton > button {{
            min-height: 54px !important;
            font-size: 16px !important;
        }}
    }}

    /* ===== MOBILE WELCOME FRAME ON EVERY SCREEN SIZE ===== */
    [data-testid="stHeaderActionElements"] {{
        display: none !important;
    }}
    .stMarkdown h1,
    .stMarkdown h2,
    .stMarkdown h3,
    .stMarkdown h4,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {{
        line-height: 1.12 !important;
    }}
    .st-key-biova-welcome-header {{
        display: none !important;
    }}
    .st-key-biova-welcome-content {{
        width: min(390px, 100%) !important;
        max-width: 390px !important;
        min-height: calc(100svh - 32px) !important;
        margin: 0 auto !important;
        padding: 0 !important;
    }}
    .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
        align-items: stretch !important;
        justify-content: flex-start !important;
        gap: 0 !important;
        min-height: calc(100svh - 32px) !important;
    }}
    .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        width: 100% !important;
        max-width: 100% !important;
        min-width: 0 !important;
        flex: none !important;
    }}
    .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
        order: 1 !important;
        padding: 120px 24px 0 !important;
    }}
    .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {{
        order: 2 !important;
        margin-top: auto !important;
        padding: 0 !important;
        overflow: visible !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-copy {{
        width: 100% !important;
        max-width: 314px !important;
        margin: 0 auto !important;
        text-align: left !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-copy .biova-kicker,
    .st-key-biova-welcome-content .biova-welcome-copy > p {{
        display: none !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-copy h1,
    .st-key-biova-welcome-content .biova-welcome-copy h2 {{
        color: {COLOR_PRIMARY} !important;
        font-size: 28px !important;
        line-height: 1.12 !important;
        letter-spacing: -0.3px !important;
        margin: 0 0 4px !important;
        text-align: left !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-copy h2 {{
        color: {COLOR_SECONDARY} !important;
        font-size: 22px !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        white-space: nowrap !important;
    }}
    .st-key-biova-welcome-content .biova-mobile-greeting {{
        display: block !important;
        color: {COLOR_PRIMARY} !important;
        font-size: 20px !important;
        line-height: 1.25 !important;
        margin: 8px 0 0 !important;
        text-align: left !important;
    }}
    .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child > [data-testid="stVerticalBlock"] {{
        gap: 0 !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login,
    .st-key-biova-welcome-content .st-key-btn_welcome_register {{
        width: 100% !important;
        max-width: 314px !important;
        margin: 12px auto 0 !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login {{
        margin-top: 24px !important;
    }}
    /* Tombol Masuk/Daftar selalu di atas maskot (maskot position: fixed). */
    .st-key-biova-welcome-content .st-key-btn_welcome_login,
    .st-key-biova-welcome-content .st-key-btn_welcome_register {{
        position: relative !important;
        z-index: 3 !important;
    }}
    /* Layar pendek (laptop/bingkai HP): naikkan teks agar tombol tidak tertutup maskot. */
    @media (max-height: 760px) {{
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            padding-top: 40px !important;
        }}
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login :is(div.stButton, [data-testid="stButton"]) > button,
    .st-key-biova-welcome-content .st-key-btn_welcome_register :is(div.stButton, [data-testid="stButton"]) > button {{
        min-height: 58px !important;
        border-radius: 16px !important;
        font-size: 28px !important;
        font-weight: 900 !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login :is(div.stButton, [data-testid="stButton"]) > button {{
        background: #4A6648 !important;
        color: {COLOR_WHITE} !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_register :is(div.stButton, [data-testid="stButton"]) > button {{
        background: transparent !important;
        color: {COLOR_PRIMARY} !important;
        border: 1px solid {COLOR_SECONDARY} !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-mascot {{
        position: fixed !important;
        left: 50% !important;
        bottom: -20px !important;
        translate: -50% 0 !important;
        width: 430px !important;
        max-width: calc(100vw + 40px) !important;
        height: 230px !important;
        aspect-ratio: auto !important;
        top: auto !important;
        margin: 0 !important;
        overflow: hidden !important;
        align-items: flex-start !important;
        animation: none !important;
        z-index: 2 !important;
    }}
    .st-key-biova-welcome-content .biova-welcome-mascot img {{
        width: 100% !important;
        height: auto !important;
        object-fit: contain !important;
        transform: translateY(18px) !important;
    }}

    /* ===== GLOBAL BUTTON INTERACTION ===== */
    div.stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button,
    button[data-testid^="baseButton-"] {{
        transition: filter 0.2s ease, box-shadow 0.2s ease !important;
    }}
    div.stButton > button:hover,
    .stFormSubmitButton > button:hover,
    .stDownloadButton > button:hover,
    button[data-testid^="baseButton-"]:hover {{
        filter: brightness(1.06) !important;
        box-shadow: 0 0 0 1px rgba(86, 137, 103, 0.22),
                    0 0 10px rgba(86, 137, 103, 0.28) !important;
    }}
    div.stButton > button:active,
    .stFormSubmitButton > button:active,
    .stDownloadButton > button:active,
    button[data-testid^="baseButton-"]:active {{
        filter: brightness(0.94) !important;
        box-shadow: 0 0 0 1px rgba(86, 137, 103, 0.28),
                    0 0 8px rgba(86, 137, 103, 0.34) !important;
    }}

    /* Welcome actions: filled primary and outlined secondary */
    .st-key-biova-welcome-content .st-key-btn_welcome_login :is(div.stButton, [data-testid="stButton"]) > button {{
        background: #4A6648 !important;
        color: {COLOR_WHITE} !important;
        border: 1.8px solid #4A6648 !important;
        font-size: 34px !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_register :is(div.stButton, [data-testid="stButton"]) > button {{
        background: {COLOR_CARD} !important;
        color: {COLOR_PRIMARY} !important;
        border: 1.8px solid {COLOR_SECONDARY} !important;
        font-size: 34px !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login :is(div.stButton, [data-testid="stButton"]) > button:hover {{
        background: #3F5A40 !important;
        color: {COLOR_WHITE} !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_register :is(div.stButton, [data-testid="stButton"]) > button:hover {{
        background: {COLOR_SECONDARY} !important;
        color: {COLOR_WHITE} !important;
        border-color: {COLOR_SECONDARY} !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_login :is(div.stButton, [data-testid="stButton"]) > button:active {{
        background: #3F5A40!important;
        color: {COLOR_WHITE} !important;
        border-color: #344C36 !important;
    }}
    .st-key-biova-welcome-content .st-key-btn_welcome_register :is(div.stButton, [data-testid="stButton"]) > button:active {{
        background: #4A6648 !important;
        color: {COLOR_WHITE} !important;
        border-color: {COLOR_PRIMARY} !important;
    }}

    /* ===== FIGMA LOGIN LAYOUT ===== */
    .stApp:has(.biova-login-page-marker),
    .stApp:has(.biova-login-page-marker) [data-testid="stAppViewContainer"] {{
        background: #E1E2DD !important;
    }}
    .stApp:has(.biova-login-page-marker) [data-testid="stMainBlockContainer"] {{
        width: min(390px, 100%) !important;
        max-width: 390px !important;
        margin: 0 auto !important;
        padding-top: 22px !important;
        font-family: "Plus Jakarta Sans", sans-serif !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-mascot,
    .stApp:has(.biova-login-page-marker) .biova-auth-heading,
    .stApp:has(.biova-login-page-marker) .st-key-login_form {{
        animation: biova-login-fade-in .45s ease-out both !important;
        font-family: "Plus Jakarta Sans", sans-serif !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back {{
        position: relative !important;
        z-index: 5 !important;
        height: 42px !important;
        margin: 0 0 -42px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button {{
        width: 52px !important;
        height: 52px !important;
        min-height: 52px !important;
        padding: 0 !important;
        border: 0 !important;
        border-radius: 50% !important;
        background: rgba(249,247,235,.72) !important;
        color: #558B65 !important;
        font-family: Arial, sans-serif !important;
        font-size: 50px !important;
        line-height: 1 !important;
        font-weight: 700 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button p {{
        font-size: 48px !important;
        width: 48px !important;
        height: 48px !important;
        line-height: 1 !important;
        font-weight: 700 !important;
        color: #4A6648 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button span {{
        font-size: 48px !important;
        width: 48px !important;
        height: 48px !important;
        line-height: 1 !important;
        font-weight: 700 !important;
        color: #4A6648 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button svg {{
        font-size: 48px !important;
        width: 48px !important;
        height: 48px !important;
        line-height: 1 !important;
        font-weight: 700 !important;
        color: #4A6648 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button:hover {{
        background: #F9F7EB !important;
        color: #203E30 !important;
        box-shadow: 0 0 0 1px rgba(74,102,72,.22), 0 0 10px rgba(74,102,72,.22) !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-mascot {{
        margin: 14px auto -4px !important;
        transform: translateY(10px) !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-mascot__image {{
        width: 170px !important;
        height: 170px !important;
        object-fit: contain !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-auth-heading {{
        margin: 0 auto 18px !important;
        text-align: center !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-auth-heading h2 {{
        margin: 0 0 4px !important;
        padding: 0 !important;
        font-size: 30px !important;
        line-height: 1.15 !important;
        font-weight: 800 !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-auth-heading p {{
        margin: 0 !important;
        padding: 0 !important;
        font-size: 16px !important;
        line-height: 1.25 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form {{
        width: 100% !important;
        margin: 0 auto !important;
        padding: 42px 27px 44px !important;
        background: #F9F7EB !important;
        border-radius: 40px !important;
        box-sizing: border-box !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stForm"],
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stVerticalBlock"] {{
        background: #F9F7EB !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stTextInput"] {{
        margin: 0 0 14px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stTextInput"] input {{
        min-height: 56px !important;
        padding: 0 20px !important;
        border: 0 !important;
        border-radius: 18px !important;
        background: #FFFDF8 !important;
        box-shadow: none !important;
        font-family: "Plus Jakarta Sans", sans-serif !important;
        font-size: 16px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form .st-key-btn_google_login,
    .stApp:has(.biova-login-page-marker) .st-key-login_form .st-key-login_submit {{
        width: 100% !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login {{
        margin: 0 auto !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button {{
        min-height: 50px !important;
        border: 1.5px solid #558B65 !important;
        border-radius: 999px !important;
        background: transparent !important;
        color: #294332 !important;
        font-size: 17px !important;
        font-weight: 500 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button::before {{
        content: "G";
        display: inline-block;
        margin-right: 10px;
        color: #4285F4;
        font-size: 25px;
        font-weight: 800;
        line-height: 1;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-divider {{
        height: auto !important;
        margin: 4px auto 8px !important;
        display: block !important;
        color: #294332 !important;
        font-size: 16px !important;
        text-align: center !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-divider span {{
        display: none !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_submit {{
        margin-top: 28px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button {{
        min-height: 68px !important;
        border: 0 !important;
        border-radius: 18px !important;
        background: #4A6648 !important;
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
        font-size: 34px !important;
        font-weight: 800 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stButton"] > button,
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stFormSubmitButton"] > button,
    .stApp:has(.biova-login-page-marker) .st-key-login_form .stFormSubmitButton > button {{
        transition: filter .2s ease, box-shadow .2s ease, background-color .2s ease !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stButton"] > button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stFormSubmitButton"] > button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-login_form .stFormSubmitButton > button:hover {{
        filter: brightness(1.08) !important;
        box-shadow: 0 0 0 1px rgba(74,102,72,.24), 0 0 12px rgba(74,102,72,.28) !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stButton"] > button:active,
    .stApp:has(.biova-login-page-marker) .st-key-login_form [data-testid="stFormSubmitButton"] > button:active,
    .stApp:has(.biova-login-page-marker) .st-key-login_form .stFormSubmitButton > button:active {{
        filter: brightness(.94) !important;
        box-shadow: 0 0 0 1px rgba(74,102,72,.32), 0 0 9px rgba(74,102,72,.34) !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login [data-testid="stFormSubmitButton"] > button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:hover {{
        background: #EEF5EC !important;
        color: #294332 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login [data-testid="stFormSubmitButton"] > button:active,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:active {{
        background: #DCEBDD !important;
        color: #294332 !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_submit [data-testid="stFormSubmitButton"] > button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:hover {{
        background: #3F5A40 !important;
        background-color: #3F5A40 !important;
        color: #FFFFFF !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-login_submit [data-testid="stFormSubmitButton"] > button:active,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:active {{
        background: #344C36 !important;
        background-color: #344C36 !important;
        color: #FFFFFF !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_form {{
        width: 100% !important;
        margin: 0 auto !important;
        padding: 42px 27px 44px !important;
        background: #F9F7EB !important;
        border-radius: 40px !important;
        box-sizing: border-box !important;
        animation: biova-login-fade-in .45s ease-out both !important;
        font-family: "Plus Jakarta Sans", sans-serif !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_form [data-testid="stForm"],
    .stApp:has(.biova-login-page-marker) .st-key-register_form [data-testid="stVerticalBlock"] {{
        background: #F9F7EB !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_form [data-testid="stTextInput"] {{
        margin: 0 0 14px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_form [data-testid="stTextInput"] input {{
        min-height: 56px !important;
        padding: 0 20px !important;
        border: 0 !important;
        border-radius: 18px !important;
        background: #FFFDF8 !important;
        box-shadow: none !important;
        font-family: "Plus Jakarta Sans", sans-serif !important;
        font-size: 16px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_submit {{
        width: 100% !important;
        margin-top: 28px !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_submit [data-testid="stFormSubmitButton"] > button,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button {{
        min-height: 68px !important;
        border: 0 !important;
        border-radius: 18px !important;
        background: #4A6648 !important;
        background-color: #4A6648 !important;
        color: #FFFFFF !important;
        font-size: 34px !important;
        font-weight: 800 !important;
        transition: filter .2s ease, box-shadow .2s ease, background-color .2s ease !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:hover {{
        background: #3F5A40 !important;
        background-color: #3F5A40 !important;
        color: #FFFFFF !important;
        filter: brightness(1.08) !important;
        box-shadow: 0 0 0 1px rgba(74,102,72,.24), 0 0 12px rgba(74,102,72,.28) !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:active {{
        background: #344C36 !important;
        background-color: #344C36 !important;
        color: #FFFFFF !important;
        filter: brightness(.94) !important;
        box-shadow: 0 0 0 1px rgba(74,102,72,.32), 0 0 9px rgba(74,102,72,.34) !important;
    }}
    @keyframes biova-login-fade-in {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* ===== SIMPLE PANORAMA ACTION ===== */
    .stVerticalBlock.st-key-biova-panorama-banner[data-testid="stVerticalBlock"] {{
        position:relative !important; left:50% !important; transform:translateX(-50%) !important;
        display:block !important; width:min(740px, calc(100vw - 40px)) !important;
        max-width:740px !important; margin:16px 0 !important; padding:0 !important; gap:0 !important;
        border:0 !important; background:transparent !important; box-shadow:none !important;
    }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama,
    .st-key-btn_dash_panorama {{ width:100% !important; max-width:100% !important; }}
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama [data-testid="stButton"] > button,
    .st-key-btn_dash_panorama [data-testid="stButton"] > button,
    .st-key-btn_dash_panorama button,
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:flex-start !important; text-align:left !important;
        width:100% !important; height:154px !important; min-height:154px !important;
        box-sizing:border-box !important; padding:18px 78px 18px 82px !important;
        border:0 !important; border-color:transparent !important; border-radius:20px !important;
        background:#4A6648 !important; color:#F9F7EB !important; box-shadow:none !important;
        white-space:normal !important; overflow:hidden !important; outline:none !important;
    }}
    .st-key-btn_dash_panorama button > div {{
        display:flex !important; align-items:center !important; justify-content:flex-start !important;
        width:100% !important; min-width:0 !important; text-align:left !important;
    }}
    .st-key-btn_dash_panorama button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:18px !important; top:50% !important;
        transform:translateY(-50%) !important; color:#F9F7EB !important;
        font-size:48px !important; width:52px !important; height:52px !important;
    }}
    .st-key-btn_dash_panorama button p {{
        display:block !important; margin:0 !important; color:#F9F7EB !important;
        font-size:18px !important; font-weight:400 !important; line-height:1.3 !important;
        text-align:left !important; white-space:normal !important; transform:translateX(-14px) !important;
    }}
    .st-key-btn_dash_panorama button p br {{ display:none !important; }}
    .st-key-btn_dash_panorama button p strong {{
        display:block !important; margin:0 0 4px !important; padding:0 !important; color:#F9F7EB !important;
        font-size:34px !important; font-weight:800 !important; line-height:1.2 !important;
        white-space:nowrap !important;
    }}
    .st-key-btn_dash_panorama button::after {{
        content:"›"; position:absolute !important; right:18px !important; top:50% !important;
        transform:translateY(-54%) !important; color:#F9F7EB !important;
        font-size:68px !important; font-weight:300 !important; line-height:1 !important;
    }}
    .st-key-btn_dash_panorama button:hover,
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button:hover {{
        background:#4A6648 !important; border:0 !important;
        outline:none !important; box-shadow:0 0 12px rgba(74,102,72,.42) !important;
    }}
    .st-key-btn_dash_panorama button:focus,
    .st-key-btn_dash_panorama button:focus-visible,
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button:focus,
    .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button:focus-visible {{
        outline:none !important; outline-offset:0 !important;
        box-shadow:0 0 12px rgba(74,102,72,.42) !important;
    }}
    .st-key-btn_dash_panorama button:active {{
        background:#4A6648 !important; outline:none !important;
        box-shadow:0 0 12px rgba(74,102,72,.48) !important;
    }}
    @media (max-width:600px) {{
        .st-key-btn_dash_panorama button,
        .st-key-biova-panorama-banner .st-key-btn_dash_panorama [data-testid="stButton"] > button,
        .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button {{
            height:112px !important; min-height:112px !important; padding:14px 50px 14px 66px !important;
            border-radius:20px !important;
        }}
        .st-key-btn_dash_panorama button [data-testid="stIconMaterial"] {{
            left:14px !important; font-size:36px !important; width:40px !important; height:40px !important;
        }}
        .st-key-btn_dash_panorama button p {{ font-size:14px !important; line-height:1.3 !important; }}
        .st-key-btn_dash_panorama button p strong {{ font-size:16px !important; white-space:nowrap !important; letter-spacing:-.4px !important; }}
        .st-key-btn_dash_panorama button::after {{ right:14px !important; font-size:48px !important; }}
    }}

    /* ===== HOME CATEGORY UPLOAD CARDS ===== */
    .biova-home-heading p {{
        margin-top:4px !important; white-space:nowrap !important;
    }}
    .stVerticalBlock.st-key-biova-home-categories[data-testid="stVerticalBlock"] {{
        position:relative !important; left:50% !important; transform:translateX(-50%) !important;
        display:block !important; width:min(740px, calc(100vw - 40px)) !important;
        max-width:740px !important; margin:0 0 16px !important; padding:0 !important;
        overflow:visible !important;
    }}
    .st-key-biova-home-categories [data-testid="stHorizontalBlock"] {{
        display:flex !important; flex-wrap:nowrap !important; gap:12px !important;
        width:100% !important; overflow:visible !important;
    }}
    .st-key-biova-home-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        flex:1 1 0% !important; width:calc(50% - 6px) !important;
        min-width:0 !important; overflow:visible !important;
    }}
    .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
        box-sizing:border-box !important; display:flex !important; flex-direction:column !important;
        align-items:center !important; justify-content:center !important; gap:8px !important;
        width:100% !important; min-height:0 !important; height:auto !important;
        padding:14px 14px 16px !important; overflow:visible !important;
        border:1px solid #4A6648 !important; border-radius:24px !important;
        background:#E6E3D7 !important; box-shadow:none !important;
        transition:background-color .2s ease, box-shadow .2s ease !important;
    }}
    .biova-home-category-art {{
        display:block !important; flex:0 0 62px !important;
        width:62px !important; height:62px !important; max-width:62px !important; max-height:62px !important;
        margin:0 auto !important; padding:0 !important; object-fit:contain !important;
        background:transparent !important; border:none !important; box-shadow:none !important;
    }}
    .biova-home-category-copy {{
        width:100%; min-width:0; text-align:center; color:#263B28;
    }}
    .biova-home-category-copy h3 {{
        margin:0 0 8px !important; color:#263B28 !important;
        font-size:22px !important; font-weight:800 !important; line-height:1.2 !important;
        text-align:center !important; white-space:normal !important; overflow:visible !important;
    }}
    .biova-home-category-copy p {{
        margin:0 !important; color:#4A6648 !important; font-size:14px !important;
        font-weight:500 !important; line-height:1.4 !important; text-align:center !important;
        white-space:normal !important; overflow:visible !important; text-overflow:clip !important;
        overflow-wrap:normal !important; word-break:normal !important;
    }}
    .st-key-home_explore_hewan,
    .st-key-home_explore_tumbuhan {{
        width:100% !important; display:flex !important; justify-content:center !important;
        margin-top:4px !important;
    }}
    .st-key-home_explore_hewan [data-testid="stButton"],
    .st-key-home_explore_tumbuhan [data-testid="stButton"] {{
        display:flex !important; justify-content:center !important;
        width:calc(100% + 20px) !important; max-width:calc(100% + 20px) !important;
        margin:0 auto !important; transform:none !important;
    }}
    .st-key-home_explore_hewan div.stButton > button,
    .st-key-home_explore_tumbuhan div.stButton > button,
    .st-key-home_explore_hewan [data-testid="stButton"] button,
    .st-key-home_explore_tumbuhan [data-testid="stButton"] button,
    [data-testid="stFileUploader"] button {{
        box-sizing:border-box !important; display:inline-flex !important;
        align-items:center !important; justify-content:center !important; gap:8px !important;
        width:fit-content !important; max-width:calc(100% - 20px) !important;
        min-width:0 !important; min-height:44px !important; padding:12px 20px !important;
        border:0 !important; border-radius:12px !important;
        background:#4A6648 !important; color:#F9F7EB !important;
        box-shadow:none !important; outline:none !important;
        transition:background-color .2s ease, box-shadow .2s ease !important;
    }}
    .st-key-home_explore_hewan button > div,
    .st-key-home_explore_tumbuhan button > div,
    [data-testid="stFileUploader"] button > div {{
        display:inline-flex !important; align-items:center !important;
        justify-content:center !important; gap:8px !important;
        width:auto !important; min-width:0 !important; max-width:100% !important;
        overflow:visible !important;
    }}
    .st-key-home_explore_hewan button *,
    .st-key-home_explore_tumbuhan button *,
    [data-testid="stFileUploader"] button * {{
        color:#F9F7EB !important; max-width:100% !important;
    }}
    .st-key-home_explore_hewan button [data-testid="stIconMaterial"],
    .st-key-home_explore_tumbuhan button [data-testid="stIconMaterial"],
    [data-testid="stFileUploader"] button [data-testid="stIconMaterial"] {{
        flex:0 0 auto !important; font-size:16px !important; line-height:1 !important;
    }}
    .st-key-home_explore_hewan button p,
    .st-key-home_explore_tumbuhan button p,
    [data-testid="stFileUploader"] button p {{
        display:block !important; flex:0 1 auto !important; min-width:0 !important;
        margin:0 !important; color:#F9F7EB !important; font-size:12px !important;
        font-weight:700 !important; line-height:1.2 !important;
        text-align:center !important; white-space:nowrap !important;
        overflow:visible !important; text-overflow:clip !important;
    }}
    .st-key-home_explore_hewan button span,
    .st-key-home_explore_tumbuhan button span,
    [data-testid="stFileUploader"] button span {{
        flex:0 0 auto !important; white-space:nowrap !important;
    }}
    .st-key-home_explore_hewan button:hover,
    .st-key-home_explore_tumbuhan button:hover,
    [data-testid="stFileUploader"] button:hover,
    .st-key-home_explore_hewan button:active,
    .st-key-home_explore_tumbuhan button:active,
    [data-testid="stFileUploader"] button:active {{
        background:#4A6648 !important; box-shadow:0 0 10px rgba(74,102,72,.30) !important;
    }}
    .st-key-home_explore_hewan button:focus,
    .st-key-home_explore_hewan button:focus-visible,
    .st-key-home_explore_tumbuhan button:focus,
    .st-key-home_explore_tumbuhan button:focus-visible,
    [data-testid="stFileUploader"] button:focus,
    [data-testid="stFileUploader"] button:focus-visible {{
        outline:none !important; box-shadow:0 0 10px rgba(74,102,72,.30) !important;
    }}
    /* ===== PHONE WIDTHS: 320–430px ===== */
    @media screen and (max-width:430px) {{
        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            width:100% !important; max-width:100% !important; overflow-x:clip !important;
        }}
        .block-container,
        .stMainBlockContainer,
        [data-testid="stMainBlockContainer"] {{
            box-sizing:border-box !important; width:100% !important; max-width:430px !important;
            margin-left:auto !important; margin-right:auto !important;
            padding-left:clamp(12px, 4vw, 20px) !important;
            padding-right:clamp(12px, 4vw, 20px) !important;
            min-width:0 !important; overflow-x:clip !important;
        }}
        [data-testid="stHorizontalBlock"],
        [data-testid="stColumn"],
        [data-testid="stElementContainer"] {{ min-width:0 !important; max-width:100% !important; }}
        .stMainBlockContainer img,
        [data-testid="stMainBlockContainer"] img {{ max-width:100% !important; }}

        .biova-header-row {{
            width:100% !important; max-width:none !important;
            gap:clamp(6px, 2vw, 10px) !important;
        }}
        .biova-header-avatar {{ flex:0 0 clamp(52px, 15vw, 64px) !important; }}
        .biova-header-user-text {{ flex:1 1 auto !important; max-width:100% !important; }}
        .biova-header-caption {{
            max-width:100% !important; overflow:hidden !important;
            text-overflow:ellipsis !important; font-size:clamp(11px, 3.3vw, 14px) !important;
        }}
        .biova-header-name {{
            max-width:100% !important; overflow:hidden !important;
            text-overflow:ellipsis !important; font-size:clamp(16px, 5vw, 22px) !important;
        }}
        .biova-header-stars {{ flex:0 0 auto !important; margin-left:auto !important; }}

        .st-key-biova-home-nav {{ width:100% !important; max-width:100% !important; }}
        .st-key-biova-home-nav [data-testid="stHorizontalBlock"] {{
            display:flex !important; flex-wrap:nowrap !important;
            gap:clamp(3px, 1.5vw, 6px) !important; width:100% !important;
        }}
        .st-key-biova-home-nav [data-testid="stColumn"] {{
            flex:1 1 0% !important; width:0 !important; min-width:0 !important;
        }}
        .st-key-biova-home-nav [data-testid="stButton"] button,
        .st-key-home_nav_dashboard button,
        .st-key-home_nav_learn button,
        .st-key-home_nav_leaderboard button,
        .st-key-home_nav_profile button {{
            box-sizing:border-box !important; width:100% !important; min-width:0 !important;
            padding:clamp(5px, 1.6vw, 7px) clamp(2px, 1vw, 4px) !important;
            font-size:clamp(10px, 3vw, 13px) !important; letter-spacing:-.15px !important;
	            border:0 !important; box-shadow:none !important;
            white-space:nowrap !important;
        }}

        .biova-home-heading {{ max-width:100% !important; }}
        .biova-home-heading h2 {{
            max-width:100% !important; font-size:clamp(19px, 6vw, 25px) !important;
            white-space:normal !important; overflow-wrap:anywhere !important;
        }}
        .biova-home-heading p {{
            max-width:100% !important; font-size:clamp(12px, 3.6vw, 16px) !important;
            white-space:nowrap !important;
        }}

        .stVerticalBlock.st-key-biova-home-categories[data-testid="stVerticalBlock"] {{
            position:static !important; left:auto !important; transform:none !important;
            width:100% !important; max-width:100% !important; margin:0 0 16px !important;
        }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"] {{
            display:grid !important; grid-template-columns:repeat(2, minmax(0, 1fr)) !important;
            align-items:stretch !important; gap:clamp(8px, 3vw, 14px) !important;
            width:100% !important; min-width:0 !important;
        }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width:auto !important; min-width:0 !important; max-width:100% !important;
            flex:none !important; overflow:visible !important;
        }}
        .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
            box-sizing:border-box !important; width:100% !important; max-width:100% !important;
            min-width:0 !important; height:100% !important;
            padding:clamp(9px, 3vw, 14px) !important; overflow:visible !important;
        }}
        .biova-home-category-art {{
            flex:0 0 auto !important; width:clamp(52px, 15vw, 62px) !important;
            height:auto !important; max-width:100% !important; object-fit:contain !important;
        }}
        .biova-home-category-copy {{ width:100% !important; min-width:0 !important; }}
        .biova-home-category-copy h3 {{ font-size:clamp(17px, 5vw, 22px) !important; }}
        .biova-home-category-copy p {{
            font-size:clamp(11px, 3.3vw, 14px) !important; line-height:1.35 !important;
            overflow-wrap:anywhere !important;
        }}
        .st-key-home_explore_hewan [data-testid="stButton"],
        .st-key-home_explore_tumbuhan [data-testid="stButton"] {{
            width:100% !important; max-width:100% !important; transform:none !important;
        }}
        .st-key-home_explore_hewan div.stButton > button,
        .st-key-home_explore_tumbuhan div.stButton > button {{
            max-width:100% !important; min-width:0 !important;
            padding:clamp(8px, 2.8vw, 12px) clamp(8px, 3vw, 14px) !important;
            gap:clamp(4px, 1.8vw, 8px) !important;
            font-size:clamp(10px, 3.2vw, 12px) !important;
        }}
        .st-key-home_explore_hewan button p,
        .st-key-home_explore_tumbuhan button p {{
            font-size:clamp(10px, 3.2vw, 12px) !important;
        }}
        .st-key-home_explore_hewan button > div,
        .st-key-home_explore_tumbuhan button > div {{
            width:auto !important; min-width:0 !important; max-width:100% !important;
        }}

        .stVerticalBlock.st-key-biova-panorama-banner[data-testid="stVerticalBlock"] {{
            position:static !important; left:auto !important; transform:none !important;
            width:100% !important; max-width:100% !important; margin:16px 0 !important;
        }}
        .st-key-biova-panorama-banner .st-key-btn_dash_panorama,
        .st-key-btn_dash_panorama {{ width:100% !important; max-width:100% !important; }}
        .st-key-btn_dash_panorama button,
        .st-key-biova-panorama-banner .st-key-btn_dash_panorama [data-testid="stButton"] > button,
        .st-key-biova-panorama-banner .st-key-btn_dash_panorama div.stButton > button {{
            box-sizing:border-box !important; width:100% !important; max-width:100% !important;
            height:auto !important; min-height:clamp(100px, 28vw, 112px) !important;
            padding:12px clamp(38px, 12vw, 50px) 12px clamp(52px, 16vw, 66px) !important;
            overflow:hidden !important;
        }}
        .st-key-btn_dash_panorama button p {{
            max-width:100% !important; font-size:clamp(12px, 3.6vw, 14px) !important;
            transform:none !important; overflow-wrap:anywhere !important;
        }}
        .st-key-btn_dash_panorama button p strong {{
            max-width:100% !important; font-size:clamp(13px, 4vw, 16px) !important;
            white-space:normal !important; overflow-wrap:anywhere !important;
        }}
        .st-key-btn_dash_panorama button [data-testid="stIconMaterial"] {{
            left:clamp(10px, 3.5vw, 14px) !important;
            width:clamp(30px, 10vw, 40px) !important; height:auto !important;
            font-size:clamp(30px, 10vw, 36px) !important;
        }}
        .st-key-btn_dash_panorama button::after {{
            right:clamp(10px, 3.5vw, 14px) !important;
            font-size:clamp(38px, 12vw, 48px) !important;
        }}
    }}
    @media screen and (max-width:360px) {{
        .block-container,
        .stMainBlockContainer,
        [data-testid="stMainBlockContainer"] {{
            padding-left:12px !important; padding-right:12px !important;
        }}
        .biova-header-row {{ gap:6px !important; }}
        .biova-header-avatar {{ flex-basis:54px !important; min-width:54px !important; width:54px !important; height:54px !important; }}
        .biova-header-photo {{ width:54px !important; height:54px !important; }}
        .biova-header-caption {{ font-size:11px !important; }}
        .biova-header-name {{ font-size:16px !important; }}
        .st-key-biova-home-nav [data-testid="stButton"] button,
        .st-key-home_nav_dashboard button,
        .st-key-home_nav_learn button,
        .st-key-home_nav_leaderboard button,
        .st-key-home_nav_profile button {{ font-size:10px !important; padding:5px 2px !important; }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"] {{ gap:8px !important; }}
        .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{ padding:8px !important; }}
        .biova-home-category-copy h3 {{ font-size:17px !important; }}
        .biova-home-category-copy p {{ font-size:11px !important; }}
    }}
    @media screen and (max-width:430px) {{
        .st-key-biova-welcome-content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            padding-top:185px !important;
        }}
        .st-key-biova-welcome-content .biova-welcome-mascot {{
            left:calc(50% + 10px) !important;
        }}
        .st-key-biova-welcome-content .biova-welcome-copy h1 {{
            margin-bottom:0 !important;
        }}
        .st-key-biova-welcome-content .biova-welcome-copy h2 {{
            margin-top:-10px !important;
        }}
        .st-key-biova-welcome-content .biova-mobile-greeting {{
            font-size:18px !important;
        }}
    }}

    /* ===== SHARED INTERACTION EFFECTS ===== */
    @keyframes biova-global-fade-in {{
        from {{ opacity:0; }}
        to {{ opacity:1; }}
    }}
    .stMainBlockContainer > [data-testid="stVerticalBlock"],
    [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-home-card-hewan,
    .stVerticalBlock.st-key-home-card-tumbuhan,
    .stVerticalBlock.st-key-biova-panorama-banner {{
        animation:biova-global-fade-in .3s ease both !important;
    }}
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ),
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ) * {{
        cursor:pointer !important;
        transition:all .2s ease !important;
    }}
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ):hover {{
        filter:brightness(1.04) !important;
        box-shadow:0 0 12px rgba(74,102,72,.45) !important;
    }}
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ):active {{
        filter:brightness(.93) !important;
        transform:scale(.97) !important;
    }}
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ):focus,
    .stApp [data-testid="stAppViewContainer"] :is(
        button,
        input[type="button"],
        input[type="submit"],
        a[href],
        [role="button"],
        [role="tab"],
        [role="menuitem"],
        [role="option"],
        [role="radio"],
        [role="checkbox"],
        [role="switch"],
        [role="combobox"],
        summary
    ):focus-visible {{
        outline:none !important;
        box-shadow:0 0 12px rgba(74,102,72,.45) !important;
    }}

    /* Auth controls use a shared interaction even when page-specific rules exist. */
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button {{
        transition:all .2s ease !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:hover {{
        filter:brightness(1.04) !important;
        box-shadow:0 0 12px rgba(74,102,72,.45) !important;
        cursor:pointer !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button:active,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:active,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:active,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:active {{
        filter:brightness(.93) !important; transform:scale(.97) !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button:focus,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back button:focus-visible,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:focus,
    .stApp:has(.biova-login-page-marker) .st-key-btn_google_login button:focus-visible,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:focus,
    .stApp:has(.biova-login-page-marker) .st-key-login_submit button:focus-visible,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:focus,
    .stApp:has(.biova-login-page-marker) .st-key-register_submit button:focus-visible {{
        outline:none !important; box-shadow:0 0 12px rgba(74,102,72,.45) !important;
    }}
    .stApp:has(.biova-login-page-marker) .biova-login-mascot,
    .stApp:has(.biova-login-page-marker) .biova-auth-heading,
    .stApp:has(.biova-login-page-marker) .st-key-login_form,
    .stApp:has(.biova-login-page-marker) .st-key-register_form,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back {{
        animation:biova-global-fade-in .3s ease both !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-home-nav [data-testid="stButton"] > button,
    .stApp [data-testid="stAppViewContainer"] .st-key-home_nav_dashboard button,
    .stApp [data-testid="stAppViewContainer"] .st-key-home_nav_learn button,
    .stApp [data-testid="stAppViewContainer"] .st-key-home_nav_leaderboard button,
    .stApp [data-testid="stAppViewContainer"] .st-key-home_nav_profile button {{
        border:0 !important; border-color:transparent !important; outline:none !important;
    }}

    /* Learning card appearance only: retain current copy, actions, and navigation. */
    .stVerticalBlock.st-key-learn-card-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-learn-card-tumbuhan[data-testid="stVerticalBlock"] {{
        box-sizing:border-box !important; display:flex !important; flex-direction:column !important;
        align-items:center !important; justify-content:flex-start !important; gap:14px !important;
        width:100% !important; height:100% !important; min-width:0 !important; min-height:0 !important;
        padding:16px !important; overflow:visible !important;
        border:1px solid #71816D !important; border-radius:24px !important;
        background:#E6E3D7 !important; box-shadow:none !important; color:#263B28 !important;
    }}
    .st-key-learn-card-hewan .biova-learn-card__header,
    .st-key-learn-card-tumbuhan .biova-learn-card__header {{
        display:grid !important; grid-template-columns:clamp(72px, 25vw, 100px) minmax(0, 1fr) !important;
        align-items:center !important; justify-content:stretch !important; gap:16px !important;
        width:100% !important; min-width:0 !important; min-height:100px !important; text-align:left !important;
    }}
    .st-key-learn-card-hewan .biova-learn-card__illustration,
    .st-key-learn-card-tumbuhan .biova-learn-card__illustration {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:clamp(72px, 25vw, 100px) !important; height:clamp(72px, 25vw, 100px) !important;
        min-height:0 !important;
        padding:0 !important; border:0 !important; border-radius:0 !important;
        background:transparent !important; box-shadow:none !important;
    }}
    .st-key-learn-card-hewan .biova-learn-card__illustration img,
    .st-key-learn-card-tumbuhan .biova-learn-card__illustration img {{
        display:block !important; width:clamp(68px, 21vw, 88px) !important;
        height:clamp(68px, 21vw, 88px) !important;
        max-width:100% !important; object-fit:contain !important; margin:0 auto !important;
        background:transparent !important; border:0 !important;
        animation:biova-learning-icon-float 2.8s ease-in-out infinite !important;
    }}
    @keyframes biova-learning-icon-float {{
        0%, 100% {{
            transform:translateY(0);
            filter:drop-shadow(0 0 6px rgba(74,102,72,.42)) drop-shadow(0 0 12px rgba(74,102,72,.24));
        }}
        50% {{
            transform:translateY(-4px);
            filter:drop-shadow(0 0 10px rgba(74,102,72,.66)) drop-shadow(0 0 20px rgba(74,102,72,.38));
        }}
    }}
    .st-key-learn-card-hewan .biova-learn-card__copy,
    .st-key-learn-card-tumbuhan .biova-learn-card__copy {{
        display:flex !important; flex-direction:column !important; align-items:flex-start !important;
        justify-content:center !important; gap:8px !important;
        width:100% !important; min-width:0 !important; text-align:left !important;
    }}
    .st-key-learn-card-hewan .biova-learn-card__copy h3,
    .st-key-learn-card-tumbuhan .biova-learn-card__copy h3 {{
        margin:0 !important; color:#263B28 !important; text-align:left !important;
    }}
    .st-key-learn-card-hewan .biova-learn-card__copy p,
    .st-key-learn-card-tumbuhan .biova-learn-card__copy p {{
        display:block !important; align-self:stretch !important;
        width:100% !important; max-width:100% !important; min-width:0 !important;
        margin:0 !important; color:#4A6648 !important;
        text-align:left !important; text-justify:auto !important; hyphens:none !important;
        word-break:normal !important; overflow-wrap:normal !important; white-space:normal !important;
    }}
    .stVerticalBlock.st-key-learn-actions-hewan[data-testid="stVerticalBlock"],
    .stVerticalBlock.st-key-learn-actions-tumbuhan[data-testid="stVerticalBlock"] {{
        width:100% !important; margin-top:auto !important;
    }}
    @media (prefers-reduced-motion: reduce) {{
        .st-key-learn-card-hewan .biova-learn-card__illustration img,
        .st-key-learn-card-tumbuhan .biova-learn-card__illustration img {{ animation:none !important; }}
    }}

    /* BIOVA leaderboard: podium first, remaining ranks in a single panel. */
    .biova-leaderboard-stage {{
        position:relative !important; width:100% !important; max-width:760px !important;
        margin:0 auto !important; overflow:visible !important;
    }}
    .biova-leaderboard-podium {{
        box-sizing:border-box !important; display:grid !important;
        grid-template-columns:repeat(3, minmax(0, 1fr)) !important;
        align-items:end !important; gap:clamp(6px, 2.5vw, 14px) !important;
        width:100% !important; max-width:760px !important; margin:0 auto !important;
        padding:16px 10px 0 !important; border:0 !important;
        border-radius:0 !important; background:transparent !important;
    }}
    .biova-leaderboard-podium-slot {{
        box-sizing:border-box !important; display:flex !important; flex-direction:column !important;
        align-items:center !important; justify-content:flex-end !important; gap:4px !important;
        min-width:0 !important; text-align:center !important; color:#263B28 !important;
    }}
    .biova-leaderboard-podium-slot--3 {{ grid-column:1 !important; grid-row:1 !important; }}
    .biova-leaderboard-podium-slot--1 {{ grid-column:2 !important; grid-row:1 !important; }}
    .biova-leaderboard-podium-slot--2 {{ grid-column:3 !important; grid-row:1 !important; }}
    .biova-leaderboard-crown {{
        display:block !important; height:22px !important; color:#C18B19 !important;
        font-size:22px !important; line-height:1 !important;
    }}
    .biova-leaderboard-crown--placeholder {{ visibility:hidden !important; }}
    .biova-leaderboard-place {{ color:#263B28 !important; font-size:12px !important; font-weight:850 !important; }}
    .biova-leaderboard-avatar {{
        box-sizing:border-box !important; display:inline-flex !important;
        flex:0 0 auto !important; align-items:center !important; justify-content:center !important;
        width:36px !important; height:36px !important; overflow:hidden !important;
        border:2px solid #9AB69A !important; border-radius:50% !important;
        background:#E6E3D7 !important; color:#203E30 !important;
        font-size:12px !important; font-weight:800 !important; line-height:1 !important;
    }}
    .biova-leaderboard-avatar img {{
        display:block !important; width:100% !important; height:100% !important;
        max-width:100% !important; object-fit:cover !important; border-radius:50% !important;
    }}
    .biova-leaderboard-avatar--podium {{
        width:clamp(44px, 14vw, 64px) !important; height:clamp(44px, 14vw, 64px) !important;
        border-width:3px !important; font-size:16px !important;
    }}
    .biova-leaderboard-podium-slot--1 .biova-leaderboard-avatar--podium {{
        width:clamp(54px, 17vw, 74px) !important; height:clamp(54px, 17vw, 74px) !important;
        border-color:#E4B83F !important;
    }}
    .biova-leaderboard-podium-slot--2 .biova-leaderboard-avatar--podium {{ border-color:#8EAB98 !important; }}
    .biova-leaderboard-podium-slot--3 .biova-leaderboard-avatar--podium {{ border-color:#B77C58 !important; }}
    .biova-leaderboard-podium-name {{
        display:block !important; width:100% !important; min-width:0 !important;
        overflow:hidden !important; color:#263B28 !important;
        font-size:clamp(9px, 2.8vw, 12px) !important; font-weight:800 !important;
        line-height:1.25 !important; text-overflow:ellipsis !important; white-space:nowrap !important;
    }}
    .biova-leaderboard-you {{ color:#4A6648 !important; font-size:.9em !important; }}
    .biova-leaderboard-podium-score {{
        position:relative !important; z-index:2 !important;
        display:flex !important; align-items:center !important; justify-content:center !important;
        gap:3px !important; padding:5px 8px !important; border:0 !important;
        border-radius:999px !important; background:#8FB87C !important; color:#F9F7EB !important;
        font-size:clamp(9px, 2.5vw, 11px) !important; font-weight:800 !important; white-space:nowrap !important;
    }}
    .biova-leaderboard-podium-score img {{ width:13px !important; height:13px !important; object-fit:contain !important; }}
    .biova-leaderboard-podium-stand {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        box-sizing:border-box !important; width:100% !important; min-height:144px !important;
        margin-top:4px !important; padding:12px 3px !important;
        border-radius:20px 20px 0 0 !important; background:#AFCB8F !important;
        color:#F9F7EB !important;
    }}
    .biova-leaderboard-podium-slot--1 .biova-leaderboard-podium-stand {{
        min-height:192px !important; background:#4A6648 !important;
    }}
    .biova-leaderboard-podium-slot--3 .biova-leaderboard-podium-stand {{
        min-height:124px !important; background:#82967A !important;
    }}
    .biova-leaderboard-podium-slot--empty {{ opacity:.56 !important; }}
    .biova-leaderboard-podium-slot--empty .biova-leaderboard-podium-stand {{
        border:1px dashed #4A6648 !important; background:rgba(143,184,124,.22) !important;
    }}
    .biova-leaderboard-podium-slot--me .biova-leaderboard-podium-name {{ color:#4A6648 !important; }}
    .biova-leaderboard-panel {{
        position:relative !important; z-index:1 !important; box-sizing:border-box !important;
        width:100% !important; max-width:760px !important; margin:-16px auto 0 !important;
        padding:14px 12px 16px !important; border:0 !important; border-radius:28px !important;
        background:#263B28 !important; box-shadow:0 6px 18px rgba(38,59,40,.15) !important;
    }}
    .biova-leaderboard-panel h3 {{
        margin:0 0 8px !important; color:#F9F7EB !important; text-align:left !important;
        font-size:clamp(20px, 6vw, 28px) !important; font-weight:900 !important;
        line-height:1.1 !important; text-transform:uppercase !important;
    }}
    .biova-leaderboard-no-others {{
        margin:0 !important; padding:12px 14px !important; border-radius:999px !important;
        background:#F9F7EB !important; color:#526258 !important; font-size:13px !important;
        text-align:center !important;
    }}
    .biova-leaderboard-list {{
        display:flex !important; flex-direction:column !important; gap:7px !important;
        width:100% !important; max-width:760px !important; margin:0 auto !important;
    }}
    .biova-leaderboard-row {{
        min-height:48px !important; grid-template-columns:24px 34px minmax(0, 1fr) max-content !important;
        gap:8px !important; margin:0 !important; padding:6px 9px !important; border:0 !important;
        border-radius:999px !important; background:#F9F7EB !important;
    }}
    .biova-leaderboard-row--alternate {{ background:#EEF0E8 !important; }}
    .biova-leaderboard-row--me {{ background:#F7C957 !important; }}
    .biova-leaderboard-row .biova-leaderboard-rank {{
        width:24px !important; min-width:24px !important; color:#6A766D !important;
    }}
    .biova-leaderboard-row .biova-leaderboard-avatar--list {{ width:32px !important; height:32px !important; }}
    .biova-leaderboard-row .biova-leaderboard-name {{ color:#263B28 !important; font-size:12px !important; }}
    .biova-leaderboard-row .biova-leaderboard-stars {{ gap:3px !important; color:#263B28 !important; font-size:11px !important; }}
    .biova-leaderboard-row .biova-leaderboard-stars img {{ width:15px !important; height:15px !important; }}
    @media (max-width:380px) {{
        .biova-leaderboard-podium {{ gap:5px !important; padding:12px 7px 0 !important; }}
        .biova-leaderboard-podium-slot--1 .biova-leaderboard-podium-stand {{ min-height:164px !important; }}
        .biova-leaderboard-podium-slot--2 .biova-leaderboard-podium-stand {{ min-height:136px !important; }}
        .biova-leaderboard-podium-slot--3 .biova-leaderboard-podium-stand {{ min-height:108px !important; }}
        .biova-leaderboard-panel {{ padding:12px 9px 13px !important; border-radius:24px !important; }}
        .biova-leaderboard-row {{ grid-template-columns:22px 30px minmax(0, 1fr) max-content !important; gap:6px !important; }}
        .biova-leaderboard-row .biova-leaderboard-stars {{ font-size:12px !important; gap:3px !important; }}
    }}

    /* Main leaderboard list follows the compact result-card ranking design. */
    .biova-leaderboard-panel--list {{
        margin:-8px auto 0 !important; padding:20px 16px 12px !important;
        border:1px solid #4A6648 !important; border-radius:28px !important;
        background:#E8E5D9 !important; box-shadow:none !important;
    }}
    .biova-leaderboard-panel--list h3 {{
        margin:0 0 22px !important; color:#203E30 !important;
        text-align:center !important; font-size:clamp(18px, 5.2vw, 24px) !important;
        font-weight:850 !important; line-height:1.2 !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-list {{ gap:0 !important; }}
    .biova-leaderboard-panel--list .biova-leaderboard-row {{
        box-sizing:border-box !important; display:grid !important;
        grid-template-columns:32px 52px minmax(0, 1fr) max-content !important;
        align-items:center !important; gap:12px !important;
        min-height:64px !important; margin:0 !important; padding:8px 4px !important;
        border:0 !important; border-bottom:1px solid #C8D7C6 !important;
        border-radius:0 !important; background:transparent !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-row:last-child {{ border-bottom:0 !important; }}
    .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-rank {{
        width:auto !important; min-width:0 !important; color:#203E30 !important;
        font-size:18px !important; font-weight:750 !important; text-align:left !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-avatar--list {{
        width:48px !important; height:48px !important; border:0 !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-name {{
        min-width:0 !important; overflow:hidden !important; color:#4A6648 !important;
        font-size:16px !important; font-weight:700 !important;
        text-overflow:ellipsis !important; white-space:nowrap !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-stars {{
        gap:5px !important; color:#203E30 !important; font-size:16px !important; font-weight:750 !important;
    }}
    .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-stars img {{
        width:24px !important; height:24px !important;
    }}
    @media (max-width:380px) {{
        .biova-leaderboard-panel--list {{ padding:17px 12px 10px !important; }}
        .biova-leaderboard-panel--list h3 {{ margin-bottom:16px !important; }}
        .biova-leaderboard-panel--list .biova-leaderboard-row {{
            grid-template-columns:26px 46px minmax(0, 1fr) max-content !important;
            gap:9px !important; min-height:58px !important; padding:7px 3px !important;
        }}
        .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-avatar--list {{
            width:44px !important; height:44px !important; border:0 !important;
        }}
        .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-name {{ font-size:15px !important; }}
        .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-stars {{ font-size:15px !important; }}
        .biova-leaderboard-panel--list .biova-leaderboard-row .biova-leaderboard-stars img {{
            width:22px !important; height:22px !important;
        }}
    }}

    .st-key-biova-profile-card [data-testid="stFileUploader"] section,
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] {{
        background:transparent !important; background-color:transparent !important;
        border-color:transparent !important; box-shadow:none !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploader"] small,
    .st-key-biova-profile-card [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] {{
        display:none !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button {{
        box-sizing:border-box !important; display:flex !important; align-items:center !important;
        justify-content:center !important; gap:8px !important; width:100% !important;
        max-width:100% !important; min-height:62px !important; padding:10px 14px !important;
        border:1px solid #AFCB8F !important; border-radius:18px !important;
        background:#F9F7EB !important; color:#263B28 !important;
        box-shadow:none !important; text-align:center !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button > div {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        gap:8px !important; width:auto !important; margin:0 auto !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button p,
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button span {{
        color:#263B28 !important; font-size:16px !important; text-align:center !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"] {{
        color:#263B28 !important; font-size:20px !important;
    }}
    .st-key-biova-profile-card [data-testid="stFileUploaderDropzone"] button:hover {{
        background:#F2F0E4 !important; box-shadow:0 0 10px rgba(74,102,72,.24) !important;
    }}
    .st-key-profile_photo_crop {{
        display:flex !important; justify-content:center !important; width:100% !important;
        max-width:100% !important; overflow:hidden !important;
    }}
    .st-key-profile_photo_crop iframe {{
        display:block !important; width:100% !important; max-width:100% !important;
        border:0 !important; border-radius:14px !important;
    }}

    /* Shared back button: orange tile, peach circle, bold left chevron. */
    .st-key-biova-back-navigation div.stButton > button,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button {{
        position:relative !important; box-sizing:border-box !important;
        display:block !important; width:62px !important; min-width:62px !important;
        height:62px !important; min-height:62px !important; padding:0 !important;
        overflow:hidden !important; border:0 !important; border-radius:12px !important;
        background:#F05A16 !important; color:transparent !important;
        box-shadow:none !important; text-align:center !important;
        transition:all .2s ease !important;
    }}
    .st-key-biova-back-navigation div.stButton > button::before,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button::before {{
        content:"" !important; position:absolute !important; inset:3px !important;
        box-sizing:border-box !important; border:2px solid #FFF1E4 !important;
        border-radius:50% !important; background:#FFD0AE !important;
    }}
    .st-key-biova-back-navigation div.stButton > button::after,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button::after {{
        display:none !important; content:none !important;
    }}
    .st-key-biova-back-navigation div.stButton > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button [data-testid="stIconMaterial"] {{
        position:absolute !important; z-index:2 !important; left:calc(50% + 2px) !important; top:50% !important;
        display:block !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; padding:0 !important;
        color:#161412 !important; font-size:38px !important; line-height:1 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .st-key-biova-back-navigation div.stButton > button p,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button p {{
        color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    .st-key-biova-back-navigation div.stButton > button:hover,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button:hover {{
        background:#E84F0C !important; box-shadow:0 0 12px rgba(240,90,22,.32) !important;
        cursor:pointer !important;
    }}
    .st-key-biova-back-navigation div.stButton > button:active,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button:active {{ transform:scale(.96) !important; }}
    .st-key-biova-back-navigation div.stButton > button:focus-visible,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button:focus-visible {{
        outline:none !important; box-shadow:0 0 0 2px #FFF1E4, 0 0 12px rgba(240,90,22,.4) !important;
    }}
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back {{
        width:62px !important; height:62px !important; margin:0 0 -62px !important;
    }}

    .st-key-biova-scan-title-row {{
        box-sizing:border-box !important; width:100% !important; margin:22px 0 8px !important;
    }}
    .st-key-biova-scan-title-row [data-testid="stHorizontalBlock"] {{
        display:flex !important; flex-wrap:nowrap !important; align-items:center !important;
        gap:8px !important; width:100% !important;
    }}
    .st-key-biova-scan-title-row [data-testid="stColumn"] {{
        min-width:0 !important; padding:0 !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row {{
        box-sizing:border-box !important; min-height:88px !important;
        padding:8px 12px !important; margin:8px 0 16px !important;
        border-radius:0 !important; background:transparent !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(1),
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {{
        flex:0 0 64px !important;
        max-width:64px !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {{
        flex:1 1 auto !important;
        min-width:0 !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-card {{
        box-sizing:border-box !important; width:100% !important; margin:0 auto 20px !important;
        padding:28px clamp(18px, 5vw, 38px) 3px !important;
        height:750px !important; min-height:750px !important;
        max-height:750px !important; overflow:hidden !important;
        border:1px solid #4A6648 !important; border-radius:28px !important;
        background:#E6E3D7 !important; box-shadow:none !important;
        transition:background-color .22s ease, border-color .22s ease, box-shadow .22s ease !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-card:hover {{
        background:#E6E3D7 !important; border-color:#4A6648 !important;
        box-shadow:0 4px 14px rgba(74,102,72,.10) !important;
    }}
    .biova-scan-card-heading {{
        display:flex; flex-direction:column; align-items:center; justify-content:center;
        gap:8px; margin:0 0 24px; color:#4A6648; text-align:center;
    }}
    .biova-scan-card-heading > img {{
        position:relative !important; top:clamp(-40px, -9.7vw, -30px) !important;
        width:clamp(120px, 38.5vw, 160px) !important;
        height:clamp(120px, 38.5vw, 160px) !important; object-fit:contain !important;
    }}
    .biova-scan-card-heading h2 {{
        position:relative !important; top:clamp(-110px, -26.7vw, -89px) !important;
        margin:0 !important; color:#4A6648 !important;
        font-size:clamp(20px, 5vw, 28px) !important; font-weight:800 !important; line-height:1.2 !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-preview {{
        position:relative !important; top:clamp(-190px, -45.8vw, -156px) !important;
        width:90% !important; margin:0 auto 18px !important; padding:0 !important;
        overflow:hidden !important; border-radius:20px !important;
    }}
    .biova-scan-preview-placeholder {{
        width:100%; height:clamp(340px, 56svh, 584px); border-radius:20px;
        background:linear-gradient(180deg,#D2D1C9 0%,#DAD9D0 72%,#7E9A74 100%);
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-preview [data-testid="stImage"] {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:100% !important; height:clamp(340px, 56svh, 584px) !important;
        background:transparent !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-preview [data-testid="stImage"] img {{
        width:100% !important; height:100% !important; object-fit:cover !important;
        border-radius:20px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control {{
        position:relative !important; top:clamp(-250px, -60.4vw, -207px) !important;
        width:90% !important; margin:0 auto 12px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control {{
        top:clamp(-270px, -65.3vw, -227px) !important;
        margin-bottom:calc(-295px - clamp(340px, 56svh, 584px)) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control:has(.st-key-btn_scan_camera) {{
        top:clamp(-280px, -67.7vw, -237px) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control {{
        height:58px !important; min-height:58px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_scan_gallery div.stButton > button,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_do_identify div.stButton > button,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control .st-key-btn_scan_camera div.stButton > button,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control .st-key-btn_clear_scan div.stButton > button {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:100% !important; min-height:58px !important; padding:12px 16px !important;
        border:0 !important; border-radius:11px !important; background:#4A6648 !important;
        color:#F9F7EB !important; box-shadow:none !important; font-size:19px !important; font-weight:700 !important;
        transition:background-color .22s ease, box-shadow .22s ease, transform .12s ease !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_scan_gallery div.stButton > button {{ pointer-events:none !important; }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_scan_gallery div.stButton > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_do_identify div.stButton > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control div.stButton > button [data-testid="stIconMaterial"] {{
        color:#F9F7EB !important; font-size:22px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay {{
        position:absolute !important; inset:0 !important; z-index:3 !important;
        width:100% !important; height:58px !important; opacity:0 !important; overflow:hidden !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay [data-testid="stFileUploader"],
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay [data-testid="stFileUploader"] section,
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay [data-testid="stFileUploader"] section button {{
        box-sizing:border-box !important; width:100% !important; height:58px !important;
        min-height:58px !important; max-width:100% !important; padding:0 !important;
        border:0 !important; background:transparent !important; border-radius:11px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay [data-testid="stFileUploaderDropzoneInstructions"],
    .stApp:has(.biova-edukasi-page-marker) .st-key-scan-gallery-picker-overlay [data-testid="stFileUploader"] small {{
        display:none !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_scan_gallery div.stButton > button:hover,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control .st-key-btn_do_identify div.stButton > button:hover,
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control div.stButton > button:hover {{
        background:#4A6648 !important; box-shadow:0 3px 9px rgba(74,102,72,.2) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-input-control {{
        width:90% !important; margin:0 auto 16px !important;
    }}
    @media (max-width:390px), (max-height:700px) {{
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-card {{
            padding-bottom:12px !important;
        }}
        .biova-scan-card-heading {{ gap:6px !important; margin-bottom:12px !important; }}
        .biova-scan-card-heading > img {{
            top:-20px !important; width:clamp(110px, 32vw, 130px) !important;
            height:clamp(110px, 32vw, 130px) !important;
        }}
        .biova-scan-card-heading h2 {{ top:-60px !important; }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-preview {{ top:-80px !important; }}
        .biova-scan-preview-placeholder {{ height:clamp(250px, 44svh, 320px) !important; }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-preview [data-testid="stImage"] {{
            height:clamp(250px, 44svh, 320px) !important;
        }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-gallery-control,
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control {{ top:-100px !important; }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control {{
            top:-120px !important;
            margin-bottom:12px !important;
        }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control:has(.st-key-btn_scan_camera) {{
            top:-130px !important;
        }}
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-card:has(.st-key-btn_clear_scan) .st-key-biova-scan-camera-control {{
        margin-bottom:calc(-375px - clamp(340px, 56svh, 584px)) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control .st-key-btn_clear_scan {{
        margin-bottom:-90px !important;
    }}
    @media (max-width:390px), (max-height:700px) {{
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-card:has(.st-key-btn_clear_scan) .st-key-biova-scan-camera-control {{
            margin-bottom:-28px !important;
        }}
        .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-camera-control .st-key-btn_clear_scan {{
            margin-bottom:-70px !important;
        }}
    }}
    .st-key-biova-scan-title-row [data-testid="stButton"] > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:64px !important; min-width:64px !important; height:64px !important;
        min-height:64px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important;
    }}
    .st-key-biova-scan-title-row [data-testid="stButton"] > button p {{
        color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    .st-key-biova-scan-title-row [data-testid="stButton"] > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:block !important; color:#4A6648 !important; font-size:30px !important;
        font-family:"Material Symbols Rounded" !important; font-weight:650 !important;
        font-variation-settings:'FILL' 0, 'wght' 650, 'GRAD' 0, 'opsz' 32 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .st-key-biova-scan-title-row [data-testid="stButton"] > button:hover {{
        background:#F1EEDB !important; box-shadow:0 0 10px rgba(74,102,72,.25) !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-btn_scan_back_home [data-testid="stButton"] > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:64px !important; min-width:64px !important; height:64px !important;
        min-height:64px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-btn_scan_back_home [data-testid="stButton"] > button p {{
        margin:0 !important; color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-btn_scan_back_home [data-testid="stButton"] > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:block !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; color:#4A6648 !important; font-size:30px !important;
        font-family:"Material Symbols Rounded" !important; font-weight:650 !important;
        font-variation-settings:'FILL' 0, 'wght' 650, 'GRAD' 0, 'opsz' 32 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-btn_scan_back_home [data-testid="stButton"] > button:hover {{
        background:#F9F7EB !important; box-shadow:0 0 10px rgba(74,102,72,.22) !important;
    }}
    .biova-scan-title {{
        width:100% !important; color:#4A6648 !important; text-align:center !important;
        font-size:clamp(24px, 6vw, 34px) !important; font-weight:800 !important;
        line-height:1.1 !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-title-row .biova-scan-title {{
        position:relative !important; top:-16px !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row .biova-scan-title {{
        top:-16px !important;
        min-height:42px !important;
        display:flex !important;
        align-items:center !important;
        justify-content:center !important;
    }}
    .stApp:has(.biova-quiz-page-marker) .st-key-biova-scan-title-row .biova-quiz-title-spacer {{
        width:64px !important; height:64px !important;
        display:block !important; visibility:hidden !important;
    }}

    @media (max-width:480px) {{
        .st-key-biova-scan-title-row .biova-quiz-title-spacer {{
            width:52px !important; height:52px !important;
        }}
    }}

    /* Auth and scan use the same back icon button markup and appearance. */
    .st-key-biova-back-navigation div.stButton > button,
    .st-key-biova-back-navigation [data-testid="stButton"] > button,
    .st-key-biova-scan-title-row div.stButton > button,
    .st-key-biova-scan-title-row [data-testid="stButton"] > button,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back [data-testid="stButton"] > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:64px !important; min-width:64px !important; height:64px !important;
        min-height:64px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important; overflow:hidden !important;
    }}
    .st-key-biova-back-navigation div.stButton > button::before,
    .st-key-biova-back-navigation div.stButton > button::after,
    .st-key-biova-back-navigation [data-testid="stButton"] > button::before,
    .st-key-biova-back-navigation [data-testid="stButton"] > button::after,
    .st-key-biova-scan-title-row div.stButton > button::before,
    .st-key-biova-scan-title-row div.stButton > button::after,
    .st-key-biova-scan-title-row [data-testid="stButton"] > button::before,
    .st-key-biova-scan-title-row [data-testid="stButton"] > button::after,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button::before,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button::after,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back [data-testid="stButton"] > button::before,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back [data-testid="stButton"] > button::after {{
        display:none !important; content:none !important;
    }}
    .st-key-biova-back-navigation div.stButton > button [data-testid="stIconMaterial"],
    .st-key-biova-back-navigation [data-testid="stButton"] > button [data-testid="stIconMaterial"],
    .st-key-biova-scan-title-row div.stButton > button [data-testid="stIconMaterial"],
    .st-key-biova-scan-title-row [data-testid="stButton"] > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back [data-testid="stButton"] > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:block !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; color:#4A6648 !important;
        font-family:"Material Symbols Rounded" !important; font-size:30px !important;
        font-weight:650 !important; font-variation-settings:'FILL' 0, 'wght' 650, 'GRAD' 0, 'opsz' 32 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .st-key-biova-back-navigation div.stButton > button p,
    .st-key-biova-back-navigation [data-testid="stButton"] > button p,
    .st-key-biova-scan-title-row div.stButton > button p,
    .st-key-biova-scan-title-row [data-testid="stButton"] > button p,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button p,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back [data-testid="stButton"] > button p {{
        margin:0 !important; color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    /* This wrapper is shared by auth, scan, lesson, and quiz back buttons. */
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button,
    .stApp:has(.biova-login-page-marker) [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button,
    .stApp:has(.biova-login-page-marker) [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:64px !important; min-width:64px !important; height:64px !important;
        min-height:64px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important; overflow:hidden !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button::before,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button::after,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button::before,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button::after {{
        display:none !important; content:none !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button [data-testid="stIconMaterial"],
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:block !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; color:#4A6648 !important;
        font-family:"Material Symbols Rounded" !important; font-size:30px !important;
        font-weight:650 !important; font-variation-settings:'FILL' 0, 'wght' 650, 'GRAD' 0, 'opsz' 32 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button p,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button p {{
        margin:0 !important; color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button:hover,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon [data-testid="stButton"] > button:hover {{
        background:#F9F7EB !important; box-shadow:0 0 10px rgba(74,102,72,.22) !important;
    }}
    .st-key-biova-login-back div.stButton > button,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:64px !important; min-width:64px !important; height:64px !important;
        min-height:64px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important; overflow:hidden !important;
    }}
    .st-key-biova-login-back div.stButton > button [data-testid="stIconMaterial"],
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:block !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; color:#4A6648 !important;
        font-family:"Material Symbols Rounded" !important; font-size:30px !important;
        font-weight:650 !important; font-variation-settings:'FILL' 0, 'wght' 650, 'GRAD' 0, 'opsz' 32 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .st-key-biova-login-back div.stButton > button p,
    .stApp:has(.biova-login-page-marker) .st-key-biova-login-back div.stButton > button p {{
        margin:0 !important; color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}

    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi button,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; box-sizing:border-box !important;
        width:42px !important; min-width:42px !important; height:42px !important;
        min-height:42px !important; padding:0 !important; border:0 !important;
        border-radius:50% !important; background:#F9F7EB !important; color:#4A6648 !important;
        box-shadow:none !important; overflow:hidden !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi button [data-testid="stIconMaterial"],
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button [data-testid="stIconMaterial"] {{
        position:absolute !important; left:50% !important; top:50% !important;
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:1em !important; height:1em !important; line-height:1 !important;
        text-align:center !important; visibility:visible !important; opacity:1 !important;
        margin:0 !important; color:#4A6648 !important;
        font-family:"Material Symbols Rounded" !important; font-size:24px !important;
        font-weight:700 !important; font-variation-settings:'FILL' 0, 'wght' 700, 'GRAD' 0, 'opsz' 24 !important;
        transform:translate(-50%, -50%) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi button p,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button p {{
        margin:0 !important; color:transparent !important; font-size:0 !important; line-height:0 !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button::before,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button::after {{
        display:none !important; content:none !important; background:transparent !important;
        border:0 !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi button:hover,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button:hover {{
        background:#F9F7EB !important; box-shadow:0 0 10px rgba(74,102,72,.22) !important;
    }}

    /* Keep the shared back control compact and aligned on phone screens. */
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-navigation {{
        width:52px !important; min-width:52px !important; max-width:52px !important;
        height:52px !important; min-height:52px !important;
        margin:0 0 12px !important; padding:0 !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button,
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-navigation div.stButton > button {{
        width:52px !important; min-width:52px !important; max-width:52px !important;
        height:52px !important; min-height:52px !important;
        border-radius:50% !important; padding:0 !important;
    }}
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-icon div.stButton > button [data-testid="stIconMaterial"],
    .stApp [data-testid="stAppViewContainer"] .st-key-biova-back-navigation div.stButton > button [data-testid="stIconMaterial"] {{
        left:50% !important; top:50% !important; font-size:26px !important;
        transform:translate(-50%, -50%) !important;
    }}

    .stApp:has(.biova-edukasi-page-marker) .stVerticalBlock.st-key-biova-scan-result-card {{
        box-sizing:border-box !important; display:flex !important; flex-direction:column !important;
        gap:0 !important; width:100% !important; padding:10px clamp(14px, 3vw, 24px) 8px !important;
        border:1px solid #4A6648 !important; border-radius:28px !important;
        background:#E6E3D7 !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-card iframe {{
        display:block !important; width:100% !important; border:0 !important; background:transparent !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions {{
        width:100% !important; margin:8px auto 0 !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_result_finish {{
        width:42% !important; max-width:230px !important; margin:0 auto !important;
        transform:translateY(0) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_result_finish div.stButton > button {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:100% !important; min-height:48px !important; padding:8px 12px !important;
        border:0 !important; border-radius:14px !important; background:#4A6648 !important;
        color:#F9F7EB !important; font-size:16px !important; font-weight:800 !important;
        box-shadow:none !important; transition:background-color .22s ease, box-shadow .22s ease !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_result_finish button [data-testid="stIconMaterial"] {{
        font-size:20px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_result_finish div.stButton > button:hover {{
        background:#4A6648 !important; box-shadow:0 3px 9px rgba(74,102,72,.22) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_result_finish button * {{
        color:#F9F7EB !important;
    }}

    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_res_change_fail {{
        width:42% !important; max-width:230px !important; margin:0 auto !important;
        transform:translateY(0) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_res_change_fail div.stButton > button {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:100% !important; min-height:48px !important; padding:8px 12px !important;
        border:0 !important; border-radius:14px !important; background:#4A6648 !important;
        color:#F9F7EB !important; font-size:16px !important; font-weight:800 !important;
        box-shadow:none !important; transition:background-color .22s ease, box-shadow .22s ease !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_res_change_fail button [data-testid="stIconMaterial"] {{
        font-size:20px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_res_change_fail div.stButton > button:hover {{
        background:#4A6648 !important; box-shadow:0 3px 9px rgba(74,102,72,.22) !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-biova-scan-result-actions .st-key-btn_res_change_fail button * {{
        color:#F9F7EB !important;
    }}

    /* Quiz completion page: scoped to its marker so other cards stay untouched. */
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-layout {{
        box-sizing:border-box !important; width:min(100%, 610px) !important;
        margin:-20px auto 0; padding:0 !important;
        display:flex !important; flex-direction:column !important; gap:16px !important;
        color:#203E30 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-biova-quiz-result-header {{
        box-sizing:border-box !important; width:100% !important; min-height:88px !important;
        margin:0 auto 8px !important; padding:8px 12px !important;
        border-radius:0 !important; background:transparent !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-biova-quiz-result-header [data-testid="stHorizontalBlock"] {{
        width:100% !important; min-height:72px !important; align-items:center !important; gap:8px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-biova-quiz-result-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(1),
    .stApp:has(.biova-quiz-result-page-marker) .st-key-biova-quiz-result-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {{
        flex:0 0 58px !important;
        max-width:58px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-biova-quiz-result-header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {{
        flex:1 1 auto !important;
        min-width:0 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-page-title {{
        position:relative !important;
        top:0 !important;
        width:100% !important;
        color:#4A6648 !important;
        font-size:clamp(28px, 6vw, 36px) !important;
        font-weight:800 !important;
        line-height:1.1 !important;
        text-align:center !important;
        display:flex !important;
        align-items:center !important;
        justify-content:center !important;
    }}

    /* Fallback: ensure quiz-result header title shifts up even if :has() is unsupported. */
    .st-key-biova-quiz-result-header [data-testid="stColumn"]:nth-child(2) [data-testid="stMarkdownContainer"] {{
       top:0 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .biova-quiz-result-title-spacer {{
        width:58px !important; height:58px !important;
        display:block !important; visibility:hidden !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-back-edukasi .st-key-biova-back-icon,
    .stApp:has(.biova-quiz-result-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button {{
    .stApp:has(.biova-quiz-result-page-marker) .biova-quiz-result-title-spacer {{
    width:58px !important; height:58px !important;
    display:block !important; visibility:hidden !important;
}}

.stApp:has(.biova-quiz-result-page-marker) .st-key-back-edukasi .st-key-biova-back-icon,
.stApp:has(.biova-quiz-result-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button {{
    width:58px !important; min-width:58px !important; max-width:58px !important;
    height:58px !important; min-height:58px !important; max-height:58px !important;
    border-radius:50% !important; background:#F9F7EB !important;
}}

/* TAMBAHKAN CSS TOMBOL KEMBALI HASIL KUIS DI SINI */
.stApp:has(.biova-quiz-result-page-marker) .st-key-quiz-result-back-button button {{
    width:52px !important;
    height:52px !important;
    min-width:52px !important;
    min-height:52px !important;
    padding:0 !important;
    border-radius:50% !important;
    display:flex !important;
    align-items:center !important;
    justify-content:center !important;
    background:#F9F7EB !important;
    border:none !important;
    box-shadow:none !important;
}}

.stApp:has(.biova-quiz-result-page-marker) .st-key-quiz-result-back-button button [data-testid="stIconMaterial"] {{
    font-size:25px !important;
    color:#4A6648 !important;
}}
        width:58px !important; min-width:58px !important; max-width:58px !important;
        height:58px !important; min-height:58px !important; max-height:58px !important;
        border-radius:50% !important; background:#F9F7EB !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button [data-testid="stIconMaterial"] {{
        color:#4A6648 !important; font-size:30px !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon [data-testid="stButton"] {{
        border:0 !important; outline:0 !important; background:transparent !important;
        background-image:none !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button {{
        border:0 !important; outline:0 !important; background:#F9F7EB !important;
        background-image:none !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button::before,
    .stApp:has(.biova-edukasi-page-marker) .st-key-back-edukasi .st-key-biova-back-icon div.stButton > button::after {{
        display:none !important; content:none !important; background:none !important;
        border:0 !important; outline:0 !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-hero {{
        display:flex !important; flex-direction:column !important; align-items:center !important;
        text-align:center !important; gap:8px !important; margin:0 0 4px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-mascot {{
        position:relative !important; display:flex !important; align-items:center !important;
        justify-content:center !important; width:clamp(112px, 28vw, 172px) !important;
        height:clamp(112px, 28vw, 172px) !important; border-radius:0 !important;
        background:transparent !important; margin:0 auto 4px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-mascot::before {{
        content:none !important; display:none !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-mascot-image {{
        flex:0 0 150px !important; width:150px !important; height:150px !important;
        max-width:none !important; object-fit:contain !important;
        margin:0 !important; transform:none !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-hero h1 {{
        margin:0 !important; color:#203E30 !important; font-size:clamp(28px, 6vw, 40px) !important;
        line-height:1.12 !important; font-weight:850 !important; text-align:center !important;
        transform:translateY(-40px) !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-hero p {{
        max-width:560px !important; margin:0 !important; color:#4A6648 !important;
        font-size:clamp(17px, 3.8vw, 25px) !important; line-height:1.3 !important;
        font-weight:600 !important; text-align:center !important;
        transform:translateY(-50px) !important; margin-bottom:-50px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card,
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stat-card,
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leaderboard-card {{
        box-sizing:border-box !important; border:1px solid #4A6648 !important;
        border-radius:20px !important; background:#E6E3D7 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card {{
        display:flex !important; flex-direction:column !important; align-items:center !important;
        justify-content:center !important; min-height:112px !important; padding:10px 14px !important;
        color:#4A6648 !important; text-align:center !important; line-height:1.2 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card span {{ font-size:18px !important; font-weight:600 !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card strong {{ color:#203E30 !important; font-size:34px !important; line-height:1.15 !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card small {{ color:#4A6648 !important; font-size:18px !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stats {{
        display:grid !important; grid-template-columns:repeat(2, minmax(0, 1fr)) !important; gap:16px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stat-card {{
        display:flex !important; min-width:0 !important; min-height:112px !important;
        flex-direction:column !important; align-items:center !important; justify-content:center !important;
        padding:10px 8px !important; text-align:center !important; color:#4A6648 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stat-card strong {{
        color:#203E30 !important; font-size:clamp(24px, 5vw, 34px) !important; line-height:1.2 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stat-card span {{
        color:#4A6648 !important; font-size:clamp(14px, 3.3vw, 20px) !important; line-height:1.25 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leaderboard-card {{
        box-sizing:border-box !important; height:auto !important; min-height:0 !important;
        max-height:none !important; overflow:visible !important;
        padding:14px 18px !important; color:#203E30 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leaderboard-card h2 {{
        margin:0 0 6px !important; color:#203E30 !important; font-size:clamp(20px, 4.2vw, 27px) !important;
        line-height:1.2 !important; font-weight:850 !important; text-align:center !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-row {{
        display:grid !important; grid-template-columns:40px 48px minmax(0, 1fr) 72px !important;
        align-items:center !important; gap:8px !important; min-height:54px !important;
        padding:4px 2px !important; border-bottom:1px solid #C8D7C6 !important;
        color:#203E30 !important; font-size:17px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-row:last-child {{ border-bottom:0 !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-number {{
        display:block !important; width:auto !important; height:auto !important;
        color:#203E30 !important; font-size:17px !important; font-weight:750 !important;
        text-align:left !important; background:transparent !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-avatar {{
        display:flex !important; align-items:center !important; justify-content:center !important;
        width:38px !important; height:38px !important; overflow:hidden !important;
        border:1px solid #C8D7C6 !important; border-radius:50% !important;
        background:#F9F7EB !important; color:#4A6648 !important; font-size:13px !important;
        font-weight:800 !important; line-height:1 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-avatar img {{
        display:block !important; width:100% !important; height:100% !important; object-fit:cover !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-row > strong {{
        display:block !important; min-width:0 !important; margin:0 !important;
        line-height:1.2 !important; text-align:left !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-row.is-me strong {{ color:#4A6648 !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-stars {{
        display:flex !important; align-items:center !important; justify-content:flex-end !important;
        gap:5px !important; color:#203E30 !important; font-weight:800 !important;
        white-space:nowrap !important; line-height:1 !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-stars .biova-icon--reward {{
        display:block !important; flex:0 0 22px !important; width:22px !important; height:22px !important;
        margin:0 !important; vertical-align:middle !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .quiz-result-empty {{ padding:10px 0 !important; text-align:center !important; color:#4A6648 !important; }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-btn_quiz_result_done {{
        width:min(76%, 450px) !important; margin:28px auto 18px !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-btn_quiz_result_done div.stButton > button {{
        min-height:64px !important; border:0 !important; border-radius:12px !important;
        background:#4A6648 !important; color:#F9F7EB !important; font-size:clamp(16px, 3.7vw, 24px) !important;
        font-weight:700 !important; box-shadow:none !important;
    }}
    .stApp:has(.biova-quiz-result-page-marker) .st-key-btn_quiz_result_done div.stButton > button:hover {{ background:#4A6648 !important; }}
    @media (max-width:480px) {{
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-layout {{ gap:12px !important; padding-top:0 !important; }}
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-rank-card,
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-stat-card {{ min-height:92px !important; }}
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leaderboard-card {{ padding:12px !important; }}
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-leader-row {{ grid-template-columns:32px 40px minmax(0, 1fr) 62px !important; min-height:48px !important; gap:7px !important; font-size:15px !important; }}
        .stApp:has(.biova-quiz-result-page-marker) .quiz-result-avatar {{ width:34px !important; height:34px !important; }}
        .stApp:has(.biova-quiz-result-page-marker) .st-key-btn_quiz_result_done {{ width:88% !important; }}
    }}
    /* ===== BIOVA PHONE EXPERIENCE ON TABLET / DESKTOP ===== */
    /* Keep the mobile composition centered on larger screens. The real phone
       remains edge-to-edge on narrow screens; only larger viewports get a frame. */
    @media screen and (min-width: 600px) {{
        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            background:
                radial-gradient(ellipse at 50% 12%, rgba(187,221,156,.32), transparent 42%),
                #DDE3D9 !important;
        }}
        [data-testid="stMain"] {{
            display:flex !important;
            justify-content:center !important;
            width:100% !important;
            min-width:0 !important;
            background:transparent !important;
        }}
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            box-sizing:border-box !important;
            width:360px !important;
            min-width:360px !important;
            max-width:360px !important;
            margin:22px auto !important;
            padding:34px 12px 26px !important;
            border:8px solid #202923 !important;
            border-radius:44px !important;
            background:#E1E2DD !important;
            box-shadow:0 24px 70px rgba(23,43,31,.24),
                       0 4px 12px rgba(23,43,31,.12),
                       inset 0 0 0 1px rgba(255,255,255,.7) !important;
            position:relative !important;
            overflow:visible !important;
        }}
        .block-container::before,
        [data-testid="stMainBlockContainer"]::before {{
            content:"" !important;
            position:absolute !important;
            z-index:20 !important;
            top:10px !important;
            left:50% !important;
            transform:translateX(-50%) !important;
            width:76px !important;
            height:7px !important;
            border-radius:999px !important;
            background:#202923 !important;
            box-shadow:0 1px 1px rgba(255,255,255,.18) !important;
            pointer-events:none !important;
        }}
        /* Prevent Streamlit's default wide columns from escaping the phone. */
        .block-container [data-testid="stHorizontalBlock"] {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            gap:10px !important;
            box-sizing:border-box !important;
        }}
        .block-container [data-testid="stColumn"] {{
            flex:1 1 0% !important;
            width:0 !important;
            min-width:0 !important;
            max-width:100% !important;
            box-sizing:border-box !important;
        }}
        .block-container [data-testid="stElementContainer"],
        .block-container [data-testid="stImage"],
        .block-container iframe,
        .block-container img,
        .block-container video {{
            min-width:0 !important;
            max-width:100% !important;
            box-sizing:border-box !important;
        }}
        .block-container {{
            overflow-x:hidden !important;
        }}
    }}

    /* On an actual phone, remove the decorative device frame and use the full viewport. */
    @media screen and (max-width:599px) {{
        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            width:100% !important;
            max-width:100% !important;
            overflow-x:clip !important;
        }}
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            width:100% !important;
            min-width:0 !important;
            max-width:430px !important;
            margin:0 auto !important;
            border:0 !important;
            border-radius:0 !important;
            box-shadow:none !important;
            padding-top:20px !important;
            background:#E1E2DD !important;
        }}
        .block-container::before,
        [data-testid="stMainBlockContainer"]::before {{
            display:none !important;
            content:none !important;
        }}
    }}

    /* ===== COMPACT HEADER STAR COUNTER ===== */
    @media screen and (min-width: 600px) {{
        .biova-header-row {{
            width:100% !important;
            min-width:0 !important;
            gap:8px !important;
        }}
        .biova-header-stars {{
            flex:0 0 auto !important;
            gap:5px !important;
            white-space:nowrap !important;
        }}
        .biova-header-star-icon {{
            width:29px !important;
            height:29px !important;
            object-fit:contain !important;
        }}
        .biova-header-stars span {{
            font-size:23px !important;
            line-height:1 !important;
        }}
    }}

    /* ===== BIOVA HEADER STAR SIZE FIX ===== */
    @media screen and (min-width: 600px) {{
        .st-key-biova-header .biova-header-row .biova-header-stars {{
            display: flex !important;
            align-items: center !important;
            gap: 5px !important;
            padding: 0 !important;
            margin-left: auto !important;
            margin-right: 0 !important;
            height: auto !important;
        }}

        .st-key-biova-header .biova-header-stars img.biova-header-star-icon {{
            display: block !important;
            width: 25px !important;
            height: 25px !important;
            min-width: 25px !important;
            max-width: 25px !important;
            object-fit: contain !important;
        }}

        .st-key-biova-header .biova-header-stars span {{
            font-size: 20px !important;
            font-weight: 700 !important;
            line-height: 1 !important;
        }}
    }}
    /* ===== FINAL PHONE-CONTENT OVERRIDES ===== */
    /* The desktop browser can be wide while the app itself is only 360px.
       Use the phone container width, not the browser viewport, for layout. */
    @media screen and (min-width: 600px) {{
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            container-type: inline-size !important;
            container-name: biova-phone !important;
        }}
    }}

    @container biova-phone (max-width: 420px) {{
        .biova-home-heading,
        .biova-home-heading h2,
        .biova-home-heading p {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            white-space:normal !important;
            overflow-wrap:break-word !important;
            word-break:normal !important;
            box-sizing:border-box !important;
        }}
        .biova-home-heading h2 {{
            font-size:clamp(20px, 6cqw, 25px) !important;
            line-height:1.2 !important;
        }}
        .biova-home-heading p {{
            font-size:clamp(14px, 4cqw, 16px) !important;
            line-height:1.45 !important;
        }}
        .stVerticalBlock.st-key-biova-home-categories[data-testid="stVerticalBlock"] {{
            display:flex !important;
            flex-direction:column !important;
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            margin:0 0 16px !important;
            padding:0 !important;
            transform:none !important;
            left:auto !important;
            gap:12px !important;
            overflow:visible !important;
        }}
        .st-key-biova-home-categories [data-testid="stHorizontalBlock"] {{
            display:flex !important;
            flex-direction:column !important;
            flex-wrap:nowrap !important;
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            gap:12px !important;
        }}
        .st-key-biova-home-categories [data-testid="stColumn"] {{
            flex:1 1 auto !important;
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
        }}
        .stVerticalBlock.st-key-home-card-hewan[data-testid="stVerticalBlock"],
        .stVerticalBlock.st-key-home-card-tumbuhan[data-testid="stVerticalBlock"] {{
            display:flex !important;
            flex-direction:column !important;
            align-items:center !important;
            justify-content:center !important;
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            height:auto !important;
            min-height:250px !important;
            box-sizing:border-box !important;
            padding:16px 14px !important;
            overflow:hidden !important;
        }}
        .biova-home-card__head,
        .biova-home-card__title,
        .biova-home-category-copy {{
            display:flex !important;
            flex-direction:column !important;
            align-items:center !important;
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            box-sizing:border-box !important;
        }}
        .biova-home-category-art {{
            display:block !important;
            width:64px !important;
            height:64px !important;
            max-width:100% !important;
            object-fit:contain !important;
            flex:0 0 auto !important;
        }}
        .biova-home-category-copy h3,
        .biova-home-card__title h3 {{
            max-width:100% !important;
            white-space:normal !important;
            overflow-wrap:break-word !important;
            text-align:center !important;
        }}
        .biova-home-category-copy p,
        .biova-home-card__title p {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            white-space:normal !important;
            overflow-wrap:break-word !important;
            word-break:normal !important;
            text-align:center !important;
            line-height:1.4 !important;
        }}
        .st-key-home_explore_hewan,
        .st-key-home_explore_tumbuhan,
        .st-key-home_explore_hewan [data-testid="stButton"],
        .st-key-home_explore_tumbuhan [data-testid="stButton"] {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
        }}
        .st-key-home_explore_hewan button,
        .st-key-home_explore_tumbuhan button {{
            width:auto !important;
            max-width:100% !important;
            min-width:0 !important;
            white-space:normal !important;
        }}
        .stVerticalBlock.st-key-biova-panorama-banner[data-testid="stVerticalBlock"],
        .st-key-biova-panorama-banner {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
            margin-left:0 !important;
            margin-right:0 !important;
            transform:none !important;
            left:auto !important;
            box-sizing:border-box !important;
            overflow:hidden !important;
        }}
        .st-key-biova-panorama-banner [data-testid="stHorizontalBlock"] {{
            width:100% !important;
            max-width:100% !important;
            min-width:0 !important;
        }}
    }}

    </style>
    """
    st.html(_minify_css(css))
