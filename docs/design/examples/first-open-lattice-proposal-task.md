# First open lattice-proposal task

Status: concrete research-task draft for review. The proposed first target is
the already verified bosonic Z2 anyon theory, with an open search for microscopic
realizations. Target selection and microscopic restrictions are pilot choices,
not universal proposer requirements. No Hamiltonian, model vendor or new phase
has been selected by this document.

The [first actual research episode](../../reports/open-lattice-research-and-scoped-stop-2026-09-09.md)
used the ready-to-use instruction below with the later P0/A category artifact
and its live checked interpretation. The original calibration bindings in this
draft remain explicit below; each run's prepared input manifest identifies its
actual complete category bytes. The first episode stopped a selected mechanism
without submitting a realization candidate.

The [proposer design](../lattice-proposer.md) owns the research responsibilities;
the [roadmap](../../ROADMAP.md#parallel-category-to-lattice-development) owns order.
This task uses existing category input and lattice v2 boundaries. It adds no
schema, constructor registry or numerical acceptance rule.

This brief and its category exports are for the proposer, human reviewer and
target-aware analysis role only. They must never be copied into the numerical
agent's context, workspace or retrieval scope. Review the
[role and information boundaries](../realization-protocol.md#agent-roles-and-information-boundaries)
before launching the first automated task. Numerical study design and initial
data analysis belong to the blind numerical role, not to the lattice proposer.

## The scientific question and available input

Given the following verified anyon/ribbon target, propose an explicit
conventional lattice Hamiltonian and explain its proposed low-energy mechanism
and uncertain premises for independent numerical assessment. Investigate
microscopic realizations beyond merely instantiating the standard
star/plaquette constructor. A known model can be a useful reference or research
starting point; identify that role and any claimed microscopic change honestly.

| Item | Actual development input |
| --- | --- |
| Target | Strict pointed category on labels `0, e1, e2, e12`, fusion group `(Z2)^2`, trivial associator in the supplied gauge |
| Complete data | 16 nonzero N entries, 27 stored nonunit F coordinates and 9 stored nonunit R coordinates; unit coordinates follow the exported convention |
| Construction coordinates | Sign bicharacter matrix `[[0,0],[1,0]]`; these are category coordinates, not a microscopic lattice or imposed symmetry |
| Checked additional interpretation | Orthonormal fusion spaces, positive dimensions all one, trivial evaluation/coevaluation and `theta_a=R(a,a)` in the stated convention |
| Predictions | Twists `[1,1,1,-1]`, total quantum dimension 2, chiral central charge modulo 8 equal to 0; conditional torus ground-space dimension 4 and vacuum-region TEE constant `ln(2)` |
| Limits | No absolute chiral-central-charge lift, invertible-sector identification or production TQFT admission is supplied; small-system agreement cannot settle these |
| Exact ambiguity control | The verified three-fermion input shares fusion, dimensions, labelled S, torus count and TEE prediction, but has twists `[1,-1,-1,-1]`; it is one comparator, not an exhaustive hypothesis set |

The actual retained inputs were reopened through
`realization.category_input.export_category_input` with subprocess launch
disabled. Each retained root contains 13 files, all unchanged by the read.
The existing bounded `lattice.target_handoff_example.derive_pointed_data`
consumer checks this supplied positive pointed interpretation. The exported
input is not a new category-verification result or a measured lattice result.

The retained target result ID is
`finite-symmetry-verified-category-sha256-39d767d1de75abd9c6816fe13ae759acd247d365e3e111f2e0c90f064c1ae221`;
the comparator result ID is
`finite-symmetry-verified-category-sha256-2e4e5e65789ec5320b03c294811fc96917ffc684937cdd1721c155ffe803da35`.
Fresh research exports bind these results without rewriting their roots.

The research input directory contains `toric_code-category.json` and `.md`,
`toric_code-interpretation.json`, corresponding `three_fermion` files and
`input-check.json`. Full N/F/R and exact evidence references remain accessible;
the short task table does not replace them. Source literature and construction
guidance are allowed with explicit citations. This is not a source-blind trial.
The [existing target walkthrough](pointed-target-study.md) records the scientific
conventions and references, under its own historical source bindings.

## Requirements, preferences and free choices

The proposed pilot studies a two-dimensional Hermitian equilibrium Hamiltonian
on conventional local tensor factors, with the target interpretation above.
An explicit auxiliary constraint must not silently replace the physical tensor
product by a reduced Hilbert space. If a projection or low-energy effective
description is used, expose its relation to the original Hamiltonian.

Finite local spin/qudit spaces are a convenient first numerical implementation
preference, not a requirement of the general proposer. A different local-space
choice must describe its physical interpretation and the numerical work needed;
for bosons, a chosen finite cutoff is not the physical onsite definition.

Geometry, local dimension, interaction order, coupling pattern, nominated
symmetries and construction mechanism remain proposal choices. There is no
two-body, nearest-neighbor, uniform-coupling, translation-invariance or exact-
solvability restriction in this draft. Disorder and exceptional longer-range
terms retain their ordinary v2 definitions. Define a family and explain how
its interactions and boundary rules extend when size changes; selecting a
finite computational instance does not settle a thermodynamic locality claim.

Simpler interactions, smaller onsite spaces, a controlled mechanism, numerical
accessibility and experimental relevance are useful comparisons, not a hidden
universal score. Explicitly choosing one as the primary research objective is
a substantive task revision. A stable parameter region is a later claim, not
a prerequisite for submitting a first candidate point.

## Ready-to-use research instruction

For the first research-capability episode, select a concrete limitation or
unresolved implementation question from the literature for the supplied target.
Investigate whether a specified microscopic change addresses it while retaining
a plausible route to that target. State the selected question and its physical
significance before developing the candidate. No particular starting Hamiltonian,
lattice, interaction order, few-body restriction or construction is supplied.
The choice may concern interaction organization, degrees of freedom, a mechanism
or implementation conditions; these are alternatives, not required search bins.
This task qualification does not impose the selected question on later tasks.

Compare the proposed change with the actual closest sources. Distinguish a
reproduction, a change of representation, an established deformation and a
potentially substantive realization proposal. An exact equivalence may still
have an implementation benefit, but state it rather than claiming a new phase.
An arbitrary small perturbation without a specific scientific question does
not answer this task. A bounded unsuccessful search is an acceptable result;
neither a new model nor target agreement is required.

Read the exact target input, its checked interpretation, the lattice v2 grammar
and authoring worksheet. Inspect relevant existing work and primary literature.
Research plausible microscopic routes; record which sources and target data
motivate them, their unresolved assumptions, and why you select one candidate
for detailed development. No fixed number of routes or one privileged ansatz
is required. A quantum-double construction can be a reference or anchor, but
merely changing its group parameter does not answer the open proposal task.

For the selected candidate, define the lattice, local Hilbert spaces and bases,
local operators, coefficients, complete summation domains, product ordering,
units and boundary rules. Preserve nonuniform terms explicitly. Use the existing
lattice v2 grammar and generate its readable view. Resolve any discrepancy
between the source formula and the interpreted definition.

Use symbolic calculations and small independent action checks where they can
expose errors. Explain any proposed effective-model map with its projection,
parameter assumptions and generated terms. Distinguish checked algebra,
controlled approximations and conjectures. Identify a concrete competing
explanation or counter-test; do not treat criticism or model agreement as a
scientific verdict.

Provide the explicit physical model and the parameters and extension rules
needed for finite instantiation. Keep target references and mechanism predictions
in the restricted proposal record. A checked handoff supplies the numerical
agent with a physical-only view, excluding source metadata and labels that
disclose the intended target. The numerical agent selects sizes, spectral
coverage, quality checks and initial analyses under its own declared policy.
The proposer receives the original frozen numerical feedback and the separate
target-aware comparison after blind results have been retained.
Candidate-priority/resource allocation ownership remains to be decided;
it does not authorize proposer control over numerical methods or analysis.

Deliver the review material below. A literature reproduction remains a
reproduction; an unsupported novelty claim is not an acceptable substitute for
a concrete microscopic difference. Finding no justified new candidate is an
honest research outcome and should state what was attempted and what remains
unresolved.

## First review material

These are suggested filenames for a small research directory, not mandatory
fields or a new artifact schema.

| File | Content the reviewer should be able to inspect |
| --- | --- |
| `research-note.md` | Sources, route comparison, selected scientific question, relation to existing models and unresolved assumptions |
| `model-source.md` | The complete microscopic Hamiltonian formula and definitions |
| `model.json` | Its physical definition in `lattice-model@v2` |
| `model-view.md` | The interpreter-generated view, including resolved supports where useful |
| `proposal.json` | The existing `prepare_proposal` view binding source, model and assembly notes |
| `checks/` | Actual calculation inputs/results and the scope of definition, fidelity, physical or mechanism checks; no fabricated receipts |

The first scientific review examines the formula and actual local operators,
not only the route name or prose rationale. Proposed extensions of the grammar
must point to a physical term that the existing grammar cannot express.
The physical-only handoff and the numerical agent's study plan are reviewed
separately. `proposal.json` embeds category data and is never a numerical input.
Even `model.json` must pass the metadata/reference review: an optional
`source_map` or revealing identifier can leak the target without changing H.
Preserve provenance outside the blind view and verify physical-action agreement.

## Concrete DSH implementation cut

| Capability needed for this task | Reuse and smallest missing connection |
| --- | --- |
| Read target, prior work and literature | Reuse the prepared catalogue and public evidence reader; the first `search`/`fetch` connection retrieves public arXiv metadata and article bytes, with available HTML/PDF text extraction |
| Author and calculate | Reuse draft writing; `calculate` copies explicit inputs into a confined, fresh Python diagnostic process and retains its outputs and nonresults |
| Interpret and inspect H | Reuse `python -m autotqft.lattice validate model.json` and `python -m autotqft.lattice model model.json --render --resolved`; these check definition, not phase or arbitrary source fidelity |
| Bind the proposal | Reuse `realization.proposal.prepare_proposal`; add a thin worker entry only when the actual invocation requires it |
| Hand off and receive feedback | Submit a checked physical-only view through the router; the independent numerical role owns the study, and target-aware analysis joins its frozen results before feedback returns to the proposer |

Changing the DSH profile requires its declared tool set, worker dispatch and
program/run accounting to describe lattice research honestly. Preserve existing
category programs; do not serialize numerical evidence as a category-verifier
terminal. Isolate the proposer, numerical and target-aware analysis sessions;
use deterministic dispatch for routine handoffs without a scientific main agent.

First exercise input retrieval, scratch authoring, interpretation, malformed
input handling and result recording with a scripted model. Then run the real
LLM research instruction and review actual outputs. Scripted control success
does not establish LLM research capability. LLM-generated diagnostic code does
not become a qualified numerical backend through successful execution alone.
Qualify the proposer's actual tool and workspace scope before its runs.
Before a numerical session is treated as blind, exercise cross-role file/tool
denials and verify that changing only the private target leaves its input
unchanged. Proposer development need not wait for every numerical capability.
The target-aware
analyst may retain a separate reanalysis; it must not overwrite the initial
blind output. Stronger scientific DB admission is not a proposer decision;
adequacy and grading of numerical evidence require a later dedicated study,
not a universal score or threshold chosen by this pilot.

The initial artifact review is a development decision point. After the task,
tool semantics and study policy are qualified, ordinary candidate iterations
within that scope should proceed autonomously. Human review is not a mandatory
per-candidate step in the intended automated research loop.

The first execution consumer is macOS Seatbelt, with explicit runtime/input
reads, declared output writes, a clean environment, and denied networking and
child processes. Other platforms currently return unavailable. This is a
scoped backend, not a claim of portable arbitrary-code isolation. The installed
DSH sandbox's write confinement alone does not satisfy the required read and
credential boundary; general base tools remain disabled. Optional `pypdf`
extraction also uses the confined process. Provider, interpreter and login
selection remain local; no new local configuration belongs in this task.
