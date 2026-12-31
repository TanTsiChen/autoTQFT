# Documentation policy

Documentation must make the scientific state easier to inspect than the Git
history, not reproduce the Git history in prose.

<details>
<summary><strong>Contents</strong></summary>

- [One fact, one current owner](#one-fact-one-current-owner)
- [Document classes](#document-classes)
  - [Current-facing documents](#current-facing-documents)
  - [Stable contracts and designs](#stable-contracts-and-designs)
  - [Architecture decision records](#architecture-decision-records)
  - [Dated reports](#dated-reports)
  - [Generated and machine-readable records](#generated-and-machine-readable-records)
- [Whole-repository review scope](#whole-repository-review-scope)
  - [Reconstruction guidance](#reconstruction-guidance)
- [Required document shape](#required-document-shape)
- [Language](#language)
- [Scientific writing rules](#scientific-writing-rules)
- [Paths, commands, and privacy](#paths-commands-and-privacy)
- [Update protocol](#update-protocol)
- [Preservation boundary](#preservation-boundary)

</details>

## One fact, one current owner

Current-facing information has one canonical owner:

| Information | Owner |
|---|---|
| present scientific and code state | `STATUS.md` |
| priorities, order, milestones, and open work | `docs/ROADMAP.md` |
| live module and language ownership | `docs/ARCHITECTURE.md` |
| installation and operational commands | [Installation and operation index](INSTALL_AND_OPERATE.md#operation-index) and the task guides it links to |
| durable collaboration lessons | `PROJECT_CONTINUITY.md` |
| detailed task events | `tasks/ledger.jsonl` |

Other documents link to these owners. They may summarize a stable premise in
one sentence, but they do not maintain a competing timeline or priority list.

The [documentation home](README.md) organizes scientific concepts, examples
and tasks for readers. The [research roadmap](RESEARCH_ROADMAP.md) explains
the scientific questions behind the work. Software priorities and release
criteria belong in the [Development plan](ROADMAP.md).

## Document classes

### Current-facing documents

These are edited in place and kept compact: the six owners above, the root
README, the documentation map, the prototype guides, and the handover.

They describe only the current repository. When the state changes, replace the
obsolete statement. Do not prepend a new “successor”, “override”, or “latest
state” section above old current text.

### Stable contracts and designs

These define a mathematical proposition, data contract, trust boundary, or
maintained subsystem. They may retain detailed rationale that is still needed
to implement or review the contract. Current status and execution chronology
belong elsewhere.

If a design is replaced, either revise it coherently or mark it superseded and
link to the replacement. Do not stack amendments indefinitely.

### Architecture decision records

ADRs explain a bounded decision, alternatives, consequences, and supersession.
They are historical records. A later decision links to and supersedes an older
ADR; it does not rewrite the old decision.

### Dated reports

Reports capture an audit, experiment, checkpoint, or incident at a named date
and preferably an exact commit. They may contain then-current paths and
conclusions. A current document may cite them as evidence but may not treat
them as current authority.

### Generated and machine-readable records

Generated harness documents, schemas, inventories, and the task ledger are
owned by their generator or validator. Do not hand-edit generated views. A
machine record proves only the proposition its validator checks.

## Whole-repository review scope

Include all maintained prose: root and nested guides, design contracts, runtime
skills and their maintained references, authoring templates, examples and
generated documentation. A filename containing `review` or code labelled
`claim-scoped` does not make its current instructions historical. Classify by
purpose; a decisions directory can also contain a maintained navigation index.

Exclude historical reports, decision records and explicitly retired designs
from routine current-state rewriting. Keep mixed historical/current documents
in scope until their remaining requirements have an unambiguous owner. Future
product designs must not silently become present research prerequisites.
Update generated views through their existing source and renderer.

An inventory records coverage and dispositions, not semantic approval. Review
current assertions against the implementation and affected consumers, remove
competing current claims, and then review the combined result. Use the existing
work-unit records; no new registry or per-edit audit gate is required.

For a development-policy correction, inspect all active surfaces for conflicting
instructions but change only affected text. The shared
[decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review) has one
owner; other guides link to it. Do not copy development release constraints into
runtime scientific-agent skills or call a targeted consistency pass a complete
scientific/semantic audit. Documentation work also needs a finite outcome.

### Reconstruction guidance

Theory, numerical and lattice reconstruction follow the
[scientific implementation principles](../AGENTS.md#minimal-implementation-rule)
and their [agreed responsibilities](FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation).
Distinguish a required scientific capability from its predecessor's interface.
Operating examples, historical reports, passing fixtures and provisional
replacements do not make old object shapes, protocols or host dependencies
successor requirements.

When changing reconstruction guidance, reconcile its active entry points and
links in the same unit. Update conflicting current prose; keep historical
evidence explicitly historical. A report must not become a second current plan,
and a copied checklist must not reopen completed work or conceal an unfinished
obligation. Current implementation facts belong in Status; acceptance criteria
and independent receiving are separate from those facts.

For theory, the existing [construction procedure](design/theory-development-execution-plan.md#construction-procedure-for-the-successor)
owns how agreed boundaries become an implementation. Preparation, scientific
regression, architectural independence and consumer receiving must remain
distinct in current claims. A documentation refinement cannot mark the next
implementation unit complete; link to that procedure instead of copying another
reset plan into every guide.

Proposed shared boundary, scope or publication changes remain proposals until
their applicable decision and receiving are recorded through the existing
handoff. A sender's commit, test pass or stronger wording alone does not change
another owner's obligations or the user's publication instructions. Publication
packaging follows scientific responsibilities; it must not reshape the successor
around obsolete interfaces. Each receiver reconciles its own current guidance,
without overwriting newer owner work or importing another session's task state.
Record a user decision and affected-owner acceptance separately; neither is
inferred from the other.

This applies equally to all three sessions and adds no runtime agent restriction,
per-edit approval or new policy system. Clear scientific boundaries support
method invention and replacement; they do not freeze an API, mandate a universal
Worker or enlarge reconstruction to include every future research opportunity.

## Required document shape

A maintained document should make these points clear near the beginning:

- its purpose and scope;
- whether it is current, stable, historical, or generated;
- the authoritative implementation or contract when relevant; and
- what the document explicitly does not claim.

Use headings that describe concepts, not dates. Put detailed dated outcomes in
a report. Prefer a link over copying a paragraph from another current owner.

## Language

Write repository-authored code, comments, docstrings, documentation, and other
development text in English. Conversation between collaborators may use any
language. Preserve external scientific source material in its original form.

## Scientific writing rules

- State the exact object and denominator being discussed.
- Separate proposal, construction, verification, identity/equivalence,
  retention, release, and novelty claims.
- Distinguish tests and synthetic controls from real scientific observations.
- Keep negative and interrupted results nonterminal unless their exact claim
  contract supports a conclusion.
- Identify bounded exhaustiveness; never broaden a local result into a family
  census or global classification.
- Record material convention, gauge, field, and source assumptions in the
  owning contract or evidence.

## Paths, commands, and privacy

- Current operational paths must name the live owner, not a deleted predecessor.
- Historical project paths may remain in dated reports and ADRs, subject to
  the [local configuration boundary](PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary).
- Document configuration keys and portable examples; keep concrete local
  values, account aliases and selection order out of prose, evidence names,
  task records and remote configuration. Historical status is no exception.
- Commands must be safe to copy. Destructive or release commands require a
  clearly stated scope and authority boundary.
- Link to repository files with relative Markdown links.

## Update protocol

For a structural or scientific milestone:

1. update the owning code and focused tests;
2. update `STATUS.md`, the roadmap, or architecture only where their owned
   fact changed;
3. revise affected stable designs coherently;
4. add a dated report only when the evidence needs more detail;
5. run stale-path, link, privacy, lifecycle, and documentation consistency
   checks; and
6. review the diff for duplicated current claims before publication.

A change is not documented merely because a new block was added somewhere.
The obsolete current statement must also be removed or clearly made historical.

## Preservation boundary

Repository refactoring may consolidate repeated current-facing prose while
preserving necessary instructions, scope and rationale; shorter text is not
the objective. Git preserves prior versions, not the usability of missing
current guidance. Refactoring must not rewrite released database bytes,
retained scientific artifacts, ADR history, or dated evidence to conform to a
new implementation. Preserve scientific history at its evidence boundary;
keep the living documentation readable at its current-state boundary.
