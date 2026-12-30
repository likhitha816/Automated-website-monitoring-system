from pathlib import Path
import sqlite3
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "monitoring.db"

def get_connection():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS monitoring_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website_url TEXT NOT NULL,
                status TEXT NOT NULL,
                response_time REAL,
                content_changed INTEGER DEFAULT 0,
                checked_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website_url TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                is_read INTEGER DEFAULT 0
            )
        """)
                # Store website content hashes
        conn.execute("""
            CREATE TABLE IF NOT EXISTS content_hashes (
                website_url TEXT PRIMARY KEY,
                content_hash TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_history_url_time ON monitoring_history(website_url, checked_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_alerts_created ON alerts(created_at)")

def save_monitoring_result(website_url, status, response_time=None, content_changed=False, checked_at=None):
    checked_at = checked_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO monitoring_history
            (website_url, status, response_time, content_changed, checked_at)
            VALUES (?, ?, ?, ?, ?)
        """, (website_url, status.upper(), response_time, int(bool(content_changed)), checked_at))
        return cur.lastrowid

def get_history(limit=100, website_url=None):
    with get_connection() as conn:
        if website_url:
            rows = conn.execute("""
                SELECT * FROM monitoring_history WHERE website_url=?
                ORDER BY checked_at DESC LIMIT ?
            """, (website_url, limit)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM monitoring_history ORDER BY checked_at DESC LIMIT ?
            """, (limit,)).fetchall()
        return [dict(row) for row in rows]

def get_latest_per_website():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT h.* FROM monitoring_history h
            INNER JOIN (
                SELECT website_url, MAX(id) AS latest_id
                FROM monitoring_history GROUP BY website_url
            ) latest ON h.id = latest.latest_id
            ORDER BY h.website_url
        """).fetchall()
        return [dict(row) for row in rows]

def add_alert(website_url, alert_type, message):
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO alerts (website_url, alert_type, message, created_at)
            VALUES (?, ?, ?, ?)
        """, (website_url, alert_type, message, created_at))
        return cur.lastrowid

def get_alerts(limit=100, unread_only=False):
    with get_connection() as conn:
        query = "SELECT * FROM alerts"
        params = []
        if unread_only:
            query += " WHERE is_read=0"
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        return [dict(row) for row in conn.execute(query, params).fetchall()]

def mark_alert_read(alert_id):
    with get_connection() as conn:
        cur = conn.execute("UPDATE alerts SET is_read=1 WHERE id=?", (alert_id,))
        return cur.rowcount > 0

def get_previous_result(website_url):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT * FROM monitoring_history
            WHERE website_url=? ORDER BY id DESC LIMIT 1
        """, (website_url,)).fetchone()
        return dict(row) if row else None

def get_content_hash(website_url):
    """Retrieve the previously stored content hash."""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT content_hash
            FROM content_hashes
            WHERE website_url = ?
        """, (website_url,)).fetchone()

        return row["content_hash"] if row else None


def save_content_hash(website_url, content_hash):
    """Insert or update a website's content hash."""

    updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO content_hashes
            (website_url, content_hash, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(website_url)
            DO UPDATE SET
                content_hash = excluded.content_hash,
                updated_at = excluded.updated_at
        """, (website_url, content_hash, updated_at))