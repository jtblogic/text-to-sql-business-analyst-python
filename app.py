import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from src.sample_db import create_sample_ecommerce_db, load_csv_to_sqlite
from src.sql_guard import get_database_schema, execute_safe_sql
from src.analyst_engine import generate_sql_and_chart_plan, generate_executive_insight

load_dotenv()

st.set_page_config(
    page_title="Text-to-SQL AI Business Analyst",
    page_icon="📊",
    layout="wide"
)


def get_secret(key_name: str) -> str:
    val = os.getenv(key_name, "").strip()
    if val:
        return val
    try:
        if key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return ""


def render_chart(df: pd.DataFrame, plan: dict):
    chart_type = str(plan.get("chart_type", "none")).lower()
    x_col = plan.get("x_col")
    y_col = plan.get("y_col")
    title = plan.get("chart_title") or "Query Visualization"

    if df.empty or chart_type == "none":
        return

    if x_col not in df.columns or y_col not in df.columns:
        num_cols = df.select_dtypes(include="number").columns.tolist()
        non_num_cols = [c for c in df.columns if c not in num_cols]
        if non_num_cols and num_cols:
            x_col, y_col = non_num_cols[0], num_cols[0]
        else:
            return

    if chart_type == "bar":
        fig = px.bar(df, x=x_col, y=y_col, title=title, text_auto=".2s", color=x_col)
        st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "line":
        fig = px.line(df, x=x_col, y=y_col, title=title, markers=True)
        st.plotly_chart(fig, use_container_width=True)
    elif chart_type == "pie":
        fig = px.pie(df, names=x_col, values=y_col, title=title, hole=0.35)
        st.plotly_chart(fig, use_container_width=True)


if "db_conn" not in st.session_state:
    st.session_state.db_conn = create_sample_ecommerce_db()
    st.session_state.db_label = "Built-in E-Commerce SaaS Database (3 Tables)"
if "history" not in st.session_state:
    st.session_state.history = []

groq_api_key = get_secret("GROQ_API_KEY")

with st.sidebar:
    st.title("🗄️ Data Source & Model")
    data_mode = st.radio(
        "Choose Database",
        options=["Built-in Sample E-Commerce DB", "Upload Custom CSV"],
        index=0
    )

    if data_mode == "Upload Custom CSV":
        uploaded_csv = st.file_uploader("Upload a CSV file", type=["csv"])
        if uploaded_csv is not None:
            st.session_state.db_conn = load_csv_to_sqlite(uploaded_csv, table_name="uploaded_data")
            st.session_state.db_label = f"Custom CSV (`uploaded_data` — {uploaded_csv.name})"
            st.success("CSV loaded into SQLite!")
    else:
        if st.session_state.db_label != "Built-in E-Commerce SaaS Database (3 Tables)":
            st.session_state.db_conn = create_sample_ecommerce_db()
            st.session_state.db_label = "Built-in E-Commerce SaaS Database (3 Tables)"

    model_name = st.selectbox(
        "AI Model",
        options=[
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3-32b"
        ],
        index=0
    )
    st.divider()
    st.markdown(f"**Active DB:** {st.session_state.db_label}")
    st.caption("🔒 Read-Only SQL Guardrails Active (`SELECT` / `WITH` only)")

st.title("📊 Text-to-SQL Business Analyst with Auto-Charts")
st.caption("Ask business questions in plain English. The AI writes safe SQL, runs it on SQLite, plots charts, and summarizes insights.")

tab_ask, tab_schema = st.tabs(["💬 Ask Business Questions", "📐 Database Schema & Sample Rows"])

schema_text = get_database_schema(st.session_state.db_conn)

with tab_schema:
    st.subheader("Live SQLite Schema")
    st.code(schema_text, language="sql")

with tab_ask:
    st.markdown("**Quick Sample Questions:**")
    q_cols = st.columns(3)
    sample_questions = [
        "Show total completed revenue by product category as a bar chart.",
        "What is the monthly revenue trend in 2026 for completed orders?",
        "Top 5 customers by total revenue along with their city and segment."
    ]
    clicked_q = None
    for idx, col in enumerate(q_cols):
        if col.button(sample_questions[idx], key=f"sq_{idx}", use_container_width=True):
            clicked_q = sample_questions[idx]

    custom_q = st.chat_input("Ask a question about sales, customers, revenue, or trends...")
    active_q = clicked_q or custom_q

    if active_q:
        if not groq_api_key:
            st.error("Server configuration missing: `GROQ_API_KEY` is not set in Secrets.")
        else:
            with st.spinner("Generating safe SQL query & analyzing results..."):
                try:
                    plan = generate_sql_and_chart_plan(
                        question=active_q,
                        schema_text=schema_text,
                        groq_api_key=groq_api_key,
                        model_name=model_name
                    )
                    sql_query = plan.get("sql", "")
                    df_res = execute_safe_sql(st.session_state.db_conn, sql_query)
                    insight = generate_executive_insight(
                        question=active_q,
                        sql_query=sql_query,
                        df_preview=df_res.head(15).to_string(index=False),
                        groq_api_key=groq_api_key,
                        model_name=model_name
                    )
                    st.session_state.history.insert(0, {
                        "question": active_q,
                        "plan": plan,
                        "sql": sql_query,
                        "df": df_res,
                        "insight": insight
                    })
                except Exception as exc:
                    st.error(f"Query Execution Failed: {exc}")

    for item in st.session_state.history:
        st.divider()
        st.markdown(f"### ❓ {item['question']}")
        st.info(item["insight"])

        col_chart, col_data = st.columns([1.2, 1])
        with col_chart:
            render_chart(item["df"], item["plan"])
        with col_data:
            st.markdown("**Query Output Table**")
            st.dataframe(item["df"], use_container_width=True)

        with st.expander("🧾 View Generated SQL & Logic"):
            st.caption(item["plan"].get("explanation", ""))
            st.code(item["sql"], language="sql")
