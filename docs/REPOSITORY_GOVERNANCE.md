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
The repository does not implement a custom commit program.

## Pushes

Pushes may be automatic under either trigger:

- an explicitly declared milestone is complete; or
- the branch has accumulated at least 15 local commits since its upstream.

The branch must never accumulate more than 20 unpushed commits. From 15 onward,
preparing the next push takes priority over unrelated feature work. Reaching 20
with a failing check blocks further commits until the failure is resolved.

Every push requires:

- a clean working tree;
- all tests and CI-equivalent checks that currently exist;
- an ordinary fast-forward update to the intended branch, unless an explicitly
  reviewed privacy-history replacement is required; such a replacement uses
  lease protection and verifies the remote replacement; and
- confirmation that the remote branch contains the pushed commit.

The project uses standard Git and the user's existing authentication. It does
not implement a push gate, credential broker, process supervisor or
provider-specific transaction protocol.

## Current repository validation

The repository-LEVEL checks are the privacy scanner and its focused synthetic
test; the scientific surfaces (prototype/, kb/) carry their own focused suites.
Before a push, run:

```bash
git diff --check
bash -n scripts/privacy_scan.sh scripts/test_privacy_scan.sh
./scripts/test_privacy_scan.sh
./scripts/privacy_scan.sh all
```

Review the final diff and documentation links as part of the milestone review.
There is no generic repository-validator framework.

## Privacy and history

The scanner is a lightweight deterministic lint for common plaintext leaks.
It checks the working tree, index and reachable history without printing the
matched value or a physical local path. It is not a general DLP system.

If private information enters a commit, deleting it at the tip is not
remediation. Rewrite the earliest affected commit and every descendant, then
rerun all current repository checks. Credential rotation and cleanup of remote
copies are separate incident actions. The repository does not build a universal
automated history-rewrite service.

## CI

CI checks out full reachable history, checks shell syntax, runs the privacy-rule
test and scans the repository. The workflow is intentionally short and should
remain easy to inspect.

## Project continuity and current state

[Project Continuity](../PROJECT_CONTINUITY.md) preserves durable working
experience and proof boundaries. It is not a branch-status report. Current
project coordination, pending work and blockers belong in
[Project Status](../STATUS.md); the canonical stage map is `docs/ROADMAP.md`
(STATUS retains finer phase history). Neither document creates scientific
authority.
