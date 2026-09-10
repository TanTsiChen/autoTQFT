# Numerical execution: C review and live connection

Status: C review and live first-round connection complete. Focused controls,
actual DSH lifecycle checks and ordinary G0/G1 qualification pass.

## Review and scope

C's [standalone qualification](numerical-execution-backend-qualification-2026-09-09.md)
provides the local execution mechanism. This increment reviews that delivery
and connects it to the current numerical role, preserving E's blind history
and downstream comparison/feedback consumers. D's low-energy solver work stays
in its independent checkout and is not imported here.

The C source handoff contains 7,552 entries. Every declared byte/mode was
checked against manifest
`1643d8ba00a270ee7dbeb7c06d072e51b35fe5d3cdf8226b87dbd9eece145992`.
The baseline-relative four-file patch has SHA-256
`3c508ec520534f78d5567e217d5fc8480fee7e88455ecb8014a5449e13106d2b`.
It applied cleanly after checking the supplied baseline and current consumer
changes. It brings the execution owner, its tests, its report and inventory
rows. The independent ledger stream was not merged verbatim.

The backend's scientific authority is correctly limited. Shared admission
serializes its own CPU/memory reservations, checks fresh host headroom and
retains unresolved reservations. Lost submission acknowledgement cannot launch
a second driver. Output collection binds the complete original inventory;
process success does not imply valid numerical evidence. Stop/cancel semantics
are explicit, and the compute environment does not need an inference service.
These claims were rerun through C's existing controls rather than accepted
from its report alone.

Two proposed call-site details needed adjustment to the current chain:

- C's original example staged two input files. The live role also accepts
  checked blind history; staging and collection now preserve every allowed
  physical/policy/history byte and the producer's generated first-round binding.
- The original standalone CLI also froze a deterministic initial analysis.
  The agent connection instead uses its new compute-only mode. This leaves
  original numerical attempts immutable while a separate blind context reads
  and analyzes them. Collection retains the complete producer study and ledger;
  it neither overwrites an analysis nor records the same solve as a new attempt.

## Implemented ownership

```text
trusted physical-only task + local numerical allocation
  -> numerical_jobs.prepare: freeze one C job and local receipt
  -> blind role: submit / inspect / control / collect
       compute-side tmux driver continues without that role
       first_round --compute-only freezes every actual numerical attempt
  -> complete original computation retained in fresh blind analysis context
  -> frozen initial analysis
  -> existing study_handoff -> separate target comparison / proposer feedback
```

`numerical_execution` remains the driver/reservation/control owner. Its small
public additions expose bound preparation inputs and the original collected
result binding; neither adds scientific selection. `numerical_jobs` fixes one
existing consumer and selects no Hamiltonian, solver or target. The receipt
contains a local pool location and job/request identity; it stays outside the
physical task and model-readable catalogue. Typed role tools cannot supply
code, stage arguments, paths or another job. Configured persistent sessions
cannot bypass the driver through synchronous plan/run.

The compute-only completion records original input bindings, all attempted runs
and the deterministic size/measurement report. It leaves `analysis` null.
Collection checks the original C result and the complete study, including raw
arrays and producer-only files, and copies those unchanged under the fresh
analysis run. The analysis ledger refers to the same plan/run records and a
bound source-computation record. The reader checks the entire copied inventory,
rejects extra or linked outputs, checks both ledgers and preserves this
provenance through blind history and target comparison. Completed reads do not
require the old currently installed runtime or remint the completed computation.

Operational failure produces no fabricated solve or scientific analysis. If
every shape fails preflight, the deterministic driver can finish successfully
with an empty computation and explicit refusals. That is an operational success
with no numerical study to analyze; comparison remains unavailable. Scientific
failure/unavailability inside a completed study retains its original attempt.

## Qualification evidence

The executable source snapshot has 7,555 entries and manifest SHA-256
`a00a135dd5359fbdb427aa6fa82d110e5d9f2655c6802071e19848aab12dd3f3`.
It is based on `dc2f13e35ae19b98032b5b710fbae3b2b04922a4` plus the explicitly
retained working source. Runtime dependencies, generated bundle output and
machine-local configuration are outside that manifest. The retained work key
is `numerical-execution-integration-n9s1ttqc`.

| Check | Result and scope |
| --- | --- |
| Python affected consumers | 77 tests passed in 23.756 s: all 19 C controls, 9 new persistent-role controls and the existing numerical/first-round/handoff regressions. |
| TypeScript build and DSH composition | Build passed; all 35 tests passed, including actual pinned DSH, bundle and Python worker processes with a scripted model. No live-provider research capability is inferred. |
| Actual disposal/reconnection | The submit session and its Python worker exited while the independent numerical stage remained alive. A fresh DSH host with the same receipt collected two computed runs and froze analysis. One job and one original driver start remained; producer ledger and operational-result bytes were unchanged. |
| Fault injection | The test operator briefly stopped the tiny solver process group during disposal, then continued it. This selected test interruption changes no model tool or submitted stage. The existing C controls separately exercise caller loss, unavailable provider context, lost acknowledgements, failed polls, reservations, stops/cancellation and failure collection. |
| Failure and history semantics | Actual memory-budget failure, all-preflight refusal, rejected bypass/changed-task/changed-stage requests, output corruption, repeated control identity, completed reads after a runtime change, and a subsequent blind-history transfer pass. |
| Retained scientific consumers | Both original E episodes reopen unchanged. A new scripted C study of the already checked honeycomb candidate at 2 by 2, dimension 256, joins its actual retained category/proposal/check records to a fresh comparison input. No target-aware assessment or new phase claim is made by this control. |
| Ordinary G0/G1 | Passed in 262.90 s, maximum RSS 2,670,706,688 bytes, zero swaps. No G2--G6 campaign or scientific release was requested. |
| Source, documentation and privacy | Frozen source bytes/modes preserved; 263 local document links resolve. Literal checking of 8,903 source/control files found no active local-auth value, auth-home path or auth file. Numerical/compressed binary payloads were outside that plaintext check. Repository privacy and whitespace checks pass. |

The final gate snapshot has 7,556 entries and manifest SHA-256
`0c1e94ea62c4253f18c5627913ab6bf5d578870a7077032d340e610560c86dbb`.
Relative to the focused-test source, its changes are documentation and the
required boundary-registry classification of local resource allocations as
operational stops. Executable Python/TypeScript and consumer schemas are
unchanged. The report's final results and writer-produced completion note are
subsequent documentation; they do not alter tested code.

The lifecycle test initially required its ended session to have observed
`RUNNING`. An accepted submission can still be recorded as `SUBMISSION_UNKNOWN`
when that session ends, while the compute-side record subsequently reports
`RUNNING`. The corrected assertion preserves this temporal distinction and
checks the independently living stage, original job identity and final bytes.

The first frozen build attempted an unnecessary dependency-cache reinstall;
it was stopped before confirmation, and the installed compiler/test runner
were invoked directly. An initial G0 privacy check also caught the temporary
dependency-directory symlink as an unignored local path. The ignored cache
mount was corrected without changing qualified source. These setup retries
are retained separately from the final qualification results.
The gate also caught the new memory CLI flag missing from the boundary
inventory. Its explicit operational-stop entry was added and its focused
registry controls rerun before the successful complete gate.

## Limits and next boundary

This is a local tmux first-round connection with fixed trusted code and a
shared configured pool. Its current study is one stage, so stage-boundary stop
does not stop between sizes or solver iterations. Explicit cancellation does
terminate its owned process group. There is no live parameter edit, partial
solver resume, driver-crash recovery, host-reboot recovery, cluster adapter or
queue. An unresolved driver remains an operator audit, never an automatic
replacement job. Sampled memory can overshoot between observations, and the
pool cannot reserve resources used by unrelated host processes.

The connected solver is still the bounded complete dense reference. Automatic
size/window selection, partial-spectrum coverage, scalable low-energy ED,
DMRG and scientifically useful finite-size analysis remain D/F work. The small
dimensions here qualify lifecycle and consumer integrity, not gap scaling,
topological order or experimental relevance. No target or solver fields were
added to the lattice contract.

The read-only theory checkpoint before qualification was `f9b057f4`, with its
Z13 complete verifier still active. Relevant interpreter RSS was about 20 GB;
small numerical controls and the ordinary gate fit alongside it. That theory
change was observed, not merged into this increment. D may use the reviewed C
backend for its own low-energy persistence/collection controls; its scientific
consumer still requires a separate integration review.
The closing checkpoint advanced to `ed9e0166` and ledger event 1375; Z13
verification remained active with no category or braiding acceptance. The
new theory changes were not imported or used to reinterpret existing evidence.
