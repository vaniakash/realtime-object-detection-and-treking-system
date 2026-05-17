import sqlite3
import datetime
import threading
import os

DB_PATH = 'stats.db'
lock = threading.Lock()

def init_db():
    with lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event_type TEXT,
                track_id INTEGER,
                class_name TEXT
            )
        ''')
        # Named person registry
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                track_id INTEGER,
                first_seen TEXT,
                last_seen TEXT,
                visit_count INTEGER DEFAULT 1,
                alert_sent INTEGER DEFAULT 0,
                notes TEXT
            )
        ''')
        conn.commit()
        conn.close()


def assign_name(track_id: int, name: str) -> dict:
    """Assign or update a name for a given track_id."""
    now = datetime.datetime.now().isoformat()
    with lock:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT id, visit_count FROM persons WHERE name = ?', (name,))
        row = c.fetchone()
        if row:
            c.execute(
                'UPDATE persons SET track_id=?, last_seen=?, visit_count=visit_count+1 WHERE name=?',
                (track_id, now, name)
            )
            visit_count = row[1] + 1
        else:
            c.execute(
                'INSERT INTO persons (name, track_id, first_seen, last_seen) VALUES (?,?,?,?)',
                (name, track_id, now, now)
            )
            visit_count = 1
        conn.commit()
        conn.close()
    return {'name': name, 'track_id': track_id, 'visit_count': visit_count}


def get_name_for_track(track_id: int) -> str | None:
    """Return the assigned name for a track_id, or None."""
    with lock:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT name FROM persons WHERE track_id = ?', (track_id,))
        row = c.fetchone()
        conn.close()
    return row[0] if row else None


def get_all_persons() -> list:
    """Return all persons sorted by visit count descending."""
    with lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM persons ORDER BY visit_count DESC')
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
    return rows


def mark_alert_sent(name: str):
    """Mark that a repeat-visit alert has been sent for this person."""
    with lock:
        conn = sqlite3.connect(DB_PATH)
        conn.execute('UPDATE persons SET alert_sent=1 WHERE name=?', (name,))
        conn.commit()
        conn.close()


def get_person_visit_count(track_id: int) -> tuple[str | None, int]:
    """Return (name, visit_count) for a track_id, or (None, 0)."""
    with lock:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT name, visit_count, alert_sent FROM persons WHERE track_id=?', (track_id,))
        row = c.fetchone()
        conn.close()
    if row:
        return row[0], row[1], bool(row[2])
    return None, 0, False

def log_event(event_type, track_id, class_name):
    # event_type can be "ENTRY", "EXIT", or "DETECT"
    now = datetime.datetime.now().isoformat()
    with lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO events (timestamp, event_type, track_id, class_name)
            VALUES (?, ?, ?, ?)
        ''', (now, event_type, track_id, class_name))
        conn.commit()
        conn.close()

def get_recent_history(minutes=60):
    # Returns counts of ENTRY and EXIT per minute for the last X minutes
    time_threshold = (datetime.datetime.now() - datetime.timedelta(minutes=minutes)).isoformat()
    
    with lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # We group by the minute string: "YYYY-MM-DDTHH:MM" (first 16 chars)
        cursor.execute('''
            SELECT substr(timestamp, 1, 16) as minute, event_type, COUNT(*) as count
            FROM events
            WHERE timestamp >= ? AND event_type IN ('ENTRY', 'EXIT')
            GROUP BY minute, event_type
            ORDER BY minute ASC
        ''', (time_threshold,))
        
        rows = cursor.fetchall()
        conn.close()
        
    # Format data for Chart.js
    labels = []
    entries = []
    exits = []
    
    # Simple mapping
    data_map = {}
    for r in rows:
        m = r['minute']
        if m not in data_map:
            data_map[m] = {"ENTRY": 0, "EXIT": 0}
        data_map[m][r['event_type']] = r['count']
        
    for m in sorted(data_map.keys()):
        labels.append(m[-5:]) # Just show HH:MM
        entries.append(data_map[m]["ENTRY"])
        exits.append(data_map[m]["EXIT"])
        
    return {
        "labels": labels,
        "entries": entries,
        "exits": exits
    }

# Initialize on load
init_db()
