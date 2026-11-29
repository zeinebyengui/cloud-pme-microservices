
from flask import Flask, request, jsonify
import sqlite3
import os
import json
import urllib.request
import urllib.error

app = Flask(__name__)

DB_PATH = "/app/data/commandes.db"

CATALOGUE_URL = os.getenv(
    "CATALOGUE_URL",
    "http://catalogue-container:8000"
)

NOTIFICATIONS_URL = os.getenv(
    "NOTIFICATIONS_URL",
    "http://notifications-container:8002"
)


def init_db():
    os.makedirs("/app/data", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def http_get(url):
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def http_post(url, data):
    payload = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not data or not data.get("product") or data.get("quantity") is None:
        return jsonify({"error": "Données manquantes"}), 400

    try:
        quantity = int(data["quantity"])
        if quantity <= 0:
            return jsonify({"error": "Quantité invalide"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "Quantité invalide"}), 400

    product = str(data["product"]).strip()

    if not product:
        return jsonify({"error": "Produit invalide"}), 400

    # 1. Vérifier le produit dans Catalogue
    try:
        products = http_get(CATALOGUE_URL + "/products")

    except (urllib.error.URLError, TimeoutError, ValueError):
        return jsonify({
            "error": "Service Catalogue indisponible"
        }), 503

    found_product = next(
        (
            p for p in products
            if str(p["id"]) == product
            or p["name"].strip().lower() == product.lower()
        ),
        None
    )

    if not found_product:
        return jsonify({
            "error": "Produit introuvable dans Catalogue"
        }), 404

    # 2. Enregistrer la commande
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO orders (product, quantity) VALUES (?, ?)",
        (found_product["name"], quantity)
    )

    order_id = cursor.lastrowid

    conn.commit()
    conn.close()

    # 3. Envoyer automatiquement une notification
    notification_status = "sent"
    notification_data = None

    try:
        notification_data = http_post(
            NOTIFICATIONS_URL + "/notify",
            {
                "message": (
                    f"Nouvelle commande #{order_id}: "
                    f"{found_product['name']} "
                    f"(Quantité: {quantity})"
                )
            }
        )

    except (urllib.error.URLError, TimeoutError, ValueError):
        notification_status = "failed"

    return jsonify({
        "message": "Commande créée avec succès",
        "order": {
            "id": order_id,
            "product": found_product["name"],
            "quantity": quantity
        },
        "notification_status": notification_status,
        "notification": notification_data
    }), 201


@app.route("/orders", methods=["GET"])
def get_orders():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    orders = [
        dict(row)
        for row in conn.execute("SELECT * FROM orders").fetchall()
    ]

    conn.close()

    return jsonify(orders)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001, debug=False)
