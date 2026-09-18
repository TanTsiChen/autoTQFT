# dsh operator surface: keyless controls and approval-panel smoke (2026-09-16)

Task `T-DSH-OPERATOR`, branch `dsh-operator-20260916` on main `cc8cf0a6`.
This report records the operational qualification of the new web-only
`operator` role. It records no new scientific result: the dispatched smoke run
proposes one deterministic V4 candidate whose validation reaches the already
known identity class through the ordinary owners.

## What was built

- `prototype/autotqft/realization/operator_program.py`: `scan()` classifies the
  immediate children of scanned roots as `dsh_run`, `prepared_task`,
  `numerical_task`, `execution_receipt`, `retained_category` or `unreadable`
  (current formats only); `TRANSITIONS` is the fixed table; `Session.prepare`
  calls only `lattice_task.prepare_lattice_task`,
  `proposal_check_program.prepare_check_task`, `study_handoff.prepare_*` and
  `numerical_jobs.prepare` with catalogued briefs/policies; `Session.dispatch`
  assembles the `launch.js` argv in code and `tmux_spawn` starts it in a
  detached tmux session (`compute`, `progress`) that sources `.autotqft/env.local`
  from the checkout root. Records: `operator/tasks/NNNN-*.json`,
  `operator/dispatches/NNNN.json`, the `operator` worker-ledger field.
- `integrations/dsh/programs/operator/program.json`, profile
  `autotqft-operator`, preset `autotqft-operator`, skill `program-operator`.
- Contract `autotqft-program@v1`: coordinate `operator`, verb role `dispatch`,
  output profile `operator-dispatch`, an operator rule; `dispatch` is refused
  for every other coordinate. The run-manifest contract is unchanged.
- `policy.ts`: the operator composes only in `ask` mode and every
  `dispatch`-role tool returns `ask`; `launch.ts`: `--program operator` needs
  `--mode web` and `--operator-roots`; dispatched roles inherit the launch's
  route, model, effort and `--patch` overlay; `worker.ts` forwards the
  operator variables and never provider credentials.

## Keyless controls (all pass on this checkout)

| control | result |
| --- | --- |
| `autotqft/realization/operator_program_test.py` | 7 tests pass |
| `autotqft/dshworker_test.py` (with the operator case) | 26 tests pass |
| vitest `policy.test.ts` (operator ask/deny case), `drift`, `pin`, `operator-role.smoke` | pass |
| `source_lifecycle_inventory --check`, `development_gate_entry_inventory --check`, `validation_gate_policy --check` | pass |

The `operator-role.smoke` vitest was added after the first browser smoke
failed at boot: two verb parameters declared `enum` without `type`, which the
pinned dsh parameter DSL refuses. The test compiles the real worker's
advertised operator verbs through the actual projection.

## Browser smoke through the approval panel

Driver: a disposable Playwright script (not committed) starting
`--mode web --program operator --operator-roots $AUTOTQFT_WORK/dsh-runs` with
the keyless `mock-operator.patch.yml` route inside tmux, opening the printed
URL, sending one request, clicking **Allow once** when asked, then observing
the dispatched session and run root.

| observation | value |
| --- | --- |
| preset and workspace labels visible | `autoTQFT operator`, `autoTQFT operator scratch` |
| inventory of the real `dsh-runs` directory | 18 `dsh_run` rows (13 finite-symmetry, 2 free-exploration, 2 stacking, 1 extension), 6 `unreadable` (allocations, e2e-reports, batch and identity-rank16 roots, logs) |
| approval panel reason | `autoTQFT dispatch starts a role session in tmux with real model and compute spend` |
| approvals clicked | 1 |
| dispatch record | `operator/dispatches/0001.json`; argv `--mode run --program finite-symmetry --slots 1 --run-root … --route autotqft-mock --model mock --effort '' --dsh-patch …` plus the fixed category task sentence |
| dispatched tmux session | `autotqft-finite-symmetry-20260916-103057-0001`, alive after dispatch and at the end (kept for inspection by design; closed by hand afterwards) |
| dispatched run root | `operator/runs/0001-finite-symmetry/`: `launch.json` and `autotqft-dsh-run.json` present, terminal `completed`, 1 candidate, 1 validation request |
| dispatched validation | `verifier_positive_identity_terminal` at stage `retention`, retained root `validations/0001`, identity `SP2-sha256-5ded8201…` (the known V4 code 0010 class), 0.38 s |

Evidence root (machine-local, outside the checkout): the operator run root
`dsh-runs/operator-smoke-20260916-183048/` and the report directory
`dsh-runs/e2e-reports/operator-smoke-20260916-183048/` (`outcome.json`, eight
screenshots: landing, typed, sent, approval-panel, approval-requested,
approved, dispatched, final).

Earlier attempts of the same smoke exposed and fixed three defects in this
unit: two verb parameters declared `enum` without `type`; the tmux script
sourced `env.local` outside the checkout root (relative interpreter path); the
dispatched role received the launcher's default effort instead of the launch's
own empty value. A further attempt reached the manifest but its validation was
`unresolved` for the environmental reason below. Those roots were removed;
only the final root above is retained.

## Environmental findings, not defects of this unit

- The `.autotqft/venv` interpreter named by `env.local` lacked two declared
  requirements: `python-flint==0.9.0` (`requirements.txt`) and
  `psutil==7.2.2` (`requirements-numerical.txt`). Without `python-flint` the
  exact runtime observation raises `PackageNotFoundError` before the verifier
  starts, so every category validation ended `unresolved` with the bare
  reason `StopIteration`, including the pre-existing composition smoke "keeps
  independently reopenable full category proof" and an earlier dispatched
  smoke run. Without `psutil` three numerical composition smokes failed.
  Both packages were installed into the venv during this unit; afterwards a
  direct validation probe returns `verifier_positive_identity_terminal` in
  0.37 s and both exact-evidence G1 suites pass. (`JULIA_SYSIMAGE` is empty in
  `env.local`, which is the documented plain-Julia fallback, not a defect; an
  earlier draft of this report misattributed the failure to it.)
- The ordinary prepush script stops at its privacy scan on the untracked
  `paper/` tree (a corresponding-author email line, as `paper/README.md`
  records); the G1 prototype suites were therefore run individually. Before
  the install, 21 of the 23 suites in that loop passed and
  `autotqft/evidence/finite_symmetry_test.py` and
  `autotqft/identity/spine_canonical_layout_test.py` failed on the missing
  `python-flint`; both pass after it. After the install the full vitest run
  has 57 of 59 tests passing with one skipped; the one failure is the
  pre-existing numerical composition smoke "disposes the numerical agent ...
  (partial: true)", whose partial-frame job reports "The selected numerical
  runtime lacks its optional solver dependency" (the optional matrix-free
  solver from `requirements-primme.txt` is not installed in the venv). That
  path is untouched by this unit and was not installed here.

## The acceptance episode

One real-route episode (`relay-openai`, `gpt-6-astra`, effort `max`) was
driven through this surface from the inventory to the proposer's feedback
response on the same day; it is recorded in the
[episode report](dsh-operator-episode-2026-09-16.md). Its approvals were
scripted driver clicks, not a human's, so it qualifies the mechanism and not
the human decision step the plan named. It exposed four real-model interface
defects (operator `prepare` inputs, lattice `propose` predecessor, comparison
`assess` refusals, lattice `respond` stop kind) that were fixed in this unit
and are listed there.
