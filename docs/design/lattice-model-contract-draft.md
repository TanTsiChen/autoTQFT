# Lattice model contract draft

**Audience:** human and AI model authors, numerical consumers, and reviewers
**Status:** first concrete proposal for incremental review; not an accepted schema or implemented adapter
**Purpose:** specify an unambiguous physical model and its checked handoff to finite-size numerics
**Basis:** [consumer requirements](lattice-contract-consumer-requirements.md),
[existing assembly and conformance contracts](../THEORY_AND_REALIZATION_CONTRACTS.md#8-lattice-construction-backend-contract),
and the numerical fork at `f76c64bd20ecd3c07d985f71fd58b497d2cf600e`

## 1. Proposed authority and scope

Use an English Markdown document with explicit mathematical definitions,
fixed content sections, and named term tables as the authoritative physical
`HamiltonianSpec`. Bind every definition it uses. Numerical consumers derive
a resolved finite representation from that document and a separate
`HamiltonianInstantiationSpec`. The derived representation is checked against
the physical source and is never a second independently edited definition.

This follows the fork's documentation-centered
[Hamiltonian standard](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/hamiltonian_specs/STANDARD.md).
It also preserves the early local contract's intended lossless numerical
conversion, replacing its opaque operator/selector strings with explicit
scientific obligations. It does not promote a Markdown heading checker to a
semantic verifier or assume that arbitrary mathematical prose is decidable.

An AI may author, interpret, or propose code for a model. Its assertion of
completeness is a proposal. A consumer may proceed automatically only within
a supported interpretation and conformance domain. An unclosed interpretation
remains unresolved. Round-trip bytes establish serialization fidelity;
independent source-to-action checks establish a different proposition.

The first proposed consumer profiles are:

| Profile | Closed definitions a consumer must handle | Boundary |
|---|---|---|
| Finite tensor-product local spaces | Finite ordered bases of any supported dimension, complete local matrices/actions, and finite sums of ordered products | Includes spins, hard-core bosons, edge/face degrees of freedom, mixed local dimensions, and multi-body terms; no known phase or symmetry required |
| Ordered spinless-fermion Fock space | Explicit CAR, mode order, creation/annihilation/number operators, and number-conserving finite products | Requires graded signs; a fixed-number instance is a physical sector with separately checked coverage |

These are proposed domains, not claims about the fork's current capabilities.
The physical contract may also describe constrained spaces, ordinary bosons,
pairing, or F-dependent constructions. An unavailable interpretation or action
adapter means unsupported by that consumer. It does not make the physical
definition invalid. Wire, continuum, and action branches retain their own
physical contracts and can share the evidence responsibilities.

## 2. One physical definition, related scientific inputs

| Existing responsibility | Content and authority |
|---|---|
| `HamiltonianAssemblySpec` | Maps a proposal into the physical definition; records changed conventions, automatic transformations, and review judgments |
| `HamiltonianSpec` | Defines the family, its parameter domain, geometry, local spaces, boundary rules, and H |
| `HamiltonianInstantiationSpec` | Selects a legal finite geometry, values, boundary/twist, and physical sector; it cannot silently change the family |
| `CompilationSpec`, `CompiledHamiltonian` | Bind the selected instance, interpreter/compiler, representation, resolved actions, basis maps, and numeric conversion |
| `ImplementationConformanceSpec/Report` | Bind an independent oracle, comparison domain, actual checks, tolerances where used, failures, and limits |
| Numerical and observation contracts | Own resources, solver controls, requested coverage, cuts/operators/paths, achieved quality, and retained results |
| Target and construction contracts | Supply verified theory, predictions, actual construction maps, and evidence status; guide proposals and tests without supplying measured answers |

These responsibilities do not require a new file or wrapper for each row.
For this review, use separate physical example files so their exact bytes can
be bound independently of changing instances and study plans. A future
combined packaging must define its component boundaries equally clearly.

## 3. Required physical content

Use the [authoring template](lattice-model-authoring-template.md). All content
below is required when it defines H; write an explicit absence when applicable.

| Section | Required meaning |
|---|---|
| Identity and definition status | Stable family label, draft contract revision, author-declared complete/incomplete status, and scope of this declaration |
| Definition dependencies | Selected geometry, local spaces, operator/tensor data, their content-bound references, and which definitions are imported |
| Geometry and legal instances | Physical object labels and positions/incidences; representative domains; exact support tuples; allowed sizes, shapes, and boundary choices |
| Hilbert space and operators | Total assignment of degrees of freedom to objects, ordered bases, statistics, complete operator actions/adjoints, hard constraints, and normalization |
| Parameters and boundary rules | All scalars/functions with domains and units; coordinate quotient/open omissions; full boundary action on generators and adjoints; corner compatibility |
| Hamiltonian terms and Hermiticity | Stable term IDs, coefficients, anchor/channel domains, ordered supports/products, multiplicities, orientation, and explicit adjoint rule; derivation of Hermiticity |
| Nominated symmetries | Explicitly scoped candidate universe, actions, parameter/boundary conditions, evidence status, and unresolved cases |
| Missing definitions | Every unresolved physical dependency and its affected terms; optional symmetry/extraction gaps listed separately |

An ordinary local region is a set of physical degrees of freedom. It is chosen
by an observation request, not by this model document. A fermionic mode order
or constrained-basis map supplies the additional representation information
needed to use that same physical region.

### Closed dependencies

A model can import a complete shared definition or define a new object inline.
Inline definitions use their own names and cannot redefine an imported object.
This relaxes the fork's requirement to publish a library entry before every
new proposal; reusable definitions can move into a shared library when a real
second use justifies it. The meaning and provenance must survive that move.

At a frozen handoff, references identify retained bytes and the selected
definition, using existing content-reference conventions. A branch name,
model nickname, URL, or section title alone is not an immutable dependency.
Retain the transitive closure actually used, including F/tensor assets, not
only directly cited Markdown. An unavailable dependency blocks its use.
An external source citation documents origin; it does not authenticate absent
data or establish a mathematical relation.

Exact source-byte identity is distinct from Hamiltonian equivalence. A prose
edit changes that binding; no model-equivalence or semantic-hash engine is
introduced here. An assembly record can explain a reviewed relation between
versions without inventing identity from a matching title.

### Term semantics

Each anchor/channel occurrence contributes exactly the declared monomial and
any explicitly requested adjoint. Product order is mathematical left to right;
action on a ket is rightmost first. Boundary reduction acts on every affected
generator and conjugates phases for adjoints before coefficient aggregation.
Do not sort fermionic factors without the corresponding algebraic signs.

The physical identity of an edge or periodic image channel is not merely its
endpoint set. Preserve anchor, channel, winding, and orientation through
expansion; small circumferences may produce coincident endpoints with distinct
contributions. Either exclude a self-collision by a stated size restriction or
give the local product/multiplicity rule for it. Record zero coefficients and
cancellations in term accounting even when zero actions are omitted.

For a full tensor-product Hilbert space with finite vertex penalties, an
F-dependent plaquette term must define its action on vertex-violating states
as well as on admissible fusion states. Choosing a hard-constrained space is a
different physical definition unless a separately justified equivalence applies.

### Symmetry scope

Retain the fork's candidate statuses `PRESERVED`, `BROKEN`, `CONDITIONAL`,
`NOT_AVAILABLE`, and `UNRESOLVED`, together with their actions and reasons.
An author-provided proof or classification must retain its checking status.
The chosen universe may be empty. Unexamined symmetries are not declared broken.

A usable reduction needs checked covariance of the actual H and finite
boundary, representation/group relations, and sector/reconstruction maps.
The commuting subset is selected by the numerical representation. Neither
maximum-symmetry discovery nor maximal sectorization is a model prerequisite.
Antiunitary operations are not ordinary simultaneous eigenvalue labels.

## 4. Finite instance and resolved consumer view

An instance specifies the family reference, size/shape, every selected
parameter and twist, physical constraints/charge sector, and any family choice
needed to fix H. It has no unspecified defaults. Check admissibility before
enumerating the basis. A fixed charge is not evidence that this sector contains
the ground state of the unconstrained problem.

The derived view should expose the following information. These field names
are proposed vocabulary, not a new registered JSON schema:

| Derived content | Required accounting |
|---|---|
| Input binding | Exact family/dependency and instance references, interpreter/compiler identity, and source locations for definitions used |
| Physical objects and factors | Complete IDs or a checked finite enumerator, incidences/coordinates, local-space assignments, and any hard constraints |
| Operators and scalars | Closed local actions/graded rules, basis/gauge, exact values or declared numerical approximations and conversion error |
| Term occurrences | Source term ID, anchor/channel, pre-quotient ordered support, wrap data, boundary action, resolved coefficient and ordered factors, and adjoint origin |
| Aggregated action | Algebraically justified aggregation map from occurrences; retained counts of combined, zero, and cancelled contributions |
| Basis and reductions | Exact dimension or justified bound, canonical state keys, implementation row order, encoding/decoding/reconstruction, sector coverage, and any approximation |
| Conformance result | Actual comparison inputs, independent reference, checked scope, observed discrepancies, and unresolved requirements |

Large views may use deterministic finite enumerators and replayable counting
checks rather than materializing every row. No sampled or capped list may be
presented as complete. Preserve complete expansion rules and make individual
occurrences inspectable. A compressed action and its transpose/adjoint must
obey the same physical definition.

One illustrative resolved occurrence is:

```json
{
  "source_term": "star",
  "anchor": [0, 0],
  "channel": "vertex",
  "coefficient": {"real": "-1", "imaginary": "0"},
  "factors_left_to_right": [["X", "h(0,0)"], ["X", "h(1,0)"], ["X", "v(0,0)"], ["X", "v(0,1)"]],
  "adjoint_origin": "none"
}
```

This is one row for the `2 x 2` example, not a complete compiled artifact.
Its boundary wraps and source binding belong to the surrounding derived view.
The scalar strings shown are exact rational literals in this illustration;
they do not authorize evaluating arbitrary source strings as executable code.

## 5. Checks and returns

| Boundary | What must be established | Return when it is not established |
|---|---|---|
| Authoring structure | Required content and references are present | Missing content; no claim of semantic completeness |
| Physical interpretation | Every defining symbol/action/domain closes and the chosen instance is legal | Incomplete, inconsistent, or unsupported interpretation with the exact affected definition |
| Instance conformance | Resolved action matches the source under the selected independent comparison | Mismatch or unestablished conformance; no physical phase conclusion |
| Numerical readiness | Applicable representation, basis/sector checks, resource estimate, and solver plan | Unsupported capability or resource deferral |
| Achieved numerical quality | Coverage, residuals, orthogonality, state reconstruction, and method-specific checks | Unresolved numerical evidence, preserving usable narrower outputs |
| Scientific assessment | Declared measurements, errors, alternatives, and selection history support a scoped proposition | Intended-target support/counterevidence, alternate-target support, or unresolved interpretation as warranted |

For small instances, independent dense/local-action references are useful
conformance controls. Larger instances can use justified local or symbolic
checks plus a qualified compilation domain. A small reference comparison
alone does not qualify arbitrary sizes, new interactions, or a generated
compiler. Tests using the same mistaken term generator twice do not establish
independence. Eigenvector residuals are downstream of this boundary.

An executable change in H, boundary, physical constraint, interpretation,
basis map, or compiler invalidates reuse wherever it changes the bound
proposition. Reuse compatible retained results only at their established scope.
Changing the intended target does not change the independently defined H.

## 6. Staged study and theory handoff

The first study request selects affordable instances, spectral coverage,
retained states, and applicable local questions. After actual quality checks,
further requests address unresolved alternatives at stated additional cost.
No expected degeneracy, S, or T may select a favorable state prefix or fill
in an observation. Missing coverage is not refutation. A resource stop is not
a failed physical candidate.

S/T requests add their own oriented cycles, cuts, microscopic actions or
deformation paths, endpoint identifications, phase conventions, and quality
checks from the [consumer inventory](lattice-contract-consumer-requirements.md#5-observations-determine-additional-requirements).
A spatial index bijection alone provides none of this applicability evidence.
U(1) flux transport and a spatial mapping-class action require different
interpretations even when both use Hamiltonian paths.

Use existing public retained-category readers to bind complete mathematical
evidence and the required TQFT structures. Proposal guidance may include
construction/group/representation data, F/R tensors, controlled limits,
mechanisms, seeds, predictions, and missing information. Mark their evidence
status and the constructor's actual output. For example, a fusion input to a
string-net constructor and its center-valued target are different subjects.
Native and verified external inputs share this boundary while retaining origin.

The same model may have several target or mechanism companions, or none.
Alternate-TQFT interpretation uses its own valid target/profile and positive
evidence; disagreement with the original target is not enough. Preserve
unknown alternatives and post-selection history. The small paired inputs in
the [input report](../reports/lattice-contract-input-and-consumer-probes-2026-09-04.md)
can test this distinction without new-category production or a new database.

## 7. Compatibility and review boundary

| Earlier or fork design | Treatment in this proposal |
|---|---|
| Early `HamiltonianSpec`/assembly/instantiation/conformance separation | Reused directly; no parallel core artifact family |
| Early local JSON and lossless-conversion intent | Retained as a historical structural envelope; no automatic migration or reinterpretation of opaque strings |
| hu's physical Markdown standard and local-space conventions | Main authoring reference; complete boundary actions, normalizations, signs, and multiplicities preserved |
| hu's shared-library-only definitions | Inline complete definitions also permitted, with explicit identity and later content binding |
| hu's required symmetry headings | Content reorganized into scoped nominations and separate numerical reduction; no exhaustive search or maximum set required |
| hu's snapshot and `resolved_terms` action stage | Reuse intended; transitive non-Markdown data, source-to-action checks, and retained evidence need adaptation |
| Current theory internals | No new dependency; immutable public evidence is the input boundary |

This draft and its examples are not drop-in inputs to hu's current heading
checker. Adoption requires a deliberate template/checker mapping, not merely
changing the heading list. Existing fork model files remain valid in their
own standard; any conversion must preserve their physical meaning.

The [edge-qubit](examples/edge-qubit-family.md) and
[fermion](examples/spinless-fermion-family.md) definitions instantiate the
template. Their [finite-instance walkthrough](../reports/lattice-contract-draft-walkthrough-2026-09-04.md)
records the proposed requests, actual manual action comparisons, and a
mutation-control blind spot.

The review should first confirm the authority choice and physical scope using
these examples. Then select the smallest executable interpreter
and conformance boundary with the numerical maintainer. A serialization schema
or shared operator library follows that accepted boundary; neither is assumed
implemented by this draft.
