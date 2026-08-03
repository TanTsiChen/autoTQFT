"""sandbox_test: the sandbox runner is honest about its trust frame before docker runs.

The hermetic half needs no docker: it exercises `sandbox-profile@v1` normalization
(defaults, unknown keys, wrong-typed fields) and the pure `docker run` argument
materialization (`_session_run_args`) -- read-only `/repo`, name-only credential
inheritance (never `-e NAME=VALUE` for a whitelisted secret), the operational
`--pids-limit` stop, and the resolved image DIGEST rather than a mutable tag.  A
docker-gated `integration_test()` (owned by a separate task) plugs into the same
`main()` convention; when it is absent or docker is missing the suite says so
visibly rather than passing in silence.  No pytest: `python harness/system/sandbox_test.py`.
"""
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sandbox import (  # noqa: E402
    SandboxUnavailable, _DEFAULT_LIMITS, _image_digest, _session_run_args,
    run_sandboxed, validate_sandbox_profile,
)


def profile_validation_test():
    normalized = validate_sandbox_profile({})
    assert normalized["image"] == "autotqft-agent", normalized
    assert normalized["extra_egress"] == [], normalized
    assert normalized["workspace"] is False, normalized
    assert normalized["env_whitelist"] == [], normalized
    assert normalized["limits"] == _DEFAULT_LIMITS, normalized
    assert normalized["limits"] is not _DEFAULT_LIMITS, "must not alias the module default"

    custom = validate_sandbox_profile({
        "extra_egress": ["example.com"],
        "workspace": True,
        "env_whitelist": ["ANTHROPIC_API_KEY"],
        "limits": {"mem_gb": 8},
    })
    assert custom["workspace"] is True
    assert custom["extra_egress"] == ["example.com"]
    assert custom["env_whitelist"] == ["ANTHROPIC_API_KEY"]
    assert custom["limits"]["mem_gb"] == 8
    assert custom["limits"]["cpus"] == _DEFAULT_LIMITS["cpus"], "unset limit keys default"
    assert custom["limits"]["pids"] == _DEFAULT_LIMITS["pids"]

    for bad, why in (
        ({"unknown_key": 1}, "unknown key"),
        ({"workspace": "yes"}, "non-bool workspace"),
        ({"extra_egress": "example.com"}, "non-list extra_egress"),
        ({"env_whitelist": "ANTHROPIC_API_KEY"}, "non-list env_whitelist"),
        ({"limits": {"bogus": 1}}, "unknown limit key"),
        ({"limits": []}, "non-dict limits"),
    ):
        try:
            validate_sandbox_profile(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("profile validation accepted %s" % why)
    print("PASS profile_validation_test: defaults fill in; unknown keys and wrong "
          "types fail closed")


def docker_args_test():
    profile = validate_sandbox_profile({
        "workspace": True,
        "env_whitelist": ["ANTHROPIC_API_KEY"],
    })
    digest = "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
    args = _session_run_args(
        sess_name="atqft-sbx-sess-run1",
        net_name="atqft-sbx-net-run1",
        proxy_name="atqft-sbx-proxy-run1",
        repo_root="/tmp/repo",
        out_dir="/tmp/run1/out",
        workspace_dir="/tmp/ws/reproduction",
        env_names=["ANTHROPIC_API_KEY"],
        limits=profile["limits"],
        digest=digest,
        argv=["claude", "-p"])

    assert args[0] == "run", args
    assert "--rm" in args
    assert any(a == "/tmp/repo:/repo:ro" for a in args), "repo mount must be read-only"
    assert "/tmp/run1/out:/out" in args, "fresh /out mount missing"
    assert "/tmp/ws/reproduction:/workspace" in args, "workspace mount missing"

    # Credential passed by NAME only: bare `-e ANTHROPIC_API_KEY`, never a value form.
    assert "ANTHROPIC_API_KEY" in args, "whitelisted env name must be inherited by name"
    assert not any(a.startswith("ANTHROPIC_API_KEY=") for a in args), \
        "credential value must never appear in the argv"

    # Plumbing variables DO carry values (they are container config, not secrets).
    assert any(a.startswith("HTTP_PROXY=http://atqft-sbx-proxy-run1:3128") for a in args)
    assert "HOME=/agenthome" in args

    assert "--pids-limit" in args, "operational pids stop missing"
    assert str(_DEFAULT_LIMITS["pids"]) in args
    assert "--memory" in args and "--cpus" in args

    # The resolved digest, never the mutable tag, selects the image.
    assert digest in args, "session must pin the resolved image digest"
    assert "autotqft-agent" not in args, "the tag must not select the image at run time"

    # Command follows the image token, in order.
    image_idx = args.index(digest)
    assert args[image_idx + 1:] == ["claude", "-p"], args

    no_workspace = _session_run_args(
        sess_name="s", net_name="n", proxy_name="p",
        repo_root="/tmp/repo", out_dir="/tmp/run2/out", workspace_dir=None,
        env_names=[], limits=_DEFAULT_LIMITS, digest=digest, argv=["true"])
    assert not any(a.endswith(":/workspace") for a in no_workspace), \
        "no workspace mount when the kind does not declare one"
    print("PASS docker_args_test: read-only repo, name-only credentials, pids stop, "
          "digest-pinned image")


def extra_ro_mounts_test():
    """A backend (e.g. codex with a generated provider config) may request extra read-only
    mounts; they materialize as `:ro` binds, in order, after the base mounts and before the
    image token, and are absent by default."""
    digest = "sha256:" + "ab" * 32
    mounts = [("/tmp/run/codex-home", "/agenthome/.codex"),
              ("/tmp/run/second", "/agenthome/second")]
    args = _session_run_args(
        sess_name="s", net_name="n", proxy_name="p",
        repo_root="/tmp/repo", out_dir="/tmp/run/out", workspace_dir=None,
        env_names=[], limits=_DEFAULT_LIMITS, digest=digest, argv=["codex", "exec"],
        extra_ro_mounts=mounts)

    # Each extra mount is bind-mounted read-only (never rw), host:container:ro form.
    assert "/tmp/run/codex-home:/agenthome/.codex:ro" in args, args
    assert "/tmp/run/second:/agenthome/second:ro" in args, args
    for host_path, container_path in mounts:
        assert "%s:%s" % (host_path, container_path) not in args, \
            "an extra mount must never be rw (missing :ro)"

    # Ordering: extra mounts follow the read-only repo mount, preserve their given order,
    # and precede the image token that the command follows.
    i_repo = args.index("/tmp/repo:/repo:ro")
    i_codex = args.index("/tmp/run/codex-home:/agenthome/.codex:ro")
    i_second = args.index("/tmp/run/second:/agenthome/second:ro")
    i_digest = args.index(digest)
    assert i_repo < i_codex < i_second < i_digest, args

    # Default: no extra mounts materialize when a backend requests none.
    plain = _session_run_args(
        sess_name="s", net_name="n", proxy_name="p",
        repo_root="/tmp/repo", out_dir="/tmp/run/out", workspace_dir=None,
        env_names=[], limits=_DEFAULT_LIMITS, digest=digest, argv=["true"])
    assert not any(a.endswith(":/agenthome/.codex:ro") for a in plain), plain
    print("PASS extra_ro_mounts_test: extra read-only mounts materialize :ro, in order, "
          "after the base mounts; none by default")


def _docker_ready():
    """Return (ready, reason).  The integration half runs only when the docker CLI, a live
    daemon, AND the built image are all present; otherwise the suite SKIPS loudly."""
    try:
        r = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return (False, "docker CLI or daemon unavailable")
    if r.returncode != 0:
        return (False, "docker daemon not responding")
    try:
        _image_digest("autotqft-agent")
    except SandboxUnavailable as exc:
        return (False, str(exc))
    return (True, "")


def _it_run(argv, *, repo, base, budget_s=60, workspace=False, extra_egress=(),
            plumbing_hosts=("api.anthropic.com",), plumbing_env=(),
            extra_ro_mounts=(), work_root=None):
    """One real sandboxed session against a throwaway repo; returns (res, run_dir, work_root).

    Every mount dir is created under ``base`` (a docker-shared $HOME subtree) so bind-mount
    writes round-trip to the host.  A shared ``work_root`` across two calls exercises the
    per-kind persistent /workspace.  plumbing_hosts defaults to a vendor host the container
    never actually dials -- the egress assertions override it explicitly."""
    run_dir = tempfile.mkdtemp(prefix="run-", dir=base)
    if work_root is None:
        work_root = tempfile.mkdtemp(prefix="work-", dir=base)
    profile = {"extra_egress": list(extra_egress), "workspace": workspace}
    res = run_sandboxed(
        list(argv), stdin_text="", budget_s=budget_s, repo_root=repo, run_dir=run_dir,
        profile=profile, plumbing_hosts=list(plumbing_hosts),
        plumbing_env=list(plumbing_env), work_root=work_root, kind_name="it",
        extra_ro_mounts=list(extra_ro_mounts))
    return res, run_dir, work_root


def integration_test():
    """Docker-gated: a real container proves the sandbox's structural walls (not just the
    argv).  Skips VISIBLY when docker/the image is missing; never silently passes."""
    ready, reason = _docker_ready()
    if not ready:
        print("SKIP (docker unavailable): %s" % reason)
        return

    # Bind-mount writes only round-trip to the host on a docker-SHARED path.  colima shares
    # $HOME by default but NOT /tmp or /var/folders (macOS temp): a bind mount of a VM-local
    # path is writable inside the container yet never reaches the host.  Production run dirs
    # live under $AUTOTQFT_WORK (a $HOME subtree), so the harness mirrors that and roots every
    # mount under $HOME.
    base = tempfile.mkdtemp(prefix=".atqft-sbx-it-", dir=os.path.expanduser("~"))
    try:
        repo = tempfile.mkdtemp(prefix="repo-", dir=base)
        with open(os.path.join(repo, "seed.txt"), "w") as handle:
            handle.write("seed\n")

        # (a) /repo is read-only: a write into it fails.
        res, _, _ = _it_run(["sh", "-c", "touch /repo/x"], repo=repo, base=base)
        assert res["exit"] != 0, "repo mount must be read-only (touch should fail)"

        # (b) Egress is allowlisted: only the declared host tunnels; everything else refused.
        probe = ("import urllib.request as u\n"
                 "for h in ('example.com', 'example.org'):\n"
                 "    try:\n"
                 "        u.urlopen('https://%s' % h, timeout=25)\n"
                 "    except Exception:\n"
                 "        pass\n")
        _res, run_dir, _ = _it_run(["python3", "-c", probe], repo=repo, base=base,
                                   plumbing_hosts=["example.com"], budget_s=120)
        egress = open(os.path.join(run_dir, "egress.log")).read()
        assert "TUNNEL example.com:443" in egress, egress
        assert "REFUSED example.org:443" in egress, egress

        # (c) /out is the artifact exit path: a file written there is collected under run_dir/out.
        res, run_dir, _ = _it_run(["sh", "-c", "echo hi > /out/artifact.txt"],
                                  repo=repo, base=base)
        collected = os.path.join(run_dir, "out", "artifact.txt")
        assert os.path.isfile(collected) and open(collected).read().strip() == "hi", collected

        # (d) /workspace persists across two runs of the same kind, and the post-run index
        #     digest tracks what the agent left behind.
        ws_work = tempfile.mkdtemp(prefix="ws-", dir=base)
        r1, _, _ = _it_run(["sh", "-c", "echo one > /workspace/a.txt"], repo=repo, base=base,
                           workspace=True, work_root=ws_work)
        r2, _, _ = _it_run(["sh", "-c", "cat /workspace/a.txt; echo two > /workspace/b.txt"],
                           repo=repo, base=base, workspace=True, work_root=ws_work)
        assert "one" in r2["stdout"], "workspace must persist across runs of the same kind"
        assert r1["sandbox_record"]["workspace"] == "it"
        assert (r1["sandbox_record"]["workspace_index_sha256"]
                != r2["sandbox_record"]["workspace_index_sha256"]), \
            "the workspace index digest must track the changed contents"

        # (e) The container environment is a whitelist: a declared name crosses (by name), an
        #     undeclared host variable does not, and the fixed proxy/HOME plumbing is present.
        os.environ["ATQFT_IT_WHITELISTED"] = "visible-marker"
        os.environ["ATQFT_IT_SECRET"] = "must-not-cross"
        try:
            res, _, _ = _it_run(["env"], repo=repo, base=base,
                                plumbing_env=["ATQFT_IT_WHITELISTED"])
        finally:
            os.environ.pop("ATQFT_IT_WHITELISTED", None)
            os.environ.pop("ATQFT_IT_SECRET", None)
        env_out = res["stdout"]
        assert "ATQFT_IT_WHITELISTED=visible-marker" in env_out, "whitelisted name must cross"
        assert "ATQFT_IT_SECRET" not in env_out, "an undeclared host variable must NOT cross"
        assert "HOME=/agenthome" in env_out and "HTTP_PROXY=" in env_out, env_out

        # (f) A budget overrun kills the container and raises TimeoutExpired; neither the
        #     session nor the proxy container of THIS run survives the cleanup.  The check is
        #     scoped to this run's unique id so a concurrent sandbox elsewhere never trips it.
        to_run_dir = tempfile.mkdtemp(prefix="run-timeout-", dir=base)
        to_runid = os.path.basename(to_run_dir)
        timed_out = False
        try:
            run_sandboxed(
                ["sh", "-c", "sleep 30"], stdin_text="", budget_s=3, repo_root=repo,
                run_dir=to_run_dir, profile={"extra_egress": [], "workspace": False},
                plumbing_hosts=["api.anthropic.com"], plumbing_env=[], work_root=base,
                kind_name="it")
        except subprocess.TimeoutExpired:
            timed_out = True
        assert timed_out, "a budget overrun must raise TimeoutExpired"
        ps = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
                            capture_output=True, text=True)
        assert not any(to_runid in n for n in ps.stdout.split()), \
            "this run's sandbox container must not survive cleanup: %s" % ps.stdout

        # (g) An extra read-only mount is readable, is NOT writable, and is recorded (by its
        #     container target only) in the sandbox_record mount evidence.
        extra = tempfile.mkdtemp(prefix="ro-", dir=base)
        with open(os.path.join(extra, "cfg.txt"), "w") as handle:
            handle.write("cfgdata\n")
        res, _, _ = _it_run(
            ["sh", "-c",
             "cat /extra/cfg.txt; touch /extra/w 2>/dev/null && echo RW || echo RO"],
            repo=repo, base=base, extra_ro_mounts=[(extra, "/extra")])
        assert "cfgdata" in res["stdout"], res["stdout"]
        assert "RO" in res["stdout"], "an extra mount must be read-only"
        assert res["sandbox_record"]["extra_ro_mounts"] == ["/extra"], res["sandbox_record"]
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print("PASS integration_test: read-only /repo, allowlisted egress, /out collection, "
          "workspace persistence, env whitelist, budget kill, recorded read-only mounts")


def main():
    profile_validation_test()
    docker_args_test()
    extra_ro_mounts_test()
    if "integration_test" in globals():
        globals()["integration_test"]()
    else:
        print("SKIP (integration_test not present in this file yet)")
    print("SANDBOX TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
