MERGE INTO inventory_state AS t
USING (
  SELECT sku, revision, qty, removed FROM (
    SELECT *, ROW_NUMBER() OVER (
      PARTITION BY sku ORDER BY revision DESC
    ) AS rn
    FROM (SELECT DISTINCT sku, revision, qty, removed FROM incoming) AS changes
  ) AS ranked WHERE rn = 1
) AS s ON t.sku = s.sku
WHEN MATCHED AND s.revision > t.revision THEN
  UPDATE SET revision = s.revision, qty = s.qty, removed = s.removed
WHEN NOT MATCHED THEN
  INSERT (sku, revision, qty, removed) VALUES (s.sku, s.revision, s.qty, s.removed);
