# Prototype: the exact verifier ladder

**Status:** prototype; replaceable; not released authority

The project's executable scientific core: exact checkers that run up the
categorical ladder from a based ring to a unitary modular tensor category (a
(2+1)d TQFT object, per
[ADR 0004](../docs/decisions/0004-tqft-boundary-and-realizations.md)), each rung a
necessary condition checked before the next. Results are stored through the
pre-ledger persistence of
[ADR 0003](../docs/decisions/0003-pre-ledger-persistence.md).

Every checker is an **E2** result — `EXACT_CERTIFIED`, exact and replayable but
not yet Lean — per [credibility grading](../docs/CREDIBILITY_GRADING.md); the
based-ring rung additionally has a **Lean (`VERIFIED`, E4)** lane. Python and the
file-based store are **replaceable prototype choices**; the semantics — the
profile predicates, the topological data and the record model — are what matter.

## The ladder

- `verify_based_ring.py` — `BasedRingProfile@v1`: the fusion-ring axioms, exactly.
- `verify_fusion_category.py` — the pentagon equations (F-symbols) over a number
  field (exact); multiplicity N>1 → `UNSUPPORTED`.
- `verify_braided.py` — the two hexagon equations (R-symbols).
- `verify_modular.py` — derives quantum dimensions, twists, the S-matrix and the
  chiral central charge `c` (Gauss sum) from `(N, F, R)`, checks modularity and the
  full modular-data admissibility (Verlinde reproduces the fusion, S²=C, S unitary,
  T finite order, (ST)³ = e^{2πi c/8} S²); a degenerate S → `NOT_MODULAR`.

Each higher checker runs the lower one first as a necessary condition.

## Exact substrate

- `numberfield.py` — the exact-arithmetic foundation every checker verdict rests on.
  `is_zero` is **exact** (0 iff the minimal polynomial over ℚ is `t`) — never a
  numerical threshold; `Field` exposes the exact algebraic-field domain `K = ℚ(θ)`
  for hot-loop domain arithmetic (coefficient vectors, `== field.zero`), which is how
  `verify_modular` runs the admissibility (exact AND fast). Lean-portable
  (minimal-polynomial representation), per [ADR 0006](../docs/decisions/0006-verification-engine.md) §7.
- `singular_backend.py` — an **optional, untrusted** [Singular](https://www.singular.uni-kl.de/)
  backend (per-wall escalation, [ADR 0008](../docs/decisions/0008-layered-search-tooling-assurance.md) §5):
  when on PATH it re-computes an ideal's dimension and 0-dimensional `vdim`,
  differentially confirming R4 completeness at E3 (`EXACT_CROSS_CHECKED`); absent, the
  core stays pure-Python at E2 and records the missing capability as a blocker.

## Cheap obstructions (the cascade's cheap tier, ADR 0006 §3)

- `obstructions.py` — rigorous NECESSARY conditions that rule out a braided/modular
  categorification of a fusion ring *without* the pentagon/hexagon solve:
  **commutative fusion** (braided ⇒ a commutative Grothendieck ring; self-contained)
  and **FPdim(C) is a d-number** (Etingof–Nikshych–Ostrik). A failure is a cheap
  non-existence certificate — e.g. `Vec_S₃ → OBSTRUCTED` (non-commutative, so not
  braidable) — while passing every condition is *not* existence. Each condition
  records its trust basis (a directly-proved condition is more self-contained than
  one resting on a cited theorem).

## Categorification solver (L1, ADR 0006)

- `categorify.py` — given a fusion ring (no F-symbols), *propose* F-symbols by
  solving the pentagon equations (sympy, untrusted), then *certify* each candidate
  with the L0 pentagon checker plus a non-degeneracy check — trust rests on the
  checker, not the solver. A cheap d-number obstruction can refute categorifiability
  first. From the fusion rules alone it returns every categorification: Fibonacci →
  2 branches (unitary + non-unitary Yang–Lee, a Galois orbit), Z₃ → 3 (the
  H³(Z₃, U(1)) associator cocycles); multiplicity → `UNSUPPORTED`. This is the
  discovery direction (produce the data), atop the checkers (verify the data).

## Object identity — the linchpin (R3, ADR 0007)

- `identity.py` — the linchpin primitive: when are two objects THE SAME? Two graded
  layers, each rigorous.

  **R3a — fusion-ring identity.** A **fusion-ring isomorphism** (a unit-preserving
  basis bijection preserving every fusion coefficient), decided exactly in integer
  arithmetic, rigorous both ways: an isomorphism is a checked witness (`SAME`), an
  exhaustive search finding none is a certificate (`DISTINCT`, with the
  distinguishing invariant). `canonical_form` gives a relabel-invariant key — the
  join primitive for dedup / novelty. Validated against hand-derived automorphism
  groups: Vec/Fibonacci/Ising 1, Z₃ 2 (`Aut(Z₃)`), toric code 6 (`S₃`, permuting
  e,m,f), Vec_S₃ 6 (`Aut(S₃)`).

  **R3b — modular-data refinement.** Fusion-ring identity is only *necessary* for
  UMTC equivalence, so `modular_equivalent` sharpens it with the gauge-invariant
  modular data. It scans the R3a isomorphisms and keeps those carrying the twists
  **T** (exactly): the S-matrix is a fixed function `S = f(N, θ, d)` of the fusion
  ring and the twists, so a fusion-ring iso that carries **T** carries **S** too —
  comparing twists is *necessary and sufficient*. `DISTINCT` when none match
  (rigorously inequivalent UMTCs — modular data is gauge-invariant);
  `MODULAR_EQUIVALENT` when some relabeling matches (strong evidence, *not* a proof
  — modular data is complete for UMTCs except for the known Mignard–Schauenburg
  exceptions; the rigorous certificate is R3c). Concretely: the toric code's
  fusion-automorphism S₃ (6) collapses to the twist-preserving Z₂ (2), and semion
  vs anti-semion — identical fusion ring and S-matrix — are separated by the twist
  alone (θ_s = i vs −i, c = 1 vs −1).

  **R3c — explicit gauge witness.** `gauge_equivalent` upgrades a modular-data match
  to a rigorous `SAME` by exhibiting the vertex gauge `u` and relabeling `σ` and
  checking *exactly* that gauge-transforming `(F, R)` and relabeling reproduces
  `(F', R')` on every symbol (propose the gauge by branch-free multiplicative
  elimination — all gauge-law exponents are ±1 — then verify; trust rests on the
  re-check, not the solver). `equivalent` orchestrates the whole ladder R3a → R3b →
  R3c into one verdict. Validated by gauge-and-recover: gauging Fibonacci's F and the
  toric code's R yields a still-valid UMTC (a non-circular guard on the gauge law)
  that R3c recovers as `EQUIVALENT`.

## Categorification completeness (R4, ADR 0007)

- `completeness.py` — does a fusion ring have EXACTLY *k* fusion-category structures?
  `enumerate_categorifications` turns `categorify`'s "found some" into a **complete**
  count: the gauge freedom (a torus acting on the F-symbols) is removed by a
  **transverse gauge-fix** — the gauge acts on `log F` through an exponent matrix
  `M` (entries ±1), so fixing a full-row-rank set of F-symbols to 1 kills exactly
  the continuous gauge; a **Gröbner basis certifies the gauge-fixed pentagon ideal
  is 0-dimensional** (finitely many solutions ⟹ the enumeration is complete); each
  solution is pentagon-verified and the survivors are quotiented by gauge
  equivalence (`identity.fusion_gauge_equivalent`, R3c F-only) into distinct
  categories. Outcomes `COMPLETE` (k, 0-dim-certified) / `NONE` (a cheap d-number
  obstruction rules out all, k=0) / `UNRESOLVED` (residual positive-dimensional
  component) / `UNSUPPORTED` (multiplicity). Validated against the known counts:
  Vec 1, Fibonacci 2 (unitary + Yang–Lee), Z₃ 3 (H³(Z₃,U(1))), Ising 2. Honest
  ceiling: the slice reaches every category whose gauge-fixed F-symbols are
  nonzero; an F-symbol forced to 0 lies on a lower stratum not enumerated — a
  first-class completeness blocker (recorded in the result).
- `singular_backend.py` — an **optional** [Singular](https://www.singular.uni-kl.de/)
  backend. Singular is an independent CAS; when on PATH it re-computes the ideal's
  dimension and the 0-dimensional `vdim` (exact solution count), **differentially
  confirming** the completeness count and raising it from E2 (`EXACT_CERTIFIED`,
  sympy alone) to **E3 (`EXACT_CROSS_CHECKED`)**. It is untrusted — it only
  cross-checks; the categories are still pentagon-verified. Absent Singular the
  core stays pure-Python at E2 and records the missing capability as a blocker.
  (Fibonacci/Z₃/Ising reach E3 with `vdim` = 2/3/2, matching the counts.)

## Generative search — L0 → L1 → L2 (ADR 0008)

The object pipeline: **L0** enumerate fusion rings → **L1** categorify (fusion ring →
F-symbols, `categorify` + `completeness`) → **L2** braid (fusion category → R-symbols)
→ a braided / modular category (a UMTC + c). Each layer is an untrusted solver whose
proposals the exact checkers certify.

- `discover.py` — the end-to-end driver: **give a rank, get all its UMTCs.** It runs
  L0 → L1 → L2 over a rank and emits the catalog of every UMTC found, each
  checker-certified with its central charge, deduped by object identity (R3). At rank
  2 it produces exactly the **four unitary rank-2 UMTCs** — semion (c=1), anti-semion
  (c=−1), Fibonacci (c=14/5), Fibonacci-conjugate (c=−14/5) — reproducing the
  Rowell–Stong–Wang rank-2 classification (Yang–Lee, non-unitary, is correctly out of
  the v1 unitary scope). rank ≥3 is slow (the L1/L2 `sympy.solve`); faster/complete
  L1/L2 (Gröbner, Singular, an L2 completeness pass) is future work.

- `braid.py` — the **L2** braiding solver: given a fusion category (N + F), propose
  R-symbols by solving the hexagon equations (untrusted, sympy) and certify each by the
  exact hexagon checker (`verify_braided`), tagging those that are modular (`verify_modular`,
  a UMTC) with their central charge `c` — the analogue of `categorify` (pentagon → F).
  From the bare fusion category alone it recovers the braidings: Fibonacci → 2 modular
  (c = ±14/5), semion → 2 (c = ±1), Ising → 4. `BRAIDABLE` (found some, checker-verified,
  each modular-tagged) / `NOT_BRAIDABLE` (e.g. non-commutative fusion) / `UNSUPPORTED`
  (multiplicity). Completeness of braidings up to gauge is the L2 R4-analogue (future).



- `fusion_rings.py` — the coarsest generative layer (L0): from integer constraints
  alone (rank, multiplicity bound) enumerate **every fusion ring** of that rank,
  checker-verified (`verify_based_ring`) and deduped up to fusion-ring canonical form
  (R3a). This is where *new* fusion rings first appear — L1/categorify only fills in a
  *given* ring. The search is cut losslessly (fix the unit/duality entries, reduce the
  free `N^c_{ab}` by their Frobenius orbits) and solved by **backtracking with
  associativity forward-checking** — each associativity equation is checked once, when
  its last dependency orbit is assigned, so a partial table that breaks associativity
  is pruned immediately. Bounded ⟹ finite ⟹ exhaustive ⟹ **complete** for (rank, m).
  It **reproduces AnyonWiki's multiplicity-free classification exactly at rank 1..6 =
  1/2/4/10/16/39** (two independent enumerations agreeing) — the reproduce-existing-
  databases milestone. rank ≤5 is fast (<5 s), rank 6 ~10 min (`--full`); rank ≥7 is
  the frontier (stronger pruning / representative enumeration is future work).

## The Lean (E4) lane — based-ring rung

- `lean/BasedRing.lean` — the audited generic kernel (`BasedRingProfile@v1` as a
  decidable predicate with a soundness proof), Lean 4 core only.
- `gen_lean_cert.py` — generates a per-candidate Lean certificate from the *same*
  spec the Python engine and store consume, checked against the kernel; a
  certificate raises the based-ring result from `EXACT_CERTIFIED` to `VERIFIED`.
- `lean/check_certs.sh` — regenerate and check every certificate.

## Persistence and replay

- `store.py` — the pre-ledger store (content-addressed artifacts + append-only log).
- `run_slice.py` — the based-ring end-to-end runner and dossier generator.

```bash
python3 prototype/run_slice.py prototype/fixtures/toric_code.json
```

Each based-ring run stores the input as a content-addressed artifact → runs the
exact checker → records a scientific claim and run record → re-runs the checker on
the stored artifact to confirm replay → appends to the dossier. The store is
written under `prototype/.store/` (generated, not committed).

## Fixtures

- `fixtures/*.json` — the based-ring test set (positives, refutations, input failures).
- `fixtures/fusion_category/*.json` — pentagon fixtures (Fibonacci, semion, a refutation).
- `fixtures/braided/*.json` — braided/modular fixtures: the UMTCs Fibonacci (c=14/5),
  Ising (c=1/2), semion (c=1), toric code (c=0); Rep(Z₂) (`NOT_MODULAR`); and a
  hexagon refutation.
