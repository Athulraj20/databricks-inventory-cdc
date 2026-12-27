from pathlib import Path
import duckdb

db = duckdb.connect(":memory:")
db.execute(Path("setup.sql").read_text().replace(" USING DELTA", ""))


def apply():
    if db.execute(Path("validate.sql").read_text()).fetchall():
        raise ValueError("Batch rejected")
    db.execute(Path("merge.sql").read_text())


def batch(rev, qty):
    db.execute("CREATE OR REPLACE TEMP VIEW incoming AS "
               f"SELECT 'A' AS sku, {int(rev)} AS revision, {int(qty)} AS qty, false AS removed")


def visible():
    return db.execute("SELECT * FROM live_inventory ORDER BY sku").fetchall()


for _ in range(2):
    apply()
    assert visible() == [('B', 15), ('C', 3)]
batch(3, 12)
apply()
assert visible() == [('B', 15), ('C', 3)]
batch(4, 10)
try:
    apply()
except ValueError:
    pass
else:
    raise AssertionError("Conflicting revision accepted")
batch(5, 7)
apply()
assert visible() == [('A', 7), ('B', 15), ('C', 3)]
print("PASS: deduplication, replay, late update, conflict and reactivation")
