# Sandboxed executor backend for AI sessions — design spec

Date: 2026-08-03. Status: approved design, pre-implementation.
Owner docs after implementation: docs/design/agent-system.md (executor backends
section) gains a sandbox subsection; this spec is the design record.

## Problem

Agent sessions today run `claude -p` directly on the host from the repo root
(`harness/system/agent_system.py`, `_run_claude_cli`). The only session-level
restriction is the honor-system `--allowedTools` flag: a kind granted `Bash`
has unrestricted host access. The source firewalls (the seven external-source
variables, `KB_DIR` removal) are enforced by unsetting variables in the parent
environment — a blacklist a tool-using or networked session could route
around. Planned usage (web-research agents, untrusted generated-code trials,
tool-rich sessions, artifact-producing pipelines) requires network and
writable scratch, which the bare-host model cannot grant safely.

## Decision

Add an OS-level sandbox (Docker) as a **typed capability of a task kind**,
orthogonal to the backend choice. One mechanism, no bare-host fallback: a
sandbox-declaring kind either runs sandboxed or fails with `RUNNER_ERROR`
(an operational state, per the no-verdict-collapse invariant).

Supported sandboxed backends are exactly the two coding-agent CLIs:
`claude-cli` (headless `claude -p`, existing) and `codex-cli` (headless
`codex exec`, a new backend registered alongside it). There is no generic
LLM-endpoint plumbing in the sandbox — the `openai-compat` backend stays
outside it (tool-free, text-only, a bare HTTP call from the parent), and
`AUTOTQFT_AGENT_ENDPOINT` plays no role in sandboxed sessions.

This converts three existing honor-system contracts into mechanical ones:

1. `--allowedTools` gains a real wall — the repo mount is read-only, so even a
   rogue `Bash` session cannot touch `kb/`, `rings/`, the ledger, or `.git`.
2. The environment blacklist becomes a structural whitelist — the container
   starts empty except explicitly declared variable names.
3. Every session capability (network, workspace, limits) is a declared, typed,
   manifest-recorded value (invariant 9: every bound has a semantic type).

## Non-goals

- Sandboxing campaigns, verb kinds, or the loop itself (executor sessions
  only; `sandbox.py` is factored so a later verb could adopt it, but that is
  not built now).
- A portable image artifact (the built image is machine-local; the Dockerfile
  is the committed contract — the Julia-sysimage pattern).
- A general secrets manager, multi-container orchestration, or non-Docker
  runtimes (docker CLI contract; OrbStack/colima work unchanged).

## Components

### sandbox-profile@v1 (registry field)

Each kind registry entry (code, `harness/system/agent_system.py`) may carry:

```
sandbox: {
  image:         "autotqft-agent"            # built from harness/sandbox/Dockerfile
  extra_egress:  []                          # task egress hosts beyond the model API
  workspace:     true | false                # per-kind persistent /workspace
  env_whitelist: ["ANTHROPIC_API_KEY", ...]  # names only; container env otherwise EMPTY
  limits:        {mem_gb, cpus, pids}        # operational stops from the kind budget
}
```

The agent CLI's own API channel is not a task capability — it is required
plumbing for the session. Each sandboxed backend pins its plumbing hosts in
code beside the backend (`claude-cli` → the Anthropic API host; `codex-cli`
→ the OpenAI/ChatGPT API hosts its pinned CLI version requires); those are
always allowlisted, and `extra_egress` declares only the task's own egress
(`[]` = the backend's API and nothing else).

Absent `sandbox` = today's behavior, permitted only for tool-free text-only
kinds; a kind with a nonempty tool set and no sandbox profile is a
registration error once migration (below) lands.

### codex-cli backend

A second command-running backend in `BACKENDS`: headless `codex exec` with
the same interface (`system prompt + task prompt + budget -> text`). Like
`claude-cli` it is zero-trust plumbing; unlike `openai-compat` it supports
tool-using sessions and therefore only ever runs sandboxed (a codex-cli
session without a sandbox profile is a registration error from the start —
it never inherits the bare-host legacy).

### harness/system/sandbox.py

~150 lines: materializes `docker run` arguments from a profile — image (by
name, digest resolved and recorded at run time), internal network, mounts,
`--env` whitelist, `--memory/--cpus/--pids-limit`, workdir `/repo`. Pure
argument construction is unit-testable without Docker.

### Mounts

| Mount        | Mode | Lifetime            | Purpose                              |
|--------------|------|---------------------|--------------------------------------|
| `/repo`      | ro   | per run             | worktree the agent reads             |
| `/out`       | rw   | fresh per run       | the ONLY exit path for artifacts     |
| `/workspace` | rw   | persistent per kind | agent notebook (untrusted scratch)   |

After exit the executor copies `/out` into
`$AUTOTQFT_WORK/agent_runs/<run_id>/out/`; adjudication reads from there;
accepted artifacts land in `proposals/` exactly as today.

### Persistent workspace

- Location: `$AUTOTQFT_WORK/agent_workspaces/<kind>/` (machine-local, never
  committed). Keyed **per task kind**: retries and sibling tasks of one kind
  share memory of what was already tried.
- Trust class: untrusted scratch, structurally incapable of becoming
  canonical — validators and adjudicators never read it; nothing is promoted
  from it; anything load-bearing exits through `/out` → adjudication →
  `proposals/`.
- Firewall: `workspace` is a typed capability. Kinds eligible under
  `blind_production` source mode may not declare one; the kernel's pre-lease
  recheck fails closed on it. No scrubbing or "cleaned" workspaces —
  production simply lacks the capability.

### Network egress

One uniform mechanism for every sandboxed session:

- The executor starts an allowlisting CONNECT proxy sidecar (committed
  ~100-line Python script under `harness/sandbox/`) on an internal-only
  Docker network (no direct outbound route); the session container's sole
  route is `HTTPS_PROXY` → sidecar; non-allowlisted hosts are refused and
  logged.
- The allowlist is always: the running backend's pinned plumbing hosts
  (Anthropic API for `claude-cli`; OpenAI/ChatGPT API for `codex-cli`) plus
  the kind's declared `extra_egress` hosts. `extra_egress: []` — the default
  and the migration value — means the session can reach its own agent API
  and nothing else.
- The resolved allowlist and the proxy refusal log land in the run record.

### Image

`harness/sandbox/Dockerfile` (committed): pins node + the two coding-agent
CLIs at exact npm versions (`@anthropic-ai/claude-code`, `@openai/codex`)
+ CPython. One image serves both backends. A small build script
(`harness/sandbox/build.sh`) builds the machine-local image. The per-run
manifest records the image digest; a missing/unbuilt image is `RUNNER_ERROR`,
never an implicit build or bare-host run.

## Recording

`agent-run@v1` gains a `sandbox` block: image digest, declared `extra_egress`
+ resolved allowlist, mount spec, env whitelist **names** (never values),
workspace key + post-run index digest (sha256 over the sorted
(path, size, mtime) list — cheap, audit-grade evidence of what state the
agent saw). Manifests keep the existing rule: run ids and repo-relative
paths only, no machine-local absolute paths.

## Error handling (fail-closed, no fallbacks)

| Condition                                   | Outcome        |
|---------------------------------------------|----------------|
| docker CLI missing / daemon down            | `RUNNER_ERROR` |
| image not built or digest unresolvable      | `RUNNER_ERROR` |
| proxy sidecar fails to start                | `RUNNER_ERROR` |
| session exceeds budget                      | `TIMEOUT_BUDGET` (container killed) |
| container OOM / pids limit                  | `RUNNER_ERROR` with the limit named |
| blind_production kind declares workspace or external-source env name | fail-closed at pre-lease recheck |

`RUNNER_ERROR`/`TIMEOUT_BUDGET` remain operational states — never acceptance,
refutation, or a lowered evidence bar. Existing supervision (retry budgets,
two-consecutive-RUNNER_ERROR loop abort, gate escalation) applies unchanged.

## Testing

- Hermetic unit tests: profile → `docker run` argument materialization;
  registration-time validation (tool kinds require sandbox post-migration;
  blind_production × workspace rejected).
- Gated integration test (visible skip when `docker` absent): one trivial
  sandboxed session asserting (a) write to `/repo` fails, (b) non-allowlisted
  egress refused, (c) `/out` artifact harvested, (d) `/workspace` persists
  across two runs, (e) container env contains exactly the whitelist.
- New backend: hermetic unit tests for `codex-cli` command construction and
  its sandbox-required registration rule.
- Existing agent_system tests unchanged; the `fake` backend never sandboxes.

## Migration

Same change: `claims-audit`, `docs-consistency`, `algorithm-proposal` get
`sandbox: {extra_egress: [], workspace: false}` — they only read the repo, so
this immediately retires bare-host `Bash` at zero cost. Networked /
artifact-producing kinds (web-research, generated-code trials) arrive later
as ordinary kind registrations, each declaring its typed egress and, where
useful, `workspace: true`.

## Alternatives considered

- **Dedicated docker backend** (`claude-cli-docker` in `BACKENDS`): conflates
  the plumbing axis with the isolation axis; every future backend needs a
  docker twin; kinds could silently select the unsandboxed sibling. Rejected.
- **Long-lived exec-into sidecar**: faster session start but stateful —
  cross-session contamination, cleanup and restart machinery; start-up cost
  (~1–2 s) is noise against LLM session length. Rejected.
- **Whole loop in a devcontainer**: heaviest; conflicts with machine-local
  Julia sysimage fingerprinting and machine-local state. Rejected.
