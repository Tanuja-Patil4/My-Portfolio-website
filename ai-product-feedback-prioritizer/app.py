"""Streamlit dashboard for analysing fictional product-feedback data."""

from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="AI Product Feedback Prioritizer", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "customer_feedback.csv"

SENTIMENT_KEYWORDS = {
    "Negative": [
        "cannot", "can't", "fails", "fail", "error", "charged twice", "freezes",
        "stopped", "disappear", "difficult", "confusing", "hard", "loops", "cuts off",
        "too long", "without an explanation", "no warning", "resets",
    ],
    "Positive": [
        "like", "helpful", "great", "appreciate", "intuitive", "easier",
        "straightforward", "recommend", "save time",
    ],
}


@st.cache_data
def load_feedback(path: Path) -> pd.DataFrame:
    """Load the supplied fictional feedback dataset."""
    return pd.read_csv(path, parse_dates=["date"])


def get_sentiment(text: str) -> str:
    """Assign a simple sentiment label using clear keyword rules."""
    text = text.lower()
    if any(keyword in text for keyword in SENTIMENT_KEYWORDS["Negative"]):
        return "Negative"
    if any(keyword in text for keyword in SENTIMENT_KEYWORDS["Positive"]):
        return "Positive"
    return "Neutral"


def get_category(text: str) -> str:
    """Classify feedback into a practical product-management category."""
    text = text.lower()
    performance_words = ["slow", "takes too long", "freeze", "freezes", "load"]
    bug_words = [
        "fails", "fail", "error", "charged twice", "stopped", "disappear", "loops",
        "resets", "cuts off", "does not include", "syncing",
    ]
    feature_words = [
        "please add", "please support", "would be useful", "needs a way", "allow us",
        "ability to", "custom fields", "dark mode",
    ]
    ux_words = [
        "cannot find", "confusing", "unclear", "difficult", "hard to", "no warning",
        "does not show", "keyboard", "page reader", "pricing options",
    ]

    if any(word in text for word in performance_words):
        return "Performance"
    if any(word in text for word in bug_words):
        return "Bug"
    if any(word in text for word in feature_words):
        return "Feature Request"
    if any(word in text for word in ux_words):
        return "UX"
    return "Other"


def analyse_feedback(feedback: pd.DataFrame) -> pd.DataFrame:
    """Add sentiment, category, frequency, impact, and priority fields."""
    analysed = feedback.copy()
    analysed["sentiment"] = analysed["feedback_text"].apply(get_sentiment)
    analysed["category"] = analysed["feedback_text"].apply(get_category)
    analysed["frequency"] = analysed.groupby("category")["feedback_id"].transform("count")

    sentiment_points = {"Negative": 3, "Neutral": 1, "Positive": 0}
    impact_points = {"Enterprise": 3, "Mid-market": 2, "Small business": 2, "Individual": 1}
    analysed["sentiment_points"] = analysed["sentiment"].map(sentiment_points)
    analysed["frequency_points"] = analysed["frequency"].apply(
        lambda count: 3 if count >= 8 else 2 if count >= 5 else 1
    )
    analysed["business_impact_points"] = analysed["customer_type"].map(impact_points)
    analysed["priority_score"] = (
        analysed["sentiment_points"]
        + analysed["frequency_points"]
        + analysed["business_impact_points"]
    )
    analysed["priority"] = pd.cut(
        analysed["priority_score"], bins=[-1, 4, 6, float("inf")],
        labels=["Low", "Medium", "High"],
    ).astype(str)
    return analysed


def build_insights(analysed: pd.DataFrame) -> list[str]:
    """Create concise, data-driven recommendations for the PM view."""
    category_counts = analysed["category"].value_counts()
    top_category, top_count = category_counts.index[0], category_counts.iloc[0]
    high_priority = analysed[analysed["priority"] == "High"]
    affected_segment = high_priority["customer_type"].value_counts().index[0]
    negative_count = (analysed["sentiment"] == "Negative").sum()
    return [
        f"**Focus area:** {top_category} is the most common category, appearing in "
        f"{top_count} of {len(analysed)} feedback items. Review these items together "
        "to identify a shared root cause.",
        f"**Customer impact:** High-priority items are most frequently reported by "
        f"{affected_segment} customers. Validate these issues with that segment before "
        "the next roadmap review.",
        f"**Recommended action:** {negative_count} items are negative. Triage the "
        "highest-scoring bugs and performance issues first, then convert recurring "
        "feature requests into discovery opportunities.",
    ]


try:
    feedback_data = load_feedback(DATA_PATH)
except FileNotFoundError:
    st.error("The demo dataset could not be found. Expected: data/customer_feedback.csv")
    st.stop()

analysed_data = analyse_feedback(feedback_data)

st.markdown(
    """
    <style>
        #MainMenu, header, footer {visibility: hidden;}
        .stApp {background: #F8FAFC; color: #1E293B;}
        .block-container {max-width: 1440px; padding: 2.25rem 2.5rem 2rem;}
        h1, h2, h3, p, div {font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;}
        [data-testid="stSidebar"] {background: #0F172A; border-right: 0;}
        [data-testid="stSidebar"] > div:first-child {background: #0F172A;}
        [data-testid="stSidebar"] * {color: #F8FAFC;}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {background: #1E293B; border-color: #334155; border-radius: 10px; min-height: 44px;}
        [data-testid="stSidebar"] [data-baseweb="tag"] {background: #2563EB; border-radius: 6px;}
        [data-testid="stSidebar"] [data-baseweb="tag"] span {color: #FFFFFF !important;}
        [data-testid="stSidebar"] label {font-size: 0.82rem; font-weight: 600; margin-top: 1.15rem;}
        [data-testid="stSidebar"] [data-baseweb="select"] input {color: #FFFFFF !important;}
        .hero {margin-bottom: 1.8rem;}
        .eyebrow {color: #2563EB; font-size: 0.76rem; font-weight: 750; letter-spacing: .11em; margin: 0 0 .45rem;}
        .hero h1 {color: #0F172A; font-size: clamp(2rem, 4vw, 2.7rem); letter-spacing: -.045em; line-height: 1.08; margin: 0; font-weight: 760;}
        .hero p {color: #64748B; font-size: 1.05rem; margin: .7rem 0 0;}
        .info-card {background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 14px; color: #1E40AF; display: flex; gap: .8rem; line-height: 1.55; margin: 0 0 1.75rem; padding: .95rem 1.1rem;}
        .info-icon {font-size: 1.1rem;}
        .kpi-card {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, .03); min-height: 126px; padding: 1.15rem 1.25rem;}
        .kpi-top {align-items: center; display: flex; justify-content: space-between;}
        .kpi-label {color: #64748B; font-size: .8rem; font-weight: 700; letter-spacing: .035em; text-transform: uppercase;}
        .kpi-icon {align-items: center; border-radius: 9px; display: inline-flex; font-size: 1rem; height: 30px; justify-content: center; width: 30px;}
        .kpi-value {color: #0F172A; font-size: 2rem; font-weight: 760; letter-spacing: -.045em; line-height: 1; margin-top: 1.15rem; overflow-wrap: anywhere;}
        .accent-blue .kpi-icon {background: #DBEAFE; color: #2563EB;}
        .accent-red .kpi-icon {background: #FEE2E2; color: #DC2626;}
        .accent-orange .kpi-icon {background: #FFF7ED; color: #D97706;}
        .accent-purple .kpi-icon {background: #EDE9FE; color: #7C3AED;}
        .section-heading {margin: 2.35rem 0 1rem;}
        .section-heading h2 {color: #0F172A; font-size: 1.25rem; letter-spacing: -.025em; margin: 0;}
        .section-heading p {color: #64748B; font-size: .92rem; margin: .3rem 0 0;}
        div[data-testid="stPlotlyChart"] {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, .03); padding: .35rem;}
        .backlog-card {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, .03); overflow-x: auto;}
        .backlog-table {border-collapse: collapse; min-width: 1000px; width: 100%;}
        .backlog-table th {background: #F8FAFC; border-bottom: 1px solid #E2E8F0; color: #64748B; font-size: .71rem; font-weight: 750; letter-spacing: .055em; padding: .85rem .9rem; text-align: left; text-transform: uppercase; white-space: nowrap;}
        .backlog-table td {border-bottom: 1px solid #F1F5F9; color: #334155; font-size: .84rem; padding: .9rem; vertical-align: top;}
        .backlog-table tr:last-child td {border-bottom: 0;}
        .backlog-table tr:hover td {background: #F8FAFC;}
        .feedback-copy {color: #1E293B; line-height: 1.45; min-width: 280px; max-width: 420px;}
        .score {background: #DBEAFE; border-radius: 7px; color: #1D4ED8; display: inline-block; font-weight: 750; min-width: 28px; padding: .22rem .45rem; text-align: center;}
        .badge {border-radius: 999px; display: inline-block; font-size: .7rem; font-weight: 750; letter-spacing: .035em; padding: .28rem .55rem;}
        .badge-high {background: #FEE2E2; color: #B91C1C;}
        .badge-medium {background: #FFF7ED; color: #B45309;}
        .badge-low {background: #DCFCE7; color: #15803D;}
        .insight-card {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, .03); height: 100%; padding: 1.15rem;}
        .insight-title {color: #2563EB; font-size: .75rem; font-weight: 750; letter-spacing: .06em; margin: 0 0 .65rem; text-transform: uppercase;}
        .insight-copy {color: #475569; font-size: .9rem; line-height: 1.55; margin: 0;}
        .app-footer {border-top: 1px solid #E2E8F0; color: #64748B; font-size: .8rem; margin-top: 2.75rem; padding-top: 1.25rem; text-align: center;}
        @media (max-width: 720px) {
            .block-container {padding: 1.35rem 1rem 1.5rem;}
            .hero h1 {font-size: 2rem;}
            .kpi-card {margin-bottom: .65rem;}
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <p class="eyebrow">PRODUCT ANALYTICS DASHBOARD</p>
        <h1>AI Product Feedback Prioritizer</h1>
        <p>Turn customer feedback into actionable product priorities.</p>
    </div>
    <div class="info-card"><span class="info-icon">✦</span><span>AI-powered feedback prioritization combines sentiment, category frequency, and customer impact to identify the issues that matter most.</span></div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("<p class='eyebrow' style='color:#93C5FD;margin-top:.75rem'>FILTER FEEDBACK</p>", unsafe_allow_html=True)
    selected_categories = st.multiselect(
        "Category", sorted(analysed_data["category"].unique()),
        default=sorted(analysed_data["category"].unique()),
    )
    selected_priorities = st.multiselect(
        "Priority", ["High", "Medium", "Low"], default=["High", "Medium", "Low"],
    )
    selected_customer_types = st.multiselect(
        "Customer type", sorted(analysed_data["customer_type"].unique()),
        default=sorted(analysed_data["customer_type"].unique()),
    )

filtered_data = analysed_data[
    analysed_data["category"].isin(selected_categories)
    & analysed_data["priority"].isin(selected_priorities)
    & analysed_data["customer_type"].isin(selected_customer_types)
].copy()

total_feedback = len(filtered_data)
high_priority_count = (filtered_data["priority"] == "High").sum()
negative_count = (filtered_data["sentiment"] == "Negative").sum()
top_category = filtered_data["category"].mode().iat[0] if total_feedback else "—"

metric_1, metric_2, metric_3, metric_4 = st.columns(4)
cards = [
    (metric_1, "accent-blue", "Total Feedback", total_feedback, "◌"),
    (metric_2, "accent-red", "High-Priority Feedback", high_priority_count, "!"),
    (metric_3, "accent-orange", "Negative Feedback", negative_count, "↓"),
    (metric_4, "accent-purple", "Top Category", top_category, "◆"),
]
for column, accent, label, value, icon in cards:
    column.markdown(
        f"<div class='kpi-card {accent}'><div class='kpi-top'><span class='kpi-label'>{label}</span>"
        f"<span class='kpi-icon'>{icon}</span></div><div class='kpi-value'>{escape(str(value))}</div></div>",
        unsafe_allow_html=True,
    )

st.markdown("<div class='section-heading'><h2>Feedback Overview</h2><p>Understand sentiment, recurring categories, and priority mix at a glance.</p></div>", unsafe_allow_html=True)
chart_1, chart_2, chart_3 = st.columns(3)
chart_style = {
    "template": "plotly_white", "margin": {"l": 18, "r": 18, "t": 52, "b": 18},
    "paper_bgcolor": "white", "plot_bgcolor": "white",
    "font": {"family": "Inter, Arial, sans-serif", "color": "#475569", "size": 12},
    "title": {"font": {"color": "#0F172A", "size": 15}},
}
sentiment_order = ["Negative", "Neutral", "Positive"]
priority_order = ["High", "Medium", "Low"]

with chart_1:
    sentiment_counts = filtered_data["sentiment"].value_counts().reindex(sentiment_order, fill_value=0)
    fig = px.bar(
        sentiment_counts.reset_index(name="Count"), x="sentiment", y="Count", color="sentiment",
        title="Sentiment distribution",
        color_discrete_map={"Negative": "#DC2626", "Neutral": "#D97706", "Positive": "#16A34A"},
    )
    fig.update_layout(showlegend=False, **chart_style)
    fig.update_xaxes(title=None, showgrid=False, linecolor="#E2E8F0")
    fig.update_yaxes(title="Feedback items", gridcolor="#F1F5F9", zeroline=False)
    st.plotly_chart(fig, width="stretch")

with chart_2:
    category_counts = filtered_data["category"].value_counts().reset_index(name="Count")
    fig = px.bar(
        category_counts, x="Count", y="category", orientation="h", title="Feedback categories",
        color_discrete_sequence=["#2563EB"],
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False, **chart_style)
    fig.update_xaxes(title="Feedback items", gridcolor="#F1F5F9", zeroline=False)
    fig.update_yaxes(title=None, showgrid=False)
    st.plotly_chart(fig, width="stretch")

with chart_3:
    priority_counts = filtered_data["priority"].value_counts().reindex(priority_order, fill_value=0)
    fig = px.pie(
        priority_counts.reset_index(name="Count"), names="priority", values="Count",
        title="Priority distribution", hole=0.48, color="priority",
        color_discrete_map={"High": "#DC2626", "Medium": "#D97706", "Low": "#16A34A"},
    )
    fig.update_layout(**chart_style)
    st.plotly_chart(fig, width="stretch")

st.markdown("<div class='section-heading'><h2>Prioritized Feedback Backlog</h2><p>Ranked by priority score and customer impact.</p></div>", unsafe_allow_html=True)
table_columns = [
    "feedback_id", "feedback_text", "customer_type", "date", "sentiment", "category",
    "frequency", "business_impact_points", "priority_score", "priority",
]
display_data = filtered_data[table_columns].sort_values(["priority_score", "date"], ascending=[False, False])
if display_data.empty:
    st.warning("No feedback matches the selected filters. Adjust the sidebar filters to view the backlog.")
else:
    table_rows = []
    for row in display_data.itertuples(index=False):
        priority_class = f"badge-{row.priority.lower()}"
        table_rows.append(
            "<tr>"
            f"<td>{escape(row.feedback_id)}</td>"
            f"<td class='feedback-copy'>{escape(row.feedback_text)}</td>"
            f"<td>{escape(row.customer_type)}</td>"
            f"<td>{row.date.strftime('%b %d, %Y')}</td>"
            f"<td>{escape(row.sentiment)}</td>"
            f"<td>{escape(row.category)}</td>"
            f"<td><span class='score'>{row.priority_score}</span></td>"
            f"<td><span class='badge {priority_class}'>{escape(row.priority.upper())}</span></td>"
            "</tr>"
        )
    st.markdown(
        "<div class='backlog-card'><table class='backlog-table'><thead><tr>"
        "<th>ID</th><th>Customer feedback</th><th>Customer type</th><th>Date</th>"
        "<th>Sentiment</th><th>Category</th><th>Priority score</th><th>Priority</th>"
        "</tr></thead><tbody>" + "".join(table_rows) + "</tbody></table></div>",
        unsafe_allow_html=True,
    )

st.markdown("<div class='section-heading'><h2>Product Insights</h2><p>Suggested next steps based on the selected feedback.</p></div>", unsafe_allow_html=True)
if total_feedback:
    insight_columns = st.columns(3)
    insight_titles = ["Focus Area", "Customer Impact", "Recommended Action"]
    if (filtered_data["priority"] == "High").any():
        insight_text = build_insights(filtered_data)
    else:
        selected_top_category = filtered_data["category"].value_counts().index[0]
        selected_segment = filtered_data["customer_type"].value_counts().index[0]
        insight_text = [
            f"**Focus area:** {selected_top_category} is the most common category in the selected feedback.",
            f"**Customer impact:** {selected_segment} customers are the largest represented segment in this view.",
            "**Recommended action:** Continue monitoring these lower-priority items and validate recurring themes during product discovery.",
        ]
    for column, title, text in zip(insight_columns, insight_titles, insight_text):
        clean_text = text.split(": ", 1)[1] if ": " in text else text
        column.markdown(
            f"<div class='insight-card'><p class='insight-title'>{title}</p>"
            f"<p class='insight-copy'>{escape(clean_text)}</p></div>",
            unsafe_allow_html=True,
        )
else:
    st.warning("No feedback matches the selected filters. Adjust the sidebar filters to view insights.")

with st.expander("How priority is calculated"):
    st.markdown(
        "**Priority score = sentiment points + category frequency points + business-impact points.**\n\n"
        "- Negative = 3, Neutral = 1, Positive = 0 sentiment points\n"
        "- Categories appearing 8+ times = 3, 5–7 times = 2, otherwise = 1 frequency point\n"
        "- Enterprise = 3, Mid-market/Small business = 2, Individual = 1 impact point\n"
        "- High = 7+, Medium = 5–6, Low = 0–4"
    )

st.markdown("<div class='app-footer'>AI Product Feedback Prioritizer • Product Analytics Dashboard</div>", unsafe_allow_html=True)
