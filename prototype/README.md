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

## Object identity (R3a, ADR 0007)

- `identity.py` — the linchpin primitive: when are two objects THE SAME? At the
  fusion-ring level this is a **fusion-ring isomorphism** — a unit-preserving basis
  bijection preserving every fusion coefficient — decided exactly in integer
  arithmetic, rigorous both ways: an isomorphism is a checked witness (`SAME`), an
  exhaustive search finding none is a certificate (`DISTINCT`, with the
  distinguishing invariant). `canonical_form` gives a relabel-invariant key — the
  join primitive for dedup / novelty. Validated against the hand-derived
  automorphism groups: Vec 1, semion/Fibonacci/Ising 1, Z₃ 2 (`Aut(Z₃)`), toric
  code 6 (`S₃`, permuting e,m,f), Vec_S₃ 6 (`Aut(S₃)`). This identity is only
  *necessary* for UMTC equivalence — the toric code's fusion-automorphism S₃
  collapses to Z₂ once the twists are imposed — so it is the coarse first sieve
  the modular-data refinement (R3b) will sharpen.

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
