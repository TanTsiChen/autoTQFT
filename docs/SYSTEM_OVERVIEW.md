# System overview

autoTQFT is organized as a scientific dataflow with explicit authority
boundaries. This document explains the logical components. Current source
ownership is in [Architecture](ARCHITECTURE.md); current progress and order are
in [Status](../STATUS.md) and the [Roadmap](ROADMAP.md).

## Logical flow

```text
proposal methods
      |
      v
untrusted candidates
      |
      v
exact completion -----> complete N/F or N/F/R
      |
      v
qualified exact verifier
      |
      v
identity/equivalence
      |
      v
retained scientific evidence
      |
      +--> external comparison / benchmark
      +--> future admission, release, and knowledge views
      +--> typed TQFT target --> model proposal --> explicit Hamiltonian
                                   ^                       |
                                   |                       v
                               feedback             implementation checks
                                   |                       |
                            evidence assessment <-- observations <-- numerics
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
| `autotqft.backends` | exact-runtime observation; other command adapters remain claim-scoped |

Selected exact scalar kernels remain in Julia. Python owns orchestration,
contracts, failure semantics, and evidence; Julia owns only the proposition for
which its exact kernel is selected. The flat prototype corpus is claim-scoped
and is not another live stack.

## Proposal layer

Mechanical enumerators, symmetry constructors, LLMs, GAP, literature-derived
heuristics, and humans may submit proposals. They are untrusted and
method-labelled. Search coordinate and proposal method remain orthogonal.

The first rapid search uses small symmetry parameters that deterministic code
can expand into complete exact category data. Generic category-coordinate
search uses based-ring enumeration and symbolic solving. Both eventually enter
the same verification and identity boundary.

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

## External comparison

External source snapshots are authenticated, source-local inputs. They are
kept behind a source firewall during source-blind proposal. Comparison occurs
after a complete verified identity has frozen and produces a scoped match,
mismatch, unresolved, or conflict result.

No external source is automatically an oracle, and no mismatch is
automatically a source-error or global-novelty claim.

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

Realization consumes a fixed suitable target without waiting for a complete
theory catalogue. The numerical component can analyze a specified Hamiltonian
without knowing its proposed target; comparisons consume its observations and
quality evidence downstream. Optional mechanism or effective-theory artifacts
guide and explain research while preserving their own assumptions and claims.

The shared framework connects scientific responsibilities through explicit
inputs and evidence. It does not require one schema for theory and numerics,
a universal observable battery, or one Boolean realization verdict. The
[realization design](design/realization-protocol.md) separates confirmed
requirements from concrete choices to review during development. Package
layout and method protocols are not fixed by this logical diagram.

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
