# ADR 0002 — Candidate search: authority, feedback and diversity under the exact verifier

**Audience:** scientific search designers and verifier authors
**Status:** accepted; **enclosed and refined by [ADR 0007](0007-discovery-engine.md)
(coupled search+verify) and [ADR 0008](0008-layered-search-tooling-assurance.md)
(layered L0–L3 search, entry points, tooling ladder)**
The later ring-enumerator decision restricts completeness claims to mechanical,
replayed producers; it does not ban heuristic runtime AI proposals. Main-agent
control is required, while a permanent specialized proposer remains
experimental (`docs/design/agentic-theory-control-and-proposal-experiments.md`).
**Purpose:** fix how candidate search relates to the exact verifier

This record fixes the authority, feedback and diversity choices for the
candidate-search experiment, planned after the first based-ring verifier works
end to end. Normative content lives in the
[candidate search design](../CANDIDATE_SEARCH_DESIGN.md) and the
[constitution](../PROJECT_CONSTITUTION.md); this ADR records the decision and its
rationale.

## Context

The project proposes candidates by whatever method is scientifically useful —
enumeration, construction, stochastic or program-guided search, human insight —
and none of them issues a verdict; authority comes only from the released exact
verifier ([constitution](../PROJECT_CONSTITUTION.md)). This record fixes how such
a search relates to the verifier and to the durable record, so that a search
experiment serves the project's purpose: to discover and exactly decide candidate
theories, and to preserve every proof, refutation and open question.

## Decision

1. **Search proposes; the released verifier decides; consistency is never
   scored.** Search may propose fusion rings, witness data, construction
   parameters, or the ordering and gauge choices that drive the exact solver.
   Every proposal is decided by the released verifier as a hard
   `PROVED`/`DISPROVED` gate. There is no soft "consistency score": search chooses
   what to try and in what order, never how consistent an object is.
   [Decision 1's binary `PROVED`/`DISPROVED` gate is superseded by ADR 0011 D2:
   the verifier is a CLASSIFIER; `DISPROVED` = inconsistent-only, and every
   self-consistent object is classified, never rejected.]

2. **Checks run cheapest-exact-first, and every check is a recorded result.** A
   proposal is checked against the based-ring profile (integer arithmetic) before
   the fusion-category profile (number-field pentagon and hexagon) before the
   formal-kernel layer — sensible use of an expensive verifier. Each check that
   runs produces a durable scoped claim at its assurance level, so a candidate
   that passes based-ring and fails fusion-category holds two real results. The
   check order follows the credibility-grading lanes, which record what was
   established at each level; grading is the project's epistemic ladder, and search
   rides it rather than reducing it to a way to rank candidates.

3. **The verifier's counterexample is the search signal.** A refuted proposal
   returns its localized counterexample — the failed equation and its nonzero
   residue — or its obstruction certificate to the proposer, guiding the next
   proposal. Feedback is a rich, exact signal even though the verdict is binary;
   it never softens the refutation. No soft score is needed to make search
   informative.

4. **A proof and a refutation are both scientific yield; the archive is
   inclusion-only.** A candidate the verifier decides is a result whether
   `PROVED` (a consistent object) or `DISPROVED` (a refutation with its
   counterexample or obstruction certificate). Accepted, refuted and unresolved
   candidates are all preserved in the inclusion-only proposal archive with their
   verdict and exact evidence. Search maps the space of decided candidates; a
   refutation is a theorem, and the record keeps it as one.

5. **Diversity spans consistent objects and obstructions.** Retained results are
   keyed by exact invariants — rank, Frobenius–Perron dimension, Galois orbit, and
   for refutations the obstruction type — so search explores distinct consistent
   families and distinct failure modes alike. A newly characterised obstruction is
   itself a discovery target. A refutation constrains later search only within its
   certified scope — its presentation and any certified-equivalent one; steering
   away from merely similar candidates is a proposal heuristic, not a proven
   exclusion.

6. **A concrete refutation is a search output; global non-existence is not.** The
   `DISPROVED` of a supplied candidate is a valid, valuable result. That a bounded
   search found nothing never establishes that a fusion ring has no
   categorification: that global claim requires the checked coverage certificate
   of the completion-problem contract
   ([theory](../THEORY_AND_REALIZATION_CONTRACTS.md) §5).

## Boundaries

- No proposal signal — an LLM's judgement, model agreement, or a search score —
  ever enters a verdict or a claim's grade. Such signals live only in the proposal
  layer.
- Search never proposes how consistent an object is: the object's validity is
  decided by the fixed constructor and the verifier, and a refuted candidate is
  kept as a result, never discarded.
- The concrete search harness — how proposals are generated and how the
  invariant-keyed archive is maintained — is deferred until a real workload shapes
  it.

## Consequences

The candidate-search experiment is governed by the five decisions above. The
harness details — how proposals are generated, how the invariant-keyed archive is
maintained, model configuration — are deferred until the based-ring verifier
exists and a real workload can shape them, per ADR
[0001](0001-design-review.md) D1.

## Revisit trigger

Reopen after the first based-ring verifier runs end to end and a candidate-search
experiment is attempted, or if a proposed object class has no exact invariant
suitable for the diversity key.
