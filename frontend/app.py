"""Streamlit entry point. Run with: streamlit run frontend/app.py"""

import sys
from pathlib import Path

import streamlit as st

FRONTEND_DIR = Path(__file__).resolve().parent
# Make "backend" (project root) and "common" (this folder) importable.
for folder in (FRONTEND_DIR.parent, FRONTEND_DIR):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))

from common import APP_TITLE  # noqa: E402

st.set_page_config(page_title=APP_TITLE, page_icon="💬", layout="wide")

page = st.navigation(
    [
        st.Page("views/analyze.py", title="Analyze feedback", icon="✍️", default=True),
        st.Page("views/bulk.py", title="Bulk upload", icon="📤"),
        st.Page("views/dashboard.py", title="Dashboard", icon="📊"),
        st.Page("views/review.py", title="Review queue", icon="✅"),
        st.Page("views/assistant.py", title="Ask the assistant", icon="🤖"),
    ]
)
st.sidebar.caption(APP_TITLE)
page.run()
