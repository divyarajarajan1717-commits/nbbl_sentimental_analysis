"""Work through feedback that needs follow-up."""

import streamlit as st

from backend import storage
from backend.reference import SENTIMENTS, STATUSES, URGENCY_LEVELS
from common import SENTIMENT_ICONS, URGENCY_ICONS

st.title("✅ Review queue")
data = storage.load_feedback()
if data.empty:
    st.info("Nothing to review yet.")
    st.stop()

show = st.segmented_control("Status", STATUSES, default="Open") or "Open"
queue = data[data["status"] == show].copy()
queue["rank"] = queue["urgency"].map({level: i for i, level in enumerate(URGENCY_LEVELS)})
queue = queue.sort_values(["rank", "id"])

if queue.empty:
    st.success(f"No {show.lower()} items.")
else:
    st.caption(f"{len(queue)} items, most urgent first. Showing up to 20.")

for row in queue.head(20).itertuples():
    title = f"{URGENCY_ICONS[row.urgency]} {row.urgency} · #{row.id} · {row.agent_institution} · {row.category}"
    with st.expander(title):
        st.text(row.feedback)
        st.write(f"{SENTIMENT_ICONS[row.sentiment]} {row.sentiment} · {row.primary_emotion}")
        st.text(f"Action: {row.recommended_action}")
        st.text(f"Suggested reply: {row.suggested_reply}")
        with st.form(f"review_{row.id}"):
            status = st.selectbox("Status", STATUSES, index=STATUSES.index(row.status))
            options = [""] + SENTIMENTS
            corrected = st.selectbox(
                "Corrected sentiment (leave empty if right)",
                options,
                index=options.index(row.reviewed_sentiment or ""),
            )
            if st.form_submit_button("Save"):
                storage.update_review(row.id, corrected, status)
                st.rerun()

with st.expander("Delete all stored feedback"):
    sure = st.checkbox("I understand this cannot be undone")
    if st.button("Delete everything", disabled=not sure):
        storage.clear_all()
        st.session_state.clear()
        st.rerun()
