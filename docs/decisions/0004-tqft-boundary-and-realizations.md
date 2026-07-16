# ADR 0004 — What autoTQFT calls a TQFT, and how realizations are evidenced

**Audience:** theorists, verifier and realization authors, knowledge-base and grading designers
**Status:** accepted (design baseline; refined against real cases during implementation)
**Purpose:** fix the affirmative TQFT type boundary, the object/realization split, and how each realization route is evidenced and graded

## Context

The project verifies a ladder of categorical structures (based ring → fusion
category → … ) but had no *affirmative* definition of "a TQFT". The existing docs
are right to insist that a TQFT is **typed** and is **not** its categorical input
([SCIENCE_OVERVIEW.md](../SCIENCE_OVERVIEW.md) "From fusion rules to TQFT claims";
[THEORY_AND_REALIZATION_CONTRACTS.md](../THEORY_AND_REALIZATION_CONTRACTS.md) §1–2)
— but they state what a TQFT is **not**, never what **earns** the type, at what
scope, tied to which examples. That gap is the felt fuzziness. This ADR fixes the
affirmative boundary and the realization-evidence structure; it settles a
scientific-scope question raised in design review.

## Decision

### 1. Terminal object and the typed ladder

The terminal scientific object of v1 is a **(2+1)d topological order**. Its
complete algebraic invariant is a **unitary modular tensor category (UMTC)**
together with the **chiral central charge `c`** (the framing / gravitational
anomaly; a UMTC fixes `c` only mod 8).

The pipeline stages are a tower of **necessary conditions**, each a
**distinctly-typed** knowledge object, **none of which is itself a TQFT**:

```text
based ring ⊂ fusion category ⊂ braided fusion category ⊂ UMTC → (2+1)d TQFT
```

`FusionCategoryProfile: PROVED` and `ModularTensorCategoryProfile: PROVED` are
**categorical** statements; they do NOT by themselves assert `TQFT_CONSISTENT`
(restating THEORY §1). A fusion category enters as a **realization input** — a
string-net / Turaev–Viro construction realizes its Drinfeld center `Z(𝒞)`, a
`c = 0` UMTC — not as a TQFT.

### 2. Where the "TQFT" type attaches (two-tier)

- **TQFT object (candidate):** attaches at the **UMTC + `c`** level. A
  profile-qualified UMTC plus its framing/anomaly data determines a (2+1)d TQFT in
  the Reshetikhin–Turaev sense; this categorical object is exact/Lean-reachable
  (grading lane L1).
- **Realized TQFT:** the object **plus at least one checked realization**.
  Realizations are **separate, separately-graded claims about the object**, never
  part of its definition or content identity.
- A concrete **action (Lagrangian) is NOT required** for TQFT-hood. An action is
  one realization route, not the definition. Requiring it would (a) exclude UMTCs
  that are rigorous RT TQFTs with no known Lagrangian, and (b) make type
  membership hinge on the generally **undecidable** "admits an action" — fatal for
  an automated, verifiable database.

### 3. Realizations: two complementary routes

The two routes are a **lattice (Hamiltonian)** realization and a **continuum
action (field-theory)** realization; each is a claim "*realization R realizes
object X*".

The physical relation **"the action is the low-energy (IR) effective theory of the
lattice"** is, **at the topological level, a corollary** of both realizing the
same object `X` — not a separately-proved RG statement. What is verifiable is the
two "realizes `X`" claims; their IR-equivalence at the topological level then
follows. The full dynamical effective action beyond topological data is neither
needed nor claimed.

### 4. The exact-solvability boundary governs the reachable evidence

- **Exactly-solvable (commuting-projector) lattice ⟺ non-chiral (`c = 0`):** the
  lattice→object relation is an exact algebraic **theorem** (the model's
  topological order = the Drinfeld center `Z(𝒞)` / quantum double), hence
  **Lean-verifiable** — an **L1** exact construction claim. Example: toric code ↔
  `D(Z₂) = Z(Vec_{Z₂})`, `c = 0`, BF / Dijkgraaf–Witten action.
- **General / chiral (`c ≠ 0`):** there is **no** commuting-projector model; the
  lattice→object relation rests on **numerics + an effective-field-theory
  derivation** — an **L3** empirical claim (§6). Example: chiral FQHE, chiral spin
  liquids.

### 5. The UV→IR derivation runs on fixed, formalizable paradigms

The effective-theory derivation is **not** ad hoc: it proceeds by a small,
**versioned library of canonical paradigms** — parton / slave-particle,
flux-attachment (Chern–Simons–Ginzburg–Landau), coupled-wire, duality,
strong-coupling, tensor-network RG.

Each paradigm is an **audited generic kernel** (`paradigm@version`) — the same
"audit-once kernel + per-case data → machine-checked certificate" pattern as the
based-ring Lean kernel ([prototype/lean](../../prototype/lean/)), lifted to the
UV→IR step. A specific derivation is **typed ansatz data fed through the kernel**,
machine-checked. The TQFT-relevant steps are formalizable and **rigorous given the
ansatz**: the induced Chern–Simons level = Chern number (parity anomaly / APS
index theorem); flux attachment as an exact operator identity; K-matrix integer
linear algebra.

Formalizing the paradigm **quarantines** the non-rigor to **two explicit,
falsifiable, numerically-tested premises**: (i) the **paradigm + ansatz choice**,
and (ii) **faithfulness / control** (that the mean-field + fluctuations captures
H's IR — e.g. the parton confinement question). Everything else — the derivation's
logic and algebra — is verified.

### 6. Realization-evidence grade ladder

Detailed in [CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md) §4 (L3). In brief,
from floor to apex:

```text
NUMERICALLY_SUPPORTED        scoped numerics (TEE, degeneracy, S/T, c), L3 floor
  < EFT_CORROBORATED         + a rigid effective action reproduces the measured
                               invariants, including the discriminating ones (c, edge)
  < EFT_DERIVED              + that action is produced by a machine-checked paradigm
                               derivation, modulo the two flagged premises (§5)
  < rigorous neighbourhood   formalized stability (e.g. Bravyi–Hastings–Michalakis)
                               over a phase — an L1 claim
  < exactly-solvable bridge  the Lean L1 apex (commuting-projector ⟺ c = 0)
```

Each object/realization is carried to its **highest reachable** rung
(CREDIBILITY_GRADING §6). `EFT_*` grades are **non-proof**, scope-bound, and
**never** promoted to `VERIFIED`/Lean; the faithfulness premise is `EFT_DERIVED`'s
irreducible ceiling.

### 7. v1 scope (baseline, revisable)

- **In:** (2+1)d, oriented, bosonic, unitary, semisimple; chiral **and**
  non-chiral (distinguished by `c`, recorded mod 8).
- **Out** (future presentation kinds): fermionic / spin (super-MTC), non-unitary
  MTC, higher spacetime dimension, non-semisimple / higher-categorical.

## Consequences

- **Typed entries.** A knowledge-base entry is one of {based ring, fusion
  category, braided FC, UMTC (= TQFT object), realized TQFT}. The word "TQFT" is
  reserved for the UMTC + `c` object; realizations hang off it as graded claims.
- **Honest coverage of the whole landscape.** Exactly-solvable / non-chiral cases
  reach the Lean L1 bridge; chiral / general cases reach `EFT_DERIVED` — each at
  its apex, so chiral FQHE (where Lean is unreachable) still receives its
  best-possible, clearly-labelled grade.
- **Paradigm kernels** join the released rule/checker library whose growth raises
  the reachable ceiling (CREDIBILITY_GRADING §6); an unformalized paradigm is a
  first-class blocker.
- Reaffirms: **no action required** for TQFT-hood; RG flow is **not** claimed
  Lean-provable in general.

## Left to implementation (not settled here)

- the exact v1 field scoping of `TQFTPresentation` (THEORY §2.2) for the bosonic
  (2+1)d case;
- the first formalized construction bridge (string-net → `Z(𝒞)`) and the first
  paradigm kernel;
- the final grade vocabulary (`EFT_CORROBORATED` / `EFT_DERIVED`) and its registry
  binding;
- whether the "TQFT object" strictly requires modularity or also admits
  pre-modular / anomalous relative theories as a distinct type;
- how `c` beyond mod 8 is pinned (needs the realization/action).

## Revisit trigger

Refine when the first realization claim (lattice or action) is implemented, when
the first paradigm kernel is formalized, or when a case outside the v1 scope
(fermionic, non-unitary, higher-dimensional) is admitted.
