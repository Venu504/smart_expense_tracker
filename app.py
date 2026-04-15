from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Create database table (runs once)
conn = sqlite3.connect("database.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    category TEXT,
    amount REAL,
    date TEXT
)
""")
conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        type = request.form["type"]
        category = request.form["category"]
        amount = request.form["amount"]
        date = request.form["date"]

        conn = sqlite3.connect("database.db")
        conn.execute(
            "INSERT INTO transactions (type, category, amount, date) VALUES (?, ?, ?, ?)",
            (type, category, amount, date)
        )
        conn.commit()
        conn.close()

        return redirect("/")  # go back after adding

    return render_template("add.html")
import pandas as pd

@app.route("/report")
def report():
    conn = sqlite3.connect("database.db")

    # Load data into pandas
    df = pd.read_sql_query("SELECT * FROM transactions", conn)

    conn.close()

    # Basic calculations
    total_expense = df[df['type'] == 'expense']['amount'].sum()
    total_income = df[df['type'] == 'income']['amount'].sum()

    # Category-wise expense
    category_expense = df[df['type'] == 'expense'].groupby('category')['amount'].sum()

    # Smart message
    message = ""

    if not category_expense.empty:
        top_category = category_expense.idxmax()
        top_amount = category_expense.max()

        if top_amount > 3000:
            message = f"You are spending too much on {top_category} ⚠️"

    # Convert data back for HTML
    data = df.values.tolist()

    return render_template(
        "report.html",
        data=data,
        total=total_expense,
        income=total_income,
        message=message,
        category_expense=category_expense.to_dict()
    )
def get_data():
    conn = sqlite3.connect("database.db")
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    return df


if __name__ == "__main__":
    app.run(debug=True)
