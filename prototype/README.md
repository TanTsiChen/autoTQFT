# Prototype: based-ring slice (P3a)

**Status:** prototype; replaceable; not released authority

The project's first executable scientific slice. It checks the based-ring axioms
of [`BasedRingProfile@v1`](../docs/THEORY_AND_REALIZATION_CONTRACTS.md) exactly
and stores the result through the pre-ledger persistence of ADR
[0003](../docs/decisions/0003-pre-ledger-persistence.md).

The exact checker is an E2 result — `EXACT_CERTIFIED`, exact and replayable but
not yet Lean — per [credibility grading](../docs/CREDIBILITY_GRADING.md); the Lean
(`VERIFIED`, E4) checker follows.

Implementation language (Python) and the file-based store are **replaceable
prototype choices**; the semantics — the profile predicates and the record model
— are what matter.

## Run

```bash
python3 prototype/run_slice.py prototype/fixtures/toric_code.json
```

Each run: stores the input as a content-addressed artifact → runs the exact
checker → records a scientific claim and run record → re-runs the checker on the
stored artifact to confirm replay → appends to the dossier. The store is written
under `prototype/.store/` (generated, not committed).

## Files

- `verify_based_ring.py` — the exact `BasedRingProfile@v1` checker.
- `store.py` — the pre-ledger store (content-addressed artifacts + append-only log).
- `run_slice.py` — the end-to-end runner and dossier generator.
- `fixtures/` — the based-ring test set (see the session todo list for the order).
