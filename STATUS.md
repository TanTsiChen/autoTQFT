# Project status

**Audience:** current scientific and engineering contributors
**Status:** active dynamic coordination view
**Purpose:** show what is complete, what is active, what comes next and what is blocked

This is the repository's single human-maintained owner for current project
coordination. It summarizes design direction only to orient execution and links
to the documents that own the underlying principles, capability order and
scientific meaning. It creates no scientific verdict.

There is no separate `TODO.md`. Until a structured task ledger exists, accepted
current work and its order live here. Git versions each state of this file; a
future ledger will become canonical and generate this view.

## At a glance

| Field | Current state |
|---|---|
| Current stage | T0 reference asset and the first exact based-ring vertical slice |
| Active scientific task | None; `TASK-0001` is the next accepted task |
| Last completed milestone | D0 repository foundation |
| Released scientific capability | None; no TQFT consistency profile or scientific dataset has been released |
| Blockers | None; the open T0 choices below must be resolved by their owning tasks |

## Completed work

### D0 repository foundation

D0 established the project and repository floor:

- the project principles, scientific and system overviews, capability roadmap
  and Project Continuity mechanism;
- a documentation hierarchy with explicit audiences, status and purpose;
- a lightweight deterministic privacy lint, focused synthetic test and short CI
  workflow;
- commit, push, privacy-remediation and documentation policies; and
- a private remote with successful repository-check CI for the milestone.

Evidence: commits `b061b0b` and `212ec71`, the versioned scripts and workflow,
and the corresponding remote repository-check results. D0 produced engineering
evidence only; it released no TQFT verifier, reference set or scientific claim.

### Post-D0 design review

The project reviewed program-evolution search as a later proposal method,
defined its separation from exact verdicts and completeness certificates, and
audited the repository-wide documentation structure. The result is the
[candidate-search design](docs/CANDIDATE_SEARCH_DESIGN.md) and clearer document
authority routing.

Evidence: commit `014f255`. The search design remains a hypothesis to test only
after T0 and the first exact verifier slice.

## Current execution direction

- Build known examples before novel search. The
  [capability roadmap](docs/ROADMAP.md) owns this dependency.
- Coordinate T0, a minimal knowledge record and a Lean-backed based-ring
  verifier as one end-to-end scientific slice rather than three disconnected
  frameworks, following the [capability roadmap](docs/ROADMAP.md). The name T0
  refers only to the reference asset.
- Keep literature facts, curated expectations and verifier-produced evidence
  independent. The [scientific overview](docs/SCIENCE_OVERVIEW.md) owns this
  epistemic boundary.
- Treat Lean 4 as the highest planned exact authority while allowing explicitly
  lower-assurance auxiliary tools. The
  [system overview](docs/SYSTEM_OVERVIEW.md) owns the component boundary.
- Learn replaceable schemas and mechanisms from real T0 cases while preserving
  identity, provenance, versioning and migration boundaries from the start, as
  guided by [Project Continuity](PROJECT_CONTINUITY.md).

## Current stage: T0 and the first exact slice

T0 will be a versioned, literature-grounded collection of well-established
positive, negative and boundary examples. It is not conceptually limited to
bosonic theories; the first executable subset will focus on fusion rules and
based rings. Source assertions, curated expectations and observed verifier
results remain separate. The minimal knowledge record and verifier are
coordinated deliverables of the same stage, but they are not themselves T0.

The milestone is not complete. No initial fixture list, machine-readable T0
snapshot or exact verifier has yet been released.

## Ordered work

The order below is authoritative for current execution. Source discovery may
run alongside `TASK-0001`, but no fixture is admitted before the T0 contract
defines its requirements.

| Order | ID | State | Outcome | Depends on | Done when |
|---:|---|---|---|---|---|
| 1 | `TASK-0001` | `queued` | Define and review the T0 v0 scope and stage exit criteria | — | The document selects the reference roles, executable based-ring scope, source and convention requirements, positive/negative/boundary coverage, versioning rule, coordinated slice boundary and explicit exclusions |
| 2 | `TASK-0002` | `queued` | Curate the initial source inventory and select seed cases | `TASK-0001` | Every selected case has an authoritative exact source and locator, assumptions and object type, recorded conventions, an independent curation review and a declared collection role |
| 3 | `TASK-0003` | `queued` | Define the canonical based-ring input and first exact verification profile | `TASK-0001`; iterates with `TASK-0002` | Applicable exact obligations, convention choices, supported scope, input failures, refutations and unresolved outcomes are explicit and scientifically reviewed; success is not promoted to a fusion-category or TQFT claim |
| 4 | `TASK-0004` | `queued` | Produce the first executable T0 snapshot | `TASK-0002`, `TASK-0003` | One versioned manifest separates the broad inventory, executable fixtures and challenge or unsupported entries; every executable or derived fixture binds its applicable exact payload, source or derivation, convention translation and atomic curated expectation |
| 5 | `TASK-0005` | `queued` | Implement the Lean-backed based-ring verifier slice | `TASK-0003`, `TASK-0004` | Representative acceptance, exact-refutation, malformed/input-failure, incomplete and unsupported/nonapplicable cases replay deterministically with the correct scoped outcome, while the boundary between Lean authority and auxiliary computation remains explicit |
| 6 | `TASK-0006` | `queued` | Define and implement the minimal knowledge record, one query and one dossier | `TASK-0002`, `TASK-0003`; iterates with `TASK-0004` and may run alongside `TASK-0005` | Records bound to the same T0 snapshot distinguish candidate identity, source fact, curated expectation, observed evidence, verifier identity, profile, status and history; one query and one provenance-linked dossier use those records |
| 7 | `TASK-0007` | `queued` | Complete and review the end-to-end stage milestone | `TASK-0004`, `TASK-0005`, `TASK-0006` | A fresh snapshot replay reaches stored evidence, query and dossier across acceptance, refutation, malformed/input-failure, incomplete and unsupported/nonapplicable paths; authority and limitations are explicit, all declared validation passes, and the milestone is pushed with successful CI |

## Open decisions

These are inputs to the tasks above, not current blockers or settled design:

- the exact seed examples and structural-coverage matrix for the first T0
  executable subset;
- the first supported applicability boundary for the based-ring profile;
- the concrete division between Lean definitions or certificates and any
  auxiliary exact computation;
- the initial machine-readable representation and storage mechanism;
- the amount of independent fixture reconstruction required for the first
  executable snapshot; and
- the minimum admission evidence required before the exact slice may be called
  a released scientific capability rather than a prototype;
- the first slice's **minimum viable persistence**: whether based-ring claims are
  stored in a simplified pre-ledger form or must first implement the full write
  protocol and one-time genesis — the task order and the integrity drafts
  currently disagree (see the [risk register](docs/RISK_REGISTER.md) threat
  model); and
- the **north-star success metric** for the autonomous goal — for example
  verified entries per human-review-hour, the fraction of entries at their
  reachable ceiling, and human events per entry trending to zero.

Exploratory design documents contain candidate answers. An item becomes current
direction only when its owning task reviews and adopts it.

## Recognized later work

After the current slice, the [roadmap](docs/ROADMAP.md) orders bounded
fusion-rule search, richer categorical and typed-TQFT profiles, catalog and
query growth, lattice realization and numerical evidence. Material proposals
remain a future-major-version extension. These are recognized dependencies,
not active tasks in this status view.

## Maintenance rules

- Task IDs are stable and never reused. A material change of outcome creates a
  successor task rather than silently changing the old task's identity.
- Task states are `queued`, `in_progress`, `blocked`, `done` and `superseded`.
- `done` records completion evidence. `blocked` records the blocker and the
  condition that would remove it. `superseded` records its successor or reason.
- Tasks are never silently deleted. When completed detail makes this page hard
  to use, move it losslessly into a milestone record and retain a visible link.
- Update this page when milestone, ordering, task state, blocker or completion
  evidence changes materially; do not turn it into a command-by-command log.
- External issue trackers, agent plans and session notes are working views. They
  do not replace this repository state unless their changes are reconciled here.
