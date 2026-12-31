# autoTQFT on DeepSeek Harness

The autoTQFT integration with [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)
(DSH) provides an agent host for selected research roles. This directory
contains the TypeScript integration and profiles. The scientific operations
are callable [independently](../../prototype/README.md).

## Choose a research role

| Task | Program | Guide |
| --- | --- | --- |
| Explore categories or develop a method | `free-exploration` or `method-development` | [Category research](../../docs/guides/category-search.md#generated-category-method-research) |
| Propose and revise a Hamiltonian | `lattice-proposal` | [Proposer session](../../docs/guides/model-search.md#lattice-proposer-session) |
| Check a proposed revision independently | `proposal-check` | [Check and feedback](../../docs/guides/model-search/feedback.md#independent-proposal-check-feedback) |
| Investigate a physical model | `research-files` with physical inputs | [Physical inputs and jobs](../../docs/guides/numerical-research.md#ordinary-file-numerical-research) |
| Compare a new assessment with theory | `research-files` with separate grants for the assessment and target | [Research host](../../docs/guides/numerical-research/proposals.md) |
| Interpret a frozen assessment against a target | `target-comparison` | [Comparison and feedback](../../docs/guides/comparison.md#frozen-target-comparison-and-proposer-feedback) |
| Recover an existing Study with its original checkpoint | `numerical-study` | [Retained execution](../../docs/guides/comparison.md#persistent-numerical-execution) |

Give each role only the files needed for its question. Keep expected
results and evaluator material out of a blind numerical workspace.
A remote comparison requires the selected source files on the remote
host, even when local access has already been configured.

| DeepSeek Harness | Topics |
| --- | --- |
| **[Choose a role](#choose-a-research-role)** | Research programs, session guides and technical references |
| <a id="programs"></a><a id="surfaces"></a>**[Research programs](docs/programs.md)** | Program choices and available operations |
| <a id="operate"></a>**[Run a program](docs/running.md)** | Configuration, invocation and outputs |
| <a id="interactive-end-to-end-test"></a><a id="checks"></a>**[Test the integration](docs/checks.md)** | Interactive end-to-end test and checks |

## Reference

| Item | Location |
|---|---|
| operator guide (surfaces, programs, outcomes, run roots, e2e, cleanup) | [docs/OPERATOR_GUIDE.md](docs/OPERATOR_GUIDE.md) |
| developer guide (composition, worker protocol, programs, policy, manifest, adding a program) | [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) |
| troubleshooting (symptoms, causes, diagnostics) | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) |
| dated evidence of the minimum viable state | [docs/reports/dsh-mvp-e2e-2026-09-06.md](../../docs/reports/dsh-mvp-e2e-2026-09-06.md) |
| requirements | [docs/PRD.md](docs/PRD.md) |
| decision log | [docs/DECISIONS.md](docs/DECISIONS.md) |
| repository decision | [ADR 0054](../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md) |
| dsh facts and pinned version | [`.agents/skills/deepseek-harness`](../../.agents/skills/deepseek-harness/SKILL.md) |
| contracts | [contracts/](contracts/): `autotqft-program@v1`, `autotqft-dsh-run@v1` |
| bundle | `packages/bundle` (`@autotqft/dsh-bundle`: worker, tools, policy, accounting, run-startup, run-surface, web-workspace, launch) |
| profiles | `profiles/autotqft-run.cordis.patch.yml`, `profiles/autotqft-web.cordis.patch.yml`, `profiles/autotqft-lattice.cordis.patch.yml`, agent preset `profiles/agent-presets/autotqft` |
| Python worker | `prototype/autotqft/dshworker.py`; category programs under `prototype/autotqft/search/programs/`, lattice, retained Study and comparison tools under `prototype/autotqft/realization/` |
| program skills | `.agents/skills/program-*` (only the selected role is copied into each run's `$DSH_HOME/skills`) |
| interactive end-to-end test | [e2e/dsh_e2e.py](e2e/dsh_e2e.py) |
| yield report | `scripts/dsh_yield_report.py` |
