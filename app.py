import os
import sqlite3
from datetime import datetime, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DATABASE_PATH", "felial.db")
ROOM_KEY = os.environ.get("FELIAL_ROOM_KEY", "CHANGE_THIS_ROOM_KEY")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def authorized():
    supplied = request.headers.get("X-Room-Key", "")
    return supplied and supplied == ROOM_KEY

@app.get("/")
def health():
    return jsonify({"app": "Felial", "status": "online"})

@app.get("/messages")
def get_messages():
    if not authorized():
        return jsonify({"error": "Неверный код комнаты"}), 401
    try:
        after_id = max(0, int(request.args.get("after", "0")))
    except ValueError:
        after_id = 0
    with db() as conn:
        rows = conn.execute(
            "SELECT id, nickname, body, created_at FROM messages WHERE id > ? ORDER BY id ASC LIMIT 100",
            (after_id,)
        ).fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/messages")
def send_message():
    if not authorized():
        return jsonify({"error": "Неверный код комнаты"}), 401
    data = request.get_json(silent=True) or {}
    nickname = str(data.get("nickname", "")).strip()[:24]
    body = str(data.get("body", "")).strip()[:1000]
    if not nickname or not body:
        return jsonify({"error": "Укажи имя и сообщение"}), 400
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO messages (nickname, body, created_at) VALUES (?, ?, ?)",
            (nickname, body, created_at)
        )
        message_id = cur.lastrowid
    return jsonify({
        "id": message_id, "nickname": nickname,
        "body": body, "created_at": created_at
    }), 201

@app.get("/health")
def health_check():
    return jsonify({"ok": True})

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
