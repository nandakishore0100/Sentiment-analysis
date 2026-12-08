"""Injects the theme stylesheet (assets/styles.css) into the Streamlit page."""
import re
from pathlib import Path

import streamlit as st

CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "styles.css"


@st.cache_data(show_spinner=False)
def _load_css():
    """Read and minify the stylesheet once (blank lines would break markdown HTML)."""
    css = CSS_PATH.read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)  # drop comments
    return re.sub(r"\s+", " ", css).strip()


def inject_css():
    """Call once at the top of app.py, right after st.set_page_config()."""
    st.markdown(f"<style>{_load_css()}</style>", unsafe_allow_html=True)
