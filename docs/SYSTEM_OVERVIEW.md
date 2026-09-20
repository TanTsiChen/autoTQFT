# System overview

autoTQFT is organized as a scientific dataflow with explicit authority
boundaries. This document explains the logical components. Current source
ownership is in [Architecture](ARCHITECTURE.md); current progress and order are
in [Status](../STATUS.md) and the [Roadmap](ROADMAP.md).

## Logical flow

```mermaid
flowchart TD
    P["Category and symmetry proposals"] --> C["Exact completion: complete N/F or N/F/R"]
    C --> V["Qualified verification and scoped identity"]
    V --> T["Typed target, construction lineage, and proposal guidance"]
    T --> H["Construction and model proposals"]
    H --> N["Explicit model, conformance, numerics, observations"]
    N --> A["Analysis and realization assessment"]
    T --> A
    H --> B["Complementary construction and presentation results"]
    V --> K["Retained evidence and research history"]
    A --> K
    B --> K
    K --> E["External comparison and benchmarks"]
    K --> R["Future admission, release, and knowledge views"]
    K -. next candidates and tests .-> H
    K -. new theory questions .-> P
```

Each arrow is checked. No component acquires the next component's authority by
producing a plausible input. This is a logical research flow; current live
owners and capabilities remain separately identified below and in Status.

## Live theory components

The active Python packages are:

| Component | Responsibility |
|---|---|
| `autotqft.search` | candidate envelopes and finite-symmetry parameter constructors |
| `autotqft.completion` | exact completion and coordinate accounting |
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

Symmetry plus LLM category proposal is the primary development route, including
structured high-rank/multiplicity constructions and candidate-specific method
research. The target accepts complete data, exact generators and ansatze needing
local completion; it is not limited to selecting existing family parameters.
Generated-method execution accepts explicit complete scalar/matrix N/F or
N/F/R and remains confined. Public complete-proof reads and local lattice
consumers preserve unresolved identity and physical nonpredictions. They do not
supply category identity or formal full-chain acceptance. Experimental
matrix-method availability separately checks a complete positive proof bound
to the exact method version, input and output profile; later counterexamples
withdraw availability without invalidating prior correct category proofs.
Fresh-session outputs require full verification again. Selected identity,
formal receiving and native-backend research remain open.
Bounded enumeration supplies controls and explicit finite questions. Both
coordinates enter the same verification and identity owners.

Constructor availability and campaign activation are separate. In
particular, the current pointed `Z/2 x Z/4` constructor has one complete
development control, one verified orbit-mate sample, and a 30-orbit parameter
audit. Its first held-out S2 plan freezes the complete 64-point denominator,
reserves the observed four-point orbit, and assigns four model plus four
deterministic proposal slots. The minimum response consumer exists, but no
full-family SP2 partition or method verdict exists. One real zero-tool response
is frozen for the bounded trial, and its terminal consumer is a thin aggregate
over the existing retained-category bridge. The matched eight-slot trial is
terminal: every complete category passed exact verification, SP2 identity,
retention, and reopen; each arm yielded four distinct identities with two
shared. External novelty remains uncomputed.

The non-pointed reference surface now includes fixed braided-TY E3 and
odd-metaplectic `so(5)_2` members. Both produce complete exact `N/F/R` and
cross the same verifier, SP2, retention, and reopen boundary. E3 remains a
stress/control family after its cheap-invariant floor made a four-slot LLM
identity-yield comparison uninformative. The metaplectic member is a fixed
published-formula feasibility control, not a generic family or campaign.

Operational queues and proposal archives preserve all attempts and failure
classes. They are not scientific catalogs.

## Completion layer

Completion proves that every coordinate required by the asserted profile has
been materialized. It may use a family theorem, explicit construction, exact
solver, or other registered method. Completeness of emitted coordinates does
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

Evidence uses canonical exact bytes and content references. Retained results
are written to a fresh staging root, validated, published root-last, atomically
renamed, and reopened through the public validator. An interrupted staging
root is diagnostic only.

## External inputs and comparison

External source snapshots are authenticated, source-local inputs. They are
kept behind a source firewall during source-blind proposal. Comparison occurs
after a complete verified identity has frozen and produces a scoped match,
mismatch, unresolved, or conflict result.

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

A verified category may enter a registered typed construction that produces a
TQFT presentation. A realization target may then guide Hamiltonian proposal
and numerical study. Exact categorical evidence and empirical finite-size
evidence remain separate claim graphs.

The physical development mainline is a general lattice study. Coupled-wire,
continuum many-body/FQHE, and action/presentation studies retain useful outputs
of their own. Explicit physical maps connect constructions when justified;
they do not transfer phase evidence by association. A construction route, a
physical model class, and a numerical method are different choices.

Realization consumes a fixed suitable target through an immutable public
reading boundary without waiting for a complete theory catalogue or a novel
category. That boundary preserves available construction parameters,
representation information, typed presentations, and graded realization seeds
alongside exact target data; a narrow code dependency need not discard useful
scientific information. The numerical component can also analyze a specified
Hamiltonian without a target.
Target comparison consumes observations and achieved-quality evidence
downstream. It can support the intended TQFT, support another legitimate TQFT,
or retain unresolved and non-TQFT explanations within the study's scope.
Alternative-target support requires its own positive evidence; a mismatch
alone is insufficient. Numerical interpretations that motivate new categories
remain proposals for the independent exact theory loop.

The numerical path separates physical model assembly, finite instantiation,
compilation and conformance, campaign/run planning, solver outputs, observable
extraction, and assessment. A backend states which physical inputs and
observation methods it supports. Contract design uses the existing ED framework
and examples to derive the proposal-to-numerics handoff. The contract serves
human readers and primarily AI authoring/consumption; numerical maintainers
continue backend implementation. Linked campaign plans select progressively
costlier computations according to applicability, calibrated screening, and
unresolved scientific questions. A later DMRG backend would reuse physical
questions and evidence semantics while retaining its own representation,
conformance, applicability, and quality
checks. Neither must inherit the other's internal encoding.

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
new component only when a distinct scientific boundary requires it. Reuse
existing schemas and exact references; do not recreate a parallel framework
for one family, backend, or proposal method.
