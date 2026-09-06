# autoTQFT on DeepSeek Harness

This directory owns the integration of autoTQFT with
[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (`dsh`),
the external, pinned agent harness that serves as autoTQFT's native AI
platform. It contains no harness code and no scientific owner. It is a
standalone TypeScript unit that belongs to autoTQFT; its Python worker
depends on a small named set of `autotqft` packages.

| Item | Location |
|---|---|
| requirements | [docs/PRD.md](docs/PRD.md) |
| decision log | [docs/DECISIONS.md](docs/DECISIONS.md) |
| repository decision | [ADR 0054](../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md) |
| dsh facts and pinned version | [`.agents/skills/deepseek-harness`](../../.agents/skills/deepseek-harness/SKILL.md) |
| contracts | [contracts/](contracts/) — `autotqft-program@v1`, `autotqft-dsh-run@v1` |
| TypeScript workspace | `packages/{bundle,worker,tools,policy,accounting,run-surface}` (Phase 1) |
| Python worker | `prototype/autotqft/dshworker.py` (Phase 1), fronting public scientific owners only |

Status: ADR 0054 accepted 2026-09-06; Phases 1 through 3 authorized. Implementation
is in progress on branch `dsh-support`. Nothing here grants scientific, execution, resume,
writer, or product authority.
