# The missing row that brought inventory back

A discontinued SKU shows up with 12 units after a replay. Why did the warehouse accept it?

## Predict the result

Write revision 2 with eight units. Accept a deletion at revision 4. Deliver revision 3 with twelve units last. Predict what happens if the delete physically removes the row.

## Run a small counterexample

From the repository root run `python tutorial_check.py` with Python 3 and assertions enabled. This is a local logic check using synthetic records. It does not execute the platform engine.

A physical delete discards the evidence that revision 4 happened. When revision 3 arrives there is no matching target, so the insert branch accepts it. A tombstone keeps the key and winning revision. The reporting view filters removed rows.

## Compare with the project

[merge.sql](merge.sql) matches on SKU and compares revision in WHEN MATCHED. Move the revision comparison into ON on paper. An older change now looks unmatched and may cause a duplicate insert.

## Extend the exercise

Allow revision 5 to reinstate the product. If two records disagree at the same revision, quarantine them before ranking. The sample assumes one meaning per revision. Retain tombstones for the full replay window.

[Analyticliya project walkthrough](https://analyticliya.in/projects/databricks-inventory-cdc) · [Project setup](README.md)
