
from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB_PATH = "/app/data/notifications.db"

# Create database directory
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize SQLite database
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

@app.route('/notify', methods=['POST'])
def notify():
    data = request.get_json(silent=True)

    if not data or not data.get('message'):
        return jsonify({"error": "Message is required"}), 400

    conn = get_db_connection()

    cursor = conn.execute(
        "INSERT INTO notifications (message, status) VALUES (?, ?)",
        (data['message'], 'sent')
    )

    conn.commit()

    notification = conn.execute(
        "SELECT * FROM notifications WHERE id = ?",
        (cursor.lastrowid,)
    ).fetchone()

    result = dict(notification)
    conn.close()

    return jsonify(result), 201

@app.route('/notifications', methods=['GET'])
def get_notifications():
    conn = get_db_connection()

    rows = conn.execute(
        "SELECT * FROM notifications ORDER BY id"
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in rows])

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8002)

