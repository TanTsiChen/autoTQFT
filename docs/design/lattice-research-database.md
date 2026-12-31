# Lattice research database

This design covers the shared index over lattice research, its provenance and
its consuming boundary. Research history and original materials have their own
owners and remain usable independently of the index.
The [record core](../../prototype/autotqft/lattice/catalogue.py) owns SQLite
transactions, immutable indexed descriptions, relations, scoped statements and
queries. The [receiving layer](../../prototype/autotqft/realization/research_catalogue.py)
reads producer products and prepares ordinary research resources. Scientific
producers retain their original evidence and authority. The DB neither chooses
research directions nor grants scientific acceptance.

**On this page**

- [Research history, materials and the database](#research-history-materials-and-the-database)
- [Task conversations and scientific handoffs](#task-conversations-and-scientific-handoffs)
- [Records, original evidence and identity](#records-original-evidence-and-identity)
- [Scientific judgments and novelty](#scientific-judgments-and-novelty)
- [Ingestion and shared use](#ingestion-and-shared-use)
- [Retrieval and research consumption](#retrieval-and-research-consumption)
- [Qualification](#qualification)

The design follows the scientific objects and their responsibilities. It does
not inherit the testset catalogue's primary keys, phase-label requirements or
paper-only study model. Existing interfaces are reused where they implement
the needed responsibility; implementation size is not an architectural rule.

## Research history, materials and the database

| Object | Responsibility |
| --- | --- |
| Task conversation | Native messages, tool interaction and transient context for one task and role. Its original host owns persistence and recovery; it is not a shared research input. |
| Research history | The retained trajectory of questions, attempted mechanisms, revisions, checks, observations and decisions, including uncertainty, failures and reasons for changing direction. Its original research owner preserves sequence and context. |
| Research materials | Papers, notes, derivations, code, model definitions, raw data, reports and partially formed ideas. They can be inspected, cited and used without a DB entry or a common classification. Access and evidence qualification remain with their existing owners. |
| Database | A derived, explicitly scoped index of selected descriptions, relationships and assessments that supports discovery and cross-inquiry reuse. It is neither a complete research memory nor the authority for available scientific capabilities. |

Research creates history and materials; selected descriptions can enter the DB.
A query can point a researcher back to those originals. Direct reading, supplied
history, existing literature tools and new research remain independent paths.
No mandatory sequence of classify, admit, query and construct is introduced.
The four record kinds below describe this index's representation, not the set
of legitimate research outputs or ideas.

An unfinished derivation, unclassified mechanism or material without a known
order identity stays with its original owner even when it cannot yet be mapped
usefully into this index. Indexing failure, delay or missing coverage does not
erase it or turn into a failed scientific attempt. Record selected omissions;
do not invent classifications merely to make ingestion succeed. Indexing never
authorizes deleting original material or replacing detailed history with a
summary. Existing retention and scientific-reader requirements still apply.

## Task conversations and scientific handoffs

A scientific task owns its question, role, allowed inputs and original work.
Its native conversation remains within that task and role. Same-task recovery,
authorized account changes and supported context replacement preserve that
identity and its work; another independent task receives selected research
products rather than inheriting its conversation. A long-lived portfolio owner
can retain its own coordinating task and receive child deliveries. A different
geometry, bond dimension or tool call is not by itself a new task. Existing
Program/Host and native host boundaries own these identities and lifetimes;
the catalogue adds no session registry or conversation runtime.

Reusable scientific history is distinct from the raw conversation. At meaningful
product or decision boundaries retain the question, physical definition,
mechanism, source inspection, evidence, interpretation and relevant continuation
or stop reason through the existing record writers. Preserve original task and
role attribution, applicability, uncertainty and source bindings. Store original
papers, code, arrays and reports with their existing owners. Indexing may follow
original publication; unavailable indexing cannot erase the delivery or suspend
unrelated science. Selected unindexed material remains usable.

Cross-task discussion uses the existing communication channels. A scientific
handoff identifies its source task/role, intended recipient and question,
selected products or record references, applicability and uncertainty, and the
requested decision or action. Small questions and clarifications do not need a
complete model dossier, DB admission or human approval. Send the information
needed for the question; do not broadcast native conversations or require
routine reading of every peer's progress.

The receiver checks association, original evidence and role exposure at their
existing boundaries, then records consequential adoption, disagreement or the
remaining question in its own research decision. Arrival does not establish
reading, acceptance, new investment or permission to run computations. A stopped
inquiry and its original results retain their disposition; changed task names,
new conversations or new catalogue snapshots do not renew it. Meaningful
scientific use is assessed from the resulting decision, not inferred from a
lookup count or acknowledgement.

Target-aware owners, proposers and comparison roles can receive appropriate
research records. Blind NUM receives only physical inputs, a neutral question
and eligible numerical history through its existing preparation owner. A message
or catalogue cannot bypass this boundary with expected order, rank, S/T or
novelty judgments. Facts, interpretations, target match and novelty retain
their separate scientific meanings.

The current ordinary-file adapter indexes one explicitly selected Program
inquiry through `research_catalogue.inquiry_records`. Program resolves aliases
to the original and checks its reserved episode and retained Host investment/
owner-input association before reading role reports. Matching input bytes or
sharing a directory alone cannot attribute a report to another inquiry. This
check reads the existing association without binding or admitting work; paused
and closed originals remain readable. Unstarted inquiries can still contribute
their selected inputs and decisions without reports. The adapter checks frozen
inputs and retains owner decisions. It does not enter Host, scan peer workspaces, restore
native history, infer scientific claims or copy input catalogue contents.
Missing role deliveries remain declared omissions; malformed selected originals
fail that import without publishing a partial batch.
Report and attachment descriptions use structured JSON only when object keys
are unambiguous, values are finite and the view is UTF-8 encodable. Otherwise the
complete original text is preserved, including contrary assertions and duplicate
keys; indexing does not repair or adjudicate the producer's text.

Numerical observations use ordinary floating-point values. Import does not
require decimal-token equality, exact rational conversion or a new accuracy
threshold. Sizes, counts and indices retain their producer-defined integer
meaning; original file bindings identify the source bytes independently of a
parsed JSON view. Exact mathematical validation belongs to its scientific owner.

An inquiry's input/question roots depend on its original request and frozen
inputs, not its later investment scope. Acceptance and subsequent reports or
decisions link to those same roots; investment scope stays with the linked
reports and decisions. Exporting later evidence is explicit and does not change
an earlier frozen snapshot.

`research_scope.prepare(..., handoffs=...)` selects frozen catalogue snapshots
with a receiving purpose for the new owner's task. The recipient is that
prepared task, while source requests/roles and scientific scope remain in the
selected records. The shared prompt exposes locations and purposes, not another
task's active instructions or transcript. This is owner preparation, not an
automatic numerical grant; other target-aware consumers use the existing
typed `research_catalogue` task resource. An old inquiry keeps its original
selection. Actual native-owner adoption and task/conversation enforcement remain
separate qualification under [#678](https://github.com/TanTsiChen/autoTQFT/issues/678);
input and record controls alone do not establish those outcomes.

## Records, original evidence and identity

Four record kinds share one storage/query contract:

| Kind | Meaning |
| --- | --- |
| `model` | A particular physical definition and its declared restrictions, including a source-defined model whose machine input is pending. |
| `research` | A question, construction idea, proposal attempt, revision rationale or continuation/stop decision; no valid Hamiltonian is required. |
| `evidence` | A scoped analytical/numerical observation, attempted calculation, inspected source or report. Failed executions remain attempts. |
| `assessment` | Interpretation of selected subjects and evidence, including competing hypotheses, corrections, model relationships and novelty. |

Every record has a title, origin, data, relations and statements. Origin
names the source kind, stable source key, original resource and exact byte binding.
Descriptive record scope and origin authority notes are optional; retain them
when informative without requiring placeholder text. Their absence supplies no
scientific applicability or qualification. Structured statements still retain
their subject, evidence and scoped reasoning. Original documents and arrays remain with their producing
owner. The catalogue stores descriptions and references; it is not another
numerical archive. Imported text retains its original meaning. A successful
import checks structure and correspondence, not the truth of a scientific claim.

The record ID is a content hash of this description, including its provenance.
It identifies neither a physical equivalence class nor a new discovery.
Different producing origins remain attributable even if H is byte-identical.
Testset numbers, literature family names and run revisions remain source aliases.
The same physical model may have multiple representations, parameter studies
and independent proposals. Hash equality, different file names, identical target
orders and shared mechanisms do not decide those physical relationships.

Relations connect exact recorded descriptions. Common meanings include `studies`,
`reported_in`, `revision_of`, `corrects` and `available_research_context`.
They retain their declared meaning: available context does not prove that an
agent used it, and a relationship annotation is not a qualified equivalence proof.
Where a comparison is unresolved, preserve that uncertainty and the original
references rather than silently merging models. There is no requirement to solve
general Hamiltonian equivalence before retaining or studying a model.

## Scientific judgments and novelty

A statement has `aspect`, `status`, `subject`, `scope`, `reasoning` and
`evidence` references. Aspect and status are explicit producer declarations;
the core does not implement phase-specific rules or evidence scores. Queries
can filter an exact aspect/status pair. Missing statements remain unassessed.

Maintain separate aspects for existence of intrinsic topological order,
identification of that order, target correspondence and novelty. A candidate
with adequate scoped existence evidence and incomplete S/T is a useful asset;
its identity and target match may remain unresolved. The intended target is
not an observed identity, and SUPPORTS_TARGET from a scoped comparison cannot
automatically become a proved realization. Numerical quality, applicability and
the existing comparison axes retain their original meanings.

For interoperable queries, producers can use the aspects `existence`, `identity`,
`target_match` and `novelty`, with statuses whose meaning they declare. These
names do not require a categorical identity, a positive result or a common
evidence threshold before retaining research. Original report vocabulary remains
available in its source data.

Scope identifies parameters, geometry, restrictions, finite-size reach and
relevant conventions. Different regions of one model can support different
conclusions. Conflicting results remain separately readable. A correction or
withdrawal links to the older assessment with its reason; it does not overwrite
the original or turn repeated analysis of the same states into independent data.
Changed Hamiltonians or restrictions do not automatically inherit checks.

Origin and novelty are independent. Record known model families/mechanisms,
specific-model matches or modifications, and the evidence for any claimed new
contribution. An independently obtained known model has both a project origin
and a literature match. A known mechanism may produce a proposed new Hamiltonian;
an existing model may acquire new phase evidence. A new size, solver or parameter
point alone does not establish a new model family. Record the prior-art search
scope and date; absence from the testsets, DB or a bounded search is not proof
of novelty. Later discoveries can revise that assessment without erasing origins.

Unsuccessful, inconclusive and adverse results are retained with their limits.
A failed calculation, incomplete measurement or scoped negative result is not
an unrestricted no-go. An exclusion needs its assumptions, coverage and argument.
A checkpoint's choice to stop investing remains a research decision under
current evidence, cost and alternatives. Retrieval summaries preserve these
distinctions and cannot turn failure history into an automatic blacklist.

## Ingestion and shared use

The current receiving adapters accept reviewed literature, committed lattice
outputs, explicitly bound documents and previous catalogue snapshots. Both old
and newly produced research use these same public operations. Other producers
can submit the common record contract without adding cases to the core.
The literature adapter preserves paper claims, measurement scope, adverse
evidence and source versions. Each model record retains the producer's declared
physical-input source commit beside its input paths and hashes, including in a
selected snapshot. This is source attribution, not an access grant or scientific
qualification. Its two Ising controls remain controls and do not become initial
topological assets.

A lattice-run import selects that run's committed outputs. It does not
recursively import input catalogues or attach every available DB record as a
relation to a new proposal. Actual source references and the original input
binding remain with the research product. Import a prior snapshot separately
when its coverage is desired. Exposure to a catalogue is distinct from reading,
citing, reusing or independently confirming any item in it.

Producer reads and record preparation precede indexing. One SQLite transaction
publishes a complete import; concurrent callers serialize at that boundary.
Repeated imports of the same records are idempotent. A failed batch preserves
the previous committed index. The selected sources, original bindings and any
declared omissions accompany each import. Coverage describes those selections,
not all literature or project history. A reader sees one consistent snapshot
of records and coverage. The DB is not a scheduler or an exclusive reservation
system for research directions.

Selected exports read the requested roots and necessary dependencies, rather
than decoding every stored description. Their coverage contains the original
imports that contributed those records; unrelated imports are excluded. A shared
import's declaration and omissions remain intact, not rewritten into purported
per-record coverage. Full exports retain all indexed coverage. Record IDs and
historical snapshots do not change when these internal reads are narrowed.

Construction adapters build descriptions; public ingest/read operations validate
them. Reuse checked bytes and serialized records within the owning operation.
Owner-task preparation returns its already selected materials; a later cold
read checks the original bindings again. No persisted trust flag or cross-call
filesystem cache substitutes for that check.

Large evidence remains in its existing storage. Explicit source bindings and
document pointers permit a later original read; indexing a historical record
does not promise that every external file will remain available forever.
Reopening an original verifies its binding through its owning reader. Missing
or changed bytes must remain unavailable rather than being replaced silently.

Program retains the file versions explicitly selected by `dispose` and `renew`
before publishing the decision, so later working-note edits do not change its
evidence. These copies use the existing material writer and file bindings;
prepared inputs and role products retain their existing ownership. Old decision
references are not rewritten: recover unavailable versions explicitly and keep
later drafts distinct from the evidence originally selected.

The inquiry adapter indexes these selected documents as cited evidence records.
UTF-8 text/JSON remains readable in a selected snapshot without the old task
directory; binary content stays with its material owner and the coverage
explicitly reports the omission. Use a selected readable description for a
large artifact's relevant interpretation.
Known non-text/compressed file types and raw binary control bytes are not
embedded merely because they decode as UTF-8. Unknown extensions can still
carry ordinary readable notes; this selects a catalogue representation, not
inquiry admission or scientific validity. Original bindings remain available.
The adapter does not discover arbitrary decision notes or infer investment
dispositions from them. Owner decisions preserve their inquiry scope; they are
neither phase exclusions nor automatic completion of a candidate or Search.

## Retrieval and research consumption

Live SQLite queries and frozen agent snapshots use literal, case-insensitive
terms over the complete indexed description, plus optional record kind, origin
and statement aspect/status. All terms must match. Pages expose the total and
next offset; no unseen top-k truncation, scientific ranking or success filter
is applied. A future ranking method must keep its heuristic status and coverage
visible. An empty result describes only the selected catalogue.
Live query coverage describes imports contributing to the returned page, not
the full searchable corpus. Explicit full export provides that corpus coverage.
Frozen queries retain the supplied snapshot's already selected coverage. Missing
optional snapshot explanatory prose does not prevent its records being read;
the consumer still treats all indexed assertions as source descriptions.

These queries can still have coverage and vocabulary bias. Testset seeding,
lexical terms, available structured descriptions, repeated provenance and the
first displayed page can make familiar constructions more visible. Display
order and hit counts are not scientific preference, independent evidence or
research value. Relevant material can be unindexed, differently described or
not yet produced. Do not infer permission or impossibility from index membership,
require a matching DB mechanism, or automatically exclude a direction because
another inquiry investigated it. Scoped failures can inform a new question;
different physical regimes and genuinely new evidence can justify revisiting it.
No quota for leaving the DB or using a new family is imposed either.

Queries can concern mechanisms, physical ingredients, obstacles, parameter
regions or unresolved identity. A known order label is never required.
The research objective and explicit physical constraints define the search
space; testsets provide initial assets. Proposers may reuse known constructions,
explore outside the database or revisit a direction with a scientific reason.
Database popularity and novelty alone do not determine continuation.

`task_resource` exports a content-named `research_catalogue` input. The existing
task owner freezes it, and `lattice-proposal.catalogue` exposes query and read
locations. Ordinary `read` retrieves a full selected record. Candidate retention
and cold continuation preserve the bound catalogue context; adopting a newer
snapshot does not overwrite an earlier one. Research/check continuation also
preserves that typed context before a valid candidate exists, whether or not
the current decision cites the catalogue. Search exposure is explicit and
does not establish autonomous rediscovery or use of every available record.

An ordinary selected snapshot follows outgoing dependencies. To receive later
evidence from an older subject, the caller explicitly supplies `related` with
the incoming relation names relevant to that question, for example `studies`
and `corrects`. This also follows statements whose subject is selected, including
conflicting statements. It repeats that incoming traversal for the discovered
descriptions, then adds their outgoing dependencies. A shared paper or comparison
model reached only as a dependency does not become a discovery root. An explicit
empty relation list receives subject statements alone; omission preserves the
original dependency-only behavior. Unknown producer relation names are allowed.
The snapshot records the selected roots and relation names. These are receiving
choices, not a latest-wins rule, a physical equivalence claim or a complete prior
art search. Select additional roots when their incoming history is relevant.

Export can compare a previous frozen snapshot and report added and omitted
record IDs and the original snapshot binding. Omission may reflect a changed
selection, not withdrawal or refutation. Import, export and this comparison do
not update an active task. At an explicit successor boundary, the existing
`inherited_context(current=...)` owner preserves old context as historical
references and selects the new catalogue. A report can render that same snapshot
without maintaining a second scientific assessment table.

Catalogue origins locate evidence but do not grant it. Select relevant original
documents and attachments through `materials.select` with their bindings and
the existing task owner; the Worker reads those authorized originals. A cold
selection refuses missing or changed originals. A running Worker retains the
immutable bytes it already checked, without substituting a catalogue summary.
Observable definitions, units, geometry, numerical limits and paper-version/
equation mappings stay in those original descriptions; missing definitions and
unresolved relations are not filled in by the receiver.

Catalogue parsing and validation occur on an explicit lookup, not on proposer
startup. An unreadable optional index makes that lookup unavailable with its
original error; it does not return an empty scientific answer or disable reading
other materials and creating research products. Original task/source bindings
are still checked by their owners; this separation does not accept changed
evidence. Supplying no catalogue is supported.

Role isolation belongs to the consuming boundary. Proposers and evaluators can
read target-aware sources; blind numerical tasks receive physical inputs and
eligible blind history through their existing preparation owner. A catalogue
cannot be relabeled as a general numerical reference. Source-informed research
and source-blind qualification retain their declared exposure. Database access
adds no numerical method, release measurement or target-answer disclosure stage.

## Qualification

Qualify unknown-identity candidates, pre-Hamiltonian failures, known models with
new evidence, distinct parameter scopes, correction history, origin retention,
shared-data dependencies, concurrent import and transaction failure. Exercise
public Worker lookup, original-product ingestion, writeback and cold continuation
with the DB file unavailable after export. Cover repeated pre-candidate
continuation with and without catalogue citations, including invalid proposals.
Check numerical input isolation and
actual historical products separately from synthetic scientific assertions.
Exercise absent, empty and unreadable indexes while reading unindexed materials,
forming proposals and receiving their outputs. Inspect actual agent use for
unsupported exclusions, dependence on familiar terminology, lost original
context and unjustified convergence between research lines. Engineering controls
can establish independent access paths; they do not prove absence of behavioral
bias or improved discovery.
Broad historical backfill, arbitrary equivalence checking and all numerical
capabilities are not prerequisites to useful research consumption.
