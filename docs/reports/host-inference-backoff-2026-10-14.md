# Project-owned inference waiting and continuation

The ordinary-file research caller now waits progressively longer after
consecutive retryable inference failures, retains that wait across caller
restart, and stops automatic re-entry after its allowance is exhausted.
This is an autoTQFT adapter change against base `f61f591c806c2e4899d2104a841a0436bf74b6dc`.
No Codex, DSH or other external package was modified or replaced.

## Responsibility and behavior

The existing `research_invocation.supervise` owns the retry decision; the
existing file host owns re-entry into original workspaces. Native adapters
still classify inference failures, C owns accepted commands, and scientific
operations and reports retain their existing owners. No new scheduler or
scientific state registry was introduced.

- Consecutive retryable failures double the wait, up to 30 minutes. The initial
  wait uses the configured review interval; a longer provider `Retry-After`
  remains binding. Alternating transient error codes share the allowance.
- `continuation.json` retains the failure count, first failure time and next
  retry time. Restart and repeated `--once` calls cannot erase them or retry early.
- Five automatic retries are allowed after the initial failed invocation.
  A further failure returns `host_unavailable`. An inspected, repaired episode
  can explicitly renew the allowance with `--continue-episode --retry-inference`;
  that option does not bypass a pending wait.
- A successful research turn resets the failure streak. Scientific attention
  times, explicit interruption, final delivery and nonretryable failures retain
  their separate meanings. Accepted commands are not cancelled or resubmitted
  by this adapter.

The CLI and operator instructions are in
[INSTALL_AND_OPERATE](../INSTALL_AND_OPERATE.md#ordinary-file-numerical-research).
The external-package boundary is recorded in [AGENTS.md](../../AGENTS.md#minimal-implementation-rule).

## Validation

The 58 invocation/host tests passed, including persistent backoff, polling,
provider timing, exhausted allowance, explicit CLI re-entry, original-delivery
receiving, interruption and exclusive ownership. The seven native DSH
continuation controls also passed; those controls script model decisions while
running actual hosts and detached C commands. They include three consecutive
failures followed by original-job receiving, authentication failure and explicit
interruption. The TypeScript build and common development gate passed.

A separate real-agent control used the pinned native DSH runtime and configured
`openai-codex` route with `gpt-6-astra`, effort `max`. A test-only stream hook
injected `SERVER`/503 failures; ordinary model responses, scientific code,
tool choices and the delivered report came from the real model. The control
prompt specified a small finite calculation and its lifecycle constraints;
this is not a qualification of autonomous method selection.

| Invocation | Observation |
| --- | --- |
| 1–2 | Inference unavailable before scientific submission. |
| 3 | Agent authored a script and submitted one original command; inference then failed. |
| 4 | Inference failed again while the accepted command remained independent. |
| 5 | Agent inspected the completed original job, read its results and delivered its report. |

The retained retry counts were `1, 2, 3, 4`, with controlled waits of
`1, 2, 4, 8` seconds. Every launch occurred after its saved deadline. Exactly
one scientific job and one script-entry record existed. The successful receipt
reopened without another inference invocation. Total control time was about
289 seconds, including a deliberately inserted 45-second interruption window.

The calculation used the actual lattice interpreter and numerical Hamiltonian
action for two spin-1/2 factors with `H = S_A · S_B`, `J = 1`. For this
four-dimensional control, the agent used real float64 dense diagonalization.
The spectrum was `[-0.75, 0.25, 0.25, 0.25]` and the ground-state one-spin entropy
was `0.6931471805599453` nats. An independent read of retained vectors checked
the explicit spin-product matrix, eigenpair residuals and entanglement without
another eigensolve. This is finite-control evidence, not a topological-phase claim.

The local qualification retains the caller, fault hook, invocation records,
original C receipt, agent-authored source, arrays and report outside the checkout.
Selected SHA-256 bindings are:

| Artifact | SHA-256 |
| --- | --- |
| Control caller | `b9a49476502ac6ed4a0edf9947026bd62597225d0df7cd94735e7ec746b0bd0c` |
| Fault hook | `f33db69dba897d71d5bfa513d9397255c1b35e2e7ce11e4e52bc585581dc0ed5` |
| Agent-authored calculation | `449c8e675cbe23ed1a8b65f5461acdbf9f359bfb6b29e5697e4708a5b4011563` |
| Retained states | `4eaa3caf7b8453979eea4b009724ba3e0bde07aa0154201038bd6df83bf817ef` |
| Delivered report | `b4c816eede3aef6f8a01b6ed35020cca77a0f57b8bcfd95b1797e0a5167f9d44` |

## Native inference entry

The independent native-entry investigation confirmed that the public goal
notifications do not distinguish an agent-authored `blocked` transition from
one caused by a terminal inference error. An independent read followed by an
unconditional goal mutation also cannot preserve a concurrent pause. No goal
watcher or force-resume path was added.

Instead, [`inference_wait.py`](../../integrations/codex/inference_wait.py) is a
standard-library HTTP forwarder at the native host's supported provider boundary.
It waits before forwarding explicitly selected transient failures.
The native host retains its tools, goal lifecycle, model, account and cancellation.
There is no scientific state in this adapter and no external-package patch.
Its native entry uses SSE; after forwarding headers it never replays model output.
The default waits are 10, 20, 40, then 60 seconds, with a longer `Retry-After`
respected. There is one upstream call per incoming request. The native streaming
loop owns the five-retry allowance; its nested HTTP retries are disabled. A
default-provider control reproduced multiplication when both layers retried and
verified the final single-owner path. Quota, authentication,
unknown HTTP errors and other endpoints are passed through without added waiting.
Native classification and recovery remain native. The operator must
select the original upstream endpoint explicitly.

Nine HTTP interface tests and seven installed-native-host tests passed. The latter
use stock Codex 0.162.0 and scripted model controls, including the actual CLI wrapper,
the default authenticated-provider configuration, successful recovery without a
failed turn, an agent-authored blocker followed by capacity failure, cancellation
while waiting, token-budget exhaustion, unknown errors, quota and persistent
service failure. HTTP controls cover credentials remaining in headers, unchanged
request bytes, redirects, provider wait timing and no replay of a partial stream.

A separate real native agent used the existing ChatGPT login, `gpt-6-astra` and
`max` effort through this interface. Only HTTP failures were scripted; the model
chose tools, authored the scientific script, submitted C work and wrote the report.
The finite physics task and lifecycle constraints were supplied by the control.

| Failure injection | Independent job observation |
| --- | --- |
| Two 503s before submission | No scientific job yet. |
| Two 503s after submission | The original C job was running at both injections. |
| Two 503s before result receiving | That same job was completed at both injections. |

The two failure sequences were paced by `1, 2` and `1, 2, 4, 8` controlled
seconds. Native retry notifications confirmed six retries, with no terminal
turn failure. Exactly one job and one script-entry record existed. The agent
received the original arrays and completed its native goal. The control took
about 226 seconds and the native goal reported 47,799 tokens used. The artificial computation-release file was written
by the harness after the running-job faults, solely to make those boundaries
observable; it is not part of the production adapter or research policy.

An independent original-state read checked all four float64 eigenpairs against
the explicit spin-product Hamiltonian, with zero residuals and Gram error
`3.20e-16`. The spectrum was `[-0.75, 0.25, 0.25, 0.25]`; the reduced ground-state
density matrix was `I/2` and its entropy `0.6931471805599452` nats. No second
Hamiltonian solve or agent invocation was used for this check.

The native caller/fault source, original command, state arrays, report and
observations are retained outside the checkout. Selected SHA-256 bindings are:

| Native-control artifact | SHA-256 |
| --- | --- |
| Frozen adapter | `fdaddb11dccb3a66f3b39b79c25c2e10a081e1a88845dbd3e0af2ce021fd9b22` |
| Caller and fault injection | `b8450e7f4796ba7a180748b81be4a634fffa858064d3028e59f8b254139633a0` |
| Agent-authored calculation | `4fd65c1045da86f088f326cdaf62177824508eeafcddb38248a991ffada95150` |
| Retained states | `32a37508fee684eebfb8db7d3cc1a3ac289dc791b6d8f4a748d1503da3222273` |
| Delivered report | `cfaba0722537ac05ba94057903be0521ed8830908beeca7910d8dfbb2d838e5b` |
| Fault observations | `f7af630d2953478c03e2ca327c5905a2c05c0c57b3fc40bf89848238971ddcb8` |

The adapter source was copied before launch and checked unchanged at completion.
The final common development gate, lifecycle inventory, privacy scan and task
ledger checks passed. The focused native controls can be rerun from the checkout:

```sh
AUTOTQFT_NATIVE_CONTROL=1 python -m unittest \
  integrations.codex.inference_wait_test integrations.codex.native_wait_test
```

## Limits

### Custom-provider receiving correction — 2026-10-15

Independent review reproduced an inactive custom-provider configuration: the
adapter wrote the waiting endpoint but did not select that provider. The original
native fixture preselected it and concealed the defect. The adapter now derives
one effective provider ID and uses it for both selection and transport settings.
Native command-line provider overrides are rejected consistently for both entry
types; existing custom authentication and other native settings remain native.
The built-in OpenAI entry still uses the supported custom-provider alias.

On the combined receiving source, 17 HTTP/native controls pass with unmodified
Codex 0.162.1, including default and custom provider selection without fixture
preselection, bounded recovery and cancellation. The actual started thread and
loaded configuration agree on the provider. All 59 research-host/invocation
tests and seven actual DSH continuation controls also pass. These controls use
scripted responses; the two earlier real-agent scientific episodes above retain
their original scope and were not rerun. No external runtime was patched, new
research controller added, or previously stopped campaign reactivated.

The DSH caller backoff and native request waiting are separate entry choices;
neither changes an external package. The native adapter must be selected for an
owned native invocation. Existing sessions are not watched or reactivated, and
this work does not authorize another owner to resume a live research thread.
An unknown error, failed compaction or partial response stream that remains
unresolved by the native host still requires diagnosis. Therefore
[issue #233](https://github.com/TanTsiChen/autoTQFT/issues/233) is not declared
fully closed by these controls. No existing scientific campaign was restarted;
no full release gate or external-package upgrade was performed.
