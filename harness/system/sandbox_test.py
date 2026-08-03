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
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sandbox import (  # noqa: E402
    _DEFAULT_LIMITS, _session_run_args, validate_sandbox_profile,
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
