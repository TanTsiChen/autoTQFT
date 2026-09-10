# Collected numerical execution provenance

This correction addresses a P2 finding in the connected C reader. Changing
only the analysis ledger's job, request, collection binding or terminal state
previously left `reopen_numerical` accepting the original numerical attempts.
Deleting the execution record also passed. Numerical file integrity remained
checked, but the operational attribution could contradict the retained result.

## Changed behavior

`numerical_jobs` uses C's existing public prepared specification and verifies
its canonical bytes against the original request binding before collection.
The complete producer output and original operational result remain unchanged.
A fresh analysis collection additionally retains `execution-request.json` and
its `execution_request_binding` in the source-computation record.

`study_handoff` requires the analysis execution record to match the retained
result's request, collection binding and successful terminal state. For new
collections it hashes the retained request and checks its original job ID.
Missing or changed request bytes, inconsistent bindings, and unaccounted
operational files are rejected. The complete original producer inventory
continues to be checked.

The raw request stays outside the blind resource catalogue. `numerical_program`
preserves its binding through the existing closed history format. This change
does not modify C's executor API, source selection, resource admission, controls,
solver behavior or numerical coverage.

## Historical boundary

Completed archives are not rewritten. Earlier collections did not save the
request bytes; their request/result/state joins are now checked, but their job
ID remains syntactically checked rather than independently proven from the
missing request. No retrospective stronger attribution is claimed.

A fresh context can collect the same old C job, retain its existing request and
gain the new check without submitting a job, rerunning a solve or changing the
old collection. Reopening requires neither the old installed runtime nor SciPy.

## Qualification and handoff

The isolated change starts at integrated main `5d74a623`. Work key
`c-provenance-s3bwn09r` retains commands, logs and private control fixtures.
The 7,560-entry qualification manifest has SHA-256
`445a3883b381251e09411bc42fb6cca198ba6185fd9bfd1c5d9379d72ec3014d`;
all bound bytes, modes and symlink targets remain unchanged through the gate.
Subsequent report and task events record the completed results.
The new execution-ledger regression fails before the fix in five cases; the
original review evidence remains under work key
`c-integration-review-vunqpjev`.

- All 89 selected numerical execution, collection, policy, first-round,
  history, handoff and partial-study tests pass in 30.964 seconds. The runner's
  maximum reported RSS is 124,518,400 bytes with zero process swaps; detached
  test jobs retain their separate explicit allocations.
- TypeScript build and both actual DSH disposal/reconnection controls pass:
  dense and partial computations survive agent/worker exit and are collected
  by fresh hosts, preserving one job and the original producer bytes.
- The new controls reject changed job/request/collection/state, a missing
  execution record, lost or changed retained requests and an undeclared request
  file. They also cover historical-format reading and blind-history transfer.
- Both original E episodes, the actual partial-spectrum episode and two
  pre-fix persistent DSH studies reopen in the base client without SciPy.
  Recollecting the two old jobs verifies their original requests in new
  contexts. All 318 checked original files remain unchanged; solver imports,
  dense solves and runtime qualification are disabled in this control.
- Ordinary G0/G1 passes in 273.21 seconds, with maximum reported RSS
  3,115,663,360 bytes and zero process swaps. The initial gate stopped at a
  privacy finding in the temporary local build-dependency symlink; removing
  only that link allowed the complete gate to pass without source changes.
  The original failure is retained. An initial archival probe also stopped
  before reading data because it imported optional SciPy; the successful base
  client control explicitly forbids that import.

The task is tracked as `T-FULLCHAIN-C-PROVENANCE`. The handoff changes three
existing production owners and their collection tests; it adds no execution
owner, solver, dependency or schema version. Shared integration should apply this
bounded delta and replay its task events through the existing ledger writer.
The minimal-context patch passes application checks against main `5d74a623`
and the ED study branch `bd494b4a`; the latter has a separate memory-preflight
change beside the constructor insertion. This is textual compatibility, not
qualification of that combined ED tree. Existing D/F work follows the
[roadmap](../ROADMAP.md#parallel-category-to-lattice-development). The active
theory checkout and its running computations are outside this change.

## ED study integration

The bounded delivery is now applied to `research/fullchain-ed-studies` from
`bd494b4a`. Its seven delivered files match the handoff hashes. The four
implementation/test files also match the qualified C manifest before
integration. Reversing the exact delivered patch recovers all original ED
branch bytes, including its resource preflight, working-block policy/progress
and geometry-report changes. The three original task events are replayed
through the ledger writer with their event bodies and the existing prefix
unchanged. The source worktrees and their branch heads are not modified.

All 98 combined execution, collection, numerical-program, handoff, first-round
and partial-study tests pass in 30.545 seconds. The runner reports maximum RSS
122,257,408 bytes and zero swaps; detached control jobs have their own
allocations. This includes the original corruption controls and the ED
branch's resource-preflight and geometry/missing-observation controls.

The actual F study completed before this correction: its complete pilot is
computed and its larger partial attempt is `quality_failed`. The combined
reader reopens its original blind analysis and accepts that full history.
A fresh deterministic collection control retains the same job's original
request and attempts with the stronger job check. All 91 checked original
numerical/ledger/job files remain unchanged. SciPy, array loading, solving,
submission and installed-runtime qualification are forbidden during the
control; raw request reads are refused by the blind tool catalogue. This is
recollection qualification, not another measurement or blind interpretation.

The ordinary combined-source G0/G1 passes from immutable `5ead051a` in 285.92
seconds, with maximum reported RSS 3,109,437,440 bytes and zero swaps. All
7,567 bound tracked-file bytes and modes remain unchanged and the snapshot is
clean after the run. This separately qualifies the combined ED/C source;
subsequent prose records these results without changing executable code.
The integration evidence is under work key `fullchain-size-study-fknmfj2r`,
subdirectory `C-provenance-integration`.

The subsequent actual F iteration comparison also uses the corrected C
collector and freezes a separate blind analysis. Its original job request is
retained privately, all failed expansions survive beside eight checked returned
states, and the result reopens without SciPy or array loading. All four original
studies validate as a closed blind history. The numerical coverage limitations
remain unchanged by successful attribution; see the
[finite-size report](finite-size-geometry-study-2026-09-10.md).
