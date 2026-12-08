"""Reads uploaded CSV / Excel files and finds the comment column."""
import pandas as pd

MAX_ROWS = 2000  # keeps free hosting responsive
PREFERRED_NAMES = ["comment", "comments", "text", "review", "reviews",
                   "feedback", "message", "sentence", "content", "description"]


class FileError(Exception):
    """Raised for any problem with the uploaded file (message is user-friendly)."""


def read_upload(uploaded_file):
    """Return a DataFrame from a .csv or .xlsx upload."""
    name = uploaded_file.name.lower()
    if not name.endswith((".csv", ".xlsx")):
        raise FileError("Unsupported file type. Please upload a .csv or .xlsx file.")
    try:
        if name.endswith(".csv"):
            try:
                df = pd.read_csv(uploaded_file)
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding="latin-1")
        else:
            df = pd.read_excel(uploaded_file, engine="openpyxl")
    except pd.errors.EmptyDataError:
        raise FileError("The file is empty.")
    except Exception:
        raise FileError("The file could not be read. It may be corrupted or badly formatted.")
    df = df.dropna(how="all")
    if df.empty:
        raise FileError("The file has no data rows.")
    if len(df) > MAX_ROWS:
        df = df.head(MAX_ROWS)
    return df


def detect_text_column(df):
    """Guess the comment column; returns its name or None."""
    for col in df.columns:
        if str(col).strip().lower() in PREFERRED_NAMES and _has_text(df[col]):
            return col
    best, best_len = None, 0.0
    for col in df.columns:
        if _has_text(df[col]):
            avg = df[col].dropna().astype(str).str.len().mean()
            if avg > best_len:
                best, best_len = col, avg
    return best


def _has_text(series):
    """True if the column holds real text (not just numbers)."""
    strings = [v for v in series.dropna() if isinstance(v, str) and v.strip()]
    return len(strings) > 0
