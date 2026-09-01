# Numerical Validation Summary Contract

## Purpose and authority

The numerical-validation summary is an additive, source-bound projection of
validated scientific artifacts. It is the concise result surfaced by default
for a run or campaign whose required parent artifacts exist. It does not
replace, weaken, or delete the complete diagnostic pipeline.

The summary has only two scientific subjects:

1. ground-state degeneracy, internal multiplet splitting divided by the
   excitation gap, and their size dependence; and
2. Modular S, Modular T, fusion rules, and their size dependence.

Compact run metadata and explicit availability or limitation records are
permitted. A field, table, matrix, status, or prose sentence must not guess a
phase, identify a topological order, select a theoretical anyon model, or turn
missing evidence into a physical conclusion. Candidate-topology documents and
benchmark oracles are forbidden as summary parents and selection inputs.

MES, alignment, quality, validation, and provenance artifacts may remain
necessary parents even though they do not receive separate Markdown sections.
Absence from the concise projection never authorizes omitting, rewriting, or
deleting an internal scientific artifact.

## Default output set

The run-local output set is:

```text
lattice_numerics/work/<source-id>/<method>/<run-id>/outputs/summary/
├── numerical_validation_summary.json
├── numerical_validation_summary.md
├── numerical_validation_summary_rendering_receipt.json
└── payloads/                         # only when an inline budget is exceeded
```

The normal workflow result returns or prints the JSON and Markdown paths. It
may also return the rendering-receipt path. It must not copy unrelated
diagnostics into `outputs/summary/`.

Complete diagnostics remain under `outputs/diagnostics/` and are surfaced or
exported only after an explicit `full_diagnostics` or equivalent request. The
existing `diagnostic_export_optional` stage continues to mean a full
diagnostic export. The row-complete comprehensive v2 report, immutable v1
report implementation and bytes, and locked v1 export schema retain their
current contracts.

## Artifact envelope and data shape

`numerical-validation-summary-v1` uses the normal artifact envelope. Its
envelope `status = COMPLETED` means that summary assembly completed and passed
its structural checks; it does not mean that every scientific quantity is
available.

The `data` object contains at least:

```text
summary_id
model_id
run_or_campaign_ids
system_sizes
generation_status
ground_state_degeneracy
  status
  per_size
  size_dependence
modular_data
  status
  per_size
  size_dependence
source_selection_policy
  policy_id = numerical_validation_summary_source_policy_v1
  policy_version = 1
  benchmark_oracle_used = false
```

`generation_status` has these meanings:

| Status | Meaning |
| --- | --- |
| `COMPLETE` | Every entry required by the available registered routes is supported, and requested size-dependence calculations have enough compatible data. |
| `PARTIAL` | At least one requested entry is reported and at least one is missing, ambiguous, insufficient, or unresolved. |
| `UNAVAILABLE` | No requested scientific entry can be reported. |

A missing optional Modular parent does not make assembly fail. It changes the
scientific availability state.

## Availability vocabulary

Every S and T slot is present even when one or both registered routes are not
available. Fusion and size-dependence slots are likewise explicit. Use:

| Status | Meaning |
| --- | --- |
| `REPORTED` | A validated descriptive ground-state value is present without an invented pass/fail threshold. |
| `AVAILABLE` | Validated Modular, fusion, or size-series data satisfy the applicable source and quality rules. |
| `AMBIGUOUS` | Multiple physically admissible branches, candidates, correspondences, or non-isomorphic fusion classes survive; all are retained. |
| `INSUFFICIENT_DATA` | A required parent, excluded state, compatible size, or minimum number of sizes is absent. |
| `UNRESOLVED` | Available evidence cannot select a valid representation, shared labeling, phase convention, or branch. |
| `NOT_APPLICABLE` | Verified registered route or quantity facts make the entry genuinely inapplicable. |
| `UNAVAILABLE` | No valid primary value survives. |
| `DIAGNOSTIC_ONLY` | A conditioned or otherwise non-primary value is retained only as a diagnostic reference. |

Do not run an incompatible route merely to replace an unavailable status.
Do not select a branch, candidate, vacuum, common phase, or fusion ring by
proximity to a benchmark or theoretical target.

## Source identity and deterministic ordering

Every reported scalar, interval, sequence, matrix, and fusion table retains a
typed field-level source reference containing the source artifact type and ID,
repository-relative path, SHA-256, and JSON pointer or payload locator. Parent
hashes in the envelope do not replace field-level identity when several
same-type parents exist.

Reject non-finite numbers. JSON must never contain `NaN`, `Inf`, or `-Inf`.
Per-size records are ordered by:

```text
shape_family_id
size_metric_value
N_sites
size_id
```

Branch, candidate, and fusion records use stable IDs and deterministic
ordering. Input reversal must not change the canonical artifact or rendered
bytes.

## Ground-state degeneracy projection

### Source mapping

Prefer `ground-space-series-v1` and `finite-size-scaling-v1`:

| Summary quantity | Primary source |
| --- | --- |
| Size ID, lattice dimensions, site count, size metric, and shape family | `ground-space-series-v1.data.size_points[]` |
| Degeneracy `q` | `ground-space-series-v1.data.per_size_metrics[].candidate_dimension` |
| Internal splitting `delta` | `ground-space-series-v1.data.per_size_metrics[].multiplet_width` |
| Excitation gap `Delta` | `ground-space-series-v1.data.per_size_metrics[].edge_excitation_gap` |
| `delta / Delta` | `ground-space-series-v1.data.per_size_metrics[].width_to_gap_ratio` |
| Conservative ratio upper bound | `ground-space-series-v1.data.per_size_metrics[].width_to_gap_ratio_upper` |
| Dimension consistency, outcome, and evidence grade | `ground-space-series-v1.data` |
| Ratio, splitting, and gap trends | Matching quantities in `finite-size-scaling-v1.data.quantities[]` |

When `Delta > 0`, the assembler independently replays
`delta / Delta` and rejects a mismatch beyond its tight recorded
floating-point tolerance. This is a validation guard; the bound source value
remains authoritative.

### Per-size records

Each record contains at least:

```text
size_id
L1
L2
N_sites
size_metric
size_metric_value
shape_family_id
degeneracy.value
degeneracy.status
splitting
gap
splitting_to_gap_ratio
splitting_to_gap_ratio_upper
ratio_status
source_artifacts
```

Rules:

- If `Delta` is missing, nonpositive, or unsupported because the first
  excluded state is absent, the ratio value is null and the corresponding
  non-positive-evidence availability status is explicit.
- For `q = 1`, the internal-multiplet ratio is `NOT_APPLICABLE`. A displayed
  zero must not be used as evidence for a degenerate ground space.
- Preserve a conservative upper bound when one exists; do not substitute a
  central value.
- Do not include the complete energy list, all residuals, all quantum numbers,
  or the complete spectrum criterion table in the concise artifact or
  Markdown.

### Ground-state size dependence

Use `shortest_noncontractible_cycle` as the preferred physical size metric
when present. Keep shape families separate unless the validated finite-size
artifact explicitly records `JOINT_EXPLICIT_MODEL`.

Report only the ordered `q` sequence, dimension consistency, ordered ratio
sequence, trend or extrapolation status, and compact limitations. A selected
fit, thermodynamic estimate, or confidence interval may be reported only when
it is supplied by the validated finite-size parent. Never average degeneracy
across sizes. Never invent a fit when the source says `INSUFFICIENT_DATA` or
`TREND_ONLY`, or when the required residual degrees of freedom are absent.

## Modular projection

The registered route may provide S only, T only, both through compatible
parents, or neither. The summary records the resulting availability without
forcing another route.

Simultaneous S and T are accepted only when a passing `validation-report-v1`
contains exactly one `modular_s_t_basis_compatibility_v1` check. Its observation
must name the exact `modular-data-series-v1`, S parents, T parents, and each
per-size S-record/T-candidate ledger, including every candidate's shared
permutation, comparison mode, and alignment-receipt ID, under the
`shared_anyon_labeling_and_single_global_t_phase_v1` contract. The assembler
replays that ledger against the series. A missing, duplicated, unresolved, or
mismatched check fails closed; matching local IDs alone never establish a
shared anyon basis.

### Modular S

Prefer `modular-s-v2`. For every valid branch pair, use
`data.matrix_records.blind_convention_aligned.matrix` as the primary displayed
S, and retain the branch-pair ID, matrix role, alignment receipt, quality
evaluation, and quality status.

- Exactly one blind-valid surviving branch is `AVAILABLE`.
- Multiple blind-valid surviving branches are all reported as `AMBIGUOUS`.
- A Loewdin, polar, or other conditioned matrix must not silently replace the
  raw or blind-aligned S. Such a matrix may be referenced only as
  `DIAGNOSTIC_ONLY`.
- If only `modular-s-v1` exists, retain its result matrix, gauge record, source
  version, and quality status. Do not claim v2 branchwise fusion support.

### Modular T

Read every entry in `modular-t-v1.data.admissible_candidates[]`. Each summary
candidate retains:

```text
candidate_id
matrix
vacuum_label_status
common_phase_status
source_artifact
```

Also retain the artifact outcome `UNIQUELY_IDENTIFIED`, `AMBIGUOUS`, or
`UNRESOLVED`. An ambiguous outcome reports every admissible candidate. Do not
choose the candidate nearest a known matrix, remove a common phase without a
recorded convention, or claim a unique T while its common phase, vacuum, or
shared anyon labels remain unresolved. Projective or relative information is
identified as such.

### Fusion rules

Use `modular-s-v2.data.verlinde_branches[]`. A branch is primary fusion data
only when:

- `branch_status = SURVIVES`;
- `evaluated_matrix_role = blind_convention_aligned`;
- the vacuum denominator is safe;
- recorded nearest-integer, imaginary-residual, and negative-leakage checks
  satisfy their policies;
- `identity_object` is present;
- associativity and conjugation consistency are `PASS`; and
- commutativity is `PASS` when required by the registered setting.

Retain the branch ID, vacuum index, identity object, already validated rounded
fusion table, conjugation map, canonical fusion-ring isomorphism class,
finite-size quality grade, and validation metrics and thresholds. The summary
assembler never rounds a fusion table itself.

One surviving isomorphism class is `AVAILABLE`. If several branches share
that class, retain all branch IDs and the common class. Several non-isomorphic
surviving classes are `AMBIGUOUS` and all classes remain visible.
Conditioned-only survivors are `DIAGNOSTIC_ONLY`. No valid survivor is
`UNAVAILABLE` or `UNRESOLVED` with a machine-readable reason.

## Modular size dependence

`modular-data-series-v1` contains per-size records, S comparisons, T
comparisons, fusion comparisons, size metric, shape-family handling, outcome,
and limitations. One size is valid input but every cross-size comparison is
`INSUFFICIENT_DATA`.

Formal repository closure requires exactly one direct
`ground-space-series-v1` parent. Every record's size ID, shape family, site
count, and size metric must exactly project that parent's size point. If any T
evidence is present, closure also requires exactly one passing
`validation-report-v1` parent with exactly one
`modular_t_candidate_alignment_v1` check. That check binds the alignment
contract, exact typed T-parent IDs, the complete per-size candidate ledger, the
tie tolerance, and the exact comparison and unresolved-pair ledgers; every
candidate's `alignment_receipt_id` must equal the report artifact ID. All
direct parent schemas, paths, hashes, envelope snapshots, and nested series
closures are validated before numerical replay. Changing the tolerance while
shrinking the tied-candidate inventory therefore fails receipt replay even if
the edited series remains internally self-consistent.

For S:

- compare only equal-dimensional blind-aligned matrices;
- retain every `(matrix_role, branch_id)` pair, including multiple valid
  branches with the same role, and compare their full cross-size Cartesian
  inventory;
- use only recorded reversible anyon-label permutations and unit phases;
- keep blind-aligned and conditioned comparisons separate;
- record each gauge and pairwise normalized Frobenius distance; and
- do not fit individual matrix entries to a thermodynamic limit.

For T:

- apply the same validated anyon-label permutation shared by S and T;
- bind each candidate permutation and mode to a nonempty alignment-receipt ID;
- compare directly when the common phase is identified;
- for an allowed projective comparison, remove at most one recorded common
  unit-modulus scalar;
- retain all tied candidate correspondences; and
- return `UNRESOLVED` when no shared labeling or validated projective
  convention exists.

Independent row and column phases are forbidden for T comparison.
Repository-aware validation loads the typed S/T parents, replays every matrix,
gauge, phase, distance, and alignment record, enumerates the full compatible
candidate-pair search, and requires the emitted comparison set to equal all
best ties within the recorded tolerance. The series cannot introduce its own
permutation, mode, receipt, physical-size metadata, or reduced tie inventory.

Fusion data are compared by `fusion_ring_isomorphism_class`, never by raw
table indices. Report the classes at each size, omitted sizes and reasons, and
one of `STABLE`, `AMBIGUOUS`, `INCONSISTENT`, or `INSUFFICIENT_DATA`. Do not
average fusion coefficients or reinterpret an ambiguous branch as stable.

## Concise Markdown and rendering receipt

The Markdown scientific structure is exactly:

```markdown
# Numerical Validation Summary

## Run metadata

## 1. Ground-state degeneracy

### Per-size results

### Size dependence

## 2. Modular data

### Per-size S and T

### Fusion rules

### Size dependence

## Availability and limitations
```

The renderer must not add single-particle-band, local-indistinguishability,
twist-flow, entropy, MES, TEE, criterion-table, claim-ledger,
missing-data-ledger, artifact-ledger, benchmark, or phase-identification
sections.

JSON retains full precision. Complex matrices render deterministically with
their role, branch or candidate ID, and status adjacent. A matrix or other
value over the inline budget is written under `outputs/summary/payloads/` with
its shape and hash; it is never silently truncated.

`numerical-summary-rendering-receipt-v1` binds the source summary artifact ID,
path, and hash; renderer and template source hashes; output Markdown path,
hash, and byte count; deterministic ordering policy; external payload paths
and hashes; language; and objective-language lint result. It must not overload
a comprehensive-report receipt with fabricated criterion IDs or row counts.

## Lifecycle and implementation boundary

Summary assembly, rendering, validation, replay, and export never clear the
workspace. Cleanup belongs only to the locked fresh top-level calculation
boundary and occurs once before model snapshot and run creation. A user must
copy or export desired output before a later fresh calculation replaces the
disposable `lattice_numerics/work/` tree.

This contract describes projection and presentation after validated typed
parents exist. It does not promote a scientific producer. The current ED
eigensolver, state reconstruction, MES optimizer, raw Modular S and T
producers, Modular route selector, and composite diagnosis remain
`specification_only`. Callable summary, comparison, validation, and rendering
helpers cannot make an end-to-end production calculation available or convert
missing scientific evidence into reported data.
