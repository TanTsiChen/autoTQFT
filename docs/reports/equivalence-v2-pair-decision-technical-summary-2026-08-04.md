# How the equivalence@v2 candidate-pair decision judges a pair — technical summary

**Date:** 2026-08-04; dual-label-basis successor 2026-08-05
**Scope:** the proposal-only candidate-pair orbit decision
(`prototype/jl/src/MatrixEquivalence.jl`, driver
`prototype/jl/matrix_equivalence_driver.jl`; design owner
`docs/design/equivalence-v2-candidate-pair-decision.md`; route authority
`docs/reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md`
Section 3, route 3)
**Authority:** sound terminal evidence for one frozen candidate against one
frozen reference, with `INDETERMINATE` permitted; ruleset
`equivalence@v2-candidate-pair-orbit-decision@proposal-v2`; no rule release,
no global quotient, no census, no catalogue re-key. The successor does not
reinterpret the historical same-label-domain proposal.

## 1. The proposition being decided

Two skeletal matrix parents (`spec@v2`/`spec@v3`) on independent finite label
bases, each already PROVED at the requested profile (`fusion_category`: matrix
pentagon + rigidity; `braided_fusion_category`: additionally both matrix
hexagons), are monoidally (resp. braided-)equivalent if and only if there
exist

- a unit-fixing based-ring isomorphism
  `sigma: candidate target labels -> reference source labels` between their
  complete fusion tensors, and
- one invertible matrix `U^{ab}_c in GL(N^{ab}_c)` on EVERY nonzero fusion
  space — the full gauge group, unit-adjacent spaces included —

such that, in the landed checker convention
(`equivalence@v1-joint-fr-gauge@2` lifted blockwise; source-basis rows,
target-basis columns),

    F_candidate = U_left · F_reference^sigma · U_right^{-1}   (every block)
    R_candidate = U^{ab}_c · R_reference^sigma · (U^{ba}_c)^{-1}   (braided)

where `U_left`/`U_right` are the path-space Kronecker products
`U^{ab}_e ⊗ U^{ec}_d` and `U^{bc}_f ⊗ U^{af}_d`.

The persisted mapping direction is
`candidate_target_labels_to_reference_source_labels`; every gauge block and
polynomial coordinate is keyed on the candidate target basis. Object labels
are transported in all six F keys and all three R keys. Multiplicity indices
are Hom-basis coordinates, not object labels, and are handled by the GL blocks
rather than by a discrete index permutation. The positive checker receives
every target block, with non-unit blocks arbitrary and unit-adjacent blocks at
the convention-fixed identity; the negative polynomial proposition still
quantifies over the full gauge group as described below.

- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  — for fixed fusion data the gauge orbits are exactly the fibers of the
  equivalence quotient, and the finite based-ring relabelling group
  completes monoidal equivalence. This is the statement that makes "same
  orbit under `Aut(N)`-then-`prod GL`" the same proposition as "equivalent
  category".
- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  — its simultaneous F/R gauge action and the corresponding
  based-ring-relabelled orbit description provide the braided analogue:
  the displayed joint F/R equations decide braided equivalence on the
  already-proved parents. Its separate scalar-coboundary stabilizer result
  is used later only to slice proposer witness search; it is not part of a
  terminal verdict's soundness argument.

## 2. Reduction to a polynomial consistency question

For each `sigma`, existence of the gauge is encoded as solvability of one
polynomial system over an exact coefficient field:

**Variables.** For every nonzero fusion space `(a,b,c)` with
`n = N^{ab}_c`: the `n^2` entries of `U^{ab}_c` and the `n^2` entries of an
adjoined two-sided inverse `V^{ab}_c`. When the parents' exact F/R values
are not all rational, one extra variable `z` carries the coefficient field.

**Generators.**

1. The minimal polynomial of `z` (coefficient home: the released
   `cyclotomic@v1` route with the complete `embedded_primitive@v1`
   fallback; every exact value is mapped losslessly to a `QQ`-polynomial in
   `z`, so the whole system lives in `QQ[z, U, V]`).
2. For every ordered label quadruple `(a,b,c,d)` with nonempty path
   spaces, the inverse-free clearing of the block equation:
   `F_candidate-block · U_right − U_left · F_reference^sigma-block = 0`,
   entrywise. The equations are at most quadratic in gauge entries.
3. The same for R blocks at the braided profile
   (`R_candidate · U^{ba}_c − U^{ab}_c · R_reference^sigma = 0`; linear in
   gauge entries).
4. `U V − I` and `V U − I` on every variable space. This is the exact
   localization "every determinant inverted": points of the system are
   precisely INVERTIBLE gauges satisfying the transform.

**Full-gauge quantifier, mechanically.** Spec parents keep unit-slot
F blocks implicit at the contract-fixed canonical scale-1 identity. The
generator loop therefore also emits every unit-involving block equation,
substituting the implicit identity blocks on both sides through the same
general blockwise transform. Preservation of the unit blocks — which forces
unit-adjacent gauges into a common scalar — is thus a consequence of the
generated equations, and the open
`NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED` obligation is never
consumed by a terminal verdict.

**Relabelling exhaustion.** The unit-fixing based-ring isomorphisms are
enumerated completely (object-colour pruning for speed; every completed
bijection is rechecked against the complete fusion tensor). If none exists,
the pair is `DISTINCT` by the exhaustive necessary-invariant exclusion, as
in the released v1 adapter. A monoidal equivalence always induces such an
isomorphism, so the `sigma` loop loses nothing.

## 3. The negative judgment: DISTINCT

For a fixed `sigma`, the system has a solution over the complex numbers iff
it has one over `QQbar` iff its ideal in `QQ[z, U, V]` is proper (Hilbert
Nullstellensatz; the adjoined irreducible minimal polynomial of `z` makes
`QQ[z]/(m)` the declared field, and a Galois conjugate solution transports
to the designated embedding, so consistency is embedding-independent).

The judgment is therefore: the pair is `DISTINCT` exactly when EVERY
`sigma`'s ideal is the unit ideal — and the engine's word for that is never
trusted. Per `sigma`:

1. a Groebner basis is computed (`Singular.std`, degrevlex, no configured
   degree/term/time/memory truncation);
2. if it contains a nonzero constant, an exact cofactor identity
   `1 = sum_i c_i · f_i` is extracted against the ORIGINAL generators
   (`Singular.lift`), and re-verified in-engine;
3. the certificate — explicit target-to-source label map and direction,
   deterministic target-basis variable order, coefficient
   field descriptor, the complete serialized generator list, the sparse
   cofactors, and the SHA-256 of both frozen input files — is then replayed
   without the Gröbner engine before the verdict is emitted: the replayer
   rebuilds every generator from the frozen spec files and the certificate's
   target-to-source map using the same audited proposition compiler, requires exact
   generator agreement, validates the complete based-ring isomorphism and
   ruleset/encoding contract, and evaluates
   `sum c_i · f_i = 1` by sparse exact rational arithmetic
   (`SparsePolys`), with no Groebner engine anywhere in the replay path. This
   is engine-independent replay, not an implementation-independent derivation
   of the generator system.

A failed lift, a failed in-engine identity, or a failed self-replay makes
the whole decision `INDETERMINATE` — a broken certificate is never
downgraded to a weaker verdict.

Soundness of the negative: a replayed unit-ideal identity is a proof that
no invertible gauge exists for that relabelling over any field extension,
hence (by the Section 1 theorem binding) that no equivalence with that
object map exists; conjunction over the exhausted `sigma` list closes the
existential completely.

## 4. The positive judgment: EQUIVALENT

A consistent system (a nonunit ideal) is only an engine report. The
decision becomes `EQUIVALENT` exclusively through an extracted exact
witness `(sigma, U)` that the separate
`MatrixGaugeWitnessDualBasis.verify_matrix_parent_gauge_witness_dual_basis`
adapter replays to `:PROVED`. It separately validates both label bases,
units and fusion tensors, checks the complete unit-fixing bijection, pulls the
source F/R tables onto the target labels, and only then calls the unchanged
landed same-basis `GaugeClasses.verify_matrix_parent_gauge_witness` core. It is
independent of witness search but not implementation-independent. The
proposer therefore cannot grant itself a positive by supplying a pre-renamed
source table. The search that produces the witness is proposer-only:

1. **Fast path.** If `F_candidate` equals `F_reference` pulled back along
   some `sigma` exactly (and `R` likewise at the braided profile), the
   identity gauge is the witness. Its result records
   `DIRECT_EXACT_WITNESS_REPLAY` and `EXACT_QQBAR`; it does not claim that a
   Gröbner basis ran.
2. **Strict-unit slice.** Otherwise the search solves the smaller system
   with unit-adjacent gauges fixed to the identity — sound for the
   POSITIVE direction because any strict-unit solution is trivially a
   full-gauge witness.
3. **Torus anchors.** The solution set of a consistent system is a torsor
   under the scalar-coboundary stabilizer
   (scientific-ref:
   Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1), so
   it is positive-dimensional. Deterministically chosen one-dimensional
   fusion spaces whose coboundary weight vectors reach the full weight
   rank are anchored to `u = 1`; over an algebraically closed field every
   orbit meets that slice.
4. **Zero-dimensional extraction.** A lex Groebner basis of the sliced
   system feeds the released triangular extraction
   (`Solve.solutions_from_gb`, `Solve.solutions_via_triang`) over exact
   `QQbar`. Solutions are filtered to the designated embedding root of
   `z`, assembled into invertible blocks, completed with identity
   unit-adjacent matrices, and handed to the landed checker.
5. **Declared retry bound.** If the slice degenerates, deterministic extra
   affine slices are added and the solve retried
   (`WITNESS_SLICE_ATTEMPTS = 3`). This constant bounds ONLY the witness
   search: it is a declared proposer-only search control in the sense of
   the repository's bound-typing invariant.

An extracted branch records `QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY` and
`EXACT_QQBAR_AND_QQ_GROEBNER`, keeping its operational provenance distinct
from the direct fast path without changing the scientific verdict criterion.

A search miss — including "the ideal looked nonunit but nothing
extractable was found" — leaves that `sigma` unresolved and the overall
outcome `INDETERMINATE`, with the unresolved relabellings recorded in
evidence. Failure to find a witness is never a refutation.

Soundness of the positive: the landed checker mechanically verifies the
defining equations of Section 1 on complete exact data; a `:PROVED` replay
is the equivalence witness and does not rely on the search history. This is a
claim about search independence, not implementation-independent assurance.

## 5. Outcome vocabulary and fail-closed paths

- `EQUIVALENT` — replayed witness (Section 4). Evidence carries the explicit
  target-to-source mapping direction and map, the full serialized exact
  target-basis gauge, and the checker ruleset.
- `DISTINCT` — either the exhaustive no-isomorphism exclusion, or one
  replayed unit-ideal certificate per relabelling (Section 3).
- `INDETERMINATE` — unresolved relabellings, failed certificate
  self-replay, a profile check that did not prove, or any implementation
  failure. Operational states never collapse into verdicts.
- `UNSUPPORTED` — remaining exact-verifier capability boundaries; differing
  object-label names are no longer one of them.
- `INPUT_INVALID` — contract failures (unknown profile, malformed exact
  data).

For every valid profile, both caller paths are bound by exact SHA-256 and byte
count before computation and rechecked afterward. A detected replacement is
nonterminal. Every outcome after successful input binding carries those
bindings, so a persisted result cannot silently float to different input bytes. Production callers must supply
content-addressed immutable paths; the core does not add a temporary-file write
for every pair.

The braided and fusion profiles are decided independently; a braided
`DISTINCT` does not assert fusion-level distinctness, and vice versa.

## 6. What was validated

- **Literature anchor (negative):** the two committed Rep(A4)-ring parents
  (trivial vs the strictly `Z3`-invariant nontrivial `H^3(V4,U(1))` class)
  decide `DISTINCT` at the fusion profile with both relabellings'
  certificates replayed engine-free — agreeing with the pinned
  Etingof--Gelaki--Ostrik two-class certificate
  (scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2).
- **Literature anchor (positive, genuine multiplicity):** the Rep(A4)
  self-pair pulled back along its nontrivial `1p <-> 1pp` automorphism and
  gauged by a non-diagonal `GL(2)` change on the `N^{3,3}_3 = 2` space
  (plus non-unit scalars), with every reference label including the unit
  renamed, decides `EQUIVALENT` at BOTH profiles; the discovered witnesses
  replay through the dual-basis checker and unchanged landed core.
- **Multiplicity-free embedding:** pointed `Z2`, `Z3`, and `V4` cocycle
  controls agree with the released scalar `equivalence@v1` classification
  on the same tables; the `V4` order-three pullback forces a nontrivial
  discovered relabelling.
- **Dual-basis positive/negative controls:** disjoint label names (including
  different unit names) preserve an exact Z3 positive; the Z2 negative still
  emits and replays its unique unit-ideal certificate; an order-three V4
  pullback proves only under the correct target-to-source composition; and the
  non-diagonal braided Rep(A4) control exercises matrix F/R transport.
- **Fail-closed:** incomplete coordinate universes, a braided request without
  complete R data, rank-mismatched or repeated-image maps, a
  fusion-nonpreserving or unit-changing bijection, source-keyed gauges,
  missing or singular target gauge blocks, a one-coordinate mutation of the
  transported braided R table, reversed mapping-direction tags, unknown
  profiles, and tampered cofactors all land on the correct nonterminal,
  rejection, or `DISPROVED` path. The unchanged same-label core separately
  replays its legacy identity witness.
- **Certificate contract:** same-process engine-free replay rejects mutated
  cofactors, target-to-source maps or directions, rulesets, and generator
  encodings. A separate persisted-result replayer now binds and rereads exact
  candidate/reference/result bytes, re-proves the requested parent profiles,
  and re-exhausts the finite unit-fixing map set before replaying the terminal
  proof. Its 127-assertion CLI battery launches a new process per replay and
  covers all three terminal proof kinds, route/arithmetic and profile
  mutations, equal-rank `Vec(Z4)`/`Vec(V4)` ring exclusion, and complete
  two-map `Z3` unit-ideal coverage with missing/duplicate rejection. The
  receipt itself does not attest process history or producer provenance.

## 7. Boundary

This procedure attempts ONE pair and emits only proof-carrying terminal
outcomes; a proper ideal whose exact witness is not found remains
`INDETERMINATE`. It does not enumerate orbits, count classes, present the
geometric quotient, provide a canonical form or catalogue key, solve
pentagon/hexagon systems, or release any rule. Its negative replay is
Gröbner-engine-independent but still shares the proposition compiler with the
proposer; the persisted replayer also shares that compiler and the parent
loader, so a distinct negative compiler remains a release requirement. The
released candidate-equivalence adapter continues to fail closed on matrix
pairs until the rule-evolution human gate. Those obligations remain owned
by D3.3/D3.4/D3.6 and ADR 0016 D6 as before.
