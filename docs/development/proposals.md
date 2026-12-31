# Proposing and evaluating models

[autoTQFT](../../README.md) · [Development](../DEVELOPMENT.md) · [Technical specifications](specifications.md#lattice-research)

A researcher can specify the target independently or derive it from a
[verified category](../design/category-proposal-input.md). The current
[proposal workflow](../guides/model-search.md#preparing-and-launching-a-proposal)
requires a retained category root. An existing Hamiltonian can go directly
to a [numerical study](numerics.md) without one.

## From a target to a Hamiltonian

The [model proposer](../design/lattice-proposer.md) selects microscopic
degrees of freedom and interactions. It can use
[symbolic calculations](../design/symbolic-study.md) to investigate a
construction. Check a new proposal against the [worked definitions](lattice.md)
before interpreting its spectrum.

[Start a proposer session](../guides/model-search.md#lattice-proposer-session) · [Category input and interpretation](../design/category-proposal-input.md#first-release-interpretation-boundary)

## From a calculation to the next proposal

The [research host](../guides/numerical-research/proposals.md) connects a
proposal to independent numerical work and comparison with theory.
Check the inputs available to each role when changing this workflow.

| Role | Check |
| --- | --- |
| Numerical agent | The Hamiltonian and physical constraints are sufficient to define the study. Target predictions stay outside this role. |
| Comparison agent | The agent can inspect the target and the original numerical assessment, including its uncertainties. |
| Model proposer | The feedback can motivate a revised interaction, a further calculation or a decision to end the investigation. |

The [realization protocol](../design/realization-protocol.md#agent-roles-and-information-boundaries)
defines these responsibilities. For an earlier study with frozen inputs,
see [comparison and feedback](../guides/comparison.md#frozen-target-comparison-and-proposer-feedback).

[Earlier proposal studies](archive.md#model-proposals-and-comparison) · [Symbolic research history](archive.md#symbolic-calculations)
