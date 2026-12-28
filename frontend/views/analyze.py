"""Analyse a single piece of feedback."""

import pandas as pd
import streamlit as st

from backend import storage
from backend.reference import BILLER_CATEGORIES, CHANNELS, PAYMENT_MODES, SENTIMENTS
from backend.sentiment_agent import AnalysisResult, analyze_feedback
from common import INSTITUTIONS, MAX_INPUT_CHARS, SENTIMENT_ICONS, URGENCY_ICONS, bar_chart

EXAMPLES = {
    "Money debited, bill unpaid": "Rs 1450 was debited for my electricity bill three days ago "
    "but it still shows unpaid. Now they say my power will be cut. Please help!",
    "Happy customer": "The agent near my house was very helpful, paid my gas bill in two "
    "minutes and gave the receipt immediately. Very good service.",
    "Hinglish complaint": "Bhai agent ne 50 rupaye extra le liye aur receipt bhi nahi di. "
    "Bahut bekaar service hai.",
    "Sarcasm": "Wonderful, the payment failed for the third time today. Loving it.",
}


def use_example():
    choice = st.session_state.example
    if choice:
        st.session_state.feedback_text = EXAMPLES[choice][:MAX_INPUT_CHARS]


st.title("✍️ Analyze feedback")
st.caption("Personal details such as phone, card and UPI IDs are masked before analysis. Names are not detected.")

st.pills("Try an example", list(EXAMPLES), key="example", on_change=use_example)

with st.form("feedback_form"):
    left, middle, right = st.columns(3)
    institution = left.selectbox(
        "Agent Institution", INSTITUTIONS, index=None, accept_new_options=True,
        placeholder="Select or type a name",
    )
    agent_id = middle.text_input("Agent ID (optional)", max_chars=40)
    feedback_date = right.date_input("Feedback date", format="DD/MM/YYYY")
    channel = left.selectbox("Channel", CHANNELS, index=None)
    payment_mode = middle.selectbox("Payment mode", PAYMENT_MODES, index=None)
    biller_category = right.selectbox("Biller category", BILLER_CATEGORIES, index=None)
    text = st.text_area("Customer feedback", key="feedback_text", max_chars=MAX_INPUT_CHARS, height=140)
    st.write("Customer's star rating (optional)")
    stars = st.feedback("stars")
    submitted = st.form_submit_button("Analyze", type="primary")

if submitted:
    context = {
        "agent_institution": institution, "agent_id": agent_id, "feedback_date": feedback_date,
        "channel": channel, "payment_mode": payment_mode, "biller_category": biller_category,
        "rating": None if stars is None else stars + 1,
    }
    if not text.strip():
        st.warning("Please enter some feedback first.")
    else:
        try:
            with st.spinner("Analyzing..."):
                result = analyze_feedback(text, context)
                record_id = storage.save_feedback(result, context)
        except Exception as error:
            st.error(f"Analysis failed: {error}")
        else:
            st.session_state.last = {"id": record_id, "result": result.model_dump()}

if "last" in st.session_state:
    record_id = st.session_state.last["id"]
    result = AnalysisResult(**st.session_state.last["result"])

    st.subheader(f"Result (record #{record_id})")
    one, two, three, four = st.columns(4)
    one.metric("Sentiment", f"{SENTIMENT_ICONS[result.sentiment]} {result.sentiment}")
    two.metric("Score (-1 to 1)", f"{result.sentiment_score:+.2f}")
    three.metric("Urgency", f"{URGENCY_ICONS[result.urgency]} {result.urgency}")
    four.metric("Confidence", f"{result.confidence:.0%}")

    if result.urgency == "Critical":
        st.error("Critical: escalate this feedback now.")

    left, right = st.columns(2)
    with left:
        st.markdown("**Emotions**")
        emotions = pd.DataFrame([e.model_dump() for e in result.emotions])
        if not emotions.empty:
            bar_chart(emotions, "name", "intensity", domain=[0, 1])
    with right:
        st.markdown(f"**Category:** {result.category}")
        st.markdown(f"**Complaint type:** {result.complaint_type}")
        st.markdown(f"**Language:** {result.language}")
        if result.key_issues:
            st.markdown("**Key issues:** " + ", ".join(result.key_issues))

    st.info(f"**Summary:** {result.summary}\n\n**Recommended action:** {result.recommended_action}")
    st.text_area("Suggested reply (check before sending)", result.suggested_reply, key=f"reply_{record_id}")

    st.markdown("**Was the sentiment right?** Your correction is saved for review.")
    key = f"fix_{record_id}"
    correct = st.pills(
        "Correct sentiment", SENTIMENTS, key=key,
        on_change=lambda: storage.update_review(record_id, st.session_state[key] or ""),
    )
    if correct:
        st.success(f"Saved: reviewer says {correct}.")
