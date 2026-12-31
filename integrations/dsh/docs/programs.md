# Research programs

[autoTQFT on DeepSeek Harness](../README.md) · [Documentation](../../../docs/README.md)

## Programs

### Research with ordinary files

The [research host](../../../docs/guides/numerical-research/proposals.md) uses
`research-files` for both the independent numerical investigation and the
subsequent comparison with theory. Each invocation has its own working
directory and file grants. The launcher selects `autotqft-files` directly
with `--mode run --program research-files --file-config <grants.json>`
and a research question. This profile uses the file and command tools
[described below](#surfaces).

### Worker programs

The [category registry](../../../prototype/autotqft/search/programs) and
[separate role manifests](../programs) define the operations below.
`free-exploration` combines the available category programs. The other
research roles each run in a separate session.

| Program | Scope | Operations |
| --- | --- | --- |
| `rings` | 1 · Proposal only, `propose` returns `unsupported` | `describe`, `propose` |
| `symmetry` | 2 · A1 levels 1–4 and fixed SO(5)₂ | `describe`, `stratum`, `propose`, `validate`, `identify` |
| `finite-symmetry` | 3 · Selected pointed, TY, representation and quantum-group categories | `describe`, `stratum`, `parameter_orbits`, `propose`, `validate`, `identify` |
| `gauging` | 4 · Selected A4 quotient with an explicit section and supported cocycle | `describe`, `list_retained`, `propose`, `validate` |
| `extension` | 5 · Quadratic forms on ℤ₂ × ℤ₄ for a split extension of ℤ₂ by ℤ₄ | `describe`, `stratum`, `parameter_orbits`, `propose`, `validate`, `identify` |
| `stacking` | 6 · Scalar or matrix Deligne products and full subcategories | `describe`, `list_retained`, `list_subcategories`, `propose`, `validate`, `identify`, `compare_matrix` |
| `orbifold` | 7 · Proposal only, `propose` returns `unsupported` | `describe`, `propose` |
| `free-exploration` | Category programs and method development under one budget | `describe` and the selected programs’ operations |
| `method-development` | Confined Python or explicitly granted Julia methods for complete category data | `describe`, `list_retained`, `propose_method`, `revise_method`, `run_method`, `validate`, `identify`, `compare_matrix`, `feedback`, `conclude_method`, `list_methods`, `read_method`, `apply_method` |
| `lattice-proposal` | Lattice Hamiltonians, revisions and the next research decision | `category_data`, `describe`, `read`, `write`, `check`, `action`, `propose`, `search`, `fetch`, `calculate`, `algebra_expand`, `algebra_check`, `algebra_solve`, `recall`, `catalogue`, `decide`, `principle` |
| `proposal-check` | Independent review of a frozen proposal revision | `describe`, `read`, `write`, `calculate`, `action`, `report` |
| `target-comparison` | Assessment of prepared, frozen numerical evidence | `describe`, `read`, `compare_quantity`, `assess` |
| `numerical-study` | Recovery of an existing Study and its original jobs only | `describe`, `read`, `analyze`, `pause`, `submit`, `inspect`, `progress`, `control`, `collect` |
| `operator` | Web inventory and preparation, with approval for dispatch | `describe`, `inventory`, `inspect`, `prepare`, `dispatch`, `status` |

The table lists registered operations. The selected program, scientific
inputs and execution grants determine which requests are available. For
example, the algebra tools need the corresponding lattice capabilities.

The `heavy` program flag describes a possible workload, not the computation
selected in a session. It remains visible in run accounting without preventing
small calls or free exploration. Before executing known-long work, use the
existing frozen-source and compute-lifetime requirements in
[AGENTS.md](../../../AGENTS.md#long-computations); the launcher retains its tmux check.

<details>
<summary><strong>Category research and its outputs</strong></summary>

The theory [case-study policy](../../../docs/design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
targets generated matrix data and isolated mathematical program research.
The current worker accepts complete matrix outputs and runs confined Python or
explicitly launch-granted Julia methods. Generated code cannot spawn children
or write shared source. Complete positive proofs remain available to public
category/lattice consumers when identity is unresolved. Authorized methods
can be reused as untrusted source without a separate qualification or hash
gate; every generated category is independently verified. Neither receiving
nor reuse asserts distinctness, novelty or a method theorem. The
[method inspection and derivation entrypoints](../../../docs/guides/category-search.md#generated-category-method-research)
expose authorized prior source, helpers, rationale and recorded feedback.
A local derivative names its predecessor without inheriting its grant
or verdict. Reuse is optional input access, not a required memory framework or
separate model-continuation milestone. Scientific usefulness and independent
receiving remain separately qualified claims. The
[receiving report](../../../docs/reports/theory-matrix-fullchain-receiving-2026-09-21.md)
records actual downstream checks and the remaining physical-interpretation gap.

The normal category path is `propose → validate`: validation constructs only
missing data, verifies the complete presentation and retains its independent
proof. Complete method outputs need no construction. Identity is an optional
later `identify` or scoped matrix-comparison call, not part of validation.
It reads the original proof without construction or reverification; failure
does not invalidate a retained positive proof. The separate unverified
`materialize` verb is retired; historical run records are unchanged. A proof
alone establishes neither identity nor novelty. It is not automatic resume,
and existing outputs are never adopted or overwritten.

Category verbs' canonical output is ids, run-root paths, typed outcomes, and
identity status; candidate bytes and exact presentations stay in the run
root. An unsupported category program's `propose` is the typed nonresult
`unsupported`; it is not a statement about any object. `validate` routes one
candidate through the public evidence owner, whose retained root is the only
positive terminal; the model never decides validity.

</details>

<details>
<summary><strong>Lattice proposals and feedback</strong></summary>

`lattice-proposal` uses the same worker/tools/policy/accounting integration in
its own fresh session. It reads prepared complete category and research inputs,
authors drafts, checks/renders physical definitions, freezes versions and records
feedback decisions. The `decide` operation selects `research`, `check`,
`study` or `stop`. The host then routes the decision to the appropriate
role. Category verification and numerical calculations run separately.
The [manifest](../programs/lattice-proposal/program.json) specifies the operations. See the [design](../../../docs/design/lattice-proposer.md#executable-authoring-connection)
and [operating commands](../../../docs/guides/model-search.md#lattice-proposer-session).
The `principle` verb retains construction hypotheses and reasoned revisions in
the existing research ledger. A fresh session can receive selected history,
exact-version checks and a new application brief through the
[construction research handoff](../../../docs/design/lattice-proposer.md#construction-principles-and-scientific-self-evolution).
Importing research grants no program-installation or scientific-admission authority.

</details>

## Surfaces

- **`autotqft-run`** (accounted): `dsh --profile autotqft-run "<task>"` runs
  one agent turn over the selected program's tools with the policy in `deny`
  mode, then writes `autotqft-dsh-run.json` last and exits. The manifest
  conforms to `autotqft-dsh-run@v1`.
- **`autotqft-web`** (exploration): the dsh browser surface composed with the
  `autotqft` agent preset (skills and todo only), the scratch workspace
  pre-registered, and `validate` behind the UI's approval panel. Nothing is
  accounted and no manifest is written; the evidence owner still retains
  roots under the run root.
- **`autotqft-lattice`** (accounted authoring): selected by `--program
  lattice-proposal --lattice-task <prepared-root>` in run mode. The run manifest
  records proposal versions and responses separately from category candidates.
  Category slots, allocation and validation budgets do not apply. The current
  tool set offers prepared-text retrieval, draft authoring, public arXiv
  search/fetch and confined proposal calculations. The first execution backend
  is macOS Seatbelt; other platforms return unavailable. Research records and
  their nonresults remain distinct from independent evidence. An
  [actual-model pilot](../../../docs/reports/local-codex-auth-lattice-pilot-2026-09-08.md)
  exercised one submission and feedback correction. Formula conformance and
  numerical results retain separate scientific checks.
- **`autotqft-check`** reviews one proposed revision. Supply `--program
  proposal-check --check-task <prepared-root>`. See [independent checks](../../../docs/guides/model-search/feedback.md).
- **`autotqft-files`** runs a new [numerical study or comparison](../../../docs/guides/numerical-research/proposals.md)
  with the selected files and command runner. Its session keeps its own scientific reports.
- **`autotqft-numerical`** (accounted recovery): `--mode run --program
  numerical-study --numerical-task <original-root> --numerical-context
  <original-checkpoint>` reads and collects already admitted Study work. It
  can retry the same job identity, inspect/review, analyze or pause. Fresh Study
  research, experiments and measurements are retired. New numerical research
  uses ordinary physical files and the independent numerical package. Original
  scientific archives and the compute entry for already bound C stages remain
  readable/executable without recreating their producing agent.
- **`autotqft-comparison`** (accounted target-aware interpretation): selected by
  `--program target-comparison --comparison-task <prepared-root>`. It reads
  bound target/proposal and frozen numerical text, then freezes one separate
  assessment. There is no numerical execution or upstream-write tool. The
  [handoff](../../../docs/design/lattice-proposer.md#frozen-comparison-and-proposer-continuation)
  checks original model/study correspondence and gives a fresh lattice proposer both
  the unchanged numerical analysis and comparison. Phase admission is separate.
- **`autotqft-operator`** (browser, unaccounted): selected by `--mode web --program
  operator --operator-roots <dir:dir>`. The `autoTQFT operator` preset sees the
  `autotqft_operator_*` tools only. `inventory` and `inspect` read run roots,
  prepared tasks, numerical tasks, execution receipts and retained categories in
  their current formats and list everything else as `unreadable`; `prepare`
  writes the next role's input under `<run root>/operator/tasks/` through the
  existing `lattice_task`, `proposal_check_program` and `study_handoff` writers
  from catalogued briefs (`--operator-briefs`); `dispatch` always stops at the approval panel and,
  once a human clicks **Allow once**, starts `launch.js` for that role in a fresh
  tmux session (`compute` and `progress` windows) whose run root lies under
  `<run root>/operator/runs/`. Records live in `<run root>/operator/` and the
  worker ledger; no run manifest is written and no free text reaches a role.
  The policy refuses to compose the operator outside `ask` mode. See the
  [operator guide](OPERATOR_GUIDE.md#24-the-operator-surface).

<details>
<summary><strong>Scientific files and role isolation</strong></summary>

The optional **`autotqft-files`** profile is selected with
`--program research-files --file-config <local-grants.json>` and an explicit
research task. It reads/writes granted ordinary files and submits detached
commands through C, without a scientific Worker. `pause` and `finish` end the
native turn with different meanings. See the
[ordinary-file operating guide](../../../docs/guides/numerical-research.md#ordinary-file-numerical-research).
`research_job({})` discovers every authorized original with its status and
available costs, without reading command output. Select a returned `name` to
inspect its output tail; original logs and failure diagnostics remain available.
See the [compact-discovery receiving scope](../../../docs/reports/compact-job-discovery-2026-10-20.md).
Submission names are local to the canonical research workspace. Two workspaces
may both submit `baseline12` in one execution pool. Once the original is known,
the adapter returns its stable execution name as `name`; use it to inspect,
stop or revisit the original. Repeating the workspace label also finds the
same job after reconnection. A changed command still requires a new label.
If lookup is unavailable or finds no original, the reply retains the supplied name so
recovery resolves the same original instead of creating another identity.
Local lookup shares the executor's request-publication lock; a genuinely
incomplete original still fails rather than authorizing another submission.
Existing unqualified originals keep their names and remain reusable; no jobs
are renamed. Local and PBS submissions use the same naming boundary, while C
retains global execution identities and shared resource accounting. A new
invocation or an alias for the same workspace does not create a new owner.

On Linux, the file launcher joins its own namespace cleanup before returning
bubblewrap's native exit status. An isolated, operator-owned bootstrap uses
kernel child adoption and waits for its children; unavailable adoption prevents
launch. This keeps bubblewrap's remaining init process inside the submitted
foreground lifetime. File/network grants and parent-death behavior are preserved.
Research scripts still need to wait for their scientific children. C retains
the original admission, occupation and cancellation rules, including its checks
for actual surviving computation. The
[Linux consumer qualification](../../../docs/reports/fullchain-confinement-lifetime-2026-10-25.txt)
records the reproduced failure, selected boundary and validation limits.

The other role surfaces use one serial Python Worker per research run, independently
owned by tmux. Short file-based control calls admit and observe operations;
waiting or releasing the DSH connection does not cancel accepted computation.
A pending tool result supplies its operation identifier for `autotqft_operation`.
The direct stdio entry remains available to synchronous callers. See the
[shared lifetime boundary](../../../docs/reports/shared-host-lifetime-2026-10-09.md).
Roles retain an empty scratch workspace, locally selected model routes and
`DSH_TELEMETRY_DISABLED=1`.

</details>

---

[autoTQFT on DeepSeek Harness](../README.md) · [Next · Run a program](running.md)
