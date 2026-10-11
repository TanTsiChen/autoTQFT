# Local command lifetime: repair and post-change review

## Scope and finding

This is the numerical-owned C portion of
[issue #234](https://github.com/TanTsiChen/autoTQFT/issues/234), on the
[PR #224](https://github.com/TanTsiChen/autoTQFT/pull/224) base
`43c0e50c1592138b03e9c84f2ef700c7687dd59d`.
The full-chain agent-loop audit uses `a22aad5da0c22250176f98ceea50ca1595ef4924`
and reproduces the same local command implementation.

Previously the driver and exec launcher both wrote state under the resource
pool lock. Force stop killed the driver, then needed that lock to discover and
signal the launcher's separate group. Suspending the launcher inside the lock
blocked cancellation both before and after its identity was published. Moving
one signal call did not resolve the conflicting ownership.

The repair replaces that ownership path. It does not change Hamiltonians,
ED/DMRG algorithms, numerical tolerances, resource estimates, scientific
products, PBS execution or role-level research decisions.

## Final ownership

| Responsibility | Owner and behavior |
| --- | --- |
| Initial submission | The caller writes the request and registers a detached driver. Repeating a name returns the existing command. |
| Lifetime | The driver is the leader of one job-owned process group. Scientific children inherit that group. |
| Runtime state | The driver writes running/final state. The exec bootstrap takes no pool lock and writes no state. |
| Native exec | The bootstrap checks stop intent and the original driver's liveness immediately before exec, then replaces itself with the command. |
| Stop | The client records monotone TERM/KILL intent and signals the recorded group without acquiring the pool lock. Force cannot be downgraded by a later gentle request. |
| Occupation | Actual group liveness retains the declared requirement. Stopping intent, driver loss and a foreground parent's return do not release surviving computation. |
| Inspection | Reads atomic records and current liveness without the admission lock or scientific payloads. It is an operational observation, not an admission transaction. |
| Admission | Existing pool locking serializes allocation changes, submissions and resource admission. The next admission drops exited groups from the active list. |
| Science | The caller owns dependencies, concurrency, results, interpretation and any explicit replacement computation. C does not retry or classify scientific results. |

The old inherited lease and second command-group identity are removed. The
bootstrap remains only to avoid launching native science from a delayed child
after cancellation or driver loss. Removing that last check would lose an
existing startup safeguard; it does not require another supervisor or protocol.

The normal occupation check reads the recorded leader. At foreground exit or
after leader loss, the check uses OS group membership, not parent/child ancestry.
It reads PID, group and process status only. This handles reparented children
and ignores zombies without a process-tree watcher or RSS sampling service.
Two platform details were found and corrected during development: macOS lists
kernel PID 0, while `getpgid(0)` means the caller's own group; and `killpg(group,0)`
can return EPERM for an unreaped zombie group. Neither establishes surviving
computation. Live children and genuine signal errors still preserve occupation.

## Validation

All **54 real-process local-command tests pass** on the repaired source. The
five driver-write fault phases and two child-publication windows are subcases,
not additional tests in that count. The complete run took 32.387 seconds in
the existing qualified development environment.

The controls cover:

- stopped bootstrap before and after its command PID is published, including
  a simultaneously stopped driver; force stop removes both and the next command runs;
- driver suspension while holding the pool lock at registration, waiting,
  admission, command registration and finalization;
- inspection and cancellation while a different job owns the suspended lock;
- driver loss before native exec, during computation and after a child closes
  inherited descriptors;
- surviving compute children after their foreground parent exits, and natural
  orphan completion without an observer having to inspect/reap the producer;
- concurrent admissions, repeated submissions, pending estimate correction,
  explicit withdrawal, allocation changes, client loss and independent reconnect;
- concurrent gentle/force requests and signal-error recording, plus wrong
  process birth bindings that must not signal another job;
- thread environment, native signal defaults, ordinary logs, actual exit costs
  and independent scientific files after completed operational-directory retirement.

A separate small actual numerical composition also passes: a fresh client
submits a binary64 64-dimensional Hermitian eigensolve; another client reconnects
without repeating the solve; after the completed producer's operational directory
is removed, a new command reads its unchanged vectors and computes an entropy.
Against direct independent full diagonalization, the maximum energy difference
is `5.33e-15`, the eigensolve residual norm is `1.04e-14`, and the entropy
difference is `2.22e-16`. The solve-call count remains one and all occupation
is released. This checks command composition and retained numerical data; it
is not a model-discovery or topological-order benchmark.

The bounded common gate, explicit numerical selection, source-lifecycle check,
privacy checks and diff review pass. Reproduction entry for the execution suite:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.execution.local_test
```

## Post-change review and receiving boundary

The review followed submit -> admission -> exec -> observation -> stop/return ->
resource release -> reconnect/next command. There is no remaining launcher-owned
pool lock, child-side state registration, inherited occupation lease or
stop-to-pool-lock dependency. The review checked that the removed owners have
no remaining consumers in this publication. The public four-operation interface
and scientific input/output paths are unchanged. No new actionable defect was
found after the final controls; this is an owner self-review, not independent
acceptance of the joined host.

The full-chain owner still receives C independently and owns the complementary
changes to checked delivery, launcher failure, interruption and permission to
dispatch another role. These local results do not close that whole issue or
replace a small joined host/ED/comparison/feedback test. No new six-model campaign
is needed to qualify a process-ownership correction alone.

Fresh jobs use this implementation in a fresh operational pool. Existing live
jobs keep their frozen producing source and pool until they finish or are
explicitly stopped there; no mixed-generation live-pool migration is provided.
Scientific arrays and measurements need no migration. These controls ran on
macOS; they do not claim an additional Linux, PBS or reboot-recovery qualification.

Compact logs, the actual numerical probe, its results and source bindings are
retained under `WORK/numerical-command-lifetime-20261011-a979ny2i`.
Test-created pools and arrays are disposable and cleaned on completion. Runtime
configuration and the active remote scientific study are unchanged. The source
checkout is needed for receiving until the accepting owner records its commit;
it is not another permanent scientific data copy.
