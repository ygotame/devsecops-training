"""
API SecureBank - Application bancaire simplifiée
Version: 2.0.0 (SÉCURISÉE - version corrigée)
"""

import os
import sqlite3
import logging
import yaml
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

# --- Logging structuré ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# --- Configuration ---
DATABASE = os.getenv("DATABASE_PATH", "securebank.db")
FLASK_ENV = os.getenv("FLASK_ENV", "production")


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


# ============================================================
# CORRECTION 1 : Requête paramétrée (protection injection SQL)
# Utilisation de placeholders '?' au lieu de la concaténation.
# SQLite échappe automatiquement les valeurs.
# ============================================================
@app.route("/api/users/search", methods=["GET"])
def search_user():
    """Recherche d'un utilisateur par nom."""
    username = request.args.get("username", "")

    conn = get_db()
    # SÉCURISÉ : requête paramétrée
    query = "SELECT id, username, email, balance, role FROM users WHERE username = ?"
    try:
        results = conn.execute(query, (username,)).fetchall()
        users = [dict(row) for row in results]
        conn.close()
        logger.info("Recherche utilisateur: '%s' - %d résultat(s)", username, len(users))
        return jsonify({"users": users}), 200
    except Exception as e:
        conn.close()
        logger.error("Erreur recherche utilisateur: %s", str(e))
        return jsonify({"error": "Erreur interne"}), 500


# ============================================================
# CORRECTION 2 : yaml.safe_load (protection exécution de code)
# safe_load() n'interprète que les types YAML standards
# et refuse les tags Python dangereux.
# ============================================================
@app.route("/api/config", methods=["POST"])
def update_config():
    """Mise à jour de la configuration via YAML."""
    raw_yaml = request.data.decode("utf-8")

    try:
        # SÉCURISÉ : yaml.safe_load bloque les tags dangereux
        config = yaml.safe_load(raw_yaml)
        logger.info("Configuration mise à jour: %s", str(config))
        return jsonify({"message": "Configuration mise à jour", "config": str(config)}), 200
    except yaml.YAMLError as e:
        logger.warning("Tentative de configuration YAML invalide: %s", str(e))
        return jsonify({"error": f"YAML invalide: {str(e)}"}), 400


# ============================================================
# CORRECTION 3 : Endpoint debug supprimé / protégé
# En production, aucun secret ne doit être exposé.
# On retourne uniquement des informations non sensibles.
# ============================================================
@app.route("/api/debug", methods=["GET"])
def debug_info():
    """Endpoint de debug - informations non sensibles uniquement."""
    if FLASK_ENV == "production":
        logger.warning("Tentative d'accès au debug en production depuis %s", request.remote_addr)
        return jsonify({"error": "Endpoint désactivé en production"}), 403

    # Même en dev, ne jamais exposer de secrets
    return jsonify({
        "app_version": "2.0.0",
        "environment": FLASK_ENV,
        "database_configured": bool(os.getenv("DATABASE_PATH")),
        "python_version": os.sys.version,
    }), 200


# --- Endpoints fonctionnels ---

@app.route("/api/health", methods=["GET"])
def health_check():
    """Vérification de l'état de l'application."""
    return jsonify({"status": "healthy", "version": "2.0.0"}), 200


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
        logger.info("Utilisateur créé: %s", data["username"])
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
    logger.info("Transaction: user_id=%s, amount=%s", data["user_id"], data["amount"])
    return jsonify({"message": "Transaction enregistrée"}), 201


if __name__ == "__main__":
    init_db()
    # SÉCURISÉ : debug=False en production
    app.run(host="0.0.0.0", port=5000, debug=(FLASK_ENV != "production"))
