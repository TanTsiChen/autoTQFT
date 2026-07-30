# Repository governance

**Audience:** contributors changing or publishing repository content
**Status:** active repository policy
**Purpose:** define commit, push, CI and privacy boundaries without creating a
repository automation framework

Repository operations are engineering history. A commit, CI pass or push does
not establish a scientific TQFT claim.

## Commits

Commits may be created automatically when a coherent unit is complete. Before
committing:

1. inspect the current and staged diff;
2. preserve unrelated work;
3. run the focused test for the changed surface;
4. stage only the coherent unit; and
5. use an outcome-oriented message.

A commit does not require every repository test when focused coverage is clear.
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

Pushes may be automatic under either trigger:

- an explicitly declared milestone is complete; or
- the branch has accumulated at least 15 local commits since its upstream.

A coherent local commit is not by itself a push milestone. Batch dependent
increments locally and use focused tests between them; do not push merely to
checkpoint progress. Before a milestone push, name the closed scientific or
engineering boundary in the roadmap or task ledger and review the accumulated
commits as one outbound unit.

The branch must never accumulate more than 20 unpushed commits. From 15 onward,
preparing the next push takes priority over unrelated feature work. Reaching 20
with a failing check blocks further commits until the failure is resolved.

Every push requires:

- a clean working tree;
- a passing run of the ONE pre-push gate script (`scripts/prepush_suites.sh`;
  the script owns the exact suite list — see "Current repository validation");
- an ordinary fast-forward update to the intended branch, unless an explicitly
  reviewed privacy-history replacement is required; such a replacement uses
  lease protection and verifies the remote replacement; and
- confirmation that the remote branch contains the pushed commit.

The project uses standard Git and the user's existing authentication. There is
no credential broker, process supervisor or provider-specific transaction
protocol; the pre-push GATE, however, is committed machinery: the same suites
script runs from the native git pre-push hook (scripts/githooks/, installed via
core.hooksPath — the vendor-neutral floor that meets ANY process pushing
through git), from the agent-harness Bash hook (scripts/hooks/prepush_gate.py),
and from the ops layer's ship verb (prototype/ops.py) — one gate, all
entrances, standard Git underneath.

## Current repository validation

The repository-LEVEL checks are the privacy scanner and its focused synthetic
test; the scientific surfaces (prototype/, kb/) carry their own focused suites.
The pre-push gate is ONE script and every push entrance runs it:

```bash
./scripts/prepush_suites.sh   # privacy self-test -> privacy_scan.sh incremental
                              # -> the focused prototype + agent-system suites
                              #    (the script owns the exact list)
```

The per-operation content scan is INCREMENTAL against a verified frontier and
binds the current `HEAD` lineage (only bytes not proved at the prior frontier
are re-judged; a ruleset change, missing frontier or missing recorded tip
forces the cold current-lineage rescan automatically). A frontier produced on
another branch remains safe because the set difference scans every current
`HEAD` object not reachable from that proved tip. `privacy_scan.sh all`
deliberately remains the all-ref full audit: CI re-runs it weekly and on manual
dispatch. This separation prevents a push status from being attributed to an
unrelated fetched branch without hiding repository-wide debt.
Review the final diff and documentation links as part of the milestone review.
There is no generic repository-validator framework.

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
