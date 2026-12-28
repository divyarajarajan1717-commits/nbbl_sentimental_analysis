"""Chat with an agent about the stored feedback."""

import streamlit as st

from backend import storage
from backend.assistant import ask
from backend.pii import mask_pii

st.title("🤖 Ask the assistant")
if storage.load_feedback().empty:
    st.info("Analyze some feedback first, then ask questions about it.")
    st.stop()

history = st.session_state.setdefault("chat", [])
for message in history:
    st.chat_message(message["role"]).markdown(message["content"])

suggestions = [
    "Which Agent Institution needs attention first, and why?",
    "What are the top complaint categories?",
    "Show the critical complaints.",
]
picked = st.pills("Suggestions", suggestions, key="suggestion") if not history else None
question = st.chat_input("Ask about the feedback") or picked

if question:
    history.append({"role": "user", "content": mask_pii(question)})
    st.chat_message("user").markdown(history[-1]["content"])
    try:
        with st.spinner("Looking through the feedback..."):
            answer = ask(history)
    except Exception as error:
        history.pop()
        st.error(f"The assistant failed: {error}")
    else:
        history.append({"role": "assistant", "content": answer})
        st.chat_message("assistant").markdown(answer)

if history and st.button("Clear chat"):
    st.session_state.chat = []
    st.session_state.pop("suggestion", None)
    st.rerun()
