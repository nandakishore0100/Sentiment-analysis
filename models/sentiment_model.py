"""Loads the Hugging Face sentiment model and maps its labels."""
import os

import streamlit as st
from dotenv import load_dotenv
from transformers import pipeline

load_dotenv()  # reads a local .env file if present (ignored on Streamlit Cloud)

MODEL_ID = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"

# The model already outputs POSITIVE / NEGATIVE; LABEL_x names are a safety net.
LABEL_MAP = {
    "POSITIVE": "POSITIVE",
    "NEGATIVE": "NEGATIVE",
    "LABEL_1": "POSITIVE",
    "LABEL_0": "NEGATIVE",
}


class ModelLoadError(Exception):
    """Raised when the model cannot be loaded. The message is safe to show users."""


def get_hf_token():
    """Return the token from env vars or Streamlit secrets (never hardcoded)."""
    token = os.getenv("HF_TOKEN")
    if token:
        return token
    try:
        return st.secrets.get("HF_TOKEN")
    except Exception:  # no secrets file exists locally
        return None


def explain_error(exc):
    """Turn a technical error into a friendly message."""
    text = str(exc).lower()
    if "429" in text or "rate limit" in text:
        return "Hugging Face rate limit reached. Wait a minute, or add an HF_TOKEN."
    if "401" in text or "403" in text:
        return "Hugging Face rejected the access token. Check HF_TOKEN."
    if "404" in text or "not found" in text:
        return "The model was not found on Hugging Face. It may be unavailable."
    if "connection" in text or "timed out" in text or "resolve" in text:
        return "Could not reach Hugging Face. Check your internet connection."
    if "memory" in text:
        return "Not enough memory to load the model."
    return f"Unexpected error while using the model: {exc}"


@st.cache_resource(show_spinner="Loading the sentiment model (first run downloads ~260 MB)...")
def load_model():
    """Load the pipeline once and reuse it across reruns."""
    try:
        return pipeline("sentiment-analysis", model=MODEL_ID, token=get_hf_token())
    except Exception as exc:
        raise ModelLoadError(explain_error(exc)) from exc
