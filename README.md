# QueryGenie - Natural Language to SQL

QueryGenie is a Streamlit application that converts natural language questions into SQL queries using OpenAI.

Users can upload a SQLite database and ask questions in plain English.
The system generates SQL queries automatically and displays the results.

## Features

* Convert natural language to SQL
* Upload SQLite databases
* Automatic table metadata detection
* AI generated SQL queries
* Execute queries and display results

## Tech Stack

* Python
* Streamlit
* OpenAI API
* SQLite
* Pandas

## Project Structure

querygenie-sql-ai

│
├── app.py
├── sample_databases/
├── requirements.txt
├── .gitignore
└── README.md

## Installation

Install dependencies

pip install -r requirements.txt

## Run the Application

streamlit run app.py

## Example Usage

1. Upload a SQLite database
2. Select a table
3. Ask a question in natural language

Example:

Show all customers who purchased more than 5 items

The AI will generate the SQL query and display the results.

## Environment Variables

Create a `.env` file:

OPENAI_KEY=your_openai_api_key

## Future Improvements

* Support multiple tables
* Query explanation
* Visualization of results
