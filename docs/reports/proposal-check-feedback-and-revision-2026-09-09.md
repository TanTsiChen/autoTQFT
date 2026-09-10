# Independent proposal-check feedback and revision

This report qualifies a bounded proposal/check/revision connection. It uses
the actual category input from the [P0/A episode](category-program-proposal-handoff-2026-09-08.md)
and the already reviewed [honeycomb source](honeycomb-proposal-and-numerical-role-2026-09-08.md).
An experimenter deliberately changed one coupling sign in a new control
proposal. An actual LLM received the independent counterexamples, submitted a
repair, and the repaired model was independently checked again. This is a
transcription-repair qualification, not model discovery, a new constructor or
evidence identifying a topological phase.

The work is on `integration/category-realization-loop`, based on
`dc2f13e35ae19b98032b5b710fbae3b2b04922a4` plus retained working changes. The
external work key `p0b-proposal-check-su_yc890` retains exact pilot source
bindings, original and revised proposals, check reports, the actual session and
`qualification.json`. The source snapshot stayed unchanged throughout the run.
Credentials and machine-local provider configuration are not repository inputs.

## Connection and authority

The existing owners now implement:

```text
retained proposal + independently produced scoped reports
  -> study_handoff check-feedback
  -> fresh lattice-proposer context with bound previous
  -> reasoned response and, when justified, immutable revision
  -> independent check of the new model/source bytes
  -> a fresh checked continuation
```

[`lattice_task`](../../prototype/autotqft/realization/lattice_task.py) checks
report structure and exact model/source correspondence.
[`study_handoff`](../../prototype/autotqft/realization/study_handoff.py) reuses
public category/proposal readers and the existing input catalogue.
[`lattice_program`](../../prototype/autotqft/realization/lattice_program.py)
requires all supplied current checks in a response to `previous`, records
revision lineage and supports byte-preserving reuse of an unchanged formula.
An old report cannot serve as a check of changed candidate bytes. The new
revision's own definition feedback remains usable with its narrower authority.

Reports distinguish definition, source fidelity, physical constraints and
mechanisms, and retain failed, unsupported, unresolved, unperformed and
implementation-failure outcomes. The handoff validates no theorem and assigns
no phase. Checker qualification and selecting adequate check coverage remain
separate responsibilities. The generic live owners do not import the
claim-scoped honeycomb checker. No new proposer tool, physical contract field,
numerical planner or solver was introduced. Numerical continuations still
require both original blind analysis and separate target-aware comparison.

## Actual controlled episode

The historical LLM-authored source/model remains unchanged. The new control
retains its formula but changes `/terms/1/coefficient/multiply/0` from `-1` to
`1`, changing the XX coefficient from `-Jx` to `+Jx`. At the reviewed point
`Jz=1`, `Jx=Jy=1/4`, `hz=1/262144`, the mechanical definition passes but the
independent source-action comparison fails on all twelve selected instances.

For example, in the declared eight-qubit product basis, the all-zero input's
matrix element to `[0,0,0,0,0,1,1,0]` must be `-1/4` but is `+1/4` in the
control. Each failed instance retains its first counterexample; a failed
instance is not reported as a completed all-column comparison. Subsequent
Hermiticity and local-mechanism checks remain `not_checked` in that report.

The first launch stopped before inference because the local package manager
was absent from the process PATH. It is preserved. After correcting that local
environment, a fresh actual-model session completed with 44 tool calls, one
`revise` response to `previous`, and one definition-valid revised submission.
Session-result inspection confirms complete paginated reads of the category,
interpretation, source, model, required check, predecessor and authoring
specifications; the saved read-coverage record distinguishes this from the
model's own reading claim.
It cited the sole required report, identified the exact coefficient defect and
preserved the original formula through `source_resource`. Parsed comparison
confirms this sign is the only scientific change. The model explicitly retained
the mechanism limitations and requested fresh independent checking; its own
definition check was not treated as conformance evidence.

| Retained bytes | SHA-256 |
| --- | --- |
| Shared source formula | `3dabe04c963ab4e0365c5ec2b5aab0e2b55f743e8dfd51c0595437d806aa9a8d` |
| Deliberately defective control model | `d2fc92b9d7b4bfb133a5d854b1a571481f347564d23981bb6a772ae1f854d69b` |
| Actual LLM-revised model | `b94d326193cea0e35e83681123ae26e2ceee1999b9d67d537fab075f062437a3` |

The independent recheck reads the actual submitted revision and the retained
source formula. It compares every Hamiltonian column on shapes `2x2`, `3x2`
and `2x3`, each with all four periodic/open-axis choices: twelve instances,
33,792 columns total, with Hilbert dimensions 256 and 4096. It took about
14.6 seconds in this local observation and performed no eigensolve.

| Check | Revised result and scope |
| --- | --- |
| Mechanical definition | Passed for the supplied instance. |
| Independent source action | Passed on all columns of the twelve instances at the fixed coupling point. No all-size or parameter-family theorem. |
| Hermiticity | Exact finite matrix-element conjugacy passed on the same instances. |
| Local mechanism | The existing exact dimer projections and selected zero-field bulk-loop and short-winding path sums passed. |
| Full finite effective model | `not_checked`: nonzero-field contributions, complete winding/higher-order accounting and a remainder bound are not supplied. |
| Phase | `not_assessed`. |

The CLI then prepares a fresh continuation from that new report and the
reopened revision. A deterministic lattice-role reader reads all 29 resources,
checks their bytes and records a scoped continuation response. This final
reader is a transport qualification, not a second actual LLM decision. The old
failed report is refused as feedback on the new model, while historical inputs
and checks remain available as references. No numerical study or target-aware
comparison was run in this increment.

## Qualification and remaining scope

- 37 focused Python tests pass, including actual tiny action repair, immutable
  history, stale/malformed report refusal, all-required-check accounting,
  unsupported source and injected resource/implementation failures.
- The TypeScript build and all 34 DSH tests pass, including eight actual-CLI
  composition controls with scripted models. The four-state repair independently
  checks `H/E0=2*n_A+5*n_B+3*n_A*n_B`; its category stub is explicitly transport-only.
- Final regression controls additionally permit a revised candidate to cite its
  own definition record without requiring stale predecessor checks. The frozen
  actual pilot only responded to `previous`; it did not exercise that later
  refinement. Both affected DSH composition paths pass on the final code.
- Structural inventories and the ordinary G0/G1 development gate pass.
- Privacy self-tests, the scoped scan, local documentation links and whitespace
  checks pass. Local authentication and runtime settings remain external.

The existing checker applies only to its previously reviewed source bytes;
another formula returns `unsupported`. This result does not qualify general
formula parsing, arbitrary physical constraints, complete effective-model
construction, microscopic diversity, raw-state reanalysis or scientific DB
admission. The [roadmap](../ROADMAP.md) keeps complete research-episode
integration, stronger research tools, broader generality controls and numerical
depth as distinct subsequent work. The
[operating guide](../INSTALL_AND_OPERATE.md#independent-proposal-check-feedback)
gives reproducible interface commands.
