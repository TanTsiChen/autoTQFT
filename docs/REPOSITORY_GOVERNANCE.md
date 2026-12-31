# Repository governance

**Audience:** contributors changing or publishing repository content
**Status:** active repository policy
**Purpose:** define commit, push, CI and privacy boundaries without creating a
repository automation framework

**On this page**

- [Remote issue tracking](#remote-issue-tracking)
- [Commits](#commits)
- [Pushes](#pushes)
- [Gate applicability contract](#gate-applicability-contract)
- [Repository validation boundary](#repository-validation-boundary)
- [Privacy and history](#privacy-and-history)
- [CI](#ci)
  - [Bounded CI and gate work](#bounded-ci-and-gate-work)
- [Project continuity and current state](#project-continuity-and-current-state)

Repository operations are engineering history. A commit, CI pass or push does
not establish a scientific TQFT claim.

Governance serves the scientific programme. Focused integrity checks required
to preserve the selected claim are mandatory; optional compatibility,
defensive machinery, and release ceremony must not displace implementation or
validation of that claim. “Focused” always means complete for the declared
proposition, never a weakened proposition chosen for speed. The work-priority
owner is the [roadmap](ROADMAP.md); the
[project constitution](PROJECT_CONSTITUTION.md) supplies the durable decision
order. The [development decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
governs task selection and reconsideration, not a new commit/test gate.

## Remote issue tracking

Every issue identified during development, review or scientific E2E work must
be tracked in the remote repository. This applies to theory, full-chain/lattice
proposal and numerical sessions, including defects, operational failures,
scientific capability or qualification gaps, and consequential performance
problems. A local note, trajectory, handoff or PR review comment alone is not
the issue record.

Search existing issues first. Update the existing issue for the same cause and
scope; open a separate issue for a distinct problem. If an accepted repair does
not resolve its declared scope, link the new evidence and reopen that issue
instead of silently treating it as completed. Record newly identified issues
promptly, before a repair or handoff can lose their evidence, including issues
fixed in the same work unit. An unconfirmed concern must be identified as such,
with observed facts separated from the suspected cause; do not report a
hypothesis as a reproduced defect.

Keep each record concrete: affected subject and source revision, observed versus
required behavior, evidence or reproduction, scientific/agent impact, owning
session and affected consumers, and the condition for resolution. Use concise
links to existing evidence and follow the privacy policy; do not publish local
credentials, deployment settings or private paths. If publication is unavailable,
retain a local draft and explicitly carry the pending remote publication into
the handoff; do not claim that the issue was filed.

Link repairs and validation to the issue. Closing it requires evidence for its
stated scope, including the affected real E2E path for scientific-core or
research-loop failures. Follow the
[failure-based validation rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review):
a focused stage pass, another benchmark's success, successful push or CI result
does not establish that the original scientific or research-decision gap is
resolved. Preserve remaining limitations and link separately owned work before
closeout.

An unresolved physical hypothesis or a justified research stop is not by itself
a software defect. Distinguish scientific uncertainty from a demonstrated
capability gap. An issue records work; it does not prescribe a design, expand a
release or block unrelated research. Use GitHub issues and the existing task
ledger; this rule adds no tracker, automatic issue generator or CI gate.

## Commits

Commits may be created automatically when a coherent unit is complete. Before
committing:

1. inspect the current and staged diff;
2. preserve unrelated work;
3. run the focused test for the changed surface;
4. stage only the coherent unit; and
5. use an outcome-oriented message.

A commit does not require every repository test when focused coverage is clear.
Do not keep several already coherent, focused-tested increments in one mutable
worktree merely to avoid local history. Create a local commit at a semantic
checkpoint, and in particular before changing work streams, undertaking a
risky refactor, launching a long computation that should bind an exact source
state, or ending a work session when the increment is otherwise complete.
Candidate or authority-free work is commit-worthy when its exact scope and
nonclaims are explicit; a commit never promotes it to released science.

This is not a clock- or file-count rule. A known-broken intermediate state,
manual partial canonical-data mutation, or diff whose scientific proposition
has not yet been reviewed is not made safe by committing it. Keep such an
increment local only until it reaches the next honest semantic checkpoint.
The repository does not replace Git with a general custom commit framework.
Guarded-tree changes use their committed writers and the explicit
`AUTOTQFT_DATA_COMMIT=1` acknowledgement; append-only checks and ordinary Git
hooks still apply. There is no autonomous scheduler-owned commit path.

Commit authorship always comes from the contributor's standard Git
configuration. Repository tooling does not fabricate a model/vendor coauthor.

## Pushes

Push when an explicitly declared scientific or engineering checkpoint is
complete, when collaboration requires a shared branch, or when an intentional
remote backup checkpoint is needed. A coherent local commit is not by itself a
push milestone. Batch dependent local commits, use focused tests between them,
and run the development-push gate once on the clean final outbound tip snapshot
(`HEAD`). One push may therefore contain several reviewed local commits;
“exact” identifies the one final tip OID and tree being tested, not a
one-commit-per-push rule.

There is no commit-count or elapsed-time trigger for publication. Review
unpushed history periodically so that it remains intelligible and rebases or
upstream divergence do not become surprising, but do not replace a scientific
checkpoint decision with an arbitrary count. Before a push, name the closed
boundary in the roadmap or task ledger and review all accumulated commits as
one outbound unit.

Every push requires:

- a clean working tree;
- a passing run of the one shared development-push gate
  (`scripts/prepush_suites.sh`; see "Current repository validation");
- recorded focused validation for the accumulated commits' changed scientific
  and implementation propositions;
- an ordinary fast-forward update to the intended branch, unless an explicitly
  reviewed privacy-history replacement is required; such a replacement uses
  lease protection and verifies the remote replacement; and
- confirmation that the remote branch contains the pushed final tip.

The project uses standard Git and the user's existing authentication. There is
no credential broker, process supervisor or provider-specific transaction
protocol; the development-push gate, however, is committed machinery.  The
native Git pre-push hook (`scripts/githooks/`, installed through
`core.hooksPath`) is the vendor-neutral default.  The agent-harness hook
verifies that it is installed and delegates to it; if it is absent, the
harness fails closed and asks the contributor to install the native hooks.  It
never hosts the scientific gate under a harness timeout. Local commits use
the focused checks above; the later push tests the exact final outbound tip
snapshot. Thus every supported push proves one push
proposition once. Scientific-milestone and production
activation gates remain separate, stronger propositions under
[ADR 0044](decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md).

## Gate applicability contract

ADR 0044's G0--G6 scientific layers remain in force. This section owns their
selection rules; [`scripts/prepush_suites.sh`](../scripts/prepush_suites.sh)
owns the executable ordinary-push sequence:

- only the fixed G0/G1 development proposition is automatic on an ordinary
  supported local push;
- G2 is selected from an explicit declaration of the changed mathematical or
  implementation proposition and its conservatively known dependencies;
- G3 and G4 run only for an explicit current-provenance or supported
  migration/archive claim;
- G5 runs only to close a named scientific milestone; its exact checks are
  selected from that milestone's current proposition rather than one
  repository-wide historical-package entrypoint; and
- G6 runs only for Stage-I product activation and is currently
  `not_implemented`.

The default shell selection, also available as `--common`, is a bounded
repository and shared scientific check. `--theory`, `--fullchain` and
`--numerical` select their own checks without automatically running common or
other-domain checks. Options can be combined; shared selections run once.
`--theory-regressions` selects the theory checks with complete Worker/method
modules instead of their named subset. It does not add full-chain or numerical
work and is not the whole theory corpus. Ordinary native pushes use only the
common selection; these options are passed to the test script, not to Git.

Cost and applicability are separate. The common selection is deliberately
small; theory construction, enumeration, native equivalence and wider program
regressions can be slow. A slow test remains required when its scientific
predicate is affected. A quick test is not required merely because its file
also contains an important domain test. There is no soft-failure mode. Keep
the existing domain tests and their assertions, exact denominators, adverse
cases and independent methods; select them from the actual change and its
consumers. Do not make every push a replay of every domain.

Changes to Worker dispatch, program contracts, method execution, complete
category intake, validation/feedback or their shared dependencies require the
affected full program regressions and actual consumers. Changes confined to a
particular constructor or mathematical kernel additionally require its own
scientific controls. Review uncertain dependencies conservatively. A common
pass alone does not discharge those G2 duties, and a skipped native control is
not evidence that the native boundary passed.

Automatic escalation into G3--G6, default pre-release compatibility and
path-based or learned selection authority remain prohibited. An unknown
change cannot skip focused validation. Contributors must review the actual
proposition and known dependency closure; neither a metadata validator nor a
gate pass can establish that semantic review.

The human-approved simplification of 2026-09-21 supersedes ADR 0044's static
entry/applicability mirror implementation, not its scientific layering.
Duplicate JSON command/policy lists, their validators and exclusive tests are
retired. All actual scientific tests and the native gate remain. Do not create
another count lock, literal Julia source mirror or replacement selector.

Changes to scientific coverage require explicit proposition/dependency review
of the actual shell and Julia entrypoints. There is no longer an automatic
comparison to a second command list: accidental omissions or reordered tests
must be caught in that review and affected execution. Native-hook controls
retain clean-tip binding, single execution, failure propagation and refusal
when source changes during a push. The harness still only delegates.

## Repository validation boundary

The development-push gate is one script and every supported local push path
runs its common selection. It checks repository integrity, shared exact data
and outcome handling, a small actual complete-category verification/retention
path, lattice algebra and tiny finite-matrix/state-precision controls. It does
not qualify every scientific owner. Native matrix verification, construction
families, equivalence and complete finite corpora retain their affected-domain
qualification and are no longer prerequisites for an unrelated push.

Choose the execution location under the
[test execution boundary](guides/testing.md#choosing-test-execution).
The tiny common numerical checks can run locally; they do not make cluster
access or whole-host allocation a prerequisite for an ordinary development push.

Selections are proposition-deduplicated, not merely filename-deduplicated.
When a broader class/module is selected, it replaces a common subset of those
same tests instead of executing them twice. Consumers may use fixed original
evidence or shared immutable setup when they test reading/transport, but a
constructor or verifier test must still execute its actual scientific owner.
Preserve separate producer/consumer integration and independent qualification.
Sharing a model name does not make two scientific assertions redundant.
Runtime alone never authorizes removing a test or weakening its predicate.

This boundary follows claim authority, never test duration. Activation of an
immutable rule, archive, writer, or product consumer moves its required
proposition to the gate that owns that claim. Candidate packaging,
qualification batteries, and historical replays remain mandatory focused
checks when their own semantics change even when they are absent from the
ordinary gate.

```bash
./scripts/prepush_suites.sh   # bounded common checks; no domain/release claim
./scripts/prepush_suites.sh --theory       # affected theory qualification
./scripts/prepush_suites.sh --fullchain --numerical  # selected shared consumers
```

Before closing a scientific milestone, declare its exact finite proposition,
current inputs, verifier and identity requirements, and any independent replay;
then run those claim-selected checks from one frozen snapshot. There is no
universal G5 command: the former scalar/A1 package entry was specific to one
completed historical milestone and is no longer current execution
infrastructure. A G5 pass closes only the declared milestone claim; it does
not establish a broader external union, empty-state genesis, writer authority,
or product activation. G6 remains a separate product-activation proposition.

Unreleased `@candidate` formats and provenance observations have no default
backward-compatibility promise.  Keep or test an older reader only when an
explicit current migration, frozen scientific archive, or released consumer
requires it.  Current whole-repository Runtime/provenance SHA chains are
reminted for the milestone or release claim that owns them, not merely to
permit an ordinary push.  Per-artifact content validation remains mandatory
whenever that artifact is created or consumed.

No gate uses elapsed time or memory as a scientific verdict. Resource
exhaustion remains an incomplete operational result at the applicable layer.
The agent-harness hook streams the gate and imposes no fixed timeout.

Git permits an explicit hook bypass, and remote CI currently runs privacy
checks rather than reinstalling the scientific Python/Julia stack. Therefore
the native gate is the mechanized floor for supported local push paths, not
remote proof that every reachable commit was tested. A bypassed push is
nonconforming unless the exact final outbound tip already has a recorded
passing gate.
Whether to promote the development scientific kernel to a required remote CI
check remains an explicit governance and infrastructure decision; no current
document may imply that enforcement already exists.

Every development and CI privacy scan is bounded by the delta from main.
A PR uses its event's main base commit; a main push uses the previous main tip;
local development, manual CI and PRs targeting other branches use `origin/main`. The index and working-tree
checks cover changed file versions and non-ignored new files. New commits and
blobs are checked even when a leak was subsequently deleted before the tip.
Unchanged main content and unrelated branches are outside the scan's claim.

Incremental caches remain useful, but can only reduce this main-relative set.
A changed scanner, missing/corrupt cache or missing cached tip rechecks the main
delta, never accepted history. Cache records bind the exact main base, scanner
bytes and checked tip. PRs cache their stable source head; their synthetic
merge result is still checked on every run. A missing main base or shallow
history is an actionable setup error, not a trigger for a repository-wide scan.
There is no scheduled or manual full-history privacy job. A newly discovered
historical disclosure is a separately scoped incident, not ordinary CI work.
Review the final diff and documentation links as part of the milestone review.
There is no generic repository-validator or pre-release compatibility
framework.

## Privacy and history

The scanner is a lightweight deterministic lint for common plaintext leaks.
It checks the main-relative working-tree, index and new-history delta without
printing the matched value or a physical local path. It is not a general DLP system.

If private information enters a commit, deleting it at the tip is not
remediation. For an ACTUAL leak (credentials, personal identity, machine
paths), rewrite the earliest affected commit and every descendant, then rerun
all current repository checks. Credential rotation and cleanup of remote copies
are separate incident actions. The repository does not build a universal
automated history-rewrite service.

Previously accepted historical findings remain documented in their original
review records. They do not require scanner exemptions: accepted main history
is outside the development scan. Newly introduced content has no exemption.

## CI

CI runs on pull requests and pushes to `main`, with a manual incremental
entrypoint. Feature pushes do not also run a duplicate workflow. A PR checks
the synthetic merge result, and a main push checks the actual integrated
commit. Only an older run for the same PR is cancelled by a newer update;
main pushes and manual checks retain independent run identities.

CI checks shell syntax, privacy rules and portable PBS command behavior. These
PBS controls use executable fixtures without cluster credentials; they do not
qualify native-site deployment or perform numerical scientific computation.
The workflow does not install the scientific Python/Julia stack or replace
affected-domain tests and real-agent scientific receiving.

Privacy checks fetch enough Git history to resolve the complete main-relative
delta. Fetching history does not authorize scanning it. Every trigger uses the
same bounded scanner; rule changes and cache state do not change its maximum
scope. Successful scans save the checked-delta cache for subsequent runs. Cache
storage and reuse are optimizations, never scan-scope or scientific policy.

### Bounded CI and gate work

CI and automatic development gates are reviewed for correctness, scope and
whole-run cost. Passing checks do not qualify a change that makes ordinary
iteration repeat unnecessary work. This applies to theory, numerical and
full-chain development alike.

- Define each automatic job's trigger, validation subject, inputs and maximum
  work independently of caching. A missing, invalid or incompatible cache may
  repeat that declared work; it must not silently expand to accepted history,
  unrelated domains or a research campaign. Missing inputs needed to determine
  scope are setup errors. A generous timeout does not repair an excessive scope.
- Give each trigger a distinct purpose. Avoid duplicate feature-push and PR
  runs, cancel superseded checks only for that same PR, and retry the failed
  job without repeating unrelated successful jobs. Expensive audits and
  scientific qualifications require an explicit affected-domain, milestone or
  incident scope. Adding a scientific test to a growing module must not silently
  add its computation to every ordinary push.
- Qualify material trigger, selection or cache changes with small adverse
  controls and actual execution timings. Exercise the relevant cold-cache,
  warm-cache, successive-update and retry paths; include a real hosted run when
  changing CI behavior. Measure checkout, setup, self-tests, checks and cache
  transfer, together with trigger frequency and aggregate runner time, not only
  the optimized inner operation. Reuse evidence for unchanged paths and target
  reruns; do not repeat this entire matrix after every edit.

Record the scope, measurements and remaining limits in the existing PR or
validation report. No additional scheduler, cost-management framework or
per-edit gate is required. Preserve necessary assertions and affected scientific
regressions/E2E checks when reducing routine work; cost control does not justify
weaker scientific acceptance. Cache validity, execution availability and a
scientific result remain separate claims.

## Project continuity and current state

[Project Continuity](../PROJECT_CONTINUITY.md) preserves durable working
experience and proof boundaries. It is not a branch-status report. Current
project coordination, pending work and blockers belong in `docs/ROADMAP.md`
plus the tasks/ ledger. [Project Status](../STATUS.md) owns current facts;
dated reports retain detailed evidence. None of these documents creates
scientific authority.
