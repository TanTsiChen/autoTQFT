# Theory and Realization Contracts

**Audience:** theorists, verifier authors and realization contributors
**Status:** draft scientific-contract candidate; not released
**Purpose:** explore typed boundaries from fusion rules through lattice targets

<details>
<summary><strong>Contents</strong></summary>

- [1. Why this boundary is mandatory](#1-why-this-boundary-is-mandatory)
- [2. Strong scientific types](#2-strong-scientific-types)
  - [2.1 Theory presentation envelope](#21-theory-presentation-envelope)
  - [2.2 TQFT presentation](#22-tqft-presentation)
  - [2.3 Construction claims](#23-construction-claims)
  - [2.4 Initial typed-TQFT construction-readiness profile](#24-initial-typed-tqft-construction-readiness-profile)
- [3. Initial categorical input contract](#3-initial-categorical-input-contract)
  - [3.1 Based-ring input and BasedRingProfile@v1](#31-based-ring-input-and-basedringprofilev1)
  - [3.2 Fusion-presentation schema-level requirements](#32-fusion-presentation-schema-level-requirements)
  - [3.3 Atomic predicates for FusionCategoryProfile@v1](#33-atomic-predicates-for-fusioncategoryprofilev1)
  - [3.4 Witness assembly](#34-witness-assembly)
- [4. Branched categorical profiles](#4-branched-categorical-profiles)
  - [4.1 Pivotal, spherical, braided, and ribbon data](#41-pivotal-spherical-braided-and-ribbon-data)
  - [4.2 Unitary presentation versus unitarizability](#42-unitary-presentation-versus-unitarizability)
  - [4.3 Modular and slightly degenerate branches](#43-modular-and-slightly-degenerate-branches)
  - [4.4 Spin-TQFT release restriction](#44-spin-tqft-release-restriction)
- [5. Exact completion and global obstruction contract](#5-exact-completion-and-global-obstruction-contract)
- [6. Typed topological data](#6-typed-topological-data)
  - [6.1 Relevant-data request and coverage](#61-relevant-data-request-and-coverage)
- [7. Lattice realization target](#7-lattice-realization-target)
- [8. Lattice-construction backend contract](#8-lattice-construction-backend-contract)
- [9. Realization proposition vocabulary](#9-realization-proposition-vocabulary)
- [10. Search-selection provenance](#10-search-selection-provenance)
- [11. Non-normative primary anchors](#11-non-normative-primary-anchors)

</details>

*[Normativity regime, 2026-07-24 (docs/DOCUMENTATION.md): the MUST/SHOULD keywords in this draft are DESIGN-INTENT — binding only where a committed validator/hook/gate enforces them; the document becomes an immutable reference only upon versioned release through the rule-evolution gate.]*

Scope: scientific type boundaries, categorical research, construction
claims, exact completion problems, topological data, and lattice-realization
targets. The generic record/profile names below are a candidate shared model,
not the current API or an implementation checklist. Current research uses the
[stage-owned category chain](ARCHITECTURE.md#one-complete-category-through-the-actual-owners)
and [public category input](design/category-proposal-input.md), including complete
matrix N/F and N/F/R with unknown identity. New proposals and methods use those
owners without a second claim, registry, assembly or admission framework. The
scientific distinctions below apply to their actual claims; the roadmap owns
first-release acceptance and separately selected product work.

## 1. Why this boundary is mandatory

Research may begin from fusion rules, structured constructions or complete
supplied/generated data. A based ring, a fusion
category, a modular tensor category, and a TQFT are not interchangeable types.
A deterministic checker can be perfectly correct about a category while a user
interface incorrectly promotes that result to an unspecified TQFT. Strong typing
must prevent that failure.

[ADR 0004](decisions/0004-tqft-boundary-and-realizations.md) fixes the
*affirmative* side of this boundary: what earns the TQFT type (a (2+1)d UMTC plus
its chiral central charge `c` — the unitary-branch terminal object; the classified
deliverable spans unitary and non-unitary, ADR 0011/0013), the object/realization
split, and how each realization route is evidenced and graded.

The conceptual dependency of a target-specific realization claim is:

```text
CategoricalPresentation
  -> exact categorical profile claims
  -> registered construction theorem with checked premises
  -> TQFTPresentation(dimension, tangential structure, anomaly data)
  -> RealizationTargetSpec
  -> lattice proposal and numerical evidence
```

No arrow is implicit. In particular, `FusionCategoryProfile: PROVED` and
`ModularTensorCategoryProfile: PROVED` are categorical statements. They do not
by themselves assert an unqualified `TQFT_CONSISTENT` proposition.

## 2. Strong scientific types

### 2.1 Theory presentation envelope

`TheoryPresentation` is an abstract storage envelope and query union. Every
instance MUST have a concrete `presentation_kind`; generic engines MUST dispatch
on that kind and MUST fail closed on unsupported kinds. An abstract envelope is
not itself eligible for any scientific profile.

The initial concrete kinds are:

- `CategoricalPresentation`: finite categorical data such as a based ring,
  fusion-category presentation, braided/ribbon extension, or center output;
- `TQFTPresentation`: a typed field-theory presentation with spacetime dimension,
  tangential structure, anomaly/invertible information, and a construction or
  independent definition; and
- future versioned kinds for nonsemisimple, higher-categorical, continuum, or
  other presentations.

Presentation identity is not mathematical equivalence. Two artifacts remain
distinct until a typed evidence-bearing relation connects them.

### 2.2 TQFT presentation

Every `TQFTPresentation` MUST state at least:

```text
spacetime_dimension
tangential_structure
orientation_and_time_reversal_conventions
bosonic_or_fermionic_local_sector
framing_or_tangential_dependence
bulk_invertible_response_data
boundary_gravitational_anomaly_data
global_or_tHooft_anomaly_and_symmetry_scope
relative_theory_and_inflow_bulk
invertible_sector_or_stacking_ambiguity
defining_construction_or_axiomatic_spec
source_categorical_or_other_presentations
boundary_and_defect_scope
normalization_and_framing_conventions
```

Unknown fields are explicit registered values, not omitted booleans. A profile
requiring one of these fields cannot pass while it is unknown.

Construction, realizability, obstruction, equivalence, review, and profile
claims are external immutable ledger relations whose subject or output may be
this presentation. They MUST NOT be embedded in the content-identified
presentation: later evidence must not change its identity, and a construction
claim cannot be a prerequisite for serializing the output it names.

### 2.3 Construction claims

A construction is a typed relation, not a cast:

```text
input presentation(s)
+ ConstructionSpec
+ registered theorem/predicate version
+ exact premise claims
-> output presentation
+ exact construction ScientificClaim
```

The construction registry MUST declare input profiles, output type, dimension,
tangential structure, anomaly behavior, equivalence notion, generated data,
and theorem premises. It MUST also state what is *not* preserved.

For example, a center or Turaev--Viro/string-net-style construction from a
fusion category has an output whose bulk braided theory is associated with the
center $`Z(\mathcal C)`$; it MUST NOT silently label the input $`\mathcal C`$ as the
bulk anyon theory. A Reshetikhin--Turaev-style construction consumes a fully
specified profile-qualified modular tensor category, not merely its displayed
$`(\mathcal S,T)`$ matrices, and must record the framing/tangential and anomaly
convention of the actual output.

### 2.4 Initial typed-TQFT construction-readiness profile

The exact construction checker first produces a distinct construction
`ScientificClaim` whose output is the immutable `TQFTPresentation`. It is the
construction proposition, not a profile summary, that proves the registered
relation.

`TypedTQFTConstructionProfile@v1` is then a deterministic exact profile of the
construction result. Its atomic predicates require:

1. a concrete `TQFTPresentation` rather than the abstract envelope;
2. explicit spacetime dimension and tangential structure;
3. registered bosonic/fermionic local-sector, anomaly, framing, and
   invertible-stacking semantics;
4. a versioned registered construction specification with an exact output type;
5. every theorem premise represented by a referenced exact claim with the
   proposition, subject, scope, and outcome required by the construction spec;
6. an external `PROVED` exact construction claim whose output is this exact
   presentation and whose premises match items 1--5; and
7. consistency of output conventions with the source presentation and, only
   when the construction declares particular generated data as outputs, those
   already generated data claims.

Passing this profile establishes only that the already proved construction and
typed presentation satisfy the static versioned profile under the recorded
premises. It is not the source of the construction proof and does not prove
lattice realizability, anomaly cancellation beyond the stated construction, or
uniqueness of the TQFT. Lifecycle and evidence validity of the profile claim and
its dependencies remain separate axes.

A backend-specific `LatticeRealizationAdmissionProfile` is a further
operational policy gate over current eligibility of those claims, target-schema
validity, target-specific data coverage, backend applicability, and required
integrity/privacy controls. It emits an `AcceptanceRecord`; it does not emit a
mathematical or realization `ScientificClaim` merely by passing.

The general `TQFTPresentation` type permits an independent axiomatic definition,
but this initial construction profile does not admit one by analogy. A future
axiomatic lane must register its own validity proposition, exact evidence and
checker, profile, fixtures, and relation to construction-based presentations
before such an object can enter lattice admission.

## 3. Initial categorical input contract

The proposed `FusionCategoryPresentationSpec@v1` below describes a shared
scientific vocabulary, not the implemented `spec@v3` schema. Current complete
scalar and multiplicity-indexed inputs cross the same exact verification owner;
see the [matrix contract](design/multiplicity.md). Schema validity and
mathematical validity remain separate. Every implemented profile states its
domain and cannot claim broader coverage by borrowing a draft profile name.
Preserve multiplicity, non-self-duality, bases, coefficient embeddings and any
supplied metrics at their actual checked scope; unsupported features are not
erased. Current exact-value and coefficient-tower interfaces do not require a
new primitive-element presentation or a generic assembly record merely to fit
the candidate serialization below.

### 3.1 Based-ring input and `BasedRingProfile@v1`

Fusion-rule search begins from a concrete
`CategoricalPresentation(presentation_kind=BASED_RING)` satisfying
`BasedRingPresentationSpec@v1`. Its canonical payload contains:

```text
finite ordered basis_labels
distinguished simple unit_label
nonnegative integer coefficients N[a,b,c]
dual_label involution
schema and convention versions
```

`BasedRingProfile@v1` checks, exactly:

1. finiteness, unique ordered labels, nonnegative integral coefficients, and
   index closure;
2. left and right unit equations
   $`N_{\mathbf1 a}^{b}=N_{a\mathbf1}^{b}=\delta_{ab}`$;
3. associativity
   $`\sum_eN_{ab}^{e}N_{ec}^{d}=\sum_eN_{bc}^{e}N_{ae}^{d}`$;
4. $`\mathbf1^*=\mathbf1`$, $`(a^*)^*=a`$, and the simple-unit pairing
   $`N_{ab}^{\mathbf1}=\delta_{b,a^*}`$;
5. compatibility of the dual anti-involution with multiplication; and
6. the registered Frobenius-reciprocity identities, including
   $`N_{ab}^{c}=N_{a^*c}^{b}=N_{cb^*}^{a}`$ under the declared convention.

Predicate 6 is a **consequence** of associativity (3) and the unit/duality
pairing (4) under the standard fusion-ring axiomatization, not independent
axiomatic content. It is retained as a defensive cross-check on the input, and
the profile declares it as derived rather than implying the based ring has extra
axiomatic freedom — consistent with the §3.3 requirement to separate facts
guaranteed by construction from independently checked ones.

Commutativity is not required: a fusion category need not have a commutative
Grothendieck ring. A later braided profile checks the corresponding
commutativity consequence. The simple basis element $`\mathbf1`$ is required, so
multi-fusion rings whose tensor unit decomposes do not pass this profile; they
need a separately named successor contract.

A `FUSION_CATEGORY` presentation references an immutable based-ring
presentation and must use exactly its labels, ordering, unit, duals, and fusion
multiplicities. A deterministic projection from a legacy embedded form creates
that separate artifact and a provenance relation; it does not silently change
the full presentation. `BasedRingProfile: PROVED` states only that the finite
based ring axioms hold. It neither proves categorifiability nor supplies an
associator. Categorifiability, bounded search coverage, and global obstruction
remain separate quantified claims.

### 3.2 Fusion-presentation schema-level requirements

The presentation schema MUST represent explicitly:

- an immutable `BASED_RING` presentation reference whose labels, ordering,
  tensor unit, dual map, and fusion coefficients govern the full presentation;
- ambient scalar field and effective exact field of definition as separate
  fields, with chosen embedding and exact conjugation;
- finite-dimensional fusion spaces with dimensions exactly
  $`N_{ab}^{c}`$ from that based-ring artifact;
- bases and deterministic index ordering for every fusion space;
- a dual-object map and all evaluation/coevaluation conventions;
- associator and unitor blocks with their exact domains and codomains;
- optional pivotal, spherical, dagger/Hermitian, braiding, twist, and grading
  data as separately typed extensions; and
- declared gauge, orientation, and normalization conventions.

Malformed shapes, absent required blocks, ambiguous bases, or unsupported exact
number domains are input failures. They are not mathematical refutations.

The v1 payload is not an arbitrary generators-and-relations description with
unspecified Hom spaces. It binds a registered split semisimple skeletal
reconstruction contract:

```text
Hom(a,b) = 0 for distinct listed simples
End(a) = K for each listed simple before declared scalar extension
general objects = finite formal direct sums of listed simples
morphisms = compatible block matrices over K
identity and composition = canonical identity and matrix composition
tensor product on simples = declared fusion spaces and ordered bases
tensor product on objects/morphisms = bilinear extension
associator, unitors, duality maps = supplied typed structure maps
```

The presentation records the reconstruction-contract ID and every premise
needed for scalar extension to the claimed split semisimple
$`\mathbb C`$-linear target. Additive and idempotent completion are interpreted
through a registered theorem for this skeleton: under its checked split and
absolute-simplicity premises, finite direct sums and splitting idempotents do
not create undeclared simple isomorphism classes. A verifier either checks those
premises and a theorem-application certificate or returns `UNSUPPORTED`; it
MUST NOT infer them from absent general Hom/composition data.

### 3.3 Atomic predicates for `FusionCategoryProfile@v1`

The v1 scientific target is a split, finite semisimple, rigid,
$`\mathbb C`$-linear category with absolutely simple tensor unit and a complete
finite list of absolutely simple objects. Computation uses a declared algebraic
number field $K$ of definition in characteristic zero with a chosen embedding
$`K\hookrightarrow\mathbb C`$. Here $K$ is the **effective field of definition**
for the reconstructed skeleton: every associator, unitor, duality, pivotal,
metric, braiding, twist, and other exact structure-map entry present in the
artifact lies in $K$. Source components may arrive over smaller fields, but
assembly must construct a registered compatible finite compositum, call that
effective field $K$, and coerce every entry and embedding into it before
canonical identity or checking. A tensor entry may not remain in an undeclared
extension $`L\ne K`$. The claimed category is obtained by the declared scalar
extension $`K\hookrightarrow\mathbb C`$; the schema MUST NOT confuse the
$K$-linear form with its $`\mathbb C`$-linear target.

The effective-field construction is a checked obligation, not an implicit step.
A compositum of abstract number fields is not canonical — the same
$`\mathbb Q(\sqrt2)`$ can embed as $`+\sqrt2`$ or its conjugate $`-\sqrt2`$ — so
assembly MUST make embeddings explicit and coercion re-checkable:

1. every source component declares the field of definition of each exact entry
   together with an **isolating region** in $`\mathbb C`$ that pins the chosen
   embedding of that field's generators, so numerically distinct Galois
   conjugates are never silently identified;
2. the effective field $K$ is the subfield of
   $`\overline{\mathbb Q}\subset\mathbb C`$ generated by all embedded source
   generators, presented by a primitive element with its minimal polynomial and
   an isolating region selecting the induced embedding $`K\hookrightarrow\mathbb C`$;
3. every source entry is coerced to an exact element of $K$ (a polynomial in the
   primitive element) and every source embedding factors through $K$'s;
4. primitive-element and compositum computation is auxiliary search; the profile
   independently **re-checks** that each declared entry lies in $K$, that coercion
   agrees with the pinned embeddings to certified exact precision, and that no
   entry needs an extension $`L\ne K`$, returning `UNSUPPORTED` rather than guessing
   when a pinned embedding is missing or ambiguous.

Embedding data are part of the canonical presentation: two artifacts differing
only by an unpinned embedding choice are not the same presentation, and a
Galois-conjugate embedding is a separate presentation related by a typed Galois
relation, not a silent identification.

Within `FusionCategoryProfile@v1`, the completion convention is fixed by that
registered skeletal reconstruction and theorem application: the supplied
skeleton generates finite direct sums followed by the declared
idempotent/Karoubi completion, and the listed simples must remain complete and
absolutely simple after scalar extension. Exact predicates verify or
certificate-check the reconstruction premises, endomorphism/scalar-extension
conditions, stability of fusion multiplicities, and the completion theorem's
applicability. Other ambient fields, positive characteristic,
nonsplit forms, or relative scalar-extension questions require new profiles;
future successor profiles are not constrained to reuse the v1 convention.

The released profile MUST include, at minimum, exact predicates for:

1. an immutable referenced based-ring presentation with
   `BasedRingProfile@v1: PROVED`, plus exact agreement of its labels, order,
   unit, duals, and multiplicities with every categorical structure map;
2. all additional registered reconstruction and scalar-extension premises not
   already established by the based-ring profile;
3. dimension agreement of every associator block;
4. exact invertibility of associators and unitors;
5. triangle and pentagon coherence;
6. dual involution and the declared $`N_{ab}^{\mathbf 1}`$ pairing;
7. evaluation/coevaluation type correctness and zig-zag identities; and
8. the registered skeletal reconstruction, additive/Karoubi completion theorem,
   absolute-simplicity, and scalar-extension premises above.

The profile MUST state which facts are guaranteed by canonical construction and
which are independently checked. Checking pentagon while omitting invertibility
is not sufficient. A multi-fusion category, non-simple unit, nonsemisimple
category, or infinite-simple-object theory requires a different profile and
MUST NOT pass this profile by permissive parsing.

### 3.4 Witness assembly

A `WitnessCandidate` is not a completed presentation. A deterministic assembly
step consumes:

```text
partial CategoricalPresentation
+ WitnessCandidate
+ PresentationAssemblySpec
-> new immutable CategoricalPresentation
+ provenance/derived-from relation
+ ExecutionRunRecord
```

`PresentationAssemblySpec` binds every witness component to a typed missing
slot, reconciles exact fields and embeddings, fixes basis/index conventions,
and defines canonical serialization. Assembly establishes faithful
transcription only; the completed presentation MUST pass all applicable generic
profile predicates independently of the synthesis method. The partial artifact
and rejected witness remain queryable.

## 4. Branched categorical profiles

The canonical prerequisite DAG is summarized in `CORE_MODEL.md`; the following
contracts control its interpretation.

### 4.1 Pivotal, spherical, braided, and ribbon data

- Pivotal and spherical structures are separate exact propositions.
- Braiding requires typed natural isomorphisms and exact hexagon checks.
- Every admissible braiding block $`R^{ab}_c`$ MUST be exactly invertible. For
  multiplicity one this means a nonzero scalar; for higher multiplicity it
  means a nonsingular matrix, whose entries may be zero. Check the full block,
  not entrywise nonvanishing. Invertibility and both hexagons are distinct
  obligations. This is the coordinate form of the isomorphism requirement in
  [EGNO, Definition 8.1.1](https://math.mit.edu/~etingof/egnobookfinal.pdf);
  the [matrix contract](design/multiplicity.md#1-what-lifts-mathematically)
  fixes the repository's ordered bases and joint F/R gauge convention.
- Ribbon structure requires a compatible twist, braiding, and duality.
- A registered ribbon theorem may derive a canonical pivotal/spherical
  structure, but that inference MUST emit explicit dependent claims; it is not
  obtained from a display label.
- Modular non-degeneracy (an invertible/non-degenerate $S$ matrix, equivalently
  the trivial-Müger-center predicate) is a separate predicate on a
  braided/ribbon presentation, distinct from each braiding block's
  invertibility above.

### 4.2 Unitary presentation versus unitarizability

The following propositions MUST remain distinct:

```text
SUPPLIED_DAGGER_STRUCTURE_VALID
SUPPLIED_HERMITIAN_FUSION_SPACE_METRICS_POSITIVE
SUPPLIED_ASSOCIATOR_AND_BRAIDING_UNITARY_IN_DECLARED_METRICS
CANDIDATE_UNITARY_STRUCTURE_SATISFIES_COMPATIBILITY
```

All four IDs denote unquantified predicates. For a supplied structure they are
`GROUND` claims. Unitarizability instead uses a `CompletionProblemSpec` whose
variables and exact domains describe candidate dagger and Hermitian data, the
last predicate above, and `quantifier_spec=EXISTS`; the proposition name itself
does not encode existence. That claim requires its own witness, checked theorem,
or scoped obstruction and does not follow merely because displayed $F$
matrices happen to be unitary in one basis. Under a general exact change of
fusion-space basis, Hermitian Gram matrices MUST transform together with $F$
and $R$. A metamorphic test may demand raw matrix unitarity only for gauge
transformations preserving the declared orthonormal metrics.

### 4.3 Modular and slightly degenerate branches

The initial vocabulary distinguishes:

- `ModularTensorCategoryProfile`: a ribbon fusion-category profile plus exact
  nondegeneracy, equivalently the registered trivial-Müger-center predicate;
- `UnitaryModularTensorCategoryProfile`: modular predicates plus a compatible
  proved unitary structure;
- `SlightlyDegenerateRibbonFusionCategoryProfile`: a ribbon fusion category
  whose Müger center is exactly equivalent to $`\mathrm{sVec}`$, without silently
  assuming unitarity; and
- `UnitarySuperModularCategoryProfile`: the slightly degenerate profile plus a
  compatible unitary structure and an explicitly identified transparent simple
  fermion, including its order, twist, braiding, and local-sector role.

For either combined unitary profile, compatibility is a required atomic
contract, not merely simultaneous membership in two parent profiles. The
structures bind the same exact presentation, field and embedding, fusion-space
bases, dagger, and Hermitian Gram metrics. Associator, unitors, braiding,
duality, twist, and ribbon maps satisfy the registered dagger/metric
compatibility and exact unitarity equations. A theorem that derives unitary
braiding or a canonical ribbon structure may replace direct equations only via
a theorem-application certificate whose applicability premises are checked.

Pseudo-unitarity is a classification predicate (ADR 0011), distinct
from and weaker than the full unitarizability of §4.2. The following implemented
classification route has the scalar parent scope recorded by the
[refinement owner](design/categorical-refinement-profiles.md#retained-claim-scoped-implementation-snapshot);
it does not qualify automatic matrix classification or a physical interpretation
of every complete matrix category. For a simple object
$a$, let

```math
 |a|^2 =
 \frac{1}{
   \mathrm{bubble}(a)\,\mathrm{bubble}(a^*)},
 \qquad
 \dim(\mathcal C)=\sum_a |a|^2 .
```

The reciprocal product, not either individual bubble, is invariant under the
full nonzero vertex-basis gauge group. The implemented exact predicate is the
intrinsic global equality

```math
 \dim(\mathcal C)=\operatorname{FPdim}(\mathcal C)
 =\sum_a \operatorname{FPdim}(a)^2 .
```

It is not a per-object absolute-value comparison. When this equality holds,
the pseudo-unitary fusion category has the canonical spherical structure with
positive dimensions $`\operatorname{FPdim}(a)`$; on the braided branch the
checker may therefore derive the canonical twist and modular data. A
nondegenerate result is tagged `MTC_pseudounitary`, with the separate field
`unitarizability=UNRESOLVED` unless a compatible unitary-structure certificate
is supplied. This follows the pseudo-unitary/canonical-spherical theorem of
[Etingof–Nikshych–Ostrik](https://arxiv.org/abs/math/0203060).

When the equality fails, non-pseudo-unitarity disproves unitarizability, but
the `(N,F,R)` contract alone contains no pivotal, spherical, or ribbon
witness. The current checker therefore certifies only the braided rung and
the exact Müger-center type
(`nondegenerate_braided_nonunitary`,
`degenerate_braided_nonunitary`, or `symmetric_nonunitary`). It MUST NOT emit
`MTC_nonunitary` or derive gauge-dependent $S,T$ data until an explicit
pivotal/spherical/ribbon contract and checker are supplied. Historical
`MTC_nonunitary` labels require re-verification under that future contract.

The gauge-invariant condition
$`|R^{ab}_cR^{ba}_c|=1`$ is only a necessary diagnostic for a compatible unitary
braiding; it is neither pseudo-unitarity nor a proof of unitarizability and is
not part of the implemented flag. Full unitarizability remains the `EXISTS`
`CompletionProblemSpec` of §4.2. Even when it exists, uniqueness does not prove
existence; see [Reutter](https://arxiv.org/abs/1906.09710). The
`UnitaryModularTensorCategoryProfile` is therefore strictly above
`MTC_pseudounitary` and requires a compatible proved unitary structure.

The ambiguous bare label `SuperModularCategoryProfile` is not released in v1.

### 4.4 Spin-TQFT release restriction

Super-modular line data are not by themselves a complete generic spin-TQFT
presentation. Until concrete schemas and predicates exist for the chosen
modular extension or shadow construction, spin tangential data, anomaly, and
invertible spin sector, v1 registers no spin-TQFT profile ID and therefore can
derive no corresponding `PROFILE_PROVED(profile_id, profile_version)` label. It
may publish the narrower categorical claims and an unresolved construction task.

## 5. Exact completion and global obstruction contract

Any existential categorification, braiding, unitarization, or completion search
that may support a global negative claim MUST bind a `CompletionProblemSpec`:

```text
variables_and_exact_domains
coefficient_field
algebraic_closure_real_or_chosen_complex_embedding_scope
equations
inequations_and_ideal_saturation
invertibility_and_nonzero_constraints
conjugation_and_positivity_constraints
gauge_fixing_and_proof_of_orbit_coverage
ansatz_and_exhaustiveness_scope
variable_bounds_and_domain_restrictions
allowed_equivalence
certificate_system_and_checker_version
```

A Gröbner, Nullstellensatz, Positivstellensatz, exhaustive-enumeration, or other
UNSAT certificate proves only the registered problem over its declared domain.
No solution in one gauge-fixed ansatz becomes "no categorification" unless the
coverage proof is itself checked. Timeout, resource exhaustion, and failure to
reconstruct an exact witness produce no global refutation.

A checkable orbit-coverage proof MUST discharge the following obligations; the
`gauge_fixing_and_proof_of_orbit_coverage` field records them and an admitted
checker re-derives them rather than trusting the solver:

1. **Explicit gauge action.** Declare the gauge group acting on the unknowns —
   for multiplicity-free $F$-symbols the nonzero vertex rescalings $`u^{ab}_{c}`$ with
   $`[F^{abc}_d]_{ef}\mapsto \dfrac{u^{ab}_{e}\,u^{ec}_{d}}{u^{bc}_{f}\,u^{af}_{d}}\,[F^{abc}_d]_{ef}`$ —
   modulo the subgroup acting trivially, together with any further declared
   equivalence (fusion-ring relabeling automorphisms, Galois, mirror) and whether
   each is quotiented. With genuine multiplicity, the full vertex-basis group
   is $`\prod_{a,b,c:N_{ab}^c>0}GL(N_{ab}^c)`$; scalar rescaling covers only a
   subgroup. Use the [matrix gauge convention](design/multiplicity.md#1-what-lifts-mathematically)
   and prove coverage for the actual declared group. A scalar gauge-fixing
   argument cannot establish a general matrix quotient or obstruction.
2. **Gauge fixing with its nonvanishing hypotheses.** State which unknowns are
   fixed to which values and the exact nonvanishing conditions that make the
   fixing admissible.
3. **Exhaustive case split over the excluded loci.** Every vanishing or
   degenerate locus that step 2 excludes — a fixed entry that could instead be
   zero, a nontrivial stabiliser, a non-generic branch — is a declared
   sub-problem with its own spec. The branches MUST provably cover the entire
   solution variety over the declared field or algebraic-closure scope.
4. **Per-branch and coverage certificates.** Each branch carries its own UNSAT
   certificate; a separate **coverage certificate** proves the case split is
   exhaustive. The global negative conclusion is admitted only when every branch
   is refuted and the coverage certificate checks.
5. **Declared scope of nonexistence.** The claim states the coefficient field or
   algebraic closure over which nonexistence holds. A no-go over one number field
   is weaker than one over $`\overline{\mathbb Q}`$; neither is promoted to the
   other.

A missing coverage certificate, an unquantified gauge action, or an incomplete
case split reduces the result to nonexistence within the covered ansatz only —
a refutation scoped to that restricted domain, never `no categorification`.

`CompletionProblemSpec` declares variables, domains, bounds, constraints, and
coverage but contains no logical claim quantifier. The referencing
`ScientificClaim.quantifier_spec` alone binds `GROUND`, `EXISTS`, or `FOR_ALL`
over those declared variables. The proposition ID denotes the unquantified
satisfaction predicate. For example, `DISPROVED` with `EXISTS` means that no
declared completion satisfies it; the same outcome with `GROUND` refutes only
one supplied completion.

## 6. Typed topological data

`TopologicalData` is a registry family, not an unqualified bag of numbers. Every
datum type MUST declare:

- prerequisite profiles and construction claims;
- source presentation, exact engine, and dependency claims;
- exact value domain and chosen embedding;
- normalization, basis, orientation, framing, and ordering conventions;
- ambiguity or equivalence group;
- transformation law under gauge, relabeling, mirror, and stacking; and
- which numerical estimators and realization propositions may consume it.

The registry MUST distinguish at least object Frobenius--Perron dimensions;
left and right pivotal dimensions with their trace, dual, and orientation
conventions; spherical object dimensions after the equality of the two traces
is proved; spherical global dimension $`\operatorname{Dim}(\mathcal C)`$; and,
under the registered unitary convention, unitary object quantum dimensions and
the positive total quantum dimension
$`\mathcal D=\sqrt{\operatorname{Dim}(\mathcal C)}`$. A generic pivotal profile
MUST NOT publish one unqualified `categorical_dimension` field. The registry
MUST likewise distinguish an unnormalized categorical $S$ matrix from
normalized modular $`\mathcal S`$, topological twists from a framing-dependent
modular $T$, and multiplicative central-charge phase from a chosen real lift of
chiral central charge.

Orientation reversal and stacking with invertible phases are typed relations,
not default nuisance freedoms. For example, a central-charge phase modulo its
period is not silently promoted to a unique real-valued lift.

Each datum's declared transformation law MUST match the registered behaviour
below. Relabeling always permutes indices with the object permutation and is
omitted from the table. Orientation reversal/mirror is **rev**, Deligne product
**⊠**, and $`\sigma`$ a Galois automorphism of the field of definition. Galois
transport must also account for the output datum's normalization:

| Datum | gauge | rev (mirror) | ⊠ (stacking) | Galois $`\sigma`$ |
|---|---|---|---|---|
| Frobenius–Perron dim $`d_i`$ | invariant | invariant | $`d_i\,d_j`$ | unchanged for the same labelled fusion rules |
| quantum/pivotal dim | invariant | invariant (spherical) | product | $`\sigma(\cdot)`$ |
| $S$ / modular $`\mathcal S`$ | invariant | complex conjugate $`\overline{\mathcal S}`$ | Kronecker $`\mathcal S\otimes\mathcal S`$ | transport categorical entries; account for the chosen normalization of $`\mathcal S`$ |
| twist $`\theta_i`$ / modular $T$ | invariant | $`\theta_i\mapsto\theta_i^{-1}`$ | product | $`\sigma(\theta_i)`$ for the transported ribbon structure; account separately for the framing normalization of $T$ |
| central-charge phase $`e^{2\pi i c/8}`$ | invariant | $`c\mapsto -c`$ | $`c\mapsto c_1+c_2`$ | recompute the Gauss sum divided by the chosen positive global-dimension square root |

FP dimensions are the distinguished positive fusion-ring values, not arbitrary
algebraic conjugates. Galois conjugation of defining categorical data leaves
the integer fusion matrices unchanged. See
[EGNO, Definition 3.3.3 and Proposition 3.3.6](https://math.mit.edu/~etingof/egnobookfinal.pdf),
printed page 53, and the
[local counterexample in the scientific audit](reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md#fp-dimensions-under-galois-conjugation).
`scientific-ref:EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3`
Transporting other algebraic data does not itself establish a positive or
unitary output profile; recheck the prerequisites of every published datum.

The exact structural data $F,R$ are gauge-**covariant** by the vertex law in §5;
the invariants above are gauge-**invariant**, which is why a datum records a
gauge-invariant value while its source presentation does not. A registered
signed-permutation description of the Galois action on normalized $S$ must
specify its convention; it is not a universal relabeling rule for $S$, $T$,
and a scalar central charge together. See
[EGNO, proof of Theorem 8.14.7 and Equations (8.57), (8.60)](https://math.mit.edu/~etingof/egnobookfinal.pdf),
printed pages 228--230.
`scientific-ref:EGNO_modular_Galois_normalization@tensor_categories_2015_sections_8_14_8_15`
A datum whose declared law is contradicted by a metamorphic
gauge, relabeling, mirror, or Galois transform of its source is rejected. Under
rev the negation $`c\mapsto -c`$ applies to the chosen real lift when one is
supplied, not merely to the phase modulo its period.

Data publication has three dependency layers:

1. **Categorical data** depend only on a `CategoricalPresentation` and the
   exact categorical profiles and conventions required by the datum type.
2. **Construction- or TQFT-qualified data** depend on the output
   `TQFTPresentation`, its external exact construction claim, and any additional
   dimension, framing, tangential, anomaly, or invertible-sector conventions.
   They are derived after the construction claim unless they were explicit
   checked outputs of that construction.
3. **Target-specific data coverage** is a `TopologicalDataRequest` and manifest
   over one `RealizationTargetSpec`. It selects the categorical and
   TQFT-qualified data needed to discriminate the target from its frozen
   competitors.

A categorical manifest cannot be reused as though it were target-specific
TQFT coverage. The dependency layer and intended consumers are part of every
datum and request identity.

### 6.1 Relevant-data request and coverage

“All relevant topological data” is meaningful only relative to a versioned
request. A `TopologicalDataRequest` instantiates a profile/target policy and
lists required and optional datum type IDs, source presentation, conventions,
bounds for finite families, and intended consumers. A `TopologicalDataManifest`
binds a ledger cutoff and a versioned attempt/value-resolution policy, then maps
every requested item through one tagged entry, never a mixed bare status:

```text
VALUE(data_digest, structured_value_claim_ref)
INAPPLICABLE(applicability_assessment_ref)
REQUEST_NOT_RUN                         # no ExecutionRunRecord exists
RUN_NO_VALUE(selected_run_ref, final_run_status,
             optional_exact_unresolved_claim_ref, relevant_attempt_refs[])
```

`REQUEST_NOT_RUN` is a requested-check view state; `RUN_NO_VALUE` must reference
an actual run and use its canonical final status. A `COMPLETED` selected run in
that tag requires a method-scoped exact `UNRESOLVED` claim; operational statuses
such as `UNSUPPORTED` or `RESOURCE_LIMIT` carry no exact outcome.
`INAPPLICABLE` is a separate assessment. The resolution policy deterministically
selects an admitted eligible `VALUE` first, otherwise a controlling
`INAPPLICABLE` assessment, otherwise the declared selected attempt, and only
then `REQUEST_NOT_RUN`; it records all relevant attempts so a later failed run
cannot hide an earlier value. None is a mathematical refutation.

`OPEN_FRONTIER` is not a fifth entry tag. It is a derived query state for an
applicable item whose manifest has no eligible `VALUE`, computed from the entry,
claims, validity, availability, and policy at the requested cutoff.

Two coverage propositions remain distinct: `REQUEST_ACCOUNTED_FOR` means every
item has an explicit entry, while `ALL_REQUIRED_DATA_AVAILABLE` means every
required item has an admitted, evidence-valid and evidence-available
structured-value claim in the declared consumer context. Missing
or unsupported data do not become mathematical refutations. The manifest,
request, and optional `CoverageCertificate` make the coverage assertion
replayable.

Both are `GROUND` predicates over one content-addressed request/manifest pair.
Their “every item” semantics is a checked deterministic finite fold over that
fixed member list, not a claim-level `FOR_ALL` over an open domain.

## 7. Lattice realization target

The [realization design](design/realization-protocol.md) owns the confirmed
scientific requirements and open protocol choices. This section defines the
target and backend semantics to preserve when reviewing concrete interfaces;
it does not freeze their serialization or qualify an implementation.

The lattice realization is the **primary realization target** and drives this
contract's initial backend profile. The broader
[scientific scope](SCIENTIFIC_METHODS.md#from-category-to-realization) retains
coupled-wire models, continuum many-body models, and action presentations.
A topological action presents a TQFT; a continuum many-body Hamiltonian may
instead be a distinct physical system whose IR is to be tested. This lattice
profile does not require every complementary output to have lattice site
data or to pass through the current numerical backend.

A target-conditioned realization study MUST bind its `RealizationTargetSpec`
to one `TQFTPresentation` and state the following scientific information.
A numerical backend may independently solve a fully specified Hamiltonian
without a target; such a run supplies observations, not a target-realization
claim. Before using those observations for a target comparison, bind the
target, selection history, and analysis scope explicitly.

```text
spatial_and_spacetime_dimension
microscopic_class
  # bosonic/fermionic; Hermitian/non-Hermitian; equilibrium/Floquet/open, etc.
local_transparent_sector_and_spin_structure
orientation_chirality_and_time_reversal_scope
typed_anomaly_components_and_strict_dimensional_realizability
allowed_stacking_or_invertible_phase_quotient
allowed_mirror_or_orientation_reversal_equivalence
required_locality_and_interaction_range
required_gap_and_stable_parameter_region_semantics
  # a point is permitted; stability over a region is a separate claim
allowed_symmetry_enrichment_or_symmetry_breaking
target_topological_data_and_discriminating_observables
competing_hypothesis_snapshot
backend_applicability_constraints
```

`competing_hypothesis_snapshot` resolves to an immutable
`HypothesisSetSnapshot`, not a mutable list embedded in a report. Target,
hypothesis, equivalence, and required-observable changes create successor
specifications and do not reinterpret earlier evidence.

Exploratory Hamiltonian sketches MAY precede this contract when used to learn
the appropriate representation or physical target. They remain design or
proposal artifacts. A strong mechanism argument or an already established
stable region is not a prerequisite for proposing a model; both have their
own claims and evidence requirements.

The defaults are conservative: orientation reversal is a competing target, not
an equivalence, and stacking with an invertible phase is not quotiented. Framing
dependence or nonzero bulk chiral central charge alone is not labeled an
obstruction to a strictly two-dimensional local Hamiltonian. Same-dimensional
inapplicability requires a registered obstruction or a typed relative/global
anomaly whose semantics demand inflow for the selected symmetry and microscopic
class. Boundary gravitational anomaly, bulk invertible response, and
on-site-symmetry/'t Hooft anomaly MUST NOT share one generic flag.

A nonunitary categorical profile MUST NOT be sent to an ordinary Hermitian,
gapped equilibrium backend unless a registered construction explains that
mapping. Inapplicability is recorded as `INAPPLICABLE`, not as search failure.

Before a target enters a backend, a versioned
`LatticeRealizationAdmissionProfile` MUST combine current eligibility of its
`TypedTQFTConstructionProfile` claim and dependencies, target-schema validity,
the declared `TopologicalDataRequest`/manifest coverage policy, that backend's
applicability predicates, and required integrity/privacy gates. It emits an
immutable `AcceptanceRecord` for the attempt. It may admit a deliberately
partial data request for exploratory work, but the missing discriminators
remain visible and no later scientific claim scope can be strengthened from
that admission.

## 8. Lattice-construction backend contract

Every category-conditioned proposal backend MUST declare a versioned
`LatticeBackendContract` with the following semantics. Its concrete schema and
implementation boundary are confirmed during development:

```text
required_input_profiles
accepted_RealizationTargetSpec_domain
microscopic_model_class
construction_relation_and_actual_output_TQFT
typed_anomaly_chirality_and_commuting_projector_limitations
exact_guarantees
claims_requiring_numerical_evidence
applicability_and_refusal_predicates
```

For each proposal, the backend records the contract version and an exact output
mapping. A backend that takes $`\mathcal C`$ and constructs a phase with bulk
$`Z(\mathcal C)`$ MUST expose that transformation; it cannot claim to realize
$`\mathcal C`$ as though the input and output were the same scientific type.

A backend emits `HamiltonianProposal` artifacts, not an authoritative model by
fiat. Promotion to a canonical model uses a versioned
`HamiltonianAssemblySpec` that records field mapping, units, coefficients,
signs, operator and site ordering, geometry, boundary conditions, constraints,
automatic transformations, and human judgments. Machine validation establishes
the final specification's declared semantics; fidelity to an unstated human
intention remains a separately reviewable claim.

For each finite computation, a `HamiltonianInstantiationSpec` binds the
parameterized `HamiltonianSpec` to size, lattice instance, topology, boundary,
sector, parameter point, site ordering, and constraint projection. A
`CompilationSpec` binds that instance to a compiler release and expected output
representation. An `ImplementationConformanceSpec` separately identifies the
independent oracle, comparison method, exact or numerical scope, properties,
tolerances, and required mutation coverage. Compiler identity never substitutes
for conformance-checker identity.

Before confirmatory numerical use, a `NumericalCampaignSpec` and
`ReproducibilityPolicy` bind the discovery/validation/held-out partitions, run
grid, stopping rule, required observables, analysis family, admissible
missingness, replicate policy, and reproducibility semantics. Solver-specific
`ConvergenceAssessment` artifacts report residual, variance, truncation,
sampling, sector completeness, and metastability diagnostics as applicable.
These implementation and numerical contracts are versioned scientific inputs,
not free-form run metadata.

The [agent boundaries](design/realization-protocol.md#agent-roles-and-information-boundaries)
assign numerical planning and initial analysis to target-blind contexts.
Their inputs contain the physical problem and numerical/analysis policy, not
the intended category, its predicted observables, proposer rationale or a
reference resolving to that context. Lattice proposal emits the model; a
numerical agent constructs the campaign under the declared policy. Freeze raw
results, achieved quality and initial analysis before a separate comparison
agent joins target data. A deterministic router checks handoffs and preserves
the restricted correspondence; no cross-stage scientific main agent is needed.

Exploratory calculations may inform their design, with the resulting data
exposure and selection history retained. A concrete ED profile must establish
its own numerical-quality and inference requirements; an unrelated DMRG or
global catalogue gate is not an implicit dependency. Any exact target or
construction prerequisites required by the selected claim still apply.

## 9. Realization proposition vocabulary

A generic `realizes` boolean is forbidden. Initial registered proposition
families MUST distinguish:

1. finite-control compatibility of named observable estimates;
2. numerical evidence for a nonzero thermodynamic gap;
3. numerical evidence for intrinsic topological order;
4. discrimination of a specified TQFT within a frozen hypothesis set;
5. evidence for a stable parameter region under declared perturbations;
6. numerical counterevidence within a declared scope; and
7. an exact lattice-construction theorem, which belongs to the exact evidence
   path rather than the numerical assessment path.

An assessment may support several of these claims independently. Partial
fingerprint agreement MUST NOT be rendered as the stronger proposition.

Unknown or untested alternatives remain visible. A comparison against a
frozen finite hypothesis set does not establish that the set covers every
possible phase. A failed target comparison may remain unidentified, and a
failed mechanism does not by itself exclude the model's realization.

## 10. Search-selection provenance

When target TQFTs, competing-hypothesis snapshots, Hamiltonians, parameters,
observables, geometries, stopping rules, analysis choices, or evidence and
aggregation policies are adapted using numerical feedback, the system MUST
preserve the entire proposal/query and policy history, optimization objective,
data exposures, number of attempted choices, selection and stopping rules, and
held-out portions. Merely freezing the final snapshot does not make it
preregistered. Evidence MUST be labeled post-selection exploratory unless
selective inference or independent held-out data accounts for every adaptive
choice under a versioned confirmatory policy.

The preferred candidate's finite-size fit is not calibrated evidence unless the
selection process is included in the inference or independent validation data
are used. Discarded candidates remain in the proposal archive.

## 11. Non-normative primary anchors

These papers motivate several guardrails but are not substitutes for registered
construction theorems or project certificates:

- V. Turaev and A. Virelizier, [On two approaches to 3-dimensional
  TQFTs](https://arxiv.org/abs/1006.3501), for the relation between a spherical
  fusion-category state sum and the Reshetikhin--Turaev invariant of its center;
- M. Levin and X.-G. Wen, [String-net condensation: A physical mechanism for
  topological phases](https://arxiv.org/abs/cond-mat/0404617), for exactly
  soluble local bosonic string-net Hamiltonians and their physical scope; and
- P. Bruillard et al., [Fermionic Modular Categories and the 16-fold
  Way](https://arxiv.org/abs/1603.09294), for the distinction among
  super-modular data, modular extensions, and fermionic/spin constructions.

When these or later results are used by an authoritative construction profile,
the exact theorem statement, assumptions, version, and machine-checkable premise
mapping become registered project artifacts.
