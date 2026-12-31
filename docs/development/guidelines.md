# Environment and testing

<a id="development-guidelines"></a>
<a id="environment-checks-and-policies"></a>

[autoTQFT](../../README.md) · [Contents](../README.md) · [Development](../DEVELOPMENT.md)

The [development guidelines](../../CONTRIBUTING.md) describe how the team
prepares and reviews changes. Choose an environment and a check that exercise
the part of the system being changed.

## Development checks

Start with the [Python setup](../INSTALL_AND_OPERATE.md#first-installation).
A small calculation with a known result can distinguish an installation problem
from a change in the science.

| Area and setup | First check |
| :--- | :--- |
| **Category data**<br>[Julia and Python](../guides/environments.md#theory-environment-setup) | [Verify the semion category](../../examples/semion/README.md) |
| **Lattice calculations**<br>[Numerical libraries](../guides/environments/numerics.md) | [Run six small models](../../examples/testset-1/README.md) |
| **Agent integration**<br>[DeepSeek Harness](../../integrations/dsh/docs/running.md) | [Integration checks](../../integrations/dsh/docs/checks.md) |

For a specific change, follow the [tests by topic](specifications.md).
The [testing guide](../guides/testing.md) covers focused checks, the development
suite and [where to run a test](../guides/testing.md#choosing-test-execution).

## Repository instructions

[Agent instructions](../../AGENTS.md) apply to work in the repository.
[Claude Code](../../CLAUDE.md) uses the same instructions.
The [task guide](../../tasks/README.md) describes how the team records work
in `tasks/ledger.jsonl`.

## Governance and operation

- [Documentation policy](../DOCUMENTATION.md) · [Project references](project.md) · [Privacy and information policy](../PRIVACY_AND_INFORMATION_POLICY.md)
- [Project constitution](../PROJECT_CONSTITUTION.md) · [Repository governance](../REPOSITORY_GOVERNANCE.md) · [Risk register](../RISK_REGISTER.md)
- [Knowledge base](../KNOWLEDGE_BASE_AND_GOVERNANCE.md) · [Benchmark strategy](../BENCHMARK_STRATEGY.md)
