import tempfile
from pathlib import Path

from database import Database
from services.inventory import InventoryService


def test_stock_move_and_no_negative():
    with tempfile.TemporaryDirectory() as folder:
        db = Database(Path(folder) / "test.db")
        db.initialize()
        inv = InventoryService(db)
        item_id = inv.save_item({"name": "Test RAM", "barcode": "TRN0000001", "min_stock": 2})
        _, balance = inv.move("IN", item_id, 5, 1)
        assert balance == 5
        _, balance = inv.move("OUT", item_id, 3, 1)
        assert balance == 2
        try:
            inv.move("OUT", item_id, 3, 1)
        except ValueError:
            pass
        else:
            raise AssertionError("Negative stock must be rejected")
