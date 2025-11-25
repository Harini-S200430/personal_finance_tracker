import streamlit as st
import sqlite3
import pandas as pd
from fpdf import FPDF, XPos, YPos

# --------------------------------------------------
# Database Create Tables (Only runs once)
# --------------------------------------------------
def create_tables():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            type TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()

create_tables()

# --------------------------------------------------
# Authentication
# --------------------------------------------------
def register_user(username, password):
    conn = sqlite3.connect("finance.db")
    try:
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        st.success("Registered Successfully!")
    except sqlite3.IntegrityError:
        st.error("Username already exists")
    conn.close()

def login_user(username, password):
    conn = sqlite3.connect("finance.db")
    user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
    conn.close()
    return user

# --------------------------------------------------
# Transaction Functions
# --------------------------------------------------
def add_transaction(user_id, date, t_type, category, amount, description):
    conn = sqlite3.connect("finance.db")
    conn.execute(
        "INSERT INTO transactions (user_id, date, type, category, amount, description) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, date, t_type, category, amount, description)
    )
    conn.commit()
    conn.close()
    st.success("Transaction added successfully!")

def fetch_transactions(user_id):
    conn = sqlite3.connect("finance.db")
    df = pd.read_sql_query(f"SELECT * FROM transactions WHERE user_id={user_id}", conn)
    conn.close()
    return df

# --------------------------------------------------
# PDF Export
# --------------------------------------------------
def export_pdf(user_id, df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(200, 10, text=f"Finance Report - User {user_id}", align="C")
    pdf.ln(15)

    pdf.set_font("Helvetica", "B", 12)
    headers = ["Date", "Type", "Category", "Amount", "Description"]
    col_widths = [30, 25, 40, 25, 70]

    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 8, header, border=1)
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    for _, row in df.iterrows():
        pdf.cell(col_widths[0], 8, str(row['date']), border=1)
        pdf.cell(col_widths[1], 8, str(row['type']), border=1)
        pdf.cell(col_widths[2], 8, str(row['category']), border=1)
        pdf.cell(col_widths[3], 8, str(row['amount']), border=1)
        pdf.cell(col_widths[4], 8, str(row['description']), border=1)
        pdf.ln()

    total_income = df[df['type'] == "Income"]['amount'].sum()
    total_expense = df[df['type'] == "Expense"]['amount'].sum()
    pdf.ln(5)
    pdf.cell(200, 10, f"Total Income: {total_income}", new_y=YPos.NEXT)
    pdf.cell(200, 10, f"Total Expense: {total_expense}", new_y=YPos.NEXT)
    pdf.cell(200, 10, f"Net Savings: {total_income - total_expense}", new_y=YPos.NEXT)

    filename = f"user_{user_id}_report.pdf"
    pdf.output(filename)
    return filename

# --------------------------------------------------
# Streamlit UI
# --------------------------------------------------
st.title("Personal Finance Tracker 💸")

menu = ["Login", "Register"]
choice = st.sidebar.radio("Menu", menu)

if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

if choice == "Register":
    st.subheader("Create Account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Register"):
        register_user(username, password)

elif choice == "Login":
    if st.session_state.logged_in_user is None:
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state.logged_in_user = user
                st.rerun()
            else:
                st.error("Invalid username or password")
    else:
        user = st.session_state.logged_in_user
        user_id = user[0]
        st.success(f"Logged in as {user[1]} ✨")

        # --------------------------------------------
        # Add Transaction
        # --------------------------------------------
        st.subheader("Add Transaction")
        with st.form("add_form", clear_on_submit=True):
            date = st.date_input("Date")
            t_type = st.selectbox("Type", ["Income", "Expense"])
            category = st.text_input("Category")
            amount = st.number_input("Amount", min_value=0.0)
            desc = st.text_input("Description")

            if st.form_submit_button("Save"):
                add_transaction(user_id, str(date), t_type, category, amount, desc)

        # --------------------------------------------
        # Show Transactions
        # --------------------------------------------
        df = fetch_transactions(user_id)
        st.subheader("Transaction History")

        if df.empty:
            st.info("No transactions added yet!")
        else:
            st.dataframe(df, use_container_width=True)

            pdf_file = export_pdf(user_id, df)
            with open(pdf_file, "rb") as f:
                st.download_button("Download PDF Report", f, file_name=pdf_file)

        # Logout
        if st.button("Logout"):
            st.session_state.logged_in_user = None
            st.rerun()
