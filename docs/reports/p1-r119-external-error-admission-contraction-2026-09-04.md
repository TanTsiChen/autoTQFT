# P1-R119 external-error admission contraction

Date: 2026-09-04

## Outcome

P1-R119 removes the unconsumed candidate external-error admission-receipt
prototype. The exact code candidate is
`dd74e4dcfa30bedef19e896ed8c4be2d1e171cf6`.

Two claim-scoped executable sources containing 1,619 physical lines and two
private schemas containing 436 lines are removed. No replacement receipt,
wrapper, schema, framework, writer, or product route is added. The lifecycle
inventory is now 66 `live-core` plus 612 `claim-scoped` sources: 678
executables and 279,575 physical source lines. The checkout remains above the
P1-R ceilings of 300 executables and 120,000 lines.

The removed path-and-content manifest digest is
`c9763f37daffc8b922ddd4711c261cd6cbef79b3a4c84c3821038ec60f2d31d6`.
It covers:

- `prototype/external_error_dossier_admission.py`, SHA-256
  `e4ab6f7fef98d118e27ed2ba2814efd7712bf5177f5151b2b73f63c8448f2406`;
- `prototype/external_error_dossier_admission_test.py`, SHA-256
  `f5f2c5f5e4051eeb78cf46f9cdeccd78e4bc83365b35078069df632583fd5c78`;
- `prototype/schemas/external_error_dossier_admission_receipt_v1_candidate.schema.json`,
  SHA-256
  `e0f88cf7ae4331c38d664152490a6b3ed6c19cb71ae8e25f9c575a901b590469`;
  and
- `prototype/schemas/external_error_human_review_event_v1_candidate.schema.json`,
  SHA-256
  `72eb55133865d6309be144dc587ddda667186a468ea2fa433f881b634356d6e5`.

## Scientific boundary

The removed owner could bind a route-specific replay, a candidate review
event, and explicit blockers into an item-level `OPEN` receipt. Its own
contract denied external-error, record-disposition, release, writer, and
product authority. Repository-wide reverse-consumer, dynamic-path, gate,
registry, artifact, and process review found no current caller or produced
released datum. Its sole executable consumer was its focused test.

The scientific rule is not removed. The retained
`external_error_dossier.py` and its v2 schema still require a precise
source-version/record/field proposition, exact theorem evidence, a distinct
independent replay, exhaustive our-side audits where claimed, passing
controls, and `HUMAN_EXPERT` confirmation. The current GHY source-universe
owner still retains missing and conflicting records as typed unresolved
records. ADRs 0031 and 0045 still require released source inventory,
content/runtime closure, authenticated review, and a five-disposition record
assembler before an external-error or record-disposition claim can exist.

The boundary registry now states this as an open requirement instead of
pointing to an unconsumed candidate mechanism. The dossier-only
`release_admissible` predicate remains explicitly non-evidentiary; a future
release action must implement the minimum boundary actually consumed at that
time.

## Controls

At exact pre-cut commit
`4595b50f1daf53445f316e898af43944ae418392`, the candidate admission control,
retained generic dossier validator, retained GHY source-universe replay, and
boundary-registry control all passed sequentially. They took 1.26, 0.01,
0.09, and 0.66 seconds respectively, with zero swaps. The 3,779-byte
transcript has SHA-256
`690644c25f93a77157f9f385d89d8b9e49a1ce8a3fe9bf1f19b1ed4cb5a7b734`.

After the cut, the retained dossier, GHY source-universe, registry, lifecycle,
development-gate inventory, validation-policy, scientific-reference, and task-
ledger controls passed. The complete clean-safe-copy development gate then
passed from exact candidate `dd74e4dc` in 215.93 seconds with
2,897,903,616 bytes peak RSS and zero swaps. Its 233,361-byte transcript has
SHA-256
`d87cec8002a8359feaac0cc6cea4f0b15c4afb5984714a5333d6859db2e9d7a0`.
It covered all 37 ordinary G0/G1 entries, the seven-family complete symmetry
vertical, matrix equivalence, R6_026, Ising, and the fixed Julia/Singular
kernels.

One earlier safe-copy gate invocation stopped before the independent Julia
canonical-SAT replay because the local environment file had been sourced from
the checkout directory and therefore resolved its depot relative to the wrong
working directory. It reached no candidate-specific scientific failure. The
corrected invocation loaded the local environment from main, rebound the
Julia project to the frozen checkout, and produced the passing gate above.
The excluded 81,458-byte transcript has SHA-256
`e5ccbd2616d0cd0bbec739175deb27472e4bf50fd19963f73a292f76d2445674`.

## Nonclaims and next work

Historical external-error candidates, reports, immutable outputs, and exact
producing revisions remain available. No source claim, external-error verdict,
record disposition, source-universe closure, release, writer, product,
category, novelty, resume, or other scientific authority is added, removed,
or inferred.

P1-A now resumes with the bounded common-algebraic-coefficient-home feasibility
question selected by the Z14 fixed-workload audit. P1-R continues between
bounded science nodes through another whole-consumer review; repository size
alone remains no permission for bulk deletion.
