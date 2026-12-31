# Agent setup and model selection

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Configure the agent runtime for a research session. For calculations without an agent, see the [first examples](../INSTALL_AND_OPERATE.md#first-calculations).

**On this page**

- [DeepSeek Harness surface](#deepseek-harness-surface)
- [Operator surface](#operator-surface)
- [Local Codex login for model tests](#local-codex-login-for-model-tests)

## DeepSeek Harness surface

The proposal host is the external DeepSeek Harness (`dsh`), pinned by
`.agents/skills/deepseek-harness/references/pin.json`. Everything about
building, launching, and testing it is owned by
[integrations/dsh/README.md](../../integrations/dsh/README.md) and its
[operator guide](../../integrations/dsh/docs/OPERATOR_GUIDE.md). Follow the
[build instructions](../../integrations/dsh/docs/running.md#operate) first.
Choose the command for the intended mode. The model examples use a live inference route.

```sh
source .autotqft/env.local
test -x "${AUTOTQFT_DSH_BIN:?Set AUTOTQFT_DSH_BIN to the pinned dsh executable}"
"$AUTOTQFT_DSH_BIN" --version
(cd integrations/dsh && pnpm --version)
```

**Single search.** Run in a named `tmux` session.

```sh
node integrations/dsh/packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" "${QUESTION:?Set the research question}"
```

**Browser session.**

```sh
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%s)"
```

The [interactive end-to-end test](../../integrations/dsh/docs/checks.md#interactive-end-to-end-test)
runs a separate browser session with live inference.

**Inspect existing runs.**

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"   # yield by method label
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

The report and allocation controller recursively scan the supplied parent
directories without a fixed depth cutoff. Overlapping roots and filesystem
aliases select each manifest path once. A manifest or existing `launch.json`
is a run boundary, so artifacts/staging are not searched as additional runs;
select an actual nested run's root explicitly when needed. Explicit web-mode
launches are outside one-shot accounting. The report lists missing/invalid
terminal manifests under `unaccounted_runs`, with `selected_run_count` and
`manifest_intake_complete`; unknown attempts/cost are not zero and missing
accounting does not imply that a run has stopped. Such a selected run prevents
automatic allocation changes unless its launch explicitly names a different
program. A nonexistent/non-directory input root is rejected. This does not
discover starts with no launch/manifest record, deduplicate copied run trees,
or measure unavailable provider/research cost; it never synthesizes a terminal.
Keep each run's existing `worker/ledger.json` with its manifest. Candidate
counts cover emitted artifacts; `proposal_occurrences` also counts recorded
parameter/read failures. Missing or contradictory accounting is reported as
unknown, never zero; old missing method labels remain unattributed. Allocation
uses all recorded attempts in its yield denominator, including failures, but
only actual verified terminal outcomes satisfy its evidence threshold.
Incomplete attribution/accounting or mixed run-method labels retain the
calibration split. This does not change the host's emitted-candidate budget
or remint historical manifests.
`validation_cpu_seconds` counts worker plus child CPU for every allowed
validation, including retries and nonresults. It supplies the allocation
tie-break at equal yield; missing measurements keep that comparison in
calibration. `verifier_cpu_seconds` remains the child-process-only diagnostic.
Allocation uses each candidate's final recorded disposition once, while the
yield report counts all requests. Neither view rewrites prior retained proofs.

## Operator surface

The web-only `operator` role shows every run root, prepared task and retained
category under the scanned directories, prepares the next role's input through
the existing writers, and starts that role only after a human clicks **Allow
once** in the browser. It is an operations helper with no scientific authority.

```sh
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
  --operator-roots "$AUTOTQFT_WORK/dsh-runs" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/operator-$(date +%Y%m%d-%H%M%S)"
```

Dispatched roles run `launch.js` in their own tmux sessions
(`autotqft-<program>-<stamp>-NNNN`, windows `compute` and `progress`) with the
operator launch's route, model and effort, under
`<run root>/operator/runs/`. The operator can inspect existing numerical tasks
and receipts. Use the [research host](numerical-research/proposals.md) for new
numerical work and the subsequent comparison.
The inventory reads current formats only; older run roots are listed as
`unreadable`. See the [operator guide](../../integrations/dsh/docs/OPERATOR_GUIDE.md#24-the-operator-surface).

## Local Codex login for model tests

All DSH scientific roles use the same model-selection interface in
`integrations/dsh/packages/bundle/src/launch.ts`: explicit `--model` / `--effort`
override `AUTOTQFT_DSH_MODEL` / `AUTOTQFT_DSH_EFFORT`, which override project
defaults `gpt-6-astra` / `max`. Category proposal, lattice proposal, independent
checking, numerical agents and target-aware comparison share these defaults.
Model and effort remain separate configurable values, with no model allowlist
or automatic downgrade. A replacement model may need an explicitly supported
effort; `--effort ''` explicitly requests its provider default. Inspect the
retained effective request configuration when qualifying a new model or route.
Backend unavailability or rejected effort remains an operational failure.

`--input-modalities` / `AUTOTQFT_DSH_INPUT_MODALITIES` uses `auto` by default:
the project model declares `text,image`, while other models inherit their
installed provider catalogue. Explicit `text` or `text,image` applies only to
the selected model. A replacement absent from that catalogue needs its actual
capabilities declared; DSH otherwise defaults a hand-declared model to text
and omits image attachments before inference. The ordinary launch record keeps
the declared modalities; a null value means catalogue inheritance, not a
qualified capability. Verify actual image delivery when changing the route or
model. This option neither changes the selected model nor enables unsupported
modalities at the provider.

The optional `openai-codex` route reuses a file-based ChatGPT login through
DSH's native pi-ai Codex transport. It requires no API key. Select your own
home and provider in the local shell; omission uses the project model defaults:

```sh
export AUTOTQFT_CODEX_HOME="/path/to/your/codex-home"
node integrations/dsh/packages/bundle/lib/launch.js \
  --program finite-symmetry --route openai-codex \
  --slots 1 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/local-login-01" \
  'Read the program skill and describe the available proposal interface.'
```

Run inside a named tmux session, or add `--no-tmux-check` for a bounded local
probe. The same route works with the [lattice session](model-search.md#lattice-proposer-session). Home resolution is
`AUTOTQFT_CODEX_HOME`, then the existing `CODEX_HOME`, then `~/.codex`. The file
must contain a current ChatGPT login with JWT access-token expiry and account
claims. OS keyring-only logins are not imported by this adapter. See the
[official Codex authentication documentation](https://learn.chatgpt.com/docs/auth#credential-storage).

The host reopens `auth.json` for each request and supplies only the access
grant to the native provider. It does not persist credentials, expose auth files
through agent tools, import Codex instructions/history/configuration, or fall
back to an API key. The official provider endpoint is retained; ambient relay
URLs are not applied. Expired or soon-expiring tokens fail with a redacted
diagnostic. Refresh the selected login with Codex outside the run and retry;
this adapter never rotates refresh tokens or writes the source file.

Account paths, provider details, model overrides and any backup-account order
are machine-local settings. Keep them outside version control (for example
in the ignored `.autotqft/env.local`) and follow the
[local configuration boundary](../PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary).
Use neutral run names; account aliases and their order must not appear in
reports, task records, agent instructions or remote configuration.
Never copy auth into a checkout, task
input, run home or report. An operator may retry a quota-exhausted attempt with
another explicitly selected local home and a fresh run root; there is no hidden
account rotation. Preserve the failed attempt as an operational failure.
As with other routes, custom `--dsh-patch` files execute trusted host code and
must be reviewed before use with real credentials.
