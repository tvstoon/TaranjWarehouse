from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Any

from config import DATA_DIR, DB_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    full_name TEXT NOT NULL,
    pass_hash TEXT NOT NULL,
    salt TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL CHECK(role IN ('admin','manager','operator','viewer')),
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS brands(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE
);
CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE
);
CREATE TABLE IF NOT EXISTS items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sku TEXT UNIQUE,
    barcode TEXT NOT NULL UNIQUE,
    category_id INTEGER REFERENCES categories(id),
    brand_id INTEGER REFERENCES brands(id),
    model TEXT,
    specs TEXT,
    qty INTEGER NOT NULL DEFAULT 0 CHECK(qty >= 0),
    min_stock INTEGER NOT NULL DEFAULT 1 CHECK(min_stock >= 0),
    buy_price INTEGER,
    sell_price INTEGER,
    location TEXT,
    notes TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('IN','OUT','ADJ')),
    item_id INTEGER NOT NULL REFERENCES items(id),
    qty INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    person TEXT, org TEXT, phone TEXT, doc_no TEXT, notes TEXT,
    user_id INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL,
    corrects_id INTEGER REFERENCES transactions(id)
);
CREATE TABLE IF NOT EXISTS audit_log(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS backups(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT, kind TEXT, status TEXT, message TEXT, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_tx_item ON transactions(item_id);
CREATE INDEX IF NOT EXISTS ix_tx_date ON transactions(created_at);
CREATE INDEX IF NOT EXISTS ix_items_brand ON items(brand_id);
CREATE INDEX IF NOT EXISTS ix_items_category ON items(category_id);
CREATE INDEX IF NOT EXISTS ix_items_low_stock ON items(qty, min_stock);
CREATE TRIGGER IF NOT EXISTS trg_tx_nodelete BEFORE DELETE ON transactions
BEGIN SELECT RAISE(ABORT,'حذف تراکنش مجاز نیست'); END;
CREATE TRIGGER IF NOT EXISTS trg_tx_noupdate BEFORE UPDATE ON transactions
BEGIN SELECT RAISE(ABORT,'ویرایش تراکنش مجاز نیست؛ اصلاحیه ثبت کنید'); END;
CREATE TRIGGER IF NOT EXISTS trg_audit_nodelete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT,'حذف لاگ مجاز نیست'); END;
CREATE TRIGGER IF NOT EXISTS trg_audit_noupdate BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT,'ویرایش لاگ مجاز نیست'); END;
"""


class Database:
    """SQLite access layer. Each operation gets its own connection; writes are serialized."""

    def __init__(self, path: Path | str = DB_PATH):
        self.path = Path(path)
        self._write_lock = threading.RLock()

    def connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=15000")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    @contextmanager
    def connection(self, write: bool = False) -> Iterator[sqlite3.Connection]:
        lock = self._write_lock if write else _NullLock()
        with lock:
            conn = self.connect()
            try:
                if write:
                    conn.execute("BEGIN IMMEDIATE")
                yield conn
                if write:
                    conn.commit()
            except Exception:
                if write:
                    conn.rollback()
                raise
            finally:
                conn.close()

    def initialize(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with self.connection(write=True) as conn:
            conn.executescript(SCHEMA)
            # executescript may end a transaction; schema creation is idempotent.
            conn.execute("INSERT OR IGNORE INTO settings(k,v) VALUES('schema_version','2')")
            conn.execute("INSERT OR IGNORE INTO settings(k,v) VALUES('theme','light')")
            conn.execute("INSERT OR IGNORE INTO settings(k,v) VALUES('company_name','شرکت فناوری ترنج')")
            if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
                conn.executemany("INSERT OR IGNORE INTO categories(name) VALUES(?)", [
                    ("هارد SSD",), ("هارد HDD",), ("رم",), ("پردازنده",),
                    ("مادربرد",), ("کارت گرافیک",), ("کارت شبکه",), ("کیس",),
                    ("منبع تغذیه",), ("کابل و تبدیل",)
                ])
            if conn.execute("SELECT COUNT(*) FROM brands").fetchone()[0] == 0:
                conn.executemany("INSERT OR IGNORE INTO brands(name) VALUES(?)", [
                    (x,) for x in ("Samsung", "Western Digital", "Kingston", "Crucial",
                                   "Seagate", "ASUS", "MSI", "Gigabyte", "Intel", "AMD")
                ])

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        with self.connection(write=True) as conn:
            cur = conn.execute(sql, params)
            return cur.lastrowid if cur.lastrowid is not None else cur.rowcount

    def query(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        with self.connection() as conn:
            return conn.execute(sql, params).fetchall()

    def one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def audit(self, user_id: int | None, action: str, details: str = "") -> None:
        from services.dates import now_db
        self.execute(
            "INSERT INTO audit_log(user_id,action,details,created_at) VALUES(?,?,?,?)",
            (user_id, action, details, now_db())
        )


class _NullLock:
    def __enter__(self): return self
    def __exit__(self, *_): return False
