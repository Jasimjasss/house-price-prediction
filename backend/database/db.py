import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "predictions.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT, area_type TEXT, total_sqft REAL,
            bhk INTEGER, bath REAL, balcony REAL,
            predicted_price_lakh REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")


def save_prediction(data, price):
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO predictions (location, area_type, total_sqft, bhk, bath, balcony, predicted_price_lakh) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (data["location"], data["area_type"], data["total_sqft"], data["bhk"], data["bath"], data["balcony"], price),
        )
        return cursor.lastrowid


def list_history(search="", location="", sort="newest"):
    query = "SELECT * FROM predictions WHERE location LIKE ?"
    params = [f"%{search}%"]
    if location:
        query += " AND location = ?"
        params.append(location)
    query += {
        "price_high": " ORDER BY predicted_price_lakh DESC",
        "price_low": " ORDER BY predicted_price_lakh ASC",
    }.get(sort, " ORDER BY id DESC")
    with connect() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]
