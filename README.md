---
title: Text-to-SQL AI Business Analyst
emoji: 📊
colorFrom: emerald
colorTo: teal
sdk: docker
app_port: 7860
pinned: false
---

# Text-to-SQL Business Analyst with Auto-Charts

An AI-powered data analyst that converts natural language business questions into safe, read-only SQL queries, executes them against a SQLite database (with built-in sample e-commerce data or custom CSV/SQLite uploads), and automatically generates interactive charts and executive insights.

## Architecture

```
[Natural Language Question] + [Database Schema]
                   │
                   ▼
        [Groq LLM SQL Generator]
                   │
                   ▼
     [AST / Keyword SQL Guardrails] ──► Blocks DROP, DELETE, UPDATE, INSERT, PRAGMA
                   │
                   ▼
       [Read-Only SQLite Execution]
                   │
                   ▼
  [Auto-Chart Engine + Insight Summary]
```

## Tech Stack (100% Free Tier)
- **Frontend:** Streamlit
- **LLM Inference:** Groq API (`openai/gpt-oss-120b` / `openai/gpt-oss-20b` / `qwen/qwen3-32b`)
- **Database:** SQLite3 (In-Memory / Local Read-Only Mode) + Pandas
- **Visualization:** Plotly Express / Streamlit Native Dataframes

## Option 1: Direct Upload to Hugging Face Spaces (No GitHub Needed)
1. Go to [huggingface.co/spaces](https://huggingface.co/spaces) and click **Create new Space**.
2. Select **Docker** as the Space SDK (choose **Blank** template) and **CPU basic (FREE)** hardware.
3. Extract this ZIP and upload all files (`Dockerfile`, `README.md`, `app.py`, `requirements.txt`, `src/`) directly via **Files -> + Add file -> Upload files**.
4. Go to **Settings -> Variables and secrets -> New secret** and add `GROQ_API_KEY`.
5. Your app will build and go live at `https://huggingface.co/spaces/<your-username>/<space-name>`.

## Option 2: Streamlit Community Cloud (Via GitHub)
1. Push all files from this folder to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Select your repository, branch (`main`), and main file (`app.py`).
4. In **Advanced settings -> Secrets**, add `GROQ_API_KEY = "gsk_your_free_key"` and click **Deploy**.
