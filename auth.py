import sqlite3
import bcrypt

DB_NAME = "users.db"

def get_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        password BLOB,
        abonnement_actif INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()

def create_user(email, password):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO users (email, password) VALUES (?, ?)",
        (email, hashed)
    )
    conn.commit()
    conn.close()

def check_user(email, password):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, password, abonnement_actif FROM users WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()

    if row and bcrypt.checkpw(password.encode(), row[1]):
        return {"id": row[0], "abonnement": bool(row[2])}
    return None

def set_abonnement(user_id, actif: bool):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE users SET abonnement_actif=? WHERE id=?",
        (1 if actif else 0, user_id)
    )
    conn.commit()
    conn.close()
