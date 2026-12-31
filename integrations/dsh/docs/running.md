# Run a program

[autoTQFT on DeepSeek Harness](../README.md) · [Documentation](../../../docs/README.md)

## Operate

Use Node.js `^22.19 || >=24` with Corepack, `pnpm` 11.7.0 on `PATH` and
`tmux`. Install the [pinned DSH CLI](../../../.agents/skills/deepseek-harness/references/pin.json)
locally, for example with `npm install @deepseek-ai/dsh@0.1.2-rc.1` in a
dedicated directory outside the checkout. Set `AUTOTQFT_DSH_BIN` to the
resulting `node_modules/.bin/dsh` executable. The CLI runs `pnpm` directly
during profile installation, even if you use Corepack to install dependencies.

If `corepack pnpm` works but `pnpm` is missing from `PATH`, run
`corepack enable --install-directory "$HOME/.local/bin" pnpm` with an
existing user-owned directory on `PATH`.

Start at the repository root. Check that the CLI reports 0.1.2-rc.1 and
pnpm reports 11.7.0 before building.

```sh
source .autotqft/env.local
test -x "${AUTOTQFT_DSH_BIN:?Set AUTOTQFT_DSH_BIN to the pinned dsh executable}"
"$AUTOTQFT_DSH_BIN" --version
cd integrations/dsh
pnpm --version
corepack pnpm install --frozen-lockfile
./node_modules/.bin/tsc -b
```

The [integration tests](checks.md#checks) have additional solver prerequisites.
To run a category search, stay in `integrations/dsh` in a named `tmux` session
and set `MODEL_ID` for your configured route.

```sh
node packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" \
  "Read the program skill, then propose two slots and validate the first one."
```

Category runs require an explicit question; the closed calibration's
`--s1-task` switch is rejected. `--slots` optionally sets a total experiment
allowance; omission imposes no total count limit. The policy's optional
`maxValidationRequests` setting independently limits verification/comparison
requests, not one request per proposal. Per-call bounds and execution grants
still apply. Both omitted limits are recorded as `null`, not as a zero budget
or a scientific denominator. `--allocation <file>` selects an
`autotqft-dsh-allocation@v1` split written by
`scripts/dsh_allocation_controller.py` and requires an explicit total `--slots`.

This category profile retains its source-blind, programme-tool exposure; it is
not a universal research entrance. Ordinary-file research or an external host
can directly use the independent theory package with selected inputs/runtimes.
Literature-informed research needs an authorized literature-capable host or
supplied sources; a missing search tool is not evidence of novelty. Do not
silently open a source-blind profile or funnel every method through its catalogue.

The launcher creates a fresh `DSH_HOME` under the run root, installs the
bundle into the profile with startup-only patches, copies the selected program
skill into `$DSH_HOME/skills` (category skills for category free exploration),
writes model routing into `settings.yaml`
(only routes with at least one model; `relay-openai` speaks the Responses
protocol and advertises `low`/`medium`/`high` reasoning efforts), creates an
empty workspace, and execs `dsh`. The run root receives `candidates/`,
`validations/<n>/` (retained roots written by the evidence owner),
`policy/budget.json`, `worker/ledger.json`, `worker.log`,
`session/session.jsonl`, `session/tool-ledger.json`, and
`autotqft-dsh-run.json` last; the per-run `DSH_HOME` is then deleted unless
`--keep-home` is given. An absent manifest leaves one-shot accounting unknown,
not necessarily failed: inspect the live process and launch mode. Web launches
write no such manifest. Existing complete proofs retain their own meaning.

The browser surface:

```sh
node packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high \
  --retained-roots "<dir of retained roots>:<another>" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%Y%m%d-%H%M%S)"
```

The operator surface over an existing directory of run roots:

```sh
node packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
  --operator-roots "$AUTOTQFT_WORK/dsh-runs" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/operator-$(date +%Y%m%d-%H%M%S)"
```

The operator uses the **autoTQFT operator** preset. Its dispatches inherit
the launch route, model and effort. The tmux command sources
`.autotqft/env.local`. See the [operator guide](OPERATOR_GUIDE.md#24-the-operator-surface)
for supported transitions and approval. New numerical investigations and
comparisons run through the [research host](../../../docs/guides/numerical-research/proposals.md).

For the category browser example, open the printed URL, start a session in
the **autoTQFT scratch** workspace and choose **autoTQFT proposer**.
`--retained-roots` names directories whose immediate subdirectories are
retained roots (for `stacking` and `list_retained`); the current run's
`verification/` and original `validations/` roots are also included.
New stacking products supply complete data directly to the shared verifier;
their parent selections and construction origin remain in the research ledger,
not a second category envelope.

Options shared by both modes: `--route relay-anthropic|relay-openai|openai-codex`,
`--model`, `--effort <supported-effort>`, `--identity-budget <seconds>` (a
declared wall budget for the exact identity subprocess; exhaustion is the
typed nonresult `unresolved` at stage `identity`, never a verdict),
`--dsh-patch <file>` (one dsh `--patch` overlay; the composition smoke
mounts its keyless model this way), `--dsh-home`, `--no-tmux-check` (run
mode probes only; never for evidence runs).

For local tests, `--route openai-codex` reads the operator's existing ChatGPT
login through the optional read-only credential plugin and uses DSH's native
Codex transport. `AUTOTQFT_CODEX_HOME` selects the home; otherwise the existing
`CODEX_HOME` or `~/.codex` applies. It copies no auth file into DSH, imports no
Codex context/settings and uses no API-key fallback. Token renewal remains with
Codex. Every scientific role defaults to `gpt-6-astra` with effort `max` through
the shared launcher. CLI options override local environment model/effort values,
which override these defaults. Other models remain explicitly selectable;
there is no automatic weaker fallback. Account selection, model overrides and
backup-account order stay local. The browser E2E driver resolves its options
through the same launcher parser; see the
[operating instructions](../../../docs/guides/agents.md#local-codex-login-for-model-tests).

`--input-modalities` or local `AUTOTQFT_DSH_INPUT_MODALITIES` selects `auto`,
`text` or `text,image`. Automatic selection declares text/image input for the
project model; other models inherit their installed catalogue. Declare the
actual modalities for an uncatalogued replacement and qualify image delivery.
A text-only declaration makes DSH omit attachments before model inference.
The launch record preserves this declaration separately from image rendering.

The optional `--transport` (or local `AUTOTQFT_DSH_TRANSPORT`) passes the installed
provider's `auto`, `sse`, `websocket` or `websocket-cached` choice to the selected
route. Omission or an explicit empty value preserves the provider default;
support remains provider-specific. The choice is recorded in `launch.json`.
For a fresh native Codex run, `sse` can avoid a problematic WebSocket connection
without changing the model or login. This adds no retry of a partially emitted
response, account fallback or continuation of an incomplete tool write.

For retained Study sessions with pending jobs, the run host preserves review and
admission retry after an inference error. It retries reasoning after 30 seconds,
then backs off up to five minutes while continuing operational checks. Recovery
uses the same agent session, worker and accepted job identities; the next turn
re-reads evidence instead of replaying tool writes. Explicit interruption,
abort or a blocked/unclassified ending is not automatically retried. Detached
C work remains independent. If the host itself exits, resume an unfinished
study explicitly through its existing context and connection. This is neither
provider/account fallback nor a new durable supervisor, and retrying inference
does not mean numerical output has been scientifically reviewed.

When the selected adapter supplies them, both file hosts and Worker manifests
retain bounded provider error codes and request identifiers as `provider_code`
and `request_id`. These diagnostic fields do not grant retry authority: recovery
uses the adapter's classified failure code. An explicit provider code, including
an unknown or malformed value, disables the old runtime's exact-message fallback.
Raw messages, response bodies and headers are not copied into these records.
This receiver support does not upgrade the pinned runtime or recover facts lost
by an earlier adapter.

Role tools return structured results and own explicit resource pagination.
The launcher discards inherited `NODE_PATH` to prevent ambient module roots
from overriding the explicitly installed bundle. The bundle disables generic
spill previews and the pressure-triggered tool-result pruner. Both can break
structured results; the pruner can remove the middle of a just-requested page
before the next model call. Role tools retain explicit pagination, and ordinary
history summarization remains enabled. Complete delivery does not establish
model retention or understanding. This changes delivery, not the retained
scientific result or its authority.

Historical rank-16 stacking measurements combined complete verification with
the identity kernel's expensive automorphism census. They are not a timing or
mandatory budget for the current proof-only validation. Request identity only
when the question needs it; an identity timeout remains a separate nonresult
and does not discard the complete positive proof.

---

[autoTQFT on DeepSeek Harness](../README.md) · [Next · Test the integration](checks.md)
