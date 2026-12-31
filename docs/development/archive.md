# Archive

[autoTQFT](../../README.md) · [Contents](../README.md) · [Development](../DEVELOPMENT.md)

The [decision index](../decisions/README.md) records which proposals were
accepted or superseded. The [report index](../reports/README.md) covers
research results and their limitations. The selected studies below describe
the software and inputs available at the time of each study.

- [Category research](#category-research)
- [Model proposals and comparison](#model-proposals-and-comparison)
- [Lattice definitions](#lattice-definitions)
- [Numerical studies](#numerical-studies)
- [Symbolic calculations](#symbolic-calculations)
- [Software and documentation reviews](#software-and-documentation-reviews)

## Category research

Two reports reference scripts that have since been retired. The external
input review used the [scalar verifier](https://github.com/TanTsiChen/autoTQFT/blob/510658d9a269f1feb2b90ad17332b1387e988ca4/prototype/autotqft/verification/closed_scalar.py)
and [bridge calculation](https://github.com/TanTsiChen/autoTQFT/blob/510658d9a269f1feb2b90ad17332b1387e988ca4/prototype/external_a1_exact_presentation_bridge_decision.py)
at `510658d9`. The lattice handoff report includes an
[exporter](https://github.com/TanTsiChen/autoTQFT/blob/9fc7f8b03a0c878a37d0950288a831b4d25eecaa/prototype/autotqft/lattice/target_handoff_example.py)
at `9fc7f8b03`.

- Category data — [Search campaign review](../reports/theory-search-campaign-review-2026-09-22.md) · [Matrix inputs](../reports/theory-matrix-fullchain-receiving-2026-09-21.md) · [Consumers of complete data](../reports/theory-category-consumer-boundary-2026-09-22.md)
- Physical targets — [Interpretation and external inputs](../reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md) · [Lattice handoff](../reports/category-target-lattice-handoff-2026-09-07.md) · [Category program output](../reports/category-program-proposal-handoff-2026-09-08.md)
- [Rank-one fixture and retired replay format](../../prototype/fixtures/rank_one_braided_replay/README.md)

## Model proposals and comparison

Earlier studies of how proposals reached the numerical and comparison agents.

- Proposals — [Model inventory](../reports/lattice-proposer-model-inventory-2026-09-20.md) · [Honeycomb model](../reports/honeycomb-proposal-and-numerical-role-2026-09-08.md) · [An open search](../reports/open-lattice-research-and-scoped-stop-2026-09-09.md)
- Independent checks — [Proposal revision](../reports/proposal-check-feedback-and-revision-2026-09-09.md) · [Comparison with a target](../reports/target-comparison-and-proposer-feedback-2026-09-08.md) · [Follow-up calculations](../reports/integrated-research-episode-2026-09-09.md)
- Changes in method — [Construction method](../reports/lattice-method-evolution-2026-09-21.md) · [New numerical evidence](../reports/lattice-construction-and-numerical-continuation-2026-09-22.md)
- Design reviews — [Early realization design](../reports/early-realization-design-preservation-audit-2026-09-04.md) · [Targets and observables](../reports/lattice-target-observable-boundaries-2026-09-07.md)

## Lattice definitions

The [v2 examples](lattice.md#worked-definitions) are the starting point for current models. Earlier drafts and conversion studies record how the format evolved.

- Earlier definitions — [Square lattice](../design/examples/square-lattice-model.md) · [Honeycomb lattice](../design/examples/honeycomb-lattice-model.md) · [Edge qubits](../design/examples/edge-qubit-family.md) · [Binary cell](../design/examples/binary-cell-model.md)
- Design candidates — [Fermion conversion](../design/examples/honeycomb-fermion-conversion.md) · [Square lattice couplings](../design/examples/square-lattice-coupling-definition.md) · [Reference cells](../design/examples/reference-cell-supports.md) · [Local actions](../design/examples/local-action-boundary-cases.md)
- Input requirements — [Numerical consumers](../design/lattice-contract-consumer-requirements.md) · [Input tests](../reports/lattice-contract-input-and-consumer-probes-2026-09-04.md) · [Draft walkthrough](../reports/lattice-contract-draft-walkthrough-2026-09-04.md) · [TeNPy and ALPS review](../reports/lattice-coupling-package-design-review-2026-09-05.md)
- Implementation reviews — [Operator action](../reports/lattice-contract-semantic-closure-review-2026-09-07.md) · [Interpreter](../reports/lattice-interpreter-consumer-review-2026-09-07.md) · [ED conformance](../reports/lattice-ed-input-conformance-2026-09-07.md)

## Numerical studies

The [current numerical guide](numerics.md) covers new calculations and recovery of earlier ones.

- Early reviews — [Contract and ED](../reports/lattice-contract-ed-review-2026-09-04.md) · [ED execution](../reports/lattice-ed-fork-execution-review-2026-09-04.md) · [Observables](../reports/numerical-observable-capability-audit-2026-09-07.md) · [Initial inventory](../design/lattice-verifiables.md)
- Execution — [Persistent jobs](../reports/numerical-execution-backend-qualification-2026-09-09.md) · [Agent integration](../reports/numerical-execution-integration-2026-09-09.md) · [Partial spectra](../reports/partial-spectrum-study-integration-2026-09-09.md)
- Finite systems — [ED and MPS checks](../reports/numerical-ed-mps-developer-closeout-2026-09-22.md) · [Modular evidence](../reports/numerical-finite-modular-consumer-2026-09-21.md) · [MPS coordinates](../reports/fullchain-mps-coordinate-receiving-2026-09-22.md) · [Energy variance](../reports/numerical-energy-variance-execution-handoff-2026-09-22.md)

## Symbolic calculations

The [current design](../design/symbolic-study.md) treats symbolic calculations as an optional part of lattice construction.

- Initial design — [Requirements](../design/symbolic-study-prd.md) · [Phase plan](../design/symbolic-study-phases-2-4.md) · [Julia implementation decision](../decisions/0056-julia-backed-symbolic-research.md)
- Calculations — [Initial checks](../reports/symbolic-study-phase1-qualification-2026-09-11.md) · [Continuation](../reports/symbolic-study-phases-2-4-qualification-2026-09-12.md) · [Independent review](../reports/symbolic-receiving-review-2026-09-12.md) · [Numerical use](../reports/symbolic-phases-2-4-receiving-2026-09-14.md)
- Changes in scope — [Scientific review](../reports/symbolic-scientific-design-audit-2026-09-14.md) · [Retirement of the earlier implementation](../reports/general-symbolic-research-contraction-2026-09-14.md)

## Software and documentation reviews

Earlier integration and maintenance decisions are recorded here with their original scope.

- Agent integration — [DeepSeek Harness test](../reports/dsh-mvp-e2e-2026-09-06.md) · [Model authoring pilot](../reports/local-codex-auth-lattice-pilot-2026-09-08.md)
- Development — [Documentation inventory](../reports/active-documentation-inventory-2026-09-24.md) · [Reconstruction proposals](../reports/theory-joint-reconstruction-recommendations-2026-10-03.md) · [Theory implementation review](../reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
