# System overview

A researcher can start with category data, a proposed topological order or
a Hamiltonian. The starting point determines which operations are needed.
The [architecture](ARCHITECTURE.md) maps each operation to its implementation.
[Project status](../STATUS.md) records the scope of the results obtained so far.

<details>
<summary><strong>Contents</strong></summary>

- [Logical flow](#logical-flow)
- [Live theory components](#live-theory-components)
- [Proposal layer](#proposal-layer)
- [Completion layer](#completion-layer)
- [Verification layer](#verification-layer)
- [Identity and evidence](#identity-and-evidence)
- [External inputs and comparison](#external-inputs-and-comparison)
- [Knowledge and product layers](#knowledge-and-product-layers)
- [Construction and realization](#construction-and-realization)
- [Operational plane](#operational-plane)
- [Trust model](#trust-model)
- [Design rule](#design-rule)

</details>

## Logical flow

```mermaid
flowchart TD
    F["Fusion rules or a construction"] --> C["Construct category data"]
    C --> V["Exact verification"]
    D["Supplied N/F or N/F/R"] --> V
    V -->|missing data or failed check| C
    V -->|proved| Q["Category data and proof"]
    Q --> I["Identity and equivalence"]
    Q --> P["Physical interpretation and predictions"]
    P --> T["Target theory"]
    X["Independently specified theory"] --> T
    T --> H["Propose or revise a lattice model"]
    H --> L["Hamiltonian and physical constraints"]
    M["Supplied model"] --> L
    L --> N["Independent numerical investigation"]
    N --> O["Observations, uncertainties and assessment"]
    O --> A["Compare with theory"]
    T --> A
    A --> H
```

Each route can end with a useful result. A fusion category can be studied
without a braiding. A physical interpretation concerns a specified choice
of structure. An independent numerical study can report what the data
resolve even when no target has been proposed.

The feedback loops also change methods. Failed coherence equations can
lead to a different construction. Finite-size effects can motivate a
different geometry or observable. The comparison agent sees the target
and the numerical report together. The numerical agent receives the
physical problem without the target answer.

## Live theory components

The active Python packages are:

| Component | Responsibility |
|---|---|
| `autotqft.search` | structured proposal dispatch, complete-input callers and open method research; not a required mathematical-object envelope |
| `autotqft.completion` | independent constructions, necessary exact completion and coordinate accounting |
| `autotqft.verification` | complete-spec validation, exact execution, receipts |
| `autotqft.identity` | exact identity/equivalence kernels |
| `autotqft.evidence` | content references, atomic retention, public reopen |
| `autotqft.backends` | exact-runtime observation and selected scrubbed Julia invocation |

Selected exact kernels remain in Julia. Python owns orchestration,
contracts, failure semantics, and evidence; Julia owns only the proposition for
which its exact kernel is selected. The flat prototype corpus is claim-scoped
and is not another live stack.

## Proposal layer

Mechanical enumerators, symmetry constructors, LLMs, GAP, literature-derived
heuristics, and humans may submit proposals. They are untrusted and
method-labelled. Search coordinate and proposal method remain orthogonal.

The theory framework supports symmetry plus LLM category proposal, including
structured high-rank/multiplicity constructions and candidate-specific method
research. Studies inform capability improvements without automatically adding
framework layers or an obligation to finish every case. The target accepts
complete data, exact generators and ansatze needing local completion; it is
not limited to selecting existing family parameters.
Generated-method execution accepts explicit complete scalar/matrix N/F or
N/F/R and remains confined. Public complete-proof reads and local lattice
consumers preserve unresolved identity and physical nonpredictions. They do not
supply category identity or formal full-chain acceptance. Experimental
method reuse selects untrusted source, assumptions and recorded feedback;
availability means only not explicitly withdrawn. There is no separate method
qualification certificate. Every new complete output crosses ordinary exact
verification, regardless of its source's prior outcomes. Explicit withdrawal
prevents unchanged reuse without invalidating prior correct category proofs.
Bounded enumeration supplies controls and explicit finite questions. Both
coordinates enter the same verification and identity owners.

Constructor availability, campaign activation, useful method improvement and
novelty are separate claims. The [proposal design](design/agentic-theory-control-and-proposal-experiments.md)
owns their experiment boundaries; [Status](../STATUS.md) owns qualified
families, actual trials and remaining gaps. A low-rank calibration does not
define the scientific ceiling of candidate-directed high-rank/multiplicity
research.

Operational queues and proposal archives preserve all attempts and failure
classes. They are not scientific catalogs.

## Completion layer

Completion proves that every coordinate required by the asserted profile has
been materialized. It may use a family theorem, explicit construction, exact
solver, or another applicable method. Completeness of emitted coordinates does
not prove their coherence; the verifier remains downstream.

Partial output, numerical approximations, or a solver's internal success flag
do not cross this boundary.

## Verification layer

The canonical exact verifier checks the complete frozen subject against its
declared predicates. Its receipt binds the subject, profile, source/runtime
closure required by the claim, and complete accounting.

Independent paths are used for qualification or selected assurance. They are
not run symmetrically by default when the qualified canonical path already
covers the proposition. Unsupported, unresolved, invalid, and implementation
failure remain distinct outcomes.

## Identity and evidence

Identity/equivalence declares the transformation scope it has exhausted. It
does not infer a global quotient from a local pair result.

Evidence uses canonical exact bytes and content references through the owning
writer/reader. Owners check complete recorded inputs and proof joins; they need
not all use the same staging/rename protocol. An incomplete write is not a
completed proof. Research source and findings have their own
[preservation and adoption boundary](ARCHITECTURE.md#research-products-and-maintained-tools),
not category-validity authority.

## External inputs and comparison

External source snapshots are authenticated, source-local inputs. They are
kept behind a source firewall during source-blind proposal. Comparison fixes
its actual subjects and checks the evidence and mapping required by the claim;
a field-level assertion need not first become a complete category. Exact
category identity requires its own proof. Results remain scoped matches,
mismatches, unresolved questions or conflicts.

No external source is automatically an oracle, and no mismatch is
automatically a source-error or global-novelty claim.

Realization design may separately use an explicitly external development
target collection. Supplied complete presentations, or complete outputs of
known constructions, cross the required exact verification boundary before
becoming eligible targets. Partial fusion/modular data remain partial. This
entry preserves external provenance and useful construction information and
uses the same immutable target-reading boundary as internal results. It does
not seed a source-blind trial or claim internally discovered categories.

## Knowledge and product layers

The long-term knowledge model preserves immutable artifacts, append-only
claims/events, and derived current views. It must distinguish presentation,
category identity, source assertion, verification, review, and release.

Current theory output does not activate a public writer. Admission, trust
selection, signatures, writer behavior, database migration, rollback, and
product L0/L1/L2 are later human-reviewed boundaries. Existing `kb/` and
claim-scoped writer experiments remain evidence for their own contracts only.

## Construction and realization

For verified data, [qualification](design/categorical-refinement-profiles.md#category-level-topological-qualification)
records which mathematical and physical conclusions hold. Direct
classification refers to the braiding in the input. The Drinfeld centre
and a selected spin extension answer separate questions. A consumer can
also request [a particular interpretation profile](design/category-proposal-input.md#first-release-interpretation-boundary).

A lattice study can instead start from a theory specified by the researcher.
The proposer uses relevant predictions and constraints. The numerical
researcher assesses a given Hamiltonian. The comparison agent chooses
which predictions the measurements can test, retaining the conventions,
system sizes, uncertainty and alternative explanations.

The [proposal and research host commands](guides/model-search.md#preparing-and-launching-a-proposal)
currently require a retained category root. The interpretation is optional.
An [independent numerical study](guides/numerical-research.md#ordinary-file-numerical-research)
can start with the physical model alone.

The physical development mainline is a general lattice study. Coupled-wire,
continuum many-body/FQHE, and action/presentation studies retain useful outputs
of their own. Explicit physical maps connect constructions when justified;
they do not transfer phase evidence by association. A construction route, a
physical model class, and a numerical method are different choices.

For a target obtained from category research, retain the original evidence
along with available construction parameters,
representation information, typed presentations, and graded realization seeds
alongside exact target data.
Target comparison consumes observations and achieved-quality evidence
downstream. It can support the intended TQFT, support another legitimate TQFT,
or retain unresolved and non-TQFT explanations within the study's scope.
Alternative-target support requires its own positive evidence; a mismatch
alone is insufficient. Numerical interpretations that motivate new categories
remain proposals for the independent exact theory loop.

The numerical path separates physical model assembly, finite instantiation,
compilation and conformance, campaign/run planning, solver outputs, observable
extraction, and assessment. A backend states which physical inputs and
observation methods it supports. The physical lattice contract serves human
readers and AI authoring/consumption. Independent ED and native finite-DMRG
operations already consume it, retaining distinct representations, cost models,
applicability and quality checks. Research chooses informative calculations
from the physical question, prior evidence and complete solve/measurement cost;
there is no compulsory ED-first or ED-to-DMRG sequence. Neither method inherits
the other's internal encoding. The [general topological-data goals](design/first-round-numerical-protocol.md#topological-comparison-boundary)
and [first-release evaluation](ROADMAP.md#first-release-benchmark-and-publication-boundary)
have different scopes; the latter is not a runtime measurement checklist.

Mechanisms supply anchors, predictions/falsifiers, comparison/diagnosis, and
presentation relations. Measurements return validity domains. Several
mechanisms can accompany one model, several models can correspond to one
target, and a model family can have different phase claims in different
regions. Retained evidence therefore supports a graph of scoped relations,
including conflicts and unknowns, rather than one category label per model.

The [realization design](design/realization-protocol.md#3-logical-responsibilities-and-connections)
maps these handoffs to existing contracts and records the route capabilities.
It separates scientific requirements from concrete choices to review during
development. This shared framework does not prescribe one universal schema,
observable battery, package per responsibility, or Boolean realization verdict.

## Operational plane

The task ledger, environment checks, safe copies, `tmux` sessions, progress
events, watchers, and conservative local resume support execution. They have no
scientific authority.

Known-long work runs from frozen checkouts with fresh external output roots.
The expensive inner stage emits phase and progress data before launch is
approved. One read-only watcher observes one worker. `tmux` provides process
durability; there is no generic repository supervisor.

## Trust model

Authority is proposition-specific:

- proposer: no validity authority;
- completion: exact coordinate coverage only;
- verifier: declared predicates only;
- identity: declared transformation/partition scope only;
- external comparison: named source snapshot only;
- admission/release: separately reviewed policy and implementation; and
- product view: derivation from admitted immutable records only.

An exit code, log line, cache hit, resume checkpoint, language choice, agent
status, or human confidence cannot substitute for the relevant evidence path.

## Design rule

New code should attach to the existing stage that owns its proposition. Add a
component or abstraction for a concrete scientific, interface or maintenance
need, including a first-use need. Reuse schemas and exact references when they
fit; improve an inadequate boundary rather than freeze current methods or
recreate a parallel framework for each family, backend or proposal method.

The [implementation-quality rule](../AGENTS.md#minimal-implementation-rule)
applies to the whole research chain, not a deletion target. The three research
systems need not share a memory architecture or identical software layers; use
existing code and scientific records when a concrete inquiry benefits from them.
