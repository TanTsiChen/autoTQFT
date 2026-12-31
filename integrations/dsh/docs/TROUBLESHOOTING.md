# Troubleshooting: autoTQFT on DeepSeek Harness

Symptoms, causes found by reproduction, and fixes. Every entry names where
to look first. See [OPERATOR_GUIDE.md](OPERATOR_GUIDE.md) for normal
operation and [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) for internals.

## Where to look

| question | file |
|---|---|
| what did the worker do | `<run root>/worker/ledger.json` (candidates, validations with stage and seconds, proposals, typed errors) |
| what did the owners print | `<run root>/worker.log` (`AUTOTQFT_PROGRESS` events; tracebacks of implementation failures) |
| what did the model see and say | `<run root>/session/session.jsonl` (accounted runs) or the **Session log** download in the browser |
| what was denied or budgeted | `<run root>/policy/budget.json` |
| how the run was launched | `<run root>/launch.json` |
| the one-shot session accounting (not a category verdict) | `<run root>/autotqft-dsh-run.json` (`terminal.state`, `session.turn_end_kind`) |
| the e2e's view | `<report root>/e2e-report.json`, `screenshots/<ordinal>-<program>/`, `ledgers/<ordinal>-<program>.json` |

A direct probe bypasses dsh entirely and is the fastest way to isolate a
worker or owner problem:

```sh
source .autotqft/env.local; export PYTHONPATH="$(pwd)/prototype"
AUTOTQFT_RUN_ROOT="$AUTOTQFT_WORK/dsh-runs/probe-$(date +%s)" AUTOTQFT_PROGRAM=finite-symmetry \
"$AUTOTQFT_PYTHON" -B - <<'EOF'
import os, json
from autotqft.dshworker import Worker
w = Worker(os.environ["AUTOTQFT_RUN_ROOT"], "finite-symmetry")
r = w.dispatch("finite-symmetry.propose", {"slots": 1})
print(json.dumps(w.dispatch("finite-symmetry.validate", {"candidate_record_id": r["candidates"][0]["candidate_record_id"]}))[:400])
EOF
```

<details>
<summary><strong>Launch and composition</strong></summary>

## Launch and composition

**`dsh: NO_ADAPTER: no adapter registered for provider "<route>"`** at the
first model request, with no earlier diagnostic. dsh refused the whole
`llm-pi-ai` settings section. The known trigger is a hand-declared route
with an explicitly empty `models: []`; the launcher now emits a route only
when it has at least one model (`AUTOTQFT_ANTHROPIC_MODEL` or
`AUTOTQFT_CODEX_MODEL`, or the selected model). Bisect by editing the run's
`settings.yaml` and running `dsh --profile headless "Reply OK"` with that
`DSH_HOME`.

**`autotqft-run: dsh executable not found`** from inside tmux although
`AUTOTQFT_DSH_BIN` is exported in your shell. A tmux server does not
inherit the client's environment; export the variable inside the tmux
command (the e2e driver does this) or put it in `.autotqft/env.local`.

**`autotqft-run: AUTOTQFT_PYTHON and AUTOTQFT_WORK must be set`**. Source
`.autotqft/env.local` in the same shell that runs the launcher.

**`autotqft-run: run root must be fresh`**. The launcher never reuses a run
root; pick a new directory.

**`autotqft-run: route <r> has no base URL in the environment`** for a
keyless route such as `autotqft-mock`. A route the environment does not
provide is accepted only together with `--dsh-patch`, whose overlay must
register the adapter.

**Every `propose` after the first is denied `budget_exhausted` although no
candidate was written.** Inspect the explicitly selected `--slots`/allocation
and the Worker's retained settlement. An admitted method experiment counts
even if it returns a report or a nonresult rather than a category; a refusal
before admission does not count. An omitted total allowance is `null` and must
not reject a later call because a per-call batch maximum was reached. Validation
has its own optional limit, not one request per proposal. Do not create cosmetic
method versions to work around a caller-selected run allowance.

**`patch: name mismatch for <row> ... skipping`** in the boot output. A
non-insert patch row named a different plugin than the row it targets; dsh
skips it silently otherwise. Override by `config` or `disabled`, or disable
the row and `insert` a new one under a new id.

**The browser shows no "autoTQFT proposer" preset or the picker asks for a
workspace.** The web profile did not compose: check `dsh --profile
autotqft-web --dump-config` under the run's `DSH_HOME` for the
`agent-presets` row (`default: autotqft`) and the `autotqft-web-workspace`
row, and `<run root>/web.json` for the registered workspace.

**The model says a program skill "could not be loaded".** The skill's YAML
front matter is invalid; a colon inside an unquoted `description` is the
usual cause. Quote the description. Skills are copied from
`.agents/skills/program-*` into `$DSH_HOME/skills` at launch, so relaunch
after fixing.

</details>

<details>
<summary><strong>Worker issues</strong></summary>

## Worker

**A tool result reads `implementation_failure: worker verb failed:
WorkerRefused`.** A typed refusal was not recognized because the worker's
module was imported twice (as `__main__` and as the package). Fixed: the
entry point re-enters through the package module and refusals are
recognized by shape. If it reappears, check that no verbs module imports
`WorkerRefused` from anywhere but `autotqft.dshworker`.

**The worker exits right after a validation; the manifest says
`worker.exit_state: crashed` and later tools fail with "worker is not
running".** An exact backend child that shares the worker's stdin flipped
it to non-blocking (`O_NONBLOCK` is a property of the shared file
description), and a read then returned a false end of input. The reader now
reasserts blocking mode before every read (regression test in
`dshworker_test.py`). Diagnose with `fcntl(0, F_GETFL)` after a validation
in a direct probe.

**`worker/ledger.json` lags or lacks a running validation.** The ledger is
checkpointed after every request and before each validation starts; a
validation in flight shows `seconds: 0`. If the file is missing, the run
root is not writable or `AUTOTQFT_RUN_ROOT` was empty.

**A tool call has no visible return for a long time.** Inspect the worker's
current stage and native internal progress; elapsed time alone does not
identify the stage or prove a deadlock. The bridge request timer is
3,600,000 ms by default; the existing startup overlay can set
`autotqft-worker.config.requestTimeoutMs`. That timer does not itself stop
computation. `--identity-budget` bounds identity, not completion or verification;
the generated-method grant bounds only that execution. See the
[operating instructions](../../../docs/guides/category-search.md#generated-category-method-research)
before changing any of them. Known-long jobs need frozen sources and tmux.

**No `autotqft-dsh-run.json`.** Web mode never writes this manifest. For
one-shot runs inspect the actual process and launch: the run may still be
live, interrupted or have failed before final accounting. Do not infer a
category rejection or discard original complete proofs from this absence.

</details>

<details>
<summary><strong>Validation outcomes</strong></summary>

## Validation outcomes

**`unsupported`.** The constructor explicitly reports that the input lies
outside its implemented domain, or the bound verifier receipt says
`UNSUPPORTED`. Read the actual stage and diagnostic before choosing a different
method or representation; this is not a category refutation. Unknown failures
and malformed bindings remain `unresolved`, even if their message says
"unsupported". Review constructor/verifier qualification before extending a
domain; registering a route is not qualification. The shared
`autotqft.search.execution.FAMILIES` supplies research route bindings;
mathematical construction operations in `autotqft.completion` do not load this table.

**A complete positive with identity not computed.** Current complete-method
outputs report `verifier_positive`; historical or later-failed structured
attempts can report `unresolved` with `verification_proved: true`. Read
the original complete proof and the separate identity reason. Identity may
be unsupported, exceed its declared budget or fail operationally; a stage
name alone does not identify the cause. Complete N/F or N/F/R remains useful
verified data, without distinctness or novelty.

**`unresolved` at stage `completion`.** Inspect the first owner failure in
`worker.log`: missing runtime dependencies, a resource stop, unsupported
algebra or an implementation error is not a mathematical negative. Do not
guess an input-hash mismatch from the stage label.

**`verifier_rejection`.** This includes typed parameter/contract refusals and
bound verifier outcomes `DISPROVED` or `INPUT_INVALID`. Only the original
complete `DISPROVED` receipt supports a mathematical counterexample. Inspect
`verification_outcome`, the receipt and complete proof before proposing a new
calculation; method feedback reads the original evidence without rerunning it.

**Completion of a stacked candidate takes minutes.** Inspect the actual
parent ranks, multiplicities, coefficient field, coordinate denominator and
current construction/proof/identity stages. Use prior comparable whole-path
measurements. Rank alone is not a cost model; do not replace a required
high-multiplicity question with an easier low-rank result.

</details>

<details>
<summary><strong>Browser and end-to-end checks</strong></summary>

## Browser surface and e2e

**Playwright times out on `goto` with `networkidle`.** The page holds a
streaming connection; wait for `domcontentloaded` and then for the composer
(role `textbox`, name "Message or run a task..." or "Describe what you want
to build...") as the driver does.

**The driver types into the wrong box.** The hidden session-search input is
also a `textbox`; select the composer by accessible name.

**The driver reports `model_idle_without_outcome`.** The model stopped
without calling the expected tool (it asked a question, refused, or
reported early). Read `screenshots/<ordinal>-<program>/NN-outcome.png` and
`ledgers/<ordinal>-<program>.json`; adjust the request in `PLAN` or the program's
skill.

**The first visit shows an "Internal Testing Notice".** It is dsh's
onboarding step; the driver clicks **Continue**; a person clicks it once per
`DSH_HOME`.

**Leftover processes after killing a tmux session.** The worker runs in its
own process group; `tmux kill-session` does not reach it. The driver kills
the group; by hand: `pgrep -f "autotqft.dshworker --run-root <run root>"`,
then `kill -TERM -- -<pgid>`.

**Report output is refused as reused or overlapping.** Choose a fresh report
directory outside the supplied parent directories. An earlier kept report
can supply inputs but cannot be reused as writable output. The driver cleans
only its new `<report root>/runs` after the chain; `--keep` preserves that
directory for later readers. Never clean inputs or reports with a broad glob.

</details>

<details>
<summary><strong>Manifest and gates</strong></summary>

## Manifest and gates

**`terminal.state: accounting_mismatch`.** The worker ledger was unavailable
both over the protocol and on disk, or an installed bundle patch could not
be digested from `$DSH_HOME` (the run passed `--keep-home`? the manifest is
built before deletion, so this means the profile directory was not where
the launcher installs it).

**`terminal.state: profile_drift`.** The installed `@autotqft/dsh-bundle`
patch or the installed profile patch differs from the checkout's, the
allowed tool roster differs from what the served manifests declare, or the
dsh registry holds a tool outside that roster (the stderr line names it,
for example `registered tools ["bash"]`). A `--dsh-patch` overlay or a
base-bundle change that re-enables a tool is the usual cause; the bundle
patch disables the base rows `tool-jobs`, `tool-subagent-control`,
`tool-subagent-list-agents`, and `plan-mode` for this reason. Rebuild and
relaunch; do not edit a run's `DSH_HOME`.

**`terminal.state: accounting_mismatch` with `session/contract-violations.json`.**
The worker checked the manifest body against
`contracts/autotqft-dsh-run.v1.schema.json` and listed violations; the
manifest was still written. Fix the surface (or the contract, as a reviewed
change) and rerun; never hand-edit the manifest.

**`hello` fails with "program manifest ... does not satisfy autotqft-program@v1".**
The registry validates every `program.json` at load; fix the manifest.

**`source.commit`, `dirty_tree` or `checkout_kind` is null.** The worker could
not observe that Git fact. Current startup and accounting allow null; an old
"could not name the checkout commit" refusal indicates a different executable
revision. Inspect the selected checkout and installed bundle. Source facts
neither establish immutability nor replace the launch owner's known-long
source/lifetime obligations. Do not add a worker-source hash lock to repair
missing observational metadata.

**`source_lifecycle_inventory` fails with "calls private cross-stage name"
or "lack lifecycle review".** Classify new sources in the CSV; never call a
private helper of another stage from live code (derive what you need from
public results or exception chains).

**Where should a new test run?** Select its validation layer from the changed
proposition and known dependencies. Edit `scripts/prepush_suites.sh` only when
the test belongs to the ordinary G0/G1 kernel; deeper tests remain callable at
their owning claim boundary. Review additions and removals against
`docs/REPOSITORY_GOVERNANCE.md`. There is no duplicate entry-count inventory to
update. Run the affected tests and retain native failure propagation.

</details>
