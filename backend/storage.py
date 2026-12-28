"""SQLite storage for analysed feedback. Only the masked feedback text is saved."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import date

import pandas as pd

from backend import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_ref TEXT UNIQUE,
    feedback_date TEXT,
    agent_institution TEXT,
    agent_id TEXT,
    channel TEXT,
    payment_mode TEXT,
    biller_category TEXT,
    rating INTEGER,
    feedback TEXT,
    sentiment TEXT,
    sentiment_score REAL,
    confidence REAL,
    primary_emotion TEXT,
    emotions TEXT,
    category TEXT,
    complaint_type TEXT,
    urgency TEXT,
    key_issues TEXT,
    language TEXT,
    summary TEXT,
    recommended_action TEXT,
    suggested_reply TEXT,
    status TEXT DEFAULT 'Open',
    reviewed_sentiment TEXT DEFAULT ''
)
"""

CONTEXT_FIELDS = [
    "feedback_ref", "feedback_date", "agent_institution", "agent_id",
    "channel", "payment_mode", "biller_category", "rating",
]


@contextmanager
def _connect():
    config.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(config.DATABASE_PATH, timeout=10)
    try:
        with connection:
            connection.execute(SCHEMA)
            yield connection
    finally:
        connection.close()


def existing_refs() -> set[str]:
    with _connect() as db:
        rows = db.execute("SELECT feedback_ref FROM feedback WHERE feedback_ref IS NOT NULL")
        return {row[0] for row in rows}


def save_feedback(result, context: dict) -> int:
    record = {field: context.get(field) or None for field in CONTEXT_FIELDS}
    record["feedback_date"] = str(record["feedback_date"] or date.today())
    record["agent_institution"] = record["agent_institution"] or "Unspecified"

    data = result.model_dump()
    record["feedback"] = data.pop("masked_text")
    emotions = data.pop("emotions")
    record["primary_emotion"] = emotions[0]["name"] if emotions else "Neutral"
    record["emotions"] = json.dumps(emotions)
    record["key_issues"] = "; ".join(data.pop("key_issues"))
    record.update(data)

    names = ", ".join(record)
    marks = ", ".join("?" for _ in record)
    with _connect() as db:
        cursor = db.execute(
            f"INSERT INTO feedback ({names}) VALUES ({marks})", list(record.values())
        )
        return cursor.lastrowid


def load_feedback() -> pd.DataFrame:
    with _connect() as db:
        return pd.read_sql_query("SELECT * FROM feedback ORDER BY id DESC", db)


def update_review(record_id: int, reviewed_sentiment: str, status: str | None = None) -> None:
    """Save a reviewer's correction. The status is left unchanged unless given."""
    with _connect() as db:
        db.execute(
            "UPDATE feedback SET reviewed_sentiment = ?, status = COALESCE(?, status) WHERE id = ?",
            (reviewed_sentiment, status, int(record_id)),
        )


def clear_all() -> None:
    with _connect() as db:
        db.execute("DELETE FROM feedback")
