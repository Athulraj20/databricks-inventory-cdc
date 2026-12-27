from pathlib import Path
import duckdb, re

db = duckdb.connect(":memory:")
read = lambda f: re.sub(r"(FROM range\([0-9,]+\))", r"\1 AS r(id)", Path(f + ".sql").read_text())
assert db.execute(read("scale")).fetchone() == (50000, 10000, 480000)
db.execute(read("setup").replace(" USING DELTA", ""))
db.execute("CREATE OR REPLACE TEMP VIEW incoming AS " +
           read("scale").split("), ranked")[0] + ") SELECT CAST(sku AS VARCHAR) AS sku, revision, qty, removed FROM changes")
for _ in range(2):
    assert not db.execute(read("validate")).fetchall()
    db.execute(read("merge"))
    assert db.execute("SELECT count(*),sum(qty) FROM live_inventory").fetchone() == (40000,480000)
print("PASS: 135000 changes, two merges, 480000 units")
