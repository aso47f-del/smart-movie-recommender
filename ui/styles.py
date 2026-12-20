import streamlit as st
from config.settings import NO_POSTER_PATH

LOGO_PATH = "assets/vuesaga-logo.png"


def configure_page() -> None:
    st.set_page_config(
        page_title="VueSaga — Smart Movie, TV & Anime Hub",
        page_icon=LOGO_PATH,
        layout="wide",
    )


def apply_custom_styles() -> None:
    st.markdown(
        """
        <style>
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .block-container, div[data-testid="stVerticalBlock"] > div {
            animation: fadeIn 0.35s ease-in-out;
        }
        div[data-testid="stImage"] img {
            border-radius: 12px;
            transition: transform 0.3s ease-in-out, box-shadow 0.3s ease-in-out;
        }
        div[data-testid="stImage"] img:hover {
            transform: scale(1.03);
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.4);
        }
        .media-info {
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 0.4rem;
            text-align: center;
        }
        .media-rating { color: #ffb703; }
        .media-match { color: #2ec4b6; }
        .stApp { background: #0b0b0f; }
        .media-section-title {
            font-size: 1.45rem;
            font-weight: 800;
            margin: 1.2rem 0 .35rem;
            border-left: 4px solid #f5c518;
            padding-left: .65rem;
        }
        .home-subtitle { color: #b8b8c4; margin-top: -.5rem; }
        div[data-testid="stHorizontalBlock"] { gap: 1rem; }
        .top-brand { font-size: 1.35rem; font-weight: 900; letter-spacing: -.4px; }
        .top-brand span { color: #f5c518; }
        .brand-title {
            font-size: clamp(1.75rem, 3.2vw, 2.75rem);
            font-weight: 900;
            letter-spacing: -0.3px;
            line-height: 1.1;
            background: linear-gradient(90deg, #ffffff 0%, #56ccf2 55%, #9b51e0 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: inline-block;
            white-space: nowrap;
        }
        div.stButton > button[kind="secondary"] {
            background: #19191f;
            border: 1px solid #35353d;
        }
        [data-testid="stCaptionContainer"] { color: #b8b8c4; }

        div[data-baseweb="popover"] {
            min-width: 320px !important;
            max-width: min(560px, 90vw) !important;
        }
        div[data-baseweb="popover"] ul[role="listbox"] {
            max-height: 420px !important;
            overflow-y: auto !important;
            padding: 6px !important;
        }
        div[data-baseweb="popover"] li[role="option"] {
            min-height: 46px !important;
            padding: 10px 14px !important;
            font-size: 1rem !important;
            line-height: 1.45 !important;
            white-space: normal !important;
            overflow-wrap: anywhere !important;
            border-radius: 8px !important;
        }
        div[data-baseweb="select"] > div { min-height: 44px; }
        @media (max-width: 760px) {
            div[data-baseweb="popover"] { min-width: min(290px, 88vw) !important; }
            .block-container { padding-left: .7rem; padding-right: .7rem; }
            .media-section-title { font-size: 1.1rem; }
            div[data-testid="stHorizontalBlock"] { gap: .35rem; }
            .brand-title { white-space: normal; }
        }
        div.stButton > button {
            width: 100%;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 700;
            height: 2.8rem;
            white-space: normal;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .login-logo-wrap {
            display: flex;
            justify-content: center;
            margin: 0.5rem 0 0.75rem 0;
        }
        .login-logo-wrap img {
            border-radius: 24px !important;
            box-shadow: 0 12px 35px rgba(86, 204, 242, 0.22), 0 4px 16px rgba(155, 81, 224, 0.18) !important;
            border: 1px solid rgba(255, 255, 255, 0.08);
            max-width: 190px;
        }
        .login-subtitle {
            text-align: center;
            color: #b8b8c4;
            font-size: 0.95rem;
            margin: -0.25rem 0 1.25rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
