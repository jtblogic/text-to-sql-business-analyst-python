import json
import re
from typing import Dict
from groq import Groq


def generate_sql_and_chart_plan(
    question: str,
    schema_text: str,
    groq_api_key: str,
    model_name: str = "openai/gpt-oss-120b"
) -> Dict:
    system_prompt = (
        "You are a Senior Data Analyst and SQLite Expert. "
        "Given a SQLite database schema and a user's business question, generate a valid, read-only SQLite SELECT query "
        "and recommend the best visualization config. "
        "Respond ONLY with valid JSON matching this exact schema:\n"
        "{\n"
        '  "sql": "SELECT ...",\n'
        '  "explanation": "Brief 1-sentence explanation of what the query calculates",\n'
        '  "chart_type": "bar" | "line" | "pie" | "none",\n'
        '  "x_col": "exact_column_name_from_select_or_null",\n'
        '  "y_col": "exact_numeric_column_name_from_select_or_null",\n'
        '  "chart_title": "Descriptive chart title"\n'
        "}\n"
        "Rules:\n"
        "1. Use ONLY SQLite-compatible syntax (e.g., strftime('%Y-%m', order_date) for months).\n"
        "2. Always alias aggregated columns cleanly (e.g., SUM(total_amount) AS total_revenue).\n"
        "3. Never use INSERT, UPDATE, DELETE, DROP, or ALTER.\n"
        "4. Limit raw row dumps to 100 rows unless aggregating."
    )

    user_prompt = f"Database Schema:\n{schema_text}\n\nBusiness Question: {question}"

    client = Groq(api_key=groq_api_key)
    completion = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,
        max_tokens=1000
    )

    raw_text = completion.choices[0].message.content.strip()
    json_match = re.search(r"\{.*\}", raw_text, re.DOTALL)
    if not json_match:
        raise ValueError("LLM did not return a valid JSON response.")

    plan = json.loads(json_match.group(0))
    return plan


def generate_executive_insight(
    question: str,
    sql_query: str,
    df_preview: str,
    groq_api_key: str,
    model_name: str = "openai/gpt-oss-120b"
) -> str:
    client = Groq(api_key=groq_api_key)
    prompt = (
        f"Business Question: {question}\n"
        f"Executed SQL: {sql_query}\n"
        f"Query Result (Top Rows):\n{df_preview}\n\n"
        "Provide a concise, executive-level 2-3 bullet summary of the key business takeaways from this data."
    )
    completion = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "You are an executive business intelligence analyst. Be concise, accurate, and numbers-driven."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=400
    )
    return completion.choices[0].message.content.strip()
