# 0011 — The verifier is a classifier; scope hierarchy (topological matter ⊋ TQFT ≈ categorifiable ⊋ v1); the Julia/Calcium exact engine

**Status:** accepted
v1 membership of non-unitary objects widened by ADR 0013 D2 (inside the deliverable).
The D5 pseudo-unitarity/UMTC split and bare-`(N,F,R)` non-unitary-MTC claim are
superseded by
[ADR 0017](0017-categorical-profile-separation-and-restart-semantics.md);
the classifier architecture and exact-engine decisions stand. ADR 0024
clarifies that the single authority executes a claim/profile DAG rather than
an unconditional linear ladder.
ADRs 0025 and 0028--0033 further separate construction-family lineage and
novelty from intrinsic classifier invariants. Historical R5 `named-family /
NOVEL` wording below records the original design only; it is not current
product authority.
**Date:** 2026-07-19
**Builds on:** [0004](0004-tqft-boundary-and-realizations.md) (terminal object = (2+1)d UMTC + c), [0006](0006-verification-engine.md) (propose/verify, exact→Lean, no external-DB dependency), [0008](0008-layered-search-tooling-assurance.md) (open typed profile family; tooling ladder), [0009](0009-verifier-scope-and-phased-roadmap.md) (four decisions R2–R5; E-ladder bars), [0010](0010-db-answer-key-closed-loop-and-tower-frontier.md) (DBs as a graded answer key; number-field frontier)

## Context

Executing the DB-answer-key program surfaced two things at once: (1) the exact-arithmetic frontier
(building a primitive-element number field for degree≥3 F-symbol fields) stalls in BOTH sympy and
Sage — it is tool-independent — and (2) a single-profile "is-it-a-UMTC" verifier gives WRONG verdicts
on objects that are self-consistent but of a *different* type (it false-DISPROVED a valid non-unitary
MTC). Both, together with a clarification of what "TQFT" and "categorifiable" mean, force a refinement
of the scope, the verifier's role, the architecture, and the exact engine. These refine — do not
reverse — 0004/0006/0008/0009.

## Decisions

### D1 — Scope is a hierarchy: topological matter ⊋ TQFT ≈ (broadly) categorifiable ⊋ v1

The object space is layered, and the terms are made precise:

- **`topological matter`** (physical) is the broadest set. Its **gapped** members correspond to a
  **TQFT**; its **gapless** members (topological semimetals, the chiral CFT edges of FQH) do **NOT** —
  they are CFTs / other structures. So `topological matter ⊋ TQFT`.
- **`TQFT`** (Atiyah–Segal: a symmetric monoidal functor `Bord_n → Vect`) is, by definition, a
  **categorical object**, and by the **Cobordism Hypothesis** a fully-extended TQFT *is* a
  fully-dualizable object in a symmetric monoidal (∞,n)-category. So **`TQFT ≈ categorifiable`** in the
  broad higher-categorical sense — the project name `autoTQFT` is exactly "classify categorical TQFTs".
- **v1 = fusion/modular 1-category** (Reshetikhin–Turaev / Turaev–Viro) = the **(2+1)d topological-order**
  TQFTs. This is a proper subset: invertible/SPT, higher-dimensional, non-semisimple TQFTs are TQFTs
  but need other/higher categorical frameworks. So **`v1 ⊊ TQFT`**.
- **`theory` vs `model`.** We classify **theories** (mathematical objects). A **model** (a lattice
  Hamiltonian) is a *physical realization* of a theory; `model → theory` is a separate derivation
  (universality), NOT the classifier's job (cf. 0004: the lattice is the primary *realization*, not the
  object). The ceiling is **any mathematically well-defined topological matter and its theory**.

Physical anchors for the regions: intrinsic **topological order (2+1d) → UMTC** (toric code, FQH) =
**v1**; **SPT / invertible → cobordism / group-cohomology** (invertible TQFT); **SET → G-crossed braided**;
**fermionic / TI → spin-cobordism / K-theory**. "Categorifiable" is **region-relative**, not a
fundamental axis.

### D2 — The verifier is a CLASSIFIER over an open profile registry, not a single-profile checker

Because the ceiling is open-ended, the verifier must not hard-code "UMTC" as *the* profile.

- **`DISPROVED` means INCONSISTENT only** — the data fails the axioms of *every* profile (genuinely
  non-categorifiable, e.g. a pentagon/hexagon violation). A self-consistent object of a *different*
  type must be **classified**, never DISPROVED for being off one profile. (The false-DISPROVED of a
  valid non-unitary MTC was the symptom of missing this.)
- **Classification IS R5** (characterisation, 0009) — promote it to the first-class output for
  categorifiable data; do not collapse the ladder to a binary verdict.
- The four-decision contract (R2 consistency / R3 identity / R4 completeness / R5 characterisation) is
  unchanged; R2's consistency gate runs first, then R5 places the object in the type lattice.

### D3 — Layered, framework-agnostic architecture

- **L0 — exact substrate** (framework-agnostic): exact algebraic arithmetic + the Lean apex.
- **L1 — framework registry**: each mathematical framework is a module `{object representation,
  consistency axioms, type lattice, checkers, invariants}`. Adding a framework does NOT touch L0.
- **L2 — classifier**: route typed input → framework → consistency gate (DISPROVED = inconsistent) →
  classify (place in the lattice + compute invariants) → grade (E2/E3/E4) → certificate.
- **L3 — knowledge base**: the classified objects (type + invariants + grade + provenance) — the
  north-star deliverable.
- **L4 — model→theory** (future, separate): the physical realization map; not the classifier.

Design the L1 profile *seam* now (one framework registered), but IMPLEMENT only the current region —
no empty framework stubs (over-engineering). Grading, Lean, and propose/verify are orthogonal to the
framework.

### D4 — The exact engine is Julia/Nemo/Hecke/Calcium (supersedes the sympy-default of 0008)

A layered benchmark decided the L0 substrate on the real frontier: building a primitive-element number
field for a degree-6 casus-irreducibilis F-symbol field STALLS (>200s) in BOTH `sympy.primitive_element`
and Sage's `number_field_elements_from_algebraics` — tool-independent — whereas **Hecke's `compositum`
builds it in ~0.5s and Nemo/Calcium `QQBar` decides `iszero` exactly**. python-flint lacks Calcium/Antic.
So L0 = the **FLINT/Calcium/Hecke stack via Julia/Oscar**. The whole ladder (pentagon → hexagon →
modular) now runs there (`prototype/jl/`), verifying degree≥3 frontier UMTCs the Python pipeline timed
out on. Invariants preserved: **Lean is the sole E4 apex**; the CAS stays **untrusted** (propose/verify);
**sympy is demoted to an independent E3 cross-check oracle**, not deleted. This supersedes the
"sympy default, escalate per wall" tooling framing of 0008 (the per-wall ladder was the right instinct;
the frontier is deeper than any 1-CAS choice — it is the algorithm/library).

### D5 — Current-stage focus: classify the categorifiable region, with CATEGORICAL dimensions

Do the categorifiable region (2+1d, semisimple, multiplicity-free) COMPLETELY and to Lean depth before
adding regions (cheap-first still holds; breadth serves the north-star, per-region rigor is non-negotiable).

- The modular checker must use **categorical dimensions** (read from the F-bubble `[F^{a a* a}_a]_{1,1}`),
  **not** Frobenius–Perron, for the twist / S-matrix / central charge — FP dims are correct only for
  pseudo-unitary categories, and using them false-DISPROVED valid non-unitary MTCs at Vafa.
- The classification tuple for a categorifiable input:
  `rung (fusion → braided → {symmetric | pre-modular | modular}) × {unitary | non-unitary} × {c, rank, number field, Galois orbit, named-family / NOVEL}`.
- The **pseudo-unitary gate** (`d_FP == d_categorical`) cleanly separates **UMTC** (unitary, v1 terminal)
  from **non-unitary MTC** (a valid classified type, outside v1 scope — not DISPROVED).

## Consequences

The DB re-run is reported as a **classification distribution** (types × grades), not a UMTC yes/no count.
`DISPROVED` is reserved for genuine inconsistency, so within categorifiable data it approaches zero. The
scope ceiling in all docs is **"any mathematically well-defined topological matter ↔ its theory"** (NOT
"TQFT", which excludes gapless matter); v1 remains the fusion/modular (topological-order) region, done to
depth first. ADR 0009's roadmap and 0004's object scope are refined accordingly; no direction is reversed.
