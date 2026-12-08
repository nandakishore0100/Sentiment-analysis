"""Session-state storage, summary statistics and table helpers."""
import pandas as pd
import streamlit as st

from components import ui

COLUMNS = ["Comment", "Predicted Sentiment", "Confidence"]


def results_dataframe():
    """All results analysed in this session."""
    return pd.DataFrame(st.session_state.get("results", []), columns=COLUMNS)


def add_results(rows):
    """Append a list of result dicts to the session."""
    st.session_state.setdefault("results", []).extend(rows)


def compute_stats(df):
    """Totals and percentages, all computed from the analysed results."""
    total = len(df)
    pos = int((df["Predicted Sentiment"] == "POSITIVE").sum()) if total else 0
    neg = int((df["Predicted Sentiment"] == "NEGATIVE").sum()) if total else 0
    return {
        "total": total, "pos": pos, "neg": neg,
        "pos_pct": round(pos / total * 100, 1) if total else 0.0,
        "neg_pct": round(neg / total * 100, 1) if total else 0.0,
    }


def render_metrics(stats):
    """Five raised metric cards in a responsive grid."""
    cards = [
        ui.metric_card("layers", "Total analysed", stats["total"]),
        ui.metric_card("thumbs-up", "Positive", stats["pos"], "pos"),
        ui.metric_card("thumbs-down", "Negative", stats["neg"], "neg"),
        ui.metric_card("percent", "Positive %", f'{stats["pos_pct"]}%', "pos"),
        ui.metric_card("percent", "Negative %", f'{stats["neg_pct"]}%', "neg"),
    ]
    st.markdown(ui.metric_grid(cards), unsafe_allow_html=True)


def style_table(df):
    """Color-code the sentiment column and format confidence as a percentage."""
    def color(v):
        if v == "POSITIVE":
            return "color:#16A36A;background-color:#E6F6EF;font-weight:700"
        return "color:#DC4545;background-color:#FCEBEB;font-weight:700"
    return df.style.map(color, subset=["Predicted Sentiment"]).format({"Confidence": "{:.2f}%"})


def csv_bytes(df):
    """CSV download content with confidence written as a percentage."""
    out = df.copy()
    out["Confidence"] = out["Confidence"].map(lambda x: f"{x:.2f}%")
    return out.to_csv(index=False).encode("utf-8")
