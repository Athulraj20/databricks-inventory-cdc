-- Stop before MERGE if this returns any rows.
WITH versions AS (
 SELECT sku, revision, qty, removed FROM incoming
 UNION
 SELECT sku, revision, qty, removed FROM inventory_state
)
SELECT sku, revision FROM versions
GROUP BY sku, revision
HAVING COUNT(*) > 1 OR sku IS NULL OR revision IS NULL OR revision < 1
 OR COUNT(qty) < COUNT(*) OR COUNT(removed) < COUNT(*) OR MIN(qty) < 0
 OR MAX(CASE WHEN removed AND qty <> 0 THEN 1 ELSE 0 END) = 1;
