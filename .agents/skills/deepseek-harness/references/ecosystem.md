# Ecosystem survey (2026-09-06)

Sources found by web search and inspected as shallow clones. None is
official. Treat all as unaudited; read before reuse. Machine-local clones
live beside the dsh checkout under the vendor directory named in
`.autotqft/env.local`.

| Project | What it is | License | Last commit seen | Staleness notes |
|---|---|---|---|---|
| [omdsh-dev/dsh-plugin-skills](https://github.com/omdsh-dev/dsh-plugin-skills) | `dsh-write-plugin` and `dsh-test-plugin` SKILL.md packs with per-shape references (tool, LLM adapter, hook, service, config) | MIT | 2026-08-11 | Its mechanism table names `ctx.bash`, `ctx.pty`, `ctx.tasks`, `dsh-tool-pty`, `ctx.sessions.fork(...)`; the pinned dsh uses `ctx.shell`, `ctx.terminals`, `ctx.jobs`, `dsh-tool-terminal`, and `ctx.agents.create({ sessionId, seed, meta })`. Group names (`bash`, `compact`, `session-persistence`, `ui`) are also old. Use for structure, verify every key against the pinned checkout. |
| [HarcoChen/dsh-plugin-guide](https://github.com/HarcoChen/dsh-plugin-guide) | `deepseek-harness-plugin` SKILL.md with references for recipes, package/config, testing/docs, plus an `agents/openai.yaml` | no LICENSE file | 2026-08-14 | Closest to the pinned version; repository-oriented (in-tree packages), so its build and gate advice applies to upstream contributions, not to out-of-tree bundles. No license means do not copy text into this repository. |
| [green-dalii/dsh-plugin-dev-skill](https://github.com/green-dalii/dsh-plugin-dev-skill) | 511-line Chinese SKILL.md plus 11 condensed reference files (architecture, plugin basics, tools, config, LLM adapter, services/events, publish, capability layering, Cordis primer, paper, cookbook) | MIT | 2026-08-15 | Chinese prose, language-neutral code. Broadest coverage of the three; predates the 0.1.2 line, so verify service keys and tool names. |
| [MichengAI/dsh-skills-manager](https://github.com/MichengAI/dsh-skills-manager) | dsh plugin that imports skill zips/folders into `$DSH_HOME/skills` with a Settings tab | not inspected | — | Not needed: project skills under `.agents/skills` are discovered natively. |
| [awesome-deepseek-harness](https://skillsllm.com/skill/awesome-deepseek-harness) | community list of plugins and presets | — | — | Discovery only. |

Official skills inside the dsh repository (`.agents/skills/`): `dsh-doc`,
`dsh-code-review`, `dsh-pre-push-checks`, `dsh-prose-standard`,
`dsh-translate-docs`, `dsh-archive-agent-notes`, `dsh-ci-test-reliability`,
`dsh-find-simplifications`, `dsh-merging-stacked-prs`,
`dsh-trim-cot-leakage`, `record-browser-gif`. They govern contributions to
dsh itself and confirm the `SKILL.md` frontmatter convention (`name`,
`description`).

Community write-ups consulted for orientation only (not authoritative):
[ComputingForGeeks install guide](https://computingforgeeks.com/deepseek-harness-dsh-getting-started/),
[FindHarness MCP guide](https://findharness.com/blog/deepseek-harness-mcp-guide),
[OrcaRouter plugin guide](https://www.orcarouter.ai/blog/deepseek-harness-plugins),
[CodePick intro](https://codepick.dev/en/guides/deepseek-harness-intro/),
[BibiGPT skills note](https://bibigpt.co/blog/posts/deepseek-harness-agent-skills-compatible).
The FindHarness guide states the `mcp__<serverName>__<rawName>` naming and
one-row-per-server configuration, which matches the pinned
`packages/mcp/mcp-client/README.md`.

Decision for autoTQFT: keep this skill self-authored from the pinned source
rather than vendoring a community pack, because the packs drift from the
fast-moving upstream and two of three predate the pinned tag. Re-check this
table when bumping the pin.
