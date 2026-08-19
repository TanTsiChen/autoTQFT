# Criterion Record Contract

## Purpose

A criterion record is a reusable child record that evaluates one question
against bound source artifacts. It is embedded in an
`observable-diagnostic-v1` artifact and is not itself an artifact envelope.
Evaluation never modifies a source artifact, replaces a matrix, selects a
state, or resolves a physical branch from a benchmark or candidate topology.

## Stable identity and ownership

Every record uses a stable `criterion_id`, a `criterion_version`, an
`observable_id`, and a `suite_id`. The enclosing observable diagnostic owns
the `suite_version`. The ID, version, type, phase, and owning suite must agree
with `criterion_registry.toml`. Each emitted suite contains every registered
criterion exactly once; an omitted calculation is represented by a record,
not by omission.

## Criterion types

The allowed types are:

| Type | Role |
| --- | --- |
| `STRUCTURAL` | Readability, shape, provenance, exact mapping, formula replay, or another artifact-validity condition |
| `NUMERICAL_QUALITY` | A recomputable numerical metric compared with a declared threshold |
| `EVIDENCE_AVAILABILITY` | Whether the required sizes, states, cuts, paths, samples, or parent capabilities exist |
| `DESCRIPTIVE` | A raw or derived quantity that has no universal pass/fail threshold |
| `INTERPRETATION` | A mechanically bounded branch, uniqueness, algebraic, or physical-label question |
| `BENCHMARK` | A post-seal numerical comparison against an explicitly selected oracle |
| `REPRODUCIBILITY` | Source, implementation, schema, seal, payload, validator, or rerun evidence |

Only a structural failure may invalidate the corresponding raw artifact
envelope. Other failures remain criterion-local unless a separately registered
claim rule names them as contradiction evidence.

## Criterion statuses

The allowed statuses are:

| Status | Meaning |
| --- | --- |
| `PASS` | The required data are sufficient and the declared comparison passes |
| `FAIL` | The required data are sufficient and the declared comparison fails |
| `REPORTED` | A descriptive value is reported without a fabricated threshold |
| `INSUFFICIENT_DATA` | A known count, coverage, or sampling requirement is not met |
| `NOT_EVALUATED` | The applicable computation was not executed in this run |
| `NOT_APPLICABLE` | Verified model, method, geometry, or symmetry facts make the criterion inapplicable |
| `UNRESOLVED` | Evaluation was attempted, but numerical conditioning or branch/input ambiguity prevents a unique result |

Missing data must never produce `FAIL`. `FAIL` requires a computed result, a
declared threshold or exact rule, and a reproducible comparison. A scalar with
no threshold is `REPORTED`. Branch ambiguity is `UNRESOLVED`, not a selected
answer.

## Required record fields

Every criterion record contains:

```text
criterion_id
criterion_version
observable_id
suite_id
evaluation_phase
criterion_type
scope
question
applicability
data_requirement
status
status_reason
raw_result
derived_result
threshold
comparison
uncertainty
source_artifacts
evidence_scope
limitations
```

`scope` identifies the run, size, cut, branch, path, sample, or other exact
evaluation domain. `question` is objective and must match the registered
criterion definition.

## Applicability and data requirements

`applicability` contains `applicable`, a stable `reason_code`, and the
`evaluated_model_facts` used to decide applicability. A false result requires
`status = NOT_APPLICABLE`.

`data_requirement` contains a required count, observed count, required scope,
and `satisfied`. Counts may be null only when the requirement is not a count.
An applicable but unsatisfied availability requirement produces
`INSUFFICIENT_DATA` unless no attempt was made, in which case it produces
`NOT_EVALUATED`.

## Results, thresholds, and uncertainty

`raw_result` preserves or references the source value. `derived_result`
records only mechanically replayable transformations. Supported result forms
include scalars, complex scalars, vectors, matrices, tables, artifact
references, and text identifiers. Large matrices and tables use payload or
artifact references; rendered reports show a compact representation and the
bound path.

Every record has a threshold object, even when no threshold exists. It records
the threshold kind, value, range or expression, units, comparison operator,
origin, policy ID and version, and source path. Allowed origins are
`GENERIC_POLICY`, `WORKFLOW_CONFIGURATION`, `USER_REQUEST`,
`DERIVED_FROM_UNCERTAINTY`, `MODEL_BENCHMARK_ORACLE`, `EXACT_IDENTITY`, and
`NONE`. `origin = NONE` requires `comparison_operator = NONE` and normally
produces `REPORTED`.

A suite may register an abstract evaluation operator such as
`POLICY_DEFINED`, `COUNT_OR_SCOPE_REQUIREMENT`, `REGISTERED_RULE`, or
`ORACLE_DEFINED`. An emitted criterion never copies that abstract token into
its comparison. It records the concrete replayable operator selected by the
bound policy or rule (`LT`, `LE`, `EQ`, `GE`, `GT`, `WITHIN_RANGE`,
`APPROX_EQUAL`, `IS_TRUE`, `IS_FALSE`, or `EXACT_MATCH`); a descriptive row
uses `NONE`.

Uncertainty may record absolute or relative error, lower and upper bounds,
confidence level, and source. An uncertainty-aware comparison uses the bound
specified by its registered policy, such as an upper splitting or lower gap;
it must not compare only a central value when the policy requires a bound.

## Source binding

Each source reference records `artifact_type`, `artifact_id`, repository-
relative `path`, `sha256`, and either a JSON pointer or payload dataset
locator. Every reported value and every comparison operand must trace to a
bound source or to a deterministic derivation from bound sources. Free-text
scientific results are forbidden.

## Evaluation phases

Blind criteria may depend only on model snapshots, raw scientific artifacts,
validation artifacts, and deterministic policies available before an oracle
is opened. Benchmark criteria require sealed and hashed raw parents and run in
the `post_seal` phase. Candidate-topology documents and benchmark reports are
forbidden in a blind criterion parent chain.

## Envelope and compatibility semantics

An `observable-diagnostic-v1` envelope uses `COMPLETED` when the diagnostic was
successfully assembled and validated, even if individual criteria are
`FAIL`, `INSUFFICIENT_DATA`, or `UNRESOLVED`. Legacy raw statuses remain
unchanged. For example, a legacy Modular-S artifact may retain
`OUTPUT_INVALID` while a child diagnostic independently records successful
construction replay, passing finite-size quality, failing reference-grade
fusion quality, and unresolved vacuum uniqueness.

## V2 state and resolver contract

V1 records and registries are immutable. A v2 record uses
`criterion-record-v2` and preserves the seven projected statuses while also
recording the independent state tuple:

```text
applicability_state: APPLICABLE | NOT_APPLICABLE
execution_state: EXECUTED | NOT_EXECUTED | ATTEMPTED
data_sufficiency_state: SUFFICIENT | INSUFFICIENT | NOT_REQUIRED
evaluation_state: EVALUATED | UNRESOLVED | NOT_REQUESTED
```

The projection from this tuple to the legacy-compatible status is mechanical
and validated. In particular, insufficient evidence, an unexecuted
applicable check, and an attempted but unresolved check remain distinguishable
even if downstream tables show only the projected status.

Each v2 criterion registry entry declares all threshold origins that may be
selected, their exact priority order, whether user/workflow override is
allowed, a policy ID and value path, an abstract comparison mode, a concrete
replay operator, threshold units, a source adapter ID, and an applicability
rule ID. Generic policy paths are absolute dotted paths of the form
`policies.<policy_id>.<field>` into
`lattice_numerics/library/common/conventions/numerical-policies.toml`.
Independent replay resolves the entire path and never infers an operator or
unit from a policy or criterion name.

Source resolution is adapter-bound. An adapter may read only registered
artifact types and emits a receipt for every resolved operand or missing
operand. Applicability is evaluated from verified model, route, symmetry,
dimension, and lifecycle facts through a registered rule; it is not selected
from a model identifier or candidate phase. The source and applicability
vocabularies are closed and validated against
`lattice_numerics/library/common/diagnostics/criterion_registry_v2.toml`.

V2 suite definitions live only under
`lattice_numerics/library/common/diagnostics/suites/v2/`. They form an exact
bijection with the central v2 registry. Every criterion repeats the registry's
version, type, threshold, replay, source, and applicability metadata so a
standalone suite remains auditable; the validator rejects any divergence.
