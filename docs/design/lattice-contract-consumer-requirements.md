# Lattice contract requirements from numerical consumers

**Audience:** model proposers, theory contributors, numerical maintainers, and reviewers
**Status:** requirements inventory; the linked contract draft proposes a format for incremental review
**Purpose:** determine the information connecting lattice proposal to automated ED
**Baseline:** integration `abf4c20d`; numerical fork
`liangdonghu/autoTQFT:hu/lattice-numerics-architecture` at
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`

The [realization protocol](realization-protocol.md) owns the broader scientific
requirements. This document supplies the first detailed consumer inventory,
gap map, target-input cases, and worked handoff. The accompanying
[probe report](../reports/lattice-contract-input-and-consumer-probes-2026-09-04.md)
records actual read-only checks. ED implementation remains with the numerical
workstream. DMRG remains deferred.

The [first contract draft](lattice-model-contract-draft.md) applies this
inventory to a proposed authority choice, initial physical profiles, authoring
template, and finite-instance examples. Its choices remain proposals until
reviewed; this inventory continues to own the broader consumer requirements.

## 1. Proposed scope and readiness questions

Start with explicit two-dimensional local Hamiltonian families whose selected
finite instances admit a finite basis. Exercise ordinary spin/hard-core
tensor products and the existing number-conserving spinless-fermion use case.
Allow interactions on edges, plaquettes, and other explicitly defined local
supports. No translation, U(1), point-group symmetry, commuting-projector
structure, or known phase is universally required.

The full project scope remains broader. Infinite bosonic local spaces with
controlled representation cutoffs, constrained spaces, nontrivial fusion-data
operators, other statistics, and complementary wire/continuum routes need
explicit capability handling. Their absence from an initial executable
profile is an unsupported case, not an invalid physical model.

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

| Input and meaning | Producer/owner and required scope | Consumer checks and missing-input behavior |
|---|---|---|
| Spatial geometry and physical object identities | Model: primitive vectors or another explicit geometry, basis positions, vertex/edge/face identities, incidence, and orientations used by H | Instantiator checks the declared dimension, legal supports, and object identity; an undefined geometry/support is incomplete |
| Finite domain and quotient | Instance: extents or supercell generators, representatives, admissible sizes, open-boundary omissions, and periodic identifications | Check representatives, finite counts, self-collisions, and quotient multiplicities; an unsupported size is not a phase verdict |
| Boundary action on operators | Model/instance: periodic, twisted, spin, fermionic, or other specified gluing, including adjoints and corner compatibility | Compiler checks the full generating algebra and every crossing term; a boundary name alone is insufficient |
| Local degrees of freedom | Model: total assignment to physical objects, ordered local bases, dimensions, statistics, and operator normalization | Basis/compiler checks all factors and actions; edge spins must not become vertex spins; spin and Pauli normalizations remain distinct |
| Coefficients and parameter family | Model plus instance: exact definitions or declared approximations, real/complex domains, units, spatial dependence, selected values, and restrictions | Resolve all expressions and dependencies; reject undefined values and track numerical conversion error separately from physical uncertainty |
| Interaction domains and counting | Model: anchor/displacement rules, ordered support tuples, orientation, channel identity, reverse terms, and once-only adjoint generation | Instantiator preserves channel multiplicity before coefficient aggregation; no deduplication by endpoint set alone |
| Operator meaning | Model/assembly: matrices, generator actions, complete tensor contractions, or another reviewed closed definition | Resolve every symbol, product order, basis/gauge, and support; free text such as `F_fib` or a model nickname does not define an action |
| Imported mathematical data used by H | Assembly: exact F/R/tensor values, index conventions, construction maps, and immutable dependency references when an operator uses them | Reopen the actual inputs and check their use in the operator; a target's S/T table cannot replace the required F data |
| Physical constraints and representation truncation | Model states hard constraints or penalty terms; instance states physical charge/filling; compilation states any approximation/cutoff | Distinguish a different Hilbert space from an exact symmetry block and from an approximation; missing constraint semantics blocks basis construction |
| Nominated symmetries and actions | Model supplies candidates and parameter/boundary conditions; representation selects only established usable reductions | Check complete H covariance and group/sector relations; unavailable or unverified candidates stay unused, and the unreduced option remains valid |
| Canonical-to-implementation maps | Compiler: physical labels to indices, local basis/component order, full or constrained state keys, and reconstruction maps | Check bijections, dimensions, round trips, and physical meaning; a site map is distinct from a many-body state map |
| Fermionic ordering and graded actions | Required for fermionic consumers: ordered modes, monomial order, parity signs, symmetry lifts, and subsystem-reordering convention when used | Check hopping, wrapping, permutations, and reconstructions against an independent small reference; bosonic bit flips do not implement fermion hopping |
| Implementation conformance | Compiler/checker: identity of the physical definition, resolved term/action representation, independent comparison, and checked domain | Residuals of eigenvectors do not prove that the right H was built; a model mismatch blocks use of the affected results |
| Definition and data provenance | All producers: versions/content references for the model and every definition/data dependency actually used | Close the needed dependency graph, including non-Markdown assets; missing bytes mean unavailable input, not permission to reconstruct from a familiar name |

A finite boson occupation cutoff may be a representation approximation or part
of a deliberately different finite model. The author must distinguish them.
For a number-conserving finite-N calculation, the sector may already be finite
without an additional local cutoff. Neither case warrants a universal cutoff
field on every lattice model.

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
| Physical prose | `lattice_contract/hamiltonian_specs/STANDARD.md`, template, local spaces, and geometry definitions are detailed | Connect their semantics to an independently checked executable interpretation; do not mistake heading/reference validation for this check |
| Old local JSON | `harness/contracts/lattice-model.v1.schema.json` and `prototype/lattice_contracts.py` provide a small structural envelope | Operators/selectors/coefficient strings are opaque; finite instances, normalization, and semantic completeness need a stronger reviewed representation |
| Geometry and small periodic systems | The square contract distinguishes anchored edge objects even when endpoints coincide at circumference two | Preserve this through term expansion and aggregation; handle edge/face DOFs and general incidences explicitly |
| Family versus instance | The fork's prose names sizes, parameters, and conditional symmetries | Preserve one model-family identity across a campaign while separately binding each size, parameter point, boundary, and physical sector |
| Snapshot/dependency identity | `lattice_numerics/tools/model_source.jl` captures model prose and directly cited contract documents | Close all definitions and external tensors actually consumed; clarify that a normalized-text hash is not a compiled-H conformance result |
| Symmetry reduction | The standard allows a justified commuting subset; ED stages describe unreduced fallback and complete sector accounting | Keep reduction optional and conditional. Do not demand a maximum symmetry search before defining or solving H |
| Runtime planning | `MethodPlanning.jl` and `Feasibility.jl` organize capabilities, resources, and reconstruction needs | Bind actual model/representation capabilities and measured checks; many ED entries remain specification-only |
| Low-energy evidence | The fork retains coverage, candidate manifolds, state mappings, and follow-up branches | Fix the earlier review's coverage/summary defects before accepting the affected claims; guard Booleans need underlying evidence |
| Local and modular measurements | Detailed stage/workflow contracts expose operator, cut, homology, and transport inputs | Retain conditional requirements and unresolved branches; implementation and qualification remain separate work |
| Theory-to-model relation | Current model topology files are interpretive hints | Bind verified target data, useful construction lineage, actual constructor output, and independent comparison through the existing core contracts |
| Evidence retention | Run transactions already bind output bytes | Adapt cleanup to preserve the raw states, mappings, analyses, and failed attempts required for replay or reanalysis |

The two formats are reconciled at this semantic level in the
[contract draft](lattice-model-contract-draft.md#1-proposed-authority-and-scope).
It proposes normative English mathematical definitions accompanied by a checked
derived finite representation. A normative structured representation with a
generated English view remains an alternative if the worked cases justify it.
Acceptance of the source of truth, translation obligations, and supported
operator vocabulary still requires incremental review.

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

## 9. Decisions prepared for the next review

The [contract draft](lattice-model-contract-draft.md) provides the concrete
proposal for reviewing four bounded choices:

1. The first physical/operator profile, using the cases above to test its
   reach and explicit unsupported cases.
2. The normative authoring representation and how human and AI consumers
   recover the same resolved finite problem.
3. The minimal target-input view, including external origin, construction
   guidance, structure evidence, and missing information.
4. The first cost-staged ED requests, their coverage/quality rules, and the
   evidence returned for intended, alternate, and unresolved interpretations.

The draft's template and examples make these choices reviewable. Confirm or
revise them before selecting the first interpreter/conformance implementation
with the numerical workstream.
