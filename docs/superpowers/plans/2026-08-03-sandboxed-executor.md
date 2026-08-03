# Sandboxed Executor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Docker sandbox for coding-agent sessions (claude-cli + new codex-cli backend) in `harness/system/agent_system.py`, proven by a live breakpoint trial where a sandboxed agent reproduces the Ising category, the repo verifier adjudicates, and the agent corrects from verifier feedback.

**Architecture:** Sandbox is a typed per-kind capability (`sandbox-profile@v1`), orthogonal to backend choice. `harness/system/sandbox.py` materializes `docker run` invocations: read-only `/repo`, fresh `/out`, per-kind persistent `/workspace`, empty env + whitelist, internal-only network behind an allowlisting CONNECT proxy sidecar. No bare-host fallback: sandbox failure = `RUNNER_ERROR`.

**Tech Stack:** Python 3.12 stdlib only (no new deps), Docker CLI (colima on this machine), node:22-bookworm-slim base image, `@anthropic-ai/claude-code@2.1.220`, `@openai/codex@0.146.0`.

**Spec:** docs/superpowers/specs/2026-08-03-sandboxed-executor-design.md

## Global Constraints

- No new Python dependencies; stdlib only (repo pins deps in requirements.txt — do not touch it).
- Commit contracts, never machines: no machine paths, key values, or CRS endpoint assumptions in committed files. Vendor-native defaults; machine-local override via environment (`.autotqft/env.local`).
- Credential values are passed by NAME only (`docker run -e NAME` name-only inheritance). Manifests record env names, hostnames, digests — never values.
- Verdicts never collapse: docker/daemon/image/proxy failure → `RUNNER_ERROR`; budget overrun → `TIMEOUT_BUDGET` (and the container is killed). No silent bare-host fallback anywhere.
- Backend signature is frozen: `(system_prompt, task_prompt, budget_s, tools=(), cwd=None, sandbox=None) -> {"text":..., "model":...}` — the `sandbox` kwarg is the only signature change, accepted by ALL backends (fake/openai-compat raise `RunnerError` if it is not None).
- Artifacts committed to `proposals/` pass the existing `_no_local_paths` scrub.
- All tests runnable via `python harness/system/agent_system_test.py` (repo has no pytest); sandbox tests live in `harness/system/sandbox_test.py` with the same `main()` convention. Docker-gated tests print a VISIBLE `SKIP (docker unavailable)` line, never silently pass.
- English-only committed content and commit messages (privacy scan enforces).

## File Structure

- Create `harness/sandbox/Dockerfile` — pinned image: node + both CLIs + CPython, non-root `agent` user.
- Create `harness/sandbox/build.sh` — builds machine-local image `autotqft-agent`.
- Create `harness/sandbox/egress_proxy.py` — stdlib allowlisting CONNECT proxy (runs INSIDE a container of the same image).
- Create `harness/system/sandbox.py` — profile validation + docker invocation + network/proxy lifecycle + `/out` collection + workspace index digest.
- Create `harness/system/sandbox_test.py` — hermetic unit tests + docker-gated integration tests.
- Modify `harness/system/agent_system.py` — `codex-cli` backend; `sandbox=` kwarg threading in `step()`/`strategic_step()`; `sandbox` block in `agent-run@v1`; blind_production×workspace guard at the `SOURCE_FIREWALL` raise (agent_system.py:1159-1163); sandbox profiles on the three tool-using kinds; new `theory-reproduction-trial` kind.
- Create `prototype/fusion_candidate_check.py` — pure-python candidate category checker (trial adjudicator core; see Task 6).
- Create `harness/sandbox/trial_breakpoint.py` — the breakpoint trial driver (enqueue → step → verdict feedback → observe correction).
- Modify `docs/design/agent-system.md`, `docs/INSTALL_AND_OPERATE.md` — sandbox subsection, docker setup.

---

### Task 1: Sandbox image (Dockerfile + build.sh)

**Files:**
- Create: `harness/sandbox/Dockerfile`
- Create: `harness/sandbox/build.sh`

**Interfaces:**
- Produces: machine-local docker image tagged `autotqft-agent`, containing `claude` and `codex` on PATH, `python3`, non-root user `agent` (uid 1001 — the node base image already owns uid 1000), `HOME=/agenthome`.

- [ ] **Step 1: Write the Dockerfile**

```dockerfile
# harness/sandbox/Dockerfile — the committed contract for the session sandbox image.
# The BUILT image is machine-local (Julia-sysimage pattern); per-run manifests
# record its digest. Both coding-agent CLIs are pinned exactly.
FROM node:22-bookworm-slim

ARG NPM_REGISTRY=https://registry.npmjs.org/
ARG CLAUDE_CODE_VERSION=2.1.220
ARG CODEX_VERSION=0.146.0

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-sympy ca-certificates \
    && rm -rf /var/lib/apt/lists/*
# python3-sympy lets a session run the repo's exact checkers as its own
# scratch tool inside the sandbox; adjudication always reruns them outside.

RUN npm install -g --registry "$NPM_REGISTRY" \
      "@anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}" \
      "@openai/codex@${CODEX_VERSION}" \
    && npm cache clean --force

# Non-root: the CLIs refuse permission-bypass modes as root, and the sandbox
# should not hand out root anyway.
RUN useradd -m -u 1001 -d /agenthome -s /bin/bash agent
USER agent
ENV HOME=/agenthome
WORKDIR /repo
```

- [ ] **Step 2: Write build.sh**

```bash
#!/bin/sh
# Build the machine-local sandbox image. NPM_REGISTRY may be overridden for
# machines behind restricted networks (machine-local concern, never committed).
set -eu
cd "$(dirname "$0")"
docker build \
  ${NPM_REGISTRY:+--build-arg NPM_REGISTRY="$NPM_REGISTRY"} \
  -t autotqft-agent .
docker image inspect autotqft-agent --format 'built autotqft-agent digest={{.Id}}'
```

- [ ] **Step 3: Build and verify**

Run: `chmod +x harness/sandbox/build.sh && ./harness/sandbox/build.sh`
Expected: image builds; final line prints `built autotqft-agent digest=sha256:...`
Then: `docker run --rm autotqft-agent sh -c 'claude --version && codex --version && python3 --version && whoami'`
Expected: `2.1.220 (Claude Code)` / `codex-cli 0.146.0` / `Python 3.x` / `agent`

- [ ] **Step 4: Commit**

```bash
git add harness/sandbox/Dockerfile harness/sandbox/build.sh
git commit -m "Add sandbox image contract (pinned coding-agent CLIs)"
```

---

### Task 2: Egress proxy (`harness/sandbox/egress_proxy.py`)

**Files:**
- Create: `harness/sandbox/egress_proxy.py`

**Interfaces:**
- Produces: `python3 egress_proxy.py --port 3128 --allow host1 --allow host2` — a threaded CONNECT-only proxy. Allowed hosts: exact hostname match. Refusals print one line `REFUSED <host>:<port>` to stderr; allowed tunnels print `TUNNEL <host>:<port>`. Runs inside the `autotqft-agent` image (stdlib only).

- [ ] **Step 1: Write the proxy**

```python
#!/usr/bin/env python3
"""Allowlisting CONNECT proxy for the session sandbox.

Runs as a sidecar container on an internal-only docker network; the session
container's sole outbound route. Only HTTPS CONNECT to exactly-allowlisted
hostnames is tunneled; everything else is refused and logged. Stdlib only.
"""
import argparse, socket, sys, threading

def _log(line):
    sys.stderr.write(line + "\n")
    sys.stderr.flush()

def _refuse(conn, host, port):
    _log("REFUSED %s:%s" % (host, port))
    try:
        conn.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
    finally:
        conn.close()

def _pump(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

def _handle(conn, allowed):
    try:
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = conn.recv(4096)
            if not chunk:
                conn.close(); return
            head += chunk
            if len(head) > 65536:
                conn.close(); return
        line = head.split(b"\r\n", 1)[0].decode("latin-1")
        parts = line.split()
        if len(parts) != 3 or parts[0] != "CONNECT" or ":" not in parts[1]:
            _log("REFUSED non-CONNECT: %s" % line[:120])
            conn.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
            conn.close(); return
        host, port_s = parts[1].rsplit(":", 1)
        if host.lower() not in allowed:
            _refuse(conn, host, port_s); return
        try:
            upstream = socket.create_connection((host, int(port_s)), timeout=30)
        except OSError as e:
            _log("UPSTREAM-FAIL %s:%s %s" % (host, port_s, e))
            conn.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            conn.close(); return
        _log("TUNNEL %s:%s" % (host, port_s))
        conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        t = threading.Thread(target=_pump, args=(upstream, conn), daemon=True)
        t.start()
        _pump(conn, upstream)
    except OSError:
        conn.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3128)
    ap.add_argument("--allow", action="append", default=[])
    args = ap.parse_args()
    allowed = frozenset(h.lower() for h in args.allow)
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", args.port))
    srv.listen(64)
    _log("PROXY-READY port=%d allow=%s" % (args.port, ",".join(sorted(allowed))))
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=_handle, args=(conn, allowed), daemon=True).start()

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Smoke-test on the host**

Run: `python3 harness/sandbox/egress_proxy.py --port 13128 --allow example.com &` then, with
`P=127.0.0.1:13128` (loopback, scheme added by curl's `-x`):
`curl -s -m 10 -x "$P" https://example.com -o /dev/null -w '%{http_code}\n'` (expect `200`) and
`curl -s -m 10 -x "$P" https://example.org -o /dev/null -w '%{http_code}\n'` (expect `000` / curl error 56, proxy printed `REFUSED example.org:443`). Kill the background proxy.

- [ ] **Step 3: Commit**

```bash
git add harness/sandbox/egress_proxy.py
git commit -m "Add allowlisting CONNECT proxy for the session sandbox"
```

---

### Task 3: `harness/system/sandbox.py` (profile + docker invocation)

**Files:**
- Create: `harness/system/sandbox.py`
- Test: `harness/system/sandbox_test.py` (unit half)

**Interfaces:**
- Consumes: docker CLI; `harness/sandbox/egress_proxy.py`; image `autotqft-agent`.
- Produces (exact API used by Task 4):
  - `validate_sandbox_profile(profile: dict) -> dict` — normalizes/validates `sandbox-profile@v1`; raises `ValueError` on unknown keys, non-list `extra_egress`, non-bool `workspace`, bad `limits`.
  - `run_sandboxed(argv, *, stdin_text, budget_s, repo_root, run_dir, profile, plumbing_hosts, plumbing_env, work_root, kind_name) -> {"stdout": str, "stderr": str, "exit": int, "sandbox_record": dict}` — full lifecycle: internal network + proxy sidecar + session container, kill-on-timeout (raises `subprocess.TimeoutExpired` AFTER cleanup), `/out` collected into `<run_dir>/out/`, proxy log into `<run_dir>/egress.log`, workspace at `<work_root>/agent_workspaces/<kind_name>/` when `profile["workspace"]`.
  - `sandbox_record` dict keys: `schema:"sandbox-run@v1"`, `image_digest`, `plumbing_hosts`, `extra_egress`, `resolved_allowlist`, `env_names` (sorted, names only), `workspace` (kind name or `None`), `workspace_index_sha256` (or `None`), `limits`.
  - `SandboxUnavailable(RunnerError-compatible message str)` — raised when docker/daemon/image/proxy is missing or broken; caller maps it to `RUNNER_ERROR`.
- Container layout produced: `/repo` ro-mount of `repo_root`, `/out` rw-mount of `<run_dir>/out`, `/workspace` rw-mount (only if `profile["workspace"]`), env = whitelist only, `HTTP_PROXY`/`HTTPS_PROXY` → proxy sidecar, `--network` internal-only.

Key implementation points (the engineer writes the module around these):

```python
PROFILE_SCHEMA = "sandbox-profile@v1"
_PROFILE_KEYS = {"image", "extra_egress", "workspace", "env_whitelist", "limits"}
_LIMIT_KEYS = {"mem_gb", "cpus", "pids"}
_DEFAULT_LIMITS = {"mem_gb": 4, "cpus": 2, "pids": 512}

def validate_sandbox_profile(profile):
    # unknown keys -> ValueError; defaults: image="autotqft-agent",
    # extra_egress=[], workspace=False, env_whitelist=[], limits=_DEFAULT_LIMITS
    ...

def _docker(*argv, timeout=60):
    # subprocess.run(["docker", *argv], capture_output=True, text=True, timeout=timeout)
    # nonzero exit -> SandboxUnavailable with stderr tail
    ...

def _image_digest(image):
    # docker image inspect --format {{.Id}}; missing image -> SandboxUnavailable
    # ("image not built; run harness/sandbox/build.sh") — never an implicit build.
    ...

def run_sandboxed(argv, *, stdin_text, budget_s, repo_root, run_dir, profile,
                  plumbing_hosts, plumbing_env, work_root, kind_name):
    # names: net = "atqft-sbx-net-<runid>", proxy = "atqft-sbx-proxy-<runid>",
    #        sess = "atqft-sbx-sess-<runid>"  (runid = basename(run_dir))
    # 1. digest = _image_digest(profile["image"])
    # 2. docker network create --internal <net>
    # 3. proxy: docker run -d --name <proxy> --network <net> -v <abs egress_proxy.py>:/proxy.py:ro
    #      <image> python3 /proxy.py --port 3128 --allow <each resolved host>
    #    then docker network connect bridge <proxy>   (outbound leg)
    #    wait for "PROXY-READY" in docker logs (poll <=5s) else SandboxUnavailable
    # 4. session: docker run --rm --name <sess> --network <net>
    #      -v <repo_root>:/repo:ro -v <run_dir>/out:/out -v <ws>:/workspace (opt)
    #      --env-file /dev/null  IS WRONG — instead: pass ONLY:
    #      -e HTTP_PROXY=http://<proxy>:3128 -e HTTPS_PROXY=http://<proxy>:3128
    #      -e NO_PROXY=localhost,127.0.0.1 -e HOME=/agenthome
    #      + [-e NAME for NAME in sorted(set(plumbing_env) | set(profile["env_whitelist"]))
    #         if os.environ.get(NAME)]        # name-only: value never in argv
    #      --memory <mem_gb>g --cpus <cpus> --pids-limit <pids>
    #      -i -w /repo <digest> <argv...>
    #    subprocess.run(..., input=stdin_text, capture_output=True, text=True,
    #                   timeout=None if budget_s == 0 else budget_s)
    # 5. finally: docker rm -f <sess> <proxy>; docker network rm <net>;
    #    write docker logs <proxy> -> <run_dir>/egress.log (before rm)
    # 6. on TimeoutExpired: cleanup, then raise TimeoutExpired (caller maps to TIMEOUT_BUDGET)
    # 7. workspace_index_sha256 = sha256 of "\n".join(sorted("%s %d %d" % (relpath, size, mtime)))
    ...
```

Note `--rm` + explicit `docker rm -f` in `finally` is belt-and-braces on abnormal exits; `docker rm -f` on an already-gone container is ignored (exit tolerated in cleanup only).

- [ ] **Step 1: Write hermetic unit tests first** (`sandbox_test.py`, functions `profile_validation_test()` and `docker_args_test()`): valid minimal profile normalizes with defaults; unknown key raises; `workspace: "yes"` (non-bool) raises; the materialized `docker run` argv (factor arg-building into a pure function `_session_run_args(...)` so it is testable without docker) contains `/repo:ro`, no `-e NAME=VALUE` forms for whitelisted names (name-only), `--pids-limit`, and the digest not the tag.
- [ ] **Step 2: Run tests, verify they fail** (`python harness/system/sandbox_test.py` — module not yet written / functions missing).
- [ ] **Step 3: Implement `sandbox.py`** per the interface block above.
- [ ] **Step 4: Run unit tests, verify pass.**
- [ ] **Step 5: Commit** (`git add harness/system/sandbox.py harness/system/sandbox_test.py && git commit -m "Add sandbox runner: profile validation and docker materialization"`).

---

### Task 4: Docker-gated integration tests for the sandbox runner

**Files:**
- Modify: `harness/system/sandbox_test.py` (integration half)

**Interfaces:**
- Consumes: `run_sandboxed` from Task 3, built image from Task 1.

Gate helper: `_docker_ready()` returns False (and the suite prints `SKIP (docker unavailable): <reason>` visibly) when docker or the image is missing. CI/machines without docker skip loudly, never silently.

- [ ] **Step 1: Write integration tests** — one `integration_test()` that, gated, runs `run_sandboxed` with tiny `sh -c` argv against a temp repo dir and asserts:
  (a) `touch /repo/x` exits nonzero (read-only mount);
  (b) with `plumbing_hosts=["example.com"]`, `python3 - <<connect to proxy for example.org>>` is refused (egress.log contains `REFUSED example.org:443`) while `example.com` yields `TUNNEL`;
  (c) a file written to `/out/artifact.txt` appears under `<run_dir>/out/`;
  (d) `workspace: true` — first run writes `/workspace/note.txt`, second run reads it back (persistence), and `sandbox_record["workspace_index_sha256"]` changes between runs;
  (e) `env` inside the container contains exactly the passed names + the proxy/HOME plumbing (run `env` and diff against expectation);
  (f) budget: `budget_s=3` with `sleep 30` raises `TimeoutExpired` and no container named `atqft-sbx-*` survives (`docker ps -a` check).
- [ ] **Step 2: Run: `python harness/system/sandbox_test.py`** — expected: unit tests pass, integration asserts (a)-(f) pass on this machine (docker present).
- [ ] **Step 3: Commit** (`git commit -m "Add docker-gated sandbox integration tests"`).

---

### Task 5: agent_system wiring (codex-cli backend, sandbox threading, firewall, migration)

**Files:**
- Modify: `harness/system/agent_system.py`
  - backends block (lines ~119-176), `step()` (~2611-2746), `strategic_step()` worker call (~2912), `_strategic_action_record` firewall (~1159-1163), kind registry (~239-340), agent-run manifest keys (~2693-2700)
- Test: `harness/system/agent_system_test.py` (extend `main()`)

**Interfaces:**
- Consumes: `sandbox.validate_sandbox_profile`, `sandbox.run_sandboxed`, `sandbox.SandboxUnavailable`.
- Produces:
  - `BACKENDS["codex-cli"]` — `_run_codex_cli(system_prompt, task_prompt, budget_s, tools=(), cwd=None, sandbox=None)`; refuses `sandbox is None` with `RunnerError` ("codex-cli only runs sandboxed").
  - All backends gain the `sandbox=None` kwarg; `fake`/`openai-compat` raise `RunnerError` when it is not None.
  - `_run_claude_cli` with `sandbox`: `run_sandboxed(["claude","-p","--output-format","text","--append-system-prompt",system_prompt, "--dangerously-skip-permissions"] (+ ["--allowedTools", ...] when tools), stdin_text=task_prompt, plumbing_hosts=[host of $ANTHROPIC_BASE_URL or "api.anthropic.com"], plumbing_env=["ANTHROPIC_API_KEY","ANTHROPIC_AUTH_TOKEN","ANTHROPIC_BASE_URL","AUTOTQFT_AGENT_MODEL"], ...)`; nonzero exit → `RunnerError` with stderr tail; `SandboxUnavailable` → `RunnerError`.
  - `_run_codex_cli` sandboxed: argv `["codex","exec","--sandbox","danger-full-access","--skip-git-repo-check","-C","/repo","--output-last-message","/out/.codex_last_message.txt","-"]` with stdin = system_prompt + "\n\n" + task_prompt (codex has no separate system-prompt channel; the combined text is what `prompt_sha256` covers). After the run, read `<run_dir>/out/.codex_last_message.txt` as `res["text"]` and DELETE it from the collected out dir (it is transport, not artifact). Missing file → `RunnerError`. `plumbing_hosts=[host of $AUTOTQFT_CODEX_BASE_URL or "api.openai.com"]`, `plumbing_env=["OPENAI_API_KEY","AUTOTQFT_CODEX_BASE_URL","AUTOTQFT_CODEX_MODEL"]`. When `AUTOTQFT_CODEX_BASE_URL` is set, also write a minimal generated `config.toml` into `<run_dir>/codex-home/` mounted at `/agenthome/.codex` (ro): `model_provider="custom"` + `[model_providers.custom] base_url=... wire_api="responses" requires_openai_auth=true` (+ `model` when `AUTOTQFT_CODEX_MODEL` set). Vendor-native default: no config generated, codex uses `OPENAI_API_KEY` natively.
  - `step()` threads `sandbox=`: `kind.get("sandbox")` (validated at registry construction time by `validate_sandbox_profile`) is passed to the backend call; `SandboxUnavailable` → `RUNNER_ERROR` verdict path. The `sandbox_record` returned via the backend result (`res["sandbox_record"]`, present only for sandboxed runs) is embedded in the agent-run manifest as key `"sandbox"`, and in `run_dir/run.json`.
  - Firewall: in `_strategic_action_record` beside the existing `SOURCE_FIREWALL` raise: `if source_mode == "blind_production" and kind.get("sandbox", {}).get("workspace"): raise ValueError("SOURCE_FIREWALL: blind production cannot use a persistent workspace")`.
  - Migration: `audit-claims`, `audit-docs-consistency`, `algorithm-proposal` entries gain `"sandbox": {"extra_egress": [], "workspace": False}`. `propose-lattice-model` (tool-free) stays unsandboxed. Registry-time rule: any kind with nonempty `tools` and no `sandbox` → `ValueError` at construction (fail early, not at run time).

- [ ] **Step 1: Write failing tests** in `agent_system_test.py` `main()`: (i) registry rule — constructing `AgentSystem` after injecting a tool-kind without sandbox raises; (ii) `BACKENDS["fake"]` with `sandbox={"workspace":False}` raises RunnerError mapped to `RUNNER_ERROR` verdict by `step()`; (iii) manifest gains `"sandbox"` key when the (patched) fake backend returns a `sandbox_record`; (iv) blind_production + workspace kind is a `CONTROL_GUARD:` skip in `main_agent_state()` (reuse the existing external-var test pattern at test:242-310).
- [ ] **Step 2: Run, verify the new tests fail.**
- [ ] **Step 3: Implement** the wiring per the Produces block.
- [ ] **Step 4: Run `python harness/system/agent_system_test.py` — all old + new tests pass.**
- [ ] **Step 5: Live single-session smoke** (this machine): `python -c` driver calling `_run_claude_cli("Reply with exactly OK.", "ping", 300, sandbox=validated_minimal_profile)` → expect `res["text"].strip() == "OK"`-ish; same for `_run_codex_cli`. This proves CRS creds pass by name and the proxy allowlists the relay host.
- [ ] **Step 6: Commit** (`git commit -m "Wire sandbox into executor: codex-cli backend, per-kind profiles, firewall"`).

---

### Task 6: Trial kinds + verifier adjudicator (in `agent_system.py`)

**Files:**
- Modify: `harness/system/agent_system.py` (kind registry; new prompt builder + adjudicator methods)
- Test: `harness/system/agent_system_test.py` (extend `main()`)

**Interfaces:**
- Consumes: `prototype/verify_based_ring.py`, `prototype/verify_fusion_category.py`,
  `prototype/verify_braided.py` — each exposes `check(spec) -> {"outcome", "profile",
  "checker", "predicate", "detail"}`; outcomes `PROVED|DISPROVED|INPUT_INVALID|
  INPUT_INCOMPLETE|UNSUPPORTED|UNRESOLVED`. Import via `sys.path` entry for
  `<root>/prototype` (agent_system.py already imports prototype modules this way for
  lattice_contracts — follow the same pattern).
- Produces: two registered kinds and their methods:

```python
"theory-reproduction-trial": {
    "profile": "proposer", "prompt": self._prompt_theory_reproduction,
    "adjudicate": self._adjudicate_theory_reproduction,
    "dest": os.path.join("proposals", "trials"),
    "slug_key": "target", "tools": (), "budget_s": 1800, "max_attempts": 3,
    "sandbox": {"extra_egress": [], "workspace": False},
},
"theory-reproduction-trial-assisted": {
    "profile": "proposer", "prompt": self._prompt_theory_reproduction,
    "adjudicate": self._adjudicate_theory_reproduction,
    "dest": os.path.join("proposals", "trials"),
    "slug_key": "target", "tools": ("Bash", "Read"), "budget_s": 3600,
    "max_attempts": 3,
    "sandbox": {"extra_egress": [], "workspace": True},
},
```

The plain kind is pure emission (no tools — the model cannot read the committed Ising
fixture, so reproduction is genuine). The assisted kind may read the repo and run the
committed checkers inside the sandbox to self-check before answering (legitimate: its
targets have no committed fixture), and keeps a persistent workspace.

- `_prompt_theory_reproduction(self, task, directive, kind)`:
  - `target = directive["params"]["target"]`; targets registry (a module-level dict
    `_TRIAL_TARGETS`): `"ising"` → "the Ising modular category: three simple objects
    1, psi (fermion), sigma (Ising anyon); sigma x sigma = 1 + psi, sigma x psi =
    sigma, psi x psi = 1", `"su2_level3"` → "the su(2) level-3 premodular/braided
    category (rank 4, labels j=0,1/2,1,3/2; standard quantum-group conventions)".
  - The prompt states the EXACT document contract (from verify_based_ring.py:23-39 and
    the convention block of verify_fusion_category.py:9-18): schema_version
    `"BraidedFusionCategoryPresentationSpec@v1-draft"`, convention_version
    `"autotqft-braided-conventions@v0-draft"`, keys `basis_labels`, `unit_label`,
    `dual`, `fusion_coefficients` (list of `{"a","b","c","n"}`), `f_symbols` (map
    `"a|b|c|d|e|f"` → exact expression STRING, `[F^{abc}_d]_{ef}` convention; every
    all-non-unit allowed channel present; no floats), `r_symbols` (map `"a|b|c"` →
    exact string, `R^{ab}_c`). Emit exactly ONE JSON document, nothing else. State:
    "the committed exact verifier, not you, decides; PROVED is the only acceptance."
  - Feedback loop = the existing retry path: the builder scans `task.get("notes", [])`
    for lines containing `"TRIAL-VERDICT:"` and appends the LAST one to the prompt
    under "Your previous attempt failed verification:". (Check how step() writes fail
    notes — system-scout: task returns to `queued` with a fail note; ensure the
    adjudicator's ValueError message is a single compact line so it survives into the
    note; if step()'s fail note does not carry the ValueError text, extend the fail
    note to include it — that is a one-line change in step()'s non-accepted branch.)
- `_adjudicate_theory_reproduction(self, text, kind, directive)`:
  - `spec = _extract_json(text)`; run the checker LADDER: `verify_based_ring.check`
    → if PROVED, `verify_fusion_category.check` → if PROVED, `verify_braided.check`
    (each on the same spec doc — the checkers layer). Final outcome must be `PROVED`.
  - Non-PROVED → `raise ValueError("TRIAL-VERDICT: %s %s %s: %s" % (outcome,
    checker, predicate, detail-first-200-chars))` → step() maps to REJECTED_CONTRACT.
  - PROVED → return wrapper doc (the spec itself stays verifier-pristine; the wrapper
    is what lands in proposals/trials/):
    `({"schema": "theory-reproduction-trial@v1", "target": target,
       "claim_profile": "braided", "spec": spec,
       "verifier": {"outcome": "PROVED", "checker": ..., "profile": ...}},
      "verify_braided.check")`.
  - The adjudicator never inspects mathematical content itself — the committed
    checkers issue the verdict (constitution rule 8).

- [ ] **Step 1: Write failing tests** in agent_system_test.py: (i) adjudicator with the
  committed fixture text `json.dumps(json.load(open("prototype/fixtures/braided/ising.json")))`
  → ACCEPTED wrapper with `verifier.outcome == "PROVED"`; (ii) adjudicator with that
  fixture's `r_symbols["sigma|sigma|1"]` flipped to `"exp(I*pi/8)"` → ValueError whose
  message starts `TRIAL-VERDICT:` and names the hexagon/braided checker; (iii) a full
  `step()` on a fake backend emitting the broken spec leaves the task queued with a
  note containing `TRIAL-VERDICT:`, and the NEXT `_prompt_theory_reproduction` output
  contains that verdict line (feedback loop closed, hermetic — no docker, no LLM).
- [ ] **Step 2: Run, verify the new tests fail.**
- [ ] **Step 3: Implement** (`_TRIAL_TARGETS`, both kinds, builder, adjudicator, and the
  fail-note extension if step() needs it).
- [ ] **Step 4: Run `python harness/system/agent_system_test.py` — all green.**
- [ ] **Step 5: Commit** (`git commit -m "Add theory-reproduction trial kinds adjudicated by the exact checkers"`).

---

### Task 7: Breakpoint trial driver + live trials

**Files:**
- Create: `harness/sandbox/trial_breakpoint.py`

**Interfaces:**
- Consumes: `scripts/task_ledger.py` CLI (task add + exec note), `AgentSystem.step`,
  the kinds from Task 6, built image from Task 1.
- Produces: `python harness/sandbox/trial_breakpoint.py --backend claude-cli|codex-cli
  --target ising|su2_level3 [--assisted] [--inject-wrong] [--attempts N]`
  - enqueues one ledger task with `exec: {"kind": <trial kind>, "params": {"target": ...}}`
    (ledger writes via the committed CLI only);
  - drives `AgentSystem().step(backend=..., task_id=...)` up to N attempts, printing per
    attempt: verdict, adjudicator, the TRIAL-VERDICT feedback line (if any), artifact
    path on acceptance, and the sandbox record summary (image digest, allowlist,
    egress log tail);
  - `--inject-wrong`: attempt 1 runs on the `fake` backend fed a deliberately broken
    Ising spec (the committed fixture with one R-symbol sign-flipped, written to a temp
    file, `AUTOTQFT_AGENT_FAKE_OUTPUT` set) so the REJECTED→feedback→correction path is
    demonstrated deterministically; attempts 2+ run on the real requested backend WITH
    the injected failure's verdict in the prompt. This is a driver-level test control,
    not new executor machinery.
  - exits 0 only if the final attempt is ACCEPTED; prints a one-block summary
    (breakpoint report) either way.

- [ ] **Step 1: Write the driver** (argument parsing, ledger enqueue via subprocess to
  `scripts/task_ledger.py add`/`note`, the attempt loop, the summary block; no direct
  ledger-file writes anywhere).
- [ ] **Step 2: Hermetic dry-run** — `--inject-wrong --attempts 1` variant plus fake
  backend for attempt 2 (`--backend fake` accepted for testing): full REJECTED →
  feedback → ACCEPTED cycle with zero docker/LLM. Verify artifact lands in
  `proposals/trials/` and the run manifest carries no `sandbox` block (fake).
- [ ] **Step 3: LIVE breakpoint trial 1 (the user's test 1a):**
  `python harness/sandbox/trial_breakpoint.py --backend claude-cli --target ising`
  Expected: sandboxed claude session (CRS relay through the proxy) emits an Ising
  PresentationSpec; verifier adjudicates; if attempt 1 is REJECTED the next attempt
  shows the feedback line and corrects. Record: verdict sequence, egress log (must
  show ONLY the relay host tunneled), artifact path.
- [ ] **Step 4: LIVE breakpoint trial 1b (forced correction):** same but
  `--inject-wrong` — demonstrates the correction loop even if the model nails Ising
  first try.
- [ ] **Step 5: LIVE breakpoint trial 2 (harder target):**
  `--backend claude-cli --target su2_level3 --assisted` — rank-4 su(2)_3; the agent may
  self-check with the repo's committed checkers inside the sandbox and use its
  persistent workspace across attempts. Then repeat the ising trial with
  `--backend codex-cli` (proves the second CLI end-to-end).
- [ ] **Step 6: Commit the driver** (`git commit -m "Add breakpoint trial driver for sandboxed theory reproduction"`).

---

### Task 8: Docs + suites

**Files:**
- Modify: `docs/design/agent-system.md` (sessions section), `docs/INSTALL_AND_OPERATE.md` (docker setup), spec status line.

- [ ] **Step 1:** Add a "Sandboxed sessions" subsection to agent-system.md (profile shape, mounts, egress, workspace trust class, fail-closed table) and docker/colima setup + `build.sh` to INSTALL_AND_OPERATE.md, including the machine-local `NPM_REGISTRY`/registry-mirror note and the env names (`AUTOTQFT_CODEX_BASE_URL`, `AUTOTQFT_CODEX_MODEL`).
- [ ] **Step 2:** `./scripts/prepush_suites.sh` — all green (includes privacy scan; committed files are English-only, no machine paths).
- [ ] **Step 3: Commit** (`git commit -m "Document sandboxed sessions and docker setup"`).
