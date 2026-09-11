# Minimal C receiving review

This review compares numerical delivery `e52ae34c` with full-chain baseline
`9f93e2c4` (C baseline `c8188345`). C is a small numerical-job tool: retain a
concrete request and allocation, launch it independently of its caller,
observe execution and logs, record interventions/reviews, and collect original
outputs. Scientific planning and interpretation remain numerical-agent work.

## Design decision

The delivery fixes real problems, but its pool queue and per-job inference
service expand C into a workflow scheduler. The receiving implementation keeps
the useful corrections through the existing owners without importing those
two services. There is no new generic scheduler, agent framework or backend.

| Reviewed mechanism | Receiving decision |
| --- | --- |
| Frozen Python driver under tmux, explicit allocations, atomic admission and original output collection | Retain. Admitted stages complete without the caller, inference service or log reader. |
| Owned private-memory observations, including the optional worker self-observation needed on the tested host | Receive. Avoid charging already resident private pages twice while retaining reservations for later growth. Unknown observations grant no credit. |
| Preparing/preflighting a job while the pool is busy | Receive the planning correction. Temporary pressure leaves the same request prepared and unreserved for an explicit later submission. |
| Cross-job dependency/FIFO queue and persistent queue service | Do not receive. Dependencies belong to an ordinary numerical driver or an existing batch backend. Independent jobs that fit can still be submitted concurrently. |
| Persistent LLM review service, provider retry, process recovery and review-registration state | Do not receive. The numerical agent/harness invokes the existing inspection, progress and review tools; C records reminders and notes without launching inference. |
| Reservation written before an interrupted dispatch | Receive the conservative unknown-submission handling. Never infer permission to duplicate a job from missing acknowledgement. |
| Dense solver progress and nonfatal progress publication | Receive through the existing numerical event projection. These observations remain separate from numerical quality and phase evidence. |

A deferred request has not been admitted. An agent or operator may revisit it;
the tool does not claim automatic queue progress. Once submitted, every fixed
stage proceeds independently. Larger DAGs, priorities, fairness, distributed
workers, automatic provider failover and policy-driven interventions are not C
responsibilities. Existing batch schedulers are the appropriate owner when a
real workload needs those facilities.

Existing frozen jobs, queue/review services and scientific outputs keep their
original sources and lifetimes. No live service is stopped or hot-patched by
this receiving change. A queued/dependent request from that implementation
must not be dispatched through a consumer that omits its dependency policy.
Completed evidence remains readable without restarting computations.

## Qualification

Evidence is retained under work key `minimal-c-receiving-bo0af100`. The final
focused snapshot `source-focused-3` passes all 102 execution, numerical-role,
program and first-round tests in 60.108 seconds of command time. Its source
inventory and exact baseline patch are retained beside the original outputs.
The selected controls exercise:

- actual caller/observer loss, fixed-stage continuation and original output
  collection without provider availability;
- concurrent admission, explicit later submission of identical deferred bytes,
  and absence of automatic dispatch after capacity becomes available;
- private-memory accounting, a real 64-MiB worker self-observation, denied
  cross-process access, stale/missing observations and nonfatal observer failure;
- interrupted reservation/dispatch, immutable request joins, final review notes
  and preservation of previously owned queued/dependent requests;
- actual tiny first-round studies, dense progress projection, blind context
  isolation, historical result reads and unchanged scientific arrays when
  progress output fails.

The first receiving snapshot exposed an omitted observer dependency in the
frozen first-round source closure (6 failures and 8 downstream errors in 100
tests). Adding the existing execution module to that closure passes the second
100-test attempt. Additional output-failure review found that narrative and
terminal prints still needed the same nonfatal handling as structured progress;
the final controls cover both numerical arrays and the complete two-size driver.
An initial added fault-test setup incorrectly reused an executed plan; the
corrected control prepares a distinct attempt with identical physical inputs.
All earlier outputs remain retained rather than rewritten as passes.

The receiving implementation is committed as `26ebf682`. Integration runs from
its clean detached worktree under the same work key:

| Receiving check | Result |
| --- | --- |
| Real DSH host, bundle and Python worker with a scripted model | Both selected composition tests pass in 18.296 s. Complete and partial studies survive agent disposal; a fresh host collects the same original result and freezes blind analysis. |
| Existing numerical-owner collections | Four complete/partial collections, eight original attempts and 116 retained files reopen unchanged in 1.318 s. The reader control disables new study execution and dense solves. |
| Ordinary frozen development gate | G0/G1 pass in 312.630 s on `26ebf682`, including privacy, structural and scientific kernel controls. |

The first DSH attempt lacked the already installed package manager on its
local PATH. Both tests failed before computation was submitted. A local-only
launcher for the existing cached installation fixes that environment; the
unchanged source passes on the fresh attempt. Neither this configuration nor
credentials enters Git. No actual model call is used for these deterministic
mechanics. Small numerical examples test the tool boundary; they do not supply
new finite-size phase evidence or qualify a new solver policy.

The concurrent theory checkpoint `1440cf02` adds checked recorded abelian
construction coordinates through its existing category export. It introduces
no C dependency. Its source remains separately owned and is not copied into
this correction. During qualification, numerical methods advances to `4f6a4cfd`,
delivering parallel actions, exact invariant-band reduction and independent
chain controls. Its committed delta changes no C/shared execution entrypoint.
That D delivery and existing frozen queue/review services remain separately
owned; their existence does not extend the receiving C design.

### Concurrent D handoff and combined qualification

While this review was closing, a concurrent cherry-pick placed `4f6a4cfd` on
the full-chain branch as `cea285bf`, before the documentation commit `ae104718`.
The exact delta leaves C and the shared execution entrypoints unchanged.
The handoff is preserved and qualified from a second clean frozen worktree,
`source-combined` at `ae104718`, without attributing the earlier gate to it.

All 160 selected tests pass in 67.029 s, covering the original C/consumer
controls plus the changed matrix-free, Pauli-count and chain-control owners.
Both actual DSH disposal/reconnection tests pass in 18.276 s. The four existing
collections reopen unchanged in 1.260 s, with new study execution and dense
solves disabled. The combined G0/G1 gate passes in 301.641 s.

Row actions retain the caller's thread grant and disjoint output rows. The
optional exact coordinate/count/block APIs preserve their complete denominator
or return unavailable; they do not add scheduling or phase authority to C.
This receiving increment qualifies source and shared consumers. The larger
physical-band experiment still needs its separate original-evidence review
before it enters the full-chain scientific comparison and feedback loop.

## Return to the scientific work

C is sufficient for the selected fixed-study workflow. Further changes should
follow a concrete missing numerical operation,
not a scheduler roadmap. Full-chain work returns to lattice proposer
construction research and independent candidate checking: the non-pointed
episode's explicit physical parent or required crossed data are open questions.
Numerical methods retains adaptive low-energy gap/subspace reliability; the
full-chain consumer receives qualified outcomes for blind evidence, subsequent
target-aware comparison and lattice proposer feedback. The new `4f6a4cfd`
physical-band evidence is a separate receiving opportunity: preserve its
original physical projection and distinguish the band-exterior bound from the
finite lowest-state gap and thermodynamic claims. No new solve or general
scheduler is needed merely to review that completed evidence.
