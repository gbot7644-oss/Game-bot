import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "isamee.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        balance INTEGER DEFAULT 250,
        bank INTEGER DEFAULT 0,
        xp INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1,
        hp INTEGER DEFAULT 100,
        max_hp INTEGER DEFAULT 100,
        inventory TEXT DEFAULT '{}',
        equipped_weapon TEXT,
        equipped_armor TEXT,
        last_daily TEXT,
        last_hunt TEXT,
        last_work TEXT,
        last_rob TEXT,
        last_fish TEXT,
        last_cardpack TEXT,
        jail_until TEXT,
        quiz_points INTEGER DEFAULT 0,
        card_rating INTEGER DEFAULT 1000
    )
    """)
    conn.commit()

    # Lightweight migration for databases created before these columns existed.
    existing_cols = {row["name"] for row in c.execute("PRAGMA table_info(users)")}
    new_cols = {
        "last_fish": "TEXT",
        "last_cardpack": "TEXT",
        "quiz_points": "INTEGER DEFAULT 0",
        "card_rating": "INTEGER DEFAULT 1000",
    }
    for col, col_type in new_cols.items():
        if col not in existing_cols:
            c.execute(f"ALTER TABLE users ADD COLUMN {col} {col_type}")
    conn.commit()
    conn.close()


def _row_to_dict(row):
    d = dict(row)
    try:
        d["inventory"] = json.loads(d.get("inventory") or "{}")
    except (TypeError, json.JSONDecodeError):
        d["inventory"] = {}
    return d


def get_user(user_id: int) -> dict:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if row is None:
        c.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        c.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
        row = c.fetchone()
    conn.close()
    return _row_to_dict(row)


def update_user(user_id: int, **kwargs):
    get_user(user_id)  # ensure the row exists
    if "inventory" in kwargs and isinstance(kwargs["inventory"], dict):
        kwargs["inventory"] = json.dumps(kwargs["inventory"])

    conn = get_connection()
    c = conn.cursor()
    keys = ", ".join(f"{k}=?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    c.execute(f"UPDATE users SET {keys} WHERE user_id=?", values)
    conn.commit()
    conn.close()


def add_item(user_id: int, item_key: str, qty: int = 1):
    user = get_user(user_id)
    inv = user["inventory"]
    inv[item_key] = inv.get(item_key, 0) + qty
    update_user(user_id, inventory=inv)
    return inv


def remove_item(user_id: int, item_key: str, qty: int = 1) -> bool:
    user = get_user(user_id)
    inv = user["inventory"]
    if inv.get(item_key, 0) < qty:
        return False
    inv[item_key] -= qty
    if inv[item_key] <= 0:
        del inv[item_key]
    update_user(user_id, inventory=inv)
    return True


def get_leaderboard(limit: int = 10):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT user_id, balance, bank, level FROM users "
        "ORDER BY (balance + bank) DESC LIMIT ?",
        (limit,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_quiz_leaderboard(limit: int = 10):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT user_id, quiz_points FROM users "
        "WHERE quiz_points > 0 ORDER BY quiz_points DESC LIMIT ?",
        (limit,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_card_leaderboard(limit: int = 10):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT user_id, card_rating FROM users "
        "ORDER BY card_rating DESC LIMIT ?",
        (limit,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows
