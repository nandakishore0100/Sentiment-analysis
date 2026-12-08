"""Small HTML helpers (Lucide-style icons, cards, loader) used by the pages.

Every string is built on ONE line: Streamlit's markdown turns indented or
blank-line-separated HTML into code blocks. Only static text and numbers are
inserted, except the user's comment, which is escaped with html.escape.
"""
import html

_PATHS = {
    "logo": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8"/><path d="M8 13h5"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "thumbs-up": '<path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/>',
    "thumbs-down": '<path d="M17 14V2"/><path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"/>',
    "percent": '<line x1="19" x2="5" y1="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "pen": '<path d="M12 20h9"/><path d="M16.38 3.62a1 1 0 0 1 3 3L7.37 18.64a2 2 0 0 1-.86.5l-2.87.84a.5.5 0 0 1-.62-.62l.84-2.87a2 2 0 0 1 .5-.86z"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M8 13h2"/><path d="M14 13h2"/><path d="M8 17h2"/><path d="M14 17h2"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "cpu": '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "x": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "inbox": '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
}


def icon(name, size=20):
    """Return an inline Lucide-style SVG icon."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{_PATHS[name]}</svg>')


def sidebar_brand():
    return (f'<div class="side-brand"><div class="logo-mark">{icon("logo", 22)}</div>'
            '<div><div class="t">Sentiment Analysis</div><div class="s">AI Analytics</div></div></div>')


def page_header(title, subtitle, icon_name):
    return (f'<div class="page-head"><div class="icon-box">{icon(icon_name, 22)}</div>'
            f'<div><h1>{title}</h1><p>{subtitle}</p></div></div>')


def hero(model_id):
    return (f'<div class="hero"><div class="logo-mark">{icon("logo", 30)}</div><div>'
            '<h1>Sentiment Analysis</h1>'
            '<p class="tag">Understand the feeling behind every comment.</p>'
            '<div class="chips">'
            f'<span class="chip">{icon("cpu", 14)} DistilBERT · SST-2</span>'
            f'<span class="chip">{icon("globe", 14)} English</span>'
            f'<span class="chip pos">{icon("thumbs-up", 14)} POSITIVE</span>'
            f'<span class="chip neg">{icon("thumbs-down", 14)} NEGATIVE</span>'
            '</div></div></div>')


def card_header(icon_name, title, subtitle=""):
    sub = f'<div class="cs">{subtitle}</div>' if subtitle else ""
    return (f'<div class="card-head"><div class="icon-box sm">{icon(icon_name, 18)}</div>'
            f'<div><div class="ct">{title}</div>{sub}</div></div>')


def metric_card(icon_name, label, value, tone=""):
    """tone is '', 'pos' or 'neg' (green/red are reserved for sentiment)."""
    return (f'<div class="metric-card"><div class="icon-box {tone}">{icon(icon_name, 20)}</div>'
            f'<div><div class="m-label">{label}</div><div class="m-value {tone}">{value}</div></div></div>')


def metric_grid(cards):
    return f'<div class="metric-grid">{"".join(cards)}</div>'


def distribution_bar(stats):
    """Stacked positive/negative bar computed from the real counts."""
    total = stats["total"]
    if not total:
        return empty_state("chart", "No data yet", "Analyse a comment to see the distribution.")
    pos_w = stats["pos"] / total * 100
    neg_w = stats["neg"] / total * 100
    return (f'<div class="dist-bar"><span class="seg pos" style="width:{pos_w:.2f}%"></span>'
            f'<span class="seg neg" style="width:{neg_w:.2f}%"></span></div>'
            '<div class="dist-legend">'
            f'<span><i class="dot pos"></i>Positive <b>{stats["pos"]}</b> ({stats["pos_pct"]}%)</span>'
            f'<span><i class="dot neg"></i>Negative <b>{stats["neg"]}</b> ({stats["neg_pct"]}%)</span></div>')


def model_info(model_id):
    rows = [("Model", model_id), ("Architecture", "DistilBERT (fine-tuned on SST-2)"),
            ("Output", "POSITIVE / NEGATIVE"), ("Language", "English"), ("Max length", "512 tokens")]
    body = "".join(f"<div class='info-row'><span>{k}</span><b>{v}</b></div>" for k, v in rows)
    return f'<div class="info-list">{body}</div>'


def loader(title, detail):
    return ('<div class="loader"><div class="ring"></div><div>'
            f'<b>{title}</b><small>{detail}</small>'
            '<div class="bars"><i></i><i></i><i></i><i></i></div></div></div>')


def result_card(result):
    """Single-comment result. Label and confidence come straight from the model."""
    label = result["Predicted Sentiment"]
    conf = result["Confidence"]
    tone = "pos" if label == "POSITIVE" else "neg"
    icon_name = "check" if tone == "pos" else "x"
    quote = html.escape(result["Comment"])
    if len(quote) > 400:
        quote = quote[:400] + "…"
    return (f'<div class="result-card {tone}"><div class="result-top">'
            f'<div class="result-label-wrap"><div class="icon-box {tone}">{icon(icon_name, 24)}</div>'
            f'<div><div class="result-kicker">Predicted sentiment</div><div class="result-label">{label}</div></div></div>'
            f'<div class="result-conf"><div class="result-kicker">Confidence</div><div class="num">{conf:.2f}%</div></div></div>'
            f'<div class="meter"><span style="width:{min(conf, 100):.2f}%"></span></div>'
            f'<p class="result-quote">“{quote}”</p></div>')


def empty_state(icon_name, title, text):
    return (f'<div class="empty"><div class="icon-box">{icon(icon_name, 24)}</div>'
            f'<b>{title}</b>{text}</div>')


def sidebar_stats(stats):
    return ('<div class="side-stats">'
            f'<div class="side-row">Comments analysed<b>{stats["total"]}</b></div>'
            f'<div class="side-row">Positive<b class="pos">{stats["pos"]} · {stats["pos_pct"]}%</b></div>'
            f'<div class="side-row">Negative<b class="neg">{stats["neg"]} · {stats["neg_pct"]}%</b></div></div>')


def sidebar_model(model_id):
    return ('<div class="side-model"><b>Model</b><br><code>' + model_id + '</code><br>'
            'Local Transformers pipeline · English · POSITIVE / NEGATIVE with real probability scores.</div>')
