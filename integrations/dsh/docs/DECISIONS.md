# dsh integration decision log

Dated design decisions taken during requirements review. Each entry names
who decided (human or drafter), the decision, and the alternatives it
closes. Reversing an entry adds a new dated entry; earlier entries are not
edited. The repository-level acceptance is
[ADR 0054](../../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md).

## 2026-09-06

| # | Decision | By | Closes |
|---|---|---|---|
| 1 | DSH is a host beside the direct stage entrypoints; the exact chain stays runnable without it | human | "sole entry point"; "DSH owns long-run launch" |
| 2 | The model and programs may request validation during a run; each request is a counted feedback round charged to a verifier budget | human | propose-only; completion-only feedback |
| 3 | Model-proposed programs are quarantined files reviewed by a human before becoming source | human | sandboxed auto-load; auto-load with later review |
| 4 | Program 6 covers both Deligne stacking and the SymTFT sandwich | human | stacking only; sandwich only |
| 5 | Matrix-verifier qualification is a separate proposition; multiplicity outputs return `unsupported: verifier_domain` | human | pulling matrix verifier into Phase 3; scalar-only physics programs |
| 6 | The standalone S1 runner is kept permanently as the independent request-bytes control, claim-scoped | human | absorb-and-delete; keep until calibration |
| 7 | dsh work is a secondary lane behind P1-A and P1-R | human | replacing P1-R; joining P1-A |
| 8 | DSH is a standalone unit that belongs to autoTQFT and shares selected packages; not a subpackage of `autotqft` | human | `prototype/autotqft/dsh/` kernel layout |
| 9 | Feedback-round accounting uses a separate method label per round count with verifier CPU as its own line | drafter, to be confirmed | one label with a count field; feedback runs never set allocation |
| 10 | DSH is the existing DeepSeek Harness, pinned at `dsh-v0.1.2-rc.1`; autoTQFT builds no harness kernel | human | revision-1 kernel, registry, plugin manifest |
| 11 | Integration surface is a Python MCP server plus Python command hooks through the Claude Code hooks bridge; zero TypeScript | drafter recommendation, human "good" | TypeScript bundle with native tools |
| 12 | Accounted runs are driven by the Python SDK; headless is for ad-hoc use only | drafter recommendation, human "good" | headless as the accounted driver |
| 13 | The dynamic Cordis toolset is not mounted in any science profile; program proposals are files only | drafter recommendation, human "good" | `dsh-tool-cordis` in the science profile |
| 14 | No bash tool in proposing runs; a separate developer/web profile may have it | drafter recommendation, human "good" | bash everywhere |
| 15 | Directory `integrations/dsh/` holds the integration | drafter recommendation, human "good" | top-level `dsh/` |
| 16 | No DeepSeek model is used; the route is the user's relay through `llm-pi-ai` (`anthropic-messages` and, when configured, `openai-completions`) | human | `deepseek-official` direct; both selectable |
| 17 | Proposing-run workspace is an empty scratch directory with MCP tools only | human | read-only checkout; snapshot minus external data |
| 18 | Surfaces: `autotqft-sdk` for accounted runs, `autotqft-web` for exploration, one shared bundle; Web sessions are never accounted | human | SDK and headless only; Web only |
| 19 | Verifier budget enforced in the MCP server; source firewall enforced as a hook | human | everything in the server; native Cordis hook plugin |

| 20 | The harness-side integration is mainly TypeScript: native Cordis plugins, not MCP or hook bridges. Supersedes 11. Recorded as an explicit exception to the Python-first control-plane rule; Python stays the scientific owner | human | Python MCP server; hooks bridge |
| 21 | TypeScript tools reach Python through one worker process per session over stdio JSON-RPC, spawned via `ctx.subprocess` | human | subprocess per call; TS over MCP |
| 22 | The accounted run driver is a TS surface bundle: `dsh --profile autotqft-run "<task>"`, like `dsh-headless`, writing the manifest last. Supersedes 12 | human | TS script over `dsh-sdk-client`; Python SDK driver |
| 23 | TypeScript lives in a pnpm workspace under `integrations/dsh/` with `packages/*`; build output ignored; installed with `dsh plugin add`; the lifecycle inventory learns `.ts` | human | separate repository; plain JS without build |
| 24 | Firewall is native (`tools/pre-execute`, `restrict()`, `guard()`); budget counters live in the policy plugin beside the validate tool. Supersedes 19 | human | native firewall plus Python guard via bridge; hooks-bridge design |

| 25 | Worker verbs return record ids, run-root relative paths, typed outcomes, and identity status only; candidate and materialized bytes never enter the model context | human | full payloads; ids plus summary |
| 26 | Phase 1 exit evidence: scripted mock-model tests with the real tool registry plus one real four-slot run through the relay with a conforming manifest | human | mock only; real only |
| 27 | `autotqft-web` reads a frozen snapshot of the checkout with `rings/`, `symmetry/`, `kb/`, and `sources/` removed, mounted read-only | human | nothing; full checkout |
| 28 | Decision 9 confirmed: separate method label per feedback-round count, verifier CPU reported separately | human | one label with count; feedback runs never set allocation |

| 29 | The dsh finite-symmetry LLM arm runs with tools on and is a new method label; it does not reproduce the tool-free four-plus-four calibration. The standalone S1 runner remains the only tool-free arm and the calibration comparison stays with it. The equality control against the standalone runner covers the task prompt and stratum bytes (the user message), not the system prompt, which dsh assembles with tool schemas | human | zero-tool single-step mode in dsh; both modes |
| 30 | A TypeScript launcher in the workspace (`pnpm autotqft-run --program <name> --run-root <dir> "<task>"`) prepares fresh `DSH_HOME`, profile, `settings.yaml` route, empty workspace, and run root from `.autotqft/env.local` names, refuses to run outside `tmux`, then execs `dsh --profile autotqft-run` | human | shell script; manual steps |
| 31 | Default validation budget: the tool-free standalone arm has 0 by construction; a dsh run may validate at most one candidate per proposal slot; verifier CPU cap per program manifest | human (answer given as "0 in calibration mode, equal to slots otherwise"; reconciled with 29 by the drafter) | always slots; unlimited |
| 32 | Names confirmed: npm scope `@autotqft/dsh-*`, worker module `autotqft.dshworker`, profiles `autotqft-run` and `autotqft-web`; `ask_user_question` never visible in accounted runs | human | — |

| 33 | TypeScript tests enter the ordinary gate as one G1 entry (`pnpm --dir integrations/dsh test` plus the Loader composition smoke) that the gate policy runs only when `integrations/dsh` changed | human | always run; outside the gate |
| 34 | The `(program, method label)` yield report is a Python script under `scripts/` reading run manifests | human | TypeScript in accounting; both cross-checked |
| 35 | After the manifest is written, the session JSONL is copied into the run root and the per-run `DSH_HOME` is deleted; the run root is self-contained | human | keep `DSH_HOME`; reference without copy |
| 36 | A raising worker verb yields an `isError` tool result with an ADR 0051 class (`unresolved`, `unsupported`, `implementation_failure`) and a one-line reason; the traceback goes to the worker ledger only | human | full traceback to the model; abort the run |
| 37 | ADR 0054 accepted; Phases 1 through 3 authorized together as a secondary lane behind P1-A and P1-R, toward a minimum viable integration | human | Phase 1 only; Phases 1 and 2 |

| 38 | MVP acceptance demo: one accounted real relay run of program 3 producing a manifest, one Deligne-stacking candidate through the full chain to a retained root, and a Python yield report over both manifests; the web profile boots and explores | human | program 3 only; everything through Phase 3 with real runs |
| 39 | Phase 3 MVP scope is pointed-in, pointed-out: gauging as condensation of a boson subgroup in a pointed braided category giving a pointed quotient, extension as abelian group extension of a pointed category; both scalar; all other inputs return `unsupported` | human | interfaces only; add zesting |
| 40 | In `autotqft-web`, `validate` is visible behind an `ask` decision on `tools/pre-execute`; outcomes are diagnostic and the session is never accounted, while the evidence owner publishes retained roots normally | human | read and propose only; unmetered |
| 41 | One `autotqft_list_programs` verb returns every manifest with `constructor_state`; only constructor-backed programs register propose/materialize/validate tools | human | all programs register all verbs; only the selected program |
| 42 | Free exploration (a manifest whose verbs union every constructor-backed program under one budget) and `propose_program` are pulled into the MVP | human | free exploration only; neither |
| 43 | autoTQFT's own retained roots are source-blind-safe knowledge: `list_retained` exposes retained-root ids, family, rank, and SP2 identity class, never external status or novelty | human | ids only; not visible |
| 44 | Stacking chooses inputs by deterministic unordered-pair enumeration of retained scalar braided roots in identity order for the demo; LLM mode may pick a pair from `list_retained`; one constructor | human | model choice only; operator-named pair |
| 45 | Two relay routes in `settings.yaml`: `relay-anthropic` (anthropic-messages, default) and `relay-openai` (openai-completions); runs select per launch; the manifest records route and model | human | Anthropic only; OpenAI only |

| 46 | The five plugins ship as five modules of one npm package `@autotqft/dsh-bundle` with subpath exports, because an out-of-tree install cannot resolve pnpm `workspace:` links; refines 23 | drafter | five separate packages |
| 47 | Gate entries: the Python worker test is an always-on G1 entry; the vitest suite is a claim-scoped G2 selector run explicitly when `integrations/dsh` changes, because the gate policy forbids path-mapping selectors; refines 33 | drafter | conditional G1 entry |
| 48 | Restriction is applied per agent on `agent/session-start` (dsh forbids context-global `restrict()`); the guard and pre-execute denial stay global; the canary is a registered tool that is always denied | drafter | context-global restrict |

| 49 | Session boundary: Phase 1 implemented and one accounted real run completed; remaining MVP work and five known defects are listed in PRD section 16 for the next session | human ("finish the PRD draft; start the work in a new session") | continue debugging in this session |

## Open

None.
