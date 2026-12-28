import os
from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__, template_folder=".")

# --- DATABASE PATH CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "finance_emotion.db")
# -----------------------------------

def init_db():
    """Initialize the database and create the table if it doesn't exist."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                item TEXT NOT NULL,
                category TEXT NOT NULL,
                emotion TEXT NOT NULL,
                date TEXT NOT NULL
            )
        ''')
        conn.commit()

init_db()  # "flask run" par bhi table ban jayegi

# --- PAGE ROUTES ---

@app.route('/')
def index():
    """Render the main dashboard to log transactions."""
    return render_template('index.html')

@app.route('/history')
def history():
    """Render the transaction history page."""
    return render_template('history.html')

@app.route('/analytics')
def analytics():
    """Render the analytics and insights page."""
    return render_template('analytics.html')

# --- API ROUTES ---

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Fetch all expenses from the database."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, amount, item, category, emotion, date FROM expenses ORDER BY id DESC")
            rows = cursor.fetchall()
            
            expenses = []
            for row in rows:
                expenses.append({
                    "id": row[0],
                    "amount": row[1],
                    "item": row[2],
                    "category": row[3],
                    "emotion": row[4],
                    "date": row[5]
                })
            return jsonify({"status": "success", "data": expenses}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add a new expense to the database."""
    try:
        data = request.get_json()
        data = data or {}
        amount = float(data.get('amount') or 0)
        item = data.get('item')
        category = data.get('category')
        emotion = data.get('emotion')
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if amount <= 0 or not all([item, category, emotion]):
             return jsonify({"status": "error", "message": "Missing required fields"}), 400

        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO expenses (amount, item, category, emotion, date) VALUES (?, ?, ?, ?, ?)",
                (amount, item, category, emotion, date)
            )
            conn.commit()
            
        return jsonify({"status": "success", "message": "Expense added successfully!"}), 201
    except ValueError:
        return jsonify({"status": "error", "message": "Invalid amount format"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)