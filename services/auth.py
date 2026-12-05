from __future__ import annotations

import base64
import hashlib
import hmac
import os
import bcrypt
from dataclasses import dataclass

from services.dates import now_db

ROLES = {
    "admin": "مدیر کل",
    "manager": "مسئول انبار",
    "operator": "اپراتور",
    "viewer": "مشاهده‌گر",
}


@dataclass(frozen=True)
class User:
    id: int
    username: str
    full_name: str
    role: str

    @property
    def role_name(self) -> str:
        return ROLES.get(self.role, self.role)

    def can(self, permission: str) -> bool:
        rules = {
            "manage_users": {"admin"},
            "settings": {"admin"},
            "edit_items": {"admin", "manager"},
            "adjust_stock": {"admin", "manager"},
            "move_stock": {"admin", "manager", "operator"},
            "view": {"admin", "manager", "operator", "viewer"},
        }
        return self.role in rules.get(permission, set())


class AuthService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def _hash(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("ascii")

    @staticmethod
    def _verify(password: str, stored: str, salt: str) -> tuple[bool, bool]:
        if stored.startswith("$2"):
            try:
                return bcrypt.checkpw(password.encode("utf-8"), stored.encode("ascii")), False
            except ValueError:
                return False, False
        # Backward compatibility with the legacy .NET PBKDF2-SHA256 implementation.
        try:
            expected = base64.b64decode(stored)
            raw_salt = base64.b64decode(salt)
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), raw_salt, 120000, 32)
            return hmac.compare_digest(actual, expected), True
        except Exception:
            return False, True

    def has_users(self) -> bool:
        return bool(self.db.one("SELECT 1 FROM users LIMIT 1"))

    def create_initial_admin(self, username: str, full_name: str, password: str) -> None:
        if len(password) < 10:
            raise ValueError("رمز عبور باید حداقل ۱۰ نویسه باشد.")
        if self.has_users():
            raise ValueError("حساب مدیر قبلاً ایجاد شده است.")
        self.db.execute(
            "INSERT INTO users(username,full_name,pass_hash,salt,role,active,created_at) VALUES(?,?,?,?,?,?,?)",
            (username.strip(), full_name.strip(), self._hash(password), "", "admin", 1, now_db())
        )
        self.db.audit(None, "initial-admin", f"مدیر اولیه: {username}")

    def login(self, username: str, password: str) -> User | None:
        row = self.db.one(
            "SELECT id,username,full_name,pass_hash,salt,role FROM users WHERE username=? COLLATE NOCASE AND active=1",
            (username.strip(),)
        )
        if not row:
            return None
        valid, legacy = self._verify(password, row["pass_hash"], row["salt"] or "")
        if not valid:
            return None
        if legacy:
            self.db.execute("UPDATE users SET pass_hash=?,salt='' WHERE id=?",
                            (self._hash(password), row["id"]))
        user = User(row["id"], row["username"], row["full_name"], row["role"])
        self.db.audit(user.id, "login", "ورود موفق")
        return user

    def create_user(self, username: str, full_name: str, password: str, role: str) -> None:
        if role not in ROLES:
            raise ValueError("نقش کاربری معتبر نیست.")
        if len(password) < 10:
            raise ValueError("رمز عبور باید حداقل ۱۰ نویسه باشد.")
        self.db.execute(
            "INSERT INTO users(username,full_name,pass_hash,salt,role,active,created_at) VALUES(?,?,?,?,?,?,?)",
            (username.strip(), full_name.strip(), self._hash(password), "", role, 1, now_db())
        )

    def change_password(self, user_id: int, password: str) -> None:
        if len(password) < 10:
            raise ValueError("رمز عبور باید حداقل ۱۰ نویسه باشد.")
        self.db.execute("UPDATE users SET pass_hash=?,salt='' WHERE id=?",
                        (self._hash(password), user_id))
