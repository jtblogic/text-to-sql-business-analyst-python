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
