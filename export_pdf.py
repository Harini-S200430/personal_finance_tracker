import streamlit as st
import sqlite3
import pandas as pd
from fpdf import FPDF, XPos, YPos
from io import BytesIO

# Fetch transactions
def fetch_transactions(user_id):
    conn = sqlite3.connect("finance.db")
    # It's generally safer to use parameter binding to prevent SQL injection,
    # though for a simple integer user_id, f-string might be less critical.
    # For demonstration, let's keep it simple with f-string for now.
    df = pd.read_sql_query(f"SELECT * FROM transactions WHERE user_id={user_id}", conn)
    conn.close()
    return df

# Export PDF in memory
def export_pdf_bytes(user_id, df):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(200, 10, text="Personal Finance Report", new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.ln(5)

    headers = ["Date", "Type", "Category", "Amount", "Description"]
    col_widths = [30, 25, 40, 25, 70]

    # Add table headers
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, text=header, border=1)
    pdf.ln()

    # Add table rows
    for _, row in df.iterrows():
        # Ensure data types are strings for FPDF cell
        pdf.cell(col_widths[0], 10, str(row['date']), border=1)
        pdf.cell(col_widths[1], 10, str(row['type']), border=1)
        pdf.cell(col_widths[2], 10, str(row['category']), border=1)
        pdf.cell(col_widths[3], 10, str(row['amount']), border=1)
        pdf.cell(col_widths[4], 10, str(row['description']), border=1)
        pdf.ln()

    total_income = df[df['type'] == 'Income']['amount'].sum()
    total_expense = df[df['type'] == 'Expense']['amount'].sum()
    total_saved = total_income - total_expense

    pdf.ln(5)
    pdf.cell(200, 10, text=f"Total Income: {total_income}", new_y=YPos.NEXT)
    pdf.cell(200, 10, text=f"Total Expense: {total_expense}", new_y=YPos.NEXT)
    pdf.cell(200, 10, text=f"Total Saved: {total_saved}", new_y=YPos.NEXT)

    pdf_bytes = BytesIO()
    pdf.output(pdf_bytes)
    pdf_bytes.seek(0) # IMPORTANT: Reset buffer position to the beginning
    return pdf_bytes

# Streamlit UI
st.title("Personal Finance Tracker")

user_id = st.number_input("Enter your User ID", min_value=1, step=1)

if st.button("Show Transactions and Generate Report"):
    df = fetch_transactions(user_id)
    if df.empty:
        st.warning("No transactions found for this user.")
    else:
        st.subheader("Your Transactions")
        st.dataframe(df)

        pdf_bytes = export_pdf_bytes(user_id, df)
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name=f"user_{user_id}_finance_report.pdf",
            mime="application/pdf"
        )
        st.success("✅ PDF is ready to download! Click the button above.")