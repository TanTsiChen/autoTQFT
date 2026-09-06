# DSH (DeepSeek Harness) — product requirements

**Status:** proposed requirements document, 2026-09-06, on branch
`dsh-support`. Not accepted architecture. Nothing in this document changes a
current owner, gate, authority, or priority until an architecture decision
record accepts it. It is a stable design document in the sense of
[Documentation policy](../DOCUMENTATION.md): it states a proposition and
interfaces, not status or chronology.

**Relation to existing decisions:** builds on
[ADR 0051](../decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
(proposal portfolio), [ADR 0052](../decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md)
(Python control plane), and [ADR 0053](../decisions/0053-scientific-mainline-repository-contraction.md)
(contraction). It refines, and does not replace, the
[typed proposal interface](agent-harness.md) and
[LLM proposal experiments](agentic-theory-control-and-proposal-experiments.md).
Its decisions are drafted in
[ADR 0054](../decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md),
which is itself proposed and not accepted.

## 1. Purpose

DSH is the native AI platform of autoTQFT: a small Python harness that hosts
one large-language-model provider (DeepSeek by default), a hot-pluggable
plugin registry, and a session/run model. Every autoTQFT capability that an
agent may use — proposal programs, the exact completion/verification/identity/
evidence chain, knowledge lookups, and run observation — is exposed to the
harness as a plugin.

The scientific reason for DSH is proposal breadth with one accounting
boundary. Today the repository has one live model proposer: a single frozen
tool-free request over four pointed-V4 matrix codes. DSH lets the project run
many proposal *programs* — deterministic searches, physics-inspired
constructions, free model exploration, and model-proposed programs — through
the same method-labelled candidate envelope and the same unchanged
complete-category chain, and then compare their terminal verified yield.

DSH is a proposal-plane and control-plane host. It owns no mathematical
verdict. The sentence that governs every later section is:

> A DSH plugin, program, session, model response, or proposed program is a
> method. Methods have no validity authority. Only the existing exact
> completion, qualified verification, identity, and evidence owners decide
> outcomes, and they decide them exactly as they do today.

## 2. Problem statement

1. **Proposal breadth is blocked by harness shape, not by science.** The live
   S1 proposer hard-codes one stratum, one prompt, one response schema, and
   one request. The Z14 LLM arm, literature-informed proposals, GAP-backed
   proposals, and category-coordinate proposals each need a new bespoke
   runner. P1-R108 deleted the previous generic agent-profile adapter cluster
   because nothing consumed it; the lesson is that a harness must ship with
   real consumers, not that a harness is unwanted.
2. **Structured constructions are not first-class proposal methods.** The
   repository's strongest route to genuinely new categories is operating on
   already-verified categories (gauging, extensions, stacking, orbifold,
   zesting). None of these is an executable proposal program today.
3. **Method comparison needs one denominator.** ADR 0051 D3 requires
   deterministic-versus-LLM allocation to follow terminal verified yield and
   cost. Without one host that runs every method through identical accounting,
   that comparison is assembled by hand and is not reproducible.
4. **Model access is provider-specific and machine-local.** The repository
   already reads `AUTOTQFT_AGENT_ENDPOINT`, `AUTOTQFT_AGENT_MODEL`, and
   `AUTOTQFT_AGENT_API_KEY` from an uncommitted local environment and speaks
   the OpenAI-compatible chat protocol. DSH standardizes this without
   committing any provider detail.

## 3. Constraints inherited from the repository

DSH must satisfy the invariants in [AGENTS.md](../../AGENTS.md),
[Architecture](../ARCHITECTURE.md), and
[Project continuity](../../PROJECT_CONTINUITY.md). The following table records
each invariant that a "platform" could violate and the design response this
PRD commits to.

| Invariant | DSH response |
|---|---|
| No second framework for one family/method | DSH is the *one* proposal host; each program is one plugin. A program that exists elsewhere in live code is moved, not duplicated. The direct S1 runner becomes the first program plugin in the same increment that DSH lands, so DSH has a real consumer on day one. |
| One current public owner per live stage | Completion, verification, identity, and evidence keep their owners. DSH stage plugins are registrations of existing public entrypoints, not wrappers with logic, and are forbidden from calling private helpers. |
| Proposal origin has no validity authority | Every DSH-produced artifact carries `authority = untrusted_proposal_only_no_verdict_no_writer`. DSH cannot construct a verifier receipt, identity, retained root, admission, or writer state. |
| No generic durable supervisor; `tmux` owns durability | DSH sessions are ordinary foreground processes. Known-long work launched by DSH runs from a frozen snapshot in a named `tmux` session exactly as today. DSH records the launch; it does not supervise, resume, or stop science. |
| Do not hot-patch a running frozen task | Hot-plugging applies to the registry of a *session*, never to a *run*. A run binds the content digests of every plugin it uses in its manifest at launch and refuses to proceed if any digest changes. |
| Minimal implementation rule | The kernel is the smallest host that protects the accounting proposition: provider call, registry, run manifest, tool dispatch. Logging, retry, scheduling, and memory are not independent deliverables and enter only when a named program needs them. |
| Fresh external writable roots; no scientific state in scratch | Every DSH run writes to a fresh root under the machine-local work directory. Session transcripts, tool logs, and caches have no scientific authority. |
| External records never seed a source-blind proposer | Knowledge plugins declare a *firewall class*. A source-blind program cannot load a plugin that exposes external database rows or post-freeze comparison answers; the manifest proves which plugins were loaded. |
| Python-first control plane | The kernel and all program plugins are Python. Julia/GAP/Singular stay behind existing backend owners. |
| Lifecycle inventory | Every DSH source is classified `live-core` (kernel, contracts, first program) or `claim-scoped` (named experiment programs). No flat owner. |
| Trust does not attach to a vendor | "DeepSeek" names the default provider plugin and the harness brand. Provider is itself a plugin; a run manifest records provider, model, and protocol, and no scientific claim depends on them. |

Two constraints are *changed* by this PRD and therefore require the ADR:

- [agent-harness.md](agent-harness.md) currently states "no generic agent
  scheduler is retained" and "no persistent subagent or vendor surface is
  load-bearing." DSH introduces a generic *proposal* host with tool dispatch.
  The ADR must narrow that sentence to: no scheduler or vendor surface is
  load-bearing *for validity*; a reviewed proposal host is permitted.
- The [architecture](../ARCHITECTURE.md) live-owner table gains one row,
  `dsh` (proposal host and run accounting), and the `search` row gains the
  sub-namespace `search/programs/`.

## 4. Goals and non-goals

### Goals

- G1. One harness through which every proposal method runs with identical
  candidate envelope, run manifest, and terminal accounting.
- G2. Seven named proposal programs plus free model exploration plus
  model-proposed programs, each an independently loadable plugin.
- G3. Hot-pluggable registry: a plugin can be added, upgraded, or disabled in
  a live session without restarting the kernel, while runs stay bound to
  digests.
- G4. Provider independence with DeepSeek as the default, using the
  OpenAI-compatible chat/tool protocol already spoken by the S1 runner.
- G5. Method-yield accounting that satisfies ADR 0051 D3 and can drive a later
  allocation controller.
- G6. Every capability an agent uses is inspectable: a reviewer can list the
  plugins a run loaded, their digests, their firewall classes, every tool call,
  and every artifact produced.

### Non-goals

- DSH does not verify, identify, retain, admit, release, or write product
  state, and does not decide novelty.
- DSH does not replace `tmux`, the ledger writer, Git hooks, or the evidence
  owner's root-last publication.
- DSH does not enumerate a family, close a census, or grant a permanent
  method share.
- DSH does not become a multi-agent team framework. One session, one context;
  delegation policy in [Project continuity](../../PROJECT_CONTINUITY.md)
  stands.
- DSH does not commit, push, or edit verifier code. A model-proposed program
  reaches the registry only through human review (Section 8.9).

## 5. Vocabulary

| Term | Meaning |
|---|---|
| **kernel** | The DSH process: provider adapter, registry, session, run manager, tool dispatcher. Owns no science. |
| **plugin** | A Python package with a manifest, a content digest, declared capabilities, a firewall class, and one or more entrypoints. Loaded by the registry. |
| **program** | A plugin of kind `program` that emits method-labelled candidates for one scientific coordinate. Programs 1–7 below are the initial set. |
| **stage plugin** | A plugin of kind `stage` that exposes an existing public owner entrypoint (`completion`, `verification`, `identity`, `evidence`) as a tool. Contains no logic. |
| **knowledge plugin** | A plugin of kind `knowledge` that reads repository data (rings, symmetry releases, `kb/`, literature context) with a declared firewall class. |
| **observation plugin** | A plugin of kind `observation` that reads progress, ledger, or `tmux` state. Read-only. |
| **provider plugin** | A plugin of kind `provider` that implements chat/tool calls to one model endpoint. DeepSeek is the default. |
| **method** | The `(program, provider?, model?, ruleset)` label carried on every candidate. Never consumed by validity. |
| **coordinate** | `category` or `symmetry`, as fixed by ADR 0019/0051. Every program declares exactly one. |
| **session** | One interactive or scripted DSH process with a mutable registry. |
| **run** | One immutable unit of work inside a session: frozen inputs, frozen plugin digests, one fresh output root, one `dsh-run@v1` manifest written last. |
| **candidate** | A `theory-candidate@v1` document (existing contract) or its reviewed successor. |
| **free exploration** | The model operating with a tool set but no fixed program, producing candidates or program proposals. |
| **program proposal** | A model-authored plugin source plus manifest, produced by free exploration and quarantined until reviewed. |

## 6. Architecture

```text
                +---------------------------------------------+
                |                DSH kernel                   |
                |  provider adapter | registry | run manager   |
                |  tool dispatcher  | manifest | accounting    |
                +----------+----------------------+-----------+
                           |                      |
       hot-pluggable       |                      |  bound by digest per run
  +------------------------+--------+   +---------+--------------------------+
  |           plugins               |   |          run root (external)       |
  |  provider: deepseek (default)   |   |  dsh-run.json (written last)       |
  |  programs 1..7, free, propose   |   |  candidates/ , transcripts/        |
  |  stage: completion/verif/       |   |  program-outputs/                  |
  |         identity/evidence       |   +------------------------------------+
  |  knowledge: rings, symmetry,    |
  |             kb, literature      |         unchanged scientific chain
  |  observation: progress, ledger  |   candidate -> completion -> verification
  +---------------------------------+          -> identity -> evidence (root-last)
```

Layout proposal (final paths are fixed by the ADR):

- `prototype/autotqft/dsh/` — kernel: `provider.py`, `registry.py`,
  `session.py`, `run.py`, `tools.py`, `accounting.py`, focused tests.
- `prototype/autotqft/dsh/plugins/` — provider, stage, knowledge, and
  observation plugins shipped with the repository.
- `prototype/autotqft/search/programs/` — the seven programs and the free
  exploration program. They live under `search` because proposal is the
  `search` stage's responsibility.
- `harness/contracts/dsh-plugin-manifest.v1.schema.json` and
  `harness/contracts/dsh-run.v1.schema.json` — the two new typed contracts.
  `theory-candidate@v1` and `agent-run@v1` are reused; `agent-run@v1` is
  embedded per model call inside `dsh-run@v1` rather than replaced.

## 7. Plugin contract

### 7.1 Manifest

Each plugin directory contains `plugin.json`:

| Field | Requirement |
|---|---|
| `schema` | `dsh-plugin@v1` |
| `name` | unique, kebab-case, stable |
| `version` | semantic version; bump on any behavioural change |
| `kind` | `program` / `stage` / `knowledge` / `observation` / `provider` |
| `coordinate` | `category` / `symmetry` / `none`; required for `program` |
| `firewall_class` | `source_blind` / `literature_informed` / `external_rows` / `none`; see 7.4 |
| `entrypoints` | map of tool name to `module:function`; each function has a JSON-schema for arguments and return |
| `requires` | plugin names and version ranges this plugin needs loaded |
| `backends` | which existing backend owners it may call (`julia_process`, `gap`, none) |
| `authority` | must be the literal string `untrusted_proposal_only_no_verdict_no_writer`; the registry rejects anything else |
| `heavy` | boolean; `true` means every run through this plugin follows the known-long launch rules |
| `lifecycle` | `live-core` or `claim-scoped`; must match `scripts/source_lifecycle_inventory.csv` |

The registry computes the plugin's content digest over its manifest and all
source files, and refuses to load a plugin whose manifest declares any
authority, whose entrypoints import private helpers of another stage, or whose
`requires` are unmet.

### 7.2 Hot-plug semantics

- `dsh plugin add <path>` / `remove <name>` / `reload <name>` mutate the
  session registry immediately.
- A run snapshots `{name: (version, digest)}` for every plugin it loads into
  `dsh-run.json` before its first tool call. If the registry changes under a
  run, the run's own view is unchanged; a later tool call whose plugin digest
  no longer matches fails the run with a typed `PLUGIN_DRIFT` nonresult.
- Runs marked `heavy` copy their loaded plugin sources into the frozen snapshot
  root, so a host reboot cannot separate the run from the code that started it.

### 7.3 Program entrypoints

A program exposes at least:

- `describe()` → the frozen parameter space, denominator (finite count or
  explicit budget), output completeness profile, and theorem dependencies;
- `propose(budget, seed, context)` → a list of `theory-candidate@v1`
  documents with payload files written under the run root; and
- `materialize(candidate)` → either a complete exact presentation request
  routed to the `completion` stage plugin, or a typed `UNSUPPORTED` reason.

`propose` may call the provider (LLM-guided programs), GAP or Julia through
existing backend owners, or nothing (pure enumeration). It may never call
`verification`, `identity`, or `evidence` directly; only the run manager
routes a candidate onward, and it does so through the public bridge
`autotqft.evidence.finite_symmetry.run_real` or its category-coordinate
counterpart.

### 7.4 Firewall classes

| Class | May be loaded by | Exposes |
|---|---|---|
| `source_blind` | any program | nothing external; only the program's own frozen stratum |
| `literature_informed` | programs that declare it | literature context documents (existing `literature_proposal_context_v1` contract), never database rows |
| `external_rows` | comparison runs only, never a proposing run | AnyonWiki/GHY/Kac rows, prior product entries |
| `none` | observation and provider plugins | no scientific content |

The run manager rejects a run whose program is `source_blind` and whose
loaded plugin set contains any `external_rows` plugin. The manifest records
the loaded set so a reviewer can audit the firewall after the fact.

## 8. Proposal programs

Each program is one plugin. The table gives the coordinate, the typed input
datum the model or enumerator supplies, the deterministic constructor that
must materialize complete `N/F` or `N/F/R`, and what already exists in the
repository. "Exists" means a current or claim-scoped constructor that reaches
the complete exact profile; "proposal-only" means the program may emit
candidates today but they stop at `UNSUPPORTED` until a constructor lands.

| # | Program | Coordinate | Input datum | Constructor state |
|---|---|---|---|---|
| 1 | rings | category | based ring / fusion ring target (rank, multiplicity window, or a named ring from `rings/`) | enumerator exists to rank 7; categorification is the expensive generic pentagon/hexagon solve (R4-class); heavy |
| 2 | symmetry | symmetry | root datum, global form, level, and convention set | A1 constructor exists (claim-scoped); other root data proposal-only |
| 3 | finite symmetry + cohomology | symmetry | finite group, cohomology class / quadratic form / bicharacter / near-group datum | pointed V4, `Z/2 x Z/4`, braided TY V4, Z14 near-group exist; GAP cohomology bridge per ADR 0051 D4 |
| 4 | gauging | either | a retained verified category plus a commutative (étale) algebra or condensable subcategory | proposal-only; needs local-module constructor |
| 5 | extensions | either | a retained verified category plus a finite group and extension datum (`H^3`/`H^2`/`H^1` obstruction and torsor data) | proposal-only; needs G-extension constructor |
| 6 | sandwich (stacking) | either | two or more retained verified categories (Deligne stacking), or one center plus a boundary/Lagrangian choice (SymTFT sandwich) | Deligne product of scalar presentations is cheap and can land first; sandwich needs center + boundary constructor |
| 7 | orbifold | either | a retained verified braided category plus a finite symmetry action (G-crossed extension then equivariantization) | proposal-only; composes 5 then a `Rep(G)`-style equivariantization |
| 8 | free exploration | either | tool-equipped model session with a budget | provider plugin exists in spirit (S1 runner); needs the kernel |
| 9 | program proposal | none | model-authored plugin source | new; quarantined (8.9) |

Interpretation used above and to be confirmed in the ADR: "sandwich
(stacking)" covers both plain stacking (Deligne tensor product) and the
SymTFT sandwich (a Drinfeld center with a chosen topological boundary). If only
stacking is intended, program 6 shrinks to the cheap half.

### 8.1 rings

Proposes a category-coordinate target. Deterministic mode enumerates from the
bounded ring enumerator; LLM-guided mode selects targets from a frozen ring
list (for example, rings with open categorification status) without seeing
external status rows. Materialization is the generic pentagon/hexagon solve.
Every run is `heavy`. Program-level accounting must expose the solver's
existing internal progress (basis, queue, degree) rather than adding a new
progress framework. This program inherits the open R4 method boundary: it may
not restart an interrupted full arm and may only submit fixed-workload
differentials per the roadmap.

### 8.2 symmetry (root datum, global form, level)

Proposes `(root datum, global form, level, conventions)`. The constructor
enumerates simple objects, fusion rules, and exact `F/R` for the selected
family. Only A1 has an exact constructor and independent replay in the
repository; every other root datum returns `UNSUPPORTED` with the reason
`constructor_absent`. Modular `S/T` summaries are never accepted as a
completion. Coverage is over the frozen manifest only.

### 8.3 finite symmetry + cohomology

Proposes `(G, datum)` where datum is a 3-cocycle class, quadratic form,
bicharacter, or near-group parameter. This is the first program to land
because the live `search` package already materializes several such families
to complete scalar `N/F/R`, and the existing V4 S1 runner becomes its
LLM-guided mode. GAP may compute `H^3(G, U(1))`, characters, and orbits under
ADR 0051 D4; GAP output is proposal data only.

### 8.4 gauging

Input is an already retained verified braided category and a proposed
condensable algebra. The constructor computes local modules and their exact
`N/F/R`. Output multiplicity is generally not free, so the candidate profile
must declare it; where the qualified verifier is scalar-only, the candidate is
`UNSUPPORTED: verifier_domain` rather than falsely rejected or accepted.
Gauging is the primary route by which one verified result seeds the next
proposal, so it also exercises the knowledge plugin for retained results.

### 8.5 extensions

Input is a retained fusion or braided category, a finite group `G`, and
extension data. The constructor materializes the graded extension. As with
gauging, multiplicity and verifier domain are declared, not assumed.

### 8.6 sandwich (stacking)

Stacking: Deligne product of two retained scalar presentations is a direct
tensor construction and stays inside the current scalar verifier domain; this
is the cheapest physics-inspired program and a good second landing after 8.3.
Sandwich: Drinfeld center plus boundary choice requires a center constructor
and is proposal-only until one exists.

### 8.7 orbifold

Composition of 8.5 (G-crossed extension) and equivariantization. Proposal-only
until both constructors exist. The program should refuse to emit a candidate
whose intermediate extension has not itself been verified, to keep the chain
reviewable one step at a time.

### 8.8 free exploration

The model receives the tool set permitted by its firewall class and a budget
(calls, tokens, wall time) and may produce candidates for any program or a
program proposal. It cannot call a stage plugin beyond `describe` and the
public completion request; verification, identity, and evidence remain behind
the run manager. Transcripts are diagnostic only.

### 8.9 program proposal

A model-authored plugin is written to `program-proposals/` under the run root
with its manifest and a self-test. The kernel never loads it from there. Human
review moves it into the repository as ordinary reviewed source with a
lifecycle entry and focused tests, after which it is a normal plugin. This
keeps "DSH can also propose programs" true without granting a model the
ability to extend its own tool set at runtime.

## 9. Provider contract

- Protocol: OpenAI-compatible chat completions with JSON mode and function
  calling, which is what the current S1 runner already uses and what DeepSeek
  exposes. Reasoning-model variants are selected by model name only.
- Configuration comes exclusively from the uncommitted local environment
  (`AUTOTQFT_AGENT_ENDPOINT`, `AUTOTQFT_AGENT_MODEL`,
  `AUTOTQFT_AGENT_API_KEY`); a DSH provider plugin may add
  `AUTOTQFT_AGENT_PROVIDER` to pick the plugin. No default endpoint is
  committed.
- Each model call produces one `agent-run@v1` record (existing contract) with
  request digest, raw output bytes, usage, and wall time. The run manifest
  lists them in order.
- A fake provider plugin exists for tests and is labelled `transport_only` in
  the manifest; a run using it can never be reported as real model evidence.
- Retries, if any, are explicit per program and counted; a retried call is a
  separate `agent-run@v1` record, never a silent replacement.

## 10. Run model and accounting

A run is the unit of scientific accounting. Its manifest `dsh-run@v1` records:

- program, coordinate, method label, firewall class, and budget;
- loaded plugin set with versions and digests;
- source commit, dirty-tree flag, snapshot root for heavy runs;
- every model call (`agent-run@v1` records), tool call, and their outcomes;
- every candidate emitted with its `theory-candidate@v1` identity; and
- per-candidate terminal outcome from the unchanged chain, classified by the
  existing ADR 0051 vocabulary: malformed/off-stratum, exact parameter
  rejection, complete materialization, `UNSUPPORTED` (with reason),
  verifier rejection, unresolved, verifier-positive identity terminal, and
  duplicate versus distinct identity.

Accounting aggregates over completed runs by `(program, method)`: proposal
slots, cost (wall, CPU, tokens), and terminal yield. This is the input that
ADR 0051 D3 requires before any allocation changes. The manifest is written
last; a run root without it is a failed attempt and is never reused.

## 11. One candidate, traced

1. Session loads `deepseek`, `program-finite-symmetry`, `stage-completion`,
   `stage-evidence`, and `knowledge-retained-results` (all `source_blind`).
2. A run starts with budget four slots, freezes plugin digests, and writes a
   fresh root.
3. The program calls the provider once with its frozen stratum; the response
   is validated by the program's response contract and written as four
   candidates.
4. For each candidate the run manager calls the public evidence bridge, which
   completes exact `N/F/R`, runs the qualified verifier, computes identity, and
   publishes root-last. DSH sees only the returned terminal outcome.
5. The run manifest is written last with all four outcomes. Nothing in the
   run root is retained evidence; the retained roots live where the evidence
   owner put them.

## 12. Requirements

Priority: **M** must, **S** should, **C** could.

| ID | Requirement | Pri |
|---|---|---|
| FR-1 | Kernel loads, lists, adds, removes, and reloads plugins in a live session. | M |
| FR-2 | Registry rejects a plugin whose manifest declares authority, imports another stage's private helper, or has unmet requirements. | M |
| FR-3 | A run freezes plugin digests and fails typed on drift. | M |
| FR-4 | Every candidate a program emits validates as `theory-candidate@v1` with untrusted authority. | M |
| FR-5 | Programs cannot invoke verification, identity, or evidence except through the run manager and the public bridge. | M |
| FR-6 | Firewall classes are enforced at run start and recorded in the manifest. | M |
| FR-7 | Provider plugin implements chat + JSON + tools over the OpenAI-compatible protocol; DeepSeek is default; fake provider is `transport_only`. | M |
| FR-8 | `dsh-run@v1` is written last and contains the full accounting of Section 10. | M |
| FR-9 | Program 3 (finite symmetry + cohomology) lands with the kernel and absorbs the S1 runner as its LLM mode. | M |
| FR-10 | Program 6 stacking half lands second, staying inside the scalar verifier domain. | S |
| FR-11 | Programs 1, 2, 4, 5, 7 land as plugins that return typed `UNSUPPORTED` where their constructor is absent, so accounting and interfaces are exercised before the mathematics. | S |
| FR-12 | Free exploration with a budget and a firewall-limited tool set. | S |
| FR-13 | Program proposal quarantine and review path. | S |
| FR-14 | Aggregated `(program, method)` yield report from run manifests. | S |
| FR-15 | Allocation controller with deterministic floor per ADR 0051 D3. | C |
| NFR-1 | Kernel plus first program under roughly 1,500 Python lines; no new schema beyond the two contracts. | M |
| NFR-2 | Heavy runs follow the known-long rules: frozen snapshot, fresh root, named `tmux`, observability-before-launch. | M |
| NFR-3 | No credentials, endpoints, or personal paths in tracked files; privacy scan passes. | M |
| NFR-4 | Every DSH source has a lifecycle class; G0/G1 gate passes. | M |
| NFR-5 | A reviewer can trace one candidate from run manifest to retained root without reading kernel internals. | M |

## 13. Delivery phases

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 0 | ADR 0054; two contracts; architecture/agent-harness text amendments | ADR accepted; contracts validate examples |
| 1 | Kernel; DeepSeek and fake providers; stage, knowledge, observation plugins; program 3 absorbing the S1 runner | focused tests; fake-provider run manifest; real-provider four-slot run when configured; lifecycle and gate pass |
| 2 | Program 6 stacking; programs 1, 2, 4, 5, 7 as `UNSUPPORTED`-returning plugins | one stacked scalar candidate through the full chain; accounting report over all programs |
| 3 | Constructors for 4 and 5 where the verifier domain permits; 7 as composition | one gauged or extended candidate reaching a terminal verifier outcome |
| 4 | Free exploration and program proposal quarantine | one reviewed model-proposed program merged as ordinary source |
| 5 | Yield report and allocation controller | first allocation change justified by terminal data |

Phase 1 is the only phase this PRD asks to schedule. It competes with P1-A
and P1-R for main-workflow time; the roadmap owner decides ordering. Phase 1
does not touch any running Z14, R4, or Z5 computation.

## 14. Risks and open questions

- **Vendor naming.** "DeepSeek Harness" brands the platform after one
  provider. Mitigation: provider is a plugin and the manifest records it; the
  ADR should decide whether the package name is `dsh` or something neutral.
- **Verifier domain.** Gauging, extensions, and orbifold produce multiplicity.
  The live qualified verifier is scalar. Those programs will emit
  `UNSUPPORTED: verifier_domain` until a matrix verifier is qualified; that is
  a separate proposition and must not be inferred from this PRD.
- **Constructor mathematics.** Programs 4, 5, 7 and the sandwich half of 6
  require constructors that do not exist. Interfaces can land first; yield
  from these programs is zero until the mathematics lands and is not a DSH
  failure.
- **Contraction pressure.** P1-R is unfinished. DSH adds live sources.
  Mitigation: NFR-1 size cap, S1 runner absorbed rather than duplicated, and
  no new schema families.
- **Hot-plug versus frozen runs.** Resolved by digest binding (7.2); the
  remaining risk is an operator reloading a plugin under a heavy run in the
  same checkout, which the frozen-snapshot rule already forbids.
- **Model-authored code.** Program proposals are executable source from an
  untrusted author. The quarantine path never executes them inside the
  kernel; review happens as with any contribution. If a sandboxed self-test is
  wanted, it is a later, separately reviewed capability.
- **Local Julia absence.** The development machine has no Julia; Julia-gated
  programs are tested through the fake backend and qualified on a Julia host.
- **Sandwich interpretation.** Confirm whether program 6 means stacking only
  or also the SymTFT sandwich.

## 15. Acceptance of this PRD

This PRD is accepted when:

1. the sandwich interpretation and package naming are decided;
2. ADR 0054 is drafted from Sections 3, 6, 7, and 12;
3. `docs/design/agent-harness.md` and the architecture live-owner table are
   amended in the same change as the ADR; and
4. Phase 1 is placed in the roadmap with an explicit relation to P1-A and
   P1-R.

## 16. Nonclaims

This document proposes a proposal-plane host. It does not certify any
category, qualify any verifier, extend the verifier domain, choose a method
share, establish novelty, activate a writer, release a product, or reprioritize
the running Z14, R4, or Z5 work.
