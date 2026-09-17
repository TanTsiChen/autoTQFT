# P1-R121 non-launchable claim-applicability contraction

Date: 2026-09-05

## Outcome

P1-R121 removes the unconsumed claim-scoped theory-boundary applicability
candidate. The exact code candidate is
`4c58f4696ed253fda0c6be81235a7a75340065f1`.

Two claim-scoped Python executables containing 1,008 physical source lines and
one 579-line private schema are removed. The current all-entry phase gate loses
only the candidate's lazy imports and two candidate-only CLI commands. No
replacement applicability layer, schema, wrapper, routing framework, or
release mechanism is added. The lifecycle inventory is now 66 `live-core`
plus 604 `claim-scoped` sources: 670 executables and 275,968 physical source
lines. The checkout remains above the P1-R ceilings of 300 executables and
120,000 lines.

The removed files and their SHA-256 digests are:

- `prototype/theory_boundary_claim_applicability_candidate.py`,
  `a0b8229a2ba366b085f02900e801e89e01d09ab1728ee07887c7ef61aaa18f86`;
- `prototype/theory_boundary_claim_applicability_candidate_test.py`,
  `5dd2bbed362a4cb71677c8da62adaad922e730f177e82016c68edceed398fcf9`;
  and
- `prototype/schemas/theory_boundary_claim_applicability_v1_candidate.schema.json`,
  `3d10f3c80bb38fb565e72d1f8d2d0532d2d0089e833f2399279cb3fd4081b221`.

## Scientific boundary

The removed candidate accepted caller-declared claim roots and computed their
registry-relative closure. Its contract explicitly said that typed subject
schemas and deterministic scope compilers were not frozen, so every result was
unconditionally non-launch-ready. Repository-wide reverse-consumer,
dynamic-binding, gate, artifact, and process review found no producer or
consumer outside its own test and the lazy candidate functions in
`theory_boundary_gate.py`.

The actual current phase gate remains the retained all-entry v1 disposition.
It accounts for every registry entry and blocks blind product generation or
genesis release according to the registered open gaps. It still cannot replace
an entry-specific theorem, campaign, replay, or human rule-evolution decision.
Removing the unused candidate therefore changes neither the scientific
proposition nor the fail-closed release boundary.

Existing candidate JSON snapshots are unchanged historical development
evidence. They are not current executable inputs, APIs, released data, or
immutable databases. Any future claim-scoped release applicability mechanism
must be derived from the then-current typed claim and registry boundary rather
than reviving these inactive candidate bytes by default.

## Controls

At exact pre-cut commit
`8d7f9cb8442783bbd9eea89baa6455c127b54bb7`, the removed candidate control,
the retained all-entry gate control, and production-specification control
passed in 0.15, 0.07, and 16.45 seconds respectively, with peak RSS of
34,095,104, 30,982,144, and 42,778,624 bytes and zero swaps.

The pre-cut discovery-campaign control built and validated its campaign, then
failed on stale hard-coded expectations of 63 registry entries and 56
nonretired entries; the exact current registry contains 60 and 53. After those
constants were replaced by independent exact registry accounting, the test
exposed a second stale hard-coded expectation of 73 controls. The final
control now compares the complete sorted registry control set. These were
pre-existing test defects, not scientific or candidate failures and not a
change to `discovery_campaign.py` or registry bytes.

At exact post-cut candidate `4c58f469`, the retained all-entry gate,
discovery-campaign, production-specification, source-lifecycle,
development-gate-inventory, validation-policy, and scientific-reference
controls passed. The focused gate, discovery, and production-specification
runs took 0.09, 0.87, and 16.53 seconds with zero swaps. The complete frozen
safe-copy development gate then passed in 224.70 seconds with 2,812,690,432
bytes peak RSS and zero swaps. It covered the ordinary G0/G1 entries, complete
seven-family symmetry vertical, exact verifier and identity paths, matrix
equivalence, R6_026, Ising, and the fixed Julia/Singular kernels.

## Nonclaims and next work

No category datum, theory status, registry entry, claim applicability, source
truth, verifier predicate, identity, historical result, immutable database,
scientific authority, campaign, release, writer, product, or resume rule
changes.

P1-A continues independently with the preregistered fixed-Z14 shared-
coefficient evaluator differential. P1-R continues between bounded science
nodes through another whole-consumer audit; file count alone remains no
permission for bulk deletion or language migration without a fixed exact
workload and named consumer.
