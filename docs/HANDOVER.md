# Maintainer handover

[autoTQFT](../README.md) · [Contents](README.md) · [Development](DEVELOPMENT.md)

[Tasks](#current-code-map) · [Handover](#continuing-a-study) · [Long calculations](#long-calculations) · [Review](#first-review-checklist)

<a id="the-scientific-center"></a>

A study can start with [fusion rules, a target theory or a Hamiltonian](SYSTEM_OVERVIEW.md#logical-flow).
Identify the question, the inputs and the smallest calculation that could
change the answer. Check [current results](../STATUS.md) and
[development priorities](ROADMAP.md#development-priorities) before choosing work.

## Current code map

| Task and starting point | What to check |
| :--- | :--- |
| **Construct or verify a category**<br>[Theory package](../prototype/README.md) and [Julia kernels](../prototype/jl/README.md) | [Complete presentation example](guides/categories.md#verify-a-complete-presentation) and an input that should fail |
| **Interpret a verified braiding**<br>[Qualification](design/categorical-refinement-profiles.md#category-level-topological-qualification) | [Classification controls](reports/theory-bulk-classification-2026-12-27.md), including unresolved and nonunitary inputs |
| **Propose a lattice model**<br>[Lattice proposer](design/lattice-proposer.md) and [authoring template](design/lattice-model-authoring-template.md) | [Physical constraints](design/lattice-physical-conditions.md) and [rendered examples](../harness/contracts/examples/lattice-v2/) |
| **Study a Hamiltonian**<br>[Numerical operations](../prototype/autotqft/numerical/README.md) | [Finite-system evidence](design/first-round-numerical-protocol.md) and the selected observable's accuracy requirements |
| **Compare or continue a study**<br>[Numerical study and comparison](guides/numerical-research/proposals.md) or [a frozen assessment](guides/comparison.md#frozen-target-comparison-and-proposer-feedback) | [Evidence and conclusions](design/realization-protocol.md#6-evidence-and-conclusions) and the original measurement |
| **Change how an agent runs**<br>[DSH integration](../integrations/dsh/README.md) and [execution](../prototype/autotqft/execution/README.md) | The actual role's input, visible files, outputs, stop conditions and recovery path |

Find the [source files and tests](development/specifications.md) for the
affected work. The [architecture](ARCHITECTURE.md) explains how the packages
fit together. The [installation guide](INSTALL_AND_OPERATE.md) includes
[small examples](INSTALL_AND_OPERATE.md#first-calculations).

## Work order

1. Reproduce the relevant behavior on a small, fixed input. Record the
   revision, runtime, parameters and the conditions under which it occurs.
2. Change the owner of that behavior. Exercise direct calls and each
   affected consumer, including interrupted, unsupported or incomplete cases.
3. Check what the research role actually sees. Keep target predictions out
   of independent numerical work. Allow the comparison role to use relevant
   independent theory when automatic interpretation is unavailable.
4. Record the scope and a replay or falsification check. Put lasting
   decisions and one-off results in their [respective documents](DOCUMENTATION.md).

<a id="cross-session-receiving"></a>

## Continuing a study

For an existing run, identify whether the task is to **read a result**,
**recover an interrupted computation** or **start a new study**.

- For an existing result, follow the original revision, proof or numerical
  files, inputs and conventions. The [report index](reports/README.md)
  locates the corresponding scientific record.
- For recovery, check the exact source, input and runtime bindings before
  reusing a checkpoint. Follow the instructions for
  [resuming a session](guides/numerical-research/resuming.md) or
  [recovering a previously submitted Study](guides/comparison.md#persistent-numerical-execution).
- For a new numerical study, use [ordinary physical files](guides/numerical-research.md#ordinary-file-numerical-research)
  or call the numerical package directly. Reassess the geometry, sector
  coverage and precision required by the scientific question.

A useful handover identifies the remaining question, the last verified
result, what can be reused, and the next discriminating test. Keep machine
configuration, private conversations and credentials outside shared records.

<details>
<summary><strong>Scientific conclusions and implementation checks</strong></summary>

## Claims to keep separate

- A proposal becomes a verified presentation once the complete data pass
  the appropriate checks. Identity, novelty and coverage of a family each
  require additional evidence. A pairwise comparison applies to that pair.
- Keep controls and reproductions separate from discovery results. For an
  external mismatch, identify the original claim and check the source
  independently before attributing an error to it.
- Report unsupported inputs, unresolved questions, interruptions, exhausted
  resources and implementation failures separately. A mathematical disproof
  requires evidence for the specific claim.
- Preserve completed databases and released artifacts as historical evidence.
  Record progress, resource use and restart information separately from the
  scientific findings.

## How to work here

Specify the inputs, the cases covered, the expected result and a focused test.
Trace any defect through the code that uses the result. Check related cases
before retiring an earlier implementation. See the
[reconstruction criteria](../PROJECT_CONTINUITY.md#p1-r-supports-scientific-research).

Use one public implementation for each step. Keep calls between packages on
their public interfaces and reuse existing formats for the same data.
Keep recovery specific to the work that can be validated independently.
A change of implementation language needs an exact comparison and a measured
benefit. Reviewers should be able to follow a candidate from construction
through verification, identity checks and the saved evidence.

</details>

<a id="long-work"></a>

## Long calculations

Known-long tests and real runs execute from frozen safe copies with fresh
external output roots, normally in named `tmux` sessions. Keep the primary
`main` worktree available for development.

Before the first known-long use of a new or materially changed progress path,
qualify it on a small representative input and fake failure. Reuse that
qualification when the path is unchanged. Instrument the expensive phase
itself. For finite work report completed units and the total count. For
symbolic work of unknown duration report the stage and internal state.

Resume is local to a whole independently validated unit under identical input,
code, runtime, and rule bindings. Partial solver state is not reusable. A
watcher is read-only and one watcher observes one worker.

See [Install and operate](INSTALL_AND_OPERATE.md) for the executable rules.

## Validation

Follow the [development checks](guides/testing.md#ordinary-development)
and add focused tests for the affected proposition. Use the
[development guidelines](../CONTRIBUTING.md) for review and publication.
A passing development gate covers the checks it ran. Scientific claims
require their own evidence.

## First review checklist

1. Read the relevant entries in the [documentation map](README.md) and
   [decision index](decisions/README.md).
2. Confirm the active worker/watcher inventory before changing or cleaning any
   safe copy.
3. Select focused checks and use the existing [development suite](guides/testing.md#development-gate-and-domain-checks)
   for its documented scope.
4. Inspect the diff and preserve unrelated changes.
5. Check that the change addresses a complete scientific or software task,
   including the callers that use the result and the relevant failure cases.
6. Keep one-off results in [dated reports](reports/README.md). Update the
   [current documentation](development/project.md#where-to-record-a-change)
   when a capability, interface or limitation changes.
