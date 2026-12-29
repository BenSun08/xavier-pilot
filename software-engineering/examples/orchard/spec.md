# Orchard import specification

Synthetic Spec Kit record, revision S1. The maintainer agreed these rules for local practice. The input contains invented data only. No personal data, network, persistent imports, desktop UI or deployment.

- **R1 / AC1** Reject exactly equal parsed column names before mapping a data row, including for a header with no rows. No trimming or case folding. Do not return partial results.
- **R2 / AC2** Keep every valid record and its values in input order. For `id,name` followed by `7,A`, `2,B`, `5,C`, the ID sequence must be 7, 2, 5. A unique header with no data yields no records.

The existing code can disagree with the specification. This record gives no permission to change it.
