WITH changes AS (
 SELECT id AS sku, 1 AS revision, 10 AS qty, false AS removed FROM range(50000)
 UNION ALL SELECT id, 2, 12, false FROM range(50000)
 UNION ALL SELECT id, 3, 0, true FROM range(0,50000,5)
 UNION ALL SELECT id, 1, 10, false FROM range(0,50000,2)
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY sku ORDER BY revision DESC) AS rn FROM changes
)
SELECT COUNT(*) AS keys_seen, SUM(CASE WHEN removed THEN 1 ELSE 0 END) AS tombstones,
 SUM(qty) AS live_units FROM ranked WHERE rn=1;
