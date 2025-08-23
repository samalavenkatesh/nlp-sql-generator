# import sqlite3
# import re
# import streamlit as st
# from langchain_community.llms import Ollama
# from langchain.prompts import PromptTemplate
# from langchain.chains import LLMChain

# # Database connection
# conn = sqlite3.connect("sales.db")
# cursor = conn.cursor()

# # LangChain LLM setup
# llm = Ollama(model="gemma:2b")  # You can change to mistral/gpt etc.
# prompt = PromptTemplate(
#     input_variables=["question"],
#     template="Convert the following natural language question into an SQL query for a SQLite database with tables customers(id,name) and orders(id,customer_id,order_date,amount):\n\nQuestion: {question}\nSQL Query:"
# )
# sql_chain = LLMChain(llm=llm, prompt=prompt)

# # Streamlit UI
# st.title("📝 Natural Language → SQL Query Generator")

# question = st.text_input("Ask a question (e.g., 'Show all customers who ordered in August')")

# def extract_sql(text):
#     """
#     Extracts the SQL query from a larger text response.
#     Handles markdown, explanations, and embedded code blocks.
#     """
#     # Try to extract code block first
#     match = re.search(r"```sql(.*?)```", text, re.DOTALL | re.IGNORECASE)
#     if match:
#         return match.group(1).strip()
    
#     # Fallback: Try to find first SQL-looking SELECT query
#     match = re.search(r"(SELECT .*?)(?:\n\n|\Z)", text, re.IGNORECASE | re.DOTALL)
#     if match:
#         return match.group(1).strip()

#     # Fallback: return original in case it's already clean
#     return text.strip()


# if st.button("Generate SQL"):
#     raw_sql = sql_chain.run(question)
#     sql_query = extract_sql(raw_sql)

#     st.subheader("Generated SQL Query")
#     st.code(sql_query, language="sql")

#     try:
#         cursor.execute(sql_query)
#         rows = cursor.fetchall()
#         st.subheader("Query Results")
#         st.write(rows)
#     except Exception as e:
#         st.error(f"Error executing SQL: {e}")

import re
import streamlit as st
import pandas as pd
from db_connect import get_connection

from langchain.prompts import PromptTemplate
from langchain_ollama import OllamaLLM  # latest import

# === Connect to DB ===
conn = get_connection()
cursor = conn.cursor()

# === Schema Auto-Discovery (MySQL) ===
def get_schema_description_mysql(conn):
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    schema_lines = []
    for (table_name,) in tables:
        cursor.execute(f"SHOW COLUMNS FROM {table_name}")
        columns = cursor.fetchall()
        cols_str = ", ".join([f"{col[0]} {col[1]}" for col in columns])
        schema_lines.append(f"{table_name}({cols_str})")
    return "\n".join(schema_lines)

schema_description = get_schema_description_mysql(conn)

# === Prompt Template ===
prompt_template = f"""
You are an AI assistant that converts natural language questions into valid MySQL queries.

The database has the following tables:

{schema_description}

⚠️ Rules:
- Only generate SQL queries.
- Only SELECT statements are allowed.
- Do not include explanations, markdown, or text — output SQL only.

Question: {{question}}
"""

prompt = PromptTemplate(input_variables=["question"], template=prompt_template)

# === LLM Setup ===
llm = OllamaLLM(model="gemma:2b", temperature=0)
chain = prompt | llm

# === SQL Extractor ===
def extract_sql(text: str) -> str:
    # Remove ```sql ... ``` blocks
    match = re.search(r"```sql(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Remove SQL: prefix
    match = re.search(r"SQL:\s*(.*)", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Capture first SELECT statement
    match = re.search(r"(SELECT .*?;)", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Fallback
    return text.strip()

# === Streamlit UI ===
st.title("🧠 NL → SQL (MySQL + LangChain + Ollama)")
st.subheader("📊 Database Schema")
st.text(schema_description)

question = st.text_input("🔎 Ask your question in natural language:")

if st.button(" Generate SQL and Run"):
    if not question.strip():
        st.error("Please enter a question.")
    else:
        with st.spinner("Generating SQL..."):
            llm_output = chain.invoke(question)
            llm_text = llm_output.get("text") if isinstance(llm_output, dict) else llm_output

            sql_query = extract_sql(llm_text)

        # === Safety check: only SELECT allowed ===
        if not sql_query.lower().strip().startswith("select"):
            st.error("Only SELECT queries are allowed! The model generated something else.")
        else:
            st.subheader(" Generated SQL Query")
            st.code(sql_query, language="sql")

            try:
                cursor.execute(sql_query)
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]

                if rows:
                    df = pd.DataFrame(rows, columns=columns)
                    st.subheader(" Query Results")
                    st.dataframe(df)
                else:
                    st.info("No results found.")
            except Exception as e:
                st.error(f"Error executing SQL: {e}")
