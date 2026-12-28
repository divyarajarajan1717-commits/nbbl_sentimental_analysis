"""Totals and comparisons across Agent Institutions."""

import json

import altair as alt
import pandas as pd
import streamlit as st

from backend import storage
from backend.reference import SENTIMENTS, URGENCY_LEVELS
from common import BAR_COLOR, bar_chart, safe_csv


def counts(series: pd.Series, name: str) -> pd.DataFrame:
    return series.value_counts().rename_axis(name).reset_index(name="count")


st.title("📊 Dashboard")
data = storage.load_feedback()
if data.empty:
    st.info("No feedback yet. Analyze some on the first page, or load the sample data in Bulk upload.")
    st.stop()

data["date"] = pd.to_datetime(data["feedback_date"], errors="coerce", format="mixed", dayfirst=False)

# Filters apply to everything below.
one, two, three = st.columns(3)
institutions = one.multiselect("Agent Institution", sorted(data["agent_institution"].unique()))
channels = two.multiselect("Channel", sorted(data["channel"].dropna().unique()))
period = three.date_input("Date range", value=(), format="DD/MM/YYYY")

if institutions:
    data = data[data["agent_institution"].isin(institutions)]
if channels:
    data = data[data["channel"].isin(channels)]
if len(period) == 2:
    data = data[data["date"].between(pd.Timestamp(period[0]), pd.Timestamp(period[1]))]
if data.empty:
    st.warning("No feedback matches these filters.")
    st.stop()

negative = (data["sentiment"] == "Negative").mean()
urgent = data[data["urgency"].isin(["Critical", "High"]) & (data["status"] != "Resolved")]
a, b, c, d = st.columns(4)
a.metric("Feedback", len(data))
b.metric("Negative", f"{negative:.0%}")
c.metric("Average score (-1 to 1)", f"{data['sentiment_score'].mean():+.2f}")
d.metric("Open critical or high", len(urgent))

left, right = st.columns(2)
with left:
    st.subheader("Sentiment")
    bar_chart(counts(data["sentiment"], "sentiment"), "sentiment", "count", order=SENTIMENTS)
    st.subheader("Urgency")
    bar_chart(counts(data["urgency"], "urgency"), "urgency", "count", order=URGENCY_LEVELS)
with right:
    st.subheader("Emotions")
    emotions = pd.Series([e["name"] for row in data["emotions"] for e in json.loads(row)], name="emotion")
    bar_chart(counts(emotions, "emotion"), "emotion", "count")

st.subheader("Complaint categories")
bar_chart(counts(data["category"], "category"), "category", "count")

daily = data.dropna(subset=["date"]).groupby("date", as_index=False)["sentiment_score"].mean()
if len(daily) > 1:
    st.subheader("Average sentiment score by day")
    line = (
        alt.Chart(daily)
        .mark_line(color=BAR_COLOR, strokeWidth=2, point=alt.OverlayMarkDef(size=64, color=BAR_COLOR))
        .encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%d %b")),
            y=alt.Y("sentiment_score:Q", title=None, scale=alt.Scale(domain=[-1, 1])),
            tooltip=[alt.Tooltip("date:T"), alt.Tooltip("sentiment_score:Q", format="+.2f")],
        )
    )
    st.altair_chart(line, width="stretch")

st.subheader("Agent Institution scorecard")
scorecard = (
    data.assign(
        negative=data["sentiment"] == "Negative",
        critical_high=data["urgency"].isin(["Critical", "High"]),
    )
    .groupby("agent_institution")
    .agg(
        feedback=("id", "count"),
        average_score=("sentiment_score", "mean"),
        negative_share=("negative", "mean"),
        critical_or_high=("critical_high", "sum"),
    )
    .sort_values("average_score")
    .reset_index()
)
st.dataframe(
    scorecard.style.format({"average_score": "{:+.2f}", "negative_share": "{:.0%}"}),
    hide_index=True,
)

export = data.drop(columns=["date"])
st.download_button("Download filtered data", safe_csv(export), "feedback.csv", "text/csv")
with st.expander("View records"):
    st.dataframe(export, hide_index=True)
