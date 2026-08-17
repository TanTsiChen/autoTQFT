# Repository documentation audit — 2026-07-26

> **Superseded for current coordination (2026-07-27):** this remains a
> historical checkpoint. Its source, resource, and scientific-priority
> corrections remain valid, but its task counts and “authoritative remaining
> order” predate the candidate-scoped discovery boundary. Use the
> [2026-07-27 documentation audit](repository-documentation-audit-2026-07-27.md),
> current ROADMAP §5.1--5.3, and the task ledger for current state.

**Audience:** scientific maintainers, contributors, and future main-agent
implementers

**Status:** checkpoint audit; not a scientific release or theory-completion
claim

**Purpose:** reconcile repository prose with implemented behavior, current
evidence, and the authoritative Track-T closure order before the next push

## Conclusion

The documentation is coherent enough for a development checkpoint after the
corrections below. The repository is not theory-complete: global braided
completeness, refinement enumeration, durable L0 exhaustion, multiplicity,
external source-object resolution, typed characterization migration, final
spine remint, clean-room regeneration, and three-database validation remain
open.

The audit removed several dangerous shortcuts from the written design:

- performance and the 8 GiB development profile do not alter scientific scope
  or evidence;
- `max N = 2` is not a permanent boundary;
- the validation target contains three external databases, not one or two;
- external source capture, our validation-derived data, and our blind product
  DB are different layers;
- neither a T fingerprint nor equal modular signatures establish category
  identity;
- category-coordinate and symmetry-coordinate searches carry different
  completeness propositions and both are required;
- deterministic FIFO execution and strategic main-agent nomination are
  distinct layers; and
- being an agent system does not decide whether a permanent topology-proposer
  subagent is useful.

## Scope and method

The structural pass covered all 98 Markdown files in the repository, including
hidden contributor playbooks. It checked local link targets, fenced-code
balance, conflict markers, and machine-local absolute-path leakage. The
semantic pass compared the constitution, continuity guidance, ROADMAP, status
history, ADR index, design documents, contributor instructions, reports, task
ledger, schemas, writers, tests, and current stored data.

Repository prose was treated according to its declared authority:

1. `docs/PROJECT_CONSTITUTION.md` owns principles;
2. `docs/ROADMAP.md` plus `tasks/ledger.jsonl` own current order and state;
3. ADRs own accepted decisions;
4. design documents own component contracts;
5. `STATUS.md` and older reports are history unless their correction headers
   explicitly promote a current fact.

This was a consistency and evidence-boundary audit, not an independent proof of
all mathematical claims in historical reports.

## Material corrections

### Scientific priority and resources

The constitution, contributor instructions, continuity guidance, algorithm
audit, ROADMAP, and campaign designs now agree that scientific correctness,
completeness, accuracy, and rigor are lexicographically prior to time, memory,
and implementation convenience.

Eight GiB is a soft theory-algorithm development pressure profile. It may expose
avoidable asymptotic work, duplicate representations, poor object lifetimes, or
uncontrolled workers, but it is not a theorem boundary or release condition.
After rules and algorithms freeze, final clean-room regeneration and external
validation normally relax or disable that envelope while retaining telemetry
and host-safety controls. Numerical realization has separate resource profiles.
No RSS band is an implementation target. Wall-clock limits are likewise
optional operational watchdogs (`--budget 0` disables them); diagnostics must
remain bounded rather than becoming a symbolic inner-loop I/O workload.

Operational limits now have an explicit disabled state, and feasible
resource-stopped work remains an active residual until solved. NO-LEAK green
is documented as accounting completeness only; whole-set scientific closure
requires zero named-deferred and resource residuals.

### Finite windows

Rank and fusion-multiplicity bounds are versioned finite propositions. The
current evidence suggesting `max N = 2` for the rank-at-most-6 external
reproduction slice is provisional. A lossless, entity-resolved census of all
three pinned external sources must determine `m_external`; later windows must
deliberately exceed it. No finite multiplicity cap closes the long-term
program.

### C4 and completeness semantics

Historical zero-dimensional counts, bounded solver misses, failed gauge
witness searches, and static subtree counters no longer masquerade as
completeness. The full-ideal child-chart route, exact cover replay, terminal
point checks, and explicit `Aut(N)`-then-gauge membership edges are recorded.
The governed 23-target positive-strata replacement has since passed with 21/21
fresh witness replays; the five named W1 main-slice residuals and later
braided/refinement obligations remain open.

The 199 historical R-spines remain quarantined because the relative R gauge
character had the wrong sign. The 98 F-spines remain valid. The current
coverage audit is intentionally red with 325 entries outside current spine
membership; documentation does not hide them by relabelling stale identities.

### External validation

The external object union has three membership sources:

- online AnyonWiki;
- online Gannon--Hoehn--Yamauchi; and
- the local Kac external database generated from pinned official software and
  a versioned finite query manifest.

Common-mode Kac provenance in some Gannon--Hoehn--Yamauchi rows changes
corroboration independence, not source membership. Every source-local record
must survive inventory; exact entity resolution, not source-count addition or
T-fingerprint deduplication, determines union objects.

The repository now distinguishes:

1. immutable external-source observations and explicit absences;
2. separately linked autoTQFT exactification, completion, and validation; and
3. the union-blind product DB, which contains no external bytes, tags, or
   answer-key scheduling influence.

An external-error claim is a source-version/record/field-scoped theorem
obligation. Parse failure, unresolved recognition, finite search failure, or
one convention mismatch is not such a claim. Strong release-facing claims
require the v2 dossier, complete interpretation audit, independent exact
replay, controls, and expert confirmation.

### Portable source identity and redistribution

External snapshot identity is content, not a local path. The v3 source manifest
hashes exact file bytes and portable normalized relative names with an
unambiguous typed NUL-delimited encoding for directories and files, including
empty directories; it excludes absolute paths, mtimes, permissions, usernames,
and host metadata and rejects symbolic links and special files. Every tree
entry declares its stable logical root: AnyonWiki's resolved `data/` directory
or exactly the configured Gannon--Hoehn snapshot root, never the repo or
external-workspace path. Kac's runtime
codesigning/quarantine work happens only on an ephemeral copy; the pristine
binary must equal the pinned archive member.

The full Kac source capture and validation-derived annex live in the separate
external-data workspace pending an explicit redistribution decision. Git keeps
the query contract, capture code, schemas, tests, and content pins. Migration
copies the same bytes, changes env paths, and runs a non-mutating check; it must
never rewrite expected hashes to fit a machine. Different bytes are a new
versioned source snapshot.

The captured JSON and derived replay are platform-portable. Re-executing the
currently pinned Kac archive member requires a compatible host or virtual
environment; an alternate-platform Kac executable is an independently
versioned corroboration path, not the same source pin.

### Two discovery coordinates

Track T must build both:

- category-coordinate L0 enumeration, which may earn global completeness over
  a declared finite `(rank, max N)` window; and
- symmetry-coordinate construction, which may earn coverage only over a
  frozen root-data/family/operation manifest and retains useful
  theory-to-realization lineage.

Neither substitutes for the other. They merge only through exact category
equivalence. Kac remains downstream validation and cannot seed the symmetry
producer. Partial `N/S/T` is not a complete category and cannot substitute for
complete `F/R` and refinements.

### Agentic control and AI proposal

The target is an agent system with one main agent controlling strategy through
a typed, constrained action surface. The deterministic kernel, verifier,
writers, coverage checks, and human gates—not the main agent—advance
authoritative state.

`harness/system/agent_system.py` now retains the creation-order FIFO execution
and adjudication kernel as a deterministic fallback behind
`main-agent-action@v1`. The tool-free main agent selects one content-bound
eligible action; the kernel rechecks ledger/ruleset/coverage state,
registered capabilities, source mode, campaign snapshot and exact item
accounting before lease. Invalid or stale control consumes no task attempt and
falls back to fresh FIFO. This closes `T-MAIN-AGENT` without giving the model
scientific, writer, or rule authority.

Whether topological-data proposal should be performed directly by the main
agent, delegated to an on-demand worker, or assigned to a permanent specialist
is an open empirical method decision. The provisional router uses deterministic
producers inside their domains, direct main-agent proposal for small
global-context hypotheses, and bounded on-demand workers for independent or
diversity hypotheses. A permanent specialist requires an equal-information,
equal-whole-system-budget comparison against main-agent-direct and
main-agent-only extra-sampling controls. Placement and representation must be
factored. No AI miss has negative or completeness meaning.

### Characterization and construction lineage

The existing opaque `characterization` and `derived` destinations are not a
release schema. Intrinsic category facts, refinement-child facts,
presentation-derived quantities, construction/TQFT lineage, and external
family/fingerprint matches have different subjects and provenance.

All 69 current Gannon--Hoehn-derived fingerprint tags belong in the validation
annex, not the blind product. `T-KB-CHAR` must type and migrate those facts and
independently generate internal construction edges before genesis.

## Current evidence and deliberately open state

| Surface | Current evidence | What it does not establish |
|---|---|---|
| Kac finite source capture | 168/168 query records retained; all terminal; generator, execution/parser backend, query manifest, archive member, capture, and derived binding content-pinned | Kac capability exhaustion, exact S reconstruction, permission to redistribute the full capture, or three-source union closure |
| Kac validation-derived layer | 168 linked entries; zero unresolved source records; exact-S reconstruction explicitly incomplete | Product-DB data or exact identity with an autoTQFT category |
| KB coverage | 98/297 current spines; 199 R-spines quarantined; 387 definitive members + 4848 named-deferred + 325 unaccounted | Accounting green or scientific closure |
| L0 | deterministic complete-run records through rank 7 | durable replayed subtree-cover certificates or rank 8–9 exhaustion |
| Agent system | constrained main-agent nomination over the deterministic execution/adjudication kernel, with exact state/capability guards and FIFO fallback | a justified permanent theory proposer; that remains an experiment rather than an architecture requirement |
| External databases | all three local snapshots are content-pinned | online authenticity reconciliation, lossless all-row inventories, exact object entity resolution, or final one-by-one validation |

## Authoritative remaining order

The detailed dependencies live in ROADMAP section 5 and the task ledger. The
current high-level order is:

0. ✅ complete the post-W7 solver-to-verifier generality gate, including
   explicit classification of empirical routing values and cross-route exact
   differentials; repeat this gate after later theory semantics freeze and
   before clean-room regeneration;
1. ✅ close agent-system increments 4 and 5: current-state wave routing,
   advisory algorithm proposals, the exact knife twin gate,
   machine-attested local harvest commits, and constrained content-bound
   main-agent nomination with fresh FIFO fallback;
2. close multiplicity-free braided completeness and the corrected joint
   quotient;
3. implement compatible-unitary and pivotal/spherical/balanced/ribbon
   refinement profiles;
4. land the symmetry-coordinate contracts and an exact production-blind `A1`
   `N/S/T -> F/R` pilot;
5. run the factorized AI-proposal-placement/representation experiment;
6. land durable L0 cover artifacts, replay ranks 1–7, then enumerate ranks
   8–9;
7. perform the rank-at-most-6 three-source multiplicity census and finish the
   declared multiplicity windows without making them permanent;
8. losslessly inventory and entity-resolve all three external databases;
9. migrate typed characterization and construction lineage;
10. remint the final spine, freeze the rules/source/equivalence snapshot, and
    run union-blind clean-room regeneration plus independent replay; and
11. validate the frozen output one by one against the entity-resolved
    three-database union.

## Mechanical checks at this checkpoint

- 98 Markdown files; zero broken local links; zero unbalanced fenced-code
  blocks; zero conflict markers; zero machine-local absolute paths.
- Task ledger validation passes with 157 events, 41 tasks, and 20 open tasks.
- The source manifest matches the configured portable snapshots.
- Kac backend normalization and source-boundary regressions pass.
- A complete 168-point Kac generative replay from the env-located external
  workspace exactly matches the retained source capture.
- Kac validation-derived regeneration exactly matches that capture, and both
  external JSON artifacts validate against their draft-2020-12 schemas.
- The full hermetic pre-push suite passes. Its source-specific portability
  regressions also pass with every external-source env variable removed.
- The full repository/history privacy scan passes over 29,389 inspected items.

## Boundary of this report

This report approves a development checkpoint only. It does not release a
verifier, certify a complete catalogue, authenticate current online bytes,
grant redistribution rights, close any external-error claim, or authorize
genesis. Any later semantic change must update its owning contract and rerun
the affected evidence rather than editing this report into apparent agreement.
