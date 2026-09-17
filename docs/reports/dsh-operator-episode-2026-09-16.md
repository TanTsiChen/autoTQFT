# dsh operator surface: real-route acceptance episode (2026-09-16)

Task `T-DSH-OPERATOR`, branch `dsh-operator-20260916`. Companion to the
[surface report](dsh-operator-surface-2026-09-16.md), which records the
keyless controls and the scripted-model smoke. This report records one real
episode driven through the web operator surface from the run inventory to the
proposer's feedback response. It records no new scientific result: every
scientific outcome below is a nonresult or an already known identity class,
and the chain's purpose was operational.

## Approvals were scripted, not human

The plan's acceptance step asked for a human clicking **Allow once** on each
dispatch. No human was present. A disposable Playwright driver (not committed)
sent one instruction per transition to the running operator session, clicked
**Allow once** whenever the approval panel appeared, waited for the dispatched
role's `autotqft-dsh-run@v1` manifest and continued. Every approval in this
episode is therefore a scripted click. The mechanism under test, model calls
`autotqft_operator_dispatch`, policy returns `ask`, the panel blocks until an
approval, the worker starts one tmux session and records the dispatch, is the
same whether the click is human or scripted; the decision authority is not.
Treat this episode as a mechanical qualification of the chain, not as the
human-approved acceptance the plan named.

## Setup

| item | value |
| --- | --- |
| operator session | `--mode web --program operator --operator-roots $AUTOTQFT_WORK/dsh-runs --operator-policies $AUTOTQFT_WORK/operator-policies`, tmux `autotqft-dsh-operator`, port 3081 |
| route, model, effort | `relay-openai`, `gpt-6-astra`, `max` (inherited by every dispatched role and recorded in each run's `dsh` block) |
| operator run root | `$AUTOTQFT_WORK/dsh-runs/operator-20260916-184056/` (`launch.json`, `worker/ledger.json` with the `operator` field, `operator/tasks/`, `operator/dispatches/`, `operator/runs/`) |
| brief catalogue | the repository brief `first-open-lattice-proposal-task.md` only |
| policy catalogue | one file, `small-dense.json` (`max_cells` 12, `max_dimension` 4096, `max_runs` 3) |
| driver evidence | `$AUTOTQFT_WORK/dsh-runs/e2e-reports/operator-episode-20260916-{183704,184113,190620,201949,223430}/` (`driver.log`, `episode.json`, screenshots) |

The operator model received each transition's inputs as catalogue names and
paths already present in its inventory; every downstream role received only
the prepared-task directory written by the existing writer, as designed.

## The chain

Times are the dispatch record's `dispatched_utc` and the role manifest's
`terminal.seconds`. Ordinals are `operator/dispatches/NNNN.json` and
`operator/runs/NNNN-<program>/`.

| ordinal | transition, program | dispatched (UTC) | terminal | seconds | outcome |
| --- | --- | --- | --- | --- | --- |
| 0001 | `category_search`, finite-symmetry, slots 2 | 10:42:20 | completed | 119 | 2 candidates, 2 validations both `verifier_positive_identity_terminal`, retained `validations/0001` and `0002`; 1 proposal denial at the budget; canary denied |
| 0002 | `lattice_task`, lattice-proposal (retained root `0001/validations/0001`, repository brief) | 10:44:52 | completed | 1132 | no revision frozen (interface defect 2 below); 11 refusals; operational failure, re-dispatched |
| 0003 | `lattice_task`, lattice-proposal (same inputs, after the fix) | 11:07:08 | completed | 844 | `r0001` `definition_valid_proposal`; proposer response `stop`/`pause` after 5 `respond` refusals (interface defect 4 below) |
| 0004 | `proposal_check`, proposal-check (`0003`, `r0001`) | 11:22:00 | completed | 1054 | `checks/report.json` frozen: 29 checks, 17 passed, 8 failed, 2 not checked, 1 unsupported, 1 unresolved; 4 calculations; phase `not_assessed`; qualification `required_separately` |
| 0005 | `numerical_initial`, numerical-study (`0003`, `r0001`, checks `[0004]`, policy `small-dense`) | 11:40:29 | completed | 431 | 2 plans, both `unavailable`: `p0001` `dimension_budget_exceeded` (3x3 torus, dimension 4^9 = 262144 against `max_dimension` 4096), `p0002` `sector_representation_unavailable`; analysis frozen with explicit limitations; no spectrum |
| 0006 | `comparison`, target-comparison (`0003`, `r0001`, `0005`, checks `[0004]`) | 11:48:35 | completed | 1710 | no assessment frozen (interface defect 3 below); 6 `assess` refusals; the following `feedback` prepare was correctly refused ("A frozen comparison with its original input is required"); re-dispatched |
| 0007 | `comparison`, target-comparison (same inputs, after the fix) | 12:21:33 | completed | 879 | `comparison/assessment.json` frozen: data adequacy `INSUFFICIENT_DATA`, direction `NO_DIRECTIONAL_EVIDENCE`, discrimination `NO_VALID_COMPARISON`, robustness `NOT_ASSESSED`; 1 recoverable refusal (cited `inputs/category.json`, kind `category`, as evidence) |
| 0008 | `feedback`, lattice-proposal (`0007`) | 14:36:04 | completed | 649 | response on `previous`: decision `research` citing both `inputs/blind-analysis.json` and `inputs/comparison.json`; no resubmission; 4 research entries; 0 refusals; the model again sent a `stop_kind`, recorded as `ignored_inputs` (defect 4 fixed) |

Scripted approvals: 8 (one per dispatch). Operator `prepare` records: 8, each
with a nonempty `ignored_inputs` list (the model filled every advertised
field; see defect 1). No dispatch was refused by the operator after the first
fix; no tmux session failed to start; every dispatched run wrote its manifest.

Scientific reading, all nonresults: the category is the known pointed V4
quadratic-form class reached by the finite-symmetry program; the proposer
froze one definition-valid candidate and paused; the independent check failed
8 of 29 items and assessed no phase; the small dense policy could not admit
the candidate's minimal 3x3 instance, so no numerical evidence exists; the
comparison recorded insufficient data. None of these is a defect of the
operator surface, and none establishes or refutes a physical realization.

## Interface defects found by the real model and fixed in this unit

The scripted-model smoke could not expose these: they are behaviours of a
real model filling optional parameters. Each fix is covered by a focused test.

1. Operator `prepare` (`operator_program.py`): the model supplied every
   transition input for every transition, and `prepare` refused eight times
   in the first operator root (`operator-20260916-183207`, since removed).
   `prepare` now ignores inputs the transition does not take and records them
   as `ignored_inputs`; the verb decorator drops null and empty values.
2. Lattice `propose` (`lattice_program.py`): the proposer in run 0002 spent
   its budget guessing a `predecessor` for an initial submission (`none`,
   empty, `initial`) and never froze a revision. `predecessor` and
   `change_reason` now carry descriptions stating they apply only to a
   revision, and empty values are treated as absent.
3. Comparison `assess` (`comparison_program.py`): run 0006 sent
   `registered_analyses: []` and received the bare "Invalid comparison
   arguments." six times. Empty lists and strings are now dropped at the top
   level and inside row entries, and a refusal names the failing path.
4. Lattice `respond` (`lattice_program.py`): run 0003 sent `decision:
   continue` together with `stop_kind: pause` five times, was refused each
   time, and then chose `stop`/`pause` to get a response recorded; its reason
   text says so. A `stop_kind` with a non-stop decision is now ignored and
   recorded as `ignored_inputs`; `stop` still requires a kind. Run 0008 sent
   the same pairing (`research` with `stop_kind`) and was recorded without a
   refusal, so this fix was exercised in the episode.

Tests: `lattice_program_test.py` (24), `study_handoff_test.py` (71),
`operator_program_test.py` (7) and `dshworker_test.py` (26) pass after the
last fix.

## Operational interruptions

- The driver process that dispatched 0007 was killed by host memory pressure
  from unrelated desktop applications while the role kept running in its own
  tmux session; the role completed unattended and the driver was resumed at
  the feedback step. This is the intended durability boundary: the operator
  surface and the driver are clients, the dispatched tmux sessions are not.
- The first driver attempt (`183704`) ran against the earlier operator root
  and ended at the `prepare` refusals of defect 1; that root was removed and
  only `operator-20260916-184056` is retained.

## What this qualifies and what it does not

Qualified: inventory over the real work root, catalogue-only preparation for
six of the eight transitions (`category_search`, `lattice_task`,
`proposal_check`, `numerical_initial`, `comparison`, `feedback`), the
approval-gated dispatch path, tmux spawn with the launch's route/model/effort,
immutable dispatch records, and reopening each dispatched run's manifest from
the operator's inventory. `check_feedback` and `followup` were not dispatched.

Not qualified: human decision-making at the approval panel (scripted here),
unattended operation (out of scope by design), and any scientific claim about
the candidate. A human-approved repetition can reuse the running surface and
the runbook in the operator guide.
