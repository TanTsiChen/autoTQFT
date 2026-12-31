# Replayable completeness witnesses (S2/D1)

**Status:** implemented claim-scoped exact-witness contract, not a second solver
owner or a global completeness rule. The mathematical implementation is
`prototype/jl/src/Witness.jl` plus `prototype/jl/src/SparsePoly.jl`; its frozen
round-trip fixture is `prototype/fixtures/witness_roundtrip.json`.

**On this page**

- [The witness (per completeness claim)](#the-witness-per-completeness-claim)
- [The replayer (exact sparse arithmetic — no Groebner search engine)](#the-replayer-exact-sparse-arithmetic--no-groebner-search-engine)
  - [Exact Laurent-character hexagon witness](#exact-laurent-character-hexagon-witness)
  - [Exact coefficient-field binding](#exact-coefficient-field-binding)
- [Cost and current execution boundary](#cost-and-current-execution-boundary)
- [Implementation notes (what actually landed)](#implementation-notes-what-actually-landed)

Problem this solves: an engine's `std`/`vdim`/`saturation` result alone does not
certify the claimed ideal membership or count. The witnesses below permit a
separate exact checker to prove those statements without trusting Singular's
search. The checker still trusts its input interpretation, mathematical
proposition compiler, exact arithmetic and replay implementation. In particular,
the emitter and replayer share the backend-generic equation builders in
`Solve.jl`; different arithmetic does not independently qualify those builders.
Complete category verification has its own predicate/coverage implementation
and trust boundary, not just a Nemo/Calcium dependency. See the
[assurance contract](../VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md).

## The witness (per completeness claim)

For an ideal claim over ring `P = QQ[x…]` (or an exact embedded number field
`K[x…]` for hexagons) with
generators `f_1..f_r` (REPRODUCIBLE from N/F — never stored as trusted input):

```
witness@v1 = {
  ordering,                       # degrevlex | lex
  G = [g_1..g_t],                 # the claimed reduced Groebner basis
  cofactors C: g_j = Σ_i c_{ji} f_i,   # sparse polys — membership certificates G ⊆ I
  claim: dim == -1 | vdim == k | dim == 0
}
```

The claim-kind vocabulary is closed at this version: `empty` and `vdim` are
the only admitted values.  An unknown or future string is not allowed to
inherit `vdim` semantics from a compatible field shape.  Artifact references
bind the exact file bytes with a streaming SHA-256 calculation; streaming is
only a representation choice and does not replace parsing or mathematical
replay.

Every serialized ordinary polynomial (`G`, `bub`, and each cofactor) has
exactly `nvars` nonnegative integer exponents and finite rational coefficients,
including power-basis coefficients in an exact number field. Boolean or
floating-point exponents are not integers for this input contract. This applies
equally to the sparse verifier representation of localized membership:
`bub^s = sum c_i f_i` is an identity in the ordinary polynomial ring. Allowing
arbitrary Laurent cofactors would falsely prove `1 in (x)` using `x^-1*x`.
Negative exponents belong only to explicit elimination traces, whose
denominators must independently be proved units before substitution. Both
historical dense and current sparse trace encodings retain that interpretation;
generator hashes do not establish the coefficient domain.

The current C8 consumer validates the candidate's mathematical domain, complete
ordered members, parent proofs, witness manifest, safe names and retained bytes
at its Python boundary, then stages those checked inputs for its private native
driver. The candidate has no internal self-hash or authority declaration; the
artifact reference supplies byte integrity, not mathematical validity. The
driver does not repeat that admission protocol. It still interprets exact coordinates, reconstructs
the complete mathematical system and calls the independent witness replayer;
generator, saturation, field, trace and claim bindings inside that replayer
remain mandatory. This distinction does not make a standalone witness trusted
or remove its original proof-reference checks.

## The replayer (exact sparse arithmetic — no Groebner search engine)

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
     count, no algebra at all;
   - `#V(I) == r` for a zero-dimensional ideal over `QQ` or any declared
     characteristic-zero number field ⟺ the exact
     trace pairing `(a,b) ↦ Tr(m_ab)` on `A=P/I` has rank `r`. In characteristic zero its
     radical is the nilradical, so this rank is `dim(A_red)`, the number of geometric points
     without multiplicity.

The distinct-point replay constructs the standard-monomial basis from the already replayed
Groebner basis, reduces every basis product with `SparsePolys`, builds the trace Gram matrix,
and computes its rank by exact field Gaussian elimination. It does not construct or trust
`radical(I)`, and it also covers finite algebras that are not generated by one primitive
element. The radical engine may propose the expected rank, but only the trace replay can admit
that count.

Dimension-only replay counts the complete standard-monomial set by disjoint
exponent intervals. Between successive leading-exponent thresholds, the same
generators divide a prefix, so the interval width multiplies its exact suffix
count. A suffix with no remaining divisibility constraints contributes its
whole pure-power box volume. This is an exact count, not a sample or cap, and
uses arbitrary-precision integers. Trace-form replay still materializes the
complete quotient basis, reusing the already checked count when available;
scheme length is never substituted for distinct geometric-point count.
Count-state and basis-completion observations are verdict-inert.

For a full-ideal child atlas, the producer invokes this mathematical leaf
replay once as part of the exhaustive cover replay.  The cover additionally
rebuilds the deterministic tree, checks every leaf's metadata and count, and
binds the total.  The strict result replayer later repeats the entire atlas in
a fresh process.  A second producer-side replay of the same leaf before the
cover would add computation but no independent implementation, proposition,
or process boundary, and is therefore not part of the contract.

### Exact Laurent-character hexagon witness

There is a theorem-equivalent second presentation for a complete hexagon system when every
variable has its explicit paired inverse equation and every nonzero generator is a monomial or
binomial. On that all-unit locus, each binomial is canonically

`x^a = c`, with `a in Z^n` and `c != 0`.

Let `A` contain all distinct character rows and let `c` contain their exact constants in `QQ` or
the declared exact embedded coefficient field. Over an algebraic closure:

1. the system is consistent exactly when `c^lambda = 1` for every
   `lambda` in the complete integer left kernel of `A`;
2. if `rank(A) < n`, a consistent solution set has positive dimension;
3. if `rank(A) = n`, the number of geometric points is
   `[Z^n : rowspan_Z(A)]`, the product of the nonzero Smith invariants.

The first statement uses that the multiplicative group of an algebraically closed field is
divisible, so a character on the row lattice extends to `Z^n`. In characteristic zero the finite
kernel in the full-rank case is reduced; consequently the Smith index is both scheme length and
distinct geometric-point count. No row may be divided by its exponent gcd: doing so would choose
roots and change the equation.

`hexagon-toric-witness@v1` binds the complete reconstructed generator stream and the canonical
character-row stream. An empty witness carries either a directly checkable unit monomial,
conflicting duplicate character, or explicit nonzero integer relation with `lambda*A = 0` and
`c^lambda != 1`. Replay verifies that relation directly rather than trusting the emitter's kernel
basis. A consistent finite witness is replayed by computing a complete `ZZ`-kernel basis, checking
every constant relation, and recomputing the Smith invariants. Singular is absent from both proof
paths.

This is not a sparse approximation, generator core, or bounded search. It is an exact
presentation of the same complete ideal under mechanically checked applicability hypotheses.
Any non-binomial system falls through unchanged to the general Groebner/trace-form route. The
hexagon solver may use a proved character contradiction to avoid a redundant Groebner search,
but that early empty result remains an untrusted proposal until the witness above replays.

### Exact coefficient-field binding

A hexagon witness declares one of three representations:

- `QQ`;
- `{"cyclotomic": N}` under the exact embedding
  `zeta_N -> root_of_unity(QQBar,N)`; or
- `embedded-number-field@v1`, consisting of a canonical monic irreducible
  polynomial over `QQ`, its degree, and a root index in the exact Calcium root
  order.

The small-cyclotomic search is only an emitter route, controlled by
`cyclotomic_route_max_conductor`. A miss always falls through to the primitive
field generated by all displayed F-values; it has no unresolved,
non-cyclotomic, or completeness meaning. Replay does not rerun that route
choice. It reconstructs the field named by the witness, validates the
descriptor, proves exact input membership under the selected embedding, and
then rebuilds the complete generator stream. In a Galois field, a changed
embedding may still contain the same input values; the changed power-basis
coordinates are nevertheless detected by the generator hash. Thus neither a
route threshold nor abstract field membership alone can authorize a claim.

Saturation claims remain a separate obligation: a saturation certificate is a witness for the
saturated ideal plus cofactor identities `bub^s · h_j = Σ c_i f_i` exhibiting the saturation
containments. Where such a decomposition is not witnessable, the certificate remains residual.

## Cost and current execution boundary

Witness sizes are dominated by nonzero cofactor supports and presolve traces. High-rank C4
systems have tens of thousands of generators, so dense original-variable exponent vectors are
not acceptable. `sparse_stream@v1` hashes one generator at a time as `(variable, exponent)` pairs.
One `Witness` encoder owns its canonical term ordering and byte framing for
Singular, dense sparse-polynomial, native sparse and Laurent representations.
The adapters do not copy the complete system. Shared serialization does not
replace independent generator reconstruction or polynomial certificate replay;
the digest binds the represented equations and does not establish their truth.
Localized traces use the same sparse monomial principle; empty-claim cofactors omit exact-zero
entries while retaining full generator indices. Oversized witnesses remain content-addressed
blobs per ADR 0014.
The implemented flow emits exact witnesses, reconstructs the complete bound
proposition, and checks the certificate with `SparsePolys` and the required
exact coefficient-field arithmetic. Acceptance depends on that replay and the
selected coverage claim, not an engine-name annotation. Missing or failed
replay cannot promote an engine result to proved completeness. The implementation
notes below distinguish the main gauge slice, complement strata, algebraic
point count and global orbit coverage.

A later formal checker may consume these witnesses under a selected E4 claim;
the format does not itself provide a Lean proof or make formalization a
prerequisite for ordinary candidate-directed research.

The enumerator's future exhaustion certificates stay separate (durable subtree records plus an
independent cover replay, per the ring-enumerator design). The current tree counters are
complete-run records only. Groebner witnesses cover the ALGEBRAIC completeness claims;
search-tree exhaustion is a different proof obligation.

## Implementation notes (what actually landed)

- **Generator identity is structural, not stored**: `_pentagon_gens` / `_hexagon_gens` in
  `Solve.jl` are BACKEND-GENERIC (single source of truth); the emitter instantiates them over
  Singular, the replayer over `SparsePolys` (exponent-dict polynomials over `Rational{BigInt}`,
  or a Nemo exact number field for hexagon claims). The witness stores only a sha256 of the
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
  all-M1 Rabinowitsch factors; if that quotient is nonreduced, the same exact trace-form replay
  certifies its distinct localized point count.
  A cost-aware C4 chart records its exact non-M1 gauge complement in both the slice and every
  stratum witness. The replayer reconstructs and rank-validates that complement from `N`;
  resume also checks system kind and pivot/product scope before reusing existing bytes.
  Localized and toric consumers use one complete sparse Laurent trace replay.
  It remains independent of the presolver and checks every pivot, affected
  generator and denominator-clear boundary. Toric determinant reconstruction,
  branch coverage and cofactor premises are still checked separately; sharing
  the trace does not merge their mathematical scopes. Dense witness encodings
  remain readable, but no second dense-Laurent elimination implementation is
  maintained. Internal completed/total observations remain verdict-inert.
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
  membership closures must cover the partition exactly once. Smith limits and the branch
  materialization limit are recorded computational choices, not locks to the current defaults:
  replay validates their integer domains and reconstructs the recorded presentation. An omitted
  full-Smith entry limit retains the existing fixed `3_000_000` convention. Fresh runs default
  to at most 12 residual branch variables; a caller can explicitly select another nonnegative
  limit, with zero declining partitions with any residual nonunit. Exhaustiveness checks
  use exact cardinality and distinct length-matched binary masks, without constructing a second
  exponential mask set; unmet limits never certify an empty cover. Same-attempt resume still
  checks the requested scope and algorithm choices. Replay rejects a changed mathematical
  closure policy, determinant scope, analysis count, branch row, branch normalization, unit set, generator hash,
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
- **The replayer's trust base**: input/field/convention interpretation, the shared
  complete equation builders and applicable localization/coverage premises,
  Base rational arithmetic (+ Nemo/Hecke exact number-field arithmetic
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
  One coefficient-free support proposer serves both sparse presolve and the
  Singular emitter. For `g=u*x`, `f=t+x*h` and monomial bubble exponent `beta`,
  the least power follows from the coordinate inequalities
  `s*beta >= exponent(t)` and
  `s*beta >= exponent(t)+exponent(g)-exponent(m)` for every term `m` of `x*h`.
  The pivot has exactly one nonlocalized variable; its power in `g` is one
  and it divides every residual term. Integer ceilings replace a trial-power ladder;
  nonunit divisibility, the requested power bound and deterministic support
  ordering are preserved. This routing calculation is not a proof. Emission
  still extracts coefficients in the declared exact field and checks the full
  polynomial identity; independent replay is unchanged. A sparse miss requires
  no CAS presentation and continues to the complete general route.
  Bounded exponent search is proposal-only. If a full principal saturation proves the localized
  ideal empty, its exact stabilization exponent is retained and used directly for the cofactor
  lift even above the configured search `smax`; replay checks the resulting identity in the same
  way. When an unbounded emitter already has a proposed target power, it lifts
  that target directly without constructing a separate unused discovery basis.
  For `bub=1`, all powers are the same target. Neither shortcut trusts membership:
  a false target/core fails extraction or the full polynomial identity check,
  and every emitted certificate still requires independent complete-list replay.
  Unknown powers of a nontrivial bubble retain the exact discovery search.
  Likewise, a near-full geometric generator prefix is promoted to the full allowed set,
  because omitted reductions can make a smaller ideal far harder without strengthening the
  theorem.
  Bounded provenance has two complete exact extraction routes plus one untrusted support
  proposer. Within the tracked-width band, a sparse transformation is carried through the same
  bounded standard-basis computation and only the target quotient row is composed. In its lower
  quarter, where rational provenance can suffer coefficient explosion, a finite-field
  transformation may propose a smaller generator support. That proposal has no proof status:
  the emitter must re-prove membership over `QQ`, extract fresh exact `QQ` cofactors, expand them
  back to the complete input width, and check the full identity. A modular miss or failed `QQ`
  recheck falls back to the complete tracked route. Above the tracked-width band, the emitter
  finds the target's bounded-basis quotient support and lifts only those exact basis targets.
  Every routing value is empirically calibrated from pressure cards and A/B
  measurements; it is not machine-learned, a universal mathematical
  constant, a degree/generator/field cap, or a proof boundary. Values such as
  the tracked-width band, its lower-quarter modular-proposal band, the
  near-full promotion fraction, and the per-pivot/product switch may change
  which exact route is attempted first, but never the proposition, admitted
  identity, complete fallback, or verifier. Route-invariance regressions force
  a common target and ideal family through tracked and quotient-support
  provenance, then exercise a redundant 256-generator presentation through
  modular-proposed/exact-`QQ`-readmitted provenance with complete-list replay.
  A separate hexagon regression forces the identical `Vec(Z2)` system through
  both Laurent-character and generic exact Groebner counting.
  Every admitted route reconstructs `bub^s = Σ c_i f_i` against the complete bound generator
  list, and the same engine-free replayer checks it. A route failure is only an emission failure.
  Isolated discovery uses one `Witness.isolated_membership_probe` owner for
  degree-bounded and exact standard bases; the unit-ideal query is the same
  membership question with `b=1, smax=0`. Both engines share positional-variable
  transport, operational timeout and child cleanup. The degree bound changes
  discovery, not certificate acceptance. Neither a missed exponent nor a killed
  child proves nonmembership or nonexistence. Exact cofactor extraction and
  independent complete-list replay remain separate from a probe hit.
- **Current consumers**: `pentagon_completeness(...; witness=path)`,
  `hexagon_completeness(...; witness=path)`, `pentagon_strata_certificate(...; witness_dir=dir)`
  — emission is flag-and-continue (an emission failure is recorded, never touches the verdict);
  ordinary pentagon and hexagon vdim witnesses are replayed immediately when emitted, and a
  vdim/extraction mismatch invokes the exact trace-form distinct-point claim. An engine radical
  count is proposal/diagnostic evidence only: failed or absent trace replay remains residual.
  Production completeness grades accept only theorem or replayed-witness trust. The pentagon
  witness is explicitly scoped to `main_gauge_slice`. The separate positive-F coverage fast
  path combines that replay with
  terminal per-point verifier accounting and replayed non-M1 pivot-zero emptiness witnesses on a
  globally covering M1 partial gauge slice. Its deterministic cover policy is recorded separately
  from the effective product or per-pivot route; only the combined artifact may claim global
  gauge-orbit coverage. Exact
  `Aut(N) semidirect Gauge` quotient completeness remains a separate certificate.
- **Presolve-localized positive vdim**: a `pentagon_localized_vdim` witness carries the exact
  elimination trace but no trusted reduced generators or localization factors. The replayer
  reconstructs the denominator-cleared reduced ideal, propagates every original M1-backed 1x1
  nonvanishing condition, rebuilds the sparse Rabinowitsch inverse equations, and then applies the
  same cofactor/division/Buchberger/standard-monomial checks and, when required, the trace-form
  distinct-point count. Tampering with the independently derived factor count or point count is
  a negative-control failure.
- **Trace-form evidence**: a constructed nonreduced, non-monogenic quotient
  `QQ[x,y]/(x^2,y^2)` replays `vdim=4` and distinct-point rank `1`; a changed point claim is
  rejected. The same exact rank path is exercised over both a cyclotomic field
  and the non-cyclotomic embedded field `QQ(cuberoot(2))`, including a
  non-rational generator coefficient, descriptor reconstruction, and exact
  replay.
- **Laurent-character hexagon evidence**: the non-braided `Vec(S3)` control replays an exact
  character contradiction and the trivial-associator `Vec(Z2)` control replays Smith index two,
  exactly matching its two raw braidings. Changing the stored lattice index fails replay.
  A formerly nonuniform rank-9 hexagon wall with 128 all-unit variables and 886 complete
  generators reduces to 640 canonical character rows of rank 128; an explicit relation has
  nontrivial exact cyclotomic constant and proves emptiness without a Groebner computation. A
  commit-bound audit at `6ef89244f2571f0d32612f70997aa8e2ce0e572f` then reran all 18 historical
  raw-count timeouts: six systems have 512 points, one has 81, and eleven are inconsistent.
  All 18 fusion parents passed the exact checker, every result and witness was unique and
  hash-bound, and all 18 witnesses replayed again in a fresh process. This closes that raw
  hexagon count wall; it does not substitute for per-pair terminal classification or the global
  joint quotient.
- **Evidence**: the current round-trip fixture has 5 positive replays (Ising: R4 vdim 4 +
  hexagon vdim 4 over Q(ζ₈); Fibonacci: R4 vdim 2 + one product-covered stratum +
  hexagon vdim over Q(ζ₅)) + 2 NEGATIVE controls (a
  tampered vdim claim fails `claim_vdim`; a forged bub fails `binding_bub`) — the replayer is
  proven non-vacuous. `c4_test.jl` separately covers localized trace replay, product scope,
  resume, trace tampering, a toric EMPTY round trip, toric-analysis tampering, retained
  Smith-torsion, an inconsistent character system, and a Fibonacci positive control whose branch
  must survive. It also covers v3 global membership, exact finite-field-support compaction followed
  by `QQ` recheck, materialized-versus-streamed hash equality, durable replay, and tamper
  rejection. The bounded-provenance regression separately forces the sparse tracked-basis,
  quotient-support, and finite-field-proposed/exact-`QQ`-readmitted routes, binds redundant
  original generators, and replays every identity against the complete list. A pressure card
  caught an overbroad tracked route on `FR_3_1_0_3`: it exceeded 24 GB and the old exact route's
  wall time. Modular support proposed 7 of 518 columns, fresh `QQ` extraction admitted all seven,
  and the complete endpoint returned to 175.18 seconds at 1.97 GiB with all three witnesses
  replayed. A same-machine `FR_4_1_2_4` A/B rejected broad modular compaction: 205.3 seconds at
  3.38 GiB versus 127.0 seconds at 3.53 GiB for complete tracked provenance. The wider system
  therefore keeps the faster tracked route rather than trading time for a small space reduction.
  `FR_5_1_2_3` likewise closes through complete tracked provenance in 94.8 seconds at 1.85 GiB,
  with both witnesses freshly replayed. These are algorithm diagnostics, not a substitute for
  the governed 23-target barrier.
  The real `R7_029` artifact reconstructs 73 determinants and a 12,491-generator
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
  evidence rather than allowing any NOCAT fallback. The maintained
  `positive_completeness_test.jl` owns the Ising/Fibonacci round trips and the
  forged-saturation/dimension refusal controls; the historical round-trip
  fixture remains unchanged and is not regenerated during ordinary tests.
  The certificate campaign has since reached 353/353 engine-free replays
  (docs/reports/stage1-standard-audit-2026-07-22.md).
