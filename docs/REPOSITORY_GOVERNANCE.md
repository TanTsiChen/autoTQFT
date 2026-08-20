# Repository governance

**Audience:** contributors changing or publishing repository content
**Status:** active repository policy
**Purpose:** define commit, push, CI and privacy boundaries without creating a
repository automation framework

Repository operations are engineering history. A commit, CI pass or push does
not establish a scientific TQFT claim.

Governance serves the scientific programme. Focused integrity checks required
to preserve the selected claim are mandatory; optional compatibility,
defensive machinery, and release ceremony must not displace implementation or
validation of that claim. “Focused” always means complete for the declared
proposition, never a weakened proposition chosen for speed. The work-priority
owner is the [project constitution](PROJECT_CONSTITUTION.md).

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
One narrow machine path exists for a completed scientific harvest: the
agent-system `harvest-commit` verb may create a local commit only from an
ACCEPTED strict whole-set validation manifest. It still calls ordinary Git and
the native hooks. `AUTOTQFT_MACHINE_COMMIT` is the SHA-256 of the staged
acceptance manifest, whose transitive hashes must cover the exact staged set;
it is not interchangeable with the human `AUTOTQFT_DATA_COMMIT=1`
acknowledgement. The machine path cannot delete files, cannot include an extra
staged blob, cannot bypass append-only checks, and cannot push.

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
never hosts the scientific gate under a harness timeout.  The ops `ship` verb
requires an initially empty index and no worktree changes outside its declared
file set, resolves the checked-out branch's configured remote upstream before
committing, runs the gate once, and pushes the exact tested final tip without
invoking the identical hook again.  A local machine-attested harvest commit
does not run the push gate; it has its own strict whole-set and staged-set
predicates, and the later push tests the exact final outbound tip snapshot.
Thus every entrance
proves one push proposition once. Scientific-milestone and production
activation gates remain separate, stronger propositions under
[ADR 0044](decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md).

## Gate applicability contract

[`scripts/validation_gate_policy.json`](../scripts/validation_gate_policy.json)
is the single executable routing policy for ADR 0044's G0--G6 layers. Its
validator runs before the expensive development suite and mechanically fixes
these boundaries:

- only the fixed G0/G1 development proposition is automatic on an ordinary
  supported local push;
- G2 is selected from an explicit declaration of the changed mathematical or
  implementation proposition and its conservatively known dependencies;
- G3 and G4 run only for an explicit current-provenance or supported
  migration/archive claim;
- G5 runs only to close a named scientific milestone and its explicit
  claim-selected entrypoint is active; and
- G6 runs only for Stage-I product activation and is currently
  `not_implemented`.

The validator rejects automatic G3--G6 escalation, default pre-release
compatibility, path-based or learned selection authority, and any policy that
lets an unknown change skip focused validation. It intentionally does not
infer the actual semantics of a diff or certify that a contributor named the
complete dependency closure; that remains an explicit scientific review
obligation. Evolving the matrix is rule evolution, not an incidental test-list
edit.

[`scripts/development_gate_entry_inventory.json`](../scripts/development_gate_entry_inventory.json)
is the separate static binding of the active G0/G1 shell sequence. It currently
contains 51 ordered entries: 22 G0 and 29 G1; 48 Python commands, two shell
commands, and one Julia aggregate; 18 production-owned, 30 qualification-
owned, and three compatibility-owned entries. Fourteen entries are explicit
temporary transitions with a named blocker and G2/G4/G5/G6 destination. The
inventory and its one-fault controls reject omission, duplication, reorder,
unknown commands, hidden work after PASS, stronger default gates, and Julia
wrapper/body drift. It grants no semantic classification or impact-selection
authority. A coordinated inventory and shell change is human-reviewed rule
evolution; an unknown entry fails closed.

## Current repository validation

The repository-level checks are the privacy scanner and its focused synthetic
test; the scientific surfaces (`prototype/`, `kb/`) carry their own focused
suites.  The development-push gate is one script and every supported local
push path runs it.  Its fixed suite is a cross-cutting kernel, not a claim that every
candidate test in the repository is relevant to every change:

The fixed kernel is proposition-deduplicated, not merely filename-deduplicated.
One integrated vertical may represent shared category algebra in the ordinary
push gate when it calls the same production validators and retains their exact
scientific outcome and authority ceilings. Standalone one-fault suites remain
mandatory affected-semantics checks when their object, dependent-child, or
closure proposition changes; they are not rerun after an unrelated change only
to repeat algebra already exercised by the integrated vertical. Likewise, a
test-only candidate route behind an unconditional public no-write boundary is
claim-scoped: the fixed kernel proves the public route stops before mathematics,
while the complete fault-injected candidate mechanics remain executable for
changes to that candidate. Runtime alone never authorizes either exclusion.

The same rule separates an active scientific identity regression from its
unreleased successor packaging.  The fixed kernel retains the exact SAT
differential over the current 115-ring rank-1--7 corpus because it checks the
present canonical identity and complete `Aut(N)` counts.  LRAT-v2 generation
and replay, the portable certificate package, and the claim-calibrated
canonicalization integration remain mandatory focused checks when those
candidate implementations or contracts change.  Until an immutable rule,
writer, archive, or product claim consumes them, rerunning all three on every
ordinary push would repeat unreleased packaging rather than strengthen the
current scientific kernel.  This boundary follows claim authority, never test
duration; activation of a consumer moves its required proposition to the gate
that owns that claim.

The current discovery regression in that kernel is the compact source-blind
Vec(Z2) production-prefix-to-known-match sentinel. The predecessor complete
proposal-adapter differential remains callable as G2 affected-semantics or
historical qualification and was not deleted. The complete 25F/35R own-canon
batch-versus-singleton qualification remains an explicit claim-scoped test and
never enters ordinary pre-push. The four fixed Julia kernel bodies run in one
shared process through distinct wrapper modules. The aggregate creates no
shared verdict object, but Julia/package startup and runtime state are shared;
the wrappers are not evidence of process isolation.

The measured proposition map, retained scientific boundaries, and staged
solver--verifier refactor order are recorded in the
[2026-08-20 duplication/performance audit](reports/solver-verifier-duplication-performance-and-gate-audit-2026-08-20.md).

```bash
./scripts/prepush_suites.sh   # repository checks -> conservative current
                              # scientific kernel -> explicit nonclaim
```

Before closing a scientific milestone, its stronger gate must pass:

```bash
./scripts/scientific_milestone_suites.sh \
  --archive-directory ARCHIVE_DIRECTORY \
  --package-id MILESTONE_PACKAGE_ID \
  --output ABSENT_RECEIPT_PATH
```

The entrypoint rejects implicit inputs and consumes exactly one already
published self-contained package. The finite 2026-08-15 scalar/A1
returned-batch instance has passed its independent package replay. This closes
only its declared finite validity, equivalence-partition, A1-intersection, and
current-terminal propositions. It does not establish the broader
fresh-end-to-end, immutable-release, external-union, empty-state genesis,
writer, or product propositions. A later G5 claim requires its own package and
absent receipt target. G6 still requires the repeated source-blind empty-state
and complete authenticated three-database union propositions in the roadmap.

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

The per-operation content scan is INCREMENTAL against a verified frontier and
binds the current `HEAD` lineage (only bytes not proved at the prior frontier
are re-judged; a ruleset change, missing frontier or missing recorded tip
forces the cold current-lineage rescan automatically). A frontier produced on
another branch remains safe because the set difference scans every current
`HEAD` object not reachable from that proved tip. `privacy_scan.sh all`
deliberately remains the all-ref full audit: CI re-runs it weekly and on manual
dispatch. This separation prevents a push status from being attributed to an
unrelated fetched branch without hiding repository-wide debt.
The standalone `staged` mode means the staged delta relative to `HEAD`, not a
rescan of every unchanged index entry; for an unborn repository the complete
index is necessarily that delta. Complete `all` and `incremental` modes retain
their full worktree/index/history or frontier coverage respectively.
Review the final diff and documentation links as part of the milestone review.
There is no generic repository-validator or pre-release compatibility
framework.

## Privacy and history

The scanner is a lightweight deterministic lint for common plaintext leaks.
It checks the working tree, index and reachable history without printing the
matched value or a physical local path. It is not a general DLP system.

If private information enters a commit, deleting it at the tip is not
remediation. For an ACTUAL leak (credentials, personal identity, machine
paths), rewrite the earliest affected commit and every descendant, then rerun
all current repository checks. Credential rotation and cleanup of remote copies
are separate incident actions. The repository does not build a universal
automated history-rewrite service.

For content judged NOT to warrant a rewrite (the lead's ruling, 2026-07-22:
soft identity signals such as quoted conversation language, where a rewrite's
graph cost exceeds the signal's harm), the scanner carries a NAMED,
content-addressed debt list inside its own source (exempt commits/blobs,
visible in review, scrubbed if a rewrite ever happens for stronger reasons).
Silent suppression is forbidden; a debt entry is a documented decision.

## CI

CI checks out full branch/tag history, checks shell syntax, and runs the
privacy-rule test. Push and pull-request jobs scan the triggering `HEAD` and
its reachable history; weekly/manual jobs explicitly scan every fetched ref.
It does not install or exercise the scientific Python/Julia stack. The
workflow is intentionally short and should remain easy to inspect.

## Project continuity and current state

[Project Continuity](../PROJECT_CONTINUITY.md) preserves durable working
experience and proof boundaries. It is not a branch-status report. Current
project coordination, pending work and blockers belong in `docs/ROADMAP.md`
plus the tasks/ ledger ([Project Status](../STATUS.md) retains finer phase
history). None of these documents creates scientific authority.
