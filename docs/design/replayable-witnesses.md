# Replayable completeness witnesses (S2/D1) — Singular exits the trust base

Status: IMPLEMENTED (2026-07-21) — `prototype/jl/src/Witness.jl` (emitter + replayer) +
`prototype/jl/src/SparsePoly.jl` (the replayer's own polynomial layer); roundtrip evidence in
`prototype/fixtures/witness_roundtrip.json`. Problem this solves: EXISTENCE verdicts are
checker-certified (trust = Nemo/Calcium QQBar only), but COMPLETENESS verdicts (R4 vdim, strata
emptiness, hexagon vdim) trusted Singular's `std`/`vdim`/`saturation` — a single Groebner engine
sitting inside the trust base for one claim class. The witness format below removes it.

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

Witness sizes are dominated by nonzero cofactor supports and presolve traces. High-rank C4
systems have tens of thousands of generators, so dense original-variable exponent vectors are
not acceptable. `sparse_stream@v1` hashes one generator at a time as `(variable, exponent)` pairs;
localized traces use the same sparse monomial principle; and empty-claim cofactors omit exact-zero
entries while retaining full generator indices. Oversized witnesses remain content-addressed
blobs per ADR 0014.
Staging: (1) emit witnesses from the existing Singular runs (Singular can output the reduced GB;
cofactors via `lift`); (2) implement the Nemo replayer; (3) wire into R4/strata/hexagon
certificates as an optional field, flipping the trust annotation from "engine: Singular" to
"replayed: Nemo" per certificate as coverage grows; (4) the Lean lane later consumes the SAME
witnesses (the standard-monomial count is `native_decide`-friendly) — this format is the shared
on-ramp for E4 completeness claims, per ADR 0013's certificate program.

The enumerator's future exhaustion certificates stay separate (durable subtree records plus an
independent cover replay, per the ring-enumerator design). The current tree counters are
complete-run records only. Groebner witnesses cover the ALGEBRAIC completeness claims;
search-tree exhaustion is a different proof obligation.

## Implementation notes (what actually landed)

- **Generator identity is structural, not stored**: `_pentagon_gens` / `_hexagon_gens` in
  `Solve.jl` are BACKEND-GENERIC (single source of truth); the emitter instantiates them over
  Singular, the replayer over `SparsePolys` (exponent-dict polynomials over `Rational{BigInt}`,
  or the Nemo cyclotomic field for hexagon claims). The witness stores only a sha256 of the
  canonically serialized generators; the replayer rebuilds them from N/F and must reproduce the
  hash — generators are never trusted input.
  The emitter streams its hash directly from Singular without constructing a second dense
  `SPoly` copy of the generator system. The replayer independently produces the same byte stream
  from its private sparse Laurent representation. Large toric-analysis hashes likewise stream
  the byte-for-byte historical canonical JSON into SHA-256 rather than materializing the complete
  nested JSON and a second giant string; the digest and canonical order are unchanged and
  regression-compared to the materialized encoding.
  **Localized EMPTY extension implemented (C4, 2026-07-24):** the witness carries the exact
  knife trace in original variable indexing. The replayer independently validates every
  elimination, binds all Laurent denominators to M1-backed units, reconstructs and hash-binds
  the cleared reduced ideal `J`, and only then checks `1 in J` or `Lambda^s in J`. Global
  NOCAT admission additionally records the concrete M1-pivot manifest and replays every
  required non-M1 pivot-zero stratum; the two manifests must be unique, disjoint, and
  exhaustive. The analogous reduced-ring positive-vdim witness now uses independently rebuilt
  all-M1 Rabinowitsch factors; radical-only positive counts remain residual.
  A cost-aware C4 chart records its exact non-M1 gauge complement in both the slice and every
  stratum witness. The replayer reconstructs and rank-validates that complement from `N`;
  resume also checks system kind and pivot/product scope before reusing existing bytes.
- **Full-determinant toric EMPTY witnesses**:
  `toric-branch-witness@v1`, `toric-branch-witness@v2`, and
  `toric-branch-witness@v3` cover the full fusion-category
  nondegeneracy locus, not only the M1 open set. The proposer uses sparse exact polynomials,
  independently localized
  associator-block determinants, Smith normal form for unit-character equations, retained
  finite-torsion relations, and either an exhaustive zero/nonzero partition of the bounded
  residual nonunits or an exact identity in the complete transformed localized ideal. Sparse is
  a representation choice here; Smith reduction, branch contradictions, and ideal membership
  are the proof steps. When the redundant unit-binomial list would make the square left Smith
  transform pathological, an exact rational row basis is transformed and every unselected
  binomial remains an ordinary generator; no equation is discarded.
  Version 1 is used when those structural checks close every branch. In version 2, each
  structural survivor is rebuilt as its complete branch ideal after exact zero substitution and
  removal of common monomial content supported only on branch units. A bounded Gröbner
  computation may propose a localized membership identity for that ideal, but its degree ladder
  and engine result are not trusted.
  The replayer rebuilds the complete pentagon generator list and every distinct nontrivial
  determinant from `N`, validates the trace, repeats the exact analysis, compares its canonical
  document, and independently checks that the branch masks form the full partition. For version
  2 it then reconstructs every surviving normalized branch, binds the complete generator hash
  and independently rebuilt product of branch units, and verifies the embedded
  `b^s = sum c_i f_i` identity with sparse rational arithmetic. Structural closures plus
  membership closures must cover the partition exactly once. It rejects a changed policy,
  determinant scope, analysis count, branch row, branch normalization, unit set, generator hash,
  saturation element, or cofactor. Proposer caching is therefore outside the trust boundary.
  Version 3 is used when one ordinary cofactor identity proves `1` lies in the complete
  transformed localized ideal. Replay reconstructs that complete ideal and checks the identity
  directly. It deliberately records `branch_partition_exhaustive=false`: no exponential branch
  table is asserted. The mutually exclusive positive checks
  `binding_global_membership_scope`, `global_localized_ideal_closed`, and
  `global_membership_replay` carry the completeness claim instead.
  `ring_result@v2` requires the corresponding branch-policy/partition checks for v1/v2 or the
  global-scope/closure checks for v3; pivot-stratum rows remain ordinary cofactor witnesses.
  Finite-field support reduction can propose original input columns for v3, but exact `QQ`
  re-solving, cofactor emission, and independent replay are mandatory. A modular miss or accident
  cannot admit a witness.
- **The replayer's trust base**: Base rational arithmetic (+ Nemo cyclotomic-field arithmetic
  for hexagon witnesses) + `SparsePolys` (own monomial orders, multivariate division, Buchberger
  criterion, standard-monomial count — textbook primitives, no Groebner engine) + the check
  chain in `Witness._replay`.
- **Emptiness witnesses are a single identity**: `bub^s = Σ c_i f_i` (with `bub = 1, s = 0` for
  plain unit-ideal claims). SOUNDNESS BINDING: the replayer rejects any stored `bub` that is
  neither the constant 1 (the stronger claim `1 ∈ I`) nor the INDEPENDENTLY REBUILT bubble
  product — a forged saturation element proves nothing and fails `binding_bub`.
  The untrusted search may discover this identity in a generator subideal. This is sound because
  membership in the subideal implies membership in the full ideal; it is not an assertion that
  the ideals are equal. The witness uses full-list indices and hashes/replays the complete list.
  A core miss has no meaning, and cores are never used to enumerate positive solutions.
  Discovery may bypass Gröbner search when exact division constructs either a one-generator
  monomial identity or a two-generator localized identity. These are not special trust paths:
  emission checks the polynomial equality in-engine, serializes the same sparse cofactor row,
  and the independent replayer applies the ordinary `bub^s = sum c_i f_i` check.
  Bounded exponent search is proposal-only. If a full principal saturation proves the localized
  ideal empty, its exact stabilization exponent is retained and used directly for the cofactor
  lift even above the configured search `smax`; replay checks the resulting identity in the same
  way. Likewise, a near-full geometric generator prefix is promoted to the full allowed set,
  because omitted reductions can make a smaller ideal far harder without strengthening the
  theorem.
- **Wired in as designed (staging step 3)**: `pentagon_completeness(...; witness=path)`,
  `hexagon_completeness(...; witness=path)`, `pentagon_strata_certificate(...; witness_dir=dir)`
  — emission is flag-and-continue (an emission failure is recorded, never touches the verdict);
  radical-path claims record an honest `engine-cited` residual until squarefree witnesses land.
  Ordinary pentagon and hexagon vdim witnesses are replayed immediately when emitted. Production
  hexagon-completeness grades accept only theorem or replayed-witness trust; an engine-only
  radical count remains evidence but cannot cross that admission boundary. The pentagon witness
  is explicitly scoped to `main_gauge_slice`. The separate positive-F coverage fast path combines
  that replay with
  terminal per-point verifier accounting and replayed non-M1 pivot-zero emptiness witnesses on a
  globally covering M1 partial gauge slice. Its deterministic cover policy is recorded separately
  from the effective product or per-pivot route; only the combined artifact may claim global
  gauge-orbit coverage. Exact
  `Aut(N) semidirect Gauge` quotient completeness remains a separate certificate.
- **Presolve-localized positive vdim**: a `pentagon_localized_vdim` witness carries the exact
  elimination trace but no trusted reduced generators or localization factors. The replayer
  reconstructs the denominator-cleared reduced ideal, propagates every original M1-backed 1x1
  nonvanishing condition, rebuilds the sparse Rabinowitsch inverse equations, and then applies the
  same cofactor/division/Buchberger/standard-monomial checks. Tampering with the independently
  derived factor count is a negative-control failure.
- **Evidence**: the current round-trip fixture has 5 positive replays (Ising: R4 vdim 4 +
  hexagon vdim 4 over Q(ζ₈); Fibonacci: R4 vdim 2 + one product-covered stratum +
  hexagon vdim over Q(ζ₅)) + 2 NEGATIVE controls (a
  tampered vdim claim fails `claim_vdim`; a forged bub fails `binding_bub`) — the replayer is
  proven non-vacuous. `c4_test.jl` separately covers localized trace replay, product scope,
  resume, trace tampering, a toric EMPTY round trip, toric-analysis tampering, retained
  Smith-torsion, an inconsistent character system, and a Fibonacci positive control whose branch
  must survive. It also covers v3 global membership, exact finite-field-support compaction followed
  by `QQ` recheck, materialized-versus-streamed hash equality, durable replay, and tamper
  rejection. The real `R7_029` artifact reconstructs 73 determinants and a 12,491-generator
  transformed localized ideal, then replays one 23-support identity plus all three gauge strata.
  In the formal C4 campaign, its first attempt crossed the soft 8 GiB pressure envelope and made
  no scientific claim; a same-snapshot 10 GiB resume emitted the replayed artifact. The complete
  18-active-plus-six-invalidated barrier then passed before `autotqft-rules@0.2` harvest.
  A concrete exact `R6_013` fusion category is verified directly as a further
  negative control against false NOCAT promotion. A separate constructive verifier rebuilds the
  entire `Rep(D(S3))` fusion table and its tensor-closed six-simple `R6_015` subcategory, providing
  another positive control independent of the pentagon-search route. The exact `R6_026` F-table
  fixture is a third control: the solver found positive candidates before a downstream
  completeness timeout, and the exact fusion-category verifier must preserve that existential
  evidence rather than allowing any NOCAT fallback. `witness_roundtrip.jl` regenerates the
  round-trip fixture.
  The certificate campaign has since reached 353/353 engine-free replays
  (docs/reports/stage1-standard-audit-2026-07-22.md).
