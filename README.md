# 📝 Natural Language to SQL Query Generator

## 📌 Overview
This project converts **plain English questions** into **SQL queries** using **LangChain + LLMs** and executes them on a sample SQLite database.  
It helps non-technical users interact with data without writing SQL.

## 🚀 Features
- Natural Language → SQL query conversion
- Executes queries on SQLite DB
- Interactive **Streamlit UI**
- Built with **Python, LangChain, Ollama**

## ⚙️ Setup
```bash
git clone https://github.com/your-username/nlp-sql-generator.git
cd nlp-sql-generator
pip install -r requirements.txt
python db_setup.py
streamlit run app.py
