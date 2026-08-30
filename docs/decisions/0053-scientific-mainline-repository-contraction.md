# 0053 — Scientific-mainline repository contraction

**Status:** accepted human engineering-execution decision, 2026-08-29;
staged contraction is authorized, while every scientific, release, writer,
product, and genesis authority remains governed by its existing proposition

**Builds on:**
[ADR 0040](0040-closed-artifact-reference-and-exact-byte-closure.md),
[ADR 0044](0044-claim-scoped-validation-gates-and-artifact-lifecycle.md),
[ADR 0046](0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
[ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
and
[ADR 0052](0052-python-first-control-plane-and-native-exact-backend-boundaries.md)

## Context

The repository has outgrown the scientific program it currently executes.
At the accepted baseline it has 8,401 tracked files, about 396,000 lines of
non-test Python, about 104,000 lines of non-test Julia, and 1,382 files directly
under `prototype/`.  The active LLM-plus-symmetry Python import closure alone
contains 97 non-test modules and about 61,000 lines before its native Julia
kernel closure is counted.  The ordinary development gate has 51 entries,
including 14 temporary-transition entries.

This is not evidence that the mathematics needs that much live control code.
Successor modules, candidate registries, replay layers, source-bound historical
implementations, and copied artifact plumbing have accumulated in the same
flat import namespace.  Tests, independent implementations, and historical
evidence are not waste merely because they are large.  The defect is that
their lifecycle roles are not reflected in the repository structure and many
remain dependencies of the current scientific path.

The contraction must therefore remove duplicate live ownership without
weakening exact validation, completeness accounting, independent evidence, or
historical reproducibility.  A package move, wrapper layer, new registry, or
documentation rewrite by itself is not a completed refactor.

## Decisions

### D1 — The scientific vertical defines the live architecture

The live theory mainline has exactly these stage owners:

```text
method-labelled untrusted proposal
  -> deterministic exact completion to the asserted complete N/F or N/F/R
  -> qualified exact verification
  -> exact identity/equivalence and deduplication
  -> retained result and claim-selected evidence
```

Category and symmetry remain coequal proposal coordinates.  Deterministic,
LLM, GAP, literature-informed, and human inputs remain methods rather than
validity authorities.  No repository contraction may weaken ADR 0051's rule
that retained braided-category yield requires complete exact `N/F/R`, the
ordinary verifier, and applicable exact identity/equivalence.

### D2 — Every tracked source has one lifecycle class

The contraction inventory assigns every executable source to exactly one of:

1. `live-core`: one current owner used by the active scientific or product
   path;
2. `claim-scoped`: qualification, differential, mutation, or milestone code
   run only for its named proposition;
3. `historical`: frozen replay or compatibility code with no current import;
4. `retire`: unsupported predecessor code whose evidence is already preserved
   by immutable artifacts, a bound commit, or a surviving replacement.

Schemas, fixtures, databases, and run outputs are classified separately as
data/evidence and never counted as executable owners.  Static import absence
is not deletion authority: dynamic loads, path-bound source closures, exact
artifact manifests, and historical replay consumers must also be audited.

### D3 — One current public owner per stage

The active Python implementation moves incrementally into the `autotqft/`
package, initially under the stage directories `search`, `completion`,
`verification`, `identity`, `evidence`, and `backends`.  The package structure
is a direct image of D1, not a generic framework.  A stage may expose a small
public function or data contract; it must not expose a service container,
plugin registry, generic workflow engine, or second persistence layer.

The end state has no production owner in the flat `prototype/` namespace.
During migration, a successor becomes current only when the same reviewed wave
removes its predecessor from the live import graph.  New active filenames do
not carry `candidate`, `current`, `versioned`, `release`, or `replay` lineage
labels.  Historical names may retain them because rewriting history would be
misleading.

Cross-stage calls use public interfaces.  Calls from one module into another
module's underscore-prefixed implementation are prohibited in the live core.
The live package does not mutate `sys.path`.  No compatibility wrapper is
added merely to preserve an unsupported import path.

### D4 — Contraction removes code; it does not only rearrange it

Each implementation wave records its before/after live dependency closure,
the owners removed from that closure, and the exact tests preserving the
selected proposition.  A wave that only copies or moves code without deleting
or freezing the replaced owner does not close.

The first live-vertical target is to reduce the accepted 97-module Python
closure by at least half, subject to the dynamic/source-closure audit.  This is
an engineering review target, not a scientific theorem and not permission to
merge independent mathematical implementations.  The hard conditions are one
owner per stage, no predecessor chain in the live graph, and no cross-stage
private calls.

Repeated non-scientific plumbing may be consolidated only at an existing
natural owner: process launch in `backends`, atomic publication in `evidence`,
and ordinary schema/file mechanics at their data boundary.  Scientific
canonicalization, verification, equivalence, and independent replay remain
separate wherever their independence supplies evidence.

### D5 — Historical evidence and released data are not rewritten

Historical artifacts keep their bound bytes, source state, backend, and
meaning.  A completed database is never rewritten under attempt-resume or
repository-contraction policy.  The first contraction step is to remove
historical code from current imports, not to modify its evidence.

Physical relocation or extraction of `kb/`, released packages, large fixtures,
or historical replay sources occurs only after their consumers and path/source
bindings are enumerated.  When Git history and immutable artifacts already
provide the required replay boundary, unsupported duplicate source may be
deleted.  When a supported replay genuinely needs source in the current tree,
it remains explicit and claim-scoped rather than silently live.

### D6 — Tests follow propositions rather than successors

Focused tests stay next to the proposition they validate, but a new successor
does not automatically clone every predecessor test.  The current owner must
inherit the applicable scientific assertions; historical byte replay remains
separate.  Every wave preserves:

- complete-input and complete-output accounting;
- exact canonical verifier outcomes and failure semantics;
- applicable identity/equivalence results;
- required independent evidence;
- one-fault rejection controls; and
- exact artifact/source bindings at their existing authority boundary.

The ordinary development gate retains one inexpensive complete scientific
vertical plus repository/kernel invariants.  The 14 temporary-transition
entries present when this decision was accepted must either move to named
claim-scoped gates with retained selectors or be explicitly retired.  The end
state has no temporary-transition entry in ordinary G0/G1.

### D7 — Python/Julia review is a contraction wave, not a rewrite slogan

ADR 0052 remains controlling.  Python owns live control and Julia remains only
for justified exact, measured threaded, independent, or historical kernels.
The contraction first removes duplicated launch/control code and false module
dependencies.  It then evaluates one fixed exact workload per proposed kernel
cutover.  Solver migration precedes verifier migration, and host-language
replacement alone is never performance or scientific evidence.

### D8 — Documentation is updated at stable boundaries

Current facts have one documentation owner: `README.md` navigates,
`docs/ROADMAP.md` orders current work, `docs/ARCHITECTURE.md` describes the live
system, and `STATUS.md` retains history.  Chronological implementation detail
belongs in dated reports or Git history, not repeated preambles in every entry
document.

After the first live vertical and predecessor-removal waves stabilize, every
repository document is reviewed against the new structure, scientific loop,
lane priorities, release boundaries, and remaining work.  A second review
checks stale paths, contradictory current owners, overclaimed authority, and
unnecessary machine-local detail before publication.

### D9 — Long computations remain isolated from refactoring

Active long computations continue from their immutable safe copies.  A
refactor never patches their code, reinterprets their partial state, or changes
their output contract.  One visible watcher per retained task is sufficient.
Temporary worktrees are removed only after the task is terminal, the output is
accounted for, and dirty state has been inspected.

## Execution waves

1. **Inventory:** classify every source and resolve dynamic/path-bound
   consumers; freeze creation of new flat production modules and lineage
   families.
2. **Live vertical:** migrate one complete V4-controlled
   proposal/completion/verification/identity/result path into the stage package
   and pass exact before/after differential controls.
3. **Predecessor removal:** remove candidate/replay/version chains and private
   cross-stage calls from the active closure; repeat for the selected Z5/Z14
   path.
4. **Gate contraction:** move temporary G0/G1 work to named proposition gates
   or retire it without losing scientific sentinels.
5. **Language/kernel review:** complete proposition-scoped Python/Julia
   cutovers and freeze historical glue; leave the canonical verifier until
   last.
6. **Data, documents, and workspace:** decide physical historical/data
   separation, compact current documentation, and remove terminal safe-copy
   worktrees.
7. **Release review:** run focused, complete-vertical, development-gate,
   privacy, source-reference, and outbound-diff checks before publishing the
   coherent contraction milestone.

Search development resumes after Wave 2's complete vertical passes; it does
not wait for every later historical/data cleanup.  Subsequent search work must
use the new live owners, so cleanup and science cannot diverge again.

## Completion conditions

The full-repository contraction is complete only when:

- every executable source has one reviewed lifecycle class;
- the active mainline follows D1 through explicit public stage boundaries;
- `prototype/` contains no current production owner;
- no predecessor/candidate/replay chain remains in the active import graph;
- no live cross-stage private call or `sys.path` mutation remains;
- ordinary G0/G1 has zero temporary-transition entries;
- required independent and historical evidence remains reproducible;
- current documentation names the same owners, priorities, nonclaims, and
  release boundary as the code; and
- the complete LLM/symmetry search path can retain only fully materialized,
  verifier-positive, identity-resolved category results.

No subset of these conditions may be reported as a completed full-repository
refactor.

## Nonclaims

This decision does not certify a category, prove a census or novelty result,
authorize deletion from static reachability alone, rewrite a released
database, select a permanent proposal-method share, qualify a backend, or
activate a writer, product, release, or genesis state.
