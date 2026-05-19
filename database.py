import sqlite3
import pandas as pd

DB_PATH = "expenses.db"


# Create the expenses table if it does not already exist.
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                amount REAL,
                category TEXT,
                description TEXT
            )
            """
        )


# Insert a new expense row into the expenses table.
def add_expense(date, amount, category, description):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO expenses (date, amount, category, description) VALUES (?, ?, ?, ?)",
            (date, amount, category, description),
        )


# Return all expenses as a pandas DataFrame, ordered by date descending.
def get_expenses():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM expenses ORDER BY date DESC", conn
        )


# Delete an expense row by its id.
def delete_expense(expense_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


# Ensure the database and table exist as soon as the module is imported.
init_db()
