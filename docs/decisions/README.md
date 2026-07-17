# Decision records (ADRs)

Numbered, immutable records of *why* a design choice was made. Each is `accepted`
unless noted; a material change creates a successor ADR rather than editing an
accepted one.

- [0001 — Design review](0001-design-review.md): the design-review decisions D1–D8.
- [0002 — Candidate search](0002-candidate-search.md): search proposes, the verifier decides; proof and refutation both yield; non-existence needs a certificate.
- [0003 — Pre-ledger persistence](0003-pre-ledger-persistence.md): the first slice uses a migratable pre-ledger store; the full ledger and one-time genesis are deferred.
- [0004 — TQFT boundary and realizations](0004-tqft-boundary-and-realizations.md): the terminal object is a (2+1)d UMTC + chiral central charge `c`; an action is a *presentation* of the object; the lattice is the *primary realization*.
- [0005 — Realization production topology](0005-realization-production-topology.md): the knowledge base is object-spined; parallel discovery streams join at the object; identity (exact) vs realization (numerical) factorization.
- [0006 — Verification engine](0006-verification-engine.md): a solver proposes (untrusted) and a checker certifies (trusted, exact → Lean); a self-implemented certificate cascade graded by trust basis; completeness and highest-credibility are graded, lane-relative "highest-reachable + blocker" targets; no external database is ever a dependency.
- [0007 — Discovery engine](0007-discovery-engine.md): the goal is two coupled search+verify loops (TQFT objects, then realizations); the verifier must go beyond membership to identity/equivalence (R3, the linchpin), completeness and characterization; search is LLM (structure/reasoning) + traditional ML (quantitative solve); search and verification are one coupled system — the verifier's rich feedback is the search's fitness, so search quality is bounded by verifier quality.
- [0008 — Layered search, tooling ladder, assurance refinements](0008-layered-search-tooling-assurance.md): the object is an open typed profile family (UMTC+c = v1 bootstrap, not the definition); the verifier's four decisions (R2/R3/R4/R5) from the axioms; the search is layered L0 (enumerate fusion rings) → L1 (categorify) → L2 (braid) → L3 (invariant index) with three entry points, coupled to the verifier; near-term milestone = reproduce existing low-rank databases; tooling is a pluggable ladder (sympy core, per-wall escalation to Singular/…, untrusted backends); cross-check is dev-stage scaffolding while the encoding common-mode audit is the permanent trust floor.
