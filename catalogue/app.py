
from flask import Flask, jsonify, request
import sqlite3
import os

app = Flask(__name__)

DB_PATH = "/app/data/catalogue.db"

os.makedirs("/app/data", exist_ok=True)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if count == 0:
        conn.executemany(
            "INSERT INTO products (name, price) VALUES (?, ?)",
            [
                ("Huile essentielle de lavande", 25.0),
                ("Savon naturel", 12.0),
                ("Creme naturelle", 30.0)
            ]
        )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Bienvenue dans le service Catalogue !"


@app.route("/products", methods=["GET"])
def get_products():
    conn = get_db()
    products = conn.execute(
        "SELECT * FROM products"
    ).fetchall()
    conn.close()

    return jsonify([dict(p) for p in products])


@app.route("/products", methods=["POST"])
def add_product():
    data = request.get_json()

    if not data or "name" not in data or "price" not in data:
        return jsonify({"error": "name et price sont obligatoires"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO products (name, price) VALUES (?, ?)",
        (data["name"], data["price"])
    )
    conn.commit()

    product_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": product_id,
        "name": data["name"],
        "price": data["price"]
    }), 201


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

