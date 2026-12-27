# Categorical refinement profiles — accepted design scope

**Audience:** theory-track builders and rule-evolution reviewers
**Status:** optional properties of complete NF/NFR are the bounded current
delivery. The broader claim-scoped catalogue under ADRs 0018 and 0022 remains
partial research design, not an admission or first-release gate. Current priority
and completion state are owned by the [roadmap](../ROADMAP.md).
**Owner:** `T-UNIT-RIB`
**Authority:** ADR 0017 fixes the semantic separations. ADR 0018 records the
historical exhaustive-catalogue quantifiers, not a requirement on each general
FC/BFC product. This document owns the refinement design.

Current-consumer review: 2026-10-24. The equations and finite-window completeness
requirements below apply when that exhaustive catalogue is claimed; they do not
require every research NF/NFR result to supply every refinement. The current owners
and open limits are separated from retired proposal protocols in the
[implementation snapshot](#retained-claim-scoped-implementation-snapshot).

## Scientific proposition

Complete `(N,F)` data define a verified fusion-category parent only after the
required fusion, invertibility, rigidity and pentagon predicates pass.
Complete `(N,F,R)` additionally requires both hexagons for a braided parent. Neither
parent silently contains a pivotal, spherical, ribbon, or compatible unitary structure.
Those structures are additional mathematical data and can change dimensions, twists,
modular data, and the resulting TQFT.

The proposed catalogue hierarchy is:

| Parent or child | Supplied or constructed data | Exact admission obligation |
|---|---|---|
| fusion parent | `(N,F)` plus rigidity | pentagon, invertible associator blocks, duality bubbles |
| pivotal child | monoidal natural isomorphism `j: Id -> **` | pivotal coherence |
| spherical child | a pivotal child | equality of left and right traces on all simples |
| braided parent | fusion parent plus `R` | both hexagons; a claimed Müger-center classification has its own exact computation |
| balanced child | braided parent plus twist; its pivotal child is derived through the versioned Drinfeld isomorphism | balancing coherence plus exact induced-pivotal binding |
| ribbon child | balanced child | dual compatibility and independently replayed agreement with sphericality of the induced pivotal child |
| modular child | ribbon child | nondegenerate braiding / invertible exact S |
| parent-unitarity witness | positive Hermitian forms compatible with tensor, duality, F, and R data | exact positivity and isometry equations in the supplied parent presentation |
| child-compatible-unitarity witness | one parent-unitarity witness plus a specific pivotal/balanced/ribbon child | atomic dagger, duality, positivity, induced-pivotal, twist, and child-identity compatibility |

Parent records remain valid even when no refinement has yet been found. Conversely, “no
refinement exists” is a quantified negative claim: it requires an exhaustive exact
refinement solver and certificate, not a failed search.

## Current optional property supplement

The bounded implementation in [#537](https://github.com/TanTsiChen/autoTQFT/issues/537)
does not activate the exhaustive catalogue below. Complete general NF/NFR acceptance
and original-record reading remain independent of classification. In particular,
nonunitary, degenerate and unassessed categories remain scientific products.

`verification.properties.assess` checks extra mathematical properties conditional on
the complete parent. `evidence.category_properties.assess` supplies that premise through
the original public proof reader and returns an immutable `PropertyRecord`. It snapshots
the actual witnesses before checking, then binds the original proof/presentation,
witnesses and predicate outcomes together. `retain(record, path)` writes those original
bytes; it does not accept an edited assessment or mint a new binding for it. Inspection
returns detached views, not writable evidence.

The supplement stores no independent property summary. One shared consequence rule
derives properties and tags from the retained predicate outcomes and checks their
premises on both live and cold paths. The cold reader performs no native work or new
algebra. It checks original evidence association, not authenticity of an arbitrary
producer. No signatures or current-source locks are introduced. The supplement does
not duplicate N/F/R or rewrite a completed record. Classification tags are a view,
not another identity, acceptance authority or DB writer.

| Property | Current evidence and scope |
| --- | --- |
| `unitarizable` | A complete positive fusion-space Gram witness in the original basis, checked by the existing exact metric predicate. Rejection leaves existence unknown, not false. |
| `nondegenerate`, `symmetric`, `center_is_svec` | Complete N/R double braiding in the existing supported exact domain; a successful balancing check supplies the same channel scalars without repeating matrix products. The entire center, and the nontrivial invertible object's self-exchange, qualify sVec. |
| `ribbon`, `unitary_ribbon` | The supplied twists, exact balancing/Drinfeld lineage and the existing compatible-unitarity predicate. Parent unitarizability never qualifies every ribbon child. |
| `modular`, `unitary_modular`, `unitary_super_modular` | Conjunctions of matching properties of this parent and these supplied twists. They are not standalone producer tags. |

Each property has `value: true`, `false` or `null`, its mathematical scope and a reason.
Null includes missing structure, unsupported arithmetic and operational failure. A
failed supplied witness is retained as such, not silently promoted to a negative
existence theorem. A negative exact dimension may refute compatibility of the selected
ribbon child while leaving the unitary parent intact. A known nontrivial center rules
out modularity for the given braiding, not validity of that BFC.

This explicit optional call does not synthesize metrics, solve refinement equations,
select physical profiles or compute S/T, GSD or TEE. With no braiding proved, braided
properties remain unknown, not false. The mathematical predicates support scalar and
multiplicity coordinates; an unavailable optional route cannot invalidate the parent.
No source-version lock, general proof graph, automatic profile loop or mandatory
classification stage is introduced.

Updating the TQFT interpreter, category-input view and downstream task bridge belongs
to [#538](https://github.com/TanTsiChen/autoTQFT/issues/538), in an independent PR.
This supplement changes none of those interfaces or their physical claims. Theory
co-reviews the mathematical join; full-chain owns downstream receiving. See the
[direct operation](../INSTALL_AND_OPERATE.md#optional-category-properties).

## Category-level topological qualification

[#637](https://github.com/TanTsiChen/autoTQFT/issues/637) is a distinct operation:
given an original positive complete NF/NFR proof, determine supported 2+1D
topological interpretations without asking the caller to choose a profile or
guess all extra witnesses. `evidence.tqft.qualify(root)` reads that proof;
`verification.qualification` calls the existing exact mathematical owners.
The operation returns a derived report, not an editable proof supplement, a
replacement category, another DB or a mandatory acceptance gate.

The first implementation decides spherical-structure existence on the fixed
NF using the full pivotal operators and [Bartlett's Theorem 5.4](https://arxiv.org/abs/1502.02882v2).
The scalar sign equations are solved over F2 and replayed exactly; no list of
all refinements is materialized. For NFR, the spherical trace of self-braiding
produces candidate twists, independently checked by full balancing and
Drinfeld/pivotal lineage. The chosen positive structure is used when it exists.

| Branch | Exact proposition and data | Does not claim |
| --- | --- | --- |
| `state_sum` | Spherical C gives TV(C), with bulk **Z(C)**; report input dimensions and bulk total quantum dimension. For proved unitary C, conditional disk TEE uses that bulk dimension. | Input objects are bulk anyons, or complete center S/T was constructed. |
| `bosonic_modular` | The **given braiding** and derived ribbon structure are nondegenerate; derive exact S, twists/spins, Gauss anomaly and closed-surface dimensions. Proved unitary inputs also supply conditional disk TEE. | A nonunitary mathematical TQFT is a Hermitian gapped phase, or a degenerate supplied R excludes every alternative R. |
| `fermionic_anyon` | The given braiding has centre sVec and a positive-dimension local fermion of twist −1. Keep full premodular S and twists, orbit S/T², fusion numbers and spin residues. Unitary theories also give intrinsic torus counts, disk TEE and a charge residue modulo 1/2. | A selected extension, periodic-periodic parity split, absolute central charge or microscopic realization. |

The [#646 observable increment](https://github.com/TanTsiChen/autoTQFT/issues/646)
has no pointedness or multiplicity restriction. Original-object spins are modulo
one; fermion-orbit spins are modulo one half. Reduced S is sqrt(2) times the
parent-normalized S block. Quotient fusion numbers sum the two output channels
in each orbit; their complete character identities are checked with reduced S.
The output never asserts that these quotient numbers have their own N/F/R.
Failed optional reduction preserves the already qualified full ribbon data.

For a proved unitary interpretation, TEE is the exact descriptor ln(D), not a
floating-point entropy or finite-size prediction. The fermionic branch explicitly
identifies the local fermion with the vacuum and uses D_parent/sqrt(2). Thus
sVec gives gamma=0. This convention is ordinary vacuum-disk von Neumann entropy,
not a parity-projected or symmetry-resolved entropy. Nonunitary branches do not
receive this physical prediction. Bosonic T is diag(twists), without a framing
factor; c modulo eight does not determine absolute c or exp(-2*pi*i*c/24).

Full spin-sector maps and periodic-periodic parity counts need additional input. See the
bounded [#647 operation below](#selected-fermionic-torus-refinement).
Full-chain receiving/comparison is [#648](https://github.com/TanTsiChen/autoTQFT/issues/648),
not part of this mathematical producer. Entanglement spectrum is excluded from
this batch. Neither outstanding issue blocks ordinary complete FC/BFC validity.

Each branch says `PROVED`, `DISPROVED` or `UNRESOLVED` at its stated subject.
`unitarizable.value` is true from an exact positive metric or the pointed-category
theorem; false from non-pseudounitarity; otherwise null. A failed identity metric
is never a negative existence result. Sphericity and nonunitary TQFT remain useful
independently of positive metrics. An sVec center with an incompatible selected
ribbon structure leaves alternative spherical choices unresolved, not excluded.
NF alone leaves direct braided interpretations unresolved; state-sum qualification
does not solve for another braiding or full center data. Operational failure is a
nonresult, not a mathematical negative. There is no universal unitarizability,
all-braidings or microscopic-phase decision claim.

This does not alter the supplied-witness `PropertyRecord` contract above. The
optional `properties` argument reuses a positive compatible-metric predicate
only after the existing evidence owner has associated the original record with
this exact category, presentation and NF/NFR scope. It does not select the
record's twists or mistake a negative ribbon child for a nonunitary parent.
The result names the original property reference, and no metric algebra is
repeated. Direct mathematical callers owe that same positive premise, just as
they owe the original coherence proof; their argument is not new proof admission.

### From a verified braiding to a numerical test

For a given complete, verified N/F/R, the interpreter has two scientific steps.

1. Decide whether the supplied category is unitary with trivial transparent
   sector (UMTC), or unitary with transparent sector sVec (super-modular).
   Preserve the actual positive-metric or pointed-theorem evidence, separately
   from any failed supplied metric. A proved obstruction excludes this unitary
   interpretation; unfinished calculations stay unresolved. The mathematical
   category remains available, including nonunitary examples such as Yang–Lee.
2. Derive the applicable modular data, ground-space dimensions and vacuum-disk
   topological entanglement entropy from that same qualification. Each optional
   observable retains its own evidence. In particular, both central-charge
   congruences must agree with their exact phases, and an unavailable
   central-charge calculation does not discard proved S, T or dimension data.

Qualification may compute modular matrices to test non-degeneracy. The two
steps describe responsibilities, not a requirement to repeat that arithmetic.
The producer records the physical selection once in `physical` in the original
qualification result. Direct and numerical views read that decision and its
selected data; they never reclassify a serialized report. A Drinfeld centre is a different mathematical construction;
it cannot supply missing predictions for the given braiding. Full fermionic
spin-sector maps and the R–R parity split require the separately selected
extension. Preserve spin structure and parity wherever dimensions are given.

The selected category and presentation define the target throughout the
numerical investigation. Report filenames, duplicate files and additional
citations cannot change which theory is being tested. Original mathematical
evidence remains with the evidence owner; displaying or copying a report does
not create another category or proof.

Numerical comparison is downstream of these two steps. It needs an actual
observation of the indicated quantity in the declared physical space. Select
observable fields from the numerical producer's structure, including valid
conditional branches; metadata and failed measurements are not observations.
Use the same original spectral prefix and exterior-gap evidence when comparing
or reopening an old result. Preserve uncertainty, basis, orientation,
normalization and finite-size limitations. A finite comparison alone does not
certify a microscopic phase.

The deterministic producer owns the first three mathematical obligations below.
The comparison program owns the last two observation obligations. Reading or
handing off a result checks its original bytes and category association, without
repeating either the native calculation or its mathematical decision.

| Claim | Required evidence | If the evidence falls short |
|---|---|---|
| Given unitary braiding | A complete N/F/R presentation and its own unitary and ribbon decisions | Keep mathematical results, including nonunitary ones. Do not substitute a centre or extension. |
| Selected spin extension | A proved unitary modular extension and checked embedding | Preserve the extension decision, candidate metric result and any reconstructed witness separately. |
| Bosonic central charge modulo eight | The exact Gauss phase equals $\exp(2\pi i c/8)$ for the proposed residue | Omit the charge alone. |
| Fermionic central charge modulo one half | A proved congruence with the recorded exact phase for this residue | Omit the charge alone. The orbit matrices have separate checks. |
| Torus spectral test | Ordered levels through the requested prefix and exterior gap in the declared space | Preserve the prediction. A merged spectrum cannot supply a parity-resolved gap. A restricted spectrum cannot supply the total gap. |
| Exclusion by comparing predictions | Different predictions on a common measured coordinate of the same physical instance | Track each point of a series by its original measurement. Plans, failure reports and extra citations do not supply the missing comparison. |

The lattice task can select an independent [physical hypothesis](../INSTALL_AND_OPERATE.md#selecting-a-lattice-target)
with its own source and observable predictions. These are conditional inputs.
They require no category presentation and carry no verification claim.

For a retained category, the lattice task computes one result with `--qualify`, or reuses an original
Worker result with `--tqft-report`. The general interpretation profile uses the
same calculation and saves the same `qualification.json`; asking for both does
not create two reports. The existing `topological_qualification` resource kind
belongs to these program-produced results. User-supplied `physical_interpretation`
files remain readable research notes, even if their JSON resembles a result.
They cannot enter the prediction index or replace the computed target.
Independent reference hypotheses remain available for explicitly conditional
comparisons. An exact copy of a computed report refers to the same result;
a changed note does not acquire its authority from matching input references.

Test these boundaries together. Check pointed and nonpointed models,
non-self-dual labels, a change of fusion basis, split and nonsplit fermionic
theories, and different extensions of the same parent. Use independent
expected phases, dimensions and entropies, then check that deliberately
insufficient spectra and mismatched theory inputs fail at the proper boundary.

### Recovering a positive metric

For a nonpointed N/F/R presentation whose identity metric fails, the
interpreter tries to reconstruct positive diagonal Gram matrices. For each
invertible block M the constraint M† L M = D is equivalent to
L M = (M⁻¹)† D. When the metrics are diagonal, each nonzero entry fixes a
ratio of squared norms. An F row or column has the product of the two
vertex norms squared, and an R row or column has one vertex norm squared.
Eliminating the exponents with positive algebraic roots gives a candidate
metric. The existing metric verifier independently checks every block.

When fusion has multiplicities, a change of basis can introduce
off-diagonal entries in a vertex Gram matrix. Consider a subblock
A = F[e,f] relating two intermediate outcomes and the reverse subblock
B = F⁻¹[f,e]. The tree metrics on these outcomes obey H_e A = B† H_f.
It follows that H_e AB = (AB)† H_e. Since H_e = G₁ ⊗ G₂, tracing over
the second vertex gives G₁ Tr₂(AB) = Tr₂(AB)† G₁ by cyclicity on that
vertex. Exchanging the vertices gives a linear constraint on G₂.
The reverse product BA supplies constraints on the other fusion tree.

The exchange relation R_ab† G_ab R_ab = G_ba lets the interpreter solve
the constraints for both input orders in a common basis. For identical
inputs the exchange itself supplies a linear constraint on G_aa.
When a single path on each side carries
the same multiplicity space with one-dimensional spectators, the relation
A† G A = r G gives r = |det A|^(2/m) for a matrix of size m. This also
gives a linear constraint. A one-dimensional solution space fixes a
positive Gram matrix up to scale if its normalized generator is positive
definite. Substituting the resulting matrices into L M = (M⁻¹)† D leaves
only positive scalar ratios, which use the same elimination as above.
Rescaling each G_ab^c by s_a s_b / s_c with positive s and s_unit = 1
preserves all equations. Once only this freedom remains, the solver can
fix a representative without inverting further associators.

The verifier checks every proposed Gram matrix and every F and R isometry
in the original bases. A failed reconstruction, including an underdetermined
linear system, leaves unitarizability unresolved. An explicit Gram witness
can still establish unitarity. A rejected supplied witness rules out only
that witness.

The `unitary-braided@v1` profile reads the physical predictions of the
given braiding from this operation. It requires the proved unitary branch
and exact S checks, including the orbit checks for a super-modular category.
Category input, lattice preparation and target-aware comparison can use this
profile without selecting a bosonic or fermionic family in advance. The
`matrix-supplied-unitary-ribbon@v1` profile retains its supplied-witness contract.

## Intrinsic fermionic predictions

These predictions assume a unitary spin realization of the checked
super-modular theory. They use the given braiding without choosing a
particular modular extension. For an unpunctured torus let r be the number
of local-fermion orbits. In the NS–NS basis each orbit contributes one
state. Modular transformations connect the three even spin structures.
The R–NS and R–R bases have one state per length-two vortex orbit and
one per fixed vortex. Thus all four dimensions are r. All states in the
three even spin structures have even parity. In R–R the fixed vortices
have odd parity, and their number requires more data.
See [Delmastro et al., Eqs. (A.33) and (A.40)](https://arxiv.org/pdf/2101.02218v3).
In the vacuum-disk entropy the same orbit convention gives
γ = ln(√(Σ_orbits d²)) [Bonderson et al., Eqs. (166)–(167)](https://arxiv.org/pdf/1706.09420v2).

### Local derivation of the central-charge residue

Write U = diag(θ²) on the orbits, m = ord(U), and S for the normalized
orbit matrix. By [Cho et al., Eq. (4.10)](https://arxiv.org/pdf/2210.03681v1)
and [You, Eq. (8)](https://arxiv.org/pdf/2311.01096v1), the linear
congruence representation of the theta subgroup sends s to S and
t² to V = uU, with u = exp(−2πi c/12). The following elimination uses
only the existence of such a lift. The level and u are both unknown.

1. Choose an even multiple N of the level. For any b coprime to 6N
   there is a theta-subgroup word reducing to diag(b⁻¹,b) modulo N,
   given in step 2. Conjugating t² by its inverse gives t^(2b²) modulo N.
   Since V^m = u^m I, we have u^(m(b²−1)) = 1. The gcd of all such
   b²−1 is 24. Indeed each is divisible by 24. The Chinese remainder
   theorem allows b congruent to 5 modulo 16 and 9 while avoiding all
   other prime divisors of N, so no higher power of two or three divides
   the gcd. For any prime p above three one can likewise choose b
   congruent to 2 modulo p. Hence V^(24m) = I.
2. Now use any positive b coprime to 6m. Choose a such that
   ab ≡ 1 modulo 2m and set k = (1−a)/2. With the standard generators
   of SL(2,Z), define
   h = t^(2k) s (t²s)^(b−1) t^(2k) s⁻¹. Direct multiplication gives rows
   (2a−a²b,1−ab) and (ab−1,b), hence h is diagonal modulo every divisor
   of ab−1. Replacing V by U in the corresponding matrix word H changes
   only an overall scalar.
3. To justify the same conjugation without knowing N, enlarge N to a
   multiple of 48m. Write N = G B where B contains exactly the prime
   powers in N supported on primes dividing b. Then G is divisible by
   48m. We can impose ab ≡ 1 modulo G without changing H, since k
   changes by a multiple of m. Choose e = 1 modulo G and 0 modulo B.
   The image of t^(2e) equals V by step 1. Modulo G the word h is
   diagonal, and modulo B the element t^(2e) is the identity. Thus
   h⁻¹ t^(2e) h = t^(2e b²) modulo N, giving V H = H V^(b²).
4. It follows that U H = z_b H U^(b²), with z_b = u^(b²−1). A nonzero
   entry of the vacuum column supplies z_b because the vacuum twist is
   one. The verifier checks this relation on every matrix entry.
   As b ranges over integers coprime to 6m, the gcd again reaches 24.
   Bézout coefficients combine the z_b into u^24 = exp(−4πi c).
   We replay each scalar from this result and take half the phase in
   turns of its complex conjugate, in [0,1/2).

The word, level elimination and Bézout calculation above are local
arguments. No vanishing-only criterion is used as a numerical charge.
If the exact scalar checks fail, the charge stays unresolved. The
calculation cannot determine an absolute lift, an edge theory or the
thermal Hall conductance of a specific lattice model.

## Selected fermionic torus refinement

`evidence.tqft.qualify_spin` takes original complete parent and extension proofs,
a unit-preserving simple-label injection in the same fusion bases, and a
distinguished extension fermion. It compares every parent N/F/R coordinate
against the selected full subcategory, including exact coefficient embeddings.
Ordering, annotations and scalar versus one-channel matrix encodings are not
mathematical restrictions. Different fusion gauges must first be explicitly
transported; no equivalence or extension search is hidden in qualification.
An optional original extension property record reuses its proved metric.

The extension must qualify as unitary modular, with the parent image exactly
the fermion centralizer and twice its global dimension. `SpinTorus` then computes
the four torus spin sectors using the
[selected-extension construction](https://arxiv.org/html/2109.10922v3#S2.SS1).
The report distinguishes even and odd parity, source and target sectors, basis
coordinates and unframed T. Fixed vortices give odd RR states: their T is diagonal,
and their S is derived from the complete associator's transverse Wilson-loop
trace and the positive Kirby loop. The report identifies the supplied
`Hom(b,f tensor b)` splitting basis, without assuming that a raw fusion gauge is
orthonormal. All even maps are checked by exact invariant-subspace projection;
the punctured map checks its rotation and projective modular relations.
`mapping_class_actions_complete` is false if that odd replay fails. States and
already computed even maps remain available; no ordinary-S subblock is substituted.
See the [formula and qualification report](../reports/theory-punctured-spin-s-2026-11-04.md).

This #647 operation is genus one only. It returns the selected extension's
central-charge congruence modulo eight, not an absolute lift, and the parent's
disk-entropy convention. These are conditional topological predictions, not
microscopic finite-size GSD or a lattice-phase identification. Failed supplied
association or uncompleted qualification does not invalidate either category
or disprove the existence of another extension. General FC/BFC admission stays
independent. The finite selected unitary genus-one producer is delivered through
#658/#664; its [scope closeout](../reports/theory-punctured-spin-s-2026-11-04.md#merged-qualification-and-scope-closeout--2026-11-05)
does not qualify higher genus, extension discovery or an absolute central-charge
lift. #648 owns downstream receiving separately.

## Exhaustive-catalogue quantifiers (separate research scope)

These obligations govern an explicit exhaustive-catalogue claim. They do not
apply to general complete-category admission or to the optional property call.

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
The historical single-child successor demonstrated these parent-stabilizer
semantics for one proved balanced presentation without global Smith
enumeration. Its pointed-`Z3` and `V4` controls distinguish the same-child
identity/lineage calculation from a complete child-set proof. The proposal
adapters and their claim-runtime connection protocol are no longer current
APIs; preserving that scientific distinction does not require restoring them.
Current child keys and the complete scalar consumer use the retained exact
owners above. Matrix child identity/quotient and released-profile authority
remain open. The earlier local-identity experiment is recorded in the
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
[Galindo v3, Remark 2.2(ii)](https://arxiv.org/html/1209.2022v3), citing Yamagami,
*Polygonal presentations of semisimple tensor categories*, Section 4,
printed pp. 83--84,
the complete positive F-metric is equivalent to existence of a unitary fusion-category
structure. Raw producer-supplied duality-adjoint scalars with no fixed convention are not
premises, but compatible standard duality solutions must be derived or checked in the
same versioned convention when the witness is materialized. For a verified braided
parent, Galindo's Theorem 3.2 then makes every braiding unitary, while the explicit R
equation is retained as direct replay evidence.

The local metric predicate checks these isometries, not the pentagon,
hexagons or rigidity again. Its positive result is conditional on separately
verified complete parent data in that exact gauge. It is not a category proof
or a replacement for the ordinary complete verifier.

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

The historical proposal-only scalar successor persisted canonical dense
Gram bytes, a complete logical metric witness, the proved balanced
proposition, every induced child/lineage endpoint, and a three-state validity
proposition whose semantic subject is the existing exact ribbon child. It
reused one exact parent-metric result inside the same Julia call instead of
deterministically recomputing it; the Drinfeld lineage and every registered
entrypoint still replayed. That experiment closed its supplied-witness theorem-application
slice, not complete parent-metric existence, the direct atomic
dagger/standard-duality witness, matrix child identity, a released theorem
certificate, or independent replay. Its retired persistence adapter is not a
current research requirement; the direct exact predicates remain in `Verify`.

A rejected witness is never a negative existential result. A parent or child
`DISPROVED` claim requires an independently replayable exact decision of the corresponding
full real-algebraic feasibility proposition, unless a checked theorem supplies a complete
obstruction. Failure of numerical optimization, a bounded gauge search, or absence from an
external database remains `UNRESOLVED`.

The supplied-metric and composite unitary-ribbon checkers accept an optional
`progress` observer. The composite forwards complete pivotal, monodromy,
Drinfeld, coordinate and metric/associator/braiding phase counts. Its induced
coordinates use the pivotal blocks reconstructed in that same call; there is
no second F reconstruction, persisted cache or producer-supplied pivotal proof.
For a checked identity Gram the metric check reuses
the exact row-isometry kernel; large blocks use the canonical verifier's
faithfully replayed coefficient field, including every F value and conjugate.
Other Gram witnesses retain the full tensor-metric equation above. Observation
failure is verdict-inert; wall deadlines remain with the consuming process
owner, not the observer. The [actual ten-parent Z5 qualification](../reports/cyclic-compiler-retirement-2026-09-10.md#complete-z5-metric-qualification)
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
and the Drinfeld formula. The public
`identity.complete_scalar.compute_scalar_refinements` prepares canonical N
with `identity.spine`; the internal `ScalarRefinements.scalar_refinements`
kernel composes those proof surfaces after complete parent verification.
Its direct return binds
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

This is the dependency order of the retained refinement work, not an instruction
to repeat already qualified checker/scalar-consumer steps. Actual next work is
selected through the roadmap and the remaining limits below.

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

The current exact owners are
[Verify](../../prototype/jl/src/Verify.jl),
[ScalarRefinements](../../prototype/jl/src/ScalarRefinements.jl) and
[ScalarIdentity](../../prototype/jl/src/ScalarIdentity.jl). A `claim-scoped`
label is a lifecycle classification, not evidence that the mathematics is
unused, incomplete or redundant.

| Capability | Current scope and limitation |
| --- | --- |
| Supplied pivotal, balanced and positive-metric predicates | The matrix `*_v2` entries check complete blocks, including one-dimensional scalar blocks and genuine multiplicity, in the specified conventions. They do not solve arbitrary existence problems. |
| Drinfeld lineage and unitary-ribbon theorem application | Direct predicates bind the supplied parent/metric/child data. A rejected metric is not a negative existential theorem, and local checks do not supply a released atomic child certificate. |
| Complete scalar refinement sets | `scalar_refinements` takes one completely verified **scalar braided parent**, lifts F/R to blocks once, solves the full character systems and checks Smith/count, raw solutions, classification, parent-stabilizer quotient, child identity and lineage. It returns mathematical data without the old bundle writer/replayer. |
| Matrix child identity, complete matrix child quotient and compatible-metric existence | Retained open obligations, not supplied by scalar completeness or a valid matrix parent. Selected pair witnesses do not replace the full parent-stabilizer problem. |

The current
[scalar controls](../../prototype/jl/scalar_refinements_test.jl) compare all
mathematical values against the original retained Z3 result without rewriting
it, exercise arbitrary gauge/label changes, non-ribbon children, rank-one
empty coordinate tables and complete empty character solution sets, and reject
missing/repeated children and inconsistent lineage. The
[metric controls](../../prototype/jl/unitary_witness_test.jl) include genuine
multiplicity and non-unitary changes of vertex basis. These controls have
their own qualified scopes; the
[boundary qualification](../reports/p1r-release-target-review-2026-09-21.md#one-refinement-representation-boundary--2026-09-27)
records their affected rerun, not a full release gate.

The eight per-predicate scalar adapters are retired; direct callers supply
exact F/R blocks and Gram matrices to the existing matrix entries. No adapter
alias or data migration is needed. The scalar consumer still uses its original
scalar gauge/identity algorithms; this does not extend their domain to matrices.

The old Atlas primary-artifact/single-child/successor adapters and command
drivers are retired (including `57eb58ef3` and `a491286d2`). Their July
[balanced-local](../reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md),
[unitary-child](../reports/compatible-unitarity-content-boundary-audit-2026-07-29.md)
and [transaction-local reuse](../reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md)
reports remain historical evidence, not current commands or a reason to
recreate a component-registry/persistence stack. Same-parent reuse belongs
inside the actual checked operation; it is not a separate serialized proof.

The mathematical requirements above remain: supplied-child validity differs
from all-child completeness; fusion and braided stabilizers differ; balanced
non-ribbon and non-spherical children cannot be discarded; parent unitarity
does not qualify every ribbon child. Product storage/profile release, general
matrix refinement equivalence, compatible-metric existence and the direct
atomic dagger/standard-duality child witness remain open at their declared
scopes. Their priority is not a closure or permission to weaken an advertised
refinement claim.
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
