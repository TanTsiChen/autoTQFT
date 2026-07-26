# ADR 0007 — The discovery engine: coupled search-and-verify

**Audience:** search, verifier and knowledge-base designers; scientific leads
**Status:** accepted (design baseline; refined during implementation)
§3's fixed LLM/ML division of labour is superseded: mechanical replay owns
completeness, one main agent owns strategic control, and the placement and
representation of heuristic AI proposal remain experimental
(`docs/design/agentic-theory-control-and-proposal-experiments.md`). §1/§4's
coupled search↔verify architecture remains governing (cited by ROADMAP I.e).
**Purpose:** fix the goal-derived architecture of the discovery engine — what the
project searches and verifies, and how search and verification couple

## Context

The scientific goal is to **search for and verify consistent TQFTs (known and
unknown), and on that basis search for and verify their physical realizations
(known and unknown)** — a certified catalog of (TQFT, realization) pairs, with
discovery. The categorical checkers and the categorification solver are a narrow
start. Deriving the architecture *from the goal* shows what is actually required
and how the pieces couple. This ADR fixes that, before any search/verifier build.

## Decision

### 1. The goal is two coupled search+verify loops

- **Loop 1 — consistent TQFTs:** search + verify the *objects* (a UMTC + chiral
  central charge `c`, per [ADR 0004](0004-tqft-boundary-and-realizations.md)),
  known and unknown.
- **Loop 2 — physical realizations:** for each verified object, search + verify a
  lattice / action *realization*, known and unknown.

Loop 2 sits on Loop 1.

### 2. What the verifier must do — beyond membership

The verifier is **not** a fixed-profile membership checker. The goal requires it
to certify, over the *complete* scope:

- **R2 consistency** — the axioms (pentagon / hexagon / modularity);
- **R3 identity / equivalence** — is a candidate *new*, or equivalent to a known
  object? Without it, "an unknown TQFT" is undefined and no catalog can form;
- **R4 completeness** — all objects of a slot found, or a non-existence certificate;
- **R5 characterization** — the full invariant set and relationships / constructions;
- **R7 realization** — a lattice's IR is the object (exact bridge / numerics+EFT).

Membership (R2, and only multiplicity-free at that) is a small corner. **R3 is the
linchpin**: it is the join key that couples the two loops and the catalog
([ADR 0005](0005-realization-production-topology.md)).

### 3. Search is LLM + traditional ML, by division of labour

- **LLM — structure / knowledge / reasoning:** proposes the *form* of a candidate
  (which fusion ring, construction, ansatz, realization), uses the literature, and
  reads feedback to adapt the search *direction*. It proposes *what to verify and
  how to build it*, not numbers.
- **Traditional ML / numerics — quantitative solving:** within the LLM's proposed
  structure, finds the actual F/R symbols (numerical solve + exact reconstruction)
  or Hamiltonian parameters (DMRG / RL in the loop), and supplies a fitness.

Tuned per sub-space: discrete fusion rings (enumeration + LLM + ML pruning); the
continuous F/R variety (numerical + exact reconstruction); physical Hamiltonians
(numerics + LLM physical ansatz / the paradigm kernels of ADR 0004 §5).

### 4. Search and verification are coupled through the verifier

- The verifier's **rich output is the search signal**: a localized
  counterexample / residue is both the **ML fitness** (a distance-to-consistency
  to minimise) and the **LLM reasoning input** (which axiom failed, where). So the
  verifier must emit *rich feedback*, not a bare yes/no.
- **R3** supplies novelty, deduplication and diversity (MAP-Elites keyed by object
  identity).

**Therefore search quality is bounded by verifier quality** — a binary,
identity-blind verifier yields a weak search. The "solver" and "verifier"
directions are one coupled system, not two.

### 5. Rigor invariant

Every LLM and ML proposal is **untrusted** (hallucination, numerical error). The
verifier — exact, eventually Lean — is the sole trust anchor and gates everything
(propose / verify, [ADR 0006](0006-verification-engine.md)). Search affects
coverage and speed, **never** correctness.

## Consequences

- **Priorities follow from the requirements.** R3 (identity / equivalence) is the
  linchpin and the immediate deepening; then completeness (R4), full scope
  (multiplicity), and characterization (R5); the realization loop (R6–R8) and the
  LLM/ML search integration build on a feedback-rich, identity-aware verifier.
- **The verifier is inside the search loop** (fitness + gating + novelty), not
  downstream of it. Deepening the verifier is prerequisite to an effective search
  — which unifies the two directions.
- **The realization loop is the primary product** (ADR 0004/0005, ADR 0006 §6) but
  depends on Loop 1's verified objects; it is not rushed ahead of a solid object
  engine.

## Left to implementation

- R3: the concrete UMTC equivalence / identity algorithm (invariants + a canonical
  form);
- the rich-feedback schema the verifier emits to the search;
- the LLM/ML search interface (proposal + claim + strategy) with the verifier
  residue as fitness;
- multiplicity and the deeper (Galois / Cauchy) obstructions.

## Revisit trigger

When R3 lands, when the first LLM/ML search loop is prototyped, or when the
realization loop begins.
