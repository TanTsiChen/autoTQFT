# Numerical Validation Summary Contract

## Purpose

The numerical-validation summary is the concise, source-bound projection
surfaced for an ordinary lattice-numerics run. It reports two scientific
subjects only:

1. lowest-level multiplicity within numerical tolerance, candidate low-energy manifolds,
   splitting-to-gap ratios, and their size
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

Assembly may finish with `generation_status = COMPLETE`, `PARTIAL`, or
`UNAVAILABLE`. This field describes report accounting, not scientific result
availability or quality. The default Markdown therefore renders it as
`Report status`. A complete report says that availability and quality are
reported below; it does not claim that all requested scientific results are
available. Explicitly accounted resource skips, execution failures, completed
quality failures, and surviving candidate ambiguity can all appear in a
complete report.

## Ground-state projection

Candidate-aware input uses `candidate_manifold_sets` bindings, each carrying
physical `size_id`, `L1`, `L2`, `N_sites`, `size_metric_value`, and
`shape_family_id`. Candidate-specific grounds enter through
`candidate_ground_spaces`. These bind the existing experimental summary v1
additively; historical inputs and immutable diagnostic replay are unchanged.

The historical field name `exact_ground_eigenspace_multiplicity` now denotes
the lowest-level multiplicity within the recorded numerical tolerance, with
`multiplicity_resolution_status` and `multiplicity_tolerance`. Its value is null
when residual intervals or missing low-energy evidence leave the count unresolved.
The default report never presents this numerical count as proof of exact equality.
Each size reports this multiplicity separately from
`candidate_manifolds[].dimension`. A numerically unique lowest eigenvalue can
coexist with an eligible multi-state manifold. Every enumerated candidate,
including rejected or unresolved prefixes, retains its dimension, ratios,
follow-up status, reasons, and exact candidate-set locator. Unresolved coverage
does not erase measurable candidate ratios or authorize primary MES/S.
`enumeration_complete`, `search_scope_complete`, and source-backed enumeration
reasons distinguish an incomplete declared search window from a completed screen
with no eligible candidate. Every row preserves `planned_ground_space_artifact_id`;
`ground_space_artifact_id` is null until an actual matching ground artifact is bound.

Each size also records a normalized `method_family_id`, a nonempty academic
`display_name`, its representation and verified symmetries, and a direct
`method_source`. These must exactly match that size's candidate-set execution
method. Candidate-set validation binds method identity to the spectrum's
implementation and environment. Recorded workflow-plan method evidence remains
with the scientific execution source; a shared free-text method control cannot
replace per-size metadata.

`ground_space_series_branches` contains independent existing v1 series with
one candidate dimension and compatible geometry each. The concise
`candidate_size_dependence` projections never join different dimensions.
`finite_size_scaling_branches` supplies existing scaling artifacts for these
series. Each series declares the scaling artifact as an exact direct parent.
Each scaling artifact seals one `candidate_branch_binding` numerical control
whose value contains `ground_space_series_artifact_id`,
`candidate_manifold_dimension`, and `shape_family_id`. Scaling data points must
match the selected series' physical sizes, scientific parent identities and
quantity values. Missing, reused, cross-dimension or cross-geometry scaling
bindings fail validation. The default report retains each branch's fit,
limiting estimate and confidence interval without recomputing the fit.

For legacy inputs, each per-size record contains finite-system identity, degeneracy,
the splitting-to-gap ratio, an optional conservative upper bound, a status,
and one source reference. Raw splitting and gap values stay in
`ground-space-series-v1`.

The assembler and lightweight validator check a displayed ratio against
`width_to_gap_ratio`. If that source field is absent, they may replay it from
`multiplet_width / edge_excitation_gap` when the denominator is positive.
The conservative bound is checked similarly from the corresponding upper and
lower bounds.

Complete finite-space coverage and validated low-energy coverage may support a
main per-size result. Incomplete or unresolved sector coverage is downgraded
before the candidate dimension is interpreted. For `q = 1`, trusted coverage
and excluded-state evidence give a null concise ratio and optional upper bound
with `NOT_APPLICABLE`; without that evidence the record remains insufficient
or unresolved. A zero ratio must not be presented as evidence for a degenerate
ground space. A missing or nonpositive gap yields a null ratio with
`INSUFFICIENT_DATA` or `UNRESOLVED`.

Ground size dependence stores only its status, physical size metric,
shape-family handling, degeneracy consistency, ratio-trend status, optional
validated fit or estimate, confidence interval, and compact limitations. The
per-size arrays already contain the ordered numerical sequence, so the JSON
does not duplicate it. Bootstrap records, leave-one-out results, model spread,
and complete fit inventories stay in `finite-size-scaling-v1`.
Global count and trend conclusions are suppressed whenever any participating
per-size record lacks enough evidence for a complete comparison.

## Modular projection

Candidate-aware records use `candidate_manifold_results[]`, with one entry per
source candidate and independent `s`, `t`, and `fusion` results. Only a single
candidate branch may also have a flat projection. Every calculation binds its
candidate-specific ground-space identity, including exact parent path and hash.
For S, this identity may be inherited through its separate MES parents; a
redundant direct ground parent is not required. `candidate_lineage_artifacts`
supplies scientific parent bindings needed for in-memory assembly. The CLI
also follows file-backed parents under the repository root, verifies every
SHA-256 and inline document against the file, and uses the same recursive
`candidate_branch_lineage` check as artifact validation. Mixed MES branches,
models, dimensions, or ground-space chains fail.
Fusion binds its actual source S rather than a caller-provided candidate label.
Orphan ground spaces, unassigned results, mixed dimensions, and omitted
candidate entries fail validation. Joint S/T compatibility is branch-specific.

The optional `modular_data_series_branches` input retains independent
dimension-specific v1 series. Candidate-specific Modular route bindings may
refer to the corresponding ground space or its branch series. Unsealed
`binding.follow_up_requests` and caller-supplied Modular candidate labels are
rejected. Every candidate observable instead requires one passed
`candidate_follow_up_state_v1` check in the covering `validation-report-v1`.
Its `observed` object seals `size_id`, `candidate_id`, `dimension`, `observable`
(`s`, `t`, or `fusion`), `evaluation_state`, `result_state`, and `reason_code`.
Each observable stores a direct `state_source` at `/data/checks/i/observed`;
validation replays the entire state triple and branch identity. This applies
to default missing, rejected, resource-limited and failed states as well as
completed results. Operational reasons are never inferred from missing files.
A completed scientific result must agree with the sealed state observation.

For each observable, `evaluation_state` distinguishes `NOT_REQUESTED`,
`NOT_RUN`, `COMPLETED`, and `FAILED`; `result_state` distinguishes `AVAILABLE`,
`AMBIGUOUS`, `QUALITY_CHECK_FAILED`, `UNRESOLVED`, and `NOT_APPLICABLE`.
`reason_code` and direct `evaluation_refs` preserve why a result is absent or
diagnostic. An independent fusion result with `request_state.evaluated = true`
and `outcome = UNAVAILABLE` is always a completed failed calculation, even if
S conventions remain unresolved. A completed scientific quality failure never becomes "not evaluated".
`FAILED` means execution started but stopped before producing a completed
scientific result; its sealed reason is independent of result quality.
Section and overall `COMPLETE/PARTIAL` states derive from complete enumeration,
retained candidate inventories and terminal or explicitly explained follow-up
states. `FOLLOW_UP_NOT_RUN` leaves a request pending. Multiple surviving
candidates, completed quality failures and explicitly recorded execution failures
can form a complete report. Validation replays section, overall and validation-gate
states; numerical ambiguity alone does not imply missing output.
All quality metrics remain accessible through the unchanged scientific source;
no threshold is relaxed and no reference matrix substitutes for a result.

S and T are reported independently. A missing joint S/T compatibility receipt
does not suppress an independently validated matrix; it sets
`joint_st_compatibility = UNRESOLVED` and disables only combined
interpretation.

For each size:

- unique validated S or T keeps its status, stable IDs, and source references;
- ambiguous S retains all branch IDs and source references but no copied
  candidate matrices;
- ambiguous T retains all candidate IDs and source references but no copied
  candidate matrices;
- quality objects and alignment ledgers are reduced to status, quality status,
  stable ID, and source reference; and
- fusion is stored as sparse nonzero rules, one representative rule set per
  established ring isomorphism class and one rule set per unclassified passing
  branch, with dense tables referenced in their parents.

Within each shape family, S and T select their largest available display sizes
independently. Each distinct fusion result likewise selects its own largest
available size when equivalence under relabeling has been established.
Unclassified passing tables retain their own rules at every size and branch;
a null class never groups them or authorizes a larger-size replacement. Other
sizes retain the machine-readable IDs, counts, statuses, and source references
without duplicating classified display data. One T candidate whose
vacuum or phase remains unresolved is `UNRESOLVED`; two or more candidates are
`AMBIGUOUS`.

The optional scientific input `fusion-rules-v1` records numerical fusion
independently of whether its validated S parent uses `modular-s-v1` or
`modular-s-v2`. It binds the exact source matrix and its convention, retains
every declared candidate vacuum and branch, and records denominator safety,
integer, imaginary-part, nonnegativity, identity, commutativity, associativity,
and conjugation checks. Passing branches carry rounded tables; their optional
ring isomorphism class is null when classification has not completed. The
factorial relabeling search currently stops above eight objects. This is an
operational classification limit and does not gate the independent numerical
and algebraic checks, remove valid tables, or imply physical absence. The
assembler validates the algebraic gates before projecting
sparse rules. A source-specific legacy fallback accepts embedded v2 `SURVIVES`
branches on `blind_convention_aligned` with their accepted finite-size grade
and passing quality metrics; an independent result supersedes that fallback
only for the same S source.

`AVAILABLE` means valid fusion tables are available, including unclassified
tables. It does not assert that several unclassified tables are equivalent.
`AMBIGUOUS` preserves multiple established inequivalent surviving classes,
and `UNAVAILABLE` records completed evaluation
without a passing branch. Unresolved conventions, vacua, incomplete enumeration,
or an evaluation not yet performed remain `UNRESOLVED`; missing usable S is
`INSUFFICIENT_DATA`. `NOT_APPLICABLE` requires an explicit physical-method or
request exclusion. Passing only after matrix conditioning remains
`DIAGNOSTIC_ONLY`. No adjusted matrix, benchmark comparison or presentation size
can substitute for a valid primary result. Unresolved sibling branches retain
status and source identities without publishing a final rule set. Each shape
family and distinct valid class keeps its own display size, including a smaller
size when a larger one lacks valid fusion. Every unclassified branch retains
its own source identity and sparse table. Markdown explicitly counts these
tables at each size, states that their equivalence is unresolved, and points
to the complete JSON when the rendering budget omits individual rules.

New fusion records label denominator, integrality, imaginary-part, and
negativity tolerances as `search_control`. These controls govern numerical
validation; they do not define a physical region or justify an absence claim.
The Boolean `data.request_state.applicable` and
`data.request_state.evaluated` fields record what the run requested. They are
not physical-scope controls. Replay accepts historical records lacking
`request_state` through their original six-control representation and original
classification-dependent behavior. The two representations are mutually
exclusive: old request controls cannot accompany or override new request state.
Rebuilding from the validated S parent emits the new representation.

A Modular S matrix is likewise copied only when pairing, conditioning,
transformation replay, alignment replay, and quality checks all pass. The
concise assembler projects recorded rules and does not choose a class by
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

Only the main blind-convention-aligned S matrix, or the explicitly marked
legacy main matrix, participates in concise comparison. Raw overlap,
Lowdin-conditioned, and polar-unitary diagnostic matrices remain in the source
result file.

T comparison records each size's own anyon permutation and their shared
canonical label order. The two permutations may differ. Each is applied to
its own matrix before comparison. Without a validated common canonical order,
cross-size T is `UNRESOLVED` while the independent per-size T results remain
available. The series never invents labels when the shared order is missing.

Direct T comparison removes no phase. Projective comparison may remove one
common unit-modulus scalar and never independent row or column phases.

The series represents an available but unclassified fusion table with a null
entry in `fusion_ring_isomorphism_classes`; known class IDs remain strings.
Per-size fusion stays `AVAILABLE`. Any cross-size class comparison containing
such an entry is `UNRESOLVED`, even when the known subsets intersect. Null is
not a class ID, and matching nulls never establish stability or inconsistency.
An empty list contains no valid class and must be read with `fusion_status`:
missing evidence is `INSUFFICIENT_DATA`, while a bound completed evaluation
without passing branches is `UNAVAILABLE`. Several established classes remain
`AMBIGUOUS` at one size.

New per-size records bind `fusion_source_ids` to exact direct parents of type
`fusion-rules-v1` or legacy `modular-s-v2`. The assembler accepts per-size
`fusion_sources` bindings for independent results and derives their classes
and availability; explicitly supplied class values must match. Legacy
projections can name their embedded S source through `fusion_source_ids`.
Historical series without that field infer fusion provenance only from their
selected S record IDs and actual embedded Verlinde branches. A Modular S v1
parent alone does not establish any fusion class.

The series validator separates S record identity from fusion evidence. It
checks each independent fusion result against the exact S file, model, and
size that it binds, replays the fusion gates, and compares the complete derived
class set and null marker with the series. An independent result supersedes
embedded Verlinde data only for the same S source. Supplied independent fusion
parents cannot be omitted from their size's projection, and a failed result
cannot contribute valid classes. Standalone scalar comparison inputs are
untrusted calculations; they cannot become validated scientific artifacts
without these file bindings.

## Lightweight validation

Schema validation is performed at the artifact boundary. The summary-specific
validator then checks only:

- direct parent type, contained path, content hash, and model snapshot;
- the benchmark and candidate-topology firewall;
- source-registry references used by the projection;
- finiteness and shape of displayed values and matrices;
- ground-state ratio replay;
- passing independent fusion branches or surviving legacy blind-aligned branches;
- exact equality with the canonical nonzero rules regenerated from every
  displayed source table, including pair and output order, with no omitted or
  duplicate pairs or outputs and no changed multiplicities;
- the single-global-phase T constraint; and
- membership of every referenced size in the declared campaign.

It does not recursively replay nested parent chains, require a full identity
on every scalar, require every parent to be used by a locator, recompute all T
ties, or reassemble and compare the entire summary.

## Markdown contract

The high-level Markdown structure is:

```markdown
# Numerical Results Summary

## 1. Ground-state degeneracy

## 2. Modular S and T matrices

## Limitations
```

Metadata appears on three short lines. Candidate-aware ground tables use
Size, Lowest-level multiplicity within numerical tolerance, Candidate low-energy manifold, ratio,
Follow-up calculation, and Numerical method columns. The Modular table adds a
Candidate manifold column. Each candidate has a compact row; method names
remain independent across sizes. Eligibility is separate from whether the
follow-up ran, so a completed calculation or resource-limited skip takes
precedence in presentation without changing the numerical eligibility screen.
Legacy tables retain their readable historical projection.

Default Markdown translates machine status codes into complete plain-language
phrases. It does not expose internal IDs, file-graph terms, source locations,
or raw status codes. It inlines at most one S matrix and one T matrix in total.
An inline matrix additionally requires the sole eligible candidate manifold at
the displayed size and a unique accepted result. Multiple eligible dimensions
retain separate statuses and source matrices in JSON without matrix selection.
Ambiguity is shown as a count while stable IDs remain in JSON. Fusion renders
sparse equations and at most one rule set per distinct result. Modular size
dependence explains comparison with the largest completed size and never dumps
the comparison ledger.

Repeated limitations are aggregated, normal `NOT_APPLICABLE` route results
are not warning text, and at most eight data-relevant limitations are shown.
The hard Markdown limit is 64 KiB; the ordinary eight-size JSON target is 256
KiB and the Markdown target is below 16 KiB. Detailed values that exceed the
inline budget remain in source result files instead of making a scientifically
valid run fail.

## Lifecycle and implementation boundary

Summary assembly, rendering, validation, and explicit receipt generation do
not clear the workspace. Cleanup occurs exactly once at the locked fresh
top-level calculation boundary, with exact-path, symlink, and lock checks.

These projection helpers do not promote an eigensolver, state reconstruction,
MES optimizer, raw Modular producer, or route selector. Missing producer
capability remains missing scientific evidence.
