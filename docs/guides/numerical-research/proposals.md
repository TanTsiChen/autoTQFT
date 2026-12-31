# Connect a study to a proposal

[Numerical research sessions](../numerical-research.md) · [Documentation](../../README.md)

## Connecting the proposal and the numerical study

The [research host](../../../prototype/autotqft/realization/research_host.py) runs two `research-files` sessions for each study.

1. **Numerical assessment.** The numerical agent receives the physical model, constraints and question. On continuation it can also consult the selected numerical history. Its workspace excludes the target and expected results.
2. **Comparison.** After delivery, a separate agent reads the original assessment, measurements and target materials. It explains which observations bear on the target, including any limits on the comparison. The proposer receives both reports.

To run the full workflow, [prepare a proposal](../model-search.md#preparing-and-launching-a-proposal). To investigate an existing Hamiltonian independently, [start with physical files](../numerical-research.md#ordinary-file-numerical-research).

### Continuing a proposal

The same caller supervises initial lattice decisions, independent checks and
check-feedback turns. Each receiving directory keeps `attempt-NNNN` invocations
and its existing `continuation.json`; the returned `host` identifies the actual
producer. Recovery resumes the original task, conversation and committed work.
An unfinished check has no delivery yet; a changed committed report or input
binding remains an evidence error. A completed report or decision can be received
after a late launcher failure, while an explicit interruption stops routing.
Operational retries do not consume another scientific research/check round.
`Host.receive(..., retry_inference=True)` explicitly renews an exhausted Worker
allowance after diagnosis; it uses the same supervisor as numerical episodes.

The optional lattice-to-numerics caller is
`python -m autotqft.realization.research_host --help`. It consumes a prepared
lattice task or committed research decision, prepares target-blind physical
inputs, follows numerical reviews, and returns completed evidence through the
existing comparison/lattice decision loop. `--once` returns responsibility for
pending re-entry to its caller. `--continue-episode` resumes the original
workspace and jobs; it does not clone state arrays or resubmit calculations.

`--runtime` supplies the numerical role's ordinary-file grants. By default the
comparison uses that runtime with its own local workspace and additional
target read grants. Select `--comparison-runtime <local-config.json>` (or
`Host(runtime, comparison_runtime=...)`) when comparison needs a different
file owner or environment. For example, remote blind numerical research can
deliver its completed text locally, followed by local target-aware comparison
of those original reports. The separate comparison configuration contains the
same ordinary-file grant fields; it applies only to comparison. Each role keeps
its own invocation grants, workspace, reports and review interval. A failed
comparison resumes without another numerical solve or changes to numerical
permissions. Re-entry must retain both runtime selections; an explicitly
qualified transport replacement follows the existing owner-handoff rules.

Standalone `Host().receive('lattice-proposal', ...)` or
`Host().receive('proposal-check', ...)` needs only the prepared task and product
reader. It does not need a placeholder local pool or numerical runtime. These
Workers retain their existing confined diagnostic tools; passing a runtime to
`Host` does not expose its execution grants to them. The native launcher still
uses its configured interpreter/environment. Preparing or entering a numerical
episode without explicit ordinary-file grants is refused before creating work;
it never selects an implicit local backend. The full-chain CLI still requires
`--runtime` because it can enter numerical research.

Keep the [operator-owned site configuration](../../../prototype/autotqft/execution/PBS.md)
as the single cluster authority. Separate role workspaces/read grants and frozen
per-episode execution selections are derived permissions, not independently
maintained cluster catalogues. In particular, an outer launcher environment or
unused local-pool template is not a second numerical execution policy.

A remote owner enforces its own grants. Additional local read paths do not
change them. Keep numerical remote grants target-blind; granting the target to
a shared remote owner exposes it to every role using that owner. Separate
remote comparison requires its own prepared workspace, read grants and staged
original inputs. This option does not deploy environments, transfer inputs or
add PBS scheduling. Local comparison can read already received text without
copying state arrays or exposing the target to numerical research.

For a new remote comparison, build its target bundle from the same resolved
context used by Host, instead of maintaining a filename list in each experiment:

```python
from autotqft.lattice import materials
from autotqft.realization.lattice_task import (
    comparison_materials, inherited_context, read_task, task_context)

# candidate is the selected original proposal; task is the selected current task.
manifest, inputs, _ = read_task(task)
current = task_context(manifest, inputs)
context = inherited_context(candidate['context'], current=current)
comparison_input.mkdir(parents=True)  # fresh local staging directory
for name, original in comparison_materials(context).items():
    (comparison_input / name).write_bytes(materials.data(original))
# Stage this bundle with the existing explicit deployment operation for the
# separate comparison owner. Pass current as lattice_context to Host.prepare.
```

Without a selected current task, use `inherited_context(candidate['context'])`.
The selection includes current category, interpretation/qualification and the
original members explicitly listed by `construction-context.json`, when present.
It preserves logical filenames and original bytes, including files represented
locally by material locators. It does not copy unselected research history,
catalogues or policy, invent a theory report, or recursively follow provenance
links. Selected physical inputs and the original numerical delivery are supplied
separately. Keep this bundle out of the numerical input directory and grants.

After a changed preparation, check the selected files through the comparison's
actual file owner and confirm numerical isolation. A local binding or a successful
directory/execution preflight does not establish that those scientific files were
staged. Do not repeat this check for every unchanged invocation. Preserve completed
inquiries and their reported input limitations; a useful supplementary comparison
is a separately selected question and does not require repeating numerics.

At a completed caller's explicit study/research/check limit, use
`--continue-research <previous-output>` instead. The new explicit allowances are
additional work, not a reset of the scientific inquiry. This entry reads the
latest retained decision and candidate, keeps the complete preceding blind
numerical history, and resumes the pending action. A zero study allowance does
not launch another study. Pending operations still use their original episode;
an allocation boundary is neither a scientific stop nor an automatic renewal.
The retained question, reference resources and exposure declaration stay bound
to their original Hamiltonian, source and physical conditions, including across
zero-work continuations. A new explicit question replaces the retained one;
changed physical subjects do not inherit it. Episode continuation preserves the
same question when the latest same-subject feedback does not restate it.
One study can include many sizes, commands and agent turns, so study counts do
not measure computation or establish an adequate research allocation.

---

[Numerical research sessions](../numerical-research.md)
