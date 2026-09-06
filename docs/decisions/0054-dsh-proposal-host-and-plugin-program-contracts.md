# 0054 — DSH proposal host and plugin/program contracts

**Status:** proposed draft, 2026-09-06, on branch `dsh-support`; awaiting
human decision. Not accepted. Until acceptance no current owner, gate,
authority, or priority changes, and the sentence in
[the typed proposal interface](../design/agent-harness.md) that no generic
agent scheduler is retained remains in force.

**Builds on:**
[ADR 0019](0019-dual-discovery-coordinates-and-symmetry-lineage.md),
[ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
[ADR 0052](0052-python-first-control-plane-and-native-exact-backend-boundaries.md),
and
[ADR 0053](0053-scientific-mainline-repository-contraction.md)

**Requirements source:** [DSH harness requirements](../design/dsh-harness-prd.md)

## Context

The live proposal surface is one direct, tool-free, fixed-prompt request over
four pointed-V4 matrix codes. Every further proposal method the roadmap
already names — the Z14 LLM arm, GAP-backed cohomology proposals,
literature-informed proposals, category-coordinate ring targets — needs its
own bespoke runner, and none of the physics-inspired constructions that
operate on retained categories (gauging, extensions, stacking, orbifold) is an
executable proposal method at all.

ADR 0051 D2 makes proposal method and mathematical coordinate independent
axes, and D3 requires method allocation to follow terminal verified yield and
cost measured under one downstream chain. That comparison is only
reproducible if every method runs through one host with identical candidate
envelope, run accounting, and firewall. P1-R108 removed the previous generic
agent-profile adapter cluster because nothing consumed it. The lesson taken
here is that a host must land together with a real consumer and stay small,
not that a host is unwanted.

The repository's invariants constrain the shape sharply: one owner per stage,
no second framework, no validity authority for any proposer, no generic
durable supervisor, no hot-patching of a frozen run, fresh external output
roots, source firewalls, and Python-first control. The requirements document
maps each of these to a design response; this record fixes the decisions.

## Decisions

### D1 — A reviewed proposal host is permitted; validity authority is unchanged

The repository may retain one proposal host, DSH, that dispatches model calls
and plugin tools. The prohibition in the typed proposal interface is narrowed
to: no scheduler, subagent, or vendor surface is load-bearing *for validity*.
DSH, every plugin, every program, every session, and every model response is
a method. Methods carry the literal authority
`untrusted_proposal_only_no_verdict_no_writer` and cannot construct a verifier
receipt, identity, retained root, admission, release, writer, or product
state. Completion, verification, identity, and evidence keep their current
owners and semantics.

### D2 — Capability enters a session only through a typed plugin manifest

A plugin is a Python package with a `plugin.json` conforming to
`harness/contracts/dsh-plugin-manifest.v1.schema.json`. The registry computes
a content digest over the manifest and all plugin sources, and refuses to load
a plugin that:

- declares any authority other than the required literal;
- imports a private helper of another live stage or mutates `sys.path`;
- has unmet `requires`; or
- declares a `kind`/`coordinate`/`firewall_class` combination the schema
  forbids.

Stage plugins (`completion`, `verification`, `identity`, `evidence`) are
registrations of existing public entrypoints and contain no logic. Knowledge
and observation plugins are read-only.

### D3 — Hot-plug is session-scoped; runs bind digests

Adding, removing, or reloading a plugin mutates only the session registry. A
run records `{name, version, kind, digest, firewall_class}` for every loaded
plugin before its first tool call. A later tool call whose plugin digest no
longer matches ends the run with the typed terminal state `plugin_drift`. Runs
marked `heavy` copy their loaded plugin sources into the frozen snapshot root
required by the long-computation policy, so a host reboot cannot separate a
run from the code that started it. This preserves the rule that a running
frozen task is never hot-patched.

### D4 — Programs are methods on one declared coordinate

A program plugin declares exactly one coordinate (`category` or `symmetry`),
a frozen parameter space with a finite denominator or explicit budget, an
output completeness profile, and its theorem dependencies. It exposes
`describe`, `propose`, and `materialize`. `propose` may call the provider,
GAP, or Julia only through existing backend owners. A program may never call
verification, identity, or evidence; the run manager routes each candidate
through the public evidence bridge, which is unchanged. Where a program's
constructor is absent or its output leaves the qualified verifier domain, the
candidate outcome is the typed nonresult `unsupported` with a recorded reason,
never a rejection or acceptance.

### D5 — Firewall classes are enforced at run start and recorded

Every plugin declares one of `source_blind`, `literature_informed`,
`external_rows`, or `none`. A proposing run whose loaded set contains an
`external_rows` plugin is refused before any model or tool call; only a
`comparison` run may load one. The run manifest records the program's class
and every loaded class so the firewall is auditable after the fact. This
implements the existing rule that external records never seed a source-blind
proposer.

### D6 — The model provider is a plugin; DeepSeek is the default

Provider plugins implement the OpenAI-compatible chat protocol with JSON
output and function calling, which the current S1 runner already speaks.
Configuration comes only from the uncommitted local environment; no endpoint,
model name, or credential is committed. Each model call produces one
`agent-run@v1` record (existing contract) whose portable path and digest are
listed in the run manifest. A fake provider carries `transport_only: true` and
a run using it can never be reported as real model evidence, per ADR 0051 D3.

### D7 — The run manifest is the accounting unit and is written last

`harness/contracts/dsh-run.v1.schema.json` defines `dsh-run@v1`. It binds
source commit and dirty-tree flag, snapshot root for heavy runs, program and
method label, budget, loaded plugins, ordered model and tool calls, every
emitted candidate with its `theory-candidate@v1` identity, and each
candidate's terminal outcome in the ADR 0051 vocabulary. Scientific,
execution, resume, and standalone authority are all `false`. The manifest is
written last; a run root without one is a failed attempt, is diagnostic only,
and is never reused. Aggregation over completed manifests by
`(program, method)` is the only admissible input to a later allocation
change, and it never reads external answer rows, partial running jobs, or
post-freeze novelty results.

### D8 — Model-proposed programs are quarantined source

Free exploration may write a plugin source, manifest, and self-test under
`program-proposals/` in the run root. The kernel never loads from there. A
human moves it into the repository as ordinary reviewed source with a
lifecycle entry and focused tests; only then is it a plugin. No runtime path
lets a model extend its own tool set.

### D9 — Layout, absorption, and lifecycle

- Kernel: `prototype/autotqft/dsh/` (provider, registry, session, run,
  tools, accounting). Owns no science.
- Shipped provider, stage, knowledge, and observation plugins:
  `prototype/autotqft/dsh/plugins/`.
- Programs: `prototype/autotqft/search/programs/`, because proposal is the
  `search` stage's responsibility.
- Contracts: `harness/contracts/dsh-plugin-manifest.v1.schema.json` and
  `harness/contracts/dsh-run.v1.schema.json`, with one example each under
  `harness/contracts/examples/`. `theory-candidate@v1` and `agent-run@v1` are
  reused, not versioned.
- The direct S1 runner becomes the LLM mode of the finite-symmetry program in
  the same increment the kernel lands. No compatibility wrapper remains.
- Kernel, contracts, and the first program are `live-core`; named experiment
  programs are `claim-scoped`. The architecture live-owner table gains one
  `dsh` row and the `search` row names `search/programs/`.

### D10 — Scheduling

Only Phase 1 of the requirements document is scheduled by this record: the
kernel, both providers, the shipped stage/knowledge/observation plugins, and
the finite-symmetry program absorbing the S1 runner. The roadmap owner places
it relative to P1-A and P1-R. It does not touch any running Z14, R4, or Z5
computation and follows the long-computation policy for any heavy run.

## Open human decisions

1. Whether program 6 means Deligne stacking only or also the SymTFT sandwich.
2. Whether the package keeps the vendor-derived name `dsh` or a neutral one.
   The provider is a plugin either way; the name affects only the module path
   and documentation.

## Execution order

1. Accept or amend this record; fix the two open decisions.
2. Land the two contracts with example documents and their semantic validator
   inside the kernel package.
3. Land the kernel, fake and DeepSeek providers, stage/knowledge/observation
   plugins, and the finite-symmetry program in one increment that deletes the
   standalone S1 runner.
4. Amend the typed proposal interface, architecture live-owner table, install
   and operate commands, lifecycle inventory, and gate entries in the same
   change.
5. Run focused tests, the complete finite-symmetry vertical, privacy scan,
   lifecycle, entry-inventory, and gate-policy checks.
6. When a real provider is configured, run the four-slot calibration through
   DSH and compare its run manifest and retained roots to the standalone
   runner's historical artifacts.

## Completion conditions

Phase 1 is complete when: both contracts validate their examples and are
enforced by the registry and run manager; a fake-provider run produces a
conforming `dsh-run@v1` manifest with digest binding and a demonstrated
`plugin_drift` control; the finite-symmetry program reproduces the standalone
S1 request bytes and response validation; the standalone runner and its test
are deleted; the ordinary development gate passes; and documentation names
`dsh` as the single proposal host.

## Nonclaims

This record permits a proposal host. It does not certify any category,
qualify or extend any verifier, choose a method share, establish novelty,
activate a writer, release a product, add a scheduler with validity
authority, or reprioritize running computations.
