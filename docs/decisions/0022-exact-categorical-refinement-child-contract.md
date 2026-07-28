# 0022 — Exact categorical-refinement child contract

Status: accepted (amended scientific-design decision, 2026-07-27;
product activation deferred pending release evidence)

Builds on: [0017](0017-categorical-profile-separation-and-restart-semantics.md)
and [0018](0018-multiplicity-window-policy-and-refinement-hierarchy.md)

## Context

ADR 0018 accepts complete pivotal/spherical and balanced/ribbon child
enumeration as release scope, with compatible unitarity as a separate proved
axis. It deliberately does not approve a coordinate convention, checker,
certificate, or child equivalence relation.

The current scalar `(N,F,R)` classifier can construct the distinguished
canonical spherical/ribbon structure of a pseudo-unitary parent. Its
diagnostic fields prove existence of that child, but cannot enumerate or
identify all refinement orbits. They also cannot represent balanced
non-ribbon children.

A refinement checker may reuse an independently proved parent instead of
re-solving it, but no runtime or memory target is part of the scientific
contract. In particular, passing a balancing equation cannot stand in for
checking the pentagon or hexagons. The child must bind to that independently
proved parent artifact.

## Decision

### D1. Parent and child evidence remain separate

A fusion child references one exact, verified `(N,F)` parent. A braided child
references one exact, verified `(N,F,R)` parent. Refinement admission binds:

1. the released parent spine identity and ruleset;
2. the complete exact refinement coordinates;
3. an independently replayed refinement-check result; and
4. the orbit and completeness evidence under the parent stabilizer; and
5. every mathematically induced lineage edge, including the pivotal structure
   induced by a balanced structure.

A refinement-child compatible-unitarity claim is child-specific. It atomically
binds the same parent presentation, dagger/metric data, duality data, and exact
refinement child. A parent-unitarity witness is not silently copied to every
child of that parent.

The refinement checker does not reread an unverified `R` proposal and call it a
braided parent. Conversely, a parent remains in the catalogue when its
refinement set is empty or unresolved.

The strict multiplicity-free F/R campaign enforces this boundary directly.
Every result binds
`fusion_and_braided_parents_only_no_refinement_children`; the whole-set
validator and independent replayer admit only the closed F-parent and
braided-parent row vocabularies. Parent-relative classifier annotations for a
distinguished pseudo-unitary spherical/ribbon structure remain annotations,
not child rows. A forced `refinement_children` field is rejected by both
campaign validation and fresh replay. This firewall permits parent
verification while this ADR remains proposed; it grants no refinement-child
authority.

### D2. Pivotal and spherical children use canonical pivotal operators

For each channel `c -> a tensor b`, the checker independently reconstructs the
complete canonical pivotal-operator block

```text
T^c_ab : Hom(c, a tensor b) -> Hom(c, a tensor b)
```

from the parent's exact associator and duality convention. A proposed pivotal
child supplies nonzero exact scalars `gamma[a]`, with `gamma[unit] = 1`, and
must satisfy

```text
gamma[a] gamma[b] I = gamma[c] T^c_ab
```

on every complete multiplicity block. A nonscalar operator block is an exact
obstruction. Spherical classification independently recomputes left and right
simple traces and requires exact equality; a convention-specific sign shortcut
is only a cross-check.

This is the coordinate theorem of Bartlett,
[Fusion categories via string diagrams, Theorem 5.4](https://arxiv.org/abs/1502.02882),
under the repository's fixed duality and apex-associator conventions. The
theorem does not choose those implementation conventions for us: their
direction, normalization, and gauge law remain versioned evidence.

The implementation may not accept a producer-supplied pivotal operator as a
premise. The reconstruction convention and its gauge transformation law must
be fixed by controls before this part of the proposal can be released.

The proposal implementation now reconstructs the canonical positive root
choice from dual bubbles, applies an exact fair-basis duality re-gauge, forms
all three apex-associator monodromies, and checks every complete pivotal block.
Controls include trivial and order-three pivotal structures on pointed `Z3`,
an arbitrary non-unit-modulus duality gauge, the Yang--Lee
`T^t_tt = -1` pivotal indicator, the multiplicity-two `Rep(A4)` block, and a
nonscalar involutive obstruction. This remains relative to supplied `F` data;
D1 still requires a separately proved fusion parent.

### D3. Balanced and ribbon children use complete double-braiding blocks

For each channel, let `B_ab` be the column of declared basis morphisms in
`Hom(c,a tensor b)`. The matrix convention is the basis expansion

```text
c_ab(B_ab) = R^ab_c B_ba.
```

Thus the first stored matrix index is the source-basis row and the second is
the target-basis column. This is forced by the already accepted joint gauge
law

```text
R'^ab_c = U^ab_c R^ab_c (U^ba_c)^-1
```

and is not interchangeable with a target-row/source-column convention once
fusion multiplicities are present. The checker constructs, on the source
space,

```text
B^c_ab = R^ab_c R^ba_c
```

and admits nonzero exact twist scalars `theta[a]`, with `theta[unit] = 1`, only
when

```text
theta[c] I = theta[a] theta[b] B^c_ab
```

on every complete block. A trace, determinant, eigenvalue set, selected
diagonal, or sparse sample cannot replace matrix equality.

An admitted balanced child is ribbon exactly when

```text
theta[a*] = theta[a]
```

for every simple. Failure of this predicate classifies a balanced non-ribbon
child; it does not reject the balanced structure.

Balancing is not an independent lineage that may float free of pivotal data.
In a rigid braided category, a twist and the Drinfeld isomorphism determine a
pivotal structure. The released checker must therefore:

1. reconstruct the versioned Drinfeld isomorphism from the independently
   verified parent F/R and duality data;
2. derive, rather than trust, the pivotal coordinates induced by `theta`;
3. replay those coordinates through every D2 pivotal block and bind the
   balanced child to the resulting exact pivotal-child identity; and
4. independently check that the ribbon predicate agrees with sphericality of
   that induced pivotal child under the locked convention.

The precise composition order between the twist and Drinfeld isomorphism is a
versioned convention, not an implicit formula. A disagreement between the
dual-twist and induced-spherical predicates is a convention or implementation
failure and remains `UNRESOLVED`; it is not a newly classified kind of child.
A producer-supplied “induced pivotal” value has no authority.

The accepted repository convention instantiates
[EGNO, equation (8.30)](https://math.mit.edu/~etingof/egnobookfinal.pdf):

```text
drinfeld-lineage =
  egno-8.30__bartlett-pairing-fair__source-row-r@v1

u_X =
  (ev_X tensor id_X**) compose
  (c_X,X* tensor id_X**) compose
  (id_X tensor coev_X*)

j_X = u_X compose theta_X.
```

Associators and unitors are inserted according to the already fixed F
convention. On a simple object, after reconstructing the same fair duality
basis used by D2, this becomes

```text
u[a]
  = fusion_dimension[a]
    * fair_F[a,a*,a; a,unit,unit]
    * fair_R[a,a*; unit]
  = pivotal_indicator[a] * fair_R[a,a*; unit],

gamma_induced[a] = u[a] * theta[a].
```

The fair R value is obtained with the accepted joint gauge law
`R' = U_ab R U_ba^-1`; it is not read in an unrelated presentation. The first
equality is retained as replay evidence and must agree exactly with the
pivotal-indicator form. The indicator is essential: for the exact semion
control, `F^{s,s,s}_s[unit,unit] = -1`, `p_s = -1`,
`R^{s,s}_unit = i`, and `theta_s = i`, so `u_s = -i` and the induced
pivotal coordinate is `gamma_s = 1`. Omitting `p_s` selects the wrong exact
pivotal child even though a weaker ribbon/spherical Boolean may still pass.

This coordinate subdecision was accepted by the scientific lead on
2026-07-27. It fixes an implementation convention, not product authority.

The coordinate implementation is the exact checker
`Verify.verify_balanced_pivotal_lineage_v2`, with a multiplicity-free scalar
wrapper. It independently reconstructs the D2 fair-basis data, derives the
Drinfeld scalars and pivotal coordinates, replays every pivotal block, and
requires exact agreement between ribbon duality and induced sphericality.
Controls include pointed `Z3`, the pivotal-indicator-sensitive semion,
nontrivial-dimension Fibonacci, both ribbon children of symmetric `Rep(Z2)`,
a non-unit-modulus joint F/R duality gauge, and the multiplicity-bearing
symmetric `Rep(A4)` parent.
The checker itself intentionally mints no identity and writes no DB row. The
proposal-only scalar persistence compositor described under D5 now binds its
output to exact parent, child, lineage, and completeness identities. No
released profile or DB writer exists, so product admission remains blocked on
D1 and the complete release evidence below.

The parent-side matrix prerequisite now has an independent exact control.
`prototype/mult_control.py` constructs all 123 F entries and 15 R entries of
`Rep(A4)` directly from explicit finite-group representation matrices,
intertwiner bases, and the symmetric tensor-factor flip; it does not solve the
hexagon equations to obtain R. `Verify.verify_braided_v2` independently checks
both complete matrix hexagons on every nonempty path-space block under the
source-row/target-column convention. The genuine
`N^{3,3}_3=2` control passes under both legacy v2 and exact-root v3 encoding,
including a non-diagonal `GL(2)` joint F/R presentation change. Missing
entries, contradictory unit blocks, a mismatched joint gauge, and an
invertible R mutation are rejected. This closes the matrix-parent control, not
general matrix F/R solving, child persistence, or multiplicity equivalence.

### D4. Parent unitarizability and child-compatible unitarity are distinct claims

A parent-unitarity witness supplies an exact positive-definite Hermitian
coordinate metric `G^c_ab` on every fusion space, together with the exact
conjugation embedding. Under a presentation-basis gauge `U^ab_c`, the same
metric transforms as

```text
G'^c_ab = (U^ab_c)^-dagger G^c_ab (U^ab_c)^-1.
```

The unit-channel metrics are the canonical one-dimensional identities. For
each associator block, let

```text
H_L = direct_sum_e G^e_ab tensor G^d_ec
H_R = direct_sum_f G^f_bc tensor G^d_af.
```

With the existing `F' = U_L F U_R^-1` convention, the exact condition is

```text
F^dagger H_L F = H_R.
```

For a supplied braiding in the source-row/target-column convention, the
direct check is

```text
(R^ab_c)^dagger G^c_ab R^ab_c = G^c_ba.
```

This is the coordinate form of the basis criterion recorded in
[Galindo, Remark 2.2(ii)](https://arxiv.org/abs/1209.2022), whose
converse cites Yamagami, *Polygonal presentations of semisimple tensor
categories*, Section 4: a fusion category is unitary exactly when bases can be
chosen in which all F-matrices are unitary. Raw producer-supplied
“duality-adjoint” scalars whose convention is not fixed have no authority.
Compatible standard duality solutions must instead be derived or checked in
the same versioned convention when the witness is materialized; the existence
theorem does not identify their coordinates for us. This statement is
distinct from Galindo's Theorem 3.2: for a separately verified braided parent
over a unitary fusion category, every braiding is automatically unitary. The
complete R equation remains valuable direct coordinate replay and mutation
evidence.

These equations first prove a property of the **parent**: existence of a
compatible unitary fusion-category structure, and, for a braided parent,
unitarity of its braiding. They do not prove that an arbitrary pivotal,
balanced, or ribbon child is compatible with that dagger. In particular,
Galindo's Theorem 3.5 says that a braided fusion category with a unitary
structure has a unique **unitary ribbon** structure; it does not promote all
of its ribbon structures to unitary ribbon structures.

The catalogue must consequently keep at least these logically distinct
terminal fields:

```text
parent_unitarizability
child_compatible_unitarity
```

The second field is typed by the child kind; on a ribbon child it is
`unitary_ribbon_compatibility`. Each field is independently
`PROVED`, `DISPROVED`, or `UNRESOLVED`. A positive child claim requires either:

1. one exact combined witness that binds the same parent F/R presentation,
   dagger/metrics, standard duality solutions, induced pivotal structure,
   twist, and ribbon child, and replays all dagger, positivity, duality,
   balancing, and ribbon equations; or
2. a replayable application of Galindo's uniqueness theorem whose checked
   premises identify exactly which enumerated ribbon child is the canonical
   unitary ribbon child for the bound unitary structure.

The theorem certificate cannot merely assert existence. It must identify the
child by exact coordinates and parent-relative identity. Failure against one
candidate parent metric rejects only that combined witness. A general
`DISPROVED` claim still requires an exact decision of the full combined
existence proposition, unless a checked theorem supplies the obstruction.

The symmetric category `Rep(Z2)` is a mandatory control. With its standard
braiding it has the two exact ribbon twists `theta[s] = +1` and
`theta[s] = -1` on the nontrivial self-dual simple. Both must survive ribbon
enumeration. Only the `+1` child is compatible with the canonical unitary
ribbon structure; the `-1` child has negative ribbon quantum dimension and
therefore cannot be promoted merely because the common parent is unitary.

The proposal implementation
`Verify.verify_compatible_unitary_witness_v2`, plus its multiplicity-free
wrapper, checks exact QQBar Hermiticity, Sylvester positivity, all induced
F-block equations, and every supplied R block. Pointed `Z3` passes before and
after a non-unit-modulus gauge transformation. The genuine
`N^{3,3}_3 = 2` Rep(A4) parent passes with its exact Hilbert--Schmidt-derived
metric and after a non-diagonal, non-unitary `GL(2)` presentation change.
Non-Hermitian, indefinite, incomplete, associator-incompatible, and
braiding-incompatible mutations are rejected.

This current predicate is proposal evidence for parent unitarizability. Until
the atomic child binding above is implemented, it has no authority to emit
`child_compatible_unitarity = PROVED`.

The separate proposal predicate `Verify.verify_unitary_ribbon_child_v2`
implements the theorem-application path locally. It first derives and replays
the exact pivotal child under the locked Drinfeld convention. A non-ribbon
child is rejected for the ribbon profile, and an exact nonpositive simple
ribbon quantum dimension is a child-level obstruction independent of any
candidate metric. On the positive path it requires the complete supplied
parent Gram/F/R witness. Galindo Theorem 3.2 proves the braiding unitary,
Proposition 3.4 identifies the ribbon torsor as simple-object signs, and
Theorem 3.5 supplies the unique unitary ribbon child; exact positivity fixes
all signs to `+1` and therefore identifies the supplied child rather than
asserting only existence. A rejected metric leaves compatibility
`UNRESOLVED`, never `DISPROVED`.

The `Rep(Z2)` control now mechanically retains both exact ribbon children:
the positive-dimension child passes this theorem certificate and the
negative-dimension child receives the exact positivity obstruction. The same
positive route passes pointed `Z3`, semion, and multiplicity-bearing
`Rep(A4)`, including non-unitary presentation gauges. This remains
parent-metric-relative theorem evidence. The scalar refinement bundle now
supplies persistent parent and refinement-child identities, but it does not
turn this unitary theorem application into an atomic or released
unitary-child certificate. A released theorem-certificate profile, the direct
atomic duality/dagger witness route, and complete parent-metric existence
semantics remain open.

Euclidean unitarity of displayed `F` or `R` matrices in an arbitrary vertex
basis is neither necessary nor gauge invariant. Failure of a numerical search
or a bounded gauge ansatz remains `UNRESOLVED`. A negative claim requires an
exact, replayable decision of the full real-algebraic feasibility proposition.

### D5. Completeness uses full character systems and the parent stabilizer

After the pivotal or balancing operator blocks have been proved scalar, the
remaining scalar equations form a finite Laurent-character system. A complete
enumerator binds every relation, computes exact character/Smith data, extracts
every solution, and independently replays the count. If a theorem supplies one
base point, tensor characters generate the complete torsor; the theorem may
not be used to assume that a base point exists.

Child equivalence is the joint action of the exact parent stabilizer on the
complete refinement data. Tensor natural automorphisms describe solution
torsors but do not authorize collapsing refinements that can have different
traces, twists, or TQFT invariants. Every orbit-membership edge and every
stabilizer image is replayed. For a balanced-to-pivotal lineage, the
braided-parent stabilizer maps into the fusion-parent stabilizer along the
exact forgetful parent edge. That stabilizer homomorphism and equivariance of
the induced-pivotal map are replayed explicitly. Any combined unitary-child
witness transforms under the corresponding child action. These structures are
not separately hashed decorations.

The proposal implementation now reconstructs every pivotal or balancing
character row from the complete operator blocks, diagonalizes the full integer
row lattice, and extracts all exact algebraic points. A separate checker
recomputes a complete integer relation basis and Smith index, verifies every
point against every row, rejects duplicates, and compares the distinct-point
count with the exact lattice index. Controls give three pivotal and three
balanced raw children for pointed `Z3`, the unique Yang--Lee pivotal child, and
the unique `Rep(A4)` multiplicity control; deleted and duplicated points are
rejected, and a positive-dimensional synthetic system remains `UNRESOLVED`.
The scalar persistence layer now serializes and binds this complete set. The
parent-stabilizer orbit quotient and its membership replay remain required in
the general multiplicity lane.

The multiplicity-free `equivalence@v1` mini-trial is now implemented and
replayed. It exhausts `Aut(N)`, retains exactly the label automorphisms whose
relabelled parent returns to the same exact F-only or joint F/R gauge orbit,
acts with that parent stabilizer on every complete refinement vector, and
replays every source-by-stabilizer membership edge. Pointed `Z3` gives the
expected nontrivial two-element child orbits. More importantly, a valid
`V4` pointed category with a pulled-back nontrivial `Z2` three-cocycle has six
ring automorphisms but only a two-element parent stabilizer; its four raw
pivotal children form orbit sizes `1,1,2`. Quotienting by all six ring
automorphisms would therefore be scientifically wrong. This result must not be
extrapolated to multiplicity `equivalence@v2`, whose continuous nonabelian
gauge stabilizers remain open.

The multiplicity lane now persists the complete common strict-unit
matrix-fusion source and product-`GL` factor/path census in a proposal
artifact. Fresh Julia regeneration and an independent pure-Python
reconstruction agree on every exact coordinate, polynomial, factor, and path
descriptor. This strengthens the input boundary for the required
multiplicity-bearing stabilizer trial; it does not solve it. The artifact
verifies no geometric-quotient theorem hypothesis and explicitly leaves the
strict-unit-to-full-`G` bridge, negative orbit decision, quotient exhaustion,
and child action open.

The scalar forgetful action and lineage descent are now also closed locally.
`GaugeClasses.classify_refinement_stabilizer_forgetful_map` independently
reconstructs the complete F and joint F/R stabilizers, proves that every
braided stabilizer label action is the identical action in the fusion
stabilizer, and replays the full inclusion. The verifier separately proves
that the supplied balanced set attains its exact Smith count, derives every
Drinfeld-induced pivotal coordinate, proves that the induced set attains the
complete pivotal Smith count, and checks every action square on both `u` and
`gamma`. A third compositor recomputes both raw-child quotients and proves
that the verifier-derived raw lineage descends to one well-defined pivotal
orbit for every balanced orbit.

Pointed `Z3` exercises a nontrivial two-element action before and after a
non-unit-modulus presentation gauge. A trivial-F pointed `V4` control has six
fusion stabilizer actions but only two braided stabilizer actions; its three
balanced-child orbits map to two pivotal-child orbits after forgetting the
braiding. Deleted raw children, altered inclusion edges, and altered
orbit-lineage edges fail replay.

All certified scalar quotient paths now reconstruct the complete F/R
coordinate universe from `N`. Caller-supplied `fkeys` or `rkeys` may arrive in
any order, but a missing, repeated, extra, or table-absent coordinate fails
closed. This prevents an arbitrary coordinate subset from masquerading as a
complete parent quotient.

`RefinementArtifacts.build_scalar_refinement_artifact` now composes these
proofs into one proposal-only scalar artifact:

1. the embedded parent must be exact scalar `spec@v3` and independently pass
   the full fusion and braided checkers;
2. the pivotal and balancing systems are reconstructed in full, every exact
   point is Smith-count replayed, and a complete empty set remains
   representable rather than being confused with missing data;
3. direct pivotal enumeration must equal the complete set induced from the
   balanced children under the locked Drinfeld convention;
4. both parent stabilizers, their forgetful inclusion, every child quotient,
   and every lineage-orbit descent are recomputed;
5. full ADR 0023 F/R parent envelopes, child identities, lineage identities,
   and one completeness identity are embedded through exact references; and
6. fresh replay regenerates the entire bundle from the embedded parent and
   compares canonical bytes.

A child identity is not a raw solver index or an arbitrarily selected
representative. The parent is first pulled to canonical based-ring
coordinates. Every ring automorphism attaining the minimal canonical
saturated-lattice parent signature is retained, and the complete sorted set
of exact child coordinate vectors under those minimizers is the child
payload. The builder independently requires this identity partition to equal
the replayed parent-stabilizer quotient. Thus a tie in parent
canonicalization cannot silently select a different child key.

Pointed `Z3` proves exact invariance under a non-unit-modulus strict-unit gauge
and under complete source-label renaming and reordering. Its three raw
pivotal and three raw balanced children each form two exact child identities
and two lineage identities. A conjugate braiding retains the F parent but
changes the R parent and every balanced-child identity, proving exact parent
binding. Rank-one `Vec` exercises the legitimate empty explicit F/R
coordinate universe, and a separate exact inconsistent-character control
proves that a mathematically complete empty child set remains representable.
Deleted children, altered coordinates, parent changes, lineage changes,
partial partitions, and full-envelope mutations fail closed.

The Julia replay is a fresh invocation of the same exact mathematical core,
not an independent implementation of the category theory. Independent Python
code owns the persistence-side schema, exact-root syntax, registry digest,
full-envelope references, partitions, counts, classifications, and mutation
checks. The registry and artifact remain proposal-only. Multiplicity
`equivalence@v2`, a released profile, product persistence, atomic
unitary-child witnesses, and complete compatible-metric existence are still
mandatory before any lineage edge has product authority.

No finite order, coefficient height, search count, elapsed time, memory
envelope, or selected-character subset is part of the mathematical child
definition. Operational stops produce resumable `UNRESOLVED` rows.

## Required evidence for release

1. Scalar controls include a ribbon twist, a balanced non-ribbon twist, a
   deliberately invalid twist, non-unit-modulus gauge transforms, and label
   permutations.
2. A genuine-multiplicity coordinate control proves that complete block
   equality rejects a nonscalar double braiding even when its trace and
   determinant match the expected scalar block.
3. Matrix hexagon controls bind the checker to at least one independently
   proved multiplicity-bearing braided parent. This evidence is implemented
   by the representation-theoretic `Rep(A4)` writer and
   `matrix_hexagon_test.jl`.
4. Pivotal-operator reconstruction passes positive, nonspherical, obstruction,
   gauge-transform, duality-convention, and multiplicity-block controls.
5. Every balanced control reconstructs and binds its induced pivotal child.
   Ribbon-versus-spherical agreement is independently replayed before and
   after nontrivial joint F/R/duality gauges; a deliberately mismatched
   convention fails closed. The forgetful braided-parent-to-fusion-parent edge,
   induced stabilizer homomorphism, and child-map equivariance also replay.
   The coordinate reconstruction and convention-sensitive controls now pass,
   including strict-inclusion and orbit-descent controls. The proposal-only
   scalar identity-bound bundle and fresh replay now pass; release review, a
   genuinely independent mathematical implementation if required by the rule
   gate, and multiplicity-v2 persistence remain open.
6. Positive-metric checking passes scalar and genuine-multiplicity exact
   witnesses, including a non-unit-modulus presentation gauge, and rejects
   mutations of Hermiticity, positivity, completeness, associator isometry,
   and braiding isometry. The proposal checker now supplies this in-memory
   parent evidence; release still requires its typed parent artifact and
   independent replay contract.
7. A combined unitary-child control binds the parent metric/dagger, standard
   duality, induced pivotal data, and exact ribbon child. The `Rep(Z2)`
   two-ribbon control proves that the catalogue retains both ribbon children
   while selecting only the positive-dimension child as
   unitary-ribbon-compatible. Direct-equation and theorem-application paths,
   when both apply, identify the same exact child. The in-memory
   theorem-application path and `Rep(Z2)` separation now pass. Scalar
   pivotal/balanced identities persist separately, but the direct atomic
   witness, a typed unitary-child identity/artifact, released certificate, and
   cross-path replay remain open.
8. The landed multiplicity-free parent-stabilizer mini-trials are now
   extended to a strict proposal artifact with canonical parent-bound child
   identities and fresh exact replay. Human review must release the
   child/artifact profiles. A separate multiplicity-bearing mini-trial proves
   the `equivalence@v2` stabilizer action rather than extrapolating the scalar
   result.
9. The child schema, induced-lineage schema, equivalence version, completeness
   witness, parent binding, parent/child unitarity fields, and historical
   diagnostic-field migration are released together.

## Consequences

The current exact pivotal/spherical and balancing/ribbon code, its
proposal-only persistent scalar bundle, and the parent-unitarity metric
checker are testable implementation evidence, not an authoritative
child-producing rule. The strict F/R campaign continues to produce fusion and
braided parents only. No refinement row can enter the final catalogue until a
released implementation satisfies every required item above and the product
activation gate is replayed.

This accepted amendment closes two design ambiguities but no product gate: a balanced
child must bind its induced pivotal child, and a parent-unitarity proof cannot
be inherited by arbitrary refinement children.

The scientific lead accepted this amended design on 2026-07-27. That decision
fixes the target semantics; it does not release the current predicates or
proposal artifact as product writers, grandfather historical diagnostics, or
waive any required evidence above. Product activation and genesis remain
separately gated.
