from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox,
    QFormLayout, QHBoxLayout
)
from PySide6.QtCore import Qt
from ui.widgets import EnterAsTabFilter


class LoginDialog(QDialog):
    def __init__(self, auth):
        super().__init__()
        self.auth = auth
        self.user = None
        self.setWindowTitle("ورود به انبارداری ترنج")
        self.setFixedWidth(410)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 26)
        title = QLabel("انبارداری ترنج")
        title.setObjectName("PageTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("برای ادامه وارد حساب کاربری شوید")
        subtitle.setObjectName("Muted")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        if not auth.has_users():
            layout.addSpacing(12)
            layout.addWidget(QLabel("ساخت مدیر اولیه"))
            self.full_name = QLineEdit()
            self.full_name.setPlaceholderText("نام و نام خانوادگی")
            self.username = QLineEdit()
            self.username.setPlaceholderText("نام کاربری")
            self.password = QLineEdit()
            self.password.setPlaceholderText("رمز عبور حداقل ۱۰ نویسه")
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm = QLineEdit()
            self.confirm.setPlaceholderText("تکرار رمز عبور")
            self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
            for w in (self.full_name, self.username, self.password, self.confirm):
                layout.addWidget(w)
            self.submit = QPushButton("ایجاد مدیر و ادامه")
            self.submit.clicked.connect(self.create_admin)
            layout.addWidget(self.submit)
            self.password.returnPressed.connect(self.confirm.setFocus)
            self.confirm.returnPressed.connect(self.create_admin)
        else:
            self.username = QLineEdit()
            self.username.setPlaceholderText("نام کاربری")
            self.password = QLineEdit()
            self.password.setPlaceholderText("رمز عبور")
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            layout.addSpacing(16)
            layout.addWidget(self.username)
            layout.addWidget(self.password)
            self.submit = QPushButton("ورود")
            self.submit.clicked.connect(self.login)
            layout.addWidget(self.submit)
            self.password.returnPressed.connect(self.login)
            self.username.returnPressed.connect(self.password.setFocus)
        self.setLayout(layout)

    def create_admin(self):
        try:
            if self.password.text() != self.confirm.text():
                raise ValueError("تکرار رمز عبور یکسان نیست.")
            self.auth.create_initial_admin(self.username.text(), self.full_name.text(), self.password.text())
            self.user = self.auth.login(self.username.text(), self.password.text())
            self.accept()
        except Exception as exc:
            QMessageBox.warning(self, "ساخت حساب", str(exc))

    def login(self):
        user = self.auth.login(self.username.text(), self.password.text())
        if not user:
            QMessageBox.warning(self, "ورود ناموفق", "نام کاربری یا رمز عبور اشتباه است.")
            self.password.clear()
            self.password.setFocus()
            return
        self.user = user
        self.accept()
