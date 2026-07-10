# database.py
# SQLite konuşma geçmişi yönetimi

import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "ai_writer_history.db"

def init_db():
    """Veritabanını ve tabloları oluştur."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            mode        TEXT    NOT NULL DEFAULT 'writing',
            language    TEXT    NOT NULL DEFAULT 'tr',
            messages    TEXT    NOT NULL DEFAULT '[]',
            created_at  TEXT    DEFAULT (datetime('now','localtime')),
            updated_at  TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)
    conn.commit()
    conn.close()

def save_conversation(title: str, mode: str, language: str, messages: list, conv_id: int = None) -> int:
    """Konuşmayı kaydet veya güncelle. Kayıt ID'sini döndür."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    messages_json = json.dumps(messages, ensure_ascii=False)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if conv_id:
        cursor.execute(
            "UPDATE conversations SET title=?, mode=?, language=?, messages=?, updated_at=? WHERE id=?",
            (title, mode, language, messages_json, now, conv_id)
        )
        result_id = conv_id
    else:
        cursor.execute(
            "INSERT INTO conversations (title, mode, language, messages, created_at, updated_at) VALUES (?,?,?,?,?,?)",
            (title, mode, language, messages_json, now, now)
        )
        result_id = cursor.lastrowid

    conn.commit()
    conn.close()
    return result_id

def get_all_conversations() -> list:
    """Tüm konuşmaları listele (en yeni önce)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, mode, language, created_at, updated_at
        FROM conversations
        ORDER BY updated_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id":         r[0],
            "title":      r[1],
            "mode":       r[2],
            "language":   r[3],
            "created_at": r[4],
            "updated_at": r[5],
        }
        for r in rows
    ]

def get_conversation(conv_id: int) -> dict | None:
    """Belirli bir konuşmayı getir."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, mode, language, messages, created_at, updated_at FROM conversations WHERE id=?", (conv_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id":         row[0],
        "title":      row[1],
        "mode":       row[2],
        "language":   row[3],
        "messages":   json.loads(row[4]),
        "created_at": row[5],
        "updated_at": row[6],
    }

def delete_conversation(conv_id: int):
    """Bir konuşmayı sil."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversations WHERE id=?", (conv_id,))
    conn.commit()
    conn.close()

def delete_all_conversations():
    """Tüm konuşmaları sil."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversations")
    conn.commit()
    conn.close()
