# Lean checks -- E4 / VERIFIED lane (prototype)

Draft prototype. The E4 (Lean-VERIFIED) counterpart of the Python exact engine
(`../verify_based_ring.py`). The design is **generalizable**: one audited generic
kernel, and per-candidate certificates **generated from data** -- no candidate is
ever hand-written in Lean.

The implemented E4 scope is based-ring validity only. It is not an E4 proof of
the scalar causal family, pentagon/hexagon, exact category equivalence,
symmetry-family construction, current-view, or product genesis. Those remain
separately graded claims in the roadmap.

## Architecture

- **`BasedRing.lean` -- the audited kernel (hand-written, reviewed once).**
  - `Presentation n` -- a candidate as data (fusion table, unit, dual);
  - `Axioms P` -- the based-ring axioms of
    `docs/THEORY_AND_REALIZATION_CONTRACTS.md` section 3.1 as **Props** (the
    mathematical claim);
  - `checkAll P` -- a computable Boolean decision procedure;
  - `checkAll_iff : checkAll P = true ↔ IsBasedRing P` -- **soundness and
    completeness**, proved once and generically. So a `checkAll = true`
    certificate implies the real axioms, and a failing check refutes them -- the
    Boolean procedure is not taken on faith.

  No mathlib: finite integer arithmetic only. mathlib enters at the
  fusion-category / number-field layer, not here.

- **`PartialCanonical.lean` -- rank-independent pruning soundness.**
  - models an L0 partial binary table as fixed or unknown coordinates;
  - models the current and one relabelled lexical coordinate order;
  - proves that a fixed first difference `current=1`, `relabel=0`, preceded
    only by fixed equal coordinates, survives every completion;
  - therefore proves that every such completion is noncanonical under the
    relabelling. Unknown earlier coordinates establish no witness and remain
    fail-open.

  The theorem is the generic mathematical reason the Julia partial-canonical
  candidate may prune; finite ranks-two-through-seven differential evidence
  remains a separate implementation-qualification obligation.

- **`../gen_lean_cert.py` -- the generator.** Reads a `BasedRingPresentationSpec@v1`
  JSON -- the *same artifact* the exact engine and the store consume -- decides
  the outcome with the exact engine, and emits a `certs/<name>.lean` that builds
  the `Presentation` literal from the data and proves, against the kernel:
  - PROVED -> `IsBasedRing cand` via `isBasedRing_of_check _ (by decide)`;
  - DISPROVED -> `¬ IsBasedRing cand` via `not_isBasedRing_of_check _ (by decide)`;
  - INPUT_INVALID / INPUT_INCOMPLETE / UNSUPPORTED -> skipped (an input-layer
    failure the typed `Presentation` cannot represent, so not an E4 claim).

  Each cert header carries the spec's **content digest** -- the same identity the
  store uses -- so the E4 certificate provably concerns the E2-verified artifact.
  Small tables use the pure kernel (`decide`); larger tables fall back to
  `native_decide` (compiled evaluation, which additionally trusts the compiler
  via the `Lean.ofReduceBool` axiom).

## Check

```
./check_certs.sh        # regenerate every cert from its fixture and check it
# or manually:
lake build                       # build both generic kernels
python3 ../gen_lean_cert.py ../fixtures/fibonacci.json
lake env lean certs/fibonacci.lean
```

A green run IS the proof: every generated theorem type-checks.

## Grading

A Lean certificate raises a based-ring presentation from `EXACT_CERTIFIED` (the
Python engine: exact and replayable, but not Lean) to `VERIFIED` for the theory
lane, per `docs/CREDIBILITY_GRADING.md`.

`certs/` is generated (gitignored), like the runtime `.store/`. The durable,
digest-bound certificate artifact belongs in the store / ledger, not in git.
