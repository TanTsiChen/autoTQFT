# Review a proposal

[Proposing lattice models](../model-search.md) · [Documentation](../../README.md)

## Independent proposal-check feedback

For a claim that needs check development, prepare a separate check-producing
task. Select the subject and references explicitly; do not include prior
independent answers or unrelated proposer/numerical context:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.proposal_check_program \
  --principle "$CONSTRUCTION_PRINCIPLE" --brief "$CHECK_BRIEF" \
  --reference method.txt="$PROPOSED_METHOD" --output "$CHECK_TASK"
node integrations/dsh/packages/bundle/lib/launch.js \
  --program proposal-check --check-task "$CHECK_TASK" --run-root "$CHECK_RUN" \
  --route openai-codex --model <model-id> --effort <supported-effort>
```

For a lattice proposal, replace `--principle` with both `--model` and `--source`.
The existing host selects a fresh check profile, scratch workspace and resource
catalogue. The role receives no category slots, arbitrary-file or numerical
execution tools. It writes confined calculations under `checks/calculations/`
and one `checks/report.json`; the worker ledger and run manifest bind that
report separately from proposals and numerical studies. An absent report is
incomplete check production even if the host turn completes. Qualification of
the generated mathematics remains required before using its report as
independent scientific feedback. Keep source and negative controls alongside
that qualification; no tool is installed by report creation.

Produce independent checks outside the proposer, with explicit claims, finite
scope and nonresults. For the previously reviewed honeycomb source only, the
existing checker accepts a revised mechanical model:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.honeycomb_proposal_check \
  --review-candidate \
  --model "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/model.json" \
  --source "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/source.md" \
  --output "$AUTOTQFT_WORK/proposal-check-01.json"
```

This fixed-source check uses twelve finite shape/boundary instances at its
reviewed coupling point. A different formula returns `unsupported`; it needs
its own independent review. A successful result supplies finite source-action,
Hermiticity and selected local mechanism evidence, not a full effective model
or phase identification. It performs no eigensolve.

Join the supplied report to its actual proposal and publicly reopened category:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff check-feedback \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --check "$AUTOTQFT_WORK/proposal-check-01.json" \
  --output "$AUTOTQFT_WORK/proposal-check-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/proposal-check-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/proposal-check-feedback-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> \
  'Read previous and every required independent check; record a reasoned decision and a justified revision if needed. Preserve all limits and nonresults.'
```

Repeat `--check` for multiple current reports. Preparation checks their structure
and exact subject; the operator is responsible for selecting qualified producers
and sufficient scope. The proposer cites every required report in its response
to `previous`. It may use the described `source_resource` with
`predecessor = previous` when keeping the formula unchanged. A revision needs
a new independent check and a new feedback task; old reports remain history.
These checks remain separate from numerical comparison and DB admission. See
the [check-feedback design](../../design/lattice-proposer.md#independent-proposal-checks-and-revision).
Focused controls add `autotqft.realization.proposal_check_feedback_test` to the
[Python tests](../testing.md#environment-and-focused-checks). The DSH composition suite exercises a four-state sign-error
repair and independent recheck with a scripted model.

## Construction research catalogue

Import the entire recorded principle set from one explicitly supplied research
run, including its indexed input histories and unsuccessful research notes:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.construction_research \
  --base-task "$AUTOTQFT_WORK/lattice-task" \
  --research-run "$AUTOTQFT_WORK/research-run" \
  --all-principles --output "$AUTOTQFT_WORK/research-catalogue-task"
```

Use the resulting task as `--base-task` to append another supplied run. Exact
duplicate versions merge with all required checks; no outcome is preferred.
Repeat `--check` to attach independently supplied reports to their exact
principle subjects. These reports still need separate scientific qualification.
`--principle research/NNNN/record.json` instead selects the original narrower
prefix mode. No filesystem search, generated-code installation or inference of
unprovided histories occurs. The proposer uses `recall` to choose experience;
ordinary notes remain references rather than invented principle records.

---

[Proposing lattice models](../model-search.md)
