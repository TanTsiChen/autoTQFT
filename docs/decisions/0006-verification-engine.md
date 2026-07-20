# ADR 0006 — The verification engine: propose/verify, self-implemented graded certificates

**Audience:** verifier and solver authors, knowledge-base and grading designers
**Status:** accepted (design baseline; refined against real cases during implementation)
Engine default superseded by ADR 0012 (Julia exact core; sympy demoted to E3 oracle); the 'good-enough-to-feed-realization' completeness posture superseded by ADR 0013 D2/D3 (certified-complete catalogue IS the deliverable). Propose/verify and no-external-dependency remain in force.
**Purpose:** fix the long-term architecture by which the project *produces and
certifies* categorical/topological data — and fix its honest limits, so the
design targets the real scope rather than an unreachable ideal

## Context

The stage-2..4 checkers ([`verify_fusion_category.py`](../../prototype/verify_fusion_category.py),
[`verify_braided.py`](../../prototype/verify_braided.py),
[`verify_modular.py`](../../prototype/verify_modular.py)) **validate fully-given
data**: hand them `(N, F, R)` and they check the axioms. That is necessary
infrastructure but **too weak** for the goal of autonomously *producing* the
database — it re-checks known data, discovers nothing, and does not settle
existence/non-existence. We need the engine that, from a fusion ring (or less),
**produces** the data or **proves it cannot exist** — comprehensively,
reproducibly, at the highest reachable credibility, **without depending on any
external database** (an unverified catalog cannot supply certified verification;
depending on it would forfeit the project's reason to exist).

A naive reading — "always complete, everything in Lean, one uniform
self-checking certificate" — is **not uniformly achievable** (intractability, the
trusted-theorem basis of cheap obstructions, and the inherently numerical
realization lane). This ADR fixes the architecture *and* its honest limits.

## Decision

### 1. Spine — propose / verify

A **solver** (untrusted; any method — Gröbner, number-theoretic obstruction,
numerical + exact reconstruction, ML-guided) **proposes** a witness (`F`/`R`
symbols) or a certificate (non-existence). A **checker** (trusted, exact; Lean
where reachable) independently **verifies**. Trust rests only on the checker and
the certificate — never on the solver. "Perfecting the verifier" means growing
the *checker* and the *certificate system*, not the solver.

*Honest asymmetry:* the check is cheap relative to the search for **existence**
(verify a witness), but **not necessarily for non-existence** (a Nullstellensatz
certificate can be as expensive to check as to produce). Independent
checkability is the invariant; cheapness is not.

### 2. Self-implemented mathematics; no external database is ever a dependency

- External databases and third-party solver outputs are **never** inputs,
  answers, or authorities. If they vanished, the engine still produces everything
  from its inputs.
- Mathematical **theorems and methods** (obstruction criteria, Gröbner bases,
  the cyclotomic structure of modular data) are mathematics we **implement and
  self-verify**; the literature is a map of what mathematics exists, not a data
  source.
- An external catalog **MAY** serve as a **non-authoritative regression / error
  oracle** (a disagreement with a known value is a cheap bug signal), clearly
  labelled as a test, never as a trust anchor or proof. *No dependency (trust) is
  not no use (testing).*

### 3. Certificates are a cascade, graded by trust basis (not uniform)

Producing or refuting categorical data runs a cheap→expensive cascade, and each
rung has a **different trust basis** that the grade records:

- **number-theoretic obstructions** (Frobenius–Perron dimension / Galois-ideal /
  formal-codegree conditions) — cheap, but sound **only via a cited theorem** we
  implement; the certificate trusts that theorem until it is itself formalized;
- **analytic obstructions** (Schur-product / fusion-bialgebra) for *unitary*
  categorification — likewise theorem-dependent;
- **Gröbner / Nullstellensatz** — the definitive existence-witness or
  non-existence-certificate; **more self-contained** (trusts only the certificate
  checker and the equation setup), hence higher on the trust axis.

A cheap obstruction and a Gröbner certificate are **not** equal credibility; the
grade names which theorems each rests on.

### 4. Completeness is a graded "highest-reachable + blocker" target, not a hard gate

Where computable, the engine produces **all** solutions (the full solution
variety, certified exhaustive) or an exhaustive non-existence certificate — a
certified-complete classification. Where not (double-exponential Gröbner, unknown
defining field, large rank), the result is "solutions found; completeness open"
with the missing capability a first-class **blocker**
([credibility grading](../CREDIBILITY_GRADING.md) §6). Completeness is part of a
result's grade, **not** a universal requirement — forcing it everywhere would
shrink the database to trivial ranks and contradict comprehensiveness.

### 5. Highest credibility = highest *reachable*, lane-relative

Each result climbs to the highest assurance its lane allows: Lean (E4) where
feasible, exact-certified (E2/E3) where no Lean checker for that predicate exists
yet, with the shortfall a blocker. "Highest credibility" is **not** "everything
in Lean now" (a multi-year mathlib effort of uncertain ROI). It is
**lane-relative**: the exact categorical lane can aim for complete + Lean; the
**realization (lattice) lane is inherently numerical and defeasible** and reaches
`EFT_CORROBORATED` / `EFT_DERIVED`, its own ceiling — the exact side's rigor
ambitions **must not** be imposed on it.

### 6. The realization side is the primary target; the categorical engine serves it

Per [ADR 0004](0004-tqft-boundary-and-realizations.md) /
[ADR 0005](0005-realization-production-topology.md), the **lattice realization is
the primary product** (numerics + materials). This engine produces the *objects*
the realization side targets; it is built **"good enough to feed realization,"
not exhaustively classified for its own sake.** Effort is weighted toward the
realization frontier; categorical exhaustiveness is pursued where it is cheap or
where a realization needs it — guarding against polishing the shadow while the
high-value frontier waits.

### 7. Exact substrate — cyclotomic-centric number fields, Galois first-class

Algebraic numbers are represented exactly by a number field (primitive element +
minimal polynomial), Lean-compatible — not unstructured radical expressions.
Modular data is cyclotomic (a theorem); the fusion level uses Frobenius–Perron
real fields. The **Galois action is first-class**: it organizes theories into
Galois orbits (unitary ↔ non-unitary are Galois conjugates — e.g. Fibonacci ↔
Yang–Lee, the two solutions the pentagon solve returns from the fusion ring
alone), yields cheap admissibility obstructions, and is a first-class relation in
the object-spined database (ADR 0005).

### 8. Long-term scope in the skeleton

Multiplicity and arbitrary rank are accommodated in the design (F-symbols as
multiplicity-indexed tensors) even where first implementations are
multiplicity-free; **unitarity is a typed property** (the engine finds all
categorifications; unitary is a filter, and non-unitary theories are legitimate
entries); the **gauge orbit is first-class** (a canonical form for object
identity / dedup, ADR 0005).

## Consequences

- The engine is self-contained and self-verifying: every claim is a certificate
  our own (eventually-Lean) checker verifies, produced reproducibly from inputs;
  no external trust.
- Credibility is honest and graded: completeness-status, the trust basis of each
  certificate, and the lane are all part of the grade; a cheap theorem-dependent
  obstruction is distinguished from a Gröbner certificate.
- Coverage is not sacrificed to an unreachable completeness ideal; blockers make
  the frontier queryable and auto-promote as capability grows.
- The categorical engine does not distort or de-prioritize the primary
  realization target.
- Prior art (catalogs, third-party solvers) informs which mathematics to
  implement and serves as a non-authoritative regression oracle; never a
  dependency.

## Left to implementation (not settled here)

- ~~the concrete number-field representation library~~ — landed (`numberfield.py`:
  exact `is_zero` via minimal polynomial, and a fixed algebraic-field domain `ℚ(θ)`);
  its Lean bridge is still owed;
- which obstruction theorems to implement first, and their formalization order;
- ~~the Gröbner / certificate toolchain (own vs external CAS)~~ — settled by the
  **tooling ladder** ([ADR 0008](0008-layered-search-tooling-assurance.md) §5):
  sympy is the pure-Python default core; heavier tools (Singular, installed) are
  **untrusted, pluggable** backends whose certificate the exact checker re-verifies,
  escalated per wall. Cross-check strength scales with independence
  (implementation < algorithm < formulation);
- ~~gauge-canonical-form and object-equivalence algorithms~~ — landed as R3
  (`identity.py`: fusion-ring iso / canonical form, modular data, gauge witness);
- the multiplicity extension of the checkers.

## Revisit trigger

When the first categorification solver and its certificate checker land; when the
first number-theoretic obstruction is implemented; when the realization-side
effort weighting needs rebalancing; or when a completeness/tractability wall is
hit on a real case.
