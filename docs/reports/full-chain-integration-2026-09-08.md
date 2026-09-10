# Full-chain integration and category input boundary

Date: 2026-09-08.

## Integrated histories and scope

PR [#31](https://github.com/TanTsiChen/autoTQFT/pull/31) was merged at
`8a2fcf384a47a1172c33efbe1eaee9a6e00ea0cd`, with the approved PR head
`b44248f72eea6b01d40b20dfe6c35423bfd3cf93` unchanged. The separate branch
`integration/category-realization-loop` starts there. Its merge `b476c8ac`
also includes the published lattice checkpoint
`9fc7f8b03a0c878a37d0950288a831b4d25eecaa` as a parent.

The lattice package and v2 schema are byte-identical to that release. Theory
search, completion, verification, identity and evidence source is unchanged
from main. Three text conflicts in README, status and the source inventory
were resolved while preserving both implementations. Current documentation
now distinguishes main's completed history merge from the later lattice and
full-chain integration. Concurrent worktrees were not modified.

PR #31's inherited DSH problems remain open: completion nonresults can become
verifier rejections; admitted off-stratum proposals and repeated validations
can be undercounted; recursive stacking labels fail; construction summaries
read the wrong specification level; and disposable-home cleanup uses an
unsafe lexical prefix test. Existing positive gate controls do not close
these failures. The full-chain consumer uses direct public retained-result
reads; this increment adds no automated host allocation or negative feedback.

## Executable handoff

The new [category input](../design/category-proposal-input.md) is a small
consumer under `autotqft.realization`. It reuses `reopen` and
`inspect_retained_result` rather than depending on private theory helpers or
duplicating category validation. It exports the complete original
presentation, parameter, candidate and result documents, a concise index and
an explicit unassessed physical-interpretation status. It has matching JSON
and Markdown outputs. This is a provisional consumer view, not a new database
schema, target profile or evidence archive.

The existing pointed interpretation can consume the exported presentation
and parameter unchanged. It still supplies its own positive ribbon checks
before computing physical predictions. Generic export does not infer
modularity, unitarity, a central-charge lift, realization feasibility or
novelty from complete braided coherence.

## Validation

The integrated lattice interpreter, target/request and release suites pass
all 42 tests. Their exact physical actions, conditional observation boundaries
and release inputs remain unchanged.

The focused category-input suite creates three actual results through the
public writer and qualified exact verifier, with these complete stored
coordinate counts:

| Construction | Rank | N | F | R | Distinct input feature |
| --- | ---: | ---: | ---: | ---: | --- |
| Strict pointed V4 | 4 | 16 | 27 | 9 | Sign bicharacter, trivial associator |
| Quadratic V4 | 4 | 16 | 27 | 9 | Nontrivial associator and indexed algebraic-root R values |
| Braided Tambara–Yamagami V4 | 5 | 28 | 106 | 19 | Different rank and non-pointed fusion rules |

Controls compare full documents, preserve each proposal method and identity
scope, check original content references, and reject six missing/changed
specification or proof cases. They also test detached export values, no
process on v3 export, equal JSON/Markdown content, and refusal to overwrite
an existing output. No synthetic positive receipt is used.

A CLI boundary review reproduced an additional defect in the first draft:
writing a new derived view inside a disposable copy of a retained root makes
its exact file inventory invalid. The final CLI rejects such output, including
a symlinked directory alias, before writing. The regression checks unchanged
evidence bytes after both refused calls. All 10 final consumer tests pass,
including fresh real category generation, in 62.179 seconds. This protection
is local to the new exporter; it does not repair the separate DSH cleanup bug.

Separate actual historical/current controls use the work key
`fullchain-input-dvcdmjyq`:

| Stored format | Retained result ID suffix | Original files unchanged | Native processes on export |
| --- | --- | ---: | ---: |
| v2 | `17adc7c5c547b08c13edce7c021b832df5e147f9be7f1a1678e89c58b25a4dea` | 9 | 0 |
| v3 | `225148d3d1a61fbb78f6879ad654eb80a5057644efe16ceca0060ebc5f7d6d3f` | 13 | 0 |

Both JSON and Markdown module-CLI exports agree and feed the separate
existing pointed interpretation, which passes and returns `D=2`. The original result IDs and
all retained bytes remain unchanged. Final outputs, test logs and the exact
consumer source copy are retained under that work key. These are consumer
compatibility checks, not independent category proofs or low-energy numerical results.

The ordinary G0/G1 development gate passes on the integrated theory/lattice
source, including its actual complete retained-result verticals and shared
native scientific kernel. The subsequent CLI directory guard is checked by
the focused consumer regression and repeated structural checks. No G2–G6
qualification, model call, ED/DMRG eigensolve or database release is claimed.

## Next bounded work

Use the exported data with an explicitly qualified target interpretation to
implement the existing `HamiltonianProposal` handoff: actual construction
input/output relation, proposed formula/model and assumptions, followed by
reviewable normalization and separate formal/model checks. Preserve the
released physical contract and let numerical maintainers provide ED execution.
Bind staged observations and evidence feedback only after that consumer
boundary is qualified. Suitable known categories suffice for this work.
