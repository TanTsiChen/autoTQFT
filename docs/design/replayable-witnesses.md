# Replayable completeness witnesses (S2/D1) — Singular exits the trust base

Status: design (2026-07-21). Problem: EXISTENCE verdicts are checker-certified (trust =
Nemo/Calcium QQBar only), but COMPLETENESS verdicts (R4 vdim, strata emptiness, hexagon vdim)
currently trust Singular's `std`/`vdim`/`saturation` — a single Groebner engine sitting inside
the trust base for one claim class. This note fixes the witness format that removes it.

## The witness (per completeness claim)

For an ideal claim over ring `P = QQ[x…]` (or the cyclotomic `K[x…]` for hexagons) with
generators `f_1..f_r` (REPRODUCIBLE from N/F — never stored as trusted input):

```
witness@v1 = {
  ordering,                       # degrevlex | lex
  G = [g_1..g_t],                 # the claimed reduced Groebner basis
  cofactors C: g_j = Σ_i c_{ji} f_i,   # sparse polys — membership certificates G ⊆ I
  claim: dim == -1 | vdim == k | dim == 0
}
```

## The replayer (pure Nemo polynomial arithmetic — no Groebner engine)

1. **G ⊆ I**: verify each `g_j = Σ_i c_{ji} f_i` by direct polynomial arithmetic (multiply,
   sum, compare). Cofactors make ideal MEMBERSHIP a checkable identity instead of a search.
2. **I ⊆ ⟨G⟩**: reduce each `f_i` by G under the stated ordering (multivariate division —
   deterministic, engine-free); remainder must be 0.
3. **G is a Groebner basis**: every S-polynomial of G reduces to 0 by G (Buchberger's
   criterion — again only division). With 1+2 this gives ⟨G⟩ = I and LT(G) generates LT(I).
4. **The claim, combinatorially**:
   - `dim == -1` ⟺ 1 ∈ G (the reduced GB of the unit ideal is {1});
   - `dim == 0` ⟺ for every variable x_i some power x_i^m ∈ LT(G);
   - `vdim == k` ⟺ #standard monomials (monomials outside ⟨LT(G)⟩) = k — a finite lattice
     count, no algebra at all.

Radical/saturation claims decompose into the same primitives: a saturation certificate is a
witness for the saturated ideal PLUS cofactor identities `bub^s · h_j = Σ c_i f_i` exhibiting
the saturation containments; the radical-vdim path is replaced where possible by squarefree
witnesses per variable (x_i's minimal univariate in the ideal, with its squarefree part —
membership again by cofactors). Where a decomposition is not yet witnessable we SAY SO — the
certificate field records which sub-claims are witnessed and which still cite the engine.

## Cost + staging

Witness sizes are dominated by cofactors (typically the S-poly reduction traces' footprint);
for our system sizes (≤ a few hundred generators, low degree) this is MBs at worst — stored as
content-addressed blobs per ADR 0014's oversized-payload rule, referenced from certificates.
Staging: (1) emit witnesses from the existing Singular runs (Singular can output the reduced GB;
cofactors via `lift`); (2) implement the Nemo replayer; (3) wire into R4/strata/hexagon
certificates as an optional field, flipping the trust annotation from "engine: Singular" to
"replayed: Nemo" per certificate as coverage grows; (4) the Lean lane later consumes the SAME
witnesses (the standard-monomial count is `native_decide`-friendly) — this format is the shared
on-ramp for E4 completeness claims, per ADR 0013's certificate program.

The enumerator's exhaustion certificates stay separate (tree counters + an independent second
implementation, per the ring-enumerator design) — Groebner witnesses cover the ALGEBRAIC
completeness claims; search-tree exhaustion is a different proof obligation.
