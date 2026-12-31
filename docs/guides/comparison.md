# Comparison and follow-up calculations

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

For a new study, follow [Numerical assessment and comparison](numerical-research/proposals.md). The commands below cover retained checkpoints and comparisons prepared from frozen study records. Use the matching inputs and software for recovery.

<details>
<summary><strong>Reopen a numerical session or an earlier allocation</strong></summary>

## Independent numerical session

Use [ordinary-file research](numerical-research.md#ordinary-file-numerical-research) for a new
agent investigation. For direct calculations use [the numerical package](../../prototype/autotqft/numerical/README.md)
in a regular script. To collect jobs submitted under the old protocol, use
[the recovery command](#persistent-numerical-execution) with the original
checkpoint. Neither a new calculation nor the recovery procedure requires
a target category.
The old `numerical_program` preparation CLI and initial and follow-up Study
writers are retired.

## Optional finite MPS method

Use the independent numerical package's native MPS operations and method notes.
Existing original MPS archives remain evidence at their recorded conventions;
recovery does not recalculate or improve them.

## Bounded low-energy numerical producer

New ED work uses the independent Hamiltonian/vector operations. The old
`numerical_program execute` and `execute-measurement` commands remain solely to
finish already bound C stages. They execute the submitted immutable request,
without starting an agent or choosing research. Original-format regression
fixtures are qualification code, not an alternate production entry.

## Preview a numerical allocation

For new work, query the selected physical operation's requirements and use the
[execution package](../../prototype/autotqft/execution/README.md) for command
occupation. Original Study connection receipts retain their explicit limits;
recovery must not reinterpret estimates as deadlines or scientific decisions.

## Persistent numerical execution

Recover an explicitly selected original checkpoint with its original task and,
when uncollected jobs remain, its original execution receipt:

```sh
AUTOTQFT_NUMERICAL_EXECUTION="$AUTOTQFT_ORIGINAL_EXECUTION_RECEIPT" \
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_ORIGINAL_NUMERICAL_TASK" \
  --numerical-context "$AUTOTQFT_ORIGINAL_NUMERICAL_RUN" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-recovery-01" \
  --route "${AUTOTQFT_DSH_ROUTE:?Set the original route}" --keep-home
```

Without the original context, launcher and Worker refuse before creating a
new Study. The scoped recovery role can read original evidence, inspect/review
jobs, retry their admission by job identity, collect terminal results, analyze
or pause. It cannot create new experiments, solve, measure or request new C jobs.
Completed archived collections remain independent of retired producers; pending
jobs retain their original executor. Do not remove either kind of original
scientific evidence during this handover. Recovery neither supplies a scheduler
nor automatically converts historical files into a successor wrapper.

For intentional new measurements of retained states, select the original files
and their physical conventions for ordinary numerical research. Missing arrays
or unknown scope remain explicit; no solver is rerun just to reopen evidence.

</details>

## Frozen target comparison and proposer feedback

Prepare a fresh comparison task only after numerical `analysis.json` freezes.
The inputs below identify the original lattice run/revision, retained category
and complete numerical run. The preparer reopens their bindings, checks the
physical model and all attempted instances, and preserves failures. It does
not execute ED or rerun category algebra. Optional repeated `--review FILE`
arguments add selected UTF-8 review records without promoting their claims.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff compare \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision "${REVISION_ID:?Set the frozen revision ID}" \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --output "$AUTOTQFT_WORK/comparison-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program target-comparison \
  --comparison-task "$AUTOTQFT_WORK/comparison-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --route openai-codex --model "${MODEL_ID:?Set MODEL_ID}" --effort "${EFFORT:?Set a supported effort}" --keep-home
```

The `autotqft-comparison` session can inspect the catalogue, read resources,
[compare supported quantities](interpretation.md#comparing-frozen-observations)
and write one assessment. Its inputs are fixed. The launcher accepts no
additional prompt or category controls. The comparison agent can examine
the target and frozen numerical text. Binary arrays remain with the original
calculation.

Check `comparison/assessment.json`, the Worker ledger and the host manifest
to confirm that the assessment was recorded. The conclusion applies to the
available observations and the alternatives examined.

After assessment, prepare a distinct continuation for the proposer:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff feedback \
  --comparison-run "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --output "$AUTOTQFT_WORK/lattice-feedback-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/lattice-feedback-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-feedback-01" \
  --route openai-codex --model "${MODEL_ID:?Set MODEL_ID}" --effort "${EFFORT:?Set a supported effort}" --keep-home \
  'Read the prepared continuation and record a reasoned response to previous using both frozen analyses.'
```

`previous` identifies the original retained candidate, not a new submission in
this session. The lattice proposer receives the complete original numerical analysis and
separate comparison; `decide` requires both references. It may retain the model
with no new revision, or submit a justified successor. This does not overwrite
earlier decisions, observations or comparisons and does not start a new numerical
study. Follow-up microscopic proposals go through the physical input boundary
again. Focused tests are `autotqft.realization.study_handoff_test` and the DSH
composition suite. See the [handoff design](../design/lattice-proposer.md#frozen-comparison-and-proposer-continuation)
for authority and access limits.

<details>
<summary><strong>Inspect an earlier study and plan a follow-up</strong></summary>

## Research-episode inspection and numerical continuation

The retained episode consumer does not create numerical work:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop inspect \
  --step "$AUTOTQFT_ORIGINAL_STEP"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.research_loop continue-step \
  --step "$AUTOTQFT_ORIGINAL_STEP" \
  --numerical-run "$AUTOTQFT_COMPLETED_NUMERICAL_RUN" \
  --output "$AUTOTQFT_WORK/retained-feedback-01"
```

`continue-step` requires a whole frozen numerical result matching the original
prepared inputs. It reuses completed comparison/feedback or launches only their
missing roles. An unfinished computation stays with its original recovery
entry; this command cannot resubmit it. Source bytes and job identities remain
unchanged. Further science uses the ordinary-file research host and a selected
physical question. The old `run_loop`/`run_cohort` fresh-study drivers are not
public entries; their producing semantics remain only in original-evidence
regression fixtures. Historical reports can still use `research_report` to
read completed records without rebuilding their producing invocation.

`research_loop preflight` checks the current lattice/check/comparison roles and
local capability, not credentials, credits, numerical qualification or network
access. Optional capabilities are required only when the selected task needs
them. For numerical work use the numerical package and ordinary-file host's
actual environment and execution observations.

</details>
