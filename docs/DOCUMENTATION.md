# Documentation guide

**Audience:** everyone who writes, reviews or consumes project information
**Status:** active documentation convention
**Purpose:** keep documentation readable, correctly scoped and continuous

## Core rule

One fact has one authoritative representation and may have several
human-readable views. A summary links to the owner instead of redefining it.

High-level prose builds a shared mental model. Exact definitions belong in
machine-readable contracts and tests. Dynamic scientific or task state belongs
in structured records and generated views as those systems become available.

## Normativity regime (lead ruling, 2026-07-24)

One rule, repo-wide: **bindingness = mechanical enforcement**. A requirement is
BINDING if and only if a committed validator, hook, or gate enforces it
(prototype/db_schema.py and the schema validators, the data-path and privacy
guards, the pre-push gate, the coverage audit). Prose MUST/SHOULD in any
document is DESIGN-INTENT until its enforcement mechanism lands. The earlier
per-document "binding when the referenced L0/L1 version is RELEASED" trigger is
RETIRED (it was never defined, and L0/L1 collided with the verifier-ladder
vocabulary): contract releases happen as versioned schema releases through the
rule-evolution gate — the pattern already operating (spec@v2, kb-entry@v2).
Draft prose contracts become immutable references only upon such a release.

## Document types

| Type | Purpose | Primary audience | Expected form |
|---|---|---|---|
| Landing page | Explain the project and where to start | New readers | Short, plain language, links |
| Principles | Preserve durable scientific and trust boundaries | All decision makers | Few memorable instructions and trade-offs |
| Scientific overview | Explain the research program and epistemic boundaries | Physicists and scientific developers | Concepts, main flow, selected examples |
| System overview | Explain components, data flow and trust boundaries | Developers and reviewers | Logical architecture, not implementation internals |
| Project continuity | Preserve working style, proof boundaries and accepted experience across people, agents and sessions | Future contributors | Curated causal guidance with evidence and boundaries |
| Contract/reference | Define an implemented interface exactly | Implementers and verifiers | Scope, types, inputs, outputs, invariants, failures, version and conformance evidence |
| Design note/ADR | Record a replaceable decision or experiment | Developers and reviewers | Context, alternatives, evidence, decision, consequences and revisit trigger |
| Guide/runbook | Help someone complete an operation | Task performer | Prerequisites, actions, expected result, failure and recovery |
| Capability roadmap | Order durable outcomes and scientific dependencies | Contributors | Milestone graph and promotion order, not live task state |
| Project status | Report completed evidence, current stage, ordered work, blockers and immediate next actions | Current collaborators | One root dynamic view; later generated from structured task state |
| Milestone plan or record | Expand one milestone's decomposition or preserve its completed evidence when needed | Milestone contributors and reviewers | Scoped detail linked from project status; never a second live queue |
| Lesson/risk/incident | Preserve reviewed evidence without redefining policy | Maintainers and auditors | Structured record, outside the default reading path |
| Generated view | Present database, schema, test or release state | Users and auditors | Source identity, snapshot/version and no manual edits |

Detailed references and historical records may be long. They are never placed
in the universal reading path merely because they exist.

## Project status, roadmap and task-like records

`docs/ROADMAP.md` is the canonical map of scope, stages, per-stage design
anchors, status and todo (the 2026-07-20 supersession). The root
[Project Status](../STATUS.md) retains finer phase-level history — completed
milestones and their evidence — and is no longer a coordination owner.
Execution state (task ids, states, evidence) lives in the append-only
[tasks/](../tasks/README.md) ledger, written only via `scripts/task_ledger.py`;
the mechanized ledger is authoritative for execution state, and if it and the
human views (ROADMAP/STATUS) disagree, the human views are updated to MATCH it
(the ledger contract is owned by [tasks/README.md](../tasks/README.md)). The
repository does not maintain a separate `TODO.md`. A milestone plan may expand
acceptance criteria or implementation decomposition; a completed milestone
record may preserve details moved out of the active view — the move is
lossless and remains linked. (Table rows above describing the older split are
retained as a record.)

Risk status, design maturity, scientific verification status and task status
are different domains. A risk or design note may link an action in Project
Status, but neither becomes a parallel task queue. External issue trackers,
agent plans and session notes are working views and have no independent status
authority.

Current tasks use stable identities, explicit dependencies, declared states and
completion evidence. They are never silently deleted: completion, blockage or
supersession remains visible, and growing history is reorganized through linked
milestone records rather than truncation. The structured task ledger now exists
(tasks/, `scripts/task_ledger.py`); it records execution state while ROADMAP
and Project Status remain the human views (tasks/README.md owns the
reconciliation rule); generated views (the dashboard) point back at both.

Repository-wide documentation audits inspect the complete Markdown corpus,
including root entry pages, active policies, runbooks, design notes, dated
reports, ADRs, tree READMEs, hidden agent profiles/playbooks, and generated
agent adapters. “Inspect all documents” does not mean rewriting every file.
Current authorities are reconciled to code and the ledger; historical ADRs and
dated reports preserve their point-in-time evidence and receive a successor
note only when their title or status could mislead a current reader. Generated
views are changed through their source and regenerated. The latest complete
audit and its corpus classification are recorded in the
[2026-08-27 repository science/code/documentation audit](reports/repository-science-code-and-documentation-audit-2026-08-27.md).
The [2026-08-20 audit](reports/repository-science-code-and-documentation-audit-2026-08-20.md)
preserves its dated checkpoint and links to that successor. Historical counts
and “next” prose do not override ROADMAP section 5, ADR 0051, or the task
ledger.
The historical ordering correction that restored complete external scientific
validation as a Stage-I gate is retained in the
[external scientific benchmark note](reports/external-scientific-benchmark-completeness-correction-2026-08-17.md).
Its earlier serial scheduling language is superseded by
[ADR 0051](decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md):
bounded verified search and the independent external benchmark now advance in
parallel, while both remain conjunctive Stage-I obligations.
The current detailed dependency decomposition is the
[theory-side development execution plan](design/theory-development-execution-plan.md).
It expands ROADMAP section 5 into parallel work waves, stage barriers, harness
requirements, cleanup nodes, and nonclaims; it is not a second task queue and
does not replace ROADMAP or the ledger as current-status authorities.
[ADR 0047](decisions/0047-three-database-relative-discovery-and-literature-knowledge.md)
owns the finite `THREE_DATABASE_UNMATCHED` discovery metric and the separate
open-literature agent-knowledge role; summaries must not turn literature into
an admission-completeness gate or call that finite status absolute novelty.
The accepted assertion-scoped decision on the ten AnyonWiki FP equalities is
recorded separately in the
[2026-08-18 FP symbolic-assertion human review](reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md);
it is not a record-disposition or database-wide error document.

## Common header

A project document other than the root landing page makes these facts apparent:

- **Audience:** who needs it;
- **Status:** `draft`, `active`, `released`, `superseded` or `generated`;
- **Purpose:** the one main question it answers.

`Released` is reserved for a versioned immutable contract or snapshot.
`Generated` names its canonical source and must not be edited by hand. A draft
does not acquire authority because it uses formal language such as `MUST`.

An Architecture Decision Record uses the ADR lifecycle `proposed`, `accepted`,
`superseded` or `deprecated` in place of the values above, since it records the
state of a decision rather than the maturity of a specification.

## Writing style

- Lead with the conclusion or scientific relationship.
- Use plain language and define unavoidable specialist terms.
- Keep one primary purpose per document.
- Put mechanisms, fields, exhaustive edge cases and commands in their owning
  contract or runbook, not in principles or overviews.
- Prefer a link over copied normative text.
- Cite every nontrivial external scientific dependency under the
  [scientific reference policy](SCIENTIFIC_REFERENCE_POLICY.md): use an
  inspected source and a precise result locator near the claim, not a bare
  author name or theorem nickname.
- Separate current guidance, current status and historical evidence.
- Weight high-level coverage by long-term scientific importance, not by the
  most recent engineering incident.
- Remove superseded prose from the default path; Git preserves normal editing
  history.

Length is a review signal, not a mechanical limit. A high-level page that needs
hundreds of lines to establish context probably owns too many concerns.

## Project continuity and accepted experience

The root [Project Continuity](../PROJECT_CONTINUITY.md) preserves durable
working knowledge. It must allow a future contributor to reconstruct how to
reason, what proof boundaries to respect, what mistakes to avoid and how to
apply the project principles without private chat history.

Only reusable, evidence-supported lessons enter it. Each accepted experience
states its lesson, evidence basis, why, affected surface, boundary, future
practice and reference. Integrate lessons by topic rather than appending a
chronological incident log.

Do not put current branch state, dirty files, next commands or transient
blockers in Project Continuity. Material project state belongs in the roadmap
plus the tasks/ ledger (Project Status retains phase history); command-level
session state remains ephemeral.
Do not copy raw private context, unverified diagnosis or obsolete mechanisms
into accepted guidance.

## No-truncation rule

Documentation and generated views never optimize by silently dropping reusable
information. Preserve the complete source and use structured indexes, stable
references, lossless deduplication, pagination or streaming, exhaustive
chunking and multiple model calls as needed.

A compact view says what it covers and how to restore the complete layer. If a
real platform limit prevents complete processing, retain the remainder and mark
the result incomplete instead of presenting a partial view as complete.

## Evolution

Change this guide when actual use reveals a missing document type, reader path
or continuity need. The current repository does not need a documentation
registry, generator or style linter. Machine-readable contracts and generated
views arrive with the scientific capability that needs them.
