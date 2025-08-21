import sqlite3
import streamlit as st
from langchain.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Database connection
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

# LangChain LLM setup
llm = Ollama(model="llama2")  # You can change to mistral/gpt etc.
prompt = PromptTemplate(
    input_variables=["question"],
    template="Convert the following natural language question into an SQL query for a SQLite database with tables customers(id,name) and orders(id,customer_id,order_date,amount):\n\nQuestion: {question}\nSQL Query:"
)
sql_chain = LLMChain(llm=llm, prompt=prompt)

# Streamlit UI
st.title("📝 Natural Language → SQL Query Generator")

question = st.text_input("Ask a question (e.g., 'Show all customers who ordered in August')")
if st.button("Generate SQL"):
    sql_query = sql_chain.run(question)
    st.subheader("Generated SQL Query")
    st.code(sql_query, language="sql")

    try:
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        st.subheader("Query Results")
        st.write(rows)
    except Exception as e:
        st.error(f" Error executing SQL: {e}")
