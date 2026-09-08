# Lattice contract requirements from numerical consumers

**Audience:** model proposers, theory contributors, numerical maintainers, and reviewers
**Status:** numerical requirements inventory; physical v2 grammar specified, measurement interfaces remain incremental
**Purpose:** determine the information connecting lattice proposal to automated ED
**Baseline:** integration `abf4c20d`; numerical fork
`liangdonghu/autoTQFT:hu/lattice-numerics-architecture` at
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`

The [realization protocol](realization-protocol.md) owns the broader scientific
requirements. This document supplies the first detailed consumer inventory,
gap map, target-input cases, and worked handoff. The accompanying
[probe report](../reports/lattice-contract-input-and-consumer-probes-2026-09-04.md)
records actual read-only checks. ED implementation remains with the numerical
workstream. DMRG execution remains deferred; its interfaces inform this design.

The broader [physical evidence design](realization-protocol.md#physical-predictions-and-measurement-routes)
connects low-energy spectra and size/geometry dependence to static, dynamical,
and experimental measurement routes. This numerical inventory is one consumer
view of that scientific scope. The worked entropy handoff below does not set
the full-chain observation priorities. Experimental protocols and distinct
material/simulator correspondences belong to
[Knowledge governance, Section 16](../KNOWLEDGE_BASE_AND_GOVERNANCE.md#16-experimental-connections-and-future-material-extension),
with material DFT/strong-correlation integration outside this version. These
requirements do not add category, protocol, or evidence fields to the model.

The [v2 contract](lattice-model-contract-draft.md) applies this inventory to
structured authoring, physical fields, and finite-instance examples. Its
[release guide](lattice-model-v2-release.md) binds the executable grammar,
authoring controls and initial consumer boundary. Numerical consumer profiles
and observation protocols remain subject to their own review. This inventory
continues to own the broader consumer requirements.

## 1. Proposed scope and readiness questions

Define general Hamiltonians on the conventional two-dimensional lattice
tensor-product profile. The selected
[reference-cell authoring route](lattice-model-contract-draft.md#common-reference-cell-construction)
does not imply periodic finite boundaries, translation symmetry of H, uniform
couplings, finite range or fixed interaction order.
Use the existing spin/hard-core and number-conserving spinless-fermion examples
to exercise particular numerical consumers, not to delimit the contract.
Any numerical representation and resource limits are separately declared.
No U(1), point-group symmetry, commuting-projector structure or known phase
is universally required.

The physical tensor-product profile also includes ordinary bosons, pairing,
multicomponent local spaces, and fusion-data-dependent operators defined on
the full product. Their absence from an initial numerical adapter is an
unsupported case, not an invalid physical model. Intrinsic joint constrained
spaces and microscopic anyonic fusion spaces are outside this profile.
Complementary wire/continuum routes retain their own physical contracts.

Keep three readiness questions separate:

1. Does the definition determine the physical Hamiltonian family?
2. Does a selected finite instance have a supported, checked numerical
   representation and an affordable computation?
3. Do the achieved data and additional inputs support a particular observable
   and interpretation?

A model may satisfy the first two while lacking a modular-T route. An
unresolved optional symmetry does not prevent an unreduced calculation.
Conversely, a well-formed JSON object or complete Markdown heading list does
not establish the first question.

## 2. Starting targets and information supplied to proposal

Two complete pointed braided categories have now been reopened through the
existing public reader. Their exact byte and evidence bindings are in the
[input report](../reports/lattice-contract-input-and-consumer-probes-2026-09-04.md#retained-category-inputs).
They are proposed as the first paired theory-input case, not as a complete
category database or a requirement that every numerical study use rank four.

| Input case | Available evidence and useful information | Design purpose and remaining scope |
|---|---|---|
| Toric-code pointed target | Complete verified N/F/R, SP2, `(Z/2)^2` construction parameters, positive pointed convention, and checked prediction derivation | Minimal known construction/contract walkthrough; a lattice correspondence and registered target-profile binding remain separate |
| Three-fermion pointed target | The same type of complete evidence, with a different quadratic trace and SP2 | A legitimate alternative sharing the first target's fusion rules, dimensions, and labelled S; T/twist or other discriminating evidence is needed |
| Existing Fibonacci string-net proposal | A retained proposal describing edge labels, vertex projectors, and an F-dependent plaquette action | Tests rich construction inputs and nontrivial associators; its structural acceptance does not make `F_fib` or the finite plaquette action executable |
| Externally referenced A1 level-one category | A retained braided-only source/construction bridge decision and known complete-construction route | Candidate external-input case; an actual imported target must bind its complete evidence and required ribbon/unitary interpretation, without inventing a native-producer origin |

The first pair has identical normalized S but twists `(1,1,1,-1)` and
`(1,-1,-1,-1)` in the fixed label order. Its positive pointed structure and
exact predictions have a local mathematical justification in the report.
Those calculations do not create a general target-profile engine. The initial
comparison can cover anyon/ribbon data and the central-charge phase; a unique
real central-charge lift or complete invertible response is not implicit.

For each selected target, the proposal-facing view should expose existing
category and construction references, the actual TQFT interpretation,
conventions, applicable routes, representation/group/cocycle information,
realization seeds with their evidence status, expected discriminators, and
explicit gaps. Optional information remains optional. The numerical consumer
receives a complete physical model even when this guidance is absent.

For the Fibonacci example, preserve the constructor's actual input/output
relation: the fusion input produces the center `Z(Fib)`. A chiral Fibonacci
target would require a different justified relation or route. The
[construction capability map](realization-protocol.md#construction-capabilities-and-complementary-outputs)
records this distinction and its scientific sources.

The same target boundary may later read verified external entries. Selecting
these two already available native results does not change the approved
external-input route or introduce a high-rank production prerequisite. A small
development collection should retain scientific provenance and unresolved
identity relations; global catalogue deduplication is unnecessary for these
two studies.

## 3. Handoff responsibilities

```mermaid
flowchart LR
    T[Verified target and construction guidance] --> P[Model proposal]
    P --> H[Physical Hamiltonian family]
    H --> I[Finite instance]
    I --> C[Compilation and conformance]
    C --> E[ED request and achieved results]
    O[Observation requests and applicability] --> E
    T --> O
    E --> M[Measured observables]
    M --> A[Evidence assessment]
    T --> A
    A --> F[Next proposals and discriminating tests]
```

Reuse the existing names in
[Core model](../CORE_MODEL.md#4-canonical-artifact-type-names):

| Responsibility | Existing semantic owner | Boundary rule |
|---|---|---|
| Target and proposal guidance | `RealizationTargetSpec`, `TopologicalDataRequest`, `TopologicalDataManifest`, construction relations | Preserve exact/conditional/proposed status; expectations do not become observations |
| Physical model | `HamiltonianAssemblySpec`, `HamiltonianSpec` | Close every definition and dependency needed to determine H |
| Finite problem | `HamiltonianInstantiationSpec` | Bind the family, size, parameters, boundaries, physical constraints, and selected physical sector |
| Numerical representation | `CompilationSpec`, `CompiledHamiltonian`, `ImplementationConformanceSpec/Report` | Demonstrate that the compiled action represents that finite problem |
| Computation | `NumericalCampaignSpec`, `NumericalRunSpec`, `RawNumericalRun`, `ConvergenceAssessment` | Separate requested work, achieved coverage, numerical quality, and resource stops |
| Measurements and inference | `ExtractorSpec`, `ObservableEstimate`, `ObservableComparisonSpec`, `AnalysisFamily`, `EvidenceAssessment` | Preserve method applicability, correlations, ambiguity, and selection history |

These are information responsibilities, not proposed new packages, schemas,
or mandatory wrapper objects. One small representation may cover several.

## 4. Physical and representation input inventory

In this table, "required" means required for the named consumer, not a
mandatory field in a format that has already been selected. A missing
definition blocks only the dependent step; an unavailable optional method
does not retroactively invalidate a complete model.

The current physical profile is a conventional lattice with a full tensor
product of local boson, fermion and qudit spaces, using the F3 graded
embedding for fermionic operators. Direct factor IDs and operator references
are sufficient. Carrier/slot bindings are an optional representation for
reusing geometric support libraries. Joint constrained physical spaces lie
outside this profile; exact invariant sectors remain numerical scopes of a
fully defined parent model.

| Input and meaning | Producer/owner and required scope | Consumer checks and missing-input behavior |
|---|---|---|
| Spatial geometry and factor placement | Model: primitive vectors or another explicit geometry, basis positions, factor IDs and placement; carrier/incidence/orientation data when used | Instantiator checks dimension, placement and legal supports; a general cell complex is not a universal input |
| Interaction structure and assessed properties | Model supplies actual supports, coefficients, range/decay and size dependence; the study states any needed restrictions | No uniformity, finite-range or fixed-body-order filter on the general contract. Assess method applicability separately; JW length does not define physical range |
| Finite domain and quotient | Instance: extents or supercell generators, representatives, admissible sizes, open-boundary omissions, and periodic identifications | Check representatives, finite counts, self-collisions, and quotient multiplicities; an unsupported size is not a phase verdict |
| Boundary action on operators | Model/instance: periodic, twisted, spin, fermionic, or other specified gluing, including adjoints and corner compatibility | Compiler checks the full generating algebra and every crossing term; a boundary name alone is insufficient |
| Local degrees of freedom | Model: complete factor domain, local-space assignment, ordered bases and components, dimensions, statistics/grading and normalization | Check all factors and actions, including mixed statistics; reject conflicting assignments and unresolved references; carrier/slot authoring is optional |
| Local charges and candidate internal actions | Local-space definitions: charge operators, unitary/antiunitary actions and representation relations, including component permutations | Preserve the available vocabulary independently of the selected reduction; check invariance of H and the finite representation before using a charge or symmetry |
| Coefficients and parameter family | Model plus instance: exact definitions or declared approximations, real/complex domains, units, spatial dependence, selected values, and restrictions | Resolve all expressions and dependencies; reject undefined values and track numerical conversion error separately from physical uncertainty |
| Disorder and nonuniform data | Model/instance: deterministic fields or frozen realized coefficients/supports keyed to physical factors or occurrences; an ensemble additionally defines a law | Check coverage, correlation/adjoint constraints, stable key assignment and retained values. Do not resample during a solve or substitute ensemble symmetry for a sample's symmetry |
| Sparse or long-range additions | Model/instance: explicit supports, coefficients, additive/replacement semantics and size evolution | Resolve the complete H without silently changing the underlying physical metric, erasing parallel channels or imposing a short-range restriction |
| Interaction domains and counting | Model: direct factor placements or support-class/row/anchor records with bindings, orientation, channel identity, reverse terms and adjoint generation | Resolve every operand; preserve lifts, winding data and channel multiplicity before coefficient aggregation; no deduplication by endpoint set alone |
| Operator meaning | Model/assembly: matrices, generator actions, complete tensor contractions, or another reviewed closed definition | Resolve every symbol, product order, basis/gauge, and support; free text such as `F_fib` or a model nickname does not define an action |
| Imported mathematical data used by H | Assembly: exact F/R/tensor values, index conventions, construction maps, and immutable dependency references when an operator uses them | Reopen the actual inputs and check their use in the operator; a target's S/T table cannot replace the required F data |
| Onsite restrictions and numerical representations | Model: defined local spaces/algebras and any penalty terms; instance: charge/filling scope; compilation: sector embedding or cutoff | Full H acts on the physical tensor product. Check an exact block's invariance and coverage; a boson cutoff is an approximation, not a global physical constraint |
| Projected compound operators | Model supplies the full expression; representation supplies the projector and parent-space mapping | Restrict H or a compound observable as a whole; inserting projectors between generators needs an equality check. This applies to boson cutoffs and fixed-charge sectors |
| Physical fermion parity | Model: local fermionic parity and a globally even H | Check local grading and total evenness independently of optional symmetry labels; pairing is allowed, particle-number reduction is conditional |
| Nominated symmetries and actions | Model supplies candidates and parameter/boundary conditions; representation selects only established usable reductions | Check complete H covariance and group/sector relations; unavailable or unverified candidates stay unused, and the unreduced option remains valid |
| Canonical-to-implementation maps | Local definitions supply reference bases; the model supplies the reference-order rule and the finite instance resolves it; compilation supplies actual rows, basis transformations and reconstruction | Check bijections, dimensions, phases/signs and physical meaning; a site map is distinct from a many-body state map; ownership follows confirmed F3, with structured encodings still under review |
| Fermionic ordering and graded actions | Required for fermionic consumers: internal component order, global mode order, monomial order, parity embedding, symmetry lifts and any region reordering | Check the declared graded algebra, including CAR for full Fock modes, hopping, wrapping and reconstruction; internal signs and cross-factor strings must neither be omitted nor counted twice |
| Implementation conformance | Compiler/checker: identity of the physical definition, resolved term/action representation, independent comparison, and checked domain | Residuals of eigenvectors do not prove that the right H was built; a model mismatch blocks use of the affected results |
| Definition and data provenance | All producers: versions/content references for the model and every definition/data dependency actually used | Close the needed dependency graph, including non-Markdown assets; missing bytes mean unavailable input, not permission to reconstruct from a familiar name |

A finite boson occupation cutoff may be a representation approximation or part
of a deliberately different finite model. The author must distinguish them.
For a number-conserving finite-N calculation, the sector may already be finite
without an additional local cutoff. Neither case warrants a universal cutoff
field on every lattice model.

The [foundation review](lattice-model-contract-draft.md#foundation-review-against-existing-definitions)
maps these requirements to the existing local fields, the fork's detailed
definitions and its ED adapters. It supplies the F1/F2 proposals, the confirmed
F3 responsibility split, and concrete geometry/Fock-space examples. Their
structured field encodings remain under review.

## 5. Observations determine additional requirements

An observation request names the scientific question, physical support/path,
method, numerical controls, required retained data, and permitted conclusion.
It can refer back to the model without becoming part of the Hamiltonian.

| Observation/question | Required information beyond a complete finite H | Main cost and achieved-quality checks | Interpretation boundary |
|---|---|---|---|
| Spectrum and candidate low-energy manifold | Requested spectral range/state count, physical sector, reduction maps, and a coverage rule | Basis dimensions, matvecs, Krylov storage, residuals, orthogonality, unsolved sectors, and next-state evidence | Requested state count is not measured degeneracy; report the covered finite problem |
| Local order and local distinguishability | Common-basis state/projector data, defined operator family, supports/radii, and normalization independent of a vanishing projection | State storage, operator applications, complete accounting of the chosen family, and errors relative to the signal | A finite family tests only its declared supports; q=1 scalar projection is vacuous as a discriminator |
| Loop/anyon-algebra probes | Explicit paths, endpoints, operator actions, intersection conventions, and the relation to the proposed excitations | Loop construction/application and subspace leakage; verify microscopic operators before interpreting their algebra | A symbolic Wilson-loop name is neither an operator nor evidence of topological order |
| Entropies and candidate MES bases | Physical A/B regions, label-to-index map, state reconstruction, entropy definition, charge blocks and fermionic signs where applicable | Contraction/storage cost, normalization, search coverage, conditioning, repeated starts, and region/size dependence | An extracted entropy constant or one MES minimum is not a universal phase identifier |
| Topological entanglement entropy (TEE) | Explicit regions/unions and boundary topology, estimator/sign/log base, ground-state and sector definition, and a region/size sequence | Reduced-state or MPS contractions, entropy cancellation, correlation-length separation, boundary corrections, and state/fit uncertainty | Constrains total quantum dimension under the selected assumptions; no lattice rotation symmetry is required, but one tiny-system constant does not establish TEE |
| Modular S from cuts or microscopic actions | Oriented cycles, bra/ket and active/passive conventions, complete subspace, cut bases or a validated action, and admissible label/phase ambiguity | MES search or action projection, leakage, rank, overlap conditioning, and all surviving alignments | Geometry-specific applicability is required; valid ED does not ensure an S route |
| Modular T or a mapping-class word | Explicit microscopic operator or deformation path, induced homology action, endpoint identification, phase/framing convention, and any required MES data | Multiple solves along paths, isolation, transport, nonuniversal phase treatment, leakage, and branch ambiguity | S alone or an angle label does not supply T; a composite word need not separate S and T |
| U(1) twist transport | Defined conserved charge, coupling of that charge to boundary twists, ordered path, endpoint gauge map, and tracked subspace | Repeated solves and subspace overlaps with gap/leakage/refinement checks | Charge-flux transport is not automatically a spatial Dehn twist or a modular-T measurement |
| Many-body charge response/Chern question | A reviewed response definition, two-parameter twist domain when used, charge units, boundary gauge identifications, and the required isolated state/bundle | Parameter-grid solves, conditioning, convergence under refinement, and appropriate degeneracy treatment | A single-particle band invariant or one twist cycle does not establish a many-body Hall/TQFT claim |
| Gap, stability, and parameter-region evidence | A fixed family, comparable size/shape/sector sequence, parameter/perturbation plan, and justified analysis alternatives | Larger bases and repeated solves; commensurability, finite-size corrections, analysis sensitivity, and selection history | A finite gap, isolated point, or favorable fit is narrower than a stable thermodynamic phase claim |

The method boundaries retain the inspected references in the
[scientific audit](../reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md).
For symmetry-independent MES-based S, see
[Zhang, Grover, and Vishwanath, arXiv:1412.0677v2](https://arxiv.org/abs/1412.0677v2),
Section III, Equation (12). For adiabatic lattice shear, see
[You and Cheng, arXiv:1502.03192v1](https://arxiv.org/abs/1502.03192v1),
Equations (1), (4) and the gap discussion following Equation (5).
`scientific-ref:Zhang_Grover_Vishwanath_MES_interferometry@arxiv_1412_0677v2`
`scientific-ref:You_Cheng_lattice_shear_modular_matrices@arxiv_1502_03192v1`

The charge-response row retains the boundary-phase approach of
[Niu, Thouless, and Wu, Phys. Rev. B 31, 3372](https://doi.org/10.1103/PhysRevB.31.3372),
Section II, pages 3373--3375. Its use here identifies required physical inputs;
it neither selects a discretization nor imports a generic degenerate-bundle
algorithm. A degenerate target needs its own reviewed method.
`scientific-ref:Niu_Thouless_Wu_boundary_phase_response@doi_10.1103_PhysRevB.31.3372`

Observations computed from other observations retain that dependency. Fusion
coefficients or total dimension derived from a measured S are not additional
independent measurements. Likewise, several fits to the same state data are
not independent confirmations.
Even complete modular data need not distinguish all categories; retain the
[realization design's identifiability boundary](realization-protocol.md#6-evidence-and-conclusions)
when deciding what a successful comparison supports.

### TEE prediction and measurement are separate inputs

For a 2+1D unitary modular target with positive anyon dimensions, export

```text
D = sqrt(sum_a d_a^2)
gamma = ln(D)
S(A) = alpha * length(boundary(A)) - gamma + corrections
```

Here entropy is von Neumann entropy in nats, and A is a contractible vacuum
disk in a gapped ground state with the required scales large compared with
the correlation length. In the Kitaev-Preskill cancellation geometry,
`I3 = S(A)+S(B)+S(C)-S(AB)-S(AC)-S(BC)+S(ABC)` approaches `-gamma`.
The regions and unions must satisfy that geometry; arbitrary sets bearing
these names do not define a valid estimator. See
[Kitaev and Preskill, Equations (2)--(5)](https://arxiv.org/abs/hep-th/0510092v2)
and the complementary
[Levin-Wen construction](https://arxiv.org/abs/cond-mat/0510613v2).

A cylinder cut has its own conditions. For the appropriate definite-flux
state and one entanglement boundary, the constant is `-ln(D/d_a)`; multiple
boundaries and sector superpositions or mixtures require their own analysis.
An arbitrary MPS bond entropy is not automatically the vacuum disk value.
See [Cincio and Vidal, Equation (3) and Appendix D](https://arxiv.org/abs/1208.2623v1).
For fermionic/spin TQFT targets or other physical interpretations, review the
entropy convention before reusing the bosonic modular prediction.

Use the **output TQFT's** dimensions, after selecting its physical
interpretation. A fusion-category constructor input and its Drinfeld center
are different objects. In the [paired target example](examples/pointed-target-study.md),
both output targets have `D=2` and `gamma=ln(2)`, while the `Vec(Z2)`
constructor input has `D=sqrt(2)`. Equal gamma leaves both targets possible;
it cannot distinguish them or determine their full N/F/R. TEE is a separate
conditional evidence route even when no S/T method is available. Its numerical
request supplies regions, states, estimator and quality controls; its target
value remains in the target input and is used only for subsequent comparison.

<a id="next-stage-ed-dmrg-and-dynamics-review"></a>

### ED, DMRG and dynamics capability map

The [source and method audit](../reports/numerical-observable-capability-audit-2026-09-07.md)
checks hu's ED fork, xiao's DMRG branch, and pinned TeNPy/QuSpin interfaces.
The map distinguishes a possible numerical method from an implemented and
qualified consumer. It expands the
[early lattice-verifiable inventory](lattice-verifiables.md) using the
method-specific boundaries above. The inspected hu worker returns energies
and residuals but no state payload; its general reconstruction and purity
entries remain specification-only. Xiao retains MPS states and implements a
three-cut Renyi-2 MES calculation specialized to a four-state input. Neither
path currently supplies a qualified TEE estimate or general S/T extraction.

| Quantity and possible category/TQFT information | ED method | DMRG/MPS method | Main limit or additional input |
|---|---|---|---|
| Spectrum, local order and correlations: phase screening; conditional torus-state counting | Eigenpairs, explicit operators and sector coverage | Ground/excited-state targeting, local contractions, correlation lengths | Gaps and order parameters are not category invariants; found states do not prove complete ground-space coverage |
| TEE and sector entropy differences: D and, conditionally, ratios of d_a | Reduced states of explicitly mapped physical regions | Schmidt data for suitable cuts; width and bond-dimension convergence | State/sector and boundary topology, region scales, finite-size corrections; no rotation/translation symmetry prerequisite |
| Loop and excitation algebra: fusion-channel and mutual-statistics constraints | Operator actions projected into checked state spaces | String/MPO contractions and controlled excited states | Operators, paths and leakage; arbitrary local correlators do not supply Wilson operators |
| S, twists or a modular word: mutual statistics, topological spins and conditional chiral information | Validated symmetry action, MES overlaps or adiabatic deformation | Corresponding MPS overlaps, cut bases or transported states | Route-specific geometry/H covariance or path isolation; label, phase and framing ambiguities |
| Momentum polarization: combinations of topological spin and chiral central charge | Explicit partial-translation action and overlaps | Partial-translation/transfer contractions on a suitable cylinder | A justified translation action and asymptotic scaling; not a universal route for disordered H |
| Entanglement spectrum: possible edge/sector consistency | Reduced-state eigenvalues with available quantum numbers | Schmidt spectrum and available symmetry labels | Extra edge assumptions; bare category data do not fix the full microscopic entanglement spectrum |
| Charge pumping/Hall response: symmetry-enriched response information | Charge-twist grids/paths and bundle transport | Flux insertion and transported charge | Conserved microscopic charge and its coupling; a bare UMTC does not supply the charge assignment |
| Dynamic correlations/spectral thresholds: excitation diagnostics, conditional anyon-statistics constraints | Spectral sums, resolvent/Krylov methods or real-time evolution | Time-dependent MPS or frequency-domain response methods beyond a ground-state DMRG run | Probe operators, reachable sectors, time/frequency resolution and convergence; generic spectra are not universal classification data |
| Controlled anyon transport/interference: braiding and fusion-space transformations | Time/path evolution with preparation and readout | Corresponding state preparation and time-dependent MPS transport | Defined excitations and fusion channels, paths, gap/adiabaticity, dynamical-phase removal; compare F/R only with declared gauge freedoms |
| Puncture/fusion-space counting: independent constraints on specified fusion channels | Spectra with physically defined pinned excitations and charge constraints | Excited/defect-state targeting under the same definitions | Pinning, total charge, separation and state coverage; an ordinary unpunctured spectrum does not determine all N |
| Boundary/interface probes: compatibility with proposed condensation or boundary data | Boundary Hamiltonians and defined excitations/response | Open/cylinder states, boundary correlations and spectra | Boundary data beyond the bulk category and an independently justified interpretation; finite boundary gaps alone do not establish a condensable algebra |

For momentum polarization, see
[Tu, Zhang and Qi](https://arxiv.org/abs/1212.6951).
The cylinder entropy and entanglement-spectrum routes have a concrete
[Cincio-Vidal example](https://arxiv.org/abs/1208.2623v1).
The distinction between ground-state optimization and MPS response methods
follows the [MPS/DMRG review](https://arxiv.org/abs/1008.3477) and
[Wang and Lin's dynamical calculation](https://arxiv.org/abs/1901.07751).
These references motivate candidate methods; they do not qualify our consumers.
The puncture and boundary routes remain conditional extensions of the early
inventory. Fixed-point tube/MPO algebra can check a construction or supply
additional structured data when its microscopic algebra is explicitly known.
Reconstructing a constructor's own input is not independent finite-size
validation of a perturbed candidate. Numerical fusion inferred from S retains
its dependence on S; independent fusion experiments require additional setup.

For example, [Morampudi et al.](https://arxiv.org/abs/1608.05700) predict
statistics-dependent threshold behavior for specified gapped systems with
Abelian anyons. This is a conditional spectroscopy route, not a universal
F/R extractor. In a general nonuniform model, define real-space `C_ij(t)` and
its operators first; a Fourier transform may be useful without making momentum
a conserved quantum number. Controlled transport additionally needs the
microscopic preparation and braiding operations discussed by
[Kitaev](https://arxiv.org/abs/quant-ph/9707021v1).

#### Concrete consumer settings and retained data

The source audit identifies these necessary bindings without adding model
fields or a generic observable registry:

| Boundary | Explicit request or adapter behavior | Reason |
|---|---|---|
| State output | Pure vector, collection of pure states, MPS, or density matrix; state identities and physical basis/site map | A square array of eigenvectors is not a density matrix. QuSpin needs `enforce_pure=True` for a square pure-state batch, or separate per-vector calls |
| Entropy value | Entropy order, natural-log convention when selected, **total** subsystem entropy, state/sector and explicit physical region | QuSpin `ent_entropy` defaults to `density=True`; TEE requires `density=False`. Its default order is von Neumann, while xiao's MES objective is Renyi-2 |
| MPS region | Translate the physical factor set through the actual site map; select a bond cut only if it is that region | TeNPy's `entanglement_entropy` is a bond bipartition. General segments use other contractions whose cost can be much greater |
| Correlation length | Method, direction, physical length units and fit/transfer-matrix scope | TeNPy distinguishes `correlation_length2` from an older function with different units in higher dimensions; a nonuniform finite model needs its own correlation analysis |
| Modular convention | Distinguish `diag(theta_a)`, framed T and a composite word; state the projective relation and allowed phase/label freedom | Hu's default `(ST)^3=S^2` check needs a different right-hand side for bare twists with nontrivial central-charge phase |
| Path transport | Retained state/basis overlaps, H along the path, endpoint identification, spectral isolation and refinement | Hu's supplied-basis tracker computes transport coordinates; without endpoint identification its returned holonomy is not a closed physical Berry matrix |
| MPS convergence | Energy variance/residual where feasible, overlaps, achieved truncation and bond dimensions, sweep/restart and size dependence | Xiao's energy stopping rule and recomputed physical energies do not alone certify an eigenstate or a complete low-energy subspace |

The [QuSpin entropy interface](https://quspin.github.io/QuSpin/generated/quspin.basis.spin_basis_general.html#quspin.basis.spin_basis_general.ent_entropy)
and [TeNPy MPS interface](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.networks.mps.MPS.html)
provide the relevant primitives. They do not choose a TEE region arrangement
or establish its interpretation. TeNPy's `compute_K` fixes an overall phase
using `expected_mean_k`; that phase convention cannot supply an independently
measured absolute chiral response. Its pinned TDVP engines operate on finite
MPS; extension from ground-state DMRG to dynamics requires a selected evolution
method and convergence study.

The first ED handoff should retain usable normalized states and demonstrate
one ordinary region entropy before attempting TEE. The worked request below
binds that interface without adding physical-model fields.

The [roadmap](../ROADMAP.md#parallel-category-to-lattice-development) owns
execution order. DMRG and dynamics implementations remain later work. The
audited quantities require state, region, operator, symmetry or path inputs in
the numerical request; no missing universal physical-model field was found
within the reviewed routes.

#### Worked pure-state and region handoff

The [staged request](examples/pointed-target-study-request.json) now gives one
concrete output requirement for the tiny edge-qubit study. Its `state_output`
fields have these meanings within this example; they are not a universal state
serialization or a requirement to export dense vectors from production DMRG:

| Request content | Exact meaning |
|---|---|
| `kind: pure_state_columns` | Each column is one pure state; no mixture weights or density-matrix interpretation are implied |
| `basis: model_reference_product_basis` | Rows enumerate the model's ordered local basis indices in lexicographic order, with the last factor varying fastest, exactly as `full_basis()` does |
| `axes: [basis_row, state]` | A complex array V of shape D by K; V[r,k] is the coefficient of reference basis ket r in retained state k |
| Retained state IDs and energies | The source run plus state ID identifies a particular retained column; all per-state quantities use that column order |
| `native_to_reference_conversion` | Identity when appropriate, otherwise the actual basis transformation used for both H and the states, with its conformance evidence |

For ordered factors f_0,...,f_(n-1), local dimensions d_i and local indices
q_i, the row index is `r = sum_i q_i * product_(j>i) d_j`. Thus the row
convention is computable from the model alone. A consumer may use a permutation,
sector basis or another internal representation; it must make the conversion
explicit. With an isometric embedding J, `v_reference = J v_consumer` and the
compiled operator is `J_dagger H J`. Selecting a sector does not by itself
prove that it is invariant or contains every low-energy state. The current
request uses the full finite product and leaves sector reconstruction for a
later consumer profile. Its exported columns use the reference basis.

The `region_entropy_conformance` stage reads each retained `screen` column
individually, at each of that stage's parameter points. Its literal
`region_factors` value is:

```json
[[[0, 0], "h"], [[0, 0], "v"]]
```

These are model factor keys, not names for a geometric predicate. Require
distinct existing representative keys: an undefined label or an out-of-range
cell cannot be repaired by wrapping it to another factor. The list defines
membership; the reduced-state basis orders its members by the model's reference
order. `complement: all_other_model_factors` means the exact set difference
between the model's full factor set and this region, again in reference order.
For the 2 by 2 edge-qubit instance, D=256, D_A=4 and D_B=64.

For each retained column v, regroup its coefficients into a D_A by D_B array
C using those factor sets. The reduced state is
`rho_A[a,a'] = sum_b C[a,b] * conjugate(C[a',b])`; the complementary reduced
state is `rho_B[b,b'] = sum_a C[a,b] * conjugate(C[a,b'])`. Schmidt weights
are the squared singular values of C. The request means
`S_A = -sum_l p_l ln(p_l)`, with `0 ln(0)=0`, in nats and without division by
the number of factors. Compare partial-trace and Schmidt results for the same
physical state, and check `S_A = S_B` for this pure-state request.

Use the request's initial tolerance for `abs(v_dagger v-1)`, trace error,
Hermiticity operator norm, reduced-state/weight agreement and entropy agreement
in nats; the minimum reduced-state eigenvalue must be at least minus that
tolerance. Preserve raw norms/eigenvalues and record any small precision
correction before entropy evaluation. A larger violation is a failed numerical
check, not a change to the physical contract or a TQFT verdict. Final numerical
thresholds remain part of consumer review.

Comparisons must identify the same retained state. Different bases of a
degenerate eigenspace need not give the same individual entropies. A square
eigenvector array must not be treated as a density matrix or an equal-weight
mixture. Backend site order also cannot replace physical membership: in an
order listing all horizontal edges before vertical ones, this region is not
the first two sites. For a synthetic state entangling only `h` at `[0,0]` and
`[1,0]` with equal Schmidt weights, the specified region has reduced-state
eigenvalues `(1/2,1/2,0,0)`. The first two sites in that backend order contain
both entangled factors and instead have a pure reduced state. The
[focused control](../../prototype/autotqft/lattice/target_handoff_example_test.py)
checks this exact example, without assuming it is an eigenstate of H.
A fermionic consumer additionally needs the signed
regrouping implied by the model's parity/order convention; this qubit example
does not qualify that conversion.

The example exporter checks the state-output convention and resolves the
region/complement and dimensions. It computes no eigenstate or entropy. The
numerical stage remains `REQUEST_NOT_RUN`. Its ordinary region check has no
area-law fit, Kitaev-Preskill geometry, target-selected superposition or inferred
gamma. The TEE stage separately requires a reviewed estimator, physical region
sequence, state/sector interpretation and adequate scales. Its dependency on
the ordinary check is local to this study, not a universal prerequisite for
every entropy method.

### Binding an observation to a physical model

Use the existing run/extraction contracts to carry these inputs. They refer to
the model's definitions or supply additional fully defined measurement
operators; they cannot silently change H. These are candidate content paths,
not a new `ObservableSpec` or an accepted serialization.

| Content | Mechanical binding | Applicability and achieved checks |
|---|---|---|
| Instance and state scope | Exact model/instance/representation references, requested spectral coverage, retained-state requirement and any sector reconstruction | Distinguish requested from achieved coverage; report the next-state information used to identify an isolated manifold |
| Operator family | Defined actions, physical factor/component placements, normalization and a complete enumerator when a family is tested | Check action conformance and accounting independently of whether a projected operator happens to vanish |
| Region | Explicit factor membership or a complete predicate; for part of one local space, an explicit component tensor decomposition and basis map | Check membership and state reconstruction, including graded reordering; an integer interval in an implementation ordering is not a physical region definition |
| Oriented cycles | Defined paths/lifts and their homology coordinates relative to the finite geometry, orientation and intersection convention | A cycle label alone is insufficient; cuts and actions must use the same convention |
| Microscopic state transformation | A unitary/antiunitary implementer or complete action rule, factor/internal maps, signed basis lift and phase convention | Check covariance, subspace leakage and the required group relations for the selected route; an operator automorphism discards scalar phase |
| Hamiltonian path or twist domain | Complete H(s) or H(theta), parameter domain, selected sampling, conserved charge when required, state/basis identifications and endpoint map | Establish the meaning of the path before sampling; then check isolation, transport conditioning, leakage and refinement |
| Extraction and comparison | Method/convention identity, phase/framing and label freedoms, input dependencies and uncertainty/quality requirements | Preserve surviving ambiguities; theory predictions enter comparison, not raw extraction or missing-data completion |

For a torus mapping-class request, an integer homology matrix with determinant
one states an intended oriented cycle action; it does not define a microscopic
operator or prove that a lattice realizes that action. A symmetry-based route
must establish the actual finite geometry/H action. A deformation route need
not preserve H at intermediate points, but must define the path and its
endpoint identification. With a unitary `V: H_end_space -> H_start_space`,
the selected route checks `V H_end V_dagger = H_start` at its stated exact or
controlled comparison scope. Isolation along the path remains a numerical
question. Boundary charge-flux transport does not become a spatial shear by
renaming the path.

For example, the connected square input defines a valid six-factor H and can
support spectral or specified factor-region requests without any modular
action. Asking for a quarter-turn overlap on its 3 by 2 quotient supplies no
automorphism of that rectangular site geometry. Even after changing to a
square quotient, its nonuniform fields require a new covariance check. This
blocks that action-based extraction route, not other measurements, an
independently supplied deformation/MES route, or the model definition.

Likewise, the identity and minus-identity state maps induce the same operator
conjugation but opposite raw overlaps. Missing implementer phase must remain
visible to a method that needs it. A method may quotient a declared phase
freedom; it may not choose that freedom to force agreement with the target.

## 6. Cost staging and information returned

| Stage | Appropriate work | Required return to the next decision |
|---|---|---|
| Definition and feasibility | Resolve the finite problem, check conformance requirements, method applicability, exact/bounded basis sizes, and resource estimates | Complete/incomplete definitions, supported/unsupported capabilities, estimated cost, and explicit missing items |
| Affordable screening | Selected small-instance spectral and local probes with justified coverage | Raw measurements, achieved quality, retained alternatives, and the reason to continue, revise, or defer |
| Discriminating follow-up | Additional sizes, operators, cuts, paths, or responses that address the actual ambiguity | What uncertainty the computation addresses, dependencies, added cost, and its scoped result |
| Confirmation within budget | The selected finite-size/parameter/analysis study | Separate support for each target, robustness, unresolved alternatives, and limits of the conclusion |

Vector count, scalar precision, matrix-free action cost, state storage,
subsystem contraction, and parameter/path sampling all enter the estimate.
An eigenvalue-only run cannot later supply entanglement without obtaining the
needed states. Reuse compatible retained data with their exact bindings.

Screens can prioritize the intended target, but their discarded/deferred
attempts and false-negative concerns remain visible. Candidate retention must
permit alternative-TQFT follow-up. Resource failure, unsupported extraction,
model-definition failure, and physical counterevidence are different returns.

## 7. Gap map against the existing contracts and fork

Paths beginning `lattice_contract/` or `lattice_numerics/` refer to the pinned
fork, not files already imported into this branch.

| Boundary | Existing material to preserve | Concrete gap or adaptation for this project |
|---|---|---|
| Fork physical definitions | `lattice_contract/hamiltonian_specs/STANDARD.md`, template, local spaces, and geometry definitions are detailed | Preserve their semantics in structured definitions and derive the English view; reference/heading validation alone does not check the conversion |
| Old local JSON | `harness/contracts/lattice-model.v1.schema.json` and `prototype/lattice_contracts.py` provide a small structural envelope | Operators/selectors/coefficient strings are opaque; finite instances, normalization, and semantic completeness need a stronger reviewed representation |
| Formula and term authoring | The fork template already pairs each mathematical contribution with coefficient, support, domain, counting and adjoint definitions; the early assembly contract records their mapping | Give these items mechanical semantics and complete bindings, retain formula correspondence and explicit completion/change records, and derive a readable review view. Compact and explicit forms must preserve the same meaning without requiring all family instances to be enumerated |
| Nonuniform coefficients and disorder | The fork standard already permits support-, orientation- and position-dependent coefficients | Preserve general coefficient fields, explicit additions and frozen realizations in the instance. Sampling/averaging and sample-versus-ensemble symmetry need explicit scopes |
| Geometry and finite systems | Square distinguishes anchored edge objects; honeycomb defines multiplicity-preserving quotient records; the standard permits orbital/edge assignments | Preserve those meanings when using the library; allow direct factor labels and support tuples, with complete quotient/counting rules. Carrier objects and slot bindings are optional |
| Family versus instance | The fork's prose names sizes, parameters, and conditional symmetries | Preserve one model-family identity across a campaign while separately binding each size, parameter point, boundary, and physical sector |
| Snapshot/dependency identity | `lattice_numerics/tools/model_source.jl` captures model prose and directly cited contract documents | Close all definitions and external tensors actually consumed; clarify that a normalized-text hash is not a compiled-H conformance result |
| Symmetry reduction | The standard allows a justified commuting subset; ED stages describe unreduced fallback and complete sector accounting | Keep reduction optional and conditional. Do not demand a maximum symmetry search before defining or solving H |
| Reference versus implementation order | The Hamiltonian standard requires explicit fermion ordering; `MODEL_SPEC.md` excludes tensor/one-dimensional orderings; ED basis distinguishes state keys from rows | Apply confirmed F3 ownership: model rule, instance resolution, and compilation ordering with the full basis transformation |
| Symmetry classification criterion | The standard requires each named term to be invariant; ED `symmetry_validation.md` compares the complete aggregated coefficient map | Retain the ED criterion, which permits transformations exchanging named terms; one changed term alone is not a general breaking witness |
| Runtime planning | `MethodPlanning.jl` and `Feasibility.jl` organize capabilities, resources, and reconstruction needs | Bind actual model/representation capabilities and measured checks; many ED entries remain specification-only |
| Low-energy evidence | The fork retains coverage, candidate manifolds, state mappings, and follow-up branches | Fix the earlier review's coverage/summary defects before accepting the affected claims; guard Booleans need underlying evidence |
| Local and modular measurements | Detailed stage/workflow contracts expose operator, cut, homology, and transport inputs | Retain conditional requirements and unresolved branches; implementation and qualification remain separate work |
| Theory-to-model relation | Current model topology files are interpretive hints | Bind verified target data, useful construction lineage, actual constructor output, and independent comparison through the existing core contracts |
| Evidence retention | Run transactions already bind output bytes | Adapt cleanup to preserve the raw states, mappings, analyses, and failed attempts required for replay or reanalysis |

The two existing formats are reconciled at the semantic level in the
[contract draft](lattice-model-contract-draft.md#1-authority-and-scope).
The confirmed direction uses structured physical definitions and a derived
English view. Field names, exact scalar/action grammar, definition packaging,
and source-to-action checks still require incremental review. The existing
structural v1 schema is not silently upgraded by this design.

## 8. Worked physical handoff and review cases

This example is a draft semantic walkthrough, not a new fixture, schema, or
executed ED result. It extends the fork's explicit toric-code definition by
declared fields to test how parameter changes affect consumers.

Use square vertices `(x,y)`, horizontal edges `h(x,y)`, and vertical edges
`v(x,y)`, with `0 <= x < Lx`, `0 <= y < Ly`, and `Lx,Ly >= 2`. Edge identity
includes its anchor and orientation class, even at circumference two. Reduce
anchors modulo `(Lx,Ly)` without phases. Each edge carries a qubit with ordered
basis `(|0>,|1>)`, `X|b>=|1-b>`, `Z|b>=(-1)^b|b>`, and `Y=iXZ`. Distinct
factors commute. The normalization is `X=2*Sx`, `Y=2*Sy`, `Z=2*Sz` relative
to spin-1/2 operators with `hbar=1`.

Define exactly one star and one plaquette for every anchor:

\[
\begin{aligned}
A_{x,y}&=X_{h(x,y)}X_{h(x-1,y)}X_{v(x,y)}X_{v(x,y-1)},\\
B_{x,y}&=Z_{h(x,y)}Z_{v(x+1,y)}Z_{h(x,y+1)}Z_{v(x,y)}.
\end{aligned}
\]

The proposed family is

\[
H=-J_e\sum_{x,y}A_{x,y}-J_m\sum_{x,y}B_{x,y}
  -h_x\sum_{e\in E}X_e-h_z\sum_{e\in E}Z_e,
\]

with uniform real energy coefficients, `Je,Jm>0`, and `hx,hz` real. All sums
are exact-once anchored sums; no additional adjoint term is generated. The
full Hilbert space is the tensor product of all edge qubits: the star terms
are finite-energy terms, not imposed Gauss constraints. The reference point
chooses `Je=Jm=1` in the stated energy unit and `hx=hz=0`. Perturbed points
are additional physical questions with no phase assumption supplied by this
definition.

A valid example encoding is
`k(h(x,y))=2*(x+Lx*y)`, `k(v(x,y))=2*(x+Lx*y)+1`, and
`state_key=sum_e b_e*2^k(e)`. An alternative encoding is equally valid with
checked maps. The physical family does not require this particular bit order.

The local derivation gives `Nq=2*Lx*Ly` and full dimension `D=2^Nq`. Storage
for one dense complex128 vector is `16*D` bytes:

| Size | Qubits | D | One vector only |
|---|---:|---:|---:|
| `2 x 2` | 8 | 256 | 4 KiB |
| `2 x 3` | 12 | 4,096 | 64 KiB |
| `3 x 3` | 18 | 262,144 | 4 MiB |
| `3 x 4` | 24 | 16,777,216 | 256 MiB |
| `4 x 4` | 32 | 4,294,967,296 | 64 GiB |

These are exact representation counts, not resource admission or a proposed
run grid. Krylov vectors, retained states, work buffers, and observables add
cost. A different exact representation may have different costs.

The following cases define what a future authoring/consumer demonstration
must show. They are not claimed test outcomes from this increment.

| Case | Correct consumer behavior |
|---|---|
| Reference `2 x 2` physical problem | Resolve 8 edge factors and 4 stars/4 plaquettes. Check the compiled action independently. A complete small spectrum can calibrate coverage without declaring the ground-space size in advance |
| Increase to `2 x 3` | Change the finite instance and resource estimate while preserving the family; full ED remains a meaningful request even when a square-rotation modular route is unavailable |
| Change `hx,hz` | Re-evaluate symmetry/commuting-projector claims against H. Keep the same physical local spaces; do not retain a stabilizer-sector restriction whose commutation has failed |
| Request entanglement | Supply explicit physical regions and reconstruction maps; for fermionic variants also supply the graded reordering. A vector row order alone does not choose a region |
| Obtain only S-compatible evidence for the paired targets | Retain both target interpretations for that discriminator set and request useful extra evidence; do not use a stored expected T to manufacture a measurement |
| Obtain valid discriminating evidence for the alternate target | Retain alternate-target support separately from disagreement with the proposed target, with fresh target/profile checks and post-hoc selection history where applicable |
| Lack coverage, states, or a valid T route | Return the exact unresolved requirement. Existing spectral or S evidence remains available at its own scope |
| Replace X by an undefined symbol or omit boundary action | Stop dependent compilation and identify the missing definition; structural acceptance does not authorize an invented conventional model |

For the square rotation case, the elementary coordinate map
`(x,y)->(-y,x)` induces `h(x,y)->v(-y,x)` and
`v(x,y)->h(-y-1,x)`. It closes on the same standard torus when `Lx=Ly` and
acts on cycles by `[[0,-1],[1,0]]`. These are geometry facts for this example,
not qualification of an S extractor. Projection, leakage, basis interpretation,
and phase conventions still need the selected method's checks. Other S
methods need not require this rotation.

Two additional existing cases prevent the example from defining the whole
contract. The Fibonacci proposal must bind the actual F data, oriented
trivalent supports, outer legs, and complete plaquette action, including the
handling of vertex violations in its stated Hilbert space. The honeycomb
fermion case must preserve charge/filling scope, mode order, hopping phases,
periodic image channels, and statistics-specific reconstruction and purity.
Neither may be filled in from a model name.

## 9. Current contract boundary and next review

The [contract candidate](lattice-model-contract-draft.md) now defines one
executable geometry/local-space/coupling format. Its
[completion map](lattice-model-contract-draft.md#contract-completion-map)
contains only information needed to interpret H. Independent components and
the unified interpreter exercise the square, honeycomb, and ordinary-boson
inputs, together with the existing geometry and numerical-source cases.
See the [consumer review](../reports/lattice-interpreter-consumer-review-2026-09-07.md)
for current hu/xiao source scope and comparison with TeNPy/QuSpin.

The [target-to-lattice walkthrough](examples/pointed-target-study.md) now binds
the paired category evidence, construction coordinates and derived data to
an explicit reference/perturbed candidate and a separate staged request.
Its [review](../reports/category-target-lattice-handoff-2026-09-07.md) distinguishes
the checked pointed ribbon interpretation from general target admission and
keeps missing chiral-response and extraction information explicit.

The inventory above is conditional information for the whole scientific chain,
not a list of mandatory model fields. Proposal/numerical validation owns
Hermiticity, stability, invariance, coverage and low-energy assessment. An
ordinary-boson action need not carry a stability proof to be interpreted.
A chosen invariant sector or cutoff belongs to the calculation request and
retains its relation to the parent operator.

The [first concrete consumer mapping](../reports/lattice-ed-input-conformance-2026-09-07.md)
now executes hu's binary-cell worker with complete matrix comparisons, an
explicit reference-to-worker basis map and scalar conversion. It adds no
mandatory model fields and does not qualify a general ED backend. Review this
bounded handoff alongside the concrete target input and staged request.
Preserve the F3 responsibility split
and full basis transport, including fermion signs; the diagonal ungraded probe
does not qualify that transport. The [v2 release](lattice-model-v2-release.md)
provides the executable physical grammar and authoring checks; automatic
formula conversion and general numerical adapters remain separate work. The
[roadmap](../ROADMAP.md#parallel-category-to-lattice-development) owns the order;
review the actual inputs and generated views rather than a new abstract field
list.
