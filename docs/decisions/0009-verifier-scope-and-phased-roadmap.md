# 0009 — Verifier scope: the four decisions, verified unitarity, and the phased roadmap

**Status:** accepted
The P0–P4 phase plan is superseded as stage map by `docs/ROADMAP.md`; D2's
unitary-v1 framing was first superseded by ADR 0011 (classifier), and its
pseudo-unitarity/UMTC criterion is superseded by
[ADR 0017](0017-categorical-profile-separation-and-restart-semantics.md).
D1/D3–D6 stand. ADR 0024 clarifies D1's execution semantics: one verifier
authority compiles multiple claim-calibrated lanes; an invocation need not run
R2–R5 obligations belonging to a different proposition.
[ADR 0039](0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md)
further supersedes only D1's process-topology wording that solver and verifier
are “ONE engine”: one exact scientific semantics now compiles to separate
solver, single-object verifier, set/equivalence certifier, receipt-state, and
guarded-writer execution contracts. The R2–R5 propositions remain unchanged.
ADRs 0025 and 0028--0033 supersede only R5's storage placement of
`named-family`/`NOVEL`: construction lineage and novelty are separately typed
claims, not intrinsic category invariants. The underlying exact
characterization computations remain retained.
**Date:** 2026-07-18
**Builds on:** [0004](0004-tqft-boundary-and-realizations.md) (boundary), [0006](0006-verification-engine.md) (verification engine), [0007](0007-discovery-engine.md) (discovery engine), [0008](0008-layered-search-tooling-assurance.md) (layered search; the four decisions)

## Context

[ADR 0008](0008-layered-search-tooling-assurance.md) fixed the verifier's four decisions
(R2/R3/R4/R5) and the open typed-profile-family scope. A rigor audit hardened R2's exact
checker ladder and, in doing so, surfaced the need to pin — precisely and in one place —
what "verify a fully consistent TQFT" requires, where the verifier's scope boundary is,
and the order in which to build to it. This ADR records those decisions and the phased
roadmap they imply. It is a refinement of 0006–0008, not a change of direction.

## Decisions

### D1 — The verifier is one complete-and-verify engine; all four decisions are inside it, R5 included

The verifier and the solver are ONE engine. Given **partial** topological data of a
profile, it completes the missing data over the exact number field *and* certifies
consistency — completion **is** verification (satisfying the axiom-constraints). Pure
verification is the full-input special case; solving is the sparse-input case; the "same
data flows through" (a found fusion ring becomes the input to categorify, then braid).

The engine makes four **certified** decisions (each exact + E-graded + certificate + blocker):

| Decision | Question | Output |
|---|---|---|
| **R2 consistency** | is it a valid TQFT? | boolean + certificate |
| **R3 identity** | is it the same as X? | boolean + witness |
| **R4 completeness** | are these all (up to equivalence)? | count + completeness certificate |
| **R5 characterization** | **what is it, and how does it relate?** | **structural facts + certificates** |

**R5 is IN the verifier**, not a downstream analysis: each characterization fact ("prime",
"Galois-conjugate-of X", "member of (A1,2)", "FPdim = 4") is a theorem-level **certified**
claim, the same discipline as R2–R4. R5 runs downstream of R2 in *dependency* (one
characterizes consistent objects) — but downstream ≠ outside; R4 is downstream of R2 too.

### D2 — "Consistent (2+1)d unitary TQFT" = the complete UMTC axiom set L0–L5, unitarity **verified**

By Reshetikhin–Turaev, a UMTC + chiral central charge `c` ⟺ a (2+1)d unitary TQFT, so the
consistency conditions **are** the UMTC axioms; there is no extra TQFT-level condition (the
mapping-class-group representation of the torus is the modular data (S,T)). The complete
checklist, by level:

- **L0 fusion ring:** N ∈ ℤ≥0; unit; associativity; duality / simple-unit pairing; Frobenius.
- **L1 fusion category:** pentagon; **every F-matrix invertible** (the associator is an isomorphism); unit / triangle.
- **L2 braided:** both hexagons; **every R invertible** (|R| ≠ 0).
- **L3 ribbon / pivotal:** pivotal a → a\*\*; spherical (d_a well-defined, d_a = d_{a\*}); ribbon / balancing; θ_a roots of unity (Vafa).
- **L4 modular:** S non-degenerate; S² = C, (ST)³ = e^{2πi c/8} S², S†S = D² I, S symmetric; Verlinde; |Gauss| = D (c mod 8 well-defined).
- **L5 unitarity:** d_a > 0 with categorical dim = Frobenius–Perron dim (pseudo-unitarity); |R| = 1; F unitarizable.

**Decision: v1 must VERIFY unitarity (L5), not assume it.** Concretely — extract the
categorical d_a from F (the loop / bubble value), certify it equals the FP d_a and is
positive; certify |R^{ab}_c| = 1. Until L5 lands, a PROVED result records an explicit
pseudo-unitarity **assumption** (already enforced by the audit; see `verify_modular`
`data.assumptions`). Anything less means the verifier certifies a *weaker* structure than
"unitary TQFT".

### D3 — R5 characterization tiers; target = A + B + C-doable

R5's output is a certified, tiered record (built incrementally, each tier graded):

- **A invariants:** rank, FPdim, D, central charge c, (S,T), quantum dimensions, twists, relabel-invariant fusion fingerprint (R3a canonical form).
- **B type flags:** pointed / abelian / commutative / (weakly-)integral / self-dual / has-fermion / has-condensable-boson (exact predicates on N, d, θ).
- **C relations (the static map):** Galois orbit (Galois action on (S,T) + R3 match — connects unitary entries to their non-unitary Galois cousins, e.g. Fibonacci ↔ Yang–Lee); Deligne factorisation (prime? via a modular sub-category with complementary Müger centraliser and an S Kronecker-factorisation); named-family placement (match the oracle catalogue up to R3, with a **NOVEL** flag when nothing matches — the project's payoff signal for candidate *new* objects).
- **C-hard (deferred):** Drinfeld-center recognition (Lagrangian-algebra search + reconstruction); gauging / anyon-condensation edges (condensable-algebra search).

**Target = A + B + C-doable.** C-hard is a later addition. (Tier A+B are built; see `prototype/characterize.py`.)

### D4 — Typed-open I/O: unify the interface, not the data

Input/output is a **tagged, open union** over (profile × level × query-kind). What is
**unified is the interface** — the four-decision, complete-and-verify **contract** that
every (profile, level) implements, like a typeclass with one instance per profile. What is
**not** unified is the data schema / axiom set / solving method, which differ per profile
and are extended by adding **instances**. UMTC + c is the first instance; non-unitary /
fermionic / non-modular / non-semisimple / higher-dimensional are future instances that
plug in **without rewriting** the existing ones.

### D5 — E-ladder completion bars; the apex is E4 / Lean

Per [ADR 0006](0006-verification-engine.md) and "verified ⟺ Lean" (per-lane; see
`docs/CREDIBILITY_GRADING.md`), the verifier's completion is graded, not binary:

| Bar | Content | Meaning |
|---|---|---|
| **Bar 1 — exact-complete** | L0–L5 verified exactly (E2) + unitarity checked + R4 stratified | the exact verifier is done |
| **Bar 2 — cross-checked** | Bar 1 + E3 wherever feasible (independent second engine / oracle regression) | differentially confirmed |
| **Bar 3 — Lean apex** | Bar 2 + a Lean lane per rung (E4 reachable) | genuinely *verified* |

Every entry sits at its **highest reachable** level, honestly graded (rung / count_certified
/ assumptions). The DB ceiling is the **checker-library coverage**, not compute.

### D6 — No depth/breadth tradeoff; a dependency-ordered backlog

Deepening the checker library ("verify complete") and widening the search ("search farther")
do **not** compete for a scarce resource; both are on the path, ordered by dependency, and
the honest-grading discipline (D5) lets wide-but-shallow entries **auto-upgrade** as the
library grows. The one genuine shared prerequisite is **Singular number-field (minpoly)
support**, which unblocks both E3-deep (radical-coefficient ideals) and number-field
solving (higher rank).

## Phased roadmap (consequence)

- **P0 — architecture:** this ADR fixes the typed-open interface and the scope. *(done here.)*
- **P1 (Bar 1) — v1 verifier exact-complete:** L5 unitarity verification · R4 stratification · R5 Tier C · Singular number-field support (shared prerequisite) · test-set closure (the `UNSUPPORTED` fixture).
- **P2 (Bar 2) — E3 + reach:** oracle-regression verdict cross-check (Gannon–Höhn / Kac) · Singular-as-primary-solver (discover past the Gröbner frontier to rank 4+) · multiplicity N > 1.
- **P3 (Bar 3) — Lean apex:** Lean lanes pentagon → hexagon → modular (only based-ring exists today).
- **P4 — open scope:** new profile instances — non-unitary MTC (natural via the P1 Galois lane), fermionic / super-MTC, non-modular, non-semisimple, higher-dimensional.
- **Parallel track — realization:** object → physical realization (lattice / WZW / Chern–Simons), per [ADR 0005](0005-realization-production-topology.md).

Dependencies: P0 and Singular number-field come first; the P1 items are otherwise
independent and may interleave; P3 (Lean) follows a stable exact verifier.

## Current state (snapshot; [Project Status](../../STATUS.md) is authoritative)

_Refreshed after P1 COMPLETE and P2 first stretch (2026-07-18); the decisions D1–D6 above are unchanged. [ADR 0010](0010-db-answer-key-closed-loop-and-tower-frontier.md) records the P2 decisions (DB-as-answer-key + closed-loop + tower frontier)._

- **R2:** L0–L2 + L4 exact (E2), audit-hardened; **L5 unitarity VERIFIED**; L3 ribbon partial.
- **R3:** a/b/c present; dedup at the **(S,T)** level (Mignard–Schauenburg caveat surfaced).
- **R4:** counts certified via Singular `vdim_radical` (E2/E3); **stratification DONE** (`46bcd4a`).
- **R5:** **Tier A+B+C-doable done** (`characterize.py`); Tier C-hard deferred.
- **P1 (Bar 1): COMPLETE** — a/b/c/d/e all done; `run_manifest.py` = 26/26.
- **P2 (Bar 2) in progress:** (1) **DB-as-verifier-test** — `db_anyonwiki`/`db_crosscheck` (353/353 rings PROVED as based rings by our verifier), `verified_local_db` (union + Kac re-verification, 40-WZW Kac reference), and a multi-dimensional test campaign (`metamorphic_test` 18/18, `negative_test` 80/80). (2) **Number-field-degree frontier broken at categorification** — **CRootOf** Perron quantum dims + **Singular `stdfglm` + shape-position** pentagon solve; FR_3_1_0_3 (cubic) now COMPLETE, all categorifications far faster. (3) `lex_groebner` extended to Q(a); braid hexagon 0-dim via Singular.
- **Open (the P2 linchpin, ADR 0010):** the **closed-loop DB→object** (complete + round-trip verify) needs **object-level S/T input** (typed-open), **number-field-TOWER `is_zero`** (the cubic braid solve completes but exact verification over Q(a,ζ) blows up), and **full Kac data (S, N)**; plus multiplicity N>1 and Gannon–Höhn.
- **E-ladder:** E2 solid; **E3 via Singular over rational AND Q(a) ideals**; **E4 (Lean) = based-ring only**.

## Consequences

- The verifier's "done" bar is unambiguous: L0–L5 complete, unitarity verified, R4 stratified, four decisions present (R5 to A+B+C-doable), climbing to E4/Lean.
- Adding a new profile never rewrites an existing one (D4); it is a new interface instance.
- No decision is forced between depth and breadth (D6); work proceeds by dependency.
