# Claim-scoped validation-gate audit — 2026-08-14

> Historical first-split audit.  Its temporary requirement that every former
> monolithic-gate test remain in the development/milestone union was superseded
> by the measured
> [second-split audit](development-gate-second-split-audit-2026-08-15.md).
> Its harness-hosted gate description and numbered milestone-union inventory
> are likewise superseded by that report's follow-up exact-commit and
> missing-current-successor audit.
> A later command-level
> [scientific-yield audit](historical-gate-scientific-yield-audit-2026-08-15.md)
> also corrected the old 240-token inventory to 236 unique top-level executed
> commands; the token scan could count a displayed label and its executed path
> separately.
> The observations and first-split measurements below remain valid.

## Question and standard

This audit asks whether the repository's pre-push policy advances the Stage-I
scientific target while preserving correctness, accuracy, completeness and
rigor.  Runtime is secondary.  A shorter gate is acceptable only when every
removed execution remains mandatory at the layer whose claim actually needs
it.

## Observed boundary defect

The old `scripts/prepush_suites.sh` was one serial list containing 209 Python
test entrypoints in its main loop, additional Python/Julia scientific kernels,
ten independent/archive Julia replays, a source-blind bridge, and the complete
scalar/A1 final vertical.  The category-v2 aggregate gate also intentionally
re-executed fourteen component tests in one process to test cache and
initialization behavior.  Those are useful distinct checks, but their presence
made an ordinary push assert a release-candidate proposition.

One push attempt ran for 12,745.19 diagnostic seconds and failed at the direct
downstream occurrence observation.  The immediate change was an additional
proposal mode in one already bound source file.  It added 6,300 bytes to the
conservative repository envelope.  The selected scalar/A1 mathematical
projection, graph counts and authority conclusions were unchanged, while the
repository-envelope, component, Runtime and downstream provenance IDs changed
as designed.

The direct downstream differential compared every upstream non-source
artifact ID with the prior observation.  This correctly detected that the
current provenance chain was stale.  It did not prove mathematical
incompatibility, and it did not justify requiring a complete historical
successor remint before unrelated development could be pushed.

The agent-harness hook separately imposed a 900-second hard timeout while the
native Git hook allowed the same gate to run without that cutoff.  The result
therefore depended on the push entrance.  A timeout also contradicted the
repository rule that elapsed time cannot determine a scientific verdict.

## Scientific classification

| Surface | Correct layer | Reason |
|---|---|---|
| privacy, environment, schemas, reference policy | `G0` | repository integrity, independent of a scientific release claim |
| exact local verifier, solver/verifier contracts, canonical identity, negative and metamorphic controls | `G1` | every executable current implementation must preserve these invariants |
| broad current semantic regression suite | `G2` | protects mathematical behavior without requiring old provenance IDs |
| ADR-0043 direct Runtime, source envelope, occurrence graph and authority projection | `G3/G5` | proves one current release-candidate evidence closure |
| legacy v1/v2 readers, migrations and frozen byte replay | `G4` | required only while the declared lifecycle contract supports them |
| independent archive layers, source-blind bridge and full scalar/A1 vertical | `G5` | milestone evidence; deliberately fresh and expensive |
| three-source qualification, repeated empty-state DB generation and post-freeze union validation | `G6` | product activation, not a repository push assertion |

Open-ended category/symmetry searches are evidence-producing campaigns, not
gates.  A candidate escaping such a campaign is still untrusted.

## Current-run evidence at the split point

The already running direct-route capture was allowed to finish before any
source edit.  It completed normally in 10,243.30 diagnostic seconds with 690
artifacts and 6,615 typed occurrences.  Maximum RSS was 1,138,540,544 bytes;
there was no swap and no block I/O.  The scalar and A1 mathematical routes,
independent C7 replay, four Julia origin projections, crossed-route denials and
the optional A1 construction binding passed.  C8, global quotient, current
canon, uniqueness, release, writer and product authority all remained false.

A one-second diagnostic sample during the final fresh C7 replay spent most
samples in recursive canonical exact-JSON string construction.  The repository
already has an iterative byte iterator, but the recursive canonicalizer remains
the authority oracle until differential and independent cross-language
controls justify promotion.  This is a later performance audit lead, not a
reason to weaken or replace the current proof during this split.

## Implemented first split

`scripts/prepush_suites.sh` remains the one mechanically enforced push entry.
It runs repository checks and the conservative current scientific kernel, and
prints an explicit nonclaim.

`scripts/scientific_milestone_suites.sh` runs the development gate and then all
37 direct scalar/A1 release/provenance/history Python entrypoints formerly in
the monolithic loop, the complete-envelope independent Julia replay, all nine
additive scalar/A1 independent Julia layers, the source-blind post-freeze
bridge and the full scalar/A1 vertical.  No former test is deleted.

The agent-harness hook now streams output and has no elapsed-time cutoff.  A
failure still blocks the push; inability to start the gate still fails closed.
Its focused regression mechanically checks the streamed invocation arguments,
ordinary failure, start failure, and the non-push `git stash push` exclusion.

At this first-split point, a token-level inventory comparison reported 240
Python/Julia path tokens in the former gate and the same 240 in the union of
the split gates. That established token preservation only. The later
command-level audit found 236 unique top-level executed commands in the former
gate because the token scan could include non-executed display labels. This
count correction does not affect the superseding second-split ruling.

## Remaining validation work

1. The current direct-downstream and later authority candidates are stale
   after the new current Runtime.  Do not infer a scientific failure.  Before
   the next scalar/A1 milestone, either create a self-contained historical
   archive replay or remint and independently replay the current downstream
   successor in causal order.
2. The initial push suite is deliberately broad.  Measure it before proposing
   any further split.  A later static impact map must default to the broader
   suite on unknown dependencies and must be differentially tested against the
   full suite.
3. The version lifecycle vocabulary is accepted but its repository-wide
   inventory is not yet mechanized.  No compatibility or archive test may be
   retired on prose classification alone; all former checks remain in the
   milestone entry until that inventory and its validator exist.
4. Documentation-only classification, safe parallel execution and exact
   receipt caching remain possible later improvements, not requirements of
   this decision.
5. No green production-activation wrapper exists while `T-EXT-QUAL`, `T-50`,
   `T-EXT-OBJECT` and `T-45` remain open.  The repository must not create a
   placeholder that can be mistaken for Stage-I completion.

## Verdict

The monolithic gate over-constrained ordinary development through exact
historical/current provenance compatibility.  Separating the push and
scientific-milestone propositions is scientifically preferable: it retains
every exact and independent test, makes incomplete release evidence explicit,
removes an entrance-specific hard timeout, and prevents a development pass
from being misread as product activation.
