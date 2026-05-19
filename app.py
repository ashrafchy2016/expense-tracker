import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

from database import add_expense, get_expenses, delete_expense


st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")
st.title("Personal Expense Tracker 💰")


CATEGORIES = [
    "Food",
    "Transport",
    "Housing",
    "Entertainment",
    "Shopping",
    "Bills",
    "Health",
    "Other",
]


with st.sidebar:
    st.subheader("Add New Expense")
    with st.form("add_expense_form", clear_on_submit=True):
        new_date = st.date_input("Date", value=date.today())
        new_amount = st.number_input(
            "Amount", min_value=0.01, step=0.01, format="%.2f"
        )
        new_category = st.selectbox("Category", CATEGORIES)
        new_description = st.text_input("Description")
        submitted = st.form_submit_button("Add Expense")

        if submitted:
            add_expense(
                new_date.isoformat(),
                float(new_amount),
                new_category,
                new_description,
            )
            st.success("Expense added!")
            st.rerun()


expenses = get_expenses()

if expenses.empty:
    st.info("No expenses yet. Add one from the sidebar to get started!")
else:
    st.subheader("Date Range Filter")
    col_start, col_end = st.columns(2)
    with col_start:
        start_date = st.date_input(
            "Start date", value=date.today() - timedelta(days=30)
        )
    with col_end:
        end_date = st.date_input("End date", value=date.today())

    expenses["date"] = pd.to_datetime(expenses["date"])
    mask = (expenses["date"] >= pd.to_datetime(start_date)) & (
        expenses["date"] <= pd.to_datetime(end_date)
    )
    filtered = expenses.loc[mask].copy()

    st.divider()

    st.subheader("Summary")
    total_spent = float(filtered["amount"].sum()) if not filtered.empty else 0.0
    num_expenses = int(len(filtered))
    avg_expense = (total_spent / num_expenses) if num_expenses > 0 else 0.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Spent", f"${total_spent:.2f}")
    m2.metric("Number of Expenses", num_expenses)
    m3.metric("Average per Expense", f"${avg_expense:.2f}")

    st.divider()

    st.subheader("Charts")
    c1, c2 = st.columns(2)
    with c1:
        if filtered.empty:
            st.info("No data in selected range.")
        else:
            by_category = (
                filtered.groupby("category", as_index=False)["amount"].sum()
            )
            pie = px.pie(
                by_category,
                names="category",
                values="amount",
                title="Spending by Category",
            )
            st.plotly_chart(pie, use_container_width=True)

    with c2:
        if filtered.empty:
            st.info("No data in selected range.")
        else:
            daily = (
                filtered.groupby(filtered["date"].dt.date, as_index=False)[
                    "amount"
                ].sum()
            )
            daily.columns = ["date", "amount"]
            line = px.line(
                daily,
                x="date",
                y="amount",
                title="Daily Spending",
                markers=True,
            )
            st.plotly_chart(line, use_container_width=True)

    st.divider()

    st.subheader("Expenses")
    st.dataframe(filtered, use_container_width=True)

    del_col1, del_col2 = st.columns([3, 1])
    with del_col1:
        delete_id = st.number_input(
            "Expense ID to delete", min_value=1, step=1, value=1
        )
    with del_col2:
        st.write("")
        st.write("")
        if st.button("Delete Expense"):
            delete_expense(int(delete_id))
            st.rerun()
