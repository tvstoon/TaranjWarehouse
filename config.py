from pathlib import Path
import os
import sys

APP_NAME = "TaranjWarehouse"
APP_TITLE = "انبارداری ترنج"
APP_VERSION = "2.0.0"
CREATOR = "Samiyar Sirousian"
CONTACT = "09928995491"


def data_directory() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("PROGRAMDATA", Path.home() / "AppData" / "Roaming"))
        return base / APP_NAME
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / APP_NAME


DATA_DIR = data_directory()
DB_PATH = DATA_DIR / "warehouse.db"
BACKUP_DIR = DATA_DIR / "backups"
EXPORT_DIR = DATA_DIR / "exports"
