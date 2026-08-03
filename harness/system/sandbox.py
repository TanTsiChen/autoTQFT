"""sandbox: the OS-level wall around an executor session (docs/design/agent-system.md).

A sandbox is a typed capability of a task kind (`sandbox-profile@v1`), orthogonal to the
backend choice.  This module turns a validated profile into a concrete `docker run`
invocation and owns the full per-run lifecycle: an internal-only docker network, an
allowlisting CONNECT proxy sidecar (the session's sole outbound route), and the session
container itself with a read-only `/repo`, a fresh `/out`, an optional per-kind persistent
`/workspace`, an empty environment except a name-only credential whitelist, and operational
memory/cpu/pids stops.  There is no bare-host fallback: a missing docker CLI, daemon,
image, or proxy is `SandboxUnavailable`, which the caller maps to the operational
`RUNNER_ERROR` verdict (never acceptance or refutation).

Every bound the session sees is a declared, manifest-recorded value: `sandbox_record`
holds the resolved image digest, the resolved egress allowlist, the credential whitelist
NAMES (never their values), and a cheap post-run workspace index digest.  Credentials cross
by name only -- `docker run -e NAME` -- so no secret value ever appears in an argv or a
manifest.  Stdlib only; no new dependencies.
"""
import hashlib
import os
import subprocess
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_SANDBOX_DIR = os.path.join(os.path.dirname(_HERE), "sandbox")
_EGRESS_PROXY = os.path.join(_SANDBOX_DIR, "egress_proxy.py")

PROFILE_SCHEMA = "sandbox-profile@v1"
SANDBOX_RUN_SCHEMA = "sandbox-run@v1"
_PROFILE_KEYS = {"image", "extra_egress", "workspace", "env_whitelist", "limits"}
_LIMIT_KEYS = {"mem_gb", "cpus", "pids"}
_DEFAULT_LIMITS = {"mem_gb": 4, "cpus": 2, "pids": 512}
_PROXY_PORT = 3128
_PROXY_READY_TIMEOUT_S = 5.0


class SandboxUnavailable(Exception):
    """The sandbox could not be established (docker/daemon/image/proxy missing or broken).

    Purely operational: the caller maps it to RUNNER_ERROR.  It is never a statement about
    the task's scientific content and never authorizes a bare-host fallback.
    """


def validate_sandbox_profile(profile):
    """Normalize a `sandbox-profile@v1` mapping, filling defaults and failing closed.

    Unknown keys, a non-list `extra_egress`/`env_whitelist`, a non-bool `workspace`, or a
    malformed `limits` block all raise ValueError -- an unrecognized capability is never
    silently dropped.
    """
    if not isinstance(profile, dict):
        raise ValueError("sandbox profile must be a mapping")
    unknown = set(profile) - _PROFILE_KEYS
    if unknown:
        raise ValueError("unknown sandbox profile keys: %s" % ", ".join(sorted(unknown)))

    image = profile.get("image", "autotqft-agent")
    if not isinstance(image, str) or not image:
        raise ValueError("sandbox image must be a non-empty string")

    extra_egress = profile.get("extra_egress", [])
    if not isinstance(extra_egress, list) or not all(
            isinstance(h, str) for h in extra_egress):
        raise ValueError("extra_egress must be a list of hostname strings")

    env_whitelist = profile.get("env_whitelist", [])
    if not isinstance(env_whitelist, list) or not all(
            isinstance(n, str) for n in env_whitelist):
        raise ValueError("env_whitelist must be a list of variable-name strings")

    workspace = profile.get("workspace", False)
    if not isinstance(workspace, bool):
        raise ValueError("workspace must be a bool (typed capability, not a truthy value)")

    limits = dict(_DEFAULT_LIMITS)
    given = profile.get("limits", {})
    if not isinstance(given, dict):
        raise ValueError("limits must be a mapping of mem_gb/cpus/pids")
    unknown_limits = set(given) - _LIMIT_KEYS
    if unknown_limits:
        raise ValueError("unknown limit keys: %s" % ", ".join(sorted(unknown_limits)))
    for key, value in given.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise ValueError("limit %s must be a positive number" % key)
    limits.update(given)

    return {
        "image": image,
        "extra_egress": list(extra_egress),
        "workspace": workspace,
        "env_whitelist": list(env_whitelist),
        "limits": limits,
    }


def _session_run_args(*, sess_name, net_name, proxy_name, repo_root, out_dir,
                      workspace_dir, env_names, limits, digest, argv, extra_ro_mounts=()):
    """Materialize the session `docker run` argv (pure; unit-testable without docker).

    `env_names` are inherited BY NAME (`-e NAME`), so no credential value is ever placed in
    the argv.  `digest` -- not a mutable tag -- selects the image, and `argv` follows it.
    `extra_ro_mounts` is an ordered list of (host_path, container_path) read-only mounts a
    backend needs (e.g. a generated codex provider config); each is bind-mounted `:ro`.
    """
    args = ["run", "--rm", "--name", sess_name, "--network", net_name,
            "-v", "%s:/repo:ro" % repo_root,
            "-v", "%s:/out" % out_dir]
    if workspace_dir is not None:
        args += ["-v", "%s:/workspace" % workspace_dir]
    for host_path, container_path in extra_ro_mounts:
        args += ["-v", "%s:%s:ro" % (host_path, container_path)]
    proxy_url = "http://%s:%d" % (proxy_name, _PROXY_PORT)
    args += ["-e", "HTTP_PROXY=" + proxy_url,
             "-e", "HTTPS_PROXY=" + proxy_url,
             "-e", "NO_PROXY=localhost,127.0.0.1",
             "-e", "HOME=/agenthome"]
    for name in env_names:
        args += ["-e", name]                       # name-only: value stays in the daemon env
    args += ["--memory", "%sg" % limits["mem_gb"],
             "--cpus", str(limits["cpus"]),
             "--pids-limit", str(limits["pids"]),
             "-i", "-w", "/repo", digest]
    args += list(argv)
    return args


def _docker(*argv, timeout=60):
    """Run one docker subcommand; a missing CLI or nonzero exit is SandboxUnavailable."""
    try:
        r = subprocess.run(["docker", *argv], capture_output=True, text=True,
                           timeout=timeout)
    except FileNotFoundError:
        raise SandboxUnavailable("docker CLI not found on PATH")
    except subprocess.TimeoutExpired:
        raise SandboxUnavailable("docker %s timed out" % argv[0])
    if r.returncode != 0:
        raise SandboxUnavailable(
            "docker %s failed: %s" % (argv[0], (r.stderr or "").strip()[-400:]))
    return r


def _docker_cleanup(*argv):
    """Best-effort docker teardown: an already-gone target is tolerated (cleanup only)."""
    try:
        subprocess.run(["docker", *argv], capture_output=True, text=True, timeout=60)
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass


def _image_digest(image):
    """Resolve the built image to its content digest; an unbuilt image never auto-builds."""
    try:
        r = _docker("image", "inspect", "--format", "{{.Id}}", image)
    except SandboxUnavailable as exc:
        if "not found" in str(exc):
            raise
        raise SandboxUnavailable(
            "sandbox image %r not built; run harness/sandbox/build.sh" % image)
    return r.stdout.strip()


def _wait_proxy_ready(proxy_name):
    """Poll the proxy sidecar's log for its readiness banner or fail closed within 5s."""
    deadline = time.time() + _PROXY_READY_TIMEOUT_S
    while time.time() < deadline:
        logs = subprocess.run(["docker", "logs", proxy_name],
                              capture_output=True, text=True)
        if "PROXY-READY" in (logs.stdout + logs.stderr):
            return
        time.sleep(0.1)
    raise SandboxUnavailable("egress proxy sidecar did not signal PROXY-READY in %.0fs"
                             % _PROXY_READY_TIMEOUT_S)


def _dump_proxy_log(proxy_name, dest):
    """Persist the proxy's refusal/tunnel log into the run dir before the sidecar is gone."""
    logs = subprocess.run(["docker", "logs", proxy_name], capture_output=True, text=True)
    try:
        with open(dest, "w") as handle:
            handle.write(logs.stdout)
            handle.write(logs.stderr)
    except OSError:
        pass


def _workspace_index_sha256(workspace_dir):
    """Cheap audit-grade digest of what state the agent saw: sorted (path, size, mtime)."""
    entries = []
    for base, _dirs, files in os.walk(workspace_dir):
        for name in files:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, workspace_dir)
            st = os.stat(path)
            entries.append("%s %d %d" % (rel, st.st_size, int(st.st_mtime)))
    joined = "\n".join(sorted(entries))
    return hashlib.sha256(joined.encode()).hexdigest()


def run_sandboxed(argv, *, stdin_text, budget_s, repo_root, run_dir, profile,
                  plumbing_hosts, plumbing_env, work_root, kind_name, extra_ro_mounts=()):
    """Run one session container inside a fresh internal network behind an egress proxy.

    Returns {"stdout", "stderr", "exit", "sandbox_record"}.  A budget overrun kills the
    container and re-raises subprocess.TimeoutExpired AFTER cleanup (the caller maps it to
    TIMEOUT_BUDGET); any docker/proxy failure is SandboxUnavailable.  `/out` is collected
    under `<run_dir>/out/`, the proxy log under `<run_dir>/egress.log`, and the persistent
    `/workspace` (when the profile declares it) under `<work_root>/agent_workspaces/<kind>/`.
    """
    profile = validate_sandbox_profile(profile)
    digest = _image_digest(profile["image"])
    runid = os.path.basename(run_dir.rstrip("/"))
    net = "atqft-sbx-net-" + runid
    proxy = "atqft-sbx-proxy-" + runid
    sess = "atqft-sbx-sess-" + runid

    resolved_allowlist = sorted(set(plumbing_hosts) | set(profile["extra_egress"]))
    env_names = sorted(set(plumbing_env) | set(profile["env_whitelist"]))
    present_env = [name for name in env_names if os.environ.get(name)]

    out_dir = os.path.join(run_dir, "out")
    os.makedirs(out_dir, exist_ok=True)

    workspace_dir = None
    if profile["workspace"]:
        workspace_dir = os.path.join(work_root, "agent_workspaces", kind_name)
        os.makedirs(workspace_dir, exist_ok=True)

    proxy_started = False
    try:
        _docker("network", "create", "--internal", net)
        allow_args = []
        for host in resolved_allowlist:
            allow_args += ["--allow", host]
        _docker("run", "-d", "--name", proxy, "--network", net,
                "-v", "%s:/proxy.py:ro" % _EGRESS_PROXY, digest,
                "python3", "/proxy.py", "--port", str(_PROXY_PORT), *allow_args)
        proxy_started = True
        _docker("network", "connect", "bridge", proxy)      # the sidecar's sole outbound leg
        _wait_proxy_ready(proxy)

        session_args = _session_run_args(
            sess_name=sess, net_name=net, proxy_name=proxy,
            repo_root=repo_root, out_dir=out_dir, workspace_dir=workspace_dir,
            env_names=present_env, limits=profile["limits"], digest=digest, argv=argv,
            extra_ro_mounts=extra_ro_mounts)
        try:
            r = subprocess.run(
                ["docker", *session_args], input=stdin_text, capture_output=True,
                text=True, timeout=None if budget_s == 0 else budget_s)
        except FileNotFoundError:
            raise SandboxUnavailable("docker CLI not found on PATH")

        workspace_index = (
            _workspace_index_sha256(workspace_dir) if workspace_dir is not None else None)
        record = {
            "schema": SANDBOX_RUN_SCHEMA,
            "image_digest": digest,
            "plumbing_hosts": sorted(plumbing_hosts),
            "extra_egress": list(profile["extra_egress"]),
            "resolved_allowlist": resolved_allowlist,
            "env_names": env_names,
            "workspace": kind_name if profile["workspace"] else None,
            "workspace_index_sha256": workspace_index,
            "extra_ro_mounts": [container for _host, container in extra_ro_mounts],
            "limits": dict(profile["limits"]),
        }
        return {"stdout": r.stdout, "stderr": r.stderr, "exit": r.returncode,
                "sandbox_record": record}
    finally:
        if proxy_started:
            _dump_proxy_log(proxy, os.path.join(run_dir, "egress.log"))
        _docker_cleanup("rm", "-f", sess, proxy)
        _docker_cleanup("network", "rm", net)
