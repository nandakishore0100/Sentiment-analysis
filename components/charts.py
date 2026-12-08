"""Plotly charts styled to match the white and royal blue theme."""
import pandas as pd
import plotly.express as px

NAVY = "#102A56"
BORDER = "#D8E5F5"
# Green and red are reserved for sentiment results.
COLORS = {"POSITIVE": "#16A36A", "NEGATIVE": "#DC4545"}
FONT = "Inter, Segoe UI, system-ui, sans-serif"


def _counts(results_df):
    counts = results_df["Predicted Sentiment"].value_counts()
    return pd.DataFrame({
        "Sentiment": ["POSITIVE", "NEGATIVE"],
        "Count": [int(counts.get("POSITIVE", 0)), int(counts.get("NEGATIVE", 0))],
    })


def _style(fig, height=340, legend_y=-0.05):
    """Shared look: transparent background, navy text, clean bottom legend."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=NAVY, size=13),
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="h", yanchor="top", y=legend_y, xanchor="center", x=0.5,
                    title_text="", font=dict(size=13)),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER, font=dict(family=FONT, color=NAVY)),
    )
    return fig


def sentiment_pie(results_df):
    """Donut chart of positive vs negative (counts from the session results)."""
    fig = px.pie(_counts(results_df), names="Sentiment", values="Count",
                 color="Sentiment", color_discrete_map=COLORS, hole=0.55)
    fig.update_traces(textinfo="percent+value", textfont=dict(color="#FFFFFF", size=14),
                      marker=dict(line=dict(color="#FFFFFF", width=3)),
                      hovertemplate="%{label}: %{value} comments (%{percent})<extra></extra>")
    return _style(fig)


def sentiment_bar(results_df):
    """Bar chart of the sentiment distribution."""
    fig = px.bar(_counts(results_df), x="Sentiment", y="Count", color="Sentiment",
                 color_discrete_map=COLORS, text="Count")
    fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0,
                      hovertemplate="%{x}: %{y} comments<extra></extra>")
    fig.update_xaxes(title_text="", showline=True, linecolor=BORDER)
    fig.update_yaxes(title_text="Comments", gridcolor=BORDER, zeroline=False, rangemode="tozero")
    fig.update_layout(bargap=0.45)
    return _style(fig, legend_y=-0.18)
