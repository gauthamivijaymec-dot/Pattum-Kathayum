"""Study rooms: a tiny shared database (SQLite) so classmates can learn together."""
import random
import sqlite3
import string
import time
from pathlib import Path

DB = Path(__file__).with_name("rooms.db")


def _conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, created REAL);
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, name TEXT,
            kind TEXT, text TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, name TEXT,
            topic TEXT, score INTEGER, total INTEGER, ts REAL);
        """
    )
    return conn


def create_room() -> str:
    code = "".join(random.choices(string.digits, k=4))
    with _conn() as c:
        while c.execute("SELECT 1 FROM rooms WHERE code=?", (code,)).fetchone():
            code = "".join(random.choices(string.digits, k=4))
        c.execute("INSERT INTO rooms VALUES (?, ?)", (code, time.time()))
    return code


def room_exists(code: str) -> bool:
    with _conn() as c:
        return c.execute("SELECT 1 FROM rooms WHERE code=?", (code,)).fetchone() is not None


def add_post(code: str, name: str, kind: str, text: str):
    with _conn() as c:
        c.execute(
            "INSERT INTO posts (code, name, kind, text, ts) VALUES (?,?,?,?,?)",
            (code, name, kind, text, time.time()),
        )


def get_posts(code: str, limit: int = 30):
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM posts WHERE code=? ORDER BY id DESC LIMIT ?", (code, limit)
        ).fetchall()
    return list(reversed(rows))


def add_score(code: str, name: str, topic: str, score: int, total: int):
    with _conn() as c:
        c.execute(
            "INSERT INTO scores (code, name, topic, score, total, ts) VALUES (?,?,?,?,?,?)",
            (code, name, topic, score, total, time.time()),
        )


def leaderboard(code: str):
    with _conn() as c:
        rows = c.execute(
            "SELECT name, topic, MAX(score) AS score, total FROM scores "
            "WHERE code=? GROUP BY name, topic ORDER BY score DESC",
            (code,),
        ).fetchall()
    return rows
