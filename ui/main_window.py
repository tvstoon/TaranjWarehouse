from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QLabel, QPushButton,
    QStackedWidget, QMessageBox, QFileDialog, QLineEdit, QFormLayout, QComboBox,
    QSpinBox, QDialog, QDialogButtonBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QCheckBox, QInputDialog
)
from config import APP_TITLE, CREATOR, CONTACT
from services.inventory import InventoryService
from services.exchange import ExcelService
from services.reports import export_pdf
from services.dates import jalali, now_db
from services.auth import ROLES
from ui.theme import LIGHT, DARK, stylesheet


class MainWindow(QMainWindow):
    def __init__(self, db, auth, backup, user):
        super().__init__()
        self.db, self.auth, self.backup, self.user = db, auth, backup, user
        self.inventory = InventoryService(db)
        self.excel = ExcelService(db, self.inventory)
        self.relogin = False
        self.theme = DARK if self._setting("theme", "light") == "dark" else LIGHT
        self.setWindowTitle(APP_TITLE)
        self.resize(1420, 880)
        self._build()
        self.setStyleSheet(stylesheet(self.theme))
        self.show_page(0)

    def _setting(self, key, default=""):
        row = self.db.one("SELECT v FROM settings WHERE k=?", (key,))
        return row["v"] if row else default

    def _build(self):
        central = QWidget()
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        sidebar = QFrame()
        sidebar.setFixedWidth(235)
        sidebar.setStyleSheet(f"QFrame{{background:{self.theme['sidebar']};border:0;}}")
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 24, 16, 18)
        brand = QLabel("TARANJ\nWAREHOUSE")
        brand.setStyleSheet("color:white;font-size:17pt;font-weight:800;")
        side.addWidget(brand)
        who = QLabel(f"{self.user.full_name}\n{self.user.role_name}")
        who.setStyleSheet("color:#D7E6EA;padding:12px 4px;")
        side.addWidget(who)
        side.addSpacing(14)
        self.stack = QStackedWidget()
        self.pages = [self._dashboard(), self._items(), self._moves(), self._history(),
                      self._alerts(), self._admin(), self._settings()]
        names = ["نمای کلی", "مدیریت کالاها", "ورود و خروج", "گردش انبار",
                 "هشدار موجودی", "مدیریت کاربران", "تنظیمات"]
        for index, name in enumerate(names):
            if index == 5 and not self.user.can("manage_users"):
                continue
            if index == 6 and not self.user.can("settings"):
                continue
            btn = QPushButton(name)
            btn.setProperty("variant", "secondary")
            btn.setStyleSheet("QPushButton{background:transparent;color:#E6F0F2;text-align:right;padding:12px;border:0;}")
            btn.clicked.connect(lambda checked=False, i=index: self.show_page(i))
            side.addWidget(btn)
        side.addStretch()
        logout = QPushButton("خروج از حساب")
        logout.setStyleSheet("QPushButton{background:#9E4545;color:white;}")
        logout.clicked.connect(self.logout)
        side.addWidget(logout)
        body = QVBoxLayout()
        body.setContentsMargins(24, 20, 24, 20)
        body.addWidget(self.stack)
        outer.addWidget(sidebar)
        body_widget = QWidget()
        body_widget.setLayout(body)
        outer.addWidget(body_widget, 1)
        self.setCentralWidget(central)
        for page in self.pages:
            self.stack.addWidget(page)

    def _page(self, title, subtitle=""):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        heading = QLabel(title)
        heading.setObjectName("PageTitle")
        layout.addWidget(heading)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("Muted")
            layout.addWidget(sub)
        layout.addSpacing(14)
        return page, layout

    def _card(self, parent_layout):
        card = QFrame()
        card.setObjectName("Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        parent_layout.addWidget(card)
        return layout

    def _dashboard(self):
        page, layout = self._page("نمای کلی انبار", "خلاصه وضعیت کالاها و عملیات ثبت‌شده")
        stats = QHBoxLayout()
        for title, sql in [
            ("تعداد کالاهای فعال", "SELECT COUNT(*) FROM items WHERE active=1"),
            ("مجموع موجودی", "SELECT COALESCE(SUM(qty),0) FROM items WHERE active=1"),
            ("کالاهای کم‌موجود", "SELECT COUNT(*) FROM items WHERE active=1 AND qty<=min_stock"),
            ("تراکنش‌ها", "SELECT COUNT(*) FROM transactions"),
        ]:
            card = QFrame(); card.setObjectName("Card")
            box = QVBoxLayout(card)
            label = QLabel(title); label.setObjectName("Muted")
            value = QLabel(str(self.db.one(sql)[0])); value.setStyleSheet("font-size:22pt;font-weight:700;")
            box.addWidget(label); box.addWidget(value); stats.addWidget(card)
        layout.addLayout(stats)
        low = self._card(layout)
        low.addWidget(QLabel("آخرین هشدارهای موجودی"))
        self.low_table = self._table(["کالا", "بارکد", "موجودی", "حداقل"])
        low.addWidget(self.low_table)
        self._fill_table(self.low_table, self.inventory.low_stock(), ["name", "barcode", "qty", "min_stock"])
        return page

    def _items(self):
        page, layout = self._page("مدیریت کالاها", "جستجو، تعریف و ویرایش کالاهای انبار")
        bar = QHBoxLayout()
        self.item_search = QLineEdit(); self.item_search.setPlaceholderText("جستجو بر اساس نام، بارکد، کد کالا یا برند")
        self.item_search.textChanged.connect(self.refresh_items)
        bar.addWidget(self.item_search, 1)
        if self.user.can("edit_items"):
            add = QPushButton("افزودن کالا"); add.clicked.connect(lambda: self.item_dialog())
            bar.addWidget(add)
            imp = QPushButton("ورود Excel"); imp.setProperty("variant", "secondary"); imp.clicked.connect(self.import_excel)
            bar.addWidget(imp)
        exp = QPushButton("خروجی Excel"); exp.setProperty("variant", "secondary"); exp.clicked.connect(self.export_items)
        bar.addWidget(exp)
        layout.addLayout(bar)
        self.items_table = self._table(["شناسه", "نام کالا", "برند", "دسته‌بندی", "بارکد", "کد کالا", "موجودی", "حداقل", "محل"])
        self.items_table.cellDoubleClicked.connect(self.edit_selected_item)
        layout.addWidget(self.items_table, 1)
        self.refresh_items()
        return page

    def _moves(self):
        page, layout = self._page("ثبت ورود و خروج", "ثبت عملیات انبار با کنترل موجودی و شماره سند")
        form = self._card(layout)
        self.move_kind = QComboBox()
        self.move_kind.addItem("ورود کالا", "IN"); self.move_kind.addItem("خروج کالا", "OUT")
        self.move_kind.addItem("اصلاح موجودی", "ADJ")
        self.move_item = QComboBox()
        self.move_qty = QSpinBox(); self.move_qty.setRange(-100000000, 100000000); self.move_qty.setValue(1)
        self.move_person = QLineEdit(); self.move_org = QLineEdit()
        self.move_phone = QLineEdit(); self.move_doc = QLineEdit(); self.move_notes = QLineEdit()
        fields = QFormLayout()
        fields.addRow("نوع عملیات", self.move_kind); fields.addRow("کالا", self.move_item)
        fields.addRow("تعداد (در اصلاح موجودی مقدار منفی مجاز است)", self.move_qty)
        fields.addRow("تحویل‌دهنده / گیرنده", self.move_person); fields.addRow("شرکت / سازمان", self.move_org)
        fields.addRow("تلفن", self.move_phone); fields.addRow("شماره سند", self.move_doc)
        fields.addRow("توضیحات", self.move_notes)
        form.addLayout(fields)
        self._reload_move_items()
        submit = QPushButton("ثبت عملیات"); submit.clicked.connect(self.submit_move)
        form.addWidget(submit)
        recent = self._card(layout); recent.addWidget(QLabel("آخرین تراکنش‌ها"))
        self.moves_table = self._table(["شماره", "نوع", "کالا", "تعداد", "موجودی پس از عملیات", "تاریخ"])
        recent.addWidget(self.moves_table)
        self.refresh_history(self.moves_table)
        return page

    def _history(self):
        page, layout = self._page("گردش انبار", "تاریخچه غیرقابل‌حذف و غیرقابل‌ویرایش تراکنش‌ها")
        bar = QHBoxLayout()
        self.history_search = QLineEdit(); self.history_search.setPlaceholderText("جستجو...")
        self.history_type = QComboBox(); self.history_type.addItem("همه عملیات", "")
        self.history_type.addItem("ورود", "IN"); self.history_type.addItem("خروج", "OUT")
        self.history_type.addItem("اصلاحیه", "ADJ")
        refresh = QPushButton("جستجو"); refresh.clicked.connect(lambda: self.refresh_history(self.history_table))
        exp = QPushButton("خروجی Excel"); exp.setProperty("variant", "secondary"); exp.clicked.connect(self.export_history)
        pdf = QPushButton("گزارش PDF"); pdf.setProperty("variant", "secondary"); pdf.clicked.connect(self.export_history_pdf)
        for w in (self.history_search, self.history_type, refresh, exp, pdf): bar.addWidget(w)
        layout.addLayout(bar)
        self.history_table = self._table(["شماره", "نوع", "کالا", "بارکد", "تعداد", "مانده", "گیرنده", "سند", "کاربر", "تاریخ"])
        layout.addWidget(self.history_table, 1)
        self.refresh_history(self.history_table)
        return page

    def _alerts(self):
        page, layout = self._page("هشدار موجودی", "کالاهایی که موجودی آن‌ها به حداقل تعریف‌شده رسیده است")
        self.alert_table = self._table(["شناسه", "نام کالا", "بارکد", "موجودی", "حداقل"])
        layout.addWidget(self.alert_table)
        self.refresh_alerts()
        return page

    def _admin(self):
        page, layout = self._page("مدیریت کاربران", "ساخت حساب و تعیین سطح دسترسی")
        card = self._card(layout)
        self.users_table = self._table(["شناسه", "نام کاربری", "نام کامل", "نقش", "فعال"])
        card.addWidget(self.users_table)
        form = QFormLayout()
        self.new_username = QLineEdit(); self.new_fullname = QLineEdit()
        self.new_password = QLineEdit(); self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_role = QComboBox()
        for key, value in ROLES.items(): self.new_role.addItem(value, key)
        form.addRow("نام کاربری", self.new_username); form.addRow("نام کامل", self.new_fullname)
        form.addRow("رمز عبور", self.new_password); form.addRow("نقش", self.new_role)
        card.addLayout(form)
        add = QPushButton("ایجاد کاربر"); add.clicked.connect(self.create_user)
        card.addWidget(add)
        self.refresh_users()
        return page

    def _settings(self):
        page, layout = self._page("تنظیمات", "ظاهر برنامه، اطلاعات شرکت و نگهداری داده‌ها")
        card = self._card(layout)
        self.company = QLineEdit(self._setting("company_name", "شرکت فناوری ترنج"))
        self.dark = QCheckBox("فعال‌سازی حالت تاریک")
        self.dark.setChecked(self._setting("theme", "light") == "dark")
        save = QPushButton("ذخیره تنظیمات"); save.clicked.connect(self.save_settings)
        backup = QPushButton("تهیه نسخه پشتیبان"); backup.clicked.connect(self.manual_backup)
        restore = QPushButton("بازیابی نسخه پشتیبان"); restore.setProperty("variant", "secondary"); restore.clicked.connect(self.restore_backup)
        form = QFormLayout(); form.addRow("نام شرکت", self.company); form.addRow("", self.dark)
        card.addLayout(form); card.addWidget(save); card.addWidget(backup); card.addWidget(restore)
        about = self._card(layout)
        about.addWidget(QLabel(f"نسخه {__import__('config').APP_VERSION}\nسازنده: {CREATOR}\nتماس: {CONTACT}"))
        return page

    def _table(self, headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        return table

    def _fill_table(self, table, rows, keys):
        table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, key in enumerate(keys):
                value = row[key] if key in row.keys() else ""
                item = QTableWidgetItem(str(value if value is not None else ""))
                if key == "qty" and "min_stock" in row.keys() and int(row["qty"]) <= int(row["min_stock"]):
                    item.setForeground(Qt.GlobalColor.red)
                table.setItem(r, c, item)

    def refresh_items(self):
        if not hasattr(self, "items_table"): return
        rows = self.inventory.list_items(self.item_search.text())
        keys = ["id", "name", "brand", "category", "barcode", "sku", "qty", "min_stock", "location"]
        self._fill_table(self.items_table, rows, keys)

    def item_dialog(self, item_id=None):
        if not self.user.can("edit_items"): return
        row = self.db.one("SELECT * FROM items WHERE id=?", (item_id,)) if item_id else None
        dialog = QDialog(self); dialog.setWindowTitle("تعریف / ویرایش کالا")
        layout = QVBoxLayout(dialog); form = QFormLayout()
        widgets = {}
        definitions = [("name","نام کالا"),("sku","کد کالا"),("barcode","بارکد"),
                       ("model","مدل"),("specs","مشخصات"),("min_stock","حداقل موجودی"),
                       ("buy_price","قیمت خرید"),("sell_price","قیمت فروش"),
                       ("location","محل نگهداری"),("notes","توضیحات")]
        for key, label in definitions:
            w = QSpinBox() if key in {"min_stock","buy_price","sell_price"} else QLineEdit()
            if isinstance(w, QSpinBox): w.setRange(0, 2_000_000_000)
            if row and row[key] is not None: w.setValue(int(row[key])) if isinstance(w,QSpinBox) else w.setText(str(row[key]))
            if key == "barcode" and not row: w.setText(self.inventory.next_barcode())
            widgets[key] = w; form.addRow(label, w)
        cats = QComboBox(); cats.addItem("بدون دسته‌بندی", None)
        for x in self.db.query("SELECT id,name FROM categories ORDER BY name"): cats.addItem(x["name"], x["id"])
        brands = QComboBox(); brands.addItem("بدون برند", None)
        for x in self.db.query("SELECT id,name FROM brands ORDER BY name"): brands.addItem(x["name"], x["id"])
        if row:
            cats.setCurrentIndex(max(0,cats.findData(row["category_id"])))
            brands.setCurrentIndex(max(0,brands.findData(row["brand_id"])))
        form.addRow("دسته‌بندی", cats); form.addRow("برند", brands); layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept); buttons.rejected.connect(dialog.reject); layout.addWidget(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted: return
        data = {k: (w.value() if isinstance(w,QSpinBox) else w.text()) for k,w in widgets.items()}
        data["category_id"], data["brand_id"] = cats.currentData(), brands.currentData()
        try:
            self.inventory.save_item(data, item_id)
            self.db.audit(self.user.id, "item-save", data["name"])
            self.refresh_items()
        except Exception as exc:
            QMessageBox.warning(self, "ذخیره کالا", str(exc))

    def edit_selected_item(self, row, column):
        item = self.items_table.item(row, 0)
        if item: self.item_dialog(int(item.text()))

    def _reload_move_items(self):
        self.move_item.clear()
        for row in self.inventory.list_items():
            self.move_item.addItem(f"{row['name']} | {row['barcode']} | موجودی: {row['qty']}", row["id"])

    def submit_move(self):
        if not self.user.can("move_stock"):
            QMessageBox.warning(self, "دسترسی", "اجازه ثبت عملیات انبار را ندارید."); return
        if self.move_kind.currentData() == "ADJ" and not self.user.can("adjust_stock"):
            QMessageBox.warning(self, "دسترسی", "فقط مدیر و مسئول انبار مجاز به اصلاح موجودی هستند."); return
        try:
            tx, balance = self.inventory.move(
                self.move_kind.currentData(), int(self.move_item.currentData()), self.move_qty.value(),
                self.user.id, self.move_person.text(), self.move_org.text(), self.move_phone.text(),
                self.move_doc.text(), self.move_notes.text()
            )
            QMessageBox.information(self, "ثبت شد", f"تراکنش شماره {tx} ثبت شد.\nموجودی جدید: {balance}")
            self.move_qty.setValue(1); self.move_doc.clear(); self.move_notes.clear()
            self._reload_move_items(); self.refresh_history(self.moves_table); self.refresh_alerts()
        except Exception as exc:
            QMessageBox.warning(self, "ثبت عملیات", str(exc))

    def refresh_history(self, table):
        if not hasattr(self, "inventory"): return
        if table is getattr(self, "moves_table", None):
            rows = self.inventory.history()[:30]
            keys = ["id","type","item_name","qty","balance_after","created_at"]
        else:
            kind = self.history_type.currentData() if hasattr(self, "history_type") else ""
            search = self.history_search.text() if hasattr(self, "history_search") else ""
            rows = self.inventory.history(search, kind)
            keys = ["id","type","item_name","barcode","qty","balance_after","person","doc_no","user_name","created_at"]
        self._fill_table(table, rows, keys)
        # Render stored Gregorian timestamps as Jalali dates.
        date_col = 5 if table is getattr(self, "moves_table", None) else 9
        for r, row in enumerate(rows):
            if table.item(r, date_col):
                table.item(r, date_col).setText(jalali(row["created_at"]))

    def refresh_alerts(self):
        if hasattr(self, "alert_table"):
            self._fill_table(self.alert_table, self.inventory.low_stock(), ["id","name","barcode","qty","min_stock"])

    def refresh_users(self):
        if hasattr(self, "users_table"):
            rows = self.db.query("SELECT id,username,full_name,role,active FROM users ORDER BY id")
            mapped = [{**dict(r), "role": ROLES.get(r["role"], r["role"])} for r in rows]
            self._fill_table(self.users_table, mapped, ["id","username","full_name","role","active"])

    def create_user(self):
        try:
            self.auth.create_user(self.new_username.text(), self.new_fullname.text(),
                                  self.new_password.text(), self.new_role.currentData())
            self.db.audit(self.user.id, "user-create", self.new_username.text())
            self.new_username.clear(); self.new_fullname.clear(); self.new_password.clear()
            self.refresh_users()
        except Exception as exc:
            QMessageBox.warning(self, "ایجاد کاربر", str(exc))

    def save_settings(self):
        self.db.execute("INSERT INTO settings(k,v) VALUES('company_name',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
                        (self.company.text().strip(),))
        mode = "dark" if self.dark.isChecked() else "light"
        self.db.execute("INSERT INTO settings(k,v) VALUES('theme',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (mode,))
        QMessageBox.information(self, "تنظیمات", "تنظیمات ذخیره شد. برای اعمال کامل پوسته، برنامه را دوباره اجرا کنید.")

    def manual_backup(self):
        try:
            path = self.backup.create("manual")
            QMessageBox.information(self, "پشتیبان‌گیری", f"نسخه پشتیبان ایجاد شد:\n{path}")
        except Exception as exc:
            QMessageBox.critical(self, "پشتیبان‌گیری", str(exc))

    def restore_backup(self):
        path, _ = QFileDialog.getOpenFileName(self, "انتخاب فایل پشتیبان", "", "SQLite database (*.db)")
        if not path: return
        answer = QMessageBox.question(self, "بازیابی", "اطلاعات فعلی با نسخه پشتیبان جایگزین می‌شود. ادامه می‌دهید؟")
        if answer != QMessageBox.StandardButton.Yes: return
        try:
            self.backup.restore(path)
            QMessageBox.information(self, "بازیابی", "بازیابی انجام شد. برنامه را مجدداً اجرا کنید.")
        except Exception as exc:
            QMessageBox.critical(self, "بازیابی", str(exc))

    def export_items(self):
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره Excel", "items.xlsx", "Excel (*.xlsx)")
        if path:
            try: self.excel.export_items(path); QMessageBox.information(self, "خروجی", "فایل ساخته شد.")
            except Exception as exc: QMessageBox.warning(self, "خروجی", str(exc))

    def export_history(self):
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره Excel", "history.xlsx", "Excel (*.xlsx)")
        if path:
            try: self.excel.export_history(path); QMessageBox.information(self, "خروجی", "فایل ساخته شد.")
            except Exception as exc: QMessageBox.warning(self, "خروجی", str(exc))

    def import_excel(self):
        path, _ = QFileDialog.getOpenFileName(self, "انتخاب فایل Excel", "", "Excel (*.xlsx)")
        if not path: return
        try:
            added, skipped, errors = self.excel.import_items(path)
            self.refresh_items()
            message = f"افزوده‌شده: {added}\nردشده: {skipped}"
            if errors: message += "\n\n" + "\n".join(errors[:12])
            QMessageBox.information(self, "نتیجه ورود اطلاعات", message)
        except Exception as exc:
            QMessageBox.warning(self, "ورود Excel", str(exc))

    def export_history_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "گزارش PDF", "history.pdf", "PDF (*.pdf)")
        if not path: return
        rows = self.inventory.history()
        headers = ["شماره", "نوع", "کالا", "بارکد", "تعداد", "مانده", "گیرنده", "سند", "کاربر", "تاریخ"]
        data = [[r["id"], r["type"], r["item_name"], r["barcode"], r["qty"], r["balance_after"],
                 r["person"], r["doc_no"], r["user_name"], jalali(r["created_at"])] for r in rows]
        try:
            export_pdf(data, headers, "گزارش گردش انبار", path, "assets/Vazirmatn-Regular.ttf")
            QMessageBox.information(self, "PDF", "گزارش ساخته شد.")
        except Exception as exc:
            QMessageBox.warning(self, "PDF", str(exc))

    def show_page(self, index):
        self.stack.setCurrentIndex(index)
        if index == 0: self.refresh_dashboard()
        elif index == 1: self.refresh_items()
        elif index == 3: self.refresh_history(self.history_table)
        elif index == 4: self.refresh_alerts()
        elif index == 5: self.refresh_users()

    def refresh_dashboard(self):
        if hasattr(self, "low_table"):
            self._fill_table(self.low_table, self.inventory.low_stock(), ["name","barcode","qty","min_stock"])

    def logout(self):
        self.db.audit(self.user.id, "logout", "خروج از حساب")
        self.relogin = True
        self.close()

    def closeEvent(self, event):
        event.accept()
