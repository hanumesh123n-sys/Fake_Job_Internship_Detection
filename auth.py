import streamlit as st
import sqlite3
import hashlib
import secrets

DB_NAME = "users.db"


# =====================================
# CREATE DATABASE
# =====================================

def init_db():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT,
            source TEXT,
            prediction TEXT,
            score REAL,
            risk TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# =====================================
# PASSWORD HASHING
# =====================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()


# =====================================
# USER REGISTRATION
# =====================================

def register_user(username, password):

    username = username.strip()

    if not username or not password:
        return False, "Please enter username and password."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt = secrets.token_hex(16)

    password_hash = hash_password(password, salt)

    try:

        conn = sqlite3.connect(DB_NAME)

        conn.execute(
            """
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (?, ?, ?, 'user')
            """,
            (username, password_hash, salt)
        )

        conn.commit()
        conn.close()

        return True, "Registration successful! Please log in."

    except sqlite3.IntegrityError:

        return False, "Username already exists."


# =====================================
# USER LOGIN VERIFICATION
# =====================================

def verify_user(username, password):

    conn = sqlite3.connect(DB_NAME)

    result = conn.execute(
        """
        SELECT id, username, password_hash, salt, role
        FROM users
        WHERE username = ?
        """,
        (username.strip(),)
    ).fetchone()

    conn.close()

    if result is None:
        return None

    user_id, saved_username, saved_hash, salt, role = result

    entered_hash = hash_password(password, salt)

    if secrets.compare_digest(entered_hash, saved_hash):

        return {
            "id": user_id,
            "username": saved_username,
            "role": role
        }

    return None


# =====================================
# ADMIN LOGIN VERIFICATION
# =====================================

def verify_admin(username, password):

    try:

        admin_username = st.secrets["ADMIN_USERNAME"]
        admin_password = st.secrets["ADMIN_PASSWORD"]

    except Exception:

        return None

    if (
        secrets.compare_digest(username, admin_username)
        and secrets.compare_digest(password, admin_password)
    ):

        return {
            "id": 0,
            "username": admin_username,
            "role": "admin"
        }

    return None
# =====================================
# SAVE USER PREDICTION
# =====================================

def save_prediction(user_id, date, source, prediction, score, risk):

    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        INSERT INTO predictions
        (user_id, date, source, prediction, score, risk)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, date, source, prediction, score, risk)
    )

    conn.commit()
    conn.close()


# =====================================
# GET INDIVIDUAL USER HISTORY
# =====================================

def get_user_history(user_id):

    conn = sqlite3.connect(DB_NAME)

    history = conn.execute(
        """
        SELECT date, source, prediction, score, risk
        FROM predictions
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    ).fetchall()

    conn.close()

    return history
# =====================================
# GET ALL PREDICTIONS FOR ADMIN
# =====================================

def get_all_history():

    conn = sqlite3.connect(DB_NAME)

    history = conn.execute("""
        SELECT
            predictions.date,
            users.username,
            predictions.source,
            predictions.prediction,
            predictions.score,
            predictions.risk
        FROM predictions
        LEFT JOIN users
        ON predictions.user_id = users.id
        ORDER BY predictions.id DESC
    """).fetchall()

    conn.close()

    return history
def get_all_users():
    conn = sqlite3.connect(DB_NAME)

    users = conn.execute("""
        SELECT
            users.id,
            users.username,
            users.role,
            COUNT(predictions.id) AS total_predictions
        FROM users
        LEFT JOIN predictions
            ON users.id = predictions.user_id
        GROUP BY users.id, users.username, users.role
        ORDER BY users.id DESC
    """).fetchall()

    conn.close()
    return users