# Numerical research delegation: handoff to full-chain development

## Ownership and delivery state

The user assigns further study of numerical-agent delegation to the full-chain
development session. Numerical methods supplies this implementation audit and
test evidence, and continues its existing numerical capability work. This is
a research/design handoff, not a new scheduler, implementation delivery,
independent receiving result or completed autonomy qualification.

Sender source: `40b45fc93dfebaaf451010e1a8365bde3ecd4752`, branch
`research/numerical-modular-comparison-20260923`. Inspected receiving source:
`f41e2a2126fb8e518f64b2698df8a57840b31623`, branch
`receive/numerical-modular-20260923`. These are local checkout identities;
remote publication was not checked. The receiver's existing uncommitted work
was not edited. Its prior receiving report,
`docs/reports/numerical-modular-fullchain-receiving-2026-09-23.md`, is present in
that receiving source, not in the sender's older documentation.

At the recorded handoff, this report and the new test-selection clarification
were uncommitted sender documentation. The related owned changes are the
[numerical test-selection section](../design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance),
its links in `docs/INSTALL_AND_OPERATE.md` and `docs/ROADMAP.md`, and the
[qualification correction report](numerical-autonomy-qualification-correction-2026-09-23.md).
Review those sections independently of the receiver's current edits. Earlier
privacy redactions in other reports and the sender's task ledger are outside
this handoff; do not import the entire dirty tree or copy its ledger wholesale.

## Confirmed implementation

The sender and receiver have identical bytes for these eight relevant files:

- `.agents/skills/program-numerical-study/SKILL.md`
- `integrations/dsh/profiles/autotqft-numerical.cordis.patch.yml`
- `integrations/dsh/packages/bundle/src/launch.ts`
- `integrations/dsh/packages/bundle/src/run-surface.ts`
- `prototype/autotqft/realization/numerical_program.py`
- `prototype/autotqft/realization/study_handoff.py`
- `prototype/autotqft/realization/research_loop.py`
- `prototype/autotqft/realization/operator_program.py`

The shared numerical skill owns the general scientific objective. Both the
profile and launcher refer to it. `research_loop.make_launcher` starts the same
`numerical-study` program through `--numerical-task`; it does not prescribe
sizes, bond schedules, candidate counts or a measurement sequence. Scientific
roles record decisions and the driver routes them. The separate operations
helper is not a central scientific decision maker.

`prepare_initial_task` prepares the physical model, numerical resource inputs,
optional explicit research packet and eligible prior numerical history.
`prepare_followup_task` follows the recorded decision and preserves same-model
history and available states. Changed models start fresh. The numerical role
chooses individual calculations and uses C for their execution; C does not
choose the research strategy. Frozen numerical evidence then reaches the
separate target comparison and lattice proposer feedback consumers.

The default numerical role receives no supplied target answers. Category,
comparison and lattice proposer context are not automatically copied into it.
An explicitly supplied `research.json` can carry a question and selected
resources with recorded target exposure. Its declaration is not a semantic
audit of its contents. `run_loop(numerical_research=...)` supplies that packet
to the first numerical task of that invocation; later same-model studies retain
it as history, without automatically making it a new current question.
Consequently, a `continue` decision alone does not transmit all of the upstream
reasoning or create a newly formulated, target-free research question.

No missing interface was found that requires another general-task launcher or
delegation framework. Transport readiness does not establish scientific
delegation quality.

## Validation and its limits

Ten existing focused tests passed on the receiving checkout in 1.385 seconds.
They exercise actual small dense ED and public worker/handoff consumers with
controlled role decisions and mocked launch/category joins where declared by
the tests. They are integration controls, not a new live-LLM or complete
autonomous E2E run.

Nine are in `autotqft.realization.study_handoff_test.EpisodeHandoffTest`:

```text
test_actual_followup_uses_complete_blind_history_without_target_feedback
test_general_research_survives_restricted_continuation_without_target_import
test_default_numerical_inputs_do_not_depend_on_undisclosed_target
test_loop_carries_selected_packet_once_and_preserves_its_history
test_initial_candidate_enters_the_same_loop_without_a_prior_episode
test_fresh_research_receives_only_matching_original_numerical_history
test_initial_cli_prepares_distinct_connections_without_inherited_context
test_initial_cli_receives_explicit_numerical_history
test_driver_consumes_only_an_exact_completed_followup_without_recomputation
```

The tenth is
`autotqft.realization.operator_program_test.SessionTest.test_category_search_and_numerical_transitions_use_fixed_text_and_catalogued_policy`.
Run selected names through the qualified local Python environment and ordinary
`unittest`; no provider authentication is needed. Disposable test outputs were
cleaned by the test fixtures. Existing whole-suite and runtime checks retain
their original receiving-report scope.

## Questions for full-chain study, in order

1. **Define the actual scientific delegation.** Inspect real initial and
   continuing tasks: do they preserve the physical conditions needed to define
   the question, such as filling and boundary constraints? Are an initial
   general investigation, continuation of an unresolved investigation, and a
   deliberately selected follow-up distinguishable to the numerical role?
   Determine whether existing model/research/history inputs suffice before
   proposing a contract change.
2. **Check continuation meaning and exposure.** Can the role identify what new
   uncertainty motivates another study and reuse prior results, without blindly
   repeating its earlier work? A target-aware upstream explanation must not be
   relabelled target-free merely because expected numbers were removed. Review
   whether the current caller should explicitly supply a selected question,
   leave the general study to the numerical role, or deliberately declare
   hypothesis assistance. Do not introduce an automatic prompt rewriter or
   mandatory disclosure stage without a demonstrated need.
3. **Qualify actual consequential use.** Select representative reviewed Hu/Xiao
   or independently grounded physical inputs. Through ordinary entry points,
   observe an upstream task, numerical decisions and retained results, separate
   comparison, and the lattice proposer's justified next decision. Evaluate
   useful accurate evidence, missed feasible work, premature stopping,
   unnecessary continuation and changed physical hypotheses. A favorable phase
   verdict, every observable, or the largest literature size is not required.
4. **Fix only demonstrated gaps and assess transfer.** Reproduce a defect with
   focused public-API/native controls, repair it at its existing owner, and test
   affected autonomous behavior through the general task. Reuse unaffected
   completed evidence. A guided repair or replay does not by itself qualify
   transfer to a fresh problem.

A narrower question independently chosen by an upstream scientific agent from
actual evidence is a valid part of autonomous full-chain research. It must not
be equated with a developer prescribing a benchmark's expected research route.
The receiving numerical episode qualifies its supplied question; the whole
chain must additionally justify why that question was chosen. Preserve both
levels when assessing autonomy and keep expected benchmark answers evaluator-side.

Use the existing test-selection policy: local mathematical changes get focused
correctness checks; cross-owner transport gets actual integration checks;
consequential research-behavior changes need general-task E2E evidence. Start
complete studies when the route becomes usable and review evidence applicability
at release. No per-commit or all-model/all-size campaign is implied.

## Remaining responsibilities and retained dependencies

Full-chain owns task framing, allowed exposure, research-loop transitions and
comparison/feedback consumption. Numerical methods owns solver/state/observable
correctness, convergence and the numerical agent's research capability. Return
a concrete numerical defect to that owner with its original input, result and
scientific consequence. Do not replace numerical kernels or dictate their
per-model schedules merely to make the orchestration test pass.

The general-task experiment at `WORK/numerical-autonomy-general-1pmiyw4m` is
still active at handoff. It consumes immutable source `7ed8ac26` and the existing
qualified runtime. Preserve that source, original numerical states, job outputs,
failures and context; do not inject a new instruction or modify its artifacts.
Its eventual downstream receiving can reuse completed evidence. Such receiving
alone is not a new cold full-chain autonomy test.

No additional scientific job, source checkout, environment copy or transfer
archive was created for this handoff. The report and existing source are directly
readable in the shared workspace. Receiver acceptance remains pending: record
the selected next study, any actual implementation gap, and the accepted scope
in the receiver's existing task/status records. No remote push or merge is part
of this delivery.
