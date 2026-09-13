# Local numerical review and ready-job scheduling

The numerical session's local execution increment now connects scheduled
numerical-agent review, durable prerequisite scheduling and resident-memory
accounting through the existing C interface. The input remains the physical
model plus numerical policy. Target claims never enter numerical supervision.

## Execution and review

The compute driver and ready queue are owned by tmux, independently of the
submitting client and inference service. A separately registered review monitor
starts the existing DSH numerical role for startup, periodic and final reviews.
It supplies physical inputs, previous review notes and a fixed range of complete
log lines. The agent must consume every assigned page before acknowledging the
review. Output arriving during inference belongs to the next review.

The review role cannot submit, collect, stop, cancel or change scientific policy.
It records a numerical assessment and a next-review interval through the
existing job-control boundary. The ordinary, separately authorized numerical
session retains those controls. Missing inference or failed review does not
stop computation, advance unread log cursors or submit a replacement solve.
Dense solves now expose dtype, dimensions, returned counts and reported
residual/orthogonality checks in the same progress stream as iterative solves.

A real provider run exposed a DSH client that remained alive after its terminal
record and worker disposal. The monitor now retires only its own identified
process group after checking the matching job/review, completed accounting and
absence of a numerical worker. This cleanup cannot target the compute process
group. A live or ambiguous inference attempt is not duplicated.

## Admission and dependencies

Prepared jobs may depend on distinct, already prepared jobs in the same pool.
Requests bind prerequisite bytes. Ready jobs enter a durable FIFO queue;
unready dependencies do not prevent an independent ready study from running.
Dispatch markers are written before launch. Ambiguous launch acknowledgement
retains the reservation and never causes automatic redispatch. Failed or
changed prerequisites produce operational nonresults, not physical negatives.

CPU grants are explicit and propagated to numerical execution. Memory admission
checks both the pool allocation and fresh host availability. Already resident
private memory is credited against the corresponding outstanding reservation:
only observed USS of identified owned processes receives that credit.
Shared RSS, historical peak RSS and missing process observations do not.
Unmaterialized reservations remain charged. Unavailable observations postpone
admission; they do not erase allocations or terminate running work.

The larger run exposed a real platform restriction: macOS permitted a process
to read its own USS but denied the controller's cross-process request. The
first-round entrypoint therefore opts into C's self-observation only when
launched through C. The controller checks the live PID, process creation time,
process group and sample age, and deducts subsequently released RSS from the
private-page credit. Stale, missing or invalid samples receive no credit.
Observer startup/write failures cannot interrupt computation. Other reviewed
Python stages may use the same optional context manager. Existing frozen jobs
without this hook retain conservative admission accounting until they finish.

A fully occupied pool does not turn an omitted thread request into an invalid
zero-thread allocation. It prepares a parallel request for the next available
pool grant. Preflight preserves a feasible numerical policy during temporary
resource pressure and reports `admission=waiting_for_resources`; it does not
reserve capacity or claim the job can start now. Requests beyond the configured
pool or observed CPU capacity still require a corrected allocation.

Memory and wall-time estimates remain planning and review information.
Observed overruns and overdue reviews never become automatic kill thresholds.
Parallelism is currently between independent studies; stages and adaptive
windows within one first-round study retain their declared dependency order.
Remote cluster dispatch and intra-study size parallelism are not implemented.

## Qualification

Evidence is retained under work key `numerical-local-control-xa0bkrwz`.

| Check | Result and scope |
| --- | --- |
| Python execution, job and program controls | 75 tests pass in 73.05 s, including default preparation in a busy pool, queued preflight, queue durability, dependencies, live self-memory observation, invalid/stale samples, review pagination, failures and overrun continuation. |
| Actual DSH composition | Three selected tests pass in 24.19 s: automatic startup/final review with compute-side memory observations and fresh-host collection after agent disposal for complete and partial numerical results. |
| Real review agent | Two `gpt-6-astra` / `max` reviews through `openai-codex`; both matching DSH terminals are `completed`, workers disposed, zero review failures. The final review consumes the complete 1,464-byte log snapshot. |
| Ordinary frozen gate | G0/G1 pass in 278.63 s on `source-action-v3`, including the live self-memory hook and busy-pool default preparation correction. Earlier qualified snapshots and failed setup/registry attempts remain retained. |
| Actual independent-study concurrency | A 4-thread, 1-GiB campaign completes all 104 fresh cases while an 8-thread, 21-GiB unreduced 2-by-5 ED study runs in the same 12-thread, 32-GiB pool. Campaign wall time is 47.86 s and sampled peak RSS is 236,601,344 bytes. |

The real small study is an operational smoke control. Its reported dense
residual and orthogonality checks are not independent spectral verification,
finite-size evidence or a phase result. The larger ED study has separate
scientific and complete-cost assessment; merely starting it is not acceptance.
Earlier review setup/schema failures remain retained as failed attempts.

This increment qualifies the local boundary above. It does not establish
universal scheduling reliability, guarantee inference availability, change the
default eigensolver or make C a prerequisite for ordinary numerical development.
