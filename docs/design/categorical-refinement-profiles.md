# Categorical refinement profiles — accepted design scope

**Audience:** theory-track builders and rule-evolution reviewers
**Status:** accepted claim-scoped design under ADRs 0018 and 0022;
implementation remains partial and non-product-authoritative. Current priority
and completion state are owned by the [roadmap](../ROADMAP.md).
**Owner:** `T-UNIT-RIB`
**Authority:** ADR 0017 fixes the semantic separations; ADR 0018 accepts the
release quantifiers. This document owns their implementation design.

## Scientific proposition

Bare `(N,F)` data define a fusion-category parent after rigidity is verified. Bare
`(N,F,R)` data define a braided-category parent after the hexagons are verified. Neither
parent silently contains a pivotal, spherical, ribbon, or compatible unitary structure.
Those structures are additional mathematical data and can change dimensions, twists,
modular data, and the resulting TQFT.

The proposed catalogue hierarchy is:

| Parent or child | Supplied or constructed data | Exact admission obligation |
|---|---|---|
| fusion parent | `(N,F)` plus rigidity | pentagon, invertible associator blocks, duality bubbles |
| pivotal child | monoidal natural isomorphism `j: Id -> **` | pivotal coherence |
| spherical child | a pivotal child | equality of left and right traces on all simples |
| braided parent | fusion parent plus `R` | both hexagons and exact Müger-center computation |
| balanced child | braided parent plus twist; its pivotal child is derived through the versioned Drinfeld isomorphism | balancing coherence plus exact induced-pivotal binding |
| ribbon child | balanced child | dual compatibility and independently replayed agreement with sphericality of the induced pivotal child |
| modular child | ribbon child | nondegenerate braiding / invertible exact S |
| parent-unitarity witness | positive Hermitian forms compatible with tensor, duality, F, and R data | exact positivity and isometry equations in the supplied parent presentation |
| child-compatible-unitarity witness | one parent-unitarity witness plus a specific pivotal/balanced/ribbon child | atomic dagger, duality, positivity, induced-pivotal, twist, and child-identity compatibility |

Parent records remain valid even when no refinement has yet been found. Conversely, “no
refinement exists” is a quantified negative claim: it requires an exhaustive exact
refinement solver and certificate, not a failed search.

## Accepted completeness quantifiers

For every fusion-category parent in the declared ring/F window:

1. enumerate every pivotal-structure orbit under parent equivalence;
2. classify every pivotal child as spherical or non-spherical; and
3. preserve a certified zero-child result when the relevant refinement ideal is empty.

For every braided parent in the declared F/R window:

1. propagate its pivotal children to the corresponding balanced structures;
2. enumerate and verify every ribbon-structure orbit;
3. classify every ribbon child by its exact Müger center and modularity; and
4. retain balanced non-ribbon children rather than dropping them from the classifier.

This scope intentionally applies to pseudo-unitary parents as well. The canonical
positive spherical structure of a pseudo-unitary fusion category is a distinguished,
theorem-backed child and a useful exact fast path. It does not prove that other
pivotal/spherical orbits should be deleted from a catalogue whose objects include those
refinements.

Existence of a pivotal structure on an arbitrary fusion category is not assumed. The
pipeline must be capable of returning either a complete finite child set or an honest
`UNRESOLVED`; a general existence conjecture cannot be used as an implementation shortcut.

## Parent unitarizability and child compatibility are separate axes

Pseudo-unitarity is the intrinsic global-dimension equality fixed by ADR 0017. It does
not prove that compatible positive Hermitian forms exist. Parent unitarizability
therefore requires an explicit metric/dagger witness or an exact existential
construction.

If such a structure exists, uniqueness theorems reduce category-level duplication; they
do not supply existence. In the braided unitary case, the braiding and unitary ribbon
structure have strong theorems, but they do not turn every enumerated ribbon child into a
unitary ribbon child. The profile key therefore records parent unitarizability separately
from child-compatible unitarity. The latter binds one exact child to the same
dagger/metric and duality data, or to a replayed uniqueness-theorem application that
identifies that child exactly. Ordinary singular values of an arbitrary presentation are
not invariants.

## Exact coordinate contracts

The refinement release must use separate child artifacts. A field such as
`spherical_structure=PROVED` on an `(N,F,R)` classifier row can record existence of the
distinguished pseudo-unitary child, but it cannot represent the set of child orbits and
is not a completeness artifact. In particular, the strict multiplicity-free F/R campaign
produces fusion and braided **parents**. Its current classifier fields are diagnostic
evidence for a canonical child; they are not minted directly as final pivotal, balanced,
or ribbon children.

### Pivotal and spherical children

Use the pairing-convention pivotal endofunctor. For every simple summand
`c -> a tensor b`, recompute the canonical pivotal-operator block

```text
T^c_ab : Hom(c, a tensor b) -> Hom(c, a tensor b)
```

from the exact duality and associator data. A proposed pivotal child supplies one
nonzero exact scalar `gamma[a]` per simple, with `gamma[unit] = 1`, and is admitted only
when every block satisfies

```text
gamma[a] gamma[b] I = gamma[c] T^c_ab.
```

This is the coordinate form of a monoidal natural isomorphism from the identity to
double dual. It works with multiplicities: a nonscalar pivotal-operator block is an exact
obstruction, not a reason to project onto one entry. The checker independently rebuilds
every block; a producer may not supply `T` as an unverified premise.

The associated left and right dimensions are recomputed from the same duality convention.
Spherical is an exact equality of the two traces on every simple. In the pairing
convention this is equivalently the exact sign condition on the pivotal scalars; the
implementation still checks trace equality so that a convention or indexing error cannot
be hidden by the shortcut.

Once the operator blocks have been proved scalar, the pivotal equations form a finite
Laurent-character system. A complete solver binds the full equation list, checks all
character relations, records the Smith invariants and exact constants, extracts every
solution, and independently replays the count. If one pivotal solution exists, the full
solution set is a torsor for `Aut_tensor(Id)`, equivalently the character group of the
universal grading. This theorem is a completeness method, not permission to assume
existence. The canonical pseudo-unitary spherical child is one theorem-backed base point;
multiplying it by all tensor characters must retain every other pivotal orbit.

### Balanced and ribbon children

A proposed balanced child of a braided parent supplies one nonzero exact twist scalar
`theta[a]` per simple, with `theta[unit] = 1`. Write `B_ab` for the declared
basis column of `Hom(c,a tensor b)`. The accepted joint-gauge convention is

```text
c_ab(B_ab) = R^ab_c B_ba,
R'^ab_c = U^ab_c R^ab_c (U^ba_c)^-1.
```

Thus the first R index is the source-basis row and the second is the
target-basis column. For every channel the checker constructs the complete
double-braiding block on the source space

```text
B^c_ab = R^ab_c R^ba_c
```

with the declared source and target fusion-space bases and requires

```text
theta[c] I = theta[a] theta[b] B^c_ab.
```

All multiplicity indices participate. Thus a nonscalar double braiding on a multiplicity
space is correctly incompatible with a scalar twist for that channel; it is never tested
through a trace or one diagonal entry. A balanced child is ribbon exactly when the
categorical dual of its twist agrees with the twist of the dual object. For scalar simple
components this reduces to the exact condition `theta[a*] = theta[a]`.

The twist also determines a pivotal structure through the Drinfeld isomorphism. This is a
required lineage edge, not optional derived metadata. The checker independently
reconstructs the versioned Drinfeld isomorphism from the verified F/R and duality data,
derives the pivotal coordinates from `theta`, replays them through every complete pivotal
block, and binds the balanced child to that exact pivotal child. The composition direction,
duality normalization, and gauge law are versioned parts of the convention.
Producer-supplied induced-pivotal coordinates are not premises. Under the locked convention,
`theta[a*] = theta[a]` and sphericality of the induced pivotal child are independently
computed equivalent predicates; disagreement is `UNRESOLVED` evidence of a convention or
implementation defect.

The accepted coordinate profile is
`egno-8.30__bartlett-pairing-fair__source-row-r@v1`. It uses

```text
u_X =
  (ev_X tensor id_X**) compose
  (c_X,X* tensor id_X**) compose
  (id_X tensor coev_X*),
j_X = u_X compose theta_X.
```

With the repository's F orientation and reconstructed fair pairing basis, its
simple coordinates are

```text
u[a]
  = fusion_dimension[a]
    * fair_F[a,a*,a; a,unit,unit]
    * fair_R[a,a*; unit]
  = pivotal_indicator[a] * fair_R[a,a*; unit],
gamma_induced[a] = u[a] * theta[a].
```

The fair R coordinate is transformed with the same
`R' = U_ab R U_ba^-1` law as the parent. The implementation retains and
exactly compares both forms of the duality factor. This is not optional
normalization: the semion has pivotal indicator `-1`, so using the bare R
value selects the wrong induced pivotal child.

`Verify.verify_balanced_pivotal_lineage_v2` now implements this coordinate
reconstruction in memory. Pointed `Z3`, semion, nontrivial-dimension
Fibonacci, both `Rep(Z2)` ribbon children, a non-unit-modulus duality gauge,
and multiplicity-bearing `Rep(A4)` pass. Separate scalar proposal primitives
now prove the exact braided-stabilizer inclusion into the fusion stabilizer,
complete raw-child action equivariance on both `u` and `gamma`, and descent of
the verifier-derived lineage to child orbits. The strict-inclusion `V4`
control has six fusion actions, two braided actions, three balanced orbits,
and two induced pivotal orbits. `ScalarRefinements` composes the complete
scalar calculation directly, retaining canonical parent-bound child identities,
all counts, partitions and lineage witnesses. The old proposal bundle's
persistence and separate lineage/completeness identity wrappers are retired;
original data and producing-revision replay remain available.
The separate single-child successor applies the same exact parent-stabilizer
semantics to one proved balanced presentation without invoking the global
Smith enumeration. It mints the balanced and induced-pivotal child identities,
replays Drinfeld equivariance for every braided-parent stabilizer action, and
reproduced the same lineage and wrapper identities as the historical full
pointed-`Z3` bundle. The `V4` control fixes the distinction between the six-element fusion
stabilizer, two-element braided stabilizer, size-two balanced orbit, and size-
three induced-pivotal orbit. This is a local identity path, not a complete
child-set proof. It is not a released profile or product authority, the claim-
runtime additional-artifact connection validator is still open, and the
multiplicity-v2 extension remains open. Detailed scope is recorded in the
[balanced scalar subject audit](../reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md).

These equations are again a complete Laurent-character system. The same
relation/Smith/extraction/replay obligations apply. Balanced non-ribbon solutions remain
children. Ribbon children alone proceed to exact `S`, `T`, Gauss phase, central charge,
and modularity. The pseudo-unitary trace formula may propose the distinguished canonical
twist, but the direct balancing and dual checks own admission and the complete torsor
enumeration owns coverage.

### Parent-unitarity and child-compatible-unitarity witnesses

A parent-unitarity witness supplies a positive-definite Hermitian coordinate metric
`G^c_ab` on every fusion space `Hom(c, a tensor b)`, with exact algebraic entries and an
explicit conjugation embedding. Under presentation gauge `U^ab_c`, it transforms as
`G' = U^-dagger G U^-1`. The checker verifies:

1. Hermitian symmetry and exact positive definiteness;
2. canonical identity metrics on the unit channels;
3. every complete associator equation
   `F^dagger (direct_sum_e G^e_ab tensor G^d_ec) F
   = direct_sum_f G^f_bc tensor G^d_af`; and
4. for a braided parent, every complete braiding equation
   `(R^ab_c)^dagger G^c_ab R^ab_c = G^c_ba`.

Ordinary Euclidean unitarity of matrices in one arbitrary vertex basis is neither
necessary nor invariant. A gauge that makes displayed `F` or `R` matrices unitary is a
proposal for the Gram witness, not the definition. Positive witnesses are checked
directly. By
[Galindo, Remark 2.2(ii)](https://arxiv.org/abs/1209.2022), citing Yamagami,
*Polygonal presentations of semisimple tensor categories*, Section 4,
the complete positive F-metric is equivalent to existence of a unitary fusion-category
structure. Raw producer-supplied duality-adjoint scalars with no fixed convention are not
premises, but compatible standard duality solutions must be derived or checked in the
same versioned convention when the witness is materialized. For a verified braided
parent, Galindo's Theorem 3.2 then makes every braiding unitary, while the explicit R
equation is retained as direct replay evidence.

This proves parent unitarizability, not compatibility of every refinement child. The
catalogue records `parent_unitarizability` independently from
`child_compatible_unitarity`; the latter is typed as
`unitary_ribbon_compatibility` for a ribbon child. Each is three-valued. A positive child
claim needs one atomic exact witness binding the parent presentation, dagger/metrics,
standard duality solutions, induced pivotal data, twist, and exact child. It directly
checks dagger-unitarity, positive ribbon quantum dimensions, and all relevant coherence,
or supplies a replayable Galindo-Theorem-3.5 application that identifies the unique
unitary ribbon child by exact coordinates. Merely proving that such a child exists does not
identify which enumerated child it is.

The required control is symmetric `Rep(Z2)` with its standard unitary structure. The two
ribbon twists `theta[s]=+1` and `theta[s]=-1` on the nontrivial self-dual simple both remain
catalogued. Only the first is unitary-ribbon-compatible; the second has negative ribbon
quantum dimension. Thus a parent-unitarity witness cannot be copied to all ribbon children.

The proposal theorem-application predicate
`Verify.verify_unitary_ribbon_child_v2` now performs this separation locally.
It combines exact Drinfeld lineage with a complete supplied positive
parent-metric/F/R witness. Galindo Theorem 3.2, Proposition 3.4, and Theorem
3.5 imply that the ribbon children differ from the canonical unitary child by
simple-object signs; exact positivity of every simple ribbon quantum dimension
therefore identifies the unique compatible child. An exact nonpositive real
or nonreal dimension is a child-level obstruction, while rejection of the supplied
metric leaves the positive existential proposition `UNRESOLVED`. The
`Rep(Z2)` positive and negative children exercise the two outcomes.

The proposal-only content-bound scalar successor now persists canonical dense
Gram bytes, a complete logical metric witness, the proved balanced
proposition, every induced child/lineage endpoint, and a three-state validity
proposition whose semantic subject is the existing exact ribbon child. It
reuses one exact parent-metric result inside the same Julia call instead of
deterministically recomputing it; the Drinfeld lineage and every registered
entrypoint still replay. This closes the supplied-witness theorem-application
slice, not complete parent-metric existence, the direct atomic
dagger/standard-duality witness, matrix child identity, a released theorem
certificate, or independent replay.

A rejected witness is never a negative existential result. A parent or child
`DISPROVED` claim requires an independently replayable exact decision of the corresponding
full real-algebraic feasibility proposition, unless a checked theorem supplies a complete
obstruction. Failure of numerical optimization, a bounded gauge search, or absence from an
external database remains `UNRESOLVED`.

The supplied-metric checker exposes complete metric/associator/braiding phase
counts through its optional observer. For a checked identity Gram it reuses
the exact row-isometry kernel; large blocks use the canonical verifier's
faithfully replayed coefficient field, including every F value and conjugate.
Other Gram witnesses retain the full tensor-metric equation above. Observation
failure is verdict-inert. The [actual ten-parent Z5 qualification](../reports/cyclic-compiler-retirement-2026-09-10.md#complete-z5-metric-qualification)
does not by itself supply a category-pair theorem receipt, a child identity or
refinement completeness.

## Joint equivalence, storage, and completeness

- Every child key includes the parent equivalence orbit and the refinement orbit.
- Fusion-ring automorphisms, vertex-basis gauge, and monoidal natural isomorphisms act
  jointly; quotienting them in separate, order-dependent hashes is insufficient.
- The same spherical/ribbon object reached through two construction paths is stored once,
  with multiple provenance edges.
- A balanced child stores a replayable edge to its induced pivotal child; that edge must
  be equivariant for the exact homomorphism from the braided-parent stabilizer to the
  fusion-parent stabilizer along the forgetful parent edge. Neither the lineage nor that
  homomorphism can be replaced by an unrelated hash.
- Canonical pseudo-unitary and unitary children carry theorem/construction provenance, not
  a special identity rule that suppresses other children.
- Historical `UMTC` and `MTC_nonunitary` labels remain evidence assertions and do not
  populate current children until the new checker and key validate them.

The input schema, refinement equivalence, child key, and completeness witness need one
versioned release. Complete `spec@v3` presentations supply parent data, not an
omitted refinement. Historical parent envelopes likewise carry no implicit
pivotal, balanced or unitary structure; their evidence remains unchanged.

Refinement identity is not a hash of the parent followed by an unrelated hash of the
new scalars. For each parent orbit, the exact parent stabilizer acts on the complete
refinement data. The child quotient must emit and replay every parent-stabilizer image
and every orbit-membership edge. Tensor natural automorphisms describe the torsor of
pivotal or twist choices; they do not license collapsing all choices, since different
choices can change traces and TQFT invariants. Induced-pivotal edges replay the
forgetful-parent stabilizer homomorphism, while combined unitary-child witnesses transform
under the corresponding child action.

For scalar `equivalence@v1`, the quotient reconstructs the
complete F and R coordinate key universes directly from `N`; caller order is
irrelevant and any omitted, repeated, extra, or table-absent coordinate
rejects certification. It then recomputes the fusion and braided parent
stabilizers, the forgetful inclusion, every raw-child action edge, and every
orbit-lineage target. The verifier independently owns complete Smith counts
and the Drinfeld formula. `ScalarRefinements.scalar_refinements` composes those
proof surfaces after complete parent verification. Its direct return binds
complete exact F/R parent envelopes and child identities to the complete
coordinate, classification, partition and lineage calculation. It neither
writes a bundle nor mints a second identity for that calculation.

The child key pulls the parent and child to canonical based-ring coordinates,
retains every automorphism attaining the minimal saturated-lattice parent
signature, and serializes the complete sorted exact child-coordinate orbit
under those minimizers. The consumer requires the resulting identity partition
to equal the independently replayed parent-stabilizer quotient. Solver order
and an arbitrary tie-breaking representative therefore cannot enter
scientific identity.

Parent canonicalization and both complete minimizer sets are computed once
per operation by `ScalarIdentity`; they are shared across children, never
persistently cached. No minimizing map is discarded just because another map
has the same parent signature. Child keys keep their existing exact payloads.

The unconsumed native bundle writer/replayer, its completeness and lineage
identity wrappers and exclusive protocol tests are retired. Their original
data remains unchanged, with full old-protocol replay available at producing
Git revision `38cc20a6`. Current tests compare the original mathematical values
with the direct complete result, rather than maintaining that old protocol.
The earlier Python mirror was structural only, not independent mathematics.
Independent Smith/count, full action, quotient and Drinfeld checks remain.
Pointed `Z3` passes gauge and presentation
invariance, conjugate-braiding separation, and mutation controls; rank-one
`Vec` proves that an empty explicit F/R coordinate universe remains valid.
A complete empty character solution set also stays representable. Release,
product storage, multiplicity `equivalence@v2`, compatible-metric existence,
and atomic unitary-child evidence remain open.

Each parent carries a separate terminal accounting row:

```text
parent identity
raw pivotal/balanced solutions
checker-admitted children
spherical/ribbon partition
refinement orbits
parent-unitarizability status
per-child compatible-unitarity status
completeness witness or named unresolved blocker
```

No parent disappears when it has no admitted child. A certified empty refinement set is
a theorem; every other zero result is unresolved. Resource stops are operational and
resumable, never semantic limits.

## Implementation order inside theory step 5

1. Specify exact pivotal, spherical, balancing/ribbon, induced-Drinfeld/pivotal, parent
   positive-metric, and child-compatible-unitarity tensors, including basis-change laws
   and typed completeness semantics.
2. Land checkers before solvers, with positive, negative, gauge-transformed, and
   non-spherical controls.
3. Prove the refinement-equivalence key on a nontrivial mini-trial.
4. Enumerate all pivotal/spherical children of fusion parents in the declared window.
5. Enumerate all balanced/ribbon children of braided parents, bind every induced pivotal
   child, and derive exact S, T, Gauss phase, and central charge only on admitted ribbon
   children.
6. Construct/check parent-unitarity witnesses, then separately prove or leave unresolved
   each child's compatible-unitarity axis.
7. Replay historical profile rows, retaining every unresolved existence or completeness
   obligation explicitly.

## Retained claim-scoped implementation snapshot

The retained proposal snapshot includes exact pivotal/spherical,
balancing/ribbon, and parent-unitarity predicates, each with a
multiplicity-free wrapper, implement the complete pivotal-operator,
double-braiding, and positive-metric equations. Pivotal controls cover
non-spherical pointed `Z3` characters, a non-unitary duality gauge, the Yang--Lee
negative pivotal indicator, a genuine `Rep(A4)` multiplicity-two block, and a nonscalar
involutive obstruction. Balancing controls cover a ribbon and a balanced non-ribbon
pointed `Z3` structure, an arbitrary non-unitary vertex-basis gauge transform,
relabelling, incomplete inputs, and a multiplicity-two block whose trace and determinant
agree with the target while the full matrix does not. This remains checker
evidence until composed by the complete scalar consumer; it is not a
released child writer. The parent prerequisite is now
stronger: the committed representation-theoretic writer constructs a genuine
braided `Rep(A4)` parent from explicit intertwiners and the symmetric flip, and
the exact matrix checker verifies both hexagons before the same complete
balancing block is used. The parent-unitarity controls include
pointed `Z3` in both unitary and non-unit-modulus gauges and the genuine
`N^{3,3}_3=2` Rep(A4) parent before and after a non-diagonal, non-unitary
`GL(2)` presentation change; non-Hermitian, indefinite, incomplete, and
F/R-isometry mutations are rejected. A rejected metric remains a rejected candidate
witness, never a proof of non-unitarizability. The metric predicate currently proves only
a parent witness. The balanced-to-induced-pivotal coordinate primitive and
positive-dimension child-specific unitary-ribbon theorem application are
implemented locally. Historical scalar child/lineage bundles remain readable
at their producing source, but no atomic unitary-child theorem artifact exists. The complete
character proposal
enumerator now extracts all raw pivotal and balancing solutions through an exact Smith
transformation; an independent relation-lattice/Smith/count checker verifies every
assignment and catches missing or duplicate points. Pointed `Z3`, Yang--Lee, and
`Rep(A4)` controls pass. The multiplicity-free parent-stabilizer quotient now exhausts
ring automorphisms, filters them by exact F or joint F/R parent-orbit membership, and
replays every child edge. A nontrivial `V4` cocycle control proves why all of `Aut(N)`
cannot be used in place of the stabilizer. A second pointed `V4` control
proves the proper braided-to-fusion stabilizer inclusion and lineage-orbit
descent. The direct scalar consumer preserves that complete calculation
without the old persistence protocol. Profile release, compatible-metric existence
enumeration, the direct atomic unitary-child witness, and the multiplicity
`equivalence@v2` stabilizer/orbit proof remain open.

The content-bound primary-artifact lane now also accepts one dense complete
exact pivotal presentation, binds it to one complete exact `F` proposition,
reconstructs every scalar or matrix pivotal-operator block, and reports local
pivotal validity separately from sphericality. It retains non-spherical
children and does not use complete enumeration merely to validate
one nominated child. A successor component now gives one such proved-valid
multiplicity-free scalar child its existing
`pivotal-refinement-child-key@v1` identity under the exact F-parent
stabilizer. The nontrivial `V4` cocycle control has six ring automorphisms but
produces child classes of sizes `[1,1,2]`, mechanically preventing replacement
of the parent stabilizer by all of `Aut(N)`. This single-child component does
not solve or enumerate the complete character system. Independent
mathematical replay, general matrix equivalence, all-child completeness and
quotient evidence, and release authority remain open.

The one-parent/many-child implementation additionally has a private execution
composition path. A freshly completed `F` or pivotal proposition may be reused
only inside the same top-level transaction and only after complete canonical
identity-byte equality and proposition-kind equality. The context is
nonserializable, nonpersistent, and nonauthoritative; the registered component
still performs a full replay without it. This removes duplicate execution of
an identical proposition, not any parent, child, equivalence, enumeration, or
independent-replay obligation. The exact call audit and controls are recorded
in the
[transaction-local reuse report](../reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md).

The content-bound primary-artifact lane also now accepts one dense complete
exact balanced presentation under one proved-valid R parent. It checks every
double-braiding block, retains balanced non-ribbon children, derives rather
than accepts the pivotal coordinates through the fixed Drinfeld convention,
replays the complete derived pivotal presentation, and requires ribbon
duality to agree with sphericality. Semion fixes the pivotal-indicator sign;
pointed `Z3` retains a balanced non-ribbon child; and symmetric `Rep(A4)`
exercises a genuine multiplicity-two block. This is deliberately a local
validity slice: balanced, ribbon, and induced-pivotal semantic identities,
all-child enumeration and quotient, general matrix equivalence, compatible
unitarity, and release remain open at that balanced-local checkpoint. The
subsequent scalar compatible-unitarity successor closes only the supplied-
witness same-ribbon-child proposition described above; all global and matrix
obligations remain open. See the
[balanced local-validity audit](../reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md).
See also the
[compatible-unitarity boundary audit](../reports/compatible-unitarity-content-boundary-audit-2026-07-29.md).
<!-- scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30 -->
<!-- scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2 -->

## Accepted rule-evolution decision

The accepted release scope is the full hierarchy above over whatever finite parent
windows are declared: fusion parents with all pivotal/spherical children, braided parents
with all balanced/ribbon children, parent unitarizability as an independent proved axis,
and compatible unitarity resolved separately for each data-bearing child. ADR 0018
accepts this quantified scope; it does not pre-approve a particular solver, certificate
format, or generated verdict.

Primary theorem guardrails:

- Bruce Bartlett,
  [Fusion categories via string diagrams](https://arxiv.org/abs/1502.02882):
  canonical pivotal operators and explicit pivotal-structure equations.
- Etingof, Nikshych, and Ostrik,
  [On fusion categories](https://arxiv.org/abs/math/0203060): the canonical positive
  spherical structure on a pseudo-unitary fusion category.
- Drinfeld, Gelaki, Nikshych, and Ostrik,
  [On braided fusion categories I](https://arxiv.org/abs/0906.0620): braided,
  spherical, and modular structure relations.
- Galindo,
  [On braided and ribbon unitary fusion categories](https://arxiv.org/abs/1209.2022):
  unitarity of braidings and the unitary ribbon result in the unitary setting.
- Reutter,
  [Uniqueness of unitary structure for unitarizable fusion categories](https://arxiv.org/abs/1906.09710):
  uniqueness conditional on unitarizability, not existence.
