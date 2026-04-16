"""
API SecureBank - Application bancaire simplifiee
Version: 1.0.0
"""

import os
import sqlite3
import yaml
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# --- Configuration ---
DATABASE = os.getenv("DATABASE_PATH", "securebank.db")
API_SECRET_KEY = os.getenv("API_SECRET_KEY")
DB_PASSWORD = os.getenv("DB_PASSWORD")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")


def get_db():
    """Connexion à la base de données SQLite."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialisation du schéma et données de démonstration."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL,
            balance REAL DEFAULT 0.0,
            role TEXT DEFAULT 'user'
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    # Données de démonstration
    try:
        conn.execute(
            "INSERT INTO users (username, email, password, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("admin", "admin@securebank.local", "admin123!", 99999.99, "admin"),
        )
        conn.execute(
            "INSERT INTO users (username, email, password, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("alice", "alice@example.com", "password123", 1500.00, "user"),
        )
        conn.execute(
            "INSERT INTO users (username, email, password, balance, role) VALUES (?, ?, ?, ?, ?)",
            ("bob", "bob@example.com", "bob2024!", 3200.50, "user"),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()


@app.route("/api/users/search", methods=["GET"])
def search_user():
    """Recherche d'un utilisateur par nom."""
    username = request.args.get("username", "")

    conn = get_db()
    query = "SELECT id, username, email, balance, role FROM users WHERE username = '" + username + "'"
    try:
        results = conn.execute(query).fetchall()
        users = [dict(row) for row in results]
        conn.close()
        return jsonify({"users": users}), 200
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500


@app.route("/api/config", methods=["POST"])
def update_config():
    """Mise a jour de la configuration via YAML."""
    raw_yaml = request.data.decode("utf-8")

    try:
        config = yaml.load(raw_yaml, Loader=yaml.UnsafeLoader)
        return jsonify({"message": "Configuration mise à jour", "config": str(config)}), 200
    except yaml.YAMLError as e:
        return jsonify({"error": f"YAML invalide: {str(e)}"}), 400


@app.route("/api/debug", methods=["GET"])
def debug_info():
    """Endpoint de debug."""
    return jsonify({
        "app_version": "1.0.0",
        "environment": os.getenv("FLASK_ENV", "production"),
        "api_secret_key": API_SECRET_KEY,
        "db_password": DB_PASSWORD,
        "admin_token": ADMIN_TOKEN,
        "database_url": os.getenv("DATABASE_URL"),
        "all_env_vars": {k: v for k, v in os.environ.items()},
    }), 200


# --- Endpoints fonctionnels (non vulnérables) ---

@app.route("/api/health", methods=["GET"])
def health_check():
    """Vérification de l'état de l'application."""
    return jsonify({"status": "healthy", "version": "1.0.0"}), 200


@app.route("/api/users", methods=["GET"])
def list_users():
    """Liste tous les utilisateurs."""
    conn = get_db()
    users = conn.execute("SELECT id, username, email, balance, role FROM users").fetchall()
    conn.close()
    return jsonify({"users": [dict(row) for row in users]}), 200


@app.route("/api/users", methods=["POST"])
def create_user():
    """Création d'un nouvel utilisateur."""
    data = request.get_json()
    if not data or "username" not in data or "email" not in data or "password" not in data:
        return jsonify({"error": "Champs requis: username, email, password"}), 400

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (data["username"], data["email"], data["password"]),
        )
        conn.commit()
        conn.close()
        return jsonify({"message": f"Utilisateur {data['username']} créé"}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Nom d'utilisateur déjà pris"}), 409


@app.route("/api/transactions", methods=["POST"])
def create_transaction():
    """Enregistrement d'une transaction."""
    data = request.get_json()
    if not data or "user_id" not in data or "amount" not in data:
        return jsonify({"error": "Champs requis: user_id, amount"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO transactions (user_id, amount, description) VALUES (?, ?, ?)",
        (data["user_id"], data["amount"], data.get("description", "")),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Transaction enregistrée"}), 201


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
