from __future__ import annotations

import pandas as pd

from services.dates import jalali


ITEM_COLUMNS = {
    "name": "نام کالا", "sku": "کد کالا", "barcode": "بارکد",
    "category": "دسته‌بندی", "brand": "برند", "model": "مدل",
    "qty": "موجودی", "min_stock": "حداقل موجودی", "buy_price": "قیمت خرید",
    "sell_price": "قیمت فروش", "location": "محل نگهداری", "notes": "توضیحات"
}


class ExcelService:
    def __init__(self, db, inventory):
        self.db, self.inventory = db, inventory

    def export_items(self, path: str) -> None:
        rows = self.inventory.list_items()
        data = []
        for r in rows:
            data.append({
                "نام کالا": r["name"], "کد کالا": r["sku"], "بارکد": r["barcode"],
                "دسته‌بندی": r["category"], "برند": r["brand"], "مدل": r["model"],
                "موجودی": r["qty"], "حداقل موجودی": r["min_stock"],
                "قیمت خرید": r["buy_price"], "قیمت فروش": r["sell_price"],
                "محل نگهداری": r["location"]
            })
        pd.DataFrame(data).to_excel(path, index=False, engine="openpyxl")

    def export_history(self, path: str) -> None:
        rows = self.inventory.history()
        data = []
        for r in rows:
            data.append({
                "شماره": r["id"], "نوع": r["type"], "کالا": r["item_name"],
                "بارکد": r["barcode"], "تعداد": r["qty"], "موجودی پس از عملیات": r["balance_after"],
                "تحویل‌دهنده/گیرنده": r["person"], "شرکت": r["org"],
                "شماره سند": r["doc_no"], "کاربر": r["user_name"],
                "تاریخ": jalali(r["created_at"])
            })
        pd.DataFrame(data).to_excel(path, index=False, engine="openpyxl")

    def import_items(self, path: str) -> tuple[int, int, list[str]]:
        frame = pd.read_excel(path, dtype=str).fillna("")
        aliases = {
            "نام کالا": "name", "کد کالا": "sku", "بارکد": "barcode",
            "دسته‌بندی": "category", "برند": "brand", "مدل": "model",
            "حداقل موجودی": "min_stock", "قیمت خرید": "buy_price",
            "قیمت فروش": "sell_price", "محل نگهداری": "location", "توضیحات": "notes"
        }
        added, skipped, errors = 0, 0, []
        for index, row in frame.iterrows():
            values = {aliases.get(str(k).strip(), str(k).strip()): str(v).strip()
                      for k, v in row.items()}
            name = values.get("name", "")
            if not name:
                skipped += 1
                errors.append(f"ردیف {index + 2}: نام کالا خالی است.")
                continue
            try:
                barcode = values.get("barcode") or self.inventory.next_barcode()
                category_id = self._lookup("categories", values.get("category", ""))
                brand_id = self._lookup("brands", values.get("brand", ""))
                item_id = self.inventory.save_item({
                    "name": name, "sku": values.get("sku") or None, "barcode": barcode,
                    "category_id": category_id, "brand_id": brand_id,
                    "model": values.get("model", ""), "min_stock": self._integer(values.get("min_stock"), 1),
                    "buy_price": self._integer(values.get("buy_price"), None),
                    "sell_price": self._integer(values.get("sell_price"), None),
                    "location": values.get("location", ""), "notes": values.get("notes", "")
                })
                added += 1
            except Exception as exc:
                skipped += 1
                errors.append(f"ردیف {index + 2}: {exc}")
        return added, skipped, errors[:30]

    def _lookup(self, table: str, name: str):
        if not name:
            return None
        if table not in {"brands", "categories"}:
            raise ValueError("Invalid lookup table")
        self.db.execute(f"INSERT OR IGNORE INTO {table}(name) VALUES(?)", (name,))
        row = self.db.one(f"SELECT id FROM {table} WHERE name=? COLLATE NOCASE", (name,))
        return row["id"] if row else None

    @staticmethod
    def _integer(value, default):
        if value in (None, ""):
            return default
        return int(float(str(value).replace(",", "")))
