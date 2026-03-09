import numpy as np
import pandas as pd
import streamlit as st
from openai import OpenAI
import sqlite3
import traceback
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_KEY")

# Initialize OpenAI Client (NEW WAY)
client = OpenAI(api_key=api_key)

# Function to get all table names from the database
def get_table_names(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [table[0] for table in cursor.fetchall()]
    return tables

# Function to get metadata for a specific table
def get_table_metadata(conn, table_name):
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    
    column_info = "\n".join([f"- Column {col[1]}: It is the column named {col[1]}" for col in columns])
    metadata = f"####\nTable '{table_name}':\n{column_info}\n"
    
    return metadata

# Function to create a dynamic prompt for the selected table
def create_prompt(userquery, table_metadata, table_name):
    prompt = f"""Given an input question, first create a syntactically correct SQLite query to run on the following table.
    
    Table and columns Metadata is given below:
    
    {table_metadata}

    '''Question: {userquery}''' for the table '{table_name}'.
    """
    return prompt

# Function to generate SQL query using OpenAI (UPDATED for OpenAI v1.0+)
def generate_sqlquery(prompt_input):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "system", "content": "You are an AI that generates SQL queries from natural language."},
                  {"role": "user", "content": prompt_input}],
        max_tokens=512,
        temperature=0.3,
    )
    
    sqlquery = response.choices[0].message.content.strip()

    # CLEAN UP SQL QUERY
    sqlquery = sqlquery.replace("```sql", "").replace("```", "").strip()  # Remove code block formatting
    return sqlquery

# Streamlit App Configuration
st.set_page_config(page_title="QueryGenie", layout="wide")
st.title("QueryGenie: Natural Language to SQL Transformation")

# Step 1: Upload database file
uploaded_file = st.file_uploader("Upload SQLite Database File", type=["db", "sqlite"])

if uploaded_file:
    try:
        # Save uploaded file to disk and connect
        db_path = "uploaded_database.db"
        with open(db_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        conn = sqlite3.connect(db_path)
        
        # Step 2: Fetch table names
        tables = get_table_names(conn)

        if tables:
            # Step 3: User selects a table
            selected_table = st.selectbox('Select a Table', tables)

            if selected_table:
                # Step 4: Fetch table metadata
                table_metadata = get_table_metadata(conn, selected_table)

                # Step 5: User enters a query
                userquery = st.text_input('Please type your query')

                if userquery and st.button('Generate SQL & Query'):
                    prompt = create_prompt(userquery, table_metadata, selected_table)
                    sqlquery = generate_sqlquery(prompt)

                    st.markdown(f"**Generated SQL Query:**\n```sql\n{sqlquery}\n```")

                    # Execute the SQL query
                    try:
                        df = pd.read_sql_query(sqlquery, conn)
                        st.markdown("### Query Result:")
                        st.dataframe(df)
                    except Exception as sql_error:
                        st.error(f"SQL Execution Error: {sql_error}")

    except Exception as e:
        st.error("Error processing the database file. Please check the structure.")
        st.text(traceback.format_exc())
