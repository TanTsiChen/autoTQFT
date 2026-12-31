# Controlling a research session

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Configure which questions a running study can pursue and how further computation is authorized. See [numerical research sessions](numerical-research.md#ordinary-file-numerical-research) for the workspace and host.

| Research session | Topics |
| --- | --- |
| **[Set the scope](#external-investment-control)** | Scientific question, reference material and control of further work |
| <a id="deploying-the-next-controlled-inquiry"></a>**[Start the next inquiry](research-control/deploy.md)** | Deploy the selected inquiry |
| <a id="research-time-allocation"></a>**[Allocate research time](research-control/allocation.md)** | Set and inspect the time allocation |

## External investment control

The external consumption owner's task can be prepared with
`autotqft.realization.research_scope`. Select **one** scientific brief, or one
already prepared lattice task supplying both its brief and its bound target.
Select older tasks and literature separately as references. The shared prompt
builder supplies operating guidance; do not append a copied campaign acceptance
file as a second active scientific instruction. This prepares input for the
existing owner host, not a new agent, permission or investment policy.

The common owner guidance also separates exploratory investment from a claim
of realization: an informative feasible investigation can be worthwhile while
its mechanism is unresolved. It preserves justified stopping, without requiring
a no-go proof, prescribed parameter scan or positive outcome. Pass the assembled
prompt at fresh entry and re-entry rather than relying on a subordinate
proposer's skill to reach the external owner. This is an instruction change,
not an automatic update to a running conversation or frozen experimental task.

```python
from autotqft.realization import research_scope

owner_input = research_scope.prepare(
    work / "owner-input", brief=work / "scientific-question.txt",
    references=[work / "selected-prior-result.txt"],
    handoffs=[{
        "catalogue": work / "selected-research.json",
        "purpose": "Assess whether the selected finite result applies to this question.",
    }],
)
# For category-bound research, use lattice_task=prepared_lattice_task instead
# of brief=. Its existing category and interpretation remain the selection.
owner_prompt = research_scope.read(owner_input.root).prompt()
# Pass owner_prompt to the configured native owner's existing launch/resume
# entry. Keep account, runtime and process ownership in that local launcher.
# For an explicitly continuing assignment with an existing Search, use
# .prompt(search=search) at both entries, as described below.

request = program.request(
    "numerical-episode", prepared_episode,
    purpose="Investigate the explicitly selected finite physical question.",
    owner_task=owner_input.root,
)
# The usual explicit Program.accept(...) still selects this inquiry.
```

<details>
<summary><strong>Command-line setup and handoffs</strong></summary>

The equivalent preparation and prompt CLI is
`python -m autotqft.realization.research_scope --help`. Re-entry uses the same
prepared owner input. A new operator brief produces a new selection; it does
not overwrite previous packets. `program.owner_input(request_id)` reads the
canonical original's selection, including when a later alias or different
current task exists. Existing requests without this optional selection retain
their original behavior. Do not attach new context to an already admitted
episode by editing its input or investment record.

Program retains the selection with the original request. Host preserves it in
the existing investment binding for direct cold re-entry, and supplies its
scientific objective to ordinary-file comparison, including separate remote
comparison. It is checked text in the comparison prompt, not a grant to the
owner's filesystem. Blind NUM receives neither that objective nor the owner's
selected historical instructions. Explicitly bound target inputs must agree with the original lattice
task or episode before scientific entry. An independent numerical investigation
needs no category archive. The [integrated proposal commands](model-search.md#preparing-and-launching-a-proposal)
require a retained category root. The comparison still reads its original numerical evidence and
separately supplied interpretation; owner prose is not a category certificate.
Prepared bindings establish selection integrity, not semantic agreement of
arbitrary prose, novelty, feasibility or a physical verdict.

`handoffs` is optional. Each entry selects an existing frozen catalogue snapshot
and a receiving purpose; it does not select another native conversation. Use
the database export's explicit roots/relations for the relevant products and
corrections. Their source task/role, applicability and limitations remain in
the records; this prepared owner task is the recipient. The CLI accepts
`--handoff PURPOSE SNAPSHOT` repeatedly. It exposes selected locations and
purposes to the owner without eagerly placing every record in the prompt.
It grants nothing to NUM or comparison. A target-aware Worker receives a chosen
snapshot through the existing `research_catalogue.task_resource` path. Actual
consumer use and native-owner task isolation follow the
[task/handoff contract](../design/lattice-research-database.md#task-conversations-and-scientific-handoffs)
and remain distinct from preparation and indexing.

The [scope-preparation qualification](../reports/fullchain-owner-scope-2026-11-08.txt)
states the composed tests and adoption limits. Existing campaign launchers must
adopt this shared preparation at a new or safe entry; adding an unused prepared
packet does not migrate their instructions. Frozen tasks and pending scientific
work are not rewritten by that adoption.

</details>

<details>
<summary><strong>Deployment and the operator environment</strong></summary>

`autotqft.realization.research_investment` is the consumption owner's entry for
one explicitly controlled program. A request is pending until that owner
accepts its question, purpose, physical conditions, method freedom and return
boundary. Accepting an inquiry allows necessary method/size/accuracy choices;
it does not approve each solve separately. Delivered proposer decisions return
to the owner. This entry never automatically routes an independent successor.

Deploy the Program, Host, original prepared tasks, credentials and command
configuration on the trusted side. Researchers use the existing restricted
DSH role tools and confined Python calculations. Do not expose the Program CLI,
database, control directory, host configuration or credentials through role
read/runtime grants or an unrestricted shell. A researcher able to launch
another credentialed Host or execution backend is outside this deployment's
guarantee. Keep the control directory outside research workspaces and granted
ancestors; the file owner refuses visible or research-writable authority paths.
Scientific subprocesses do not receive the protected Worker environment.

The investment database remains at the protected Host/File entry. Local owners
use their existing local or PBS backend. With `runtime.remote`, the proxy holds
the authority transaction through the remote submission call; the database,
scope and decision history are never copied or sent to the remote owner.
After withdrawal or loss of authority access, it sends `original_only=true`:
the remote owner may receive the same C original but cannot create an absent
command. Changed command arguments still fail C's original-identity checks.
Every controlled remote run includes this boolean, so older owners that lack
the argument refuse before submission. Upgrade the remote file-owner adapter
alongside the proxy when preparing a new controlled deployment.

The operator-selected proxy must be the researcher's only remote submission
route. Protect its transport/configuration and retain the remote owner's file
confinement; a shell or credentials that can invoke the owner directly bypass
this entry. A call admitted before withdrawal may finish remotely after a lost
reply. Inspect its original C identity; do not replay it under a new name.
Withdrawal serializes with dispatch, not the later scheduler/compute start,
and does not cancel admitted jobs. Existing remote-file research is not
automatically adopted. Qualify the selected deployment before adoption. Trusted
operator actions, other programs and numerical-private work remain outside the
selected program.

</details>

<details>
<summary><strong>Request, review and close an inquiry</strong></summary>

Prepare a frozen proposer/check task or an unstarted numerical episode using
the existing public preparation API. Keep the episode outside the protected
control directory. Then, on the trusted side:

```sh
python -m autotqft.realization.research_investment --root "$control_dir" create \
  --owner consumption-owner --purpose "$program_purpose"
python -m autotqft.realization.research_investment --root "$control_dir" request \
  --program proposal-check --task "$prepared_task" --purpose "$inquiry_purpose" \
  --material "$selected_original"
python -m autotqft.realization.research_investment --root "$control_dir" inspect "$request_id"
python -m autotqft.realization.research_investment --root "$control_dir" accept "$request_id" \
  --scope "$scope_file" --reason "$owner_reason"
python -m autotqft.realization.research_investment --root "$control_dir" dispatch "$request_id" --once
```

The scope file is JSON with nonempty `question`, `purpose`, `conditions`,
`freedom` and `return_boundary` strings. The owner reviews the original
materials and relevant alternatives before writing it; a researcher-supplied
statement is not acceptance. `accept` may select several necessary entries
for one inquiry atomically. For a `numerical-episode`, supply its original
`--runtime` and, if needed, `--comparison-runtime` at dispatch. The Python
API accepts an existing `research_host.Host`, including its time allocation.
CLI dispatch accepts the same explicit `--time-allocation FILE`; omitting it on
re-entry inherits the retained allocation. An extension must retain the original
start and previous-deadline history. Omitting `--once` uses the existing Host's
following/recovery behavior. After inspecting an exhausted inference allowance,
the owner may dispatch the same request with `--retry-inference`. This does not
renew investment, extend time allocation or shorten a pending backoff/pause.

Repeated requests with identical input bytes, purpose and materials reuse one
pending record. Renaming roots confers no authority. `inspect` attaches compact
same-subject request history for the owner; matching bytes are only a lookup
lead. Use `associate REQUEST ORIGINAL --reason ...` only after accepting that
the scoped physical question and purpose are the same. Different independent
replications and implementation improvements can be separately accepted even
on the same physical inputs. There is no family blacklist or novelty threshold.

`dispose WORK paused|ended|answered --reason ... --evidence ORIGINAL` withdraws
new work without changing the scientific verdict or cancelling admitted jobs.
Original job inspection, read, finish and owner-controlled stop remain available.
Re-entry receives the same original; it does not reset authorization. Only a
paused inquiry may `renew WORK --reason ... --evidence NEW_BASIS`; stale
`accept` calls and elapsed waiting do not reactivate work. Ended/answered work
needs a new accepted purpose before further investment. An unavailable authority
refuses new commands with an operational nonresult while original file/job
receiving remains available.

Record a consequential owner disposition through that operation when you adopt
it; a separate research note alone does not change investment or enter the
inquiry's shared decision history. Supply the relevant detailed rationale with
`--evidence` when it belongs in the later handoff. `dispose` and `renew` retain
the selected file versions in the Program before committing their decision;
the working files may subsequently change or be removed. A failed file copy
does not commit the disposition or renewed authority. Retained versions survive
an uncertain commit acknowledgement and remain subject to the existing binding
check. This owns only explicitly selected decision evidence, not all research
files or conversation history. Older decisions keep their original references;
recover an unavailable historical version explicitly without rewriting it or
substituting a later draft. The inquiry importer retains
selected UTF-8 text/JSON as cited evidence records; binary evidence retains its
selected binding with an explicit content omission. Select a readable summary
when a large artifact's interpretation is needed in another task. Arbitrary
owner files and native conversations are not imported. Answering one finite
question does not exclude a phase, end the whole candidate family or complete
the Search; the owner chooses those distinct decisions. A delivery alone makes
none of them automatically.

Ended/answered dispositions cannot become paused, including a delayed pause
after closure. Repeated closure and terminal-to-terminal annotations keep
investment inactive. During an authority outage, a cold Host can resume an
existing receiving context with its original binding, caller root and native
context/grants. New calculations and commands still check authority at their
owner. An unstarted role cannot enter offline: an earlier role's completed
delivery is retained, and subsequent receiving reuses it when control returns.
Readable authority with an unknown work or workspace remains a refusal.

The machine checks original input bindings, selected entry/workspace and current
authority. It does not decide physical equivalence or prove that arbitrary code
inside an admitted command stays scientifically useful. Commands admitted before
withdrawal may finish; their existing limits remain. Worker calculation admission
and C submission have explicit start boundaries, not retroactive cancellation.
The control database's request/acceptance/entry times describe owner transitions;
`entered_at` is dispatch association time, not observed inference or compute
start. Measure those separately from the original Host/C records.

For adoption, the original consumption owner selects useful new work, qualifies
all exposed controller/tool/direct-execution routes, then records actual
delivery-to-decision-to-entry delay and human involvement. Pending responsibility
belongs to that owner, not another user-confirmation loop. Existing frozen
research is not hot-edited, restarted or rerun for this acceptance. The
[implementation report](../reports/fullchain-external-investment-2026-11-03.txt)
separates control tests and historical-record replay from actual adoption.

</details>
