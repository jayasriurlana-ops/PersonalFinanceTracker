from flask import Flask, render_template, request, redirect
import matplotlib.pyplot as plt
import sqlite3

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/add', methods=['GET', 'POST'])
def add_transaction():

    if request.method == 'POST':

        transaction_type = request.form['type']
        category = request.form['category']
        amount = request.form['amount']

        conn = sqlite3.connect('finance.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO transactions(type, category, amount) VALUES (?, ?, ?)",
            (transaction_type, category, amount)
        )

        conn.commit()
        conn.close()

        return "Transaction Added Successfully!"

    return render_template('add_transaction.html')

@app.route('/view')
def view_transactions():

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions")

    transactions = cursor.fetchall()

    conn.close()

    return render_template(
        'view_transactions.html',
        transactions=transactions
    )

@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE type='Income'"
    )
    income = cursor.fetchone()[0]

    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE type='Expense'"
    )
    expense = cursor.fetchone()[0]

    conn.close()

    income = income or 0
    expense = expense or 0

    balance = income - expense

    return render_template(
        'dashboard.html',
        income=income,
        expense=expense,
        balance=balance
    )
    
@app.route('/chart')
def chart():

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT category, SUM(amount)
    FROM transactions
    WHERE type='Expense'
    GROUP BY category
    """)

    data = cursor.fetchall()

    conn.close()

    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]

    plt.figure(figsize=(6,6))

    plt.pie(
        amounts,
        labels=categories,
        autopct='%1.1f%%'
    )

    plt.title("Expense Distribution")
    
    print(categories)
    print(amounts)
    

    plt.savefig("static/charts/expense_chart.png")
    plt.close()

    return '''
    <h1>Expense Chart Generated!</h1>
    <img src="/static/charts/expense_chart.png">
    
    '''

@app.route('/delete/<int:id>')
def delete_transaction(id):

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view')    
    
if __name__ == "__main__":
    app.run(debug=True)