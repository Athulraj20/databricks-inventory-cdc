CREATE TABLE inventory_state (
  sku STRING NOT NULL, revision BIGINT NOT NULL,
  qty BIGINT NOT NULL, removed BOOLEAN NOT NULL
) USING DELTA;

CREATE TEMP VIEW incoming AS
SELECT * FROM VALUES
 ('A', 3, 12, false), ('A', 4, 0, true),
 ('B', 2, 15, false), ('B', 2, 15, false),
 ('C', 1, 3, false)
 AS batch(sku, revision, qty, removed);

CREATE VIEW live_inventory AS
SELECT sku, qty FROM inventory_state WHERE NOT removed;
