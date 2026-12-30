# Databricks | Inventory CDC without resurrection

A delete arrives at revision 4. A late revision 3 then reports 12 units. A naive upsert brings discontinued stock back into the store. Keep a tombstone to remember which revision won.

**Try the edge case** — [A replay or a conflicting revision?](FIELD-NOTE.md) · Reproducible Python exercise

**Downloadable experiment** · [How long should a deleted SKU stay in your table?](replay.md) · [Python source](replay.py)

## Scale lab

Run `scale.sql` as one read-only Databricks SQL statement. It generates 135,000 changes across 50,000 keys with 25,000 replays and 10,000 deletions. Expect 480,000 units. Run `python scale.py` with DuckDB to independently check the snapshot against two applications of the guarded merge.

```mermaid
flowchart LR
  N0["135k changes"]
  N1["Conflict gate"]
  N2["Revision ordering"]
  N3["10k tombstones"]
  N4["40k live keys"]
  N0 --> N1 --> N2 --> N3 --> N4
```

## Run the replay drill

In an isolated Python environment install `duckdb==2.0.1` and run `python verify.py`. DuckDB executes the shared MERGE statement against an in-memory table. No credentials are required.

For Databricks SQL, select an empty training schema with permission to create Delta tables. Execute setup.sql once, then validate.sql before each run of merge.sql. Stop if validation returns rows. Run the validated merge twice. Query the live_inventory view. Do not run in a shared production schema. The local test covers the merge logic only. Delta concurrency and runtime permissions require separate platform tests.

| SKU | Latest revision | Stored quantity | Visible |
|---|---:|---:|---|
| A | 4 | 0 | No |
| B | 2 | 15 | Yes |
| C | 1 | 3 | Yes |

The dashboard must report **18 available units** after every replay. An older update cannot restore A. A legitimate revision 5 can.

## Design review

The source emits full snapshots with a strictly ordered revision per SKU. First collapse identical deliveries. Reject a batch if two rows disagree on a key and revision. The merge selects one winner per SKU and compares it with the stored revision. Restrict report readers to the filtered view.

Retain tombstones for at least the full replay horizon. Before cleanup, account for historical backfills and source retention. Serialize writers for this teaching example. For production, add source quality gates, a separate reject table and monitored transaction retries.

## Portfolio summary

Designed a Delta SQL inventory change pipeline using guarded MERGE and tombstones. Tested stale updates, duplicate delivery, conflict detection and legitimate reactivation locally.

All results use synthetic data. No production impact is claimed. Built for [Analyticliya](https://analyticliya.in/free-practice-tests).

## Execution evidence

Databricks Free Edition returned 50,000 keys, 10,000 tombstones and 480,000 live units for scale.sql. The count reconciles to 40,000 active keys at 12 units each. This read-only run checks revision selection. The separate local DuckDB test checks merge idempotence.

## Native SQL validation

Databricks Free Edition executed the project MERGE on an empty managed Delta table in an isolated schema. Object names were scoped to the lab. The validation query returned zero violations before each run.

| Batch | Inserted | Updated | Deleted | Live units |
|---|---:|---:|---:|---:|
| Five setup events | 3 | 0 | 0 | 18 after replay |
| Identical replay | 0 | 0 | 0 | 18 |
| Mixed revisions | 0 | 1 | 0 | 22 |

To reproduce the third run, replace the temporary input with A (revision 3, quantity 12), B (3, 19) and C (1, 3), all marked active. Validate again before merging. A left join from inventory_state to live_inventory by SKU confirmed A stayed removed at revision 4 with no live match, B advanced from 15 to 19, and C stayed at 3. The deletion is a retained marker, so the physical delete count stays zero. This sequential test does not cover concurrent writers.

[Hands-on tutorial — The missing row that brought inventory back](TUTORIAL.md)
