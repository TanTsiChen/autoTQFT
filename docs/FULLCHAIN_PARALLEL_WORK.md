# Full-chain parallel work handoff

This is the working agreement for the integration session and one independent
numerical-execution session. It defines ownership and reviewable handoffs;
[status](../STATUS.md), [roadmap](ROADMAP.md#parallel-category-to-lattice-development),
[architecture](ARCHITECTURE.md) and the
[numerical execution design](design/numerical-input.md#numerical-execution-and-scheduling)
remain the owners of implementation facts, priority and contracts. Checkpoints
below make progress inspectable; they do not require routine human approval.

## Objective and allocation

The scientific objective is to propose a lattice Hamiltonian whose low-energy
theory realizes a rigorously verified category's qualified TQFT interpretation,
then obtain finite-size evidence that supports, challenges or leaves that
interpretation unresolved, including evidence for another admissible theory.
Known verified categories suffice for this increment. Complete rank/ring
enumeration and new-category discovery do not block it.

| Work package | Development owner | Immediate responsibility | Handoff |
| --- | --- | --- | --- |
| E: integrated research episode | Current integration session, `research/proposer-algebra-ablation` | Close the actual category-to-proposal-to-blind-study-to-comparison-to-feedback route, including execution of a requested follow-up or a separate routing control when the actual decision is stop. | Reopenable evidence and the narrow numerical consumer connection. Small integration controls are not useful finite-size scaling. |
| C: independent numerical execution | New session, `research/numerical-execution`, in its own worktree | Qualify one persistent backend and a bounded compute-side driver, with resource ownership, inspection, explicit controls and disconnect-safe collection. | A small executable adapter, actual backend controls, and a proposed connection to the existing numerical consumer. |
| D, then F: low-energy ED and useful size studies | Coordinate with hu; integrate through the numerical owners | Review and reuse actual ED capabilities before implementing missing low-energy quality/coverage, study decisions and justified size series. | D can use short qualification jobs while C develops; long D/F runs require qualified C. Do not create a competing ED framework in C. |
| G: research capability and self-evolution | Integration session after E; bounded independent questions when justified | Select questions from retained limitations, retrieve construction principles and test their revision/reuse. | Separately checked mechanisms and counterexamples; this work does not replace E or numerical qualification. |

Concurrent category/TQFT development remains a separate workstream. Follow the
[tracking rule](../PROJECT_CONTINUITY.md#track-concurrent-theory-development)
at work-unit start, interface changes and integration. Read its current public
interfaces and evidence; do not import its dirty refactor or reschedule its
computations. Complete N/F does not supply missing braiding or automatically
establish a modular physical TQFT.

## Baseline and worktree discipline

The reviewed publication checkpoint is
`integration/fullchain-checkpoint-20260909`, combining theory `c90142ca` with
the E/C/D deliveries below. New sessions should use that shared checkpoint.
Existing development worktrees remain intact: compare their later work with
the source manifests below before transferring a delta. The original C and D
trees include inherited development and are not independent publication units.

The prepared C worktree starts at Git commit
`dc2f13e35ae19b98032b5b710fbae3b2b04922a4`, **with the integration worktree's
current uncommitted source copied on top**. That commit alone does not identify
the working implementation. The local handoff directory supplied at session
startup contains a read-only source snapshot, its file manifest and startup
instructions. The snapshot identifies the actual inherited baseline, including
the delegation policy. It is a development reference, not scientific evidence.

Verify the manifest and worktree before editing. Use that snapshot to review
C's delta: ordinary `git diff HEAD` also includes inherited development.
Do not commit, merge, publish, delete or rewrite the inherited changes as part
of C. Do not change the other development worktrees. Local credentials,
provider settings, dependency installations and caches are not copied; load
the existing local environment separately, following
[installation and operation](INSTALL_AND_OPERATE.md). Never print credentials
or copy them into source, snapshots, reports or job environments.

At integration, review only the changes relative to this baseline and apply
them to the then-current integration code. Refresh the agreed baseline when
necessary; do not silently follow moving files in another checkout. Separate
worktree ledgers can assign the same sequence numbers: use the ledger writer
locally, then replay the relevant task notes through the integration ledger
writer rather than merging conflicting event streams verbatim.
Track C under `T-FULLCHAIN-C`. The separate session has delivered its C0--C3
qualification and baseline-relative delta under work key
`numerical-execution-c-rp0md7r3`. The integration session has reviewed its exact
manifest and four-file patch and connected it through `numerical_jobs`; see
the [live integration report](reports/numerical-execution-integration-2026-09-09.md).
Its submit/inspect/control/collect path preserves E's history and all original
producer outputs before separate blind analysis. The actual DSH disposal and
fresh-host collection control passes. `T-FULLCHAIN-C-INTEGRATION` records this
separate consumer qualification; the legacy synchronous route remains usable
for bounded controls.

The [execution provenance correction](reports/numerical-execution-provenance-2026-09-09.md)
checks analysis-side execution accounting against the original C result. New
collections retain the bound original request privately to verify job identity;
historical archives remain unchanged. The correction is a bounded shared-reader
handoff from main `5d74a623`, separate from the inherited C development delta.

E's [bounded episode](reports/integrated-research-episode-2026-09-09.md) now
reopens the retained category/proposal/check inputs and two actual frozen
numerical/comparison/feedback rounds. The first `continue` caused the declared
blind follow-up; the second remains research intent. C integration precedes
the next low-energy consumer qualification D and useful size studies F. Preserve this
episode as a consumer control, including its optional history, original failed
session and response requests, and separate target-aware records. Both E
episodes reopen unchanged after the C connection.

D's independent checkout delivered matrix-free action, adaptive blocks and a
standalone returned-state producer/reopener through the reviewed C executor.
The integration session reviewed the exact delta and applied it with fixes for
physical JSON parsing, retained producer versions and nonfinite sparse failure
records. See the [integration review](reports/low-energy-ed-integration-2026-09-09.md).
E now connects the reviewed modules through the optional numerical policy,
shared result/history reader, C execution and frozen blind analysis. These
three production owners are live-core; their numerical controls remain
claim-scoped. The connection preserves the original D archive and unresolved
coverage. D can continue numerical convergence and coverage work independently.
The subsequently qualified perturbation increment is now reviewed and applied
from source manifest `ed1b9764f0d778eb81f29ff2e5c24f5cf9ad1a553b6c2a4d829aa0c9b6425a88`:
failed blocks can grow, optional minimum windows remain numerical requests,
and the storage estimate includes its measured margin. Preserve E's public
summary-pilot reader and `observed_prefixes` interface at the next D baseline.
C execution
success and empirical block stability supply no additional spectral-coverage
or phase authority.

## Read before implementing C

Follow [AGENTS.md](../AGENTS.md)'s normal startup route, then read these owners
in order. Inspect the actual code as well as the design.

1. [Execution lifetime, supervision and first implementation scope](design/numerical-input.md#numerical-execution-and-scheduling).
   This already defines the responsibility split and required failure controls.
2. [First numerical round](design/first-round-numerical-protocol.md).
   Learn what the numerical policy and solvers own; C does not choose physical
   sizes, convergence criteria, expected degeneracy or target agreement.
3. [Physical-only input](../prototype/autotqft/realization/numerical_input.py),
   [numerical program](../prototype/autotqft/realization/numerical_program.py),
   [dense reference](../prototype/autotqft/realization/dense_reference.py),
   [first-round consumer](../prototype/autotqft/realization/first_round.py) and
   [study handoff](../prototype/autotqft/realization/study_handoff.py).
   Trace `plan -> run -> analyze -> reopen_numerical`. The unconfigured `run`
   performs a synchronous dense or selected partial solve. The handoff reopens
   records; E now owns decision routing and the continuation connection.
4. [DSH worker lifetime](../integrations/dsh/packages/bundle/src/worker.ts).
   Inspect request timeout and plugin disposal separately. Keep cleanup for
   short synchronous workers; an accepted persistent job must outlive them.
5. Hu's frozen numerical source at `56a6453184ce`, available in the shared Git
   object store. Inspect `lattice_numerics/tools/run_model_acceptance.jl`,
   `lattice_numerics/tools/run_in_fresh_workspace.jl`, and
   `lattice_numerics/library/common/execution/`. For example:

   ```sh
   git show 56a6453184ce:lattice_numerics/tools/run_model_acceptance.jl
   ```

   Review existing resource probes and lifecycle/output specifications before
   adding alternatives. The acceptance driver's live parent lease is not a
   shared resource reservation. If reused, both workspace wrapper and driver
   must run inside the persistent allocation. Distinguish callable code from
   registry entries marked `specification_only`. A later source revision needs
   a scoped review, not an automatic merge.

## C implementation boundary

Start with the smallest adapter that can own a bounded numerical job in the
available environment. During preparation, local `tmux` was available and
`qsub`/`sbatch` were absent from PATH; recheck before selecting the backend.
A persistent local route is sufficient for this increment. There is no need
to install a cluster, support multiple operating systems, or build a general
distributed workflow service.

| Boundary | Owner and allowed change |
| --- | --- |
| New execution adapter, compute-side driver and focused controls | C may add a small `numerical_execution` owner under `prototype/autotqft/realization/`, with its tests. File splitting follows actual need, not a new framework hierarchy. |
| Existing numerical entrypoints, study handoff, role tools and DSH worker lifecycle | E coordinates these shared consumers. C proposes the minimum call-site change with runnable evidence; do not independently rewrite these entrypoints. |
| Lattice contract, category code, physical interpretation, proposer and comparison | Read-only for C. No target or solver fields are added to the lattice contract. |
| Source/test inventories, task notes and C qualification report | C maintains the entries required for its own change through the existing tools. Integrate append-only ledger events through their writer. |
| Top-level status, roadmap, architecture and shared design changes | E consolidates agreed facts at integration. C records proposed amendments in its handoff instead of silently changing project-wide boundaries. |

The adapter consumes frozen physical inputs, numerical requests and granted
resources through the existing boundaries. It returns durable job identity,
bounded status/progress, explicit control outcomes and collected artifacts.
Keep the existing scientific records and writers; add only operational data
that actual admission, reconciliation or collection needs. A process exit is
not artifact validity, numerical quality or a phase conclusion.

The E continuation increment extends `numerical_program.prepare_task` with an
optional keyword-only `history` argument and a checked `history.json` input.
The original model/policy call and `plan/run/analyze` interfaces remain usable.
At C integration, preserve all supplied input bindings, including optional blind
history and the generated first-round binding; do not hard-code a two-file task
or omit history during staging/collection. The C source snapshot predates this
increment, so review the current numerical input owner at that checkpoint.

The compute-side driver owns the accepted stages, prerequisites, reservations
and stopping rules. It must complete those stages without agent heartbeats,
provider access, a live stdout reader, downloads or control-network access.
An out-of-plan scientific decision or additional allocation may wait for the
agent; admitted work must continue without it. C enforces the allocation;
the numerical policy and D own solver choices and adaptive scientific rules.

C uses explicit submit, inspect, collect and supported stop/cancel operations.
Unknown submission or control acknowledgement requires reconciliation before
retry. Failed observation is not job failure. Unsupported parameter changes
are rejected and require a distinct attempt. Do not promise solver checkpoint
resume, live changes or host-reboot survival unless actually implemented and
qualified. A local backend's reservation covers jobs it admits, not unrelated
theory jobs; measure host headroom and account for those separately.

## C checkpoints and acceptance

| Checkpoint | Concrete output |
| --- | --- |
| C0: trace and choose | Inspect the listed code and available backend. Record one request-to-driver-to-artifact trace, input/output seam, permitted files, resource/lifetime assumptions and smallest operational example. State any shared consumer change before making it; continue independent adapter work. |
| C1: run and reopen | Submit a small actual job, observe its intermediate state, let declared dependent stages run and reopen its durable results. Exercise the existing tiny numerical consumer through the same route; retain its normal artifact/quality checks. No new eigensolver or meaningful phase claim is required. |
| C2: failure qualification | Run the bounded controls below against the actual backend, with focused automated tests where meaningful. Record unsupported capabilities explicitly. Mock tests alone do not qualify persistence. |
| C3: integration handoff | Provide the delta relative to the supplied baseline, exact commands and environment requirements without local secrets, retained control outputs, consumer call-site proposal, limitations and remaining work. E reviews the bytes and reruns the affected controls before connecting C to the live numerical role. |

The failure controls must demonstrate:

- Accepted work and declared dependent stages finish after the disposable
  submitting client/session exits and simulated provider access is unavailable.
  Reconnection and repeated collection return the same job without rerunning it.
- Lost submit/control acknowledgements and failed polls reconcile safely;
  unavailable observations retain their timestamps and do not free capacity.
- Concurrent admission respects the joint allocation, including solver threads.
  Reservations are released only after the owned processes have stopped.
- Intermediate diagnostics remain readable without a live log consumer.
  Safe stop and explicit cancellation retain their actual outcomes; unsupported
  parameter changes fail explicitly. Stop is not convergence.
- Failed attempts, incomplete artifacts and resource refusals remain visible
  and cannot be collected as successful numerical or scientific outcomes.

Use tiny deterministic controls and the smallest useful numerical fixture.
The approximately 16,384 Hilbert-dimension reference is a soft **test-only**
upper guide, not a target size or a production limit; C normally needs much
less. No long/heavy numerical launch is part of this handoff. Inject failures
only into owned disposable clients/jobs; do not change host networking,
accounts, other sessions or running theory computations.

## Context, scientific isolation and delegation

Both development sessions need the scientific context. Neither session may
serve as the target-blind scientific numerical agent: numerical planning and
initial analysis run in fresh isolated contexts with only the allowed physical
input and blind history. Operational logs, paths and metadata must not leak
the target or proposer narrative into that role. Freeze initial evidence before
target-aware comparison; proposer feedback cannot rewrite it. The DSH host does
not acquire verification, physical-interpretation or admission authority.

Report changes at the checkpoints with the exact source/baseline, implemented
behavior, checks, limitations and next consumer. The receiving session reads
those files and verifies the outputs instead of relying on a conversational
summary. Ask only when an unresolved choice changes scientific scope, shared
ownership or already agreed authority; do not stop at each routine step.

All development subagents, including readers, reviewers, validators and nested
delegation, must use **`gpt-6-astra` with `reasoning_effort: "max"`**. Set both
explicitly when supported. An inheritance-only fork requires confirmed matching
parent settings; otherwise use an explicitly configurable fork with adequate
task context or continue locally. No silent model/effort fallback is allowed.
This rule does not itself authorize subagents; follow the bounded delegation
scope in [AGENTS.md](../AGENTS.md#delegation). No subagent is needed by default
for this task. Existing sessions do not automatically reload these instructions.

## Starter instruction for the new session

> Work on C only in this numerical-execution worktree. Read AGENTS.md and
> docs/FULLCHAIN_PARALLEL_WORK.md, then verify the local source baseline named
> in the supplied START_HERE.md. Inspect the existing numerical/DSH code and
> hu's frozen implementation before designing changes. Complete C0 through C3
> autonomously within the stated boundaries: one persistent backend, one
> bounded driver, small actual execution and failure controls, and a reviewable
> integration handoff. Preserve inherited dirty work; use the supplied baseline
> to identify your delta. Coordinate shared entrypoint changes with the E
> session. Keep target-blind runtime contexts isolated. Do not start heavy
> numerical work, replace the ED framework, merge or publish. Write repository
> content in English. Any authorized development subagent must explicitly use
> gpt-6-astra with max reasoning; never silently fall back.
