# Documentation policy

Documentation must make the scientific state easier to inspect than the Git
history, not reproduce the Git history in prose.

## One fact, one current owner

Current-facing information has one canonical owner:

| Information | Owner |
|---|---|
| present scientific and code state | `STATUS.md` |
| priorities, order, milestones, and open work | `docs/ROADMAP.md` |
| live module and language ownership | `docs/ARCHITECTURE.md` |
| installation and operational commands | `docs/INSTALL_AND_OPERATE.md` |
| durable collaboration lessons | `PROJECT_CONTINUITY.md` |
| detailed task events | `tasks/ledger.jsonl` |

Other documents link to these owners. They may summarize a stable premise in
one sentence, but they do not maintain a competing timeline or priority list.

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

Review the whole repository's documentation, including historical reports,
decision records, retired designs, task/recovery records, examples and generated
views, as well as maintained guides, runtime skills and authoring templates.
Old pages remain reachable through search and citations. Document class selects
the editing method; it does not exclude a page from review.

Correct current instructions in place. Preserve historical decisions, measured
results and their producing-source scope; correct misleading applicability,
supersession and navigation without rewriting the original scientific claim.
A historical "accepted", "current" or "next" is not today's release requirement.
Where an old source path has retired, cite its recoverable producing revision,
not a replacement implementation that did not produce that evidence. Do not
restore code or rewrite historical commands just to make an old walkthrough run.

A filename containing `review` or code labelled `claim-scoped` does not make
current instructions historical. Mixed documents need explicit boundaries.
Future designs must not silently become present research prerequisites.
Review recovery state against the current roadmap without rewriting ledger
events or silently dropping unfinished duties. Update generated views through
their existing source and renderer.

Corpus coverage does not transfer domain ownership. A theory-led pass follows
theory instructions and claims wherever they occur, including historical and
cross-session documents. Shared category meanings and receiving contracts need
the affected owners' co-review. Numerical algorithms, scientific acceptance and
current execution status remain with the numerical owner; the same applies to
lattice research with its owner. Record a cross-domain discrepancy and its
supporting evidence for owner review, rather than inferring a new plan or
claiming that domain's audit is complete.

An inventory records coverage and dispositions, not semantic approval. Review
current assertions against the implementation and affected consumers, remove
competing current claims, and then review the combined result. Use the existing
work-unit records; no new registry or per-edit audit gate is required.

For a development-policy correction, inspect current instructions and the
historical references they rely on, including supersession chains; change only
affected text. The shared
[decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review) has one
owner; other guides link to it. Do not copy development release constraints into
runtime scientific-agent skills or call a targeted consistency pass a complete
scientific/semantic audit. Documentation work also needs a finite outcome.

### Reconstruction guidance

Theory, numerical and lattice reconstruction use the
[joint scientific boundaries](design/fullchain-p1r-replacement-plan.md#reconstruction-inheritance-rule)
and their agreed finite responsibilities. Distinguish a required scientific
capability from the predecessor's implemented interface. Operating examples,
historical reports, passing fixtures and provisional replacements do not make
old object shapes, protocols or host dependencies successor requirements.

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
