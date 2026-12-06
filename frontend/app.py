
import os

import pandas as pd
import requests
import streamlit as st


API_URL = os.getenv(
    "API_URL",
    "http://localhost:8000",
).rstrip("/")

st.set_page_config(
    page_title="Text-to-SQL | AI Query Assistant",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Text-to-SQL AI Assistant")
st.caption(
    "Ask questions in natural language. "
    "Generate, validate, and execute SQL safely."
)

with st.sidebar:
    st.header("System Status")
    st.write("**Backend:** FastAPI")
    st.write("**LLM:** Ollama llama3.2:3b")
    st.write("**Database:** DuckDB")
    st.write("**SQL Safety:** Enabled")

    if st.button("Check API Health", use_container_width=True):
        try:
            response = requests.get(
                f"{API_URL}/health",
                timeout=5,
            )
            response.raise_for_status()
            st.success("API is healthy")
        except requests.RequestException as exc:
            st.error(f"API unavailable: {exc}")

    st.divider()
    st.caption("Text-to-SQL with Guardrails")
    st.caption("Powered by FastAPI + Streamlit")

st.subheader("Ask your database")

question = st.text_area(
    "Enter your question",
    placeholder="Example: Count all customers from New York.",
    height=110,
)

if st.button("Generate and Execute SQL", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        try:
            with st.spinner(
                "Generating SQL, validating intent, and executing query..."
            ):
                response = requests.post(
                    f"{API_URL}/query",
                    json={"question": question},
                    timeout=180,
                )

            if response.status_code == 200:
                data = response.json()

                if data.get("success"):
                    st.success(data.get("message", "Query completed."))

                    validation = data.get("intent_validation") or {}
                    result = data.get("result") or {}

                    st.subheader("Validation Summary")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Intent Match",
                        "YES" if validation.get("match") else "NO",
                    )

                    col2.metric(
                        "Confidence",
                        f"{validation.get('confidence', 0)}%",
                    )

                    col3.metric(
                        "Rows Returned",
                        result.get("row_count", 0),
                    )

                    st.subheader("Generated SQL")

                    st.code(
                        data.get("generated_sql") or "",
                        language="sql",
                    )

                    with st.expander("SQL Explanation"):
                        st.write(data.get("sql_explanation", ""))

                    with st.expander("Intent Validation Details"):
                        st.write(
                            validation.get("reason", "No details available.")
                        )

                    st.subheader("Query Results")

                    columns = result.get("columns", [])
                    rows = result.get("rows", [])

                    if columns:
                        dataframe = pd.DataFrame(
                            rows,
                            columns=columns,
                        )
                        st.dataframe(
                            dataframe,
                            use_container_width=True,
                        )
                    else:
                        st.info("The query returned no columns.")

                    if result.get("truncated"):
                        st.warning(
                            f"Results were limited to "
                            f"{result.get('max_rows')} rows."
                        )

                else:
                    st.error(data.get("message", "Query failed."))

                    if data.get("generated_sql"):
                        st.subheader("Generated SQL")
                        st.code(data["generated_sql"], language="sql")

                    if data.get("intent_validation"):
                        st.write(data["intent_validation"])

            else:
                st.error(
                    f"API Error ({response.status_code}): "
                    f"{response.text}"
                )

        except requests.Timeout:
            st.error("The request timed out. Please try again.")

        except requests.RequestException as exc:
            st.error(f"Could not connect to the API: {exc}")

st.divider()

st.caption(
    "SQL execution is protected by validation and a read-only database connection."
)
