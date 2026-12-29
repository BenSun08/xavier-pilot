# Orchard CSV intake · draft D1

One synthetic proposal before any repository exists. All governing inputs for the design review are below.

## Accepted constraints for this exercise

- **R1 / AC1.** If any parsed column names are exactly equal, report a duplicate-column error before mapping data rows and return no partial result. Case and spaces are significant. This applies even with zero data records.
- **R2 / AC2.** Preserve valid field values, count and row order. A unique header without data produces an empty list.
- Use the existing CSV dialect and a single pass over the input. Scope ends at the loader. Assume an upstream reader yields a header followed by parsed records. The application and packaging are outside the draft.

## Candidate

- **D1.1** Read the header once. Start with an empty result.
- **D1.2** For each data record received, compare the number of header names with the number of distinct names. If they differ, signal a duplicate-column error. Otherwise map the record to its column names and append it.
- **D1.3** At end of input, return the accumulated result.

## Supplied evidence

A paper trace with header `id` and records `B`, `A` preserves their order. A trace with only `id` returns an empty list. No implementation, runtime observation or approval of D1 is supplied.
