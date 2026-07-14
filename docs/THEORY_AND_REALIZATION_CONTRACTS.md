# Theory and Realization Contracts

Status: normative design specification  
Scope: scientific type boundaries, the initial categorical lane, construction
claims, exact completion problems, topological data, and lattice-realization
targets

## 1. Why this boundary is mandatory

The project begins many searches from fusion rules, but a based ring, a fusion
category, a modular tensor category, and a TQFT are not interchangeable types.
A deterministic checker can be perfectly correct about a category while a user
interface incorrectly promotes that result to an unspecified TQFT. Strong typing
must prevent that failure.

The initial scientific path is therefore:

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
proved_realizability_or_obstruction_claims
invertible_sector_or_stacking_ambiguity
defining_construction_or_axiomatic_spec
source_categorical_or_other_presentations
construction_claim_refs
boundary_and_defect_scope
normalization_and_framing_conventions
```

Unknown fields are explicit registered values, not omitted booleans. A profile
requiring one of these fields cannot pass while it is unknown.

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
center $Z(\mathcal C)$; it MUST NOT silently label the input $\mathcal C$ as the
bulk anyon theory. A Reshetikhin--Turaev-style construction from modular data
must record the framing/tangential and anomaly convention of the actual output.

### 2.4 Initial typed-TQFT acceptance profile

`TypedTQFTConstructionProfile@v1` closes the deterministic gate between a
construction output and a lattice target. Its atomic predicates require:

1. a concrete `TQFTPresentation` rather than the abstract envelope;
2. explicit spacetime dimension and tangential structure;
3. registered bosonic/fermionic local-sector, anomaly, framing, and
   invertible-stacking semantics;
4. a versioned construction or axiomatic specification with an exact output
   type;
5. every theorem premise represented by an active, evidence-valid claim admitted
   by the selected strict policy;
6. a `PROVED` construction claim whose output is this exact presentation; and
7. consistency of the output conventions with the source presentation and
   generated `TopologicalData`.

Passing this profile proves only the registered typed construction. It does not
prove lattice realizability, anomaly cancellation beyond the stated
construction, or uniqueness of the TQFT.

## 3. Initial categorical input contract

The first exact lane uses `FusionCategoryPresentationSpec@v1`. Schema validity
and mathematical validity are deliberately separate.

### 3.1 Schema-level requirements

The presentation schema MUST represent explicitly:

- a finite simple-object label set and a distinguished tensor unit;
- ambient scalar field and exact field of definition as separate fields, with
  chosen embedding and exact conjugation;
- finite-dimensional fusion spaces with dimensions $N_{ab}^{c}$;
- bases and deterministic index ordering for every fusion space;
- a dual-object map and all evaluation/coevaluation conventions;
- associator and unitor blocks with their exact domains and codomains;
- optional pivotal, spherical, dagger/Hermitian, braiding, twist, and grading
  data as separately typed extensions; and
- declared gauge, orientation, and normalization conventions.

Malformed shapes, absent required blocks, ambiguous bases, or unsupported exact
number domains are input failures. They are not mathematical refutations.

### 3.2 Atomic predicates for `FusionCategoryProfile@v1`

The v1 scientific target is a split, finite semisimple, rigid,
$\mathbb C$-linear category with absolutely simple tensor unit and a complete
finite list of absolutely simple objects. Computation uses a declared algebraic
number field $K$ of definition in characteristic zero with a chosen embedding
$K\hookrightarrow\mathbb C$; exact tensors live in $K$ (or an explicitly
registered finite compositum), while the claimed category is obtained by the
declared scalar extension. The schema MUST NOT confuse a $K$-linear form with
its $\mathbb C$-linear target.

The completion convention is fixed: the supplied skeleton generates finite
direct sums followed by the declared idempotent/Karoubi completion, and the
listed simples must remain complete and absolutely simple after scalar
extension. Exact predicates verify endomorphism fields, stability of fusion
multiplicities, and that completion introduces no undeclared simple sectors.
Other ambient fields, positive characteristic, nonsplit forms, or relative
scalar-extension questions require new profiles.

The released profile MUST include, at minimum, exact predicates for:

1. finite simple-object set, nonnegative integral fusion multiplicities, and a
   simple tensor unit;
2. unit, duality, associativity, and Frobenius-reciprocity constraints on the
   based ring;
3. dimension agreement of every associator block;
4. exact invertibility of associators and unitors;
5. triangle and pentagon coherence;
6. dual involution and the declared $N_{ab}^{\mathbf 1}$ pairing;
7. evaluation/coevaluation type correctness and zig-zag identities; and
8. the registered additive/Karoubi completion, absolute-simplicity, and
   scalar-extension conditions above.

The profile MUST state which facts are guaranteed by canonical construction and
which are independently checked. Checking pentagon while omitting invertibility
is not sufficient. A multi-fusion category, non-simple unit, nonsemisimple
category, or infinite-simple-object theory requires a different profile and
MUST NOT pass this profile by permissive parsing.

### 3.3 Witness assembly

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
- Ribbon structure requires a compatible twist, braiding, and duality.
- A registered ribbon theorem may derive a canonical pivotal/spherical
  structure, but that inference MUST emit explicit dependent claims; it is not
  obtained from a display label.
- Nondegeneracy is a separate predicate on a braided/ribbon presentation.

### 4.2 Unitary presentation versus unitarizability

The following propositions MUST remain distinct:

```text
SUPPLIED_DAGGER_STRUCTURE_VALID
SUPPLIED_HERMITIAN_FUSION_SPACE_METRICS_POSITIVE
SUPPLIED_ASSOCIATOR_AND_BRAIDING_UNITARY_IN_DECLARED_METRICS
CATEGORY_ADMITS_COMPATIBLE_UNITARY_STRUCTURE
```

The last proposition is existential and requires its own witness or theorem; it
does not follow merely because the displayed $F$ matrices happen to be unitary
in one basis. Under a general exact change of fusion-space basis, Hermitian Gram
matrices MUST transform together with $F$ and $R$. A metamorphic test may demand
raw matrix unitarity only for gauge transformations preserving the declared
orthonormal metrics.

### 4.3 Modular and slightly degenerate branches

The initial vocabulary distinguishes:

- `ModularTensorCategoryProfile`: a ribbon fusion-category profile plus exact
  nondegeneracy, equivalently the registered trivial-Müger-center predicate;
- `UnitaryModularTensorCategoryProfile`: modular predicates plus a compatible
  proved unitary structure;
- `SlightlyDegenerateRibbonFusionCategoryProfile`: a ribbon fusion category
  whose Müger center is exactly equivalent to $\mathrm{sVec}$, without silently
  assuming unitarity; and
- `UnitarySuperModularCategoryProfile`: the slightly degenerate profile plus a
  compatible unitary structure and an explicitly identified transparent simple
  fermion, including its order, twist, braiding, and local-sector role.

The ambiguous bare label `SuperModularCategoryProfile` is not released in v1.

### 4.4 Spin-TQFT release restriction

Super-modular line data are not by themselves a complete generic spin-TQFT
presentation. Until concrete schemas and predicates exist for the chosen
modular extension or shadow construction, spin tangential data, anomaly, and
invertible spin sector, the system MUST NOT publish `SPIN_TQFT_PROFILE_PROVED`.
It may publish the narrower categorical claims and an unresolved construction
task.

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
bounds_and_quantifiers
allowed_equivalence
certificate_system_and_checker_version
```

A Gröbner, Nullstellensatz, Positivstellensatz, exhaustive-enumeration, or other
UNSAT certificate proves only the registered problem over its declared domain.
No solution in one gauge-fixed ansatz becomes "no categorification" unless the
coverage proof is itself checked. Timeout, resource exhaustion, and failure to
reconstruct an exact witness produce no global refutation.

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

The registry MUST distinguish at least Frobenius--Perron dimension,
pivotal/categorical dimension, spherical/global dimension, and unitary physical
quantum dimension. It MUST likewise distinguish an unnormalized categorical
$S$ matrix from normalized modular $\mathcal S$, topological twists from a
framing-dependent modular $T$, and multiplicative central charge from a chosen
real lift of chiral central charge.

Orientation reversal and stacking with invertible phases are typed relations,
not default nuisance freedoms. For example, a central-charge phase modulo its
period is not silently promoted to a unique real-valued lift.

### 6.1 Relevant-data request and coverage

“All relevant topological data” is meaningful only relative to a versioned
request. A `TopologicalDataRequest` instantiates a profile/target policy and
lists required and optional datum type IDs, source presentation, conventions,
bounds for finite families, and intended consumers. A `TopologicalDataManifest`
maps every requested item to:

- a `TopologicalData` digest and its structured-value claim;
- `INAPPLICABLE` with an applicability assessment;
- an operational state such as `UNSUPPORTED`, `NOT_RUN`, or `RESOURCE_LIMIT`;
  or
- an open item with no exact claim.

Two coverage propositions remain distinct: `REQUEST_ACCOUNTED_FOR` means every
item has an explicit entry, while `ALL_REQUIRED_DATA_AVAILABLE` means every
required item has an admitted, evidence-valid structured-value claim. Missing
or unsupported data do not become mathematical refutations. The manifest,
request, and optional `CoverageCertificate` make the coverage assertion
replayable.

## 7. Lattice realization target

Before any Hamiltonian is proposed, a `RealizationTargetSpec` MUST bind one
`TQFTPresentation` and state:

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
allowed_symmetry_enrichment_or_symmetry_breaking
target_topological_data_and_discriminating_observables
competing_hypothesis_snapshot
backend_applicability_constraints
```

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
`LatticeRealizationAdmissionProfile` MUST combine
`TypedTQFTConstructionProfile`, target-schema validity, the declared
`TopologicalDataRequest`/manifest coverage policy, and that backend's
applicability predicates. It may admit a deliberately partial data request for
exploratory work, but the missing discriminators remain visible and the
resulting claim scope cannot be strengthened.

## 8. Lattice-construction backend contract

Every proposal backend MUST publish a versioned contract containing:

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
mapping. A backend that takes $\mathcal C$ and constructs a phase with bulk
$Z(\mathcal C)$ MUST expose that transformation; it cannot claim to realize
$\mathcal C$ as though the input and output were the same scientific type.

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
