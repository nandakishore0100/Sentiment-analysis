"""Light text cleaning. We keep the text natural so the model sees full meaning."""
import re


def clean_text(value):
    """Return a tidy string; None, NaN and non-text values become ''."""
    if not isinstance(value, str):
        return ""
    return re.sub(r"\s+", " ", value).strip()
