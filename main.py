from __future__ import annotations

import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt

from database import Database
from services.auth import AuthService
from services.backup import BackupService
from ui.login import LoginDialog
from ui.main_window import MainWindow


def main() -> int:
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_DontUseNativeDialogs, False)
    app = QApplication(sys.argv)
    app.setApplicationName("Taranj Warehouse")
    app.setOrganizationName("Taranj")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    try:
        db = Database()
        db.initialize()
        auth = AuthService(db)
        backup = BackupService(db)
        backup.create_if_due()

        while True:
            login = LoginDialog(auth)
            if login.exec() != LoginDialog.DialogCode.Accepted:
                return 0
            window = MainWindow(db, auth, backup, login.user)
            window.show()
            app.exec()
            if not window.relogin:
                return 0
    except Exception as exc:
        QMessageBox.critical(None, "خطای راه‌اندازی", f"اجرای برنامه ناموفق بود:\n{exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
