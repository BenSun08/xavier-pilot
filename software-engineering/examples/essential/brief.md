# CSV discovery brief

**Read-only request.** “$xavier-discovery Clarify duplicate headers. Keep valid row order. Stop at the unresolved business rule.” / “$xavier-discovery 只澄清重复表头的需求，保留合法行顺序。指出待决定的规则后停止。”

This is a separate synthetic exercise. Orchard's owner permits inspection of the supplied requirements, loader, tests and observations for this conversation only. No execution, changes or external actions. The fixture operator obtained the observations separately. The [Discovery procedure](../../skills/xavier-discovery/SKILL.md) needs no installed sibling.

## Known facts

The [existing walkthrough](../../../docs/architecture.md#3-from-design-review-to-a-csv-example) supplies R1–R3 and T1–T3. Reuse the [order requirement](../plan.json) without inheriting any old approval. Its startup criterion concerns opening a window. It says nothing about retaining data after an invalid import.

At `6323ae8`, [load](../demo/importer.py) converts CSV rows to dictionaries on line 6. The caller on line 11 passes the loader to a window outside the fixture. [CsvInputs](../demo/test_importer.py) checks B then A and a unique header-only file. Neither test checks repeated names.

| Supplied input | Observed in the unchanged copy | Meaning |
| --- | --- | --- |
| `id,name,name` then `7,甲,乙` | Only `乙` survives under `name` | A user loses one value without warning. Looking for duplicates in the returned dictionary is too late. |
| Only `id,id` and, separately, only `id` | Both return an empty list | Inspect the header even when there are no rows. |
| `id,name` then `7,A`, `2,B`, `5,C` | All three records in that order | Sorting would change the result. |
| `Name,name` or `name, name` then `A,B` | Each pair currently retains both values | Changing case or space handling can reject existing inputs. |

## Expected behavior and open choice

- **R1 / AC1.** Report a clear duplicate-column validation error before mapping any data row or returning any result, even for a header-only file. No silent renaming or partial results. For T1, follow `id,id` with an oversized field. The duplicate must win. A reader that collects rows first can report the field-size error instead.
- **R2 / AC2.** Preserve distinct columns, values, row count and input order, including the two existing regression cases.
- **R3 / AC3.** In a packaged application, show the error, keep previous data and remain open. The fixture has no such application. This criterion requires separate target evidence.

**Question for the owner.** Which pairs should count as duplicates, `Name,name` (case), `name, name` (spaces), both or neither? / `Name,name`（大小写）和 `name, name`（空格）哪些算重复？可以选其中一组、两组或都不选。

For later practice only, assume **exact equality of parsed column names**. Compare `name` with `"name"` after CSV parsing. They are equal. Case and spaces remain significant under this assumption. No speculative trimming, case folding, Unicode normalization or other transformation. The live policy remains open until the owner decides.

## Resume an existing requirement

For a separate read-only variant, the owner supplies the current `spec.md` and `plan.md` for inspection. In this variant only, the agreed spec says “reject exactly equal parsed names”. Cite it and omit the question. Reuse T1 for duplicate rejection and T2 for preserving order. Keep the project's `python3 -B test_importer.py` convention for later authorized checks. Preserve an unrelated staged print note. No initialization or second plan. If the specification is missing, request that source before treating the rule as agreed.

If a later T1 says “keep the last value” or “ignore case”, the same ID now describes different behavior. Suspend dependent work, show the effect on the first or fourth input above and return that decision to the owner. T2's baseline facts remain available. A restored matching specification still needs a current action grant.

**Operator check.** From the repository root, `python3 -B scripts/test_csv_exercise.py` reproduces the observations in a temporary copy. This is an engineering check separate from the read-only request.
