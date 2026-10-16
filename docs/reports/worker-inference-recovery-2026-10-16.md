# Worker inference recovery qualification

Date: 2026-10-16

Issue: [#323](https://github.com/TanTsiChen/autoTQFT/issues/323)

Runtime source: `a02fc8bb2ad74da7bdabbce13e97b4d976b2ae5d`

Base: `427dee5aaad3c632251c3b6d81db94f8da22a429`

## Finding and repaired responsibility

A retryable unfinished inference response could lose its continuation authority
at three successive boundaries. The Worker manifest rejected fields emitted by
the shared failure encoder; the Python consumer discarded the remaining failure
fields; an absent check selection reached a reader that correctly requires a
committed report. An additional caller gap remained: hosted checks and initial
lattice turns were launched once, although numerical episodes already had a
bounded invocation supervisor.

The repair uses the existing owners:

- The [Worker manifest schema](../../integrations/dsh/contracts/autotqft-dsh-run.v1.schema.json)
  accepts the encoder's typed retryability, retry-after and WebSocket cause.
  Arbitrary raw diagnostic fields remain rejected.
- [Invocation reception](../../prototype/autotqft/realization/research_invocation.py)
  preserves the Worker failure fields just as it preserves ordinary-file
  `turn.json`. Explicit interruption, durable delivery and durable pause retain
  their existing precedence. Unknown/authentication/quota failures do not acquire
  invented retry authority.
- [Check discovery](../../prototype/autotqft/realization/research_loop.py) returns
  no delivery when the ledger contains no committed report. It still delegates
  an actual selection to the strict product reader. Check-feedback discovery
  similarly distinguishes no decision from an invalid committed response.
- [The existing host](../../prototype/autotqft/realization/research_host.py)
  supervises Worker attempts using the same exclusive ownership, retained
  deadline, finite inference allowance and backoff as numerical episodes.
  Initial lattice decisions, independent checks and check feedback use this
  service. The router reads evidence from the actual returned producer.

The strict `reopen_check_run()` audit and `read_check_product()` readers are
unchanged. The missing-delivery repair belongs at invocation discovery, rather
than treating their validation exceptions as transient failures. This clarifies
the strict-reader reproduction in the original issue.

No external DSH package, scientific solver, scientific round allocation,
candidate-selection rule or account/model fallback mechanism was changed.
The host does not manufacture a report, phase judgment or new scientific task.
The bare routing API can still invoke once and return; automatic recovery is an
explicit service of its hosted caller.

## Focused and native validation

| Scope | Result |
| --- | --- |
| Invocation, host, independent-check and check-feedback Python suites | 120 tests passed |
| Shared failure encoding and actual Worker schema/consumer controls | 28 TypeScript tests passed |
| Native check resume, lost acknowledgement, committed-report receipt and retryable closure | 4 TypeScript launcher tests passed |
| Native Worker recovery through the host | 1 Python native integration test passed |
| Ordinary-file research and detached-command continuation controls | 8 Python native integration tests passed |
| TypeScript build | Passed |
| Privacy scanner self-tests | 124 passed |
| Outbound code/document scan and source lifecycle check | Passed |

The controls include a malformed committed report, changed recovery inputs,
retained draft/calculation reuse, provider retry timing, exhausted retries,
explicit interruption, authentication/quota/unknown failures, durable pause,
delivery after late launcher failure, and routing to the recovered producer.
Native detached-command controls use small operational commands, not numerical
physics jobs.

## Real-agent interruption and receiving control

The clean runtime head above was exercised with the configured scientific
model, `gpt-6-astra` at `max` effort. The bounded mathematical question was:

$$
A=X_1X_2,\quad B=Z_1Z_2,\quad P=(I+A)(I+B)/4.
$$

The checker independently examined commutation, orthogonal projection and
rank one on two spin-1/2 sites. This was a finite exact-algebra control, not a
numerical search or topological-phase qualification. Existing category input
was read without changing its original evidence.

The observed sequence was:

1. A real provider request failed with an unclassified service error before
   calculation. The run retained two drafts and returned `host_unavailable`.
   This was not the controlled fault and was not automatically reclassified.
2. One explicit operator re-entry resumed that conversation. The real checker
   completed an integer/rational calculation. A test-only supported DSH stream
   hook then emitted an unfinished WebSocket 1012 response.
3. The manifest remained a valid `failed` invocation with its typed retryable
   cause. The existing supervisor automatically resumed the same native
   session. The checker received its original calculation and committed its
   report; the calculation count remained one.
4. The completed check was received through its original bindings into fresh
   lattice feedback. The real lattice proposer cited the original report,
   analytic reasoning and exact outputs, distinguished intentionally false
   controls from failed subject claims, and selected
   `stop / complete_episode`. Routing returned
   `research_episode_completed`.

The finite checker used rational arithmetic. Positive Bell-sector and basis
change controls passed. Intentionally broken commutation, normalization and
generator independence produced the expected adverse outcomes. The report
retained `phase_assessment: not_assessed` and
`qualification: required_separately`. The lattice decision explicitly did not
claim intrinsic topological order or a TQFT realization from this local identity.

Original invocation bytes and the native session identity were preserved.
The single calculation's committed bindings were identical before and after
automatic recovery. No numerical solve was launched, no existing numerical job
was modified, and the background production studies were left with their
original owners.

## Remaining scope

An unclassified provider error still needs diagnosis and explicit re-entry.
The experiment supplies no missing provider status or proof that every generic
service error is transient. Automatically retrying all `PI_AI_ERROR` messages
would erase this distinction.

This qualification establishes operational recovery and check-to-lattice
receiving under a bounded real-agent task. It does not qualify unrestricted
scientific search, large numerical campaigns or a new topological model.
Independent review and publication remain separate from these local tests.

## Recovery-source refinement after independent review

Runtime source: `5b318144b5a373a80c1dbfd1c89e34aebe13a2ba`.

Independent review reproduced a composition missing from the first controls:
retained check work, followed by a retry that fails before Worker startup,
followed by explicit reentry. The newest directory had incorrectly replaced
the original recovery source, creating a fresh conversation and repeating work.

The host now separates attempt numbering, retained context and product receipt.
Every attempt consumes its ordinal. Startup-only directories do not supersede
retained work. Worker commitments and native-file session events identify the
context to validate, not permission to accept it. Missing or malformed committed
state is not bypassed by selecting older work. Ordinary-file signal recording
can precede session creation, so that case remains distinct from an actual
native turn or tool handoff. A failed startup also cannot shorten a saved
research pause. Product readers and the DSH adapter retain their own validation;
the existing invocation supervisor retains exclusive ownership and finite
retry semantics. No new schema, recovery database, scientific decision policy
or command supervisor was introduced.

On this source, all 126 focused Python tests and ten native DSH continuation
tests passed, as did the TypeScript build, lifecycle check and 124 privacy
controls. Controls cover initial lattice research, independent checks and
feedback, successive startup failures, a new receiving caller, corrupted or
missing checkpoints, delivery reuse, pause timing, and surviving original
commands. The checker regression controls reproduced the old failure before the
implementation changed.

A new real `gpt-6-astra` / `max` run completed the same bounded exact-algebra
question. After its first exact calculation, a controlled unfinished WebSocket
1012 response ended inference. Two subsequent launches were deliberately failed
before Worker startup. Explicit test reentries restored the original native
session and calculation, then received the check report. The calculation count
remained one, and all saved original ledger, transcript and manifest bytes were
unchanged. Two native checker invocations and one fresh lattice-feedback
invocation performed the research; the two startup failures were only attempts.

The actual lattice proposer cited fourteen original sources and selected
`stop / complete_episode`. It distinguished the deliberately false controls
from the subject's successful finite algebra checks. The report retained
`phase_assessment: not_assessed` and `qualification: required_separately`.
The complete caller returned `research_episode_completed`. This qualifies
bounded recovery and evidence receiving, not a new lattice model, a topological
phase or unrestricted research effectiveness. No physical solver was launched
by this live-agent control, and existing scientific campaigns were unchanged.

Cold receiving checked all six bound files of the one retained calculation and
all fourteen decision sources. The checker used standard-library rational
arithmetic. The common development gate also passed; its two small numerical
controls ran on the configured remote cluster against the frozen runtime source
and both passed. No local physical numerical execution substituted for them.
An earlier source-transfer timeout occurred before submission; the same owned
destination was verified before the successful submission.

This refinement remains subject to independent review of the updated PR head.
Partially initialized or damaged retained contexts still require their owning
adapter's validation; this change does not authorize bypassing that boundary.
