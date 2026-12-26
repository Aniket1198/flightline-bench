"""A revision survives cancellation. The receipt table records responses by retry token."""
import sqlite3


def connect():
    db = sqlite3.connect("hangar.sqlite", isolation_level=None, timeout=3)
    db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS slots(
            asset TEXT PRIMARY KEY, revision INTEGER NOT NULL,
            bay TEXT, start INTEGER, stop INTEGER
        );
        CREATE INDEX IF NOT EXISTS bay_time ON slots(bay, start);
        CREATE TABLE IF NOT EXISTS receipts(
            token TEXT PRIMARY KEY, message TEXT NOT NULL, answer TEXT NOT NULL
        );
    """)
    return db


def write(db, op):
    asset, expected, bay, start, stop = op
    prior = db.execute("SELECT revision FROM slots WHERE asset = ?", (asset,)).fetchone()
    current = prior[0] if prior else 0
    if current != expected:
        return "version"
    if bay is not None:
        conflict = db.execute("""
            SELECT 1 FROM slots
            WHERE bay = ? AND asset <> ? AND start < ? AND stop >= ? LIMIT 1
        """, (bay, asset, stop, start)).fetchone()
        if conflict:
            return "busy"
    db.execute("""
        INSERT INTO slots VALUES(?,?,?,?,?)
        ON CONFLICT(asset) DO UPDATE SET revision=excluded.revision,
            bay=excluded.bay, start=excluded.start, stop=excluded.stop
    """, (asset, current + 1, bay, start, stop))
    return None


def snapshot(db):
    return list(db.execute("SELECT asset, revision, bay, start, stop FROM slots ORDER BY asset"))
