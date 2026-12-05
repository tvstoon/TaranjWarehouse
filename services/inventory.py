from __future__ import annotations

from services.dates import now_db


class InventoryService:
    def __init__(self, db):
        self.db = db

    def next_barcode(self) -> str:
        with self.db.connection(write=True) as conn:
            row = conn.execute("SELECT v FROM settings WHERE k='barcode_seq'").fetchone()
            number = int(row["v"]) + 1 if row else 1
            while conn.execute("SELECT 1 FROM items WHERE barcode=?", (f"TRN{number:07d}",)).fetchone():
                number += 1
            conn.execute(
                "INSERT INTO settings(k,v) VALUES('barcode_seq',?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
                (str(number),)
            )
            return f"TRN{number:07d}"

    def list_items(self, search: str = "", low_stock: bool = False):
        sql = """
        SELECT i.id,i.name,i.sku,i.barcode,i.qty,i.min_stock,i.buy_price,i.sell_price,
               i.model,i.location,COALESCE(b.name,'') brand,COALESCE(c.name,'') category
        FROM items i LEFT JOIN brands b ON b.id=i.brand_id
        LEFT JOIN categories c ON c.id=i.category_id WHERE i.active=1
        """
        params = []
        if search.strip():
            terms = search.strip().split()
            for term in terms:
                pattern = f"%{term}%"
                sql += """ AND (i.name LIKE ? OR i.sku LIKE ? OR i.barcode LIKE ?
                           OR i.model LIKE ? OR b.name LIKE ? OR c.name LIKE ?)"""
                params.extend([pattern] * 6)
        if low_stock:
            sql += " AND i.qty<=i.min_stock"
        sql += " ORDER BY i.name COLLATE NOCASE"
        return self.db.query(sql, tuple(params))

    def save_item(self, data: dict, item_id: int | None = None) -> int:
        name = data["name"].strip()
        if not name:
            raise ValueError("نام کالا الزامی است.")
        if int(data.get("min_stock", 1)) < 0:
            raise ValueError("حداقل موجودی نمی‌تواند منفی باشد.")
        fields = (
            name, data.get("sku") or None, data["barcode"].strip(),
            data.get("category_id") or None, data.get("brand_id") or None,
            data.get("model", ""), data.get("specs", ""), int(data.get("min_stock", 1)),
            data.get("buy_price") or None, data.get("sell_price") or None,
            data.get("location", ""), data.get("notes", "")
        )
        if item_id:
            self.db.execute("""UPDATE items SET name=?,sku=?,barcode=?,category_id=?,brand_id=?,
                model=?,specs=?,min_stock=?,buy_price=?,sell_price=?,location=?,notes=? WHERE id=?""",
                fields + (item_id,))
            return item_id
        with self.db.connection(write=True) as conn:
            cur = conn.execute("""INSERT INTO items
                (name,sku,barcode,category_id,brand_id,model,specs,min_stock,buy_price,
                 sell_price,location,notes,qty,active,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0,1,?)""", fields + (now_db(),))
            return cur.lastrowid

    def move(self, kind: str, item_id: int, qty: int, user_id: int,
             person: str = "", org: str = "", phone: str = "",
             doc_no: str = "", notes: str = "", corrects_id: int | None = None) -> tuple[int, int]:
        if kind not in {"IN", "OUT", "ADJ"}:
            raise ValueError("نوع عملیات نامعتبر است.")
        if (kind != "ADJ" and qty <= 0) or (kind == "ADJ" and qty == 0):
            raise ValueError("تعداد عملیات معتبر نیست.")
        with self.db.connection(write=True) as conn:
            item = conn.execute("SELECT qty FROM items WHERE id=? AND active=1", (item_id,)).fetchone()
            if not item:
                raise ValueError("کالا یافت نشد یا غیرفعال است.")
            current = int(item["qty"])
            delta = -qty if kind == "OUT" else qty
            balance = current + delta
            if balance < 0:
                raise ValueError(f"موجودی کافی نیست. موجودی فعلی: {current}")
            if kind != "ADJ" and doc_no.strip():
                duplicate = conn.execute(
                    "SELECT 1 FROM transactions WHERE type=? AND item_id=? AND doc_no=?",
                    (kind, item_id, doc_no.strip())
                ).fetchone()
                if duplicate:
                    raise ValueError("این شماره سند قبلاً برای همین کالا ثبت شده است.")
            conn.execute("UPDATE items SET qty=? WHERE id=?", (balance, item_id))
            cur = conn.execute("""INSERT INTO transactions
                (type,item_id,qty,balance_after,person,org,phone,doc_no,notes,user_id,created_at,corrects_id)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                (kind, item_id, qty, balance, person, org, phone, doc_no, notes,
                 user_id, now_db(), corrects_id))
            tx_id = cur.lastrowid
            conn.execute("INSERT INTO audit_log(user_id,action,details,created_at) VALUES(?,?,?,?)",
                         (user_id, f"tx-{kind}", f"تراکنش {tx_id}، کالا {item_id}، تعداد {qty}، موجودی {balance}", now_db()))
            return tx_id, balance

    def low_stock(self):
        return self.db.query("""SELECT id,name,barcode,qty,min_stock FROM items
                                WHERE active=1 AND qty<=min_stock ORDER BY qty ASC,name""")

    def history(self, search: str = "", kind: str = ""):
        sql = """SELECT t.id,t.type,t.qty,t.balance_after,t.person,t.org,t.doc_no,t.notes,t.created_at,
                 i.name item_name,i.barcode,u.full_name user_name
                 FROM transactions t JOIN items i ON i.id=t.item_id
                 LEFT JOIN users u ON u.id=t.user_id WHERE 1=1"""
        params = []
        if kind in {"IN", "OUT", "ADJ"}:
            sql += " AND t.type=?"
            params.append(kind)
        if search.strip():
            p = f"%{search.strip()}%"
            sql += " AND (i.name LIKE ? OR i.barcode LIKE ? OR t.doc_no LIKE ? OR t.person LIKE ?)"
            params.extend([p] * 4)
        sql += " ORDER BY t.id DESC LIMIT 20000"
        return self.db.query(sql, tuple(params))
