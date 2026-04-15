from flask import Flask, render_template, request, redirect
import sqlite3
import pandas as pd

app = Flask(__name__)

# Create database table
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


# ✅ HOME (SHOW DATA)
@app.route("/")
def home():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions")
    data = cursor.fetchall()
    conn.close()

    return render_template("index.html", data=data)


# ✅ ADD TRANSACTION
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

        return redirect("/")

    return render_template("add.html")


# ✅ DELETE TRANSACTION
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    conn.execute("DELETE FROM transactions WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")


# ✅ REPORT
@app.route("/report")
def report():
    conn = sqlite3.connect("database.db")

    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()

    total_expense = df[df['type'] == 'expense']['amount'].sum()
    total_income = df[df['type'] == 'income']['amount'].sum()

    category_expense = df[df['type'] == 'expense'].groupby('category')['amount'].sum()

    message = ""
    if not category_expense.empty:
        top_category = category_expense.idxmax()
        top_amount = category_expense.max()

        if top_amount > 3000:
            message = f"You are spending too much on {top_category} ⚠️"

    data = df.values.tolist()

    return render_template(
        "report.html",
        data=data,
        total=total_expense,
        income=total_income,
        message=message,
        category_expense=category_expense.to_dict()
    )


if __name__ == "__main__":
    app.run(debug=True)
