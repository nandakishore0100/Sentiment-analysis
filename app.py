"""Sentiment Analysis dashboard - run with: streamlit run app.py"""
import streamlit as st

from components import ui
from components.charts import sentiment_bar, sentiment_pie
from components.dashboard import (add_results, compute_stats, csv_bytes,
                                  render_metrics, results_dataframe, style_table)
from components.styles import inject_css
from models.sentiment_model import MODEL_ID, ModelLoadError
from utils.file_handler import MAX_ROWS, FileError, detect_text_column, read_upload
from utils.prediction import PredictionError, predict_many, predict_single
from utils.preprocessing import clean_text

st.set_page_config(page_title="Sentiment Analysis", page_icon="💬", layout="wide",
                   initial_sidebar_state="auto")
inject_css()

# Navigation: page name -> Material icon shown in the sidebar
PAGES = {"Dashboard": "dashboard", "Single Comment": "edit_note",
         "Bulk Upload": "upload_file", "Analytics": "analytics"}

st.session_state.setdefault("results", [])
st.session_state.setdefault("last_bulk", None)
st.session_state.setdefault("last_single", None)
st.session_state.setdefault("page", "Dashboard")


def go_to(page):
    """Button callback: jump to another page."""
    st.session_state["page"] = page


def clear_all():
    """Button callback: wipe every result stored in this session."""
    st.session_state["results"] = []
    st.session_state["last_bulk"] = None
    st.session_state["last_single"] = None


def card_title(icon_name, title, subtitle=""):
    st.markdown(ui.card_header(icon_name, title, subtitle), unsafe_allow_html=True)


# --------------------------------------------------------------- pages
def page_dashboard():
    df = results_dataframe()
    stats = compute_stats(df)
    st.markdown(ui.hero(MODEL_ID), unsafe_allow_html=True)
    render_metrics(stats)

    left, right = st.columns([3, 2], gap="medium")
    with left:
        with st.container(border=True):
            card_title("chart", "Sentiment distribution",
                       "Positive vs negative comments in this session")
            st.markdown(ui.distribution_bar(stats), unsafe_allow_html=True)
            st.write("")
            b1, b2 = st.columns(2)
            b1.button("Analyse a comment", icon=":material/edit_note:", type="primary",
                      width="stretch", on_click=go_to, args=("Single Comment",))
            b2.button("Upload a file", icon=":material/upload_file:", width="stretch",
                      on_click=go_to, args=("Bulk Upload",))
    with right:
        with st.container(border=True):
            card_title("cpu", "Model information", "Pretrained Hugging Face model")
            st.markdown(ui.model_info(MODEL_ID), unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        card_title("inbox", "Latest results", "The 10 most recent analyses")
        if df.empty:
            st.markdown(ui.empty_state("inbox", "No comments analysed yet",
                                       "Use Single Comment or Bulk Upload to get started."),
                        unsafe_allow_html=True)
        else:
            st.dataframe(style_table(df.tail(10).iloc[::-1]), width="stretch", hide_index=True)


def page_single():
    st.markdown(ui.page_header("Single comment analysis",
                               "Paste a comment and the model will judge its overall meaning.",
                               "pen"), unsafe_allow_html=True)
    with st.container(border=True):
        card_title("pen", "Your comment", "English text works best")
        text = st.text_area("Comment", height=180, placeholder="Enter your comment here...",
                            label_visibility="collapsed", key="single_text")
        analyse = st.button("Analyse Sentiment", type="primary", icon=":material/psychology:")

    slot = st.empty()  # holds the animated loader while the model runs
    if analyse:
        if not clean_text(text):
            st.warning("Please enter a comment first.")
        else:
            slot.markdown(ui.loader("Analysing sentiment…", "Running DistilBERT on your comment"),
                          unsafe_allow_html=True)
            try:
                result = predict_single(text)
            except ValueError as e:
                st.warning(str(e))
            except (ModelLoadError, PredictionError) as e:
                st.error(str(e))
            else:
                add_results([result])
                st.session_state["last_single"] = result
            slot.empty()

    result = st.session_state["last_single"]
    if result:
        st.markdown(ui.result_card(result), unsafe_allow_html=True)


def page_bulk():
    st.markdown(ui.page_header("Bulk upload",
                               "Analyse every comment in a CSV or Excel file.", "file"),
                unsafe_allow_html=True)
    with st.container(border=True):
        card_title("file", "Upload your file",
                   f"CSV or Excel (.xlsx) · one comment per row · up to {MAX_ROWS} rows")
        uploaded = st.file_uploader("Drag and drop a CSV or Excel file", type=["csv", "xlsx"],
                                    label_visibility="collapsed")
        if uploaded is not None:
            try:
                df = read_upload(uploaded)
            except FileError as e:
                st.error(str(e))
            else:
                cols = list(df.columns)
                guess = detect_text_column(df)
                if guess is None:
                    st.warning("No text column could be detected automatically. "
                               "Choose the comment column manually below.")
                    guess = cols[0]
                else:
                    st.info(f"Detected comment column: **{guess}**")
                column = st.selectbox("Comment column", cols, index=cols.index(guess))
                st.caption(f"Preview · {len(df)} rows")
                st.dataframe(df.head(5), width="stretch", hide_index=True)

                if st.button("Analyse all comments", type="primary", icon=":material/bolt:"):
                    slot = st.empty()
                    slot.markdown(ui.loader("Analysing comments…",
                                            "Each comment is classified individually"),
                                  unsafe_allow_html=True)
                    bar = st.progress(0.0)
                    try:
                        out, skipped = predict_many(df[column], lambda p: bar.progress(p))
                    except ValueError as e:
                        st.warning(str(e))
                    except (ModelLoadError, PredictionError) as e:
                        st.error(str(e))
                    else:
                        add_results(out.to_dict("records"))
                        st.session_state["last_bulk"] = (out, skipped)
                    slot.empty()
                    bar.empty()

    if st.session_state["last_bulk"] is not None:
        out, skipped = st.session_state["last_bulk"]
        st.write("")
        st.info(f"Analysed {len(out)} comments.")
        if skipped:
            st.info(f"{skipped} blank or missing rows were skipped.")
        render_metrics(compute_stats(out))
        with st.container(border=True):
            card_title("layers", "Results", "Comment · Predicted Sentiment · Confidence")
            st.dataframe(style_table(out), width="stretch", hide_index=True)
            st.download_button("Download results (CSV)", csv_bytes(out), "sentiment_results.csv",
                               "text/csv", type="primary", icon=":material/download:")


def page_analytics():
    st.markdown(ui.page_header("Analytics", "Statistics and charts for everything analysed "
                               "in this session.", "chart"), unsafe_allow_html=True)
    df = results_dataframe()
    if df.empty:
        st.markdown(ui.empty_state("chart", "Nothing to chart yet",
                                   "Analyse some comments to see statistics and charts."),
                    unsafe_allow_html=True)
        st.write("")
        st.button("Analyse a comment", icon=":material/edit_note:", type="primary",
                  on_click=go_to, args=("Single Comment",))
        return

    render_metrics(compute_stats(df))
    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True):
            card_title("percent", "Positive vs negative", "Share of all analysed comments")
            st.plotly_chart(sentiment_pie(df), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            card_title("chart", "Sentiment distribution", "Number of comments per sentiment")
            st.plotly_chart(sentiment_bar(df), width="stretch", config={"displayModeBar": False})

    st.write("")
    with st.container(border=True):
        card_title("layers", "All results", "Every comment analysed in this session")
        st.dataframe(style_table(df), width="stretch", hide_index=True)
        st.download_button("Download all results (CSV)", csv_bytes(df), "all_results.csv",
                           "text/csv", type="primary", icon=":material/download:", key="dl_all")


# --------------------------------------------------------------- layout
with st.sidebar:
    st.markdown(ui.sidebar_brand(), unsafe_allow_html=True)
    st.markdown('<div class="side-label">Navigation</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", list(PAGES), key="page", label_visibility="collapsed",
                    format_func=lambda p: f":material/{PAGES[p]}: {p}")

{"Dashboard": page_dashboard, "Single Comment": page_single,
 "Bulk Upload": page_bulk, "Analytics": page_analytics}[page]()

# The sidebar stats are drawn after the page runs so they always show fresh numbers.
with st.sidebar:
    st.markdown('<div class="side-label">Session</div>', unsafe_allow_html=True)
    st.markdown(ui.sidebar_stats(compute_stats(results_dataframe())), unsafe_allow_html=True)
    st.write("")
    st.button("Clear All Results", icon=":material/delete:", width="stretch", on_click=clear_all)
    st.markdown('<div class="side-label">Model</div>', unsafe_allow_html=True)
    st.markdown(ui.sidebar_model(MODEL_ID), unsafe_allow_html=True)
