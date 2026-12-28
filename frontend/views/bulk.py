"""Analyse many feedback entries from a CSV file."""

import pandas as pd
import streamlit as st

from backend import storage
from backend.sentiment_agent import analyze_feedback
from common import MAX_BULK_ROWS, SAMPLE_CSV, safe_csv

st.title("📤 Bulk upload")
st.write(
    "Upload a CSV with a **feedback** column. Optional columns: feedback_ref, feedback_date "
    "(YYYY-MM-DD), agent_institution, agent_id, channel, payment_mode, biller_category, rating."
)
st.download_button(
    "Download sample CSV (made-up data)", SAMPLE_CSV.read_bytes(), "sample_feedback.csv", "text/csv"
)

upload = st.file_uploader("CSV file", type="csv")
use_sample = st.checkbox("Use the sample data instead")
source = SAMPLE_CSV if use_sample else upload

if source:
    try:
        if hasattr(source, "seek"):
            source.seek(0)
        frame = pd.read_csv(source, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except Exception as error:
        st.error(f"Could not read the CSV: {error}")
        st.stop()

    frame.columns = [column.strip().lower() for column in frame.columns]
    if "feedback" not in frame.columns:
        st.error("The CSV needs a column named 'feedback'.")
        st.stop()

    frame = frame[frame["feedback"].str.strip() != ""]
    if "feedback_ref" in frame.columns:
        done = storage.existing_refs()
        already = frame["feedback_ref"].isin(done)
        if already.any():
            st.info(f"Skipping {already.sum()} rows that were analyzed earlier.")
        frame = frame[~already]

    if frame.empty:
        st.warning("There are no new rows to analyze.")
        st.stop()

    st.dataframe(frame.head(10), hide_index=True)
    count = st.number_input(
        "Rows to analyze", 1, min(len(frame), MAX_BULK_ROWS), min(len(frame), 10, MAX_BULK_ROWS)
    )
    st.caption("Groq rate limits can slow large batches. Each row is saved as soon as it finishes.")

    if st.button("Analyze rows", type="primary"):
        progress = st.progress(0.0)
        rows, failures = [], 0
        for number, row in enumerate(frame.head(int(count)).to_dict("records"), start=1):
            try:
                rating = int(row["rating"]) if str(row.get("rating", "")).isdigit() else None
                context = {**row, "rating": rating}
                result = analyze_feedback(row["feedback"][:4000], context)
                storage.save_feedback(result, context)
                rows.append(
                    {
                        "agent_institution": row.get("agent_institution", ""),
                        "feedback": result.masked_text,
                        "sentiment": result.sentiment,
                        "emotion": result.emotions[0].name if result.emotions else "Neutral",
                        "category": result.category,
                        "urgency": result.urgency,
                        "recommended_action": result.recommended_action,
                    }
                )
                failures = 0
            except Exception as error:
                failures += 1
                st.warning(f"Row {number} failed: {error}")
                if failures >= 3:
                    st.error("Three rows failed in a row, so the batch was stopped.")
                    break
            progress.progress(number / count, text=f"{number} of {count}")
        st.session_state.bulk_results = rows

if st.session_state.get("bulk_results"):
    results = pd.DataFrame(st.session_state.bulk_results)
    st.success(f"Analyzed {len(results)} rows. See the Dashboard for totals.")
    st.dataframe(results, hide_index=True)
    st.download_button("Download results", safe_csv(results), "results.csv", "text/csv")
