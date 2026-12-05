from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from config import BACKUP_DIR
from services.dates import now_db


class BackupService:
    def __init__(self, db):
        self.db = db
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    def create(self, kind: str = "manual") -> Path:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = BACKUP_DIR / f"warehouse_{stamp}.db"
        source = self.db.connect()
        destination = sqlite3.connect(target)
        try:
            source.backup(destination)
            result = destination.execute("PRAGMA integrity_check").fetchone()[0]
            if result != "ok":
                raise RuntimeError(f"بررسی سلامت نسخه پشتیبان ناموفق بود: {result}")
        finally:
            destination.close()
            source.close()
        self.db.execute(
            "INSERT INTO backups(path,kind,status,message,created_at) VALUES(?,?,?,?,?)",
            (str(target), kind, "success", "Backup verified", now_db())
        )
        return target

    def create_if_due(self) -> Path | None:
        row = self.db.one("SELECT v FROM settings WHERE k='last_auto_backup'")
        last = row["v"] if row else ""
        try:
            due = not last or datetime.fromisoformat(last) < datetime.now() - timedelta(days=1)
        except ValueError:
            due = True
        if not due:
            return None
        path = self.create("automatic")
        self.db.execute(
            "INSERT INTO settings(k,v) VALUES('last_auto_backup',?) "
            "ON CONFLICT(k) DO UPDATE SET v=excluded.v",
            (datetime.now().isoformat(timespec="seconds"),)
        )
        return path

    def restore(self, source_path: str) -> None:
        source_path = Path(source_path)
        if not source_path.is_file():
            raise FileNotFoundError("فایل پشتیبان پیدا نشد.")
        with sqlite3.connect(source_path) as check:
            if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError("فایل پشتیبان سالم نیست.")
        self.create("pre-restore")
        # Replace via SQLite backup API; no raw copy while the database is open.
        src = sqlite3.connect(source_path)
        dst = self.db.connect()
        try:
            src.backup(dst)
        finally:
            dst.close()
            src.close()
