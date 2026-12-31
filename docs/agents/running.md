# Running research agents

[autoTQFT](../../README.md) · [Contents](../README.md) · [Agentic framework](../SCIENCE_OVERVIEW.md)

[Choose a research role](harness.md#choosing-a-role) and [set up its scientific environment](../guides/environments.md) before starting the agent. Choose a category search, an independent numerical investigation or a model search. The examples below separate local preparation from calls to a model service, which can incur costs.

[Build](#build-the-integration) · [Search for categories](#start-a-category-search) · [Study a Hamiltonian](#study-a-hamiltonian) · [Propose a model](#search-for-a-lattice-model) · [Read the results](#follow-the-results)

## Build the integration

Start at the repository root. Use Node.js `^22.19 || >=24` with Corepack,
pnpm 11.7.0, `tmux` and the [pinned DSH CLI](../../integrations/dsh/docs/running.md#operate).
Set `AUTOTQFT_DSH_BIN` to the CLI executable in your local environment.
DSH invokes `pnpm` directly when it installs a profile.

```sh
source .autotqft/env.local
test -x "${AUTOTQFT_DSH_BIN:?Set AUTOTQFT_DSH_BIN to the pinned dsh executable}"
"$AUTOTQFT_DSH_BIN" --version
cd integrations/dsh
pnpm --version
corepack pnpm install --frozen-lockfile
./node_modules/.bin/tsc -b
```

The optional [integration tests](../../integrations/dsh/docs/checks.md#checks) also exercise
numerical recovery and require a real double-precision PETSc/SLEPc environment.

### Select a model route

| Route | Local configuration |
| --- | --- |
| `relay-openai` | `AUTOTQFT_CODEX_BASE_URL` and `OPENAI_API_KEY` |
| `relay-anthropic` | `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` |
| `openai-codex` | An existing local ChatGPT login for [native Codex access](../../integrations/dsh/docs/running.md#operate) |

Keep credentials outside version control. For the commands below, set `MODEL_ID` to a model available through the selected route. The examples use `relay-openai`. Run each session inside a named `tmux` session.

## Start a category search

From `integrations/dsh`, give the agent four proposal slots and ask it to verify one candidate.

```sh
node packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" \
  "Read the program skill, then propose two slots and validate the first one."
```

The four slots limit the number of experiments. Validation requests can have a separate limit. This example uses a symmetry program with a restricted set of tools. For an open question, see [category research programs](../guides/category-search.md).

## Study a Hamiltonian

Start a separate session from the **repository root** after building the integration. This example copies the physical inputs of [case 105](../numerics/testset-1.md#case-105) to a fresh directory. The numerical agent receives the Hamiltonian and constraints without a target or a previous comparison.

The example configures a local pool with two threads and a 4 GiB memory budget. Check the [workspace requirements](../guides/numerical-research.md#ordinary-file-numerical-research) for your platform, including the Linux confinement and storage settings. Use a Python environment with the numerical tools you intend to grant.

```sh
cd "$AUTOTQFT_REPO_ROOT"
study=$(mktemp -d "$AUTOTQFT_WORK/numerical.XXXXXXXX")
mkdir -p "$study/workspace" "$study/inputs"
cp harness/benchmarks/numerical/set-1/case-105/model.json \
   harness/benchmarks/numerical/set-1/case-105/physical_conditions.json "$study/inputs/"
"$AUTOTQFT_PYTHON" - "$study" <<'PYTHON'
import json, os, sys
from pathlib import Path
from autotqft.execution import local

study = Path(sys.argv[1]).resolve()
source = Path(os.environ["AUTOTQFT_REPO_ROOT"]).resolve() / "prototype"
local.configure(study / "pool", memory_bytes=4 * 2**30, threads=2)
(study / "grants.json").write_text(json.dumps({
    "workspace": str(study / "workspace"),
    "read_paths": [str(study / "inputs")],
    "runtime_paths": [str(source), sys.prefix, sys.base_prefix],
    "python": sys.executable,
    "pool": str(study / "pool"),
    "environment": {"PYTHONPATH": str(source), "OMP_NUM_THREADS": "1"},
}, indent=2))
PYTHON
"$AUTOTQFT_PYTHON" -B integrations/dsh/research_files.py "$study/grants.json" --check-execution
```

The local check uses no model calls. A result of `"status": "checked"` confirms that the host can manage and monitor jobs. It does not reserve resources or test solver execution. Use the following command to start the investigation.

```sh
node integrations/dsh/packages/bundle/lib/launch.js --mode run \
  --program research-files --file-config "$study/grants.json" \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high \
  --run-root "$study/session-1" \
  "Investigate the low-energy physics of the supplied Hamiltonian. Report the observables, your interpretation and the remaining uncertainties."
```

## Search for a lattice model

[Prepare the proposer’s inputs](../lattice/search.md#prepare-a-proposal) with a research brief and any available category data. The [research host](../guides/numerical-research/proposals.md) can run an independent numerical study of a selected Hamiltonian and then a separate comparison with theory. The proposer receives both reports. The [model search guide](../guides/model-search.md) covers runtime selection, study limits and continuation.

## Follow the results

| Session | Where to look | What to check |
| --- | --- | --- |
| Category search | `candidates/` and `validations/` under the run root | The [verifier outcome](../category/verifier.md#reading-a-result) and scope for each submitted candidate |
| Numerical study | The scientific report and files in the workspace | Sizes, geometries, measured observables and uncertainties |
| Lattice model search | Numerical and comparison reports for each study | Which predictions the observations can test and what alternatives remain |

A completed one-shot launch writes `autotqft-dsh-run.json`. Use the scientific records to determine what the run established.

If a session stops, check the existing session, pending jobs and retained results before restarting. Reuse the existing context when resuming a study. The [operator guide](../../integrations/dsh/docs/OPERATOR_GUIDE.md) covers session management and recovery.

[Start a lattice proposal](../guides/model-search.md) · [Run a numerical study](../guides/numerical-research.md) · [Compare with theory](../guides/numerical-research/proposals.md)
