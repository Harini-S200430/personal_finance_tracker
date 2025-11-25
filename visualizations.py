import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Fetch transactions for a user
def fetch_transactions(user_id):
    conn = sqlite3.connect("finance.db")
    df = pd.read_sql_query(f"SELECT * FROM transactions WHERE user_id={user_id}", conn)
    conn.close()
    return df

# Get user ID
user_id = int(input("Enter your user ID to view Expenses + Savings Bar Chart: "))
df = fetch_transactions(user_id)

if df.empty:
    print("No transactions found for this user.")
else:
    # Calculate totals
    income_total = df[df['type'] == 'Income']['amount'].sum()
    expense_df = df[df['type'] == 'Expense']
    expense_total = expense_df['amount'].sum()

    # Prepare data for bar chart
    if not expense_df.empty or income_total > 0:
        category_df = expense_df.groupby('category')['amount'].sum().sort_values(ascending=False)

        # Add saved amount as a separate "category"
        saved_amount = income_total - expense_total
        if saved_amount > 0:
            category_df['Saved'] = saved_amount

        # Remove zero-value categories
        category_df = category_df[category_df > 0]

        # Plot bar chart
        plt.figure(figsize=(10,6))
        bars = plt.bar(category_df.index, category_df.values, color=plt.cm.Set3.colors[:len(category_df)])
        plt.title("Expenses & Savings by Category", fontsize=16)
        plt.ylabel("Amount")
        plt.xlabel("Category")
        plt.xticks(rotation=30, ha='right')

        # Add value labels on top of bars
        for bar in bars:
            yval = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2, yval + 0.01*yval, f"{yval:.0f}", ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.show()
    else:
        print("No expenses or income recorded for this user.")
