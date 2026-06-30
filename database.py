import sqlite3
import os

DB_PATH = "bot_database.sqlite"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS processed_content (
            id TEXT PRIMARY KEY,
            title TEXT,
            source TEXT,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Proactively add new columns if they do not exist (migration-safe)
    try:
        cursor.execute("ALTER TABLE processed_content ADD COLUMN topic TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute("ALTER TABLE processed_content ADD COLUMN format TEXT")
    except sqlite3.OperationalError:
        pass
        
    conn.commit()
    conn.close()

def is_processed(content_id: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM processed_content WHERE id = ?', (content_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def mark_as_processed(content_id: str, title: str, source: str, topic: str = None, format: str = None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        'INSERT OR REPLACE INTO processed_content (id, title, source, topic, format) VALUES (?, ?, ?, ?, ?)',
        (content_id, title, source, topic, format)
    )
    conn.commit()
    conn.close()

def get_last_post_time():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT processed_at FROM processed_content ORDER BY processed_at DESC LIMIT 1')
    result = cursor.fetchone()
    conn.close()
    if result:
        return result[0]
    return None

def get_recent_topics(limit=5):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT topic FROM processed_content WHERE topic IS NOT NULL ORDER BY processed_at DESC LIMIT ?', (limit,))
    results = cursor.fetchall()
    conn.close()
    return [r[0] for r in results]
