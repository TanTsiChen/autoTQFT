# ADR 0005 — Realization production topology: parallel streams joining at the object

**Audience:** realization authors, search/pipeline and knowledge-base designers
**Status:** accepted (design baseline; refined against real cases during implementation)
**Purpose:** fix how object presentations and lattice realizations are produced, cross-linked, and matched

## Context

[ADR 0004](0004-tqft-boundary-and-realizations.md) fixes the **object** (UMTC + `c`)
as the spine, the **lattice** as the primary realization, and the **action** as a
field-theory *presentation* of the object. It does not say how these are
**produced** or **cross-linked**. This ADR fixes that production topology.

## Decision

### 1. Parallel, bidirectional production; multiple streams join at the object

Objects are discovered by several **independent streams** — the categorical /
theory search (based ring → … → UMTC), the Lagrangian / action search
(K-matrices, Chern–Simons data), and the lattice search. **None is privileged as
"first"; they run in parallel.** All streams **join at the object spine**
(UMTC + `c`), which is the knowledge base's primary key; presentations
(categorical, action) and realizations (lattice) attach to it.
[The parallel-no-first ordering is superseded by ADR 0007 (Loop 2 runs on Loop 1)
and ADR 0013 D4 (realization activates after the theory-complete gate); the
join-at-the-object topology stands.]

### 2. Matching, dedup and consilience happen at the object, never presentation-to-presentation

The object is the **canonical fingerprint**. Actions are **non-unique**
(level–rank duality; K-matrices up to `GL(n, ℤ)` congruence), so "do two actions
agree" is itself a hard equivalence question. All comparison, dedup and
consilience use the **object**, not the action or the lattice Hamiltonian.

### 3. Identity / realization factorization

- Object **identity** is pinned **exactly** by the categorical / action side
  (L1: an action → its topological data is exact algebra; an abelian K-matrix →
  its discriminant form).
- **Realization** is given **numerically** by the lattice (L3).

Therefore numerics **never need to identify the object exactly** (finite size and
precision cannot). They **discriminate among exactly-known candidate objects** —
measuring the invariants that separate look-alikes (`c`, edge) — and **pin the
realization**. Identity comes from the exact side, realization from the numerical
side, and **agreement across the two is the strongest evidence**. This is the
mechanism beneath `EFT_CORROBORATED` / `EFT_DERIVED`
([CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md) §4 L3).

### 4. Bidirectional cross-proposal

- **lattice → object:** for a numerically-characterized lattice, derive its
  effective theory through an audited paradigm kernel (ADR 0004 §5) to identify
  the object (`EFT_DERIVED`). The derivation is non-unique — several paradigms /
  ansätze may apply.
- **object → lattice:** for an object with exact topological data (from the
  categorical / action stream), **reverse-propose** a candidate lattice and verify
  it numerically. The proposal is a search and **may fail**.

### 5. Non-uniqueness of the lattice→object derivation is a structured diagnostic

- Several derivations that agree on the **object** → cross-paradigm consilience
  (stronger).
- Derivations that disagree on the object → a recorded **competing-hypothesis /
  unresolved** state (L3 is defeasible by a new competing hypothesis), resolved by
  more numerics or more discriminating observables.

### 6. Outcome states are first-class (all attach to the object)

| State | Meaning |
|---|---|
| **fully realized + presented** | a lattice (numerically verified) and an action presentation agree on the object — cross-consilient, top grade |
| **realized only** | a lattice realizes the object, but no action presents it (its Lagrangian status is open — not every object is Lagrangian) |
| **presented only** | an object with a categorical / action presentation but no lattice yet — a standing realization target |
| **failed reverse-proposal** | a proposed lattice does not numerically realize the target object — a first-class **refuted** realization attempt |
| **derivation tension** | a lattice's derived object disagrees with its direct numerics, or two paradigms disagree — **unresolved / competing** |

### 7. Rigor asymmetry (recorded)

- **action → object:** exact (L1); **object → reverse-proposed lattice:** a search
  + L3 verification.
- **lattice → object** (numerics): L3; **lattice → action** (EFT derivation):
  `EFT_DERIVED` (L3, modulo the flagged premises).

So the categorical / action stream is good at **exactly enumerating Lagrangian
objects**; the lattice stream is good at **realizing them and connecting to
experiment**. Running both and matching at the object dominates either alone.

## Consequences

- The knowledge base is **object-spined**: the object (UMTC + `c`) is the primary
  key; presentations and realizations are graded claims hanging off it, joined and
  deduped by object identity.
- Search strategy affects coverage and priority, **not** the join key or the
  acceptance standard (consistent with
  [SCIENCE_OVERVIEW.md](../SCIENCE_OVERVIEW.md) "Candidate search" and
  [ADR 0002](0002-candidate-search.md)).
- The strongest evidence for a **realized TQFT** is **cross-stream consilience at
  the object**: a lattice realization whose derived object matches an
  exactly-known (categorical / action) object, discriminating invariants included.

## Revisit trigger

Refine when the first cross-proposal (either direction) is implemented, when a
second discovery stream is added, or when object-identity comparison (UMTC
equivalence) needs a released canonical form.
