# Category input for realization proposals

This increment makes complete retained category data available to a human or
LLM lattice proposer without depending on the two selected records in the
[pointed target walkthrough](examples/pointed-target-study.md). It implements
the first handoff in the [realization design](realization-protocol.md), using
the existing theory evidence owner. The output layout is a development view,
not a newly registered scientific contract or an admission record.

## Supported input and public boundary

`autotqft.realization.category_input.export_category_input(retained_root)`
calls `autotqft.evidence.finite_symmetry.reopen` and then
`inspect_retained_result`. It accepts the complete scalar braided results
supported by that reader, including its v2 and v3 storage formats. No category
name, selected target, proposal method or two-record allowlist is used by the
exporter. The reader's existing domain restrictions still apply.

The call checks recorded complete-presentation, proof and identity joins. It
does not execute a new independent verifier. Missing or changed evidence
causes the read to fail; it never produces a negative category verdict or a
partial successful export. The original retained root is read-only; the CLI
rejects output inside it, including through a directory symlink.

The exported JSON contains:

| Field | Content and purpose |
| --- | --- |
| `retained_result_reference` | Existing path-free binding to the original terminal bytes. |
| `retained_result` | Full original result document, including the scoped braided identity, constructor route, proof references and recorded artifact inventory. |
| `source_candidate` | Full original candidate, preserving method labels and declared origin. |
| `source_parameter` | Full exact construction parameter; no reduction to a family name. |
| `complete_presentation` | All original N/F/R data and presentation metadata, including exact algebraic-root choices. |
| `presentation_summary` | Rank, ordered labels, unit and stored coordinate counts for quick inspection. Counts include stored coordinates, not omitted strict-unit entries. |
| `presentation_conventions` | Meanings of the stored coordinates and their normalization; construction coordinates do not impose microscopic symmetry. |
| `physical_interpretation` | Explicitly unassessed by this exporter; the checks required for the selected study belong to the target interpretation. |

The JSON view embeds the three category input documents losslessly. The
Markdown view includes a concise summary and the same complete JSON, so its
readable claims can be checked against the actual input. Original references
bind original bytes, not Markdown or newly pretty-printed JSON. Keep the
retained root to resolve the proof, identity and construction artifacts: the
export is not a standalone evidence archive. Larger data may later need an
indexed, reference-based view when an actual consumer demonstrates that need.

## Proposed construction-information handoff

This section is an interface proposal for review, not implemented output or a
new category acceptance profile. Extend the existing public readers,
`export_category_input`, and `prepare_lattice_task`. The category proposer and
the lattice proposer remain separate roles. Theory owns mathematical data and
its scoped checks; full-chain integration assembles the lattice proposer task.

### Information requested from theory

| Information | Required delivery when available | Consumer purpose |
| --- | --- | --- |
| Exact object and proof scope | The complete original presentation, its reference and verifier profile/outcome; distinguish fusion N/F from braided N/F/R. Preserve the original identity domain. | Establish which mathematical object is actually available. The full-chain task separately assigns its role as a target or construction input. |
| Basis and arithmetic conventions | Fusion-space dimensions and ordered bases, F/R input/output ordering, unit/dual conventions, exact coefficient embedding and conjugation, and any supplied basis/gauge maps. | Assemble expressions without guessing label order, treating a nonorthonormal basis as orthonormal, or changing algebraic roots. Reuse existing presentation metadata and exact-value encodings. |
| Construction data | Original parameters, group definitions and their mathematical roles, label maps, applicable cocycles/bicharacters/representations/gradings, and recorded source/ruleset/construction artifacts. | Expose usable algebraic structure rather than only a family name. Do not require a structure the producing route did not construct. |
| Physical-structure witnesses | Available positive fusion-space metrics, compatible F/R isometry checks, supplied duality/pivotal/ribbon structure and exact mappings to this presentation. | Supply premises to the separately owned physical interpretation. A positive pentagon result does not automatically check a metric or a chosen ribbon structure. |
| Construction relations | Existing exact data and scoped checks for a center, extension, stacking, gauging, condensation, or equivalence relation, including its actual input and output objects. | Let the lattice proposer investigate a construction with explicit premises. A source-to-N/F materialization record is not a target-to-lattice realization theorem. |

The immediate requirement is to export existing information faithfully and
report availability. It does not require finding a metric, center, cocycle,
condensable algebra or equivalence for every category. Absence means no such
data was supplied; a failed supplied witness does not prove that another
witness cannot exist. Speculative construction ideas remain research notes
with their sources, separate from checked mathematical relations.

For a matrix presentation, a metric witness must expose the actual matrices or
an exact, mechanically defined recipe for every fusion space. For example,
identity matrices with dimensions fixed by every nonzero N entry are a
checkable recipe. A standalone `compatible_unitarity: true` is insufficient.
Bind the witness and its original check to the exact presentation, including
its basis. Reusing a scoped result requires its recorded premises; exporting
it must not launch a fresh source replay or silently upgrade its authority.

### Minimal output arrangement

Keep the existing `category.json`, separate `interpretation.json` and ordinary
task resource mechanism. Add an optional `construction-context.json` reference
resource when a selected route can supply it. Its proposed small index has:

- `subject`: the existing reference to the exact complete presentation;
- `structures`: typed mathematical data with source and check references; and
- `relations`: references to existing construction/equivalence claims or
  scoped derivations, preserving their own subjects and outcomes.

Use the existing `scientific-artifact-reference@v1` fields and artifact
readers; do not invent a second digest, receipt or scientific-authority system.
Larger data remains in referenced resources. The prepared task must include
the referenced bytes it advertises as readable, with exact dependency links
and the existing pagination. A checksum or successful read proves neither a
construction identity nor a physical interpretation. A readable summary is
generated from the same data and displays the role, map and check scope.
Checks bind the exact structure/witness data and presentation separately from
the index that lists their reports, avoiding circular evidence references.

References to constructor rules and current presentation data must remain
separate: a constructor may define a different gauge or label order. Supply
the intervening map when one is known. Keep multiple construction lineages
with their own mappings and evidence, rather than selecting one by family
name or scientific outcome. Additional structures discovered after category
lane search or external import use the same handoff.

The following is a proposed structure entry for the existing V4 quadratic
example. Reference values are abbreviated; this is not a valid emitted
artifact or a claim that a new check has been registered.

```json
{
  "kind": "finite_abelian_group",
  "role": "fusion_labels",
  "data": {
    "cyclic_orders": [2, 2],
    "label_coordinates": {
      "0": [0, 0],
      "e1": [1, 0],
      "e2": [0, 1],
      "e12": [1, 1]
    }
  },
  "sources": ["<original-parameter-reference>", "<construction-reference>"],
  "checks": []
}
```

For this first proposed kind/role, `cyclic_orders` defines componentwise
addition modulo the positive integer orders. The coordinate map must be a
bijection from all presentation labels onto that finite group, send the unit
to zero, and satisfy every complete fusion coefficient:

```text
N[a,b,c] = 1 if coordinate(c) = coordinate(a) + coordinate(b), else 0.
```

The exact original p/q parameters and complete F/R remain in their existing
artifacts. The group entry alone does not certify a particular associator or
braiding. Empty `checks` supplies no qualification. A different role, such as
a subgroup of invertible objects or a grading, needs its own precise map and
predicate; it cannot inherit the all-label condition above. Unknown kinds
remain uninterpreted references until their consumer is implemented.

### Public reading and scientific boundaries

Theory should expose two bounded read operations through the existing owner:
inspect a retained result and its available construction/structure references,
then read a referenced artifact from that recorded result or an explicitly
supplied, subject-bound supplement. Reuse the public inspector and the
recorded-execution artifact access already present where possible. These
operations must not run a constructor, verifier, source replay or LLM, and
must not require downstream code to import private theory algorithms.

Missing advertised bytes are a handoff error. Optional material not supplied
does not invalidate the category. New supplementary results may be retained
separately with exact subject references; do not add files to an immutable
historical result whose reader binds its original inventory. Generated
research programs remain under the existing execution/adoption boundary.

The complete scalar braided route is the first delivery. A subsequent matrix
or fusion-only delivery uses its own qualified public reader and preserves
its actual proof scope; it must not fabricate finite-symmetry parameters or
braiding to fit the current exporter. In particular, a unitary fusion category
A may inform a string-net construction whose bulk excitations form Z(A).
It does not thereby supply the target braided category or an equivalence to
it; those are additional output and correspondence obligations. See
[Hu, Geer and Wu](https://arxiv.org/abs/1502.03433).

`tqft_interpretation` continues to own applicable conditional predictions,
including dimensions, modular data, genus counts and entropy constants. The
theory delivery supplies its mathematical premises instead of a duplicate
prediction engine. Available physical-structure checks and derived predictions
have distinct scopes. No construction supplement imposes a microscopic symmetry,
an exactly soluble parent, a lattice geometry or a numerical allocation.
Fusion-space metrics do not themselves specify physical onsite Hilbert spaces;
that microscopic choice belongs to the lattice proposer.
Construction data and target predictions remain outside the physical lattice
contract and the blind numerical task, including its indirect references.

### First delivery and acceptance checks

First expose the already retained scalar construction artifacts and qualify
the V4 group-to-label entry above. Next expose any existing exact matrix basis
and metric witnesses through their actual theory owner; consume a completed
fusion-only input as a construction input only when its task and checks are
defined. Additional relation kinds follow an actual scientific use, not an
up-front universal registry.

Receiving checks must cover original-byte preservation, complete readable
dependencies, label/gauge changes, a deliberately wrong group map, absent
optional material, missing advertised artifacts, wrong-subject checks,
fusion-only versus braided scope, and denial of access from numerical roles.
An export/reopen control forbids native computation. Mathematical qualification
checks the specific relation being added; it does not repeat complete category
verification merely to transport already retained evidence.

## Category evidence is not yet a physical target

Coherent N/F/R and a scoped braided identity are useful proposal input. They
do not alone select a unitary ribbon interpretation, a bosonic or spin TQFT,
an absolute chiral response, or a microscopic realization. The generic export
does not derive S/T, dimensions, entropy constants or ground-space counts.
Its unassessed status is not a claim that the required structures do not
exist or that no realization is possible.

The live [`tqft_interpretation`](../../prototype/autotqft/realization/tqft_interpretation.py)
consumer supplies two bounded profiles through `interpret_retained_category`.
`strict-pointed-v4-positive-ribbon@v1` retains its F=1/sign-braiding scope and
historical output. `pointed-v4-fourth-root-positive-ribbon@v1` also accepts
nontrivial associators when every supplied F/R coefficient is an exact fourth
root of unity. Both infer V4 fusion from the complete tensor, preserve the
supplied gauge and label order, check positive ribbon applicability,
transparent objects and exact modular consistency, and select no construction
by category name or parameter code.

Coherent N/F/R remains the category verifier's prerequisite. The interpreter
does not add a second pentagon/hexagon verifier. For the extended pointed
profile, unit-modulus scalar F/R gives the orthonormal unitary structure; the
canonical positive spherical structure has dimensions one and twist R(a,a).
Nontrivial associators require compatible rigidity phases, so evaluation and
coevaluation cannot all be asserted to equal one. R itself need not be a
bicharacter; its monodromy is the pairing used for S. These facts use
[EGNO, Sections 8.4, 8.15 and Proposition 9.5.1](https://math.mit.edu/~etingof/egnobookfinal.pdf).

The separate interpretation preserves the supplied label order and derives
dimensions, fusion and duals, normalized S, twists and topological T, the Gauss
sum, central charge modulo eight, closed-surface ground-space predictions,
the conditional entropy constant and Lagrangian subgroups in this profile.
Absolute central charge remains unset. The T matrix omits an absolute framing
phase. Surface counts do not assert exact finite-lattice degeneracy, and the
entropy constant retains state, region and scale requirements. None of these
data chooses a microscopic Hamiltonian or a numerical state-count allocation.

The extended profile preserves imaginary phases as the original exact indexed
roots of x²+1. Other coefficient gauges/profiles return `unsupported`; this
does not test whether a suitable equivalent unitary gauge exists. Failure of a checked
modularity premise returns `inapplicable`. Neither changes retained category
validity or proves that no realization exists. The selected category program
already restricts its eight matrix points to nondegenerate braiding; transparent
presentations are mathematical boundary controls, not outputs of that stratum.
The broader quadratic constructor can also produce coherent presentations
with transparent objects; their complete verification does not make them modular.
Broader interpretation needs a concrete profile and qualification. Target
predictions, study settings and assessments remain outside `lattice-model@v2`
and outside blind numerical input.

Complete matrix presentations, F-only categories and external-native records
need their own compatible public read boundaries. Do not coerce them into
finite-symmetry parameters to make this exporter accept them. In particular,
external field validation alone must not become complete N/F/R qualification,
and an imported record must retain its external provenance. These interfaces
can be added independently of high-rank category production; no new discovery
or full external-database census is required for development targets.

## Category-program output to a proposal task

[`category_handoff.inspect_category_run`](../../prototype/autotqft/realization/category_handoff.py)
reads the existing category worker ledger and reopens every recorded positive
through the public exporter. It checks proposal bytes, candidate ID, validation
ordinal, retained result and qualified identity against each other. The view
preserves malformed proposal slots, all recorded validation outcomes and tool
errors without tracebacks. A supplied DSH manifest adds policy-denied requests.
The worker ledger remains an operational snapshot, not category validity or a
guarantee that a still-running producer has finished.

The category `validate` tool also returns `identity_comparison` immediately:
`first_observed`, `duplicate` or `not_computed`, with earlier matching validation
ordinals and the explicit same-run/domain scope. The category proposer can act
on this feedback before its session ends. Identity equality is read from existing
qualified identities; there is no new equivalence algorithm or novelty claim.

`prepare_category_run_task` requires an explicit validation ordinal, then uses
the existing lattice-task writer and the selected interpretation profile:

| Result | Consequence |
| --- | --- |
| `proposal_input_ready` | A fresh task contains the complete category, research brief, checked interpretation, full recorded category feedback and existing lattice authoring references. |
| `category_not_ready` | The selected validation is unresolved, unsupported or rejected; preserve that outcome and create no task. |
| `interpretation_unavailable` | The selected category remains verified, but this profile cannot supply the requested physical interpretation; retain the separate reason and create no task. |
| Inconsistent or missing source/evidence | Reject the handoff as an integrity/input failure, without a category nonexistence conclusion. |

A duplicate category can still supply a valid known target. No first-positive
or favorable-category selection is implicit. Outputs must be outside the
source run; handoff and input preparation launch no verifier process, LLM or
eigensolver. The same `lattice_task` API also accepts an explicit
`interpretation_profile` for direct retained-root use; a supplied interpretation
file and automatic profile cannot be selected together. See the
[operating commands](../INSTALL_AND_OPERATE.md#category-program-handoff).

## Proposal and assembly consumer

The [LLM-driven lattice proposer design draft](lattice-proposer.md) describes
research, model generation, checks and feedback on top of this handoff, including the
reviewed DSH capability gaps. It does not change this export or freeze a
proposal schema.

`autotqft.realization.proposal.prepare_proposal` implements a small reviewable
view of the existing `HamiltonianProposal` and `HamiltonianAssemblySpec`
responsibilities. It takes a lattice-model file, a source formula/definition
file, a declared method and assembly notes. An optional retained category is
read through the public exporter; an optional construction relation remains
explicitly unverified. The result binds both input files, preserves the source
text, renders the interpreted model, and records the finite instance and the
remaining checks. Retain the bound physical file alongside this view; source
prose and notes never add Hamiltonian semantics. A model can be prepared and
computed without a target.

Successful interpretation means that the structured model has mechanical
meaning. It does not prove fidelity to an arbitrary source formula, Hermiticity,
an imposed symmetry, an effective-model approximation, or a realization claim.
Those require separate checks. The view does not implement automatic formula
translation and does not introduce new physical-model fields or a registered
proposal schema.

This view contains target data and proposal context. It belongs to the lattice
proposer and target-aware comparison roles, never the numerical agent. The
[agent boundary](realization-protocol.md#agent-roles-and-information-boundaries)
uses the [physical input exporter](numerical-input.md) for the model definition,
with separate access controls for metadata and indirect references.
Numerical planning and initial analysis use
that physical view and a numerical policy, without access to this export.

The [executed reference study](../reports/full-chain-reference-study-2026-09-08.md)
is a bounded second consumer: it reuses the existing positive pointed
interpretation, chooses a construction by its actual complete N/F/R output,
instantiates the existing edge-qubit definition and compares all columns with
an independent coordinate/Pauli formula. Failure to match the construction
does not imply nonrealizability. Reference, perturbation and product-control
roles are preserved; their finite numerical outcomes cannot extend the
reference construction's theorem to a parameter region.

The blind numerical agent binds the physical candidate to a capable consumer
and a cost-staged study: physical-definition checks first, low-lying spectrum and ground-space
splitting/isolation across feasible sizes and geometries next, followed by
selected discriminating measurements. S/T applicability, entropy region/state
requirements and alternative TQFT hypotheses retain their existing owners in
the [consumer requirements](lattice-contract-consumer-requirements.md).
Failure, unavailable capability and inconclusive evidence remain distinct
from a physical refutation. Complete spectra and scoped feedback now execute
in that reference study; general model proposal, normalization, numerical
adaptation and effective-model analysis remain incremental work.

Commands and focused validation are in
[Install and operate](../INSTALL_AND_OPERATE.md#category-input-for-realization-proposals).
