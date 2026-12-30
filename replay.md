# How long should a deleted SKU stay in your table?

An inventory service deletes a product at hour 0. A retry delivers an older update at hour 24, exactly when the cleanup job runs. Does the SKU stay deleted? The result depends on a single comparison in the cleanup rule.

## Predict the failure

Start with SKU A at revision 7. Revision 8 deletes it. The current-state table keeps a small marker containing the key and revision 8, known as a tombstone. The customer-facing query hides that row.

A revision guard can reject revision 7 while the marker exists. Once cleanup removes it, a merge that inserts every missing key accepts the late record. A perfectly valid retry can now restore obsolete stock.

## Experiment

The downloadable Python lab tries every integer delay from 0 through 48 hours. Cleanup runs before each retry. Each delay starts from a fresh deletion. We assume that revisions increase per SKU and that the incoming revision really belongs to the same product lifetime.

| Cleanup rule | First unsafe hour | Unsafe cases out of 49 |
|---|---:|---:|
| Remove at age 24 or later | 24 | 25 |
| Remove only after age 24 | 25 | 24 |
| Keep an independent revision floor | None in this test | 0 |

These are counts across chosen delays, not incident probabilities. The difference between the first two policies is one boundary case. Both admit old stock when replays arrive later than expected.

## What to change

If the source promises a maximum delay of 24 hours inclusive, test both sides of the boundary and budget for clock error and outages. Include manual backfills when estimating replay age. If operators can replay an arbitrary historical file, a time limit alone cannot establish freshness.

A separate per-key revision floor can outlive the business payload. Keep that state consistent with the write and deletion process. It costs storage and needs a policy for reused identifiers. A new product that restarts at revision 1 requires a new generation identifier or a different key.

## Try to break it

Change the retry to revision 9. A system that rejects that event unconditionally also prevents legitimate reinstatement. The lab checks both stale and newer events. Try removing the independent floor and identify the first delay that changes the result.

This is a model of row-level application state. It does not measure Delta file retention or execute a Databricks cluster.

## Download and reproduce

[Download the project ZIP](https://github.com/Athulraj20/databricks-inventory-cdc/archive/refs/heads/main.zip) or open the [single Python file](replay.py) and choose Download raw file. Run `python replay.py` from the extracted folder with Python 3.10 or later. No account, packages or cloud resources are required.

For a companion exercise, [compare how SQL handles a second dataset](https://analyticliya.in/tools/challenges).

Analyticliya engineering lab · AI-assisted article and code. Results checked against the included Python program.
