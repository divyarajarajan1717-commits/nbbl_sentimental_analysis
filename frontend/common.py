"""Settings and helpers shared by the pages."""

import os
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

APP_TITLE = os.getenv("APP_TITLE", "Agent Institution Feedback Analyzer")
MAX_INPUT_CHARS = int(os.getenv("MAX_INPUT_CHARS", "2000"))
MAX_BULK_ROWS = int(os.getenv("MAX_BULK_ROWS", "100"))
INSTITUTIONS = [
    name.strip() for name in os.getenv("AGENT_INSTITUTIONS", "").split(",") if name.strip()
]
SAMPLE_CSV = Path(__file__).resolve().parent.parent / "data" / "sample_feedback.csv"

SENTIMENT_ICONS = {"Positive": "😊", "Negative": "😞", "Neutral": "😐", "Mixed": "🤔"}
URGENCY_ICONS = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}
BAR_COLOR = "#2a78d6"


def bar_chart(data: pd.DataFrame, label: str, value: str, order=None, domain=None):
    """Horizontal single-colour bar chart with hover details."""
    x_scale = alt.Scale(domain=domain) if domain else alt.Scale()
    chart = (
        alt.Chart(data)
        .mark_bar(color=BAR_COLOR, cornerRadiusEnd=4, size=18)
        .encode(
            x=alt.X(f"{value}:Q", title=None, scale=x_scale, axis=alt.Axis(tickMinStep=1 if not domain else 0.2)),
            y=alt.Y(f"{label}:N", title=None, sort=order or "-x", axis=alt.Axis(labelLimit=260, labelOverlap=False)),
            tooltip=[f"{label}:N", f"{value}:Q"],
        )
        .properties(height=max(90, 30 * len(data)))
    )
    st.altair_chart(chart, width="stretch")


def safe_csv(frame: pd.DataFrame) -> bytes:
    """CSV for download, with spreadsheet formulas in text cells neutralised."""

    def neutralise(value):
        if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
            return "'" + value
        return value

    return frame.map(neutralise).to_csv(index=False).encode("utf-8-sig")
