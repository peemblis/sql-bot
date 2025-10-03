import streamlit as st
import requests
import pandas as pd
import json

# Configure Streamlit page
st.set_page_config(
    page_title="SQL Bot - Text to SQL Converter",
    page_icon="🤖",
    layout="wide"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def get_schema():
    """Fetch database schema from the API."""
    try:
        response = requests.get(f"{API_BASE_URL}/schema")
        if response.status_code == 200:
            return response.json()["schema"]
        return "Schema not available"
    except requests.exceptions.RequestException:
        return "Backend not accessible"

def convert_text_to_sql(query, schema_context, ai_provider):
    """Convert natural language to SQL using the API."""
    try:
        payload = {
            "query": query,
            "schema_context": schema_context,
            "ai_provider": ai_provider
        }
        response = requests.post(f"{API_BASE_URL}/text-to-sql", json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection error: {str(e)}"}

def execute_sql(sql_query):
    """Execute SQL query using the API."""
    try:
        payload = {"sql_query": sql_query}
        response = requests.post(f"{API_BASE_URL}/execute-sql", json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection error: {str(e)}"}

# Streamlit App
def main():
    st.title("🤖 SQL Bot - Text to SQL Converter")
    st.markdown("Convert natural language queries to SQL statements using AI")

    # Sidebar for configuration
    with st.sidebar:
        st.header("Configuration")

        # AI Provider selection
        ai_provider = st.selectbox(
            "AI Provider",
            ["openai", "anthropic"],
            help="Choose the AI service for text-to-SQL conversion"
        )

        st.subheader("Database Schema")
        if st.button("Refresh Schema"):
            st.session_state.schema = get_schema()

        # Get and display schema
        if "schema" not in st.session_state:
            st.session_state.schema = get_schema()

        schema_display = st.text_area(
            "Current Schema",
            value=st.session_state.schema,
            height=300,
            help="Database schema for context"
        )

    # Main interface
    col1, col2 = st.columns([1, 1])

    with col1:
        st.header("Natural Language Query")

        # Sample queries
        sample_queries = [
            "Show all employees in the Engineering department",
            "What is the average salary by department?",
            "List all projects with their budgets",
            "Who are the highest paid employees?",
            "Show departments with their total employee count"
        ]

        selected_sample = st.selectbox("Sample Queries", [""] + sample_queries)

        # Text input for query
        user_query = st.text_area(
            "Enter your question:",
            value=selected_sample if selected_sample else "",
            height=100,
            placeholder="e.g., Show me all employees with salary greater than 70000"
        )

        if st.button("Convert to SQL", type="primary"):
            if user_query:
                with st.spinner("Converting to SQL..."):
                    result = convert_text_to_sql(user_query, st.session_state.schema, ai_provider)
                    st.session_state.conversion_result = result
            else:
                st.warning("Please enter a query")

    with col2:
        st.header("Generated SQL")

        if "conversion_result" in st.session_state:
            result = st.session_state.conversion_result

            if "error" in result:
                st.error(f"Error: {result['error']}")
            else:
                # Display SQL query
                sql_query = result.get("sql_query", "")
                st.code(sql_query, language="sql")

                # Display explanation and confidence
                explanation = result.get("explanation", "")
                confidence = result.get("confidence", 0)

                st.info(f"**Explanation:** {explanation}")
                st.metric("Confidence", f"{confidence:.1%}")

                # Store SQL query for execution
                st.session_state.generated_sql = sql_query

    # SQL Execution Section
    st.header("SQL Execution")

    # Manual SQL input
    manual_sql = st.text_area(
        "SQL Query (edit if needed):",
        value=st.session_state.get("generated_sql", ""),
        height=100
    )

    col1, col2 = st.columns([1, 4])

    with col1:
        execute_button = st.button("Execute SQL", type="primary")

    with col2:
        if st.button("Clear Results"):
            if "execution_result" in st.session_state:
                del st.session_state.execution_result

    if execute_button and manual_sql:
        with st.spinner("Executing SQL..."):
            execution_result = execute_sql(manual_sql)
            st.session_state.execution_result = execution_result

    # Display execution results
    if "execution_result" in st.session_state:
        result = st.session_state.execution_result

        if "error" in result:
            st.error(f"Execution Error: {result['error']}")
        else:
            st.subheader("Query Results")

            results = result.get("results", [])
            row_count = result.get("row_count", 0)

            if results:
                # Convert to DataFrame for better display
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True)

                # Download option
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download as CSV",
                    data=csv,
                    file_name="query_results.csv",
                    mime="text/csv"
                )
            else:
                st.info(f"Query executed successfully. Rows affected: {row_count}")

    # Footer
    st.markdown("---")
    st.markdown("Built with Streamlit and FastAPI | Powered by AI")

if __name__ == "__main__":
    main()