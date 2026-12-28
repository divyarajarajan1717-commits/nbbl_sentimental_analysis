# Agent Institution Feedback Analyzer

Sentiment and emotion analysis of bill payment feedback about Agent Institutions on
Bharat Connect (BBPS). Streamlit frontend, Python backend, LangChain, Groq.

## Features

| Page | What it does |
|---|---|
| Analyze feedback | Sentiment, score, emotions, category, complaint type, urgency, action, draft reply, reviewer correction |
| Bulk upload | Analyze a CSV and download the results |
| Dashboard | Filters, totals, charts, Agent Institution scorecard, export |
| Review queue | Most urgent first; set status and correct the sentiment |
| Ask the assistant | A LangChain agent that answers questions using the stored feedback |

## Project layout

```
backend/
  .env               Groq key, model, masking, database path
  config.py          Loads settings
  reference.py       Emotions, categories, channels (edit to suit)
  pii.py             Masks phone, card, UPI and similar numbers
  sentiment_agent.py Structured feedback analysis
  assistant.py       Tool-using agent for questions
  storage.py         SQLite storage
frontend/
  .env               Title, limits, Agent Institution list
  app.py             Navigation
  common.py          Shared helpers
  views/             One file per page
data/
  sample_feedback.csv  Made-up sample data
```

## Run (PowerShell, from the project folder)

```powershell
uv venv                             # first time only
uv pip install -r requirements.txt
.venv\Scripts\streamlit run frontend/app.py
```

Put your key in `backend/.env` as `GROQ_API_KEY=...`, then open http://localhost:8501.
Restart the app after changing a `.env` file.

## Before using real customer data

- Feedback text is sent to Groq, an external service. Get approval from your data
  protection / information security team first.
- Masking is pattern based. It does not detect names or addresses.
- There is no login. Do not host this for others without adding authentication.
- The sample names and data are made up. The category list is a working list, not an
  official NBBL disposition master.
- Check model results before acting on them.

## Background

Agent Institutions are certified by the BBPCU (NBBL) and onboarded by a Customer
Operating Unit to give customers a physical or digital bill payment interface
(BBPS Procedural Guidelines v3.0, March 2024, section 2.2.2). Check the current
version of the guidelines for anything you rely on.
