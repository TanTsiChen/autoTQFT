# Lean checks -- E4 / VERIFIED lane (prototype)

Draft prototype. Lean 4 formalization of `BasedRingProfile@v1`, the E4
(Lean-VERIFIED) counterpart of the Python exact engine in
`../verify_based_ring.py`.

The based-ring axioms (`docs/THEORY_AND_REALIZATION_CONTRACTS.md` section 3.1)
are bounded quantifications over a finite basis, so membership is a computable
Boolean check; a concrete presentation is certified in the Lean kernel by
`decide`, or by compiled evaluation with `native_decide` for larger fusion
tables. No mathlib -- finite integer arithmetic only.

- `BasedRing.lean` -- the profile as a decidable predicate, plus certificates:
  - `fibonacci_isBasedRing`, `toricCode_isBasedRing` -- PROVED (is a based ring);
  - `toricBroken_not_isBasedRing` -- a certified refutation (is NOT a based
    ring), mirroring the exact engine's DISPROVED outcome.

## Check

```
lake build          # reproducible; pins the toolchain via lean-toolchain
# or, single-file:
lean BasedRing.lean
```

A successful build / typecheck IS the proof: every `theorem` above is checked.

## Grading

A Lean certificate raises a based-ring presentation from `EXACT_CERTIFIED` (the
Python engine: exact and replayable, but not Lean) to `VERIFIED` for the theory
lane, per `docs/CREDIBILITY_GRADING.md`. `native_decide` additionally trusts the
compiler (the `Lean.ofReduceBool` axiom); `decide` stays inside the kernel --
prefer `decide` where the table size allows.
