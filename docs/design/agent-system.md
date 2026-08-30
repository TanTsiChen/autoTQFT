# Claim-scoped automation harness

The repository contains a bounded task/executor harness under `harness/` and
claim-scoped control code in the flat prototype corpus. It is not the live
theory architecture, not a requirement to use multiple agents, and not a
scientific authority.

The active theory path is described in
[Architecture](../ARCHITECTURE.md). LLM proposal policy is described in
[LLM proposal experiments](agentic-theory-control-and-proposal-experiments.md).

## Purpose

The harness can exercise explicit task kinds against a ledger, constrained
backend, schema validator, and deterministic adjudicator. It is useful for
testing proposal transport, sandbox boundaries, finite retry behavior, and
artifact accounting.

It must not decide mathematical validity, equivalence, novelty, admission,
release, writer state, or product state by model output or executor exit code.

## Components

- `tasks/ledger.jsonl`: append-only operational task events;
- `harness/profiles/`: source profiles and tool/backend policy;
- `harness/generated/` and `.claude/agents/`: generated adapters;
- `harness/contracts/`: typed input/output envelopes;
- `harness/system/agent_system.py`: claim-scoped scheduler/executor loop;
- `harness/system/sandbox.py`: optional executor isolation; and
- deterministic validators/tests that adjudicate returned artifacts.

Generated adapter files are rebuilt from profiles and are not hand-edited.

## Task lifecycle

A task kind declares:

- eligibility and immutable inputs;
- backend/tool policy;
- time and output budget;
- expected artifact schema/location;
- deterministic adjudicator;
- finite retry/diagnostic policy; and
- explicit human or main-workflow return conditions.

Backend timeout, malformed output, unavailable service, or attempt exhaustion
leaves the scientific obligation open. The ledger records what happened; it
does not transform an operational event into a theorem.

## Executor boundary

Executor backends are zero-trust transport. A profile may deny tools, network,
filesystem writes, or unlisted backends. Returned text is accepted only after
schema validation and the claim-specific adjudicator.

A fake backend qualifies transport and mutation behavior only. It never
produces a real model observation. Provider/model metadata, configured tools,
budgets, and reported usage remain provenance, not correctness evidence.

## Main-workflow control

Core repository development remains in one context-bearing main workflow. It
selects the scientific proposition, reviews all edits, runs focused tests, and
integrates the final bytes.

Do not spawn workers simply to occupy capacity or split a coupled refactor.
Delegation is acceptable only for a bounded independent task with frozen
inputs/outputs, disjoint files or read-only scope, explicit authority, and a
review/test budget.

The historical harness supports one-level registered-worker delegation as a
finite experiment boundary. That capability does not recommend routine
delegation, create a persistent theory-proposer role, or change the project's
main-agent policy.

## Maintained theory-proposal calibration

The bounded tool-free V4 symmetry-parameter experiment is the maintained
calibration consumer. It asks a configured model endpoint for four parameter
codes, validates the response, and retains the run manifest. Deterministic
code then constructs and verifies complete category data outside the harness.

The harness does not supply `N/F/R`, inspect external answer rows, alter the
verifier, or decide success. A direct bounded endpoint call remains preferable
if additional agent machinery does not improve the scientific experiment.

Current readiness and execution state belong in [Status](../../STATUS.md), and
work order belongs in [Roadmap](../ROADMAP.md).

## Stops and retries

Retries are finite and operational. Increasing attempts or delegation depth
cannot create scientific completeness. A task returns to the controlling
workflow or an explicit human gate when the registered policy is exhausted.

Do not use the harness as a durable supervisor for heavy computations. Run the
scientific process itself in a visible `tmux` session and use the route's local
scientific resume boundary. A watcher remains read-only.

## Persistence

The ledger and returned proposal artifacts preserve operational provenance.
Scientific persistence begins only when the owning exact contract validates
and retains a terminal result. Prompts, caches, conversation memory, worker
status, and partial output are not durable scientific state.

## Validation

Focused harness tests include:

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" harness/system/agent_system_test.py
"$AUTOTQFT_PYTHON" harness/system/symmetry_parameter_proposer_experiment_test.py
"$AUTOTQFT_PYTHON" harness/gen_adapters.py --check
```

These tests prove their control contracts only. The active category verifier
and retained-outcome tests remain separate.
