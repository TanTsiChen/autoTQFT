# Numerical Validation Summary Contract

## Purpose

The numerical-validation summary is the concise, source-bound projection
surfaced for an ordinary lattice-numerics run. It reports two scientific
subjects only:

1. ground-state degeneracy, splitting-to-gap ratios, and their size
   dependence; and
2. Modular S, Modular T, validated fusion rules, and their size dependence.

It does not identify a phase, select a theoretical anyon model, or replace a
typed scientific parent. Candidate-topology documents and benchmark oracles
are forbidden as summary parents and selection inputs.

## Default and optional outputs

The default result surface contains exactly:

```text
lattice_numerics/work/<source-id>/<method>/<run-id>/outputs/summary/
├── numerical_validation_summary.json
└── numerical_validation_summary.md
```

An explicit audit invocation may additionally write
`numerical_validation_summary_rendering_receipt.json`. The receipt is not a
default workflow result. Complete matrices, dense fusion tensors, detailed
fit inventories, and diagnostic ledgers remain in their typed parent
artifacts.

The comprehensive diagnostic chain is optional. It starts only for an
explicit `full_diagnostics` request and continues through report assembly,
rendering, and optional export. The immutable diagnostic-v1 implementation,
bytes, and schema locks are unchanged.

## Compact artifact shape

`numerical-validation-summary-v1` uses the normal artifact envelope. Envelope
`status = COMPLETED` means projection completed; it does not mean every
scientific quantity is available.

The data object has this compact shape:

```text
summary_id
model_id
run_or_campaign_ids
system_sizes
generation_status
sources
ground_state_degeneracy
  status
  per_size
  size_dependence
modular_data
  status
  joint_st_compatibility
  representative_sizes
  per_size
  size_dependence
source_selection_policy
```

`sources` is a registry. Each source identity appears once and records only
its artifact type, artifact ID, repository-relative path, and SHA-256. A
projected record or value refers to it with:

```json
{"source_id": "ground-series.run", "source_locator": "/data/per_size_metrics/0"}
```

A per-size record needs only one reference when its displayed values come
from one source record. Full source identities are not repeated for every
scalar.

Per-size records and rendered rows are ordered by shape family, physical size
metric, site count, and size ID. Input reversal must not change canonical JSON
or Markdown bytes. All displayed numbers must be finite; JSON must never
contain `NaN`, `Inf`, or `-Inf`.

## Availability states

Use the following states without converting missing evidence into a physical
conclusion:

| Status | Meaning |
| --- | --- |
| `REPORTED` | A validated descriptive ground-state quantity is present. |
| `AVAILABLE` | Validated Modular, fusion, or size-dependence data are available. |
| `AMBIGUOUS` | Multiple admissible branches, candidates, or classes survive. |
| `INSUFFICIENT_DATA` | A required parent, excluded state, or compatible size is absent. |
| `UNRESOLVED` | Evidence cannot establish the required convention or comparison. |
| `NOT_APPLICABLE` | A registered route or quantity is genuinely inapplicable. |
| `UNAVAILABLE` | No valid primary value survives. |

Assembly may finish with `generation_status = PARTIAL` or `UNAVAILABLE`.

## Ground-state projection

Each ground-state per-size record contains finite-system identity, degeneracy,
the splitting-to-gap ratio, an optional conservative upper bound, a status,
and one source reference. Raw splitting and gap values stay in
`ground-space-series-v1`.

The assembler and lightweight validator check a displayed ratio against
`width_to_gap_ratio`. If that source field is absent, they may replay it from
`multiplet_width / edge_excitation_gap` when the denominator is positive.
The conservative bound is checked similarly from the corresponding upper and
lower bounds.

For `q = 1`, the concise ratio and optional upper bound are null and the
status is `NOT_APPLICABLE`. A zero ratio must not be presented as evidence for
a degenerate ground space. A missing or nonpositive gap yields a null ratio
with `INSUFFICIENT_DATA` or `UNRESOLVED`.

Ground size dependence stores only its status, physical size metric,
shape-family handling, degeneracy consistency, ratio-trend status, optional
validated fit or estimate, confidence interval, and compact limitations. The
per-size arrays already contain the ordered numerical sequence, so the JSON
does not duplicate it. Bootstrap records, leave-one-out results, model spread,
and complete fit inventories stay in `finite-size-scaling-v1`.

## Modular projection

S and T are reported independently. A missing joint S/T compatibility receipt
does not suppress an independently validated matrix; it sets
`joint_st_compatibility = UNRESOLVED` and disables only combined
interpretation.

For each size:

- unique validated S or T may retain one representative matrix;
- ambiguous S retains all branch IDs and source references but no copied
  candidate matrices;
- ambiguous T retains all candidate IDs and source references but no copied
  candidate matrices;
- quality objects and alignment ledgers are reduced to status, quality status,
  stable ID, and source reference; and
- fusion is stored as sparse nonzero rules, one representative rule set per
  surviving ring isomorphism class, with dense tables referenced in their
  parents.

Fusion may be displayed only from a `SURVIVES` branch evaluated on the
`blind_convention_aligned` matrix role with passing recorded quality metrics.
The concise assembler does not derive a new fusion tensor or choose a class by
benchmark proximity.

For presentation, each shape family selects its largest validation-ready size
using the existing physical ordering. This selector changes presentation only;
it is not a new scientific size role.

## Modular size dependence

`modular-data-series-v1` chooses the largest physical size in each shape
family as its reference and emits at most `N-1` rows per observable. Each row
records one other size, S and T distance when defined, fusion-class status,
and aggregate status. It does not emit an all-pairs ledger.

A numerical S or T distance is computed only when both sizes have one unique,
compatible result. Multiple S branches or T candidates remain `AMBIGUOUS`;
the series retains their IDs without a Cartesian candidate search or
minimum-distance selection.

T comparison records each size's own anyon permutation and their shared
canonical label order. The two permutations may differ. Each is applied to
its own matrix before comparison. Without a validated common canonical order,
cross-size T is `UNRESOLVED` while the independent per-size T results remain
available.

Direct T comparison removes no phase. Projective comparison may remove one
common unit-modulus scalar and never independent row or column phases.

## Lightweight validation

Schema validation is performed at the artifact boundary. The summary-specific
validator then checks only:

- direct parent type, contained path, content hash, and model snapshot;
- the benchmark and candidate-topology firewall;
- source-registry references used by the projection;
- finiteness and shape of displayed values and matrices;
- ground-state ratio replay;
- surviving, blind-aligned source status for displayed fusion rules;
- the single-global-phase T constraint; and
- membership of every referenced size in the declared campaign.

It does not recursively replay nested parent chains, require a full identity
on every scalar, require every parent to be used by a locator, recompute all T
ties, or reassemble and compare the entire summary.

## Markdown contract

The high-level Markdown structure is:

```markdown
# Numerical Validation Summary

## 1. Ground-state degeneracy

## 2. Modular data

## Limitations
```

Metadata appears on one compact line. The ground table has Size, Degeneracy q,
Splitting / gap, and Status columns. Its size sequences are derived from the
per-size records and are not serialized again as JSON.

Default Markdown inlines at most one representative S matrix and one
representative T matrix in total. Ambiguity is shown with stable IDs and a
reference to the recorded sources. Fusion renders sparse equations and at most
one rule set per distinct isomorphism class. Modular size dependence is a
table of reference-relative rows, never a dumped comparison ledger.

Repeated limitations are aggregated, normal `NOT_APPLICABLE` route results
are not warning text, and at most eight data-relevant limitations are shown.
The hard Markdown limit is 64 KiB; the ordinary eight-size target is below
16 KiB. Detailed values that exceed the inline budget remain in JSON or typed
parents instead of making a scientifically valid run fail.

## Lifecycle and implementation boundary

Summary assembly, rendering, validation, and explicit receipt generation do
not clear the workspace. Cleanup occurs exactly once at the locked fresh
top-level calculation boundary, with exact-path, symlink, and lock checks.

These projection helpers do not promote an eigensolver, state reconstruction,
MES optimizer, raw Modular producer, or route selector. Missing producer
capability remains missing scientific evidence.
