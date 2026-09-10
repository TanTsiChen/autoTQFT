# Persistent numerical execution qualification

Status: C0--C3 complete. The final focused controls and G0/G1 gate pass on the
frozen C increment. Integration into the live numerical role belongs to E.

## Selected boundary

C owns one local persistent execution adapter and a bounded compute-side
driver. It does not choose a Hamiltonian, solver, size series, numerical
tolerance, target interpretation or scientific conclusion. Shared numerical,
proposal, comparison and DSH entrypoints remain unchanged in this work package.

The inherited source is the prepared 7,549-entry full-chain snapshot on
`dc2f13e35ae19b98032b5b710fbae3b2b04922a4`. Its manifest digest is
`cd3a3b0d0e72aab2c3a6294d51f3614303ba73aa2cdd2ce5f70cfc6e7894ceeb`.
The startup comparison found no source delta. The snapshot, rather than HEAD
alone, identifies the baseline for integration.

## C0 trace and choice

The current route is `numerical_program.prepare_task -> Worker -> guide ->
plan -> run -> analyze -> checkpoint -> study_handoff.reopen_numerical`.
`run` calls the existing dense reference synchronously. The first-round CLI
already executes the declared numerical policy without a model provider.
The DSH bridge abandons timed-out requests but aborts its worker on plugin
disposal. Neither behavior provides persistent numerical job ownership.

The reviewed hu source is `56a6453184ce`. Its acceptance driver uses immutable
command/attempt plans and validated outputs, but checks a live direct
workspace-wrapper parent and terminates a child when that lease ends. Its
workspace lock is not a shared CPU/memory reservation. The common execution
contracts separate process success, output validation and scientific evidence;
the resource probe distinguishes local capability from static declarations.
No hu runtime or numerical implementation is copied into this increment.

Local `tmux` is available; PBS and Slurm commands are absent. The selected
backend therefore starts the compute-side driver in a dedicated tmux session.
The adapter freezes reviewed Python code and inputs before dispatch, uses
one shared local allocation with serialized admission, and executes a finite
ordered stage list. Existing numerical policy owns its internal dependencies.
Only a clean required environment is exported, without provider configuration.

The first real numerical control uses the existing deterministic first-round
consumer on a tiny physical-only input. Generic operational controls use
disposable staged programs. Safe stop is supported at a completed stage
boundary; cancellation terminates the owned process group. Solver checkpoint
resume, live parameter changes, a distributed queue and host-reboot survival
are not promised. Sampled memory enforcement is operational and can overshoot
between samples; reservation capacity does not govern unrelated host jobs.

## Implemented behavior

The owner is
[`numerical_execution.py`](../../prototype/autotqft/realization/numerical_execution.py).
`LocalExecution.create` establishes one shared pool. `prepare` freezes a
caller-reviewed Python implementation, exact physical/policy bytes, a finite
ordered stage list, required outputs, requested threads, sampled memory budget,
wall budget, interpreter identity and installed dependency records. These are
operational bindings, not a new lattice or scientific schema. The admission
lock charges all outstanding thread/memory reservations against both the pool
and a fresh host observation before dispatch, and records the request
before calling tmux. An unresolved request is never automatically relaunched.

Each job has a distinct tmux session and fresh source/input/work/log/control
directories. Its compute driver starts subsequent stages without a client,
provider, download, heartbeat or stdout reader. Native thread environment
variables are set before Python imports a numerical library. Progress retains
the stage, completed count, observation time, allocation, elapsed time and
sampled process-group RSS. Inspection exposes a bounded latest-log tail and
explicit supported controls. Failed polling preserves the prior observation
and its timestamp; it neither cancels work nor frees its allocation.

`stop` takes effect between whole declared stages. For the selected first-round
consumer, a stage includes the entire declared study; this is not an ED
iteration or per-size checkpoint. `cancel`, wall exhaustion and sampled memory
exhaustion terminate the owned stage process group, including descendants that
stay in that group. Control records bind the observation and frozen request,
retain compute-side acceptance and actual application, and distinguish a
request from a completed intervention. Unsupported parameter changes are
rejected. A caller must retain the same control identity and body when
reconciling a lost acknowledgement.

Reconciliation releases a reservation only after a durable terminal, an idle
driver lock, a stopped backend and absence of the recorded process groups.
Collection reopens the complete work-file inventory and checks frozen source,
input, request, released-result and output bindings. Repeated collection never
reexecutes a stage. Failed attempts retain their actual outcomes and files.
`SUCCEEDED` means that declared processes returned successfully and required
files were present; the response explicitly grants no numerical or scientific
authority. The existing numerical writers, quality checks and trusted reader
remain authoritative for their own claims.

## Integration ownership and proposed call sites

The source delta is a `numerical_execution` owner and focused tests,
required source inventory entries, this report and writer-produced task notes.
E connects submit/inspect/control/collect to its numerical entrypoint after
reviewing the delta. The minimum connection is:

1. After the existing physical-only preparation, freeze exactly `model.json`
   and `policy.json`. Use the reviewed `first_round_sources(checkout)` closure
   and the existing `autotqft.realization.first_round` CLI as one declared stage.
   The role supplies typed numerical requests, not arbitrary stage argv or code.
2. Keep the returned job/request binding in the trusted session's operational
   context. All numerical sessions on this host must use the same explicitly
   configured pool. Do not create a full-machine pool per caller or job.
3. Expose inspection and authorized stop/cancel through separate short tool
   operations. Do not tie tmux job cancellation or reservation release to
   `integrations/dsh/packages/bundle/src/worker.ts` request timeouts, disposal
   or plugin cleanup. The current synchronous worker still owns its ordinary
   short operations; the detached job owns this complete numerical study.
4. Once collection is available, pass `output_root / "study"` to the existing
   trusted `study_handoff.reopen_numerical` with its physical binding. Preserve
   every attempt and initial analysis before invoking comparison. Bind this
   retained run to the episode rather than copying partial arrays or fabricating
   a second numerical ledger. Keep host paths, source code and other roles'
   artifacts outside the blind role's resource view.
5. Preserve operational failures and numerical preflight refusals as such.
   The current first-round CLI can return zero after every shape is refused,
   writing `first-round-unavailable.json` without a frozen analysis. Requiring
   the normal analysis produces `OUTPUT_INVALID`; its refusal report remains
   collected, and the existing comparison reader correctly refuses it. E must
   route this outcome explicitly rather than treating exit zero as a study.

No change to `numerical_program`, `study_handoff`, physical contracts, the DSH
worker, proposer or comparison is included here. E owns actual plugin-disposal
integration controls and consolidation of status/roadmap/architecture facts.

Concurrent theory was initially reviewed at main `03066668` and ledger sequence 1363:
selected Z13 source-field qualification is complete, while full Z13 N/F is
still a later consumer. At qualification preparation, main had advanced to
`0c223f69` and its Z13 consumer/integration jobs were active. Fresh local
headroom was approximately 22 GB; C used tiny controls and the ordinary gate.
This unit consumes no category data or theory code and does not integrate those
concurrent changes.
The closing read-only theory checkpoint was main `4ad44332`; its independent
Z13 work does not change this execution seam.

## Qualification and reproduction

The final focused run passed 50 tests in 18.432 seconds: 19 execution controls
plus the existing first-round and numerical-program regressions. The selected
numerical control uses Hilbert dimensions 4 and 16, existing eigensystem
quality checks, the normal frozen analysis and the unchanged reopening reader.
Its size assessment remains `not_performed`; this is not useful finite-size
scaling or phase evidence.

The final ordinary G0/G1 gate passed in 261.01 seconds, with reported maximum
RSS 3,347,054,592 bytes and zero swaps. The complete focused-plus-gate wrapper
returned zero in 279.883 seconds. Every one of the 7,552 frozen entries and its
original mode was unchanged after completion; the working implementation,
tests and source inventory match those tested bytes. Only this final report
and writer-produced task notes are finalized afterwards. G2--G6 was not run.

| Obligation | Retained actual-backend control |
| --- | --- |
| Caller/provider independence | A disposable submitting Python process is killed after admission; synthetic unavailable provider settings are absent in the clean compute environment; both dependent stages finish. |
| No duplicate work | Actual tmux launch followed by an injected acknowledgement timeout; repeated submission and collection retain the same one-use job. A separate ambiguous dispatch remains unresolved after empty backend queries. |
| Observation and ownership | Actual intermediate diagnostics are readable without a live log consumer. An injected polling failure preserves the read observation. Killing the owned compute driver leaves the request unresolved and its reservation held. |
| Shared resources | Concurrent clients compete for one pool; thread and memory requests plus fresh host headroom gate admission. Declared native thread variables are checked inside compute. Reservations release only after process-group exit. |
| Explicit interventions | Stage-boundary stop, repeated control identity after lost acknowledgement, cancellation of descendants, rejected parameter changes and wrong configuration bindings. |
| Failure preservation | Wall/memory termination, failed processes, orphaned children, missing artifacts, numerical preflight refusal and changed source/request/result/output bytes cannot become accepted numerical evidence. |

All fault injection is confined to disposable clients/jobs. No provider call,
network/account change, unrelated cancellation or heavy numerical run is used.
Raw job requests, progress sample, stage logs, controls, terminal outcomes,
reservations and numerical artifacts are retained under the local qualification
work unit `numerical-execution-c-rp0md7r3`, with 19 control case directories and
29 job records under `controls-complete`. `C-controls-summary.json` describes
their operational outcomes, including intentional pre-dispatch and unresolved
cases. Its exact snapshot manifest and terminal logs identify the tested bytes;
local paths and runtime configuration are not repository data.

The final snapshot is `source-complete`, on the inherited HEAD with the C
increment. Its 7,552-entry manifest SHA256 is
`1643d8ba00a270ee7dbeb7c06d072e51b35fe5d3cdf8226b87dbd9eece145992`.
The qualified environment is macOS arm64, Python 3.12.13, tmux 3.7b, NumPy
2.5.1, SymPy 1.14.0 and jsonschema 4.26.0. Per-job requests retain the broader
dependency-record bindings. This identifies observed versions rather than
introducing new package pins.

Run from the selected checkout with its approved local environment. Set
`C_WORK` to a fresh persistent directory outside all source checkouts:

```sh
source ../autoTQFT/.autotqft/env.local
export PYTHONPATH="$PWD/prototype"
: "${C_WORK:?Select a fresh external persistent work directory}"
mkdir -p "$C_WORK/controls"
export AUTOTQFT_C_TEST_OUTPUT="$C_WORK/controls"
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.realization.numerical_execution_test \
  autotqft.realization.first_round_test \
  autotqft.realization.numerical_program_test
./scripts/prepush_suites.sh
```

The backend requires macOS `ps`/`vm_stat`, tmux, local storage supporting flock
and atomic rename, and the configured Python environment. The existing tiny
consumer additionally needs the repository's NumPy/jsonschema dependencies.
The ordinary gate uses its configured Julia environment too. Preserve original
source file permissions in a frozen gate copy: the privacy self-test copies
and modifies its own scanner fixture. Run known-long gates with the existing
persistent snapshot, compute/progress and resource observation rules.

Minimal trusted-side connection after physical preparation:

```python
from autotqft.realization.numerical_execution import LocalExecution, first_round_sources

pool = LocalExecution(shared_pool_root)  # Created once with the agreed allocation.
request = pool.prepare(
    source_root=checkout, source_paths=first_round_sources(checkout),
    inputs={name: (prepared_task / name).read_bytes()
            for name in ("model.json", "policy.json")},
    stages=[{"id": "study", "argv": ["python", "-B", "-m",
             "autotqft.realization.first_round", "--task", "../input", "--output", "study"],
             "required_outputs": ["study/worker/ledger.json",
                 "study/numerical/analysis.json", "study/numerical/first-round.json"]}],
    threads=1, memory_bytes=512 * 1024**2, wall_seconds=30,
)
pool.submit(request["job"])
view = pool.inspect(request["job"])
# Later, after a terminal and confirmed release:
collected = pool.collect(request["job"])
```

The example's allocation is for the tiny control, not a production default.
CLI `submit`, `inspect`, `reconcile` and `collect` take `POOL JOB`; preparation
and intervention use the Python API. Large staging and collection are not
constant-time: exact input/output hashing scales with artifact bytes.

## Limits and remaining work

- This is one qualified local CPU backend, not PBS/Slurm support, a distributed
  queue, an operating-system sandbox or automatic host-reboot recovery.
- Installed runtime identity is bound by interpreter bytes and dependency
  versions/RECORD digests; it is not a vendored container. Keep the runtime
  unchanged during an attempt. Completed collection does not require the old
  interpreter to be installed again.
- Sampled RSS may overshoot between observations and sums shared pages across
  processes. Admission conservatively charges existing reservations in full
  against current free/inactive memory, which can defer work earlier than
  measured allocation-aware accounting would. Native thread settings and the qualified reviewed driver honor
  the pool; arbitrary code that detaches children or ignores the allocation
  is outside this trusted execution boundary. Unrelated host jobs require
  separate headroom accounting.
- Driver death or unprovable submission remains unresolved with capacity held.
  There is no automatic relaunch, force-release or crash-recovery command.
  Operator reconciliation must inspect retained records and owned processes.
- Stop is only at a whole stage boundary; cancellation does not promise a
  solver checkpoint. Resume, live parameter changes, new allocation and
  additional scientific stages require a distinct supported attempt.
- D owns low-energy solvers and numerical-quality/size decisions. E owns the
  live role connection and full episode. F owns later scientific scaling.
  Long numerical work still requires its own qualified internal progress and
  resource evidence; the tiny consumer does not qualify opaque large solves.

## Reviewable C3 increment

The local work unit supplies `C-delta.patch`, `C-delta-manifest.json`,
`C-ledger-events.json`, `C-controls-summary.json`, environment records and the
complete test/gate logs. The patch is relative to the supplied handoff snapshot,
not a diff against the older HEAD. It contains the new owner/test/report and
only the two required source-inventory additions. No inherited edits or raw
ledger bytes enter that patch. E checks the patch against its actual worktree,
reviews the bound bytes, reruns the affected controls and replays C task notes
through `scripts/task_ledger.py`; it must not merge append-only ledger files.

Proposed project-wide fact for E: the local C backend has bounded executable
qualification and a retained handoff; the live numerical role remains
synchronous until E connects and qualifies its actual consumer path.
