# Multiplicity capability (D3 / I.g / #49) — design

**Audience:** theory-track builders and category research agents
**Status:** current mathematical contracts for complete matrix inputs,
verification and scoped equivalence, alongside the stronger bounded-multiplicity
programme under ADR 0018. The implemented candidate-directed research path is
not a released exhaustive census. Current priority is owned by the
[roadmap](../ROADMAP.md), and implementation/receiving facts by
[Status](../../STATUS.md). A future public product may select a finite
multiplicity window, so every capability required by that frozen window would
be release-blocking. Local matrix verification,
candidate-specific equivalence, global quotient exhaustion, matrix solving,
and multiplicity L0 are nevertheless different propositions: none is a
universal prerequisite for a scalar discovery or for a matrix claim that does
not assert the stronger census. Anchors: ADR 0013 (master
ordering as refined by ADR 0018: mult-free search architecture first →
matrix-valued F/R capability → versioned bounded-multiplicity windows with no
fixed ceiling), ADR 0016 D6 (equivalence@v2 re-key), ROADMAP I.g/W6.
In this document `m_max` always means the maximum fusion coefficient
`max_{a,b,c} N^{ab}_c`; it is never an equation truncation or an operational
budget.

**On this page**

- [1. What lifts, mathematically](#1-what-lifts-mathematically)
- [2. The five stations](#2-the-five-stations)
- [3. What does NOT change](#3-what-does-not-change)
- [4. Dependency order](#4-dependency-order)

<details>
<summary>All sections</summary>

- [1. What lifts, mathematically](#1-what-lifts-mathematically)
- [2. The five stations](#2-the-five-stations)
  - [D3.1 Contracts (exact matrix input; unrestricted equivalence open)](#d31-contracts-exact-matrix-input-unrestricted-equivalence-open)
  - [D3.2 Checker first (verify before solve)](#d32-checker-first-verify-before-solve)
  - [D3.3 Solver (matrix-valued pentagon)](#d33-solver-matrix-valued-pentagon)
  - [D3.4 Global coverage under a continuous gauge group](#d34-global-coverage-under-a-continuous-gauge-group)
  - [D3.5 Window re-close (milestone B)](#d35-window-re-close-milestone-b)
  - [D3.6 The missing first quantifier](#d36-the-missing-first-quantifier)
- [3. What does NOT change](#3-what-does-not-change)
- [4. Dependency order](#4-dependency-order)

</details>

The current candidate-directed matrix research release does not select that
exhaustive window. Its complete-input checker, structured construction and
candidate-local completion may advance without a general quotient or matrix
ring enumeration. D3.4--D3.6 retain the stronger coverage obligations only for
claims that actually assert them; they are not predecessors of every P1-A
construction or complete supplied-object verification.

**Test vectors in hand:** the (G2)_3 Kac–Peterson determination (rank 6, `m_max = 2`,
numerical modular data with a checked rounding margin,
`prototype/fixtures/kac_peterson_mult.json`); the neutral
rank-5 factor of (A2)_4 (`m_max = 2`,
`prototype/fixtures/a2_level4_factor_mult.json`); and the union ledger's out-of-window
`multiplicity` boundary annotations. The latter are validation targets, not a substitute
for bounded ring enumeration. The Weyl-sum and Verlinde recognition functions
remain current mathematical controls. Their old source-fingerprint and
fixture-writing campaign is retired; the historical observations are neither
exact category certificates nor a current source-identity decision.
**Corpus reality check (AUD-13, 2026-07-24):** AnyonWiki carries NO true multiplicity
F/R data — all 353 rings are multiplicity-free (multtab N>1 rows: zero corpus-wide),
and the round-trip's lone MULTIPLICITY grade traced to an upstream file shipped with
unresolved git merge-conflict markers (two mult-free cats spliced; the repeated keys
were the splice, not matrix entries). Every union multiplicity row is GH/Kac-sourced,
so matrix-LEVEL F/R validation data must be self-generated (see D3.2).

**Scope correction:** the current L0 enumerator owns only the multiplicity-free
first quantifier `N in {0,1}`. The stations below mostly address a *given*
multiplicity-bearing fusion ring. They do not enumerate the ring list. An exhaustive
multiplicity-window release additionally needs a finite declared `(rank, maximum fusion
multiplicity)` window, a sound exhaustive ring generator for that window, and a
replayed exhaustion certificate. “Includes a multiplicity example” is not
“complete over multiplicity.”

## 1. What lifts, mathematically

With fusion multiplicities N^{ab}_c > 1 every hom space Hom(a⊗b, c) carries a basis
index α ∈ {1..N^{ab}_c}:

- **F-matrices gain multiplicity indices**:
  [F^{abc}_d]_{(e,α,β),(f,γ,δ)} is indexed by the internal channel and its
  multiplicity indices. Even multiplicity-free F can be a nontrivial matrix
  because there can be several internal channels. Its left path-space
  dimension is sum_e N^{ab}_e N^{ec}_d, with the equal right dimension fixed
  by associativity. Pentagon contractions sum over the full path indices.
- **R-symbols become matrices** [R^{ab}_c]_{α,β}. In the accepted joint-gauge
  convention they are basis-expansion matrices
  `c_ab(B_ab)=R^{ab}_c B_ba`: the first index is the source-basis row and the
  second the target-basis column, so
  `R'^{ab}_c=U^{ab}_c R^{ab}_c (U^{ba}_c)^-1`.
- **Gauge changes act through a product of general linear groups**:
  ∏_{a,b,c:N^{ab}_c>0} GL(N^{ab}_c). The multiplicity-free scalar torus is
  already continuous; genuine multiplicity introduces nonabelian factors.
  Gauge freedom affects solving and equivalence, but a complete existence
  witness does not require a global orbit classification.

## 2. The five stations

### D3.1 Contracts (exact matrix input; unrestricted equivalence open)

- Current matrix input is `spec@v3`, `indexing=multiplicity@v2`: exact integer
  N and F/R maps with explicit multiplicity indices. The F key is
  `(a,b,c,d,e,f,α,β,γ,δ)`; coefficients use canonical rational pairs, exact
  algebraic root indices, or rational power coordinates in a shared exact
  `coefficient_field` generator. The `v2` indexing convention is not the retired
  `spec@v2` envelope. Scalar data embed mathematically as the all-indices-one
  slice, not through a permanent old-format reader. The current Rep(A4)
  fixture has undergone a one-time complete exact-value conversion; historical
  bytes and their producing readers remain recoverable in Git. Legacy scalar
  `spec@v1` still serves external numerical recognition, not matrix acceptance.
  Explicit zero N rows and omitted zero rows denote the same coefficient
  function. Input owners check every supplied row before normalizing the
  mathematical view; duplicate zeros, unknown labels and noninteger or negative
  coefficients remain invalid. Parent-dependent R verification and process-local
  C1 reuse compare that function, not row order or sparse/dense encoding. This
  does not rewrite proof subjects, substitute a requested parent receipt or
  relax any F/R coordinate or unit-value obligation.
- Common-field input is mathematical data, not the optional
  `coefficient_coordinates` arithmetic witness. The optional `coefficient_field`
  is one canonical nonrational root literal. A value
  `{"coordinates": [[p0,q0], [p1,q1], ...]}` means
  `p0/q0 + (p1/q1)*theta + ...` in its exact selected embedding. Each rational
  is reduced with positive denominator; one through `degree(theta)` powers
  may be supplied, including trailing zeros. Rationals and independent indexed
  roots remain accepted. Scalar and matrix indexing retain exactly the same
  bases, complete domains and strict-unit equations.

  The native coherence owner consumes one supplied field directly when its
  entries use those coordinates or rationals. Mixed independent roots and
  explicitly selected auxiliary proof routes still use their exact embedded
  arithmetic. No conjugation closure is required for ordinary coherence;
  physical, metric and identity operations remain separately selected. Original
  retention and export preserve the field context without canonicalizing every
  coefficient. Same-N/F binding compares exact values and embeddings, not bare
  coordinate arrays or a field name. This is not gauge equivalence.

  Producers already holding native field matrices may use
  `SpecIO.matrix_spec(...; coefficient_field=(K, exact_generator))`.
  Python method assembly accepts `presentation(..., coefficient_field=generator)`;
  `exact_algebraic.LiteralDecoder(generator)` and the native
  `SpecIO.ExactValueDecoder(generator)` / `SpecIO.decode_exact_value!` read
  selected coefficients without requiring a historical chart, the rest of F,
  or a fabricated category envelope. No partial query proves the category.
  Independent C6 coherence and C7 identity checks share this coefficient-input
  substrate, not the primary equation or orbit implementations. Their selected
  mathematical operations remain separate from ordinary retained-record reads.
  Consumers check explicit strict-unit values before omitting those entries
  from a normalized view. #353's bounded larger-input cost qualification finds
  comparable whole-path times, not a universal speedup; independent review and
  receiving remain separate. Dense power vectors are not necessarily smaller
  or faster on every input.
- `equivalence@v2` (ADR 0016 D6): the catalogue key must decide orbits under
  `prod GL(N^{ab}_c)` together with `Aut(N)`. This is not implemented. In
  particular, an `R^{ab}_c` block for `a != b` maps between two separately
  gauged multiplicity spaces, so its ordinary trace is not intrinsically
  defined as a gauge invariant; a finite collection of convenient traces may
  also fail to separate orbits. Such a catalogue release needs an exact orbit-witness
  procedure or a proven separating invariant/canonical-form theorem on the
  admitted solution locus. Replacing existing multiplicity-free catalogue keys
  would require a mechanically checked mathematical mapping, not equality of
  displayed hash strings or a permanent runtime compatibility layer.

  The current pair engine uses only **self**-braiding traces as a cheap
  necessary braided invariant: the complete multiset of `(N_aa^c, tr(R_aa^c))`
  survives arbitrary GL gauges and object relabelling. A mismatch can prove
  braided inequivalence before constructing a full gauge system; equality
  cannot prove equivalence. The existing persisted replayer recomputes it.
  It needs no pivotal/ribbon qualification and is not used at the fusion-only
  profile; it does not settle semilinear/Galois equivalence or global identity.

  The supplied-witness replayer checks one exact positive
  membership claim: a unit-fixing fusion-ring automorphism pulls back the
  source parent, one complete invertible matrix is supplied on every nonzero
  fusion space, unit-adjacent matrices are fixed to the identity, and every
  transformed F and R block is compared exactly. After checking all vertex
  matrices are invertible, the checker uses `U_left F_source = F_target U_right`
  and `U_ab R_source = R_target U_ba`. Path gauges are direct sums of tensor
  products of those invertible matrices, so cross-multiplication removes exact
  inverses without weakening the witness predicate. A singular proposed gauge
  is still rejected before these equations are considered. The Rep(A4) control
  exercises both its nontrivial `1p <-> 1pp` ring automorphism and a non-diagonal
  `GL(2)` change on `Hom(3 tensor 3,3)`. A separate exact bridge checks the
  common unit scalar of a full gauge and removes it by a scalar coboundary,
  proving that the strict-unit witness convention does not discard such
  equivalences. These are necessary witness primitives, not the
  `equivalence@v2` decision: failure to find or replay a supplied witness does
  not prove inequivalence, and the primitives supply no global orbit coverage,
  invariant-ring generation, canonical quotient point, or exactly-once count.

  The current exact CANDIDATE-PAIR research procedure
  (`docs/design/equivalence-v2-candidate-pair-decision.md`;
  `prototype/jl/src/MatrixEquivalence.jl`) implements the D3.4 audit's admissible
  pairwise route: for two profile-proved matrix parents and every
  exhaustively enumerated unit-fixing based-ring isomorphism, the full-gauge
  polynomial system with every determinant inverted (adjoined two-sided
  inverses; unit-involving blocks generated with the contract-fixed implicit
  identities, so no strict-unit-to-full-`G` bridge is assumed) evaluates the
  pair when no earlier sufficient proof applies. `EQUIVALENT` is terminal only
  through a supplied or extracted exact witness replayed by the separate,
  search-independent checker. `DISTINCT` requires a complete necessary-invariant
  exclusion or one
  exact unit-ideal cofactor identity per isomorphism, replayed without the
  Gröbner engine against generators rebuilt by the same audited proposition
  compiler; a witness-search miss stays
  `INDETERMINATE`. Validation: the Rep(A4) self-pair under its nontrivial
  automorphism plus a non-diagonal `GL(2)` gauge replays `EQUIVALENT` at
  the fusion and braided profiles; Rep(A4) versus the nontrivial-cocycle
  parent replays `DISTINCT`, agreeing with the pinned
  Etingof--Gelaki--Ostrik two-class certificate; pointed `Z2`/`Z3`/`V4`
  controls agree with released scalar `equivalence@v1` classifications.
  This supplies sound proof-carrying terminal branches, not a total pairwise
  decision: the positive proposer is incomplete and the negative proposition
  compiler is not independently implemented. It is available through the public
  `compare_matrix` research verb and retained-evidence readers; the existing
  `@proposal` ruleset labels do not make that implemented route unavailable.
  It supplies no global quotient, census, exactly-once count, catalogue re-key
  or product rule release. An unresolved pair leaves the complete parents'
  validity intact without counting them as proved distinct.

### D3.2 Checker first (verify before solve)

Extend the E2 ladder to matrix-valued data: pentagon/hexagon evaluation with
multiplicity sums and explicit rigidity predicates. Unitarity is a separate
existential compatible-metric problem: singular values and `R R†` in an
arbitrary `GL` presentation depend on the chosen bases and cannot certify
unitarizability. A unitary claim requires supplied or constructed positive
Hermitian forms and an exact check that F and R are unitary with respect to
those forms. Modular S/T remain label-indexed scalar data after the necessary
pivotal/spherical/ribbon structure has been supplied or constructed.
Historical checker evidence includes validation of the matrix pentagon on both retained F-level
vectors (embedding regression + Rep(A4) control). The proposal-only compatible-unitary
metric checker also passes Rep(A4)'s exact `N^{3,3}_3=2` witness and rejects
Hermiticity, positivity, completeness, and associator-isometry mutations; failure of
one supplied metric never proves non-unitarizability. Independent Kac–Peterson/Verlinde
recomputations numerically recognize the N-level data of the two historical
external-union multiplicity controls: (G2)_3 has rank 6 and `m_max = 2`; the neutral factor
of (A2)_4 has rank 5, `m_max = 2`, and its sole coefficient greater than one is
\(N^{(1,1),(1,1)}_{(1,1)}=2\). The exact matrix hexagon checker and one
independently constructed matrix F/R control now exist; general matrix F/R
solving remains open.

Validation vectors, in order (corrected per the AUD-13 corpus reality check — no
published machine-readable matrix F/R exists in our corpora):
(1) **the embedding regression — DONE (2026-07-24)**: the then-current
`spec_to_v2` lift checked the all-indices-one specialization. That retired
format adapter is not a current entrypoint. Current controls embed complete
scalar `spec@v3` data with `independent_scalar_c6.matrix_transport` and compare
the full matrix verdict; altered and missing coordinates retain their
scientific failure semantics. The old regression remains historical evidence,
not a requirement to restore the v2 reader;
(2) **external N-level recognition — numerical control completed
(2026-07-25)**: (G2)_3 and the neutral rank-5 factor of (A2)_4 are independently
recomputed from Kac–Peterson S and Verlinde N at 60 decimal digits with a 1e-30
admission margin. These residual checks are not certified error bounds or exact
modular/category proofs. Their F/R-level data remain a later self-generation target. The
`GH:5fieldsx` identity is still rechecked against the pinned source during the lossless
external-source sweep; the local fixture does not replace native-profile source-record
validation or any stronger exact category mapping required by the selected claim;
(3) **a self-built small matrix example — DONE (2026-07-24)**: Rep(A4), rank 4 with the
genuine N^{33}_3 = 2 channel (the current exact constructor is
`prototype/autotqft/completion/representations.py::alternating_four`; the retained
fixture is `prototype/fixtures/mult_control_a4.spec.json`): 123 exact F entries and 15 exact
R entries constructed from explicit representation matrices, intertwiners, and
the symmetric flip; matrix pentagon and both matrix hexagons are PROVED. The
control uses exact-root v3, preserving all values of its original v2 form, and
passes after a non-diagonal `GL(2)` joint F/R gauge change. The control surfaced
two CONTRACT clauses normative for every matrix
producer: (i) every in-box entry is EXPLICIT, exact zeros included — absence means
"not computed", never "zero"; (ii) the unit-slot intertwiner gauge is FIXED at the
canonical scale-1 identity in this checker's input convention. Rescaling a
unit intertwiner without correspondingly transforming the category data is
not a valid presentation change; the full-gauge witness bridge above is a
separate operation.

A second fusion-only parent for the same based ring is now constructed from
the nontrivial strictly `Z3`-invariant class in `H^3(V4,U(1))`. Its normalized
cocycle is mechanically checked without a bounded cochain search, its 123
exact F entries pass the matrix pentagon, and the unique dimension-three
object has reconstructed pivotal indicator `-1` rather than `+1`. The
Etingof--Gelaki--Ostrik `n=3` classification shows why both parents, not only
`Rep(A4)`, are mandatory in the D3.4 control quotient. This theorem-backed
ring-specific route does not replace a general product-`GL` quotient
algorithm.

#### Complete splitting-basis certificates

Structured inputs can propose a sufficient associator certificate without
enumerating a ring window or expanding every four-object pentagon. This is a
mathematical method for a supplied presentation, not permission for a producer
to approve itself. Trusted adoption follows the
[candidate-specific method policy](agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research).

Fix an exact characteristic-zero field K and positive integer vector-space
dimensions `d_a`, with `d_unit = 1`. For every positive `N[a,b,c]`, supply
exact maps `J_ab^(c,alpha): V_c -> V_a tensor V_b`, one per multiplicity
index. Require every concatenated binary splitting
`direct_sum_(c,alpha) V_c -> V_a tensor V_b` to be square and invertible,
and every unit map to be the identity. Dimensions, all channels and all
matrix entries are part of the certificate, not inferred from a family name.

In the stored row-expansion convention, check the following entire matrix
equality for every triple of input simples, output simple and left path:

```text
(J_ab^(e,alpha) tensor I_c) J_ec^(d,beta)
  = sum_(f,gamma,delta) (I_a tensor J_bc^(f,gamma)) J_af^(d,delta)
      F[a,b,c,d,e,f,alpha,beta,gamma,delta].
```

This quantifier includes every non-unit F coordinate, explicit zeros and the
contract-fixed unit blocks. A pivot, selected row, numerical residual or
weighted-isometry test alone is insufficient. A proposed coefficient field
must represent every exact input faithfully; failed field construction or
undecided arithmetic cannot become a mathematical negative.

This is distinct from a constructor's checked cyclic-vector reduction. If
`v` generates a simple's full vector space under its actual action operators,
evaluation `T -> T(v)` is injective on intertwiners: an intertwiner vanishing
on `v` vanishes on every operator word applied to `v`. A correctly transported
nontrivial associator does not change this argument. The constructor can solve
all multiplicity coefficients using those evaluated trees after proving the
cyclic span and intertwining premises. This does not authorize the generic
splitting verifier to inspect only a first column: it receives untrusted
splittings, not those module premises, and still checks the full equality above.

The local sufficiency proof is as follows. Composition of complete invertible
binary splittings gives an invertible realization of each full labelled
binary tree in the same ordinary tensor-product vector space. The checked
triple equalities identify each elementary reassociation with its actual
change of basis, acting on multiplicity coordinates and as the identity on
the terminal simple vector space. Tensoring and composing those equalities
identifies either four-object pentagon path with the same endpoint change of
basis. The endpoint realization is injective, and every terminal dimension
is positive, so equality of the realized maps implies equality of **every**
pentagon coefficient. This derives the pentagon; it does not assume source
coherence or invoke Mac Lane coherence backwards. The tensor-functor
compatibility diagram supplies the standard context, not a substitute for
these explicit premises and this local argument
([EGNO, section 1.4](https://math.mit.edu/~etingof/tenscat1.pdf)).

The same checked premises also prove associator invertibility. For a fixed
input triple, concatenate the left and right trees across **all** terminal
simples and multiplicity paths to obtain square invertible matrices `B_L`
and `B_R`. The full triple equalities say
`B_R^-1 B_L = direct_sum_d (transpose(F_d) tensor I_(d_d))`.
Each `d_d` is positive, so invertibility of the left side forces every F block
to be invertible. With a graded ambient associator A, replace the left side
by `B_R^-1 A B_L`; every diagonal entry of A is checked nonzero. This is a
local linear-algebra consequence of the complete basis checks, not an
assumption of unitarity or intertwining from the constructor. The sufficient
route therefore returns after the full basis proof: it does not transport F
again, calculate its determinants again or count an unused generic pentagon
denominator. Missing or rejected certificates retain the full generic path.

A complete projection-gauge presentation can supply the same type of
certificate on vector-space duals: transpose each projection P to obtain J.
Transposing `P_ec (P_ab tensor I)` reverses its composition into
`(P_ab^T tensor I) P_ec^T` and preserves its scalar F coefficients. Full
vertical splitting becomes full horizontal splitting. Use the ordinary
transpose, not an inverse or conjugate transpose. These dual-space maps are
not automatically the original representation/module/metric export.

This is a **sufficient certificate**, not a necessary condition on fusion
categories or an algorithm deciding whether a fiber realization exists.
Some valid categories have no such certificate. Missing or rejected bases
do not refute the category. C1, rigidity, the full input contract and any
requested braiding, metric or higher structure remain separate obligations.
The verifier integration retains the existing canonical checks of those
obligations; the basis proof discharges associator invertibility as above. It grants no TQFT,
equivalence, novelty, unitarity or representation-theoretic claim.

The same proof can use a nontrivial **graded ambient associator**. The optional
`graded_associator` object in the existing auxiliary input supplies a finite
`multiplication_table`, zero-based `unit`, complete `object_grades` (one group
index for each vector coordinate of every simple), and a full cubic `values`
table. These are the actual associator coefficients `alpha(g,h,k)`; a DPR
constructor using an inverse-cocycle convention must supply that inverse.
There is no implicit inversion or assumption that one simple has only one grade.

Check the group unit, inverses and every associativity triple; every alpha must
be nonzero and equal one whenever a grade is the unit. Check the entire cocycle
equation, for all group quadruples, in the same independently checked exact
field as F and the splitting maps:

```text
alpha(gh,k,l) alpha(g,h,kl)
  = alpha(g,h,k) alpha(g,hk,l) alpha(h,k,l).
```

Every nonzero `J_ab^c[(i,j),k]` must preserve the ordered grade product.
The complete triple-tree equation above then has its left side multiplied
coordinatewise by `alpha(grade_a[i],grade_b[j],grade_c[k])`. All other
binary/triple premises stay unchanged. Grade preservation makes these maps
morphisms in the ambient graded category; the full cocycle check supplies
its pentagon. Tensoring the checked triple equalities therefore again gives
equal injective endpoint realizations of both category pentagon paths.
This is the same local transfer argument, now with the explicitly checked
ambient associator, not a strict-vector-space proof applied to twisted data.
See [EGNO, Example 2.3.8 and Exercise 2.3.9](https://math.mit.edu/~etingof/egnobookfinal.pdf),
printed page 28. It does not require or certify ordinary group representations.
A quotient grading is sufficient when every map preserves it and the supplied
ambient associator has the stated values; the full original group need not be
copied into the certificate merely to increase the finite denominator.

The independent `verification.category.verify` and
`backends.category_execution.verify_record` accept optional frozen
`splitting_basis` bytes. They contain `simple_modules` with labels and
positive integer `vector_space_dimension`, and the existing `fusion_basis`
channel/injection layout. No new category-spec field is introduced. The
original auxiliary bytes are bound and retained alongside the complete
subject. The native `Verify` owner checks every premise using its existing
exact algebraic decoder and independently checked coefficient image, then
performs sparse binary/triple contractions; absent sparse entries mean exact
zero, not omitted checks. The complete basis proof supplies F invertibility
as well as the pentagon. Bad/missing certificate premises select the full generic
pentagon path, while backend, resource or unexpected implementation failures
remain nonresults. Neither a saved certificate verdict nor current-source
hash matching is used to read a completed result. Generated matrix methods
can explicitly return the complete spec and optional basis through the existing
single-output consumer. Automatic inference is not implemented. Measured
cost and consumer qualification are recorded in the
[integration study](../reports/splitting-basis-pentagon-study-2026-09-21.md).

The public cyclic-inflation S3/A4 constructors record this same basis with the
actual graded associator. A4's matrix verification selects it; the scalar S3
proof does not. These projective coordinates are not ordinary group/module or
metric data. Research methods receive recorded inputs through the same retained
input path; returning them never inherits the parent's proof.

Cost depends on the complete vector dimensions, multiplicities, sparsity,
field degree and coefficient sizes, not rank alone. Measure certificate
construction or transport, all binary and triple checks, the remaining
verification and affected consumers against the current qualified route.
An improvement on one structured input is not a universal fast verifier.

#### Complete near-group source proof

The qualified Evans--Gannon sufficient reconstruction applies to finite abelian
`G`, multiplicity `|G|`, the positive dimension root, a nondegenerate symmetric
unitary bicharacter and all exact source equations. Complete orthonormal binary
inclusions in its strict endomorphism category give the normal-gauge F tables.
Binding every actual supplied coordinate to those basis changes proves both
invertibility and every pentagon. The [qualification](../reports/source-question-admission-audit-2026-09-11.md#source-theorem-coherence-qualification)
states the forward theorem premises and the full coefficient-convention bridge;
finite controls check the transcription, not a universal claim by sampling.

`check_matrix_fusion_domain` owns the complete N/F, normalized-unit and rigidity
checks shared by direct and source-theorem verification. `NearGroupSource`
checks all source premises for both construction and verification; the verifier
then binds the full normal-gauge table, including zeros and multiplicity
indices. Labels and gauge must match; no equivalence is inferred. A constructor
output, source origin, family tag or saved Boolean is never sufficient.
Only mathematical source fields are required. Proposal origin, ansatz/branch
labels, source-blind declarations and historical authority flags are optional
annotations, never mathematical premises or a way to bypass an equation.
Mathematical coefficient fields require exact literals. JSON whitespace and
opaque annotations do not change the premises. The original evidence preserves
all supplied bytes, while mathematical views/reuse project the five source
fields. A `body` annotation in such a source is not a legacy artifact envelope;
stored-byte binding does not become a constructor-input encoding rule.
Research information-access restrictions remain with the research caller.
An unbound auxiliary source returns a nonresult without starting the generic
pentagons. The generic verifier and its independent controls remain available.
The independent category record retains the actual mathematical source bytes
and complete subject. Original packaged sources are projected at the read
boundary, not accepted as an implicit verifier protocol. There is no separate
near-group receipt schema, proof registry or positive
parent requirement. R and physical refinements have separate predicates.

The selected-source identity consumer may use this exact proof as its
normal-form premise. Orthonormal inclusions supply identity Gram forms on
every fusion space; the complete basis-change binding proves F isometry as
well as coherence, so a second construction/metric calculation is unnecessary
for this scope. This does not make an unrelated pentagon proof a unitary proof,
or export a physical profile or metric witness through the category input.

For qualified parents on the same finite abelian group, the complete source
tuple modulo all group automorphisms decides the equivalence in
[Evans--Gannon Corollary 5](https://arxiv.org/html/1208.1500v1#S3.SS5).
[Reutter Theorem 1](https://arxiv.org/pdf/1906.09710v2) bridges unitary and
complex-linear monoidal equivalence once those unitary structures exist; it
does not construct missing structures. `selected_category_partition` consumes
each original positive source-theorem product through the shared evidence
reader and checks the full selected
denominator. It compares full canonical tuples, not digest equality. This
also covers the supplied noncyclic normal forms, without classifying all
categories on that group or twisted-action sectors. Galois equivalence,
braiding, global coverage and novelty are not part of this partition.

#### Complete matrix coordinate accounting

The native fusion verifier first checks every supplied F key, multiplicity
index and explicit strict-unit value. Parsed logical coordinates are unique;
zero-valued entries still count as supplied data. For each nonunit triple
`a,b,c` and output `d`, define

```text
L_d = sum_e N[a,b,e] N[e,c,d]
R_d = sum_f N[b,c,f] N[a,f,d].
```

The full block has exactly `L_d R_d` entries. Joining nonzero fusion supports
and summing this product gives the complete expected nonunit F cardinality.
The admissibility check proves the supplied set is a subset of that universe;
equal cardinality therefore proves equality. It cannot compensate a missing
entry with a forbidden or duplicate one, nor with an explicit unit entry.
This removes the unconditional six-label scan and second multiplicity-index
expansion. Counts use arbitrary-precision integers and make no associativity
assumption; all original based-ring, rigidity, invertibility and coherence
predicates remain. `MATRIX_F_COORDINATE_COUNT` uses the existing observational
progress mechanism, with nonunit input triples as its exact denominator.
This is data completeness, not a proof of category validity or classification.

#### Complete tensor-product fusion proof

The ordinary matrix verifier can discharge fusion coherence by an exact
Deligne-product decomposition of the **supplied complete presentation**.
This needs no additional certificate, spec field, persistence protocol or
constructor call. Product-shaped object labels (`a*b` or a JSON pair) are
untrusted hints for one candidate decomposition, not mathematical evidence.
Explicitly supplied coefficient-field or splitting-basis data keep their
existing checked arithmetic/certificate route instead of tensor inference.
The caller first checks the original based ring, every required F coordinate,
all supplied unit identities and rigidity. The sufficient proof then checks:

1. The object-to-pair map is a bijection onto the full Cartesian product,
   with the stated unit pair. Both factor ranks are nontrivial and smaller
   than the input rank; this makes recursive products terminate, not a
   scientific rank cap.
2. Restriction to either unit slice supplies the factor fusion data and F
   blocks. Every positive fusion coefficient and the complete support agree
   with `N[(a,A),(b,B),(c,C)] = N_left[a,b,c] N_right[A,B,C]`.
   Consequently every absent coefficient is also the correct zero.
3. Each Hom index uses `i = (i_left - 1) * N_right + i_right`, with its
   own channel width. Every supplied F coordinate, including zero and
   off-diagonal entries, equals the product of the corresponding factor
   coordinates. Factor-unit slots use the full identity matrix, not an
   all-ones block; the original completeness check covers omitted
   convention-fixed entries.
4. Both restricted complete fusion presentations pass the existing exact
   verifier. A factorization of invalid factors is not a positive result.

The local proof is coordinate-level: the fusion-support bijection identifies
each full path basis with a tensor product of factor path bases, up to its
explicit index permutation. The checked F equalities identify each elementary
reassociation with the tensor product of the two factor reassociations in
these bases. Factor invertibility therefore proves product invertibility;
composition along either pentagon path gives the tensor product of the two
factor paths with the same endpoint permutations. The verified factor
pentagons give equality of every product coefficient. This specializes
[EGNO, Proposition 4.6.1 and Corollary 4.6.2](https://math.mit.edu/~etingof/egnobookfinal.pdf#page=90)
to the repository's stored path convention; the theorem does not replace
any of the input, factorization or factor-validity checks above.
<!-- scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015 -->

Failed hints or unproved factors select the unchanged generic fusion proof.
Unexpected implementation/backend/resource errors propagate as nonresults;
observer failure cannot change the mathematical result. Any requested R data,
invertibility and both complete hexagons still use the original braided
checker, whether or not R factorizes. The fusion proof grants no identity,
primality, coverage, unitarity, modularity, novelty or lattice claim. It applies
also to products with nontrivial associators that have no ordinary
vector-space splitting certificate; it is not general factorization search,
gauging or an arbitrary-category complexity bound.

Both matrix hexagon orientations use the existing exact coefficient-image
owner to embed **all F and R values together** into a faithful number field.
A real associator field alone need not contain the braiding phases. Every
coordinate image is checked against its original algebraic value before the
unchanged complete block contractions run; inverse braiding is still actual
matrix inversion with reversed arguments, not conjugation. The same equation
function is compared with QQBar arithmetic on scalar, genuine-multiplicity,
complex nonorthogonal-gauge and wrong-R controls. This changes arithmetic cost,
not equation coverage, the acceptance contract or stored category data.
An optional coefficient-coordinate proposal is reused for the hexagons when
it supplies all F/R values (rational values need no separate coordinate).
Hexagons and complete splitting-basis/tree equations do not prepare unused
complex conjugates: adjoining them can enlarge the field unnecessarily.
Row-isometry and explicit metric checks still prepare their required conjugates.
An F-only proposal missing braiding phases retains the
ordinary joint-field route. A covered but incorrect image is an execution
nonresult, not category refutation; no supplied arithmetic bypasses exact
image checking or any coherence equation.

#### Construction scalars retain their exact field coordinates

The common Python scalar codec can receive an element together with its
existing number field. It derives the minimal polynomial from exact
coordinates instead of expanding the element and rebuilding its field.
For an explicitly embedded cyclotomic field, it checks the generator's
cyclotomic polynomial, proposes all images under primitive-root substitutions,
and checks every distinct image against the element's minimal polynomial.
Their number must equal its degree and include the original element: this
finite check proves that no root was omitted.

The canonical index is one plus the number of these roots smaller than the
original in exact `(Re, Im)` order. For a difference `d`, exact field arithmetic
checks `d + conjugate(d) == 0`; only in that case is its imaginary sign used.
Otherwise its real sign is nonzero. Certified rational-polynomial ball
evaluation at the specified root of unity determines that sign, increasing
precision until the enclosure is strictly signed. No approximate tie or
precision ceiling is introduced. This is a local finite argument using the
[declared ball arithmetic](../SCIENTIFIC_REFERENCES.md#python_flint_certified_balls090),
not a new acceptance predicate. Other fields retain the generic exact codec.
Stored scalar syntax, root order, complete category tables and completed-result
reads do not change. The constructor still needs the ordinary complete proof.

### D3.3 Solver (matrix-valued pentagon)

#### Mathematical decidability and executable capability

Fix finite based-ring data N over the complex numbers in characteristic zero.
Existence of a fusion realization is a finite polynomial problem: complete
pentagons, unit conditions, invertibility and rigidity. A braided realization
additionally requires the complete R domain and hexagons. Nonvanishing can be
encoded with inverse variables. For the resulting ideal I over Q, a complex
solution exists exactly when 1 is not in I. Effective algebraic methods decide
this question and can produce an algebraic-number witness when one exists;
the witness need not have a radical formula or lie in a chosen small field.
This combines [Davidovich--Hagge--Wang v1, section 3 and Proposition 4.3](https://arxiv.org/pdf/1305.2229v1)
with [Sombra v1, Introduction, pages 1--2](https://arxiv.org/pdf/alg-geom/9610006v1).
General fusion categories need not admit a cyclotomic defining field
([Morrison--Snyder v2, Abstract](https://arxiv.org/abs/1002.0168v2)); a field-restricted miss
cannot be promoted to unrestricted nonexistence.

This theoretical decision route is not an implemented solver or a practical
cost guarantee. Generating the complete equations, deciding existence,
finding one exact witness, verifying supplied data and exhausting gauge
classes are different computational tasks. General polynomial-elimination
worst cases are not proved lower bounds for this particular equation family.
Rank and maximum multiplicity alone do not determine cost: path dimensions,
support, gauge/field choices and intermediate algebra matter. Complete N/F,
braided N/F/R, compatible unitarity and modularity keep separate proof scopes.

The current release therefore targets candidate-directed construction and
necessary local completion with complete verification. General efficient
completion for arbitrary N and global quotient coverage are not prerequisites
for a positive witness. A restricted discovery ansatz is allowed, but its
failure does not exclude other solutions. Negative and coverage claims retain
the full problem or a sufficient proved reduction.

#### Current implementation

`MatrixFusionScheme.jl` now constructs the complete strict-unit system for any
proved based ring whose finite path spaces are addressable by the host, with
no configured rank, multiplicity, equation, degree, term, time or memory
truncation. An unaddressable multiplicity makes this implementation path
unavailable through a typed capability residual; it is never clipped and is
never a mathematical rejection. Every non-unit matrix F
entry is a coordinate; every pentagon contraction is generated. Full
associator invertibility is encoded
by adjoining a complete inverse matrix and both inverse identities for each
block, while one inverse coordinate per duality bubble encodes rigidity.
These auxiliary coordinates are uniquely determined and give an exact affine
presentation of the determinant- and bubble-localized scheme. They are not a
gauge slice or a time-for-space approximation.

The exact `Rep(A4)` control instantiates 123 F coordinates, 123 inverse
coordinates and three bubble inverses. After exact removal of tautologies and
duplicate equations, its system contains 1,250 nontrivial pentagon generators,
208 inverse generators and three rigidity generators. Every generator
vanishes at the independently constructed, matrix-verifier-admitted parent;
pentagon mutation, singular-block and bubble-localization controls fail. The
multiplicity-free specialization is also compared directly with the scalar
symbolic builder. These counts identify this fixture only and are not input
bounds.

A general matrix solver has **not** landed. Scalar W1 experience shows that a
blind general-purpose Gröbner call is unlikely to be a satisfactory production
algorithm, but it does not authorize a matrix-specific cutoff or make any
particular presolve knife mandatory. Candidate-local research may use exact
elimination, a restricted ansatz, component splitting, invariant coordinates
or another useful proposal method. A miss remains nonterminal; a positive
result must supply complete exact N/F or N/F/R to the ordinary qualified
verifier. Finding such a witness requires neither an exhaustive fallback nor
a quotient certificate. A negative or coverage claim does require the
complete original scheme or a sufficient checked reduction, and the relevant
global quotient premises belong to D3.4.

### D3.4 Global coverage under a continuous gauge group

The selected scalar R4 certificate counts points of a qualified zero-dimensional
gauge-fixed ideal. That argument does not automatically extend to general
matrix gauge orbits. The raw solution space can have positive-dimensional
orbits, including in multiplicity-free cases; it is not necessarily
positive-dimensional for every N. Orbit dimension depends on the stabilizer.
For valid characteristic-zero fusion systems, rigidity gives finitely many
equivalence classes; the geometric-quotient result additionally needs its
closed-orbit premises. Neither provides a computed exhaustion certificate.
Do not infer the entire stabilizer from infinitesimal rigidity or identify it
with scalar coboundaries. Candidate routes for a selected global coverage
claim, not gates on candidate-local D3.3 research:

1. **Slice + stabilizer accounting**: fix a partial gauge (echelon form per hom space)
   and construct an exhaustive stratum cover. Dimension equality alone does not
   count orbits. Check the localized fusion-system hypotheses before using the
   cited orbit theorem, and justify complete slice and stabilizer accounting.
2. **Invariant-ring route**: compute gauge-invariant coordinates (the kernel-monomial
   torus machinery does not automatically generalize to the nonabelian group).
   A trace-word/quiver-invariant construction is usable only after proving that it
   separates the relevant closed orbits and that the resulting quotient scheme is
   zero-dimensional with replayable degree/count evidence.
3. **Ocneanu-rigidity-backed finite enumeration**: rigidity guarantees finitely many
   orbits for fixed fusion data, but `H²=0` at each found point proves local rigidity,
   not that no other orbit was missed. It must be paired with a global algebraic
   degree, quotient, or exhaustive-cover certificate.

The terminal object for a D3.4 global-coverage claim is the geometric quotient
`Spec(O(X(R,B))^G)`, following Hagge--Titsworth's arbitrary-multiplicity
fusion-scheme theorem under its stated hypotheses. Ocneanu rigidity supplies finiteness, not the missing
computational certificate. The theorem does not select one production
algorithm: complete invariant algebra, certified localized orbit-component
decomposition, and an exhaustive slice atlas with complete polynomial orbit
decision may enter the Rep(A4) mini-trial as mechanically equivalent quotient
presentations. A finite trace-word set is terminal only if a checked theorem
proves that it generates or separates on the complete localized solution
scheme. The theorem audit, proof obligations, and exact Rep(A4) acceptance bar
are recorded in the historical
`docs/reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md`.
Its identification of the full fusion stabilizer with the scalar-coboundary
subgroup is not an accepted premise: a complete V4 two-cocycle control in
`matrix_equivalence_test.jl` disproves that identification. The implemented
[pair procedure](equivalence-v2-candidate-pair-decision.md#2-the-decision-semantics)
uses the full gauge equations and only the elementary coboundary subgroup
for positive search. It does not depend on the disputed identification or
close the general quotient's remaining proof obligations.

Scientific bindings belong to this quotient research obligation, not an
artifact's self-declared certification flags:

- scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1 —
  Theorem 1.5, the geometric quotient under its stated hypotheses.
- scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1 —
  Section 4.1, the explicit gauge and relabelling action only, not a complete
  stabilizer formula.
- scientific-ref: ENO_Ocneanu_rigidity_fixed_fusion_rules@arxiv_math_0203060v11 —
  Theorem 2.28, finiteness for fixed fusion rules, not a computed quotient.

The two exact Rep(A4)-ring parents described above and the positive
parent-witness replay in D3.1 are the lower-bound foundation for this
mini-trial. The Etingof--Gelaki--Ostrik classification supplies a
ring-specific two-class upper bound once its hypotheses are mechanically
bound. That binding now exists as a deterministic proposal certificate: it
embeds both selector-free exact-root `spec@v3` parents, reconstructs the ring
hypotheses and complete based-ring automorphism group, replays the canonical
indicators, and records exactly-once support. A separate exact replayer rejects
targeted theorem, class, lift, cohomology, automorphism, invariant, accounting
and authority mutations. The artifact remains
`PROPOSAL_ONLY_RULE_GATE_REQUIRED`; it is not a released
`equivalence@v2` rule and has no authority for a different ring.

The complete localized strict-unit fusion scheme described in D3.3 supplies
the common source ideal on which every general quotient presentation must
operate. The ring-specific theorem certificate does not choose or close that
general quotient algorithm.

The common source is ordinary mathematical data from
`verification.matrix_polynomials.reconstruct`: the canonical based ring,
every coordinate and sparse equation, and the complete product-`GL` factor
and associator-path census. Rep(A4) has 249 coordinates, 1,461 equations,
19 full-group factors, 12 strict-unit variable factors, seven unit-adjacent
identity factors and 48 associator blocks. `check_reconstruction` rebuilds
the entire proposed problem from N and compares every mathematical field.
The independent Julia/Nemo kernel reconstructs every coordinate,
polynomial, descriptor and finite path directly from N as well.
The Python implementation joins the two nonzero boundary fusion trees,
preserving the full label/index order and every multiplicity range. This
discards only empty ranges, not unit predicates or assumed F identities.
Native construction uses FLINT rational polynomials through Nemo; it needs
no Gröbner operation. The independent scalar-embedding comparison still uses
Singular. Complete matched-output qualification and the measured sparse-input
benefit, without a general multiplicity speedup claim, are recorded in the
[construction study](../reports/theory-execution-owner-contraction-2026-09-15.md#complete-polynomial-path-join-and-native-backend--2026-09-21).

The dedicated proposal-artifact producer, schema, nested digests and
current identity-registry lock are retired. They were a persistence protocol,
not a second mathematical proof. The original A4 fixture remains unchanged
as a qualification vector; its historical protocol is recoverable at
`f1ab4af8`. No completed category or database is migrated. Reconstruction
establishes neither a category nor a geometric-quotient theorem hypothesis,
negative orbit decision or strict-unit-to-full-`G` theorem bridge. These
complete polynomials remain inputs to quotient research, not an
`equivalence@v2` result.

### D3.5 Window re-close (milestone B)

For an explicitly selected exhaustive product window, release = rules@vNEXT
(profiles + equivalence@v2 + the new certificates) through the
rule-evolution human gate; then the enlarged union intersected with the declared window
re-closes at the 100% bar: blind reproduction or refutation, zero leaks. In the current
pre-preflight union snapshot the two explicitly multiplicity-deferred rows
were `GH:5fieldsx` and (G2)_3, and both fit the historical hypothesis
`m_external = 2`. That observation did not census every compatible exact-N
fibre and is not current window evidence. A regenerated, lossless pinned-
source census may expose more rows or a larger multiplicity; every such row is
accounted for before that product window's cap is frozen. This is not an
additional gate on the candidate-directed research release.

### D3.6 The missing first quantifier

Choose and version a finite release window `(rank <= r_max,
max_{a,b,c} N^{ab}_c <= m_max)`. Extend the L0 generator from binary orbit cells to
bounded integer cells with sound associativity/Frobenius/duality propagation,
canonicalization, durable subtree certificates, and independent replay.
Reconcile each window first with external lists, then demote those lists to the
annex. Increasing `m_max` is a window expansion with a new exhaustion
campaign; no finite `m_max` may be described as “all multiplicities.”

**Accepted window policy (ADR 0018):**

```text
rank <= 6
max_{a,b,c} N^{ab}_c <= m_external

m_external = the largest exactly reconstructed fusion multiplicity among every
source object of rank <= 6 in the losslessly enumerated pinned object-level
union of AnyonWiki, Gannon--Hoehn--Yamauchi, and the versioned local Kac
database
```

The historical pre-preflight evidence suggested `m_external = 2`, but that
number has no accepted current or theoretical status. The lossless census must
determine the value from the complete declared slice. If any source row lacks
an exact N reconstruction, the census remains incomplete rather than assigning
a smaller cap.

The first exact preflight remained `UNRESOLVED`, so `m_external` is still null;
its dated counts and limitations are retained in the
[repository science audit](../reports/repository-science-code-and-documentation-audit-2026-08-16.md).
An observed singleton subset is not the accepted window.
Kac records are a third external-database membership set, although not a third
online set. Shared Kac generation provenance lowers corroboration independence
without removing any source row from the census.

After the external rank-at-most-6 slice re-closes, the project must increase `m_max`
beyond `m_external` in separately versioned discovery windows. No finite maximum
fusion multiplicity is a
permanent theory boundary. The long-term program has no fixed multiplicity ceiling;
resource limits may produce `TIMEOUT` or `UNRESOLVED`, never a scientific exclusion of
larger multiplicities.

## 3. What does NOT change

Verdict discipline (TIMEOUT/UNRESOLVED stay operational); the classifier frame (ADR
0011 — non-unitary mult objects are classified, never rejected); the two human gates
(D3 rule releases pass gate 1; nothing else new); the honest-lane machinery; the
separation of complete parent data, refinement evidence and identity claims.

## 4. Dependency order

D3.1 typed input contract -> D3.2 qualified checker -> structured construction
or necessary candidate-local completion -> complete exact verification ->
claim-selected identity/equivalence -> retained evidence. Supplied complete
data bypass completion. Unresolved identity does not discard valid category
evidence or count it as proved distinct. A declared finite multiplicity census additionally requires
the general quotient/completeness route, D3.6 bounded multiplicity-ring
enumeration, and D3.5 release/re-close. This preserves the stronger programme
without forcing global quotient exhaustion into every supplied-object
verification. Select D3.3/D3.4 experiments for a concrete mathematical question
and measured resources, not a compulsory preliminary trial. The roadmap owns
which of these dependencies is active; the
finite window decision, not this document, determines any release blocker.
