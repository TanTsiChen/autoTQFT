# Proposing lattice models

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Prepare a research assignment, record candidate interactions and use independent checks to guide revisions. The [agent setup](agents.md#deepseek-harness-surface) describes the required runtime.

| Model search | Topics |
| --- | --- |
| **[Start a proposal](#lattice-proposer-session)** | Define the problem, prepare the files and launch the agent |
| <a id="resuming-an-interrupted-study"></a>**[Resume a model search](model-search/resuming.md)** | Recover an interrupted study and its original inputs |
| <a id="independent-proposal-check-feedback"></a><a id="construction-research-catalogue"></a>**[Review a proposal](model-search/feedback.md)** | Independent checks, feedback and the construction catalogue |

## Lattice proposer session

### Research assignment preparation

Apply the existing [assignment boundary](../design/lattice-proposer.md#research-assignments-and-coordination)
when writing a lattice brief or an outer continuing-research task. Keep the
target, explicit user constraints and revisable initial direction distinct in
the actual task, shared allocation notes and native goal. Do not turn an initial
implementation allocation into a permanent restriction or carry an all-peer-read
obligation into a new launch.

<details>
<summary><strong>Example of a research assignment</strong></summary>

For example, an assignment can state:

> Pursue the supplied target under the stated physical constraints. The named
> construction direction is an initial allocation and may change on scientific
> grounds before exhaustion. Consult relevant existing work when overlap or
> reuse affects your choice; no all-peer status scan is required. Preserve the
> owner, evidence and receiving responsibility for earlier pending calculations.
> When new evidence changes the value of a related calculation you own, decide
> whether its remaining output is still needed. An explicit stop preserves the
> unfinished attempt; it is not a scientific refutation or a completed result.
> Distinguish completion of an auxiliary question, a candidate's realization
> inquiry and the continuing search. Retain useful evidence of order even when
> identity is incomplete. Select further work for what it can change in the
> scientific conclusion or construction decision; pause unresolved work with its
> missing evidence and reentry condition when no useful next step is available.

Supply the actual target, restrictions and available material through the
ordinary brief and references. This wording supplies no mechanism or expected
numerical answer. Apply the [evidence and completion boundary](../design/lattice-proposer.md#evidence-and-completion-of-a-question)
at consequential choices. Existing progress and decisions suffice; no new assignment
schema, registry, monitor or scientific scheduler is required.

</details>

The DSH launcher copies `program-lattice-proposal` only for its selected lattice
role. Its skill does not change an outer native research task, and ordinary-file
research does not inherit it. Check the actual selected task and role inputs;
do not copy this target-aware assignment or peer history into blind numerics.
For an existing program, prepare a distinct continuation handoff and retain the
original assignment, scientific inputs, source and job identities. Instruction
adoption does not itself cancel or restart work; an owning researcher's later
explicit continue/stop decision follows the assignment boundary above. Record
actual adoption separately from preparation; do not hot-edit a frozen inquiry or treat an
exposure check as evidence of improved scientific choices or search speed.

Analytical research and checks keep their own scientific responsibility even
when an exact operation is costly. Existing workload, observability and execution
rules apply to an outer program too. Do not interpret a confined diagnostic
limit as permission for an unrestricted shell calculation, or automatically
convert a proof question into a blind physical study to obtain execution access.

### Lattice research storage layout

Prepared tasks and lattice/check/comparison invocations use bound references to
original scientific files. New immutable results live outside the invocation:
by default `<run>-products/<role>`, or the explicit local `--research-products`
location. Fresh task bytes live under `<task>-materials` unless its caller names
an explicit owner. Drafts and the native session remain invocation-owned.
These local locations are not model-visible scientific identifiers or numerical
state formats.

`lattice.materials` resolves local selections. Use public readers rather than
assuming every logical resource is a physical file under the task or run.
Ordinary task, method, check and feedback preparation reuses checked originals;
it does not copy the full producing invocation. A later independent read still
rejects missing or changed required evidence. Removing an invocation is safe
only after its required product/continuation dependencies have been inspected.

For an independent copy, use `lattice.materials.export(output, selected)` on the
explicit scientific closure, then reopen it at the receiver. This validates the
selected originals before publication. Do not export an entire research archive
merely to pass a candidate, derivation or report to another role. ED/MPS state
retention remains numerical-owned.


### Preparing and launching a proposal

The `lattice_task` and `research_host` commands both require `--category-root`
pointing to a retained, verified category. An interpretation is optional.
A researcher can supply predictions in the brief or reference material
even when the interpreter does not cover the target. For a Hamiltonian alone,
[start an independent numerical study](numerical-research.md#ordinary-file-numerical-research).

To prepare a fresh proposal, the public category exporter snapshots the full data,
brief, optional interpretation, and the existing lattice specification/schema
and authoring worksheet. For retained construction input it also stages original category
and construction artifacts. `construction-context.json` lists their actual task
resource names and points to the typed group data/checks in `category.json`.
Implementation provenance remains a reference, not accessible source code.
Historical v2 exposes its availability limit without fabricating these files.
Task preparation does not start category search or a numerical study.

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --brief docs/design/examples/first-open-lattice-proposal-task.md \
  --interpretation "$AUTOTQFT_TARGET_INTERPRETATION" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

Omit the `--interpretation` line if there is no report. A supplied report retains its original evidence status. Add selected UTF-8 text resources with repeated `--reference NAME=FILE`,
`--blind-feedback NAME=FILE`, or `--target-aware-analysis NAME=FILE`. Names are
flat `.json`, `.md` or `.txt` identifiers. Supply original frozen numerical
feedback and its separate target-aware assessment when available. The preparer
checks and binds bytes; it does not qualify those analyses or claim target-blind
execution. New input snapshots use new roots; do not modify completed inputs.

With the pinned DSH CLI, pnpm 11.7.0 on `PATH`, the built integration, and a
configured model route, launch from a named session or use `--no-tmux-check`
for a bounded local probe:

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal --lattice-task "$AUTOTQFT_WORK/lattice-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-01" \
  --route relay-openai --model "${MODEL_ID:?Set MODEL_ID}" --effort high --keep-home \
  'Read the prepared research task, author an explicit candidate, check and freeze it, and record your response to available feedback.'
```

The launcher selects `autotqft-lattice`, with a fresh home/session, only the
lattice skill and the tools declared by its worker. Do not pass category `--slots`,
or `--allocation`. The retired `--s1-task` is rejected for every program.
