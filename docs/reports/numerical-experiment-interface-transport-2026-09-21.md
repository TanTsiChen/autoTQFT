# Numerical experiment interface and repeated transport sources

PR #58 follow-up to `8b3f3f8a`: a closed transport path can revisit the same
retained experiment. Direct measurement worked, but persistent submission
staged that archive repeatedly while retaining only one source entry. C rejected
the unmatched files. The invalid request had already entered the connection
index, so reopening the connection failed too. Both failures were reproduced
before correction. They were execution failures, not silently altered spectra
or transport matrices.

## Correction and naming boundary

`2456bc13` stages each distinct source experiment once. The original ordered
request, including every repeated path point, remains unchanged. A prepared job
must pass the existing `StudyJob` checks before its connection entry is written.
No new transaction, execution owner, state identity or scientific policy is added.

The live interface uses `create_experiment`, `experiment_id` and
`experiment_ids`; MPS initial/excluded/candidate sources and transport/grid
selectors use the corresponding names. Session objects, execution references,
progress, harness calls, maintained instructions and reports use experiment
terminology. An experiment identifies one calculation; selecting a state still
requires its original column/subspace. The C execution job remains distinct.

The original retained `plan`/`plans` fields, resource paths, opaque identifiers
and frozen C stage arguments remain their byte-level contract. The existing
numerical tool boundary exposes current names without accepting old public
aliases. Raw `read` results remain original bytes. This avoids rewriting
scientific evidence or introducing a second archive format. Physical names
and parameter dictionaries are opaque to that presentation change. The exact
boundary is documented in the [numerical input contract](../design/numerical-input.md).

## Qualification

- Two original regressions fail before the fix and pass afterward: an actual
  repeated-source closed path completes through C, preserves direct-measurement
  output and reconnects; invalid frozen inputs leave the accepted connection
  bytes unchanged and the original experiment reconnectable.
- 114 numerical-program and partial-study controls pass, including shared
  scans, sectors, adaptive ED, historical frames, parameter-name preservation
  and rejection of retired public names.
- All 229 affected native execution, MPS, retained-observable and handoff controls
  have passing results: 228 passed the complete run; the remaining migrated
  public-history expectation passed its focused rerun. Original retained
  records keep their original field assertions. ED/MPS precision, warm starts,
  excluded states, candidate MES, TEE, physical actions and semantic tamper
  controls remain exercised.
- TypeScript build passes. All 20 actual DSH composition controls have passing
  results: 19 passed the complete run; a remaining literal JSON request in the
  scripted model fixture was migrated, and both affected historical inline/job
  controls then passed. These are real harness/worker/C executions with scripted
  model responses, not new scientific LLM studies.
- Two original Hu fermion research studies reopen without solving or loading
  states. All 197 original files remain byte-identical. Fresh zero-solve contexts
  expose their historical frames through the renamed interface.
- Source lifecycle, development-gate inventory, gate policy, privacy self-test
  and incremental scan pass; 97 maintained local documentation links resolve.

Scientific-focus review: the change repairs a real execution obstruction and
clarifies an existing concept. Hamiltonians, solver algorithms, double precision,
state selection, physical path ordering, measurement mathematics and the role
of resource estimates are unchanged. The historical read check does not
requalify the original scientific interpretations or repair original data.

## Evidence and lifecycle

`WORK/numerical-experiment-naming-g6gn3p5q` retains the initial reproduction,
focused/native/harness logs, original-file receiving result and publication
record. Source is recoverable through the PR commits. The existing qualified
numerical/DSH environment was reused; no environment or development checkout
copy was created. Ordinary test/staging directories are cleaned by their owning
tests. The historical studies remain at their original protected locations.
The native G0/G1 push result and remote PR identify publication separately from
this local qualification and subsequent full-chain-owner acceptance.
