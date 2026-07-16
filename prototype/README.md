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
