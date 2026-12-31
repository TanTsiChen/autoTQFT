# Start the next inquiry

[Controlling a research session](../research-control.md) · [Documentation](../../README.md)

## Deploying the next controlled inquiry

The selected deployment is a trusted owner invoking Program directly, followed
by Host and the existing restricted DSH role. The owner may prepare inputs,
accept/withdraw investment and choose runtime settings. The researcher has only
the role's declared tools and confined calculation/command environment. Do not
put an additional shell-capable researcher around Host, or classify such a
researcher as the trusted owner merely to include an existing deployment.
Shell/network access plus task instructions is not this boundary.

Use a frozen source with its built DSH bundle and qualified scientific runtime.
Keep the control directory, allocation, runtime configuration,
credentials and any owner recovery code outside researcher-writable paths and
read/runtime grants. Prepared scientific inputs use their existing selected
resource grants and original bindings. For remote commands, qualify the proxy
and selected remote owner together; no direct transport credentials or alternative submission tool
may be exposed to the researcher. The owner-side database is not copied remotely.
Generic shell, filesystem and delegation tools remain disabled by the existing
DSH profile; registered tools outside its declared roster cause profile drift.
Role-specific literature, calculation and method tools retain their existing
availability. A new outer host/tool or remote route needs its own qualification.

After [request, owner review and acceptance](../research-control.md#external-investment-control), enter an existing persistent
terminal (or create one with `tmux new-session -s "$session_name"`) on the trusted
side, select the frozen source/environment and run:

```sh
cd "$source_dir"
source .autotqft/env.local
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_investment \
  --root "$control_dir" dispatch "$request_id" --time-allocation "$allocation_file"
```

The allocation file is the owner's existing JSON admission window, not a new
default budget. Omit the flag when no window was selected. Numerical episodes
also need the original `--runtime` and optional `--comparison-runtime`. Host
follows the original role's reviews and selected completions; no outer model is
needed to poll it. A one-shot caller using `--once` must arrange its own re-entry.
After a stopped caller, repeat `dispatch` with the same request and runtime;
omit the allocation flag to inherit its saved value. Original Host locking,
context and C identity prevent parallel entry and duplicate receiving. A delivered
proposer/feedback decision returns to the consumption owner. It does not start
the next scientific question. Submit a new request for an independent successor.

Save `inspect` output for the original request on the trusted side after its
entry is associated. It records `entry.task`, `entry.program`, `original_root`,
work and owner decision times. This is recovery context, never a grant to copy
into a new root. Withdraw with `dispose WORK paused|ended|answered` and original
evidence, then use the same dispatch to receive any original result. Only paused
work can renew with a new owner-received basis; elapsed waiting is insufficient.
For provider/account repair, retain the configured owner recovery mechanism.
Add `--retry-inference` only after inspecting the stopped original; do not put it
in an unconditional restart loop.

When the authority database itself is unavailable, the Program CLI cannot read
its request/decision records. Use the existing Host receiving API against the
saved original, never create a replacement Program or grant. For a retained
lattice-proposal entry, this owner-side example uses the saved inspect output:

```python
import json
from pathlib import Path
from autotqft.realization import research_host, study_handoff

selection = json.loads(Path("original-selection.json").read_bytes())
entry = selection["entry"]
if entry["program"] != "lattice-proposal":
    raise ValueError("Select the original lattice-proposal entry.")
research_host.checked_file(entry["source"])
task, original = Path(entry["task"]), Path(selection["original_root"])
if not (original / "investment.json").is_file():
    raise ValueError("The original retained investment binding is required.")
_, result = research_host.Host().receive(
    "lattice-proposal", task, original,
    lambda run: study_handoff.read_lattice_decision(run, checkpoint=True, task=task),
)
print(json.dumps(result, ensure_ascii=False, indent=2))
```

For a retained numerical episode, use `Host(original_runtime,
comparison_runtime=original_comparison_runtime).episode(original_root)` with
the same retained binding. Both paths inherit their original allocation. Only
an existing receiving context can resume during an outage; new calculations,
commands and unstarted roles stay refused. An exhausted inference allowance
still requires explicit owner-selected `retry_inference=True`. If a needed
original file or runtime is also unavailable, restore it; a new root cannot
substitute for that evidence. Once authority returns, dispatch the same request.

For actual adoption, retain the original request/material delivery time, owner
decision time, Program association time, actual Host/C start and any human
intervention. Use those distinct events to measure delays; `entered_at` alone
is not compute start. The
[deployment report](../../reports/fullchain-controlled-deployment-2026-11-04.txt)
records the qualified entry and its limits. Existing unrestricted outer sessions
are unchanged. The original consumption owner selects the useful new inquiry;
numerical scientific co-review and useful adoption remain separate from runtime
controls and merge.

---

[Controlling a research session](../research-control.md) · [Next · Allocate research time](allocation.md)
