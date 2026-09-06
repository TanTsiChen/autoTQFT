# SOS common run integration

This implementation report covers the shared ED/DMRG model/run-config consumer,
structural SOS defaults and reusable agent guidance. It is not a release or a
new larger-lattice precision result. The previous four fixed-model results
remain in [their retained report](2026-09-06-sos-four-model-precision.md).

## Interface and method boundary

The reference contracts were checked against
`hu/lattice-numerics-architecture` at `8cda9f42` and `xiao_update` at
`956ebb0e`. They share model-source normalization, run configuration and
artifact conventions; they do not provide one existing ED/DMRG solver command
for this branch to call. The SOS consumer accepts unchanged common run-config
v2 as `run.toml`/`run.json`, explicit exact Hamiltonian/scope inputs and the
same snapshotted model dependency bundle.

`b2a6afd3` unified complete proof replay and artifact/bracket joins for ordinary
Pauli SDP, complete-particle SOS and spectral SOS. `c21dd336` replaced the stale
per-example default levels with structural selection. Integration also checks
inferred geometry translations against exact terms before using them; explicit
invalid translations are rejected before numerical work. New code remains in
the existing claim-scoped owners. The Python environment descriptor uses the
common envelope's `Project.toml` filename without claiming Julia execution.

The output is an experimental `certified-energy-bound-v1` artifact inside the
unchanged `artifact-base-v1` envelope, hashed exact evidence, and an ED-style
`sos-result-v1` sidecar including timing. No ED/DMRG config or retained result
is overwritten. An optional numerical spectrum needs model, exact operator
and scope bindings. It is opened only after SOS evidence retention, and a
comparison pass is explicitly not a certified two-sided bracket.

## Bounded integration measurements

Disposable integration controls used the exact operators/scopes of three
original examples, test-only normalized model snapshots and declared literal
regression reference estimates. These controls exercised the shared stage and
its fresh exact replay; they do not replace the original retained benchmark
or assert a new independent ED computation. Measurements were made on the
integration working tree following `c21dd336`, with CPython 3.13.3 and the
pinned SOS numerical packages. No expensive fermion precision solve was
repeated; its selected CAR controls match the already retained successful run.

| Model and scope | Auto method | Certified lower bound (decimal approximation) | Difference to numerical reference | Construction + first replay (s) | Export + validation (s) | Total stage (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Heisenberg 3x3, N=4 | spectral SOS multiplier | -3.326233426730 | 2.84512e-7 | 2.498 | 3.323 | 5.839 |
| Honeycomb hard-core 3x2, N=3 | complete particle, dimension 220 | -7.163806468292 | 1.10487e-6 | 3.949 | 11.085 | 15.126 |
| Checkerboard hard-core 4x2, N=2 | complete particle, dimension 120 | -4.090179012848 | 1.13647e-6 | 0.666 | 1.794 | 2.523 |

Timings are single-run observations. Total includes preparation and retention,
through result assembly before final sidecar I/O. Export timing includes
independent reopening and the bridge's complete replay, so it is not the same
measurement as the constructor's core time. The checkerboard complete sector
is materially cheaper than its previous 1321-second quadratic construction;
this is a different, stronger proof formulation, not an iteration speedup at
the same local hierarchy.

Two unseen small operators (an open spin graph and an irregular XXZ/hopping
operator) also exercised automatic construction, exact replay and an ED
comparison within 1e-4. A 6x6 Heisenberg preflight reported `4^36` Pauli words
and `binomial(36,18) = 9075135300` sector states, choosing the number-localized
weight-one hierarchy under default budgets. It did not run a 6x6 solve or
estimate its error.

## Controls and lessons

Focused controls exercise:

- all four default routes, full dimensions and explicit resource selection;
- invalid spatial translations despite periodic geometry metadata;
- shared TOML/model dependency hashes, unchanged config bytes and explicit scope;
- path/symlink containment, fresh output refusal and operational failure records;
- actual CLI planning/execution and ED/DMRG parent-run directories;
- typed spectrum binding, within/outside/missing-reference target status,
  reference access after exact evidence retention, and nonnegative timings;
- all three proof families through common artifacts, tampered bounds,
  wrong scopes (including a valid proof for a different requested run sector),
  unknown schemas, payload hashes and fresh exact replay;
- independent model-term reconstruction and the existing SOS/ED/DMRG controls.

The repository skill is
[`.claude/skills/sos-lattice-energy/SKILL.md`](../../.claude/skills/sos-lattice-energy/SKILL.md).
It teaches dimension estimates, structure before tolerance changes, relaxation
versus repair loss, reuse of matching retained references, exact symmetry and
statistics, complete denominators, cost review points and honest precision
claims. Commands belong to
[Install and operate](../INSTALL_AND_OPERATE.md#sos-common-stage).

The workflow is usable for explicitly resolved supported operators. It remains
a claim-scoped candidate: Markdown-to-operator translation is reviewed input,
new models can require new structural methods, and neither automatic selection
nor these small instances imply 1e-4 precision or scalable full-sector methods
at larger fixed filling.

## Validation outcome

The full exact verifier suite passed after proof-dispatch integration. The
common-run/bridge controls, automatic-method controls, independent model
reconstruction and full six-family SOS/ED/DMRG regression all passed. The
ordinary G0/G1 development gate, including the new CLI boundary registrations,
passed. Vendored contracts match the reference commit byte for byte; changed
Markdown links, environment dependency consistency and skill validation also
passed. The installed Codex skill matches all three repository skill files.
