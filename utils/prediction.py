"""Runs the real model on one or many comments."""
import pandas as pd

from models.sentiment_model import LABEL_MAP, explain_error, load_model
from utils.preprocessing import clean_text

BATCH_SIZE = 16


class PredictionError(Exception):
    """Raised when the model fails while predicting."""


def _classify(texts):
    """Send texts to the model; returns a list of (label, confidence %)."""
    model = load_model()
    try:
        # truncation=True cuts texts over 512 tokens (the model's limit)
        raw = model(texts, truncation=True, max_length=512, batch_size=BATCH_SIZE)
    except Exception as exc:
        raise PredictionError(explain_error(exc)) from exc
    out = []
    for item in raw:
        label = LABEL_MAP.get(item["label"].upper(), item["label"].upper())
        out.append((label, round(float(item["score"]) * 100, 2)))
    return out


def predict_single(text):
    """Classify one comment. Raises ValueError if it is blank."""
    text = clean_text(text)
    if not text:
        raise ValueError("Please enter a comment first.")
    label, conf = _classify([text])[0]
    return {"Comment": text, "Predicted Sentiment": label, "Confidence": conf}


def predict_many(comments, progress_callback=None):
    """Classify a pandas Series of comments one by one (in batches).

    Returns (results DataFrame, number of skipped blank/missing rows).
    """
    cleaned = [clean_text(v) for v in comments]
    valid = [t for t in cleaned if t]
    skipped = len(cleaned) - len(valid)
    if not valid:
        raise ValueError("All comments in the selected column are empty.")

    labels, confs = [], []
    chunk = 32
    for start in range(0, len(valid), chunk):
        for label, conf in _classify(valid[start:start + chunk]):
            labels.append(label)
            confs.append(conf)
        if progress_callback:
            progress_callback(min(start + chunk, len(valid)) / len(valid))

    df = pd.DataFrame(
        {"Comment": valid, "Predicted Sentiment": labels, "Confidence": confs}
    )
    return df, skipped
