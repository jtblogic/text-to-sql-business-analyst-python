import re
import sqlite3
from typing import Tuple
import pandas as pd


FORBIDDEN_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX|GRANT|REVOKE)\b",
    re.IGNORECASE
)


def validate_read_only_sql(sql_query: str) -> Tuple[bool, str]:
    if not sql_query or not sql_query.strip():
        return False, "Empty SQL query generated."

    cleaned = sql_query.strip()
    # Strip trailing semicolon if single statement
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()

    # Block multiple statements
    if ";" in cleaned:
        return False, "Security Guardrail: Multiple SQL statements are blocked."

    # Must start with SELECT or WITH (CTE)
    if not re.match(r"^\s*(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        return False, "Security Guardrail: Only read-only SELECT queries are permitted."

    # Block any DDL/DML keywords anywhere in the query
    match = FORBIDDEN_KEYWORDS.search(cleaned)
    if match:
        return False, f"Security Guardrail: Forbidden SQL keyword '{match.group(1).upper()}' detected."

    return True, cleaned


def get_database_schema(conn: sqlite3.Connection) -> str:
    cur = conn.cursor()
    cur.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cur.fetchall()
    schema_parts = []
    for table_name, create_sql in tables:
        sample_df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 3;", conn)
        sample_str = sample_df.to_string(index=False)
        schema_parts.append(f"Table: {table_name}\nDDL:\n{create_sql}\nSample Rows:\n{sample_str}")
    return "\n\n" + ("=" * 40 + "\n\n").join(schema_parts)


def execute_safe_sql(conn: sqlite3.Connection, sql_query: str) -> pd.DataFrame:
    is_valid, result_or_err = validate_read_only_sql(sql_query)
    if not is_valid:
        raise PermissionError(result_or_err)
    return pd.read_sql_query(result_or_err, conn)
