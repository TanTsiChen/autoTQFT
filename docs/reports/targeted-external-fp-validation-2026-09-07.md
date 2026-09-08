# Targeted external FP validation

## Outcome and scope

The current retained Python/SymPy and independent Julia/Nemo implementations
recomputed six records from the AnyonWiki snapshot
`a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc`. All selected record projections agree,
including the exact minimal polynomials and real-root positions of conflicting
values. This is fresh assertion-level evidence, not category enumeration.

| Selected records | Purpose | Symbolic equalities | Contradictions |
| --- | --- | ---: | ---: |
| `FR_2_1_0_1`, `FR_2_1_0_2` | Z2 and Fibonacci controls | 6 | 0 |
| `FR_3_1_0_3`, `FR_5_1_0_10`, `FR_6_1_0_14` | Reviewed total-dimension assertions | 14 | 3 |
| `FR_8_1_0_36` | Reviewed object and total assertions | 2 | 7 |

Together these cover 26 object dimensions and six totals: 22 exact symbolic
equalities, ten contradictions, and 64 passing decimal comparisons across the
page and CSV channels. The same complete integer fusion tensors are parsed
from page and CSV and checked as based rings before deriving FP values.
Source symbolic FP expressions are assertions under test, not inputs to that
derivation. Decimal checks retain the exact strict half-ULP rule.

The ten contradictions are the same assertion positions covered by the
[accepted human scientific review](anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md).
This run does not create ten additional discoveries, reject the four whole
records, prove category nonexistence, establish current upstream website
contents, or release database dispositions. The historical 353-record result
is not claimed as a newly repeated full-corpus run.

## Implementation and controls

The existing FP corpus function, native command and integration test now accept
an explicit record selection. Empty Python selections, duplicate names,
unlisted records and traversal-shaped names are rejected before arithmetic.
No cap or rank limit is added. Default full-snapshot behavior and its result
shape are retained; a synthetic full-versus-selected comparison checks that
only the explicit selection metadata differs.

Both implementations expose record-boundary progress for this entrypoint.
The Python observer-failure control preserves the mathematical result. The
integration test compares all selected record projections and complete field
accounting, not just error counts. Optional comparison JSON is written only
after successful checks, using exclusive creation; progress remains concise.

Existing malformed symbolic grammar, wrong symbolic values, decimal mismatch,
rounding ties, ambiguous roots and malformed fusion-data controls pass. The
independent native controls also reject duplicate/unlisted/traversal selections
before opening CSV data. Neither parser nor either mathematical kernel was
replaced. No executable owner, schema, version contract, admission mechanism or
compatibility wrapper was added.

## Execution evidence

The first frozen run directly compared all 19 selected raw files, including
the membership list, against their source Git objects. The final run rechecked
the same clean source revision. Its frozen code and logs are retained under
work key `ext-fp-qualified-1PBZj9`, based on development commit `0d5891c5` plus
the preserved local changes. `comparison.json` retains the full result.

The final focused run measured:

- Python controls: 0.16 seconds;
- independent native controls: 3.82 seconds;
- six-record comparison: 10.66 seconds total, including 6.393 seconds for the
  primary and 4.132 seconds for the independent process; and
- comparison peak RSS: 798,883,840 bytes, with zero swaps.

These are observations, not capability limits or evidence of whole-category
construction speed. The first run also passed before the quiet JSON-output and
additional selection-accounting refinements. The complete ordinary development
gate passed from the same frozen source in 314.44 seconds, with 3,026,632,704
bytes peak RSS and zero swaps. This included a cold privacy-history scan in
the isolated clone; it is not the FP computation time.

An actual CLI overwrite attempt failed with `FileExistsError` and left the
comparison bytes unchanged. All five changed executable files still match the
qualified snapshot. Review of the ten affected current/report documents found
80 valid relative file links and no privacy-scan findings. Both computation
and its read-only watcher exited normally; no replacement heavy job started.

This unit adds 145 executable lines across five existing files and removes no
owner. It improves executable scientific validation but is **not physical
repository contraction**. Subsequent mathematics, R4 and whole-consumer
contraction remain scheduled by [ROADMAP](../ROADMAP.md); external coverage
does not expand automatically because this bounded unit passed.
