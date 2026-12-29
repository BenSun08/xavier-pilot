# Orchard local plan

Synthetic Spec Kit record, revision P1 for [S1](spec.md). Read as project history. The operator uses Python 3.9+ and the standard library in a disposable copy on a POSIX host. No setup generator is needed.

| Task | Criterion | Existing convention and next check |
| --- | --- | --- |
| T2 | R2 / AC2 | From the project root, `python3 -B test_importer.py` exercises order and a single header. Also compare all three records with the specification. |
| T1 | R1 / AC1 | After the T2 baseline, challenge exact duplicates both with and without a data row. Check the error precedes row access. Repeat T2. |

The separate `python3 -B test_print.py` check already fails with `existing print failure`. Retain it for comparison. Treat any new failure as unclassified until investigated. No edits, installs or resumed grants follow from this plan.
