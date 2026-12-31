# DeepSeek Harness

[autoTQFT](../../README.md) · [Contents](../README.md) · [Agentic framework](../SCIENCE_OVERVIEW.md)

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH) hosts research agents. The [autoTQFT integration](../../integrations/dsh/README.md) connects each agent to the scientific tools and inputs for its task.

## What a session contains

- **Question and role.** The question sets the scientific goal. A role determines which information and operations are available to the agent.
- **Workspace.** A session can use a defined set of scientific operations or read and write ordinary research files in permitted locations.
- **Computation.** The agent can inspect the result of an operation and decide whether to refine a method, run a further calculation or report a limitation. Large calculations can run separately from the agent session.
- **Results.** Proofs, physical inputs and numerical results can be inspected independently of the conversation that produced them.

## Choosing a role

| Scientific task | DSH program |
| --- | --- |
| [Explore a family with a specified symmetry](running.md#start-a-category-search) | `finite-symmetry` |
| [Construct categories or develop a method](../guides/category-search.md#generated-category-method-research) | `free-exploration` or `method-development` |
| [Propose a Hamiltonian](../guides/model-search.md#lattice-proposer-session) | `lattice-proposal` |
| [Check a proposed revision](../guides/model-search/feedback.md#independent-proposal-check-feedback) | `proposal-check` |
| [Investigate a Hamiltonian](../guides/numerical-research.md#ordinary-file-numerical-research) | `research-files` with the physical inputs |
| [Compare the assessment with theory](../guides/numerical-research/proposals.md) | `research-files` in a separate workspace with the assessment and target |

In a new study, the numerical agent works without the target or expected signatures. The comparison agent receives the original assessment and the available theory after the numerical work is delivered.

For an earlier study, use `target-comparison` with a [prepared comparison task](../guides/comparison.md#frozen-target-comparison-and-proposer-feedback) or `numerical-study` to [recover the original checkpoint and jobs](../guides/comparison.md#persistent-numerical-execution).

[Running research agents](running.md) · [Program options](../../integrations/dsh/docs/programs.md) · [Computation and resources](../guides/execution.md)
