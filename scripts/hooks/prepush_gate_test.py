"""Focused controls for the claim-scoped development-push hook."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile


_HERE = os.path.dirname(os.path.abspath(__file__))
_MODULE_PATH = os.path.join(_HERE, "prepush_gate.py")
_SETTINGS_PATH = os.path.join(_HERE, "..", "..", ".claude", "settings.json")
_NATIVE_HOOK_PATH = os.path.join(_HERE, "..", "githooks", "pre-push")
_INSTALLER_PATH = os.path.join(_HERE, "..", "install_githooks.sh")


def _load_module():
    spec = importlib.util.spec_from_file_location(
        "autotqft_prepush_gate_under_test", _MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _invoke(module, command, *, native_installed=False):
    calls = []

    def fake_run(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("harness attempted to execute the scientific gate")

    original_stdin = module.sys.stdin
    original_run = module.subprocess.run
    original_root = module.repo_root
    original_native = module.native_prepush_gate_installed
    module.sys.stdin = io.StringIO(json.dumps({
        "tool_name": "Bash",
        "tool_input": {"command": command},
    }))
    module.subprocess.run = fake_run
    module.repo_root = lambda: "/repository"
    module.native_prepush_gate_installed = lambda _root: native_installed
    stderr = io.StringIO()
    try:
        with contextlib.redirect_stderr(stderr):
            returncode = module.main()
    finally:
        module.sys.stdin = original_stdin
        module.subprocess.run = original_run
        module.repo_root = original_root
        module.native_prepush_gate_installed = original_native
    return returncode, calls, stderr.getvalue()


def _git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", repo, *args], text=True).strip()


def _native_case(mode):
    with tempfile.TemporaryDirectory(prefix="autotqft-native-prepush-") as root:
        repo = os.path.join(root, "repo")
        marker = os.path.join(root, "gate-ran")
        os.makedirs(os.path.join(repo, "scripts", "githooks"))
        shutil.copyfile(
            _NATIVE_HOOK_PATH,
            os.path.join(repo, "scripts", "githooks", "pre-push"))
        os.chmod(os.path.join(repo, "scripts", "githooks", "pre-push"), 0o755)
        gate = os.path.join(repo, "scripts", "prepush_suites.sh")
        gate_lines = [
            "#!/bin/sh",
            'printf x >> "$HOOK_MARKER"',
        ]
        if mode == "move-head-during":
            gate_lines.append(
                'git -C "$HOOK_REPO" commit --allow-empty -qm moved')
        elif mode == "dirty-during":
            gate_lines.append('printf changed > "$HOOK_REPO/during-gate"')
        elif mode == "suite-fails":
            gate_lines.append("exit 23")
        with open(gate, "w", encoding="utf-8") as handle:
            handle.write("\n".join(gate_lines) + "\n")
        os.chmod(gate, 0o755)

        subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
        subprocess.run(
            ["git", "-C", repo, "config", "user.name", "Automation"],
            check=True)
        subprocess.run(
            ["git", "-C", repo, "config", "user.email",
             "automation@example.invalid"], check=True)
        subprocess.run(["git", "-C", repo, "add", "."], check=True)
        subprocess.run(
            ["git", "-C", repo, "commit", "-qm", "baseline"], check=True)
        first_head = _git(repo, "rev-parse", "HEAD")
        if mode == "other-sha":
            subprocess.run(
                ["git", "-C", repo, "commit", "--allow-empty", "-qm",
                 "second"], check=True)
            local_oid = first_head
        else:
            local_oid = _git(repo, "rev-parse", "HEAD")
        if mode == "dirty-before":
            with open(os.path.join(repo, "dirty-before"), "w", encoding="utf-8") as handle:
                handle.write("changed\n")
        stdin = "" if mode == "no-update" else (
            "refs/heads/main %s refs/heads/main %s\n" %
            (local_oid, "0" * 40))
        env = dict(os.environ, HOOK_MARKER=marker, HOOK_REPO=repo)
        result = subprocess.run(
            [os.path.join(repo, "scripts", "githooks", "pre-push"),
             "origin", "unused"], cwd=repo, env=env, input=stdin,
            text=True, capture_output=True)
        count = 0
        if os.path.exists(marker):
            with open(marker, encoding="utf-8") as handle:
                count = len(handle.read())
        return result, count


def _check_native_exact_commit_boundary():
    result, count = _native_case("pass")
    assert result.returncode == 0 and count == 1, result.stderr

    result, count = _native_case("suite-fails")
    assert result.returncode == 23 and count == 1, result.stderr

    result, count = _native_case("no-update")
    assert result.returncode == 0 and count == 0, result.stderr

    result, count = _native_case("dirty-before")
    assert result.returncode == 2 and count == 0
    assert "clean worktree" in result.stderr

    result, count = _native_case("other-sha")
    assert result.returncode == 2 and count == 0
    assert "not the checked-out HEAD" in result.stderr

    result, count = _native_case("move-head-during")
    assert result.returncode == 2 and count == 1
    assert "HEAD changed" in result.stderr

    result, count = _native_case("dirty-during")
    assert result.returncode == 2 and count == 1
    assert "worktree changed" in result.stderr


def _check_installer_boundary():
    required = (
        "prepush_suites.sh",
        "privacy_scan.sh",
        "test_privacy_scan.sh",
    )
    with tempfile.TemporaryDirectory(prefix="autotqft-hook-install-") as root:
        repo = os.path.join(root, "repo")
        os.makedirs(os.path.join(repo, "scripts", "githooks"))
        subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
        shutil.copyfile(
            _INSTALLER_PATH, os.path.join(repo, "scripts", "install_githooks.sh"))
        for name in ("pre-commit", "pre-push"):
            path = os.path.join(repo, "scripts", "githooks", name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\nexit 0\n")
        for name in required:
            path = os.path.join(repo, "scripts", name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\nexit 0\n")
        installed = subprocess.run(
            ["sh", os.path.join(repo, "scripts", "install_githooks.sh")],
            cwd=repo, text=True, capture_output=True)
        assert installed.returncode == 0, installed.stderr
        assert _git(repo, "config", "core.hooksPath") == "scripts/githooks"
        assert os.access(
            os.path.join(repo, "scripts", "githooks", "pre-commit"), os.X_OK)
        assert os.access(
            os.path.join(repo, "scripts", "githooks", "pre-push"), os.X_OK)

    with tempfile.TemporaryDirectory(prefix="autotqft-hook-install-missing-") as root:
        repo = os.path.join(root, "repo")
        os.makedirs(os.path.join(repo, "scripts", "githooks"))
        subprocess.run(["git", "-C", repo, "init", "-q"], check=True)
        shutil.copyfile(
            _INSTALLER_PATH, os.path.join(repo, "scripts", "install_githooks.sh"))
        for name in ("pre-commit", "pre-push"):
            path = os.path.join(repo, "scripts", "githooks", name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\nexit 0\n")
        for name in required[:-1]:
            path = os.path.join(repo, "scripts", name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\nexit 0\n")
        rejected = subprocess.run(
            ["sh", os.path.join(repo, "scripts", "install_githooks.sh")],
            cwd=repo, text=True, capture_output=True)
        assert rejected.returncode != 0
        configured = subprocess.run(
            ["git", "-C", repo, "config", "--get", "core.hooksPath"],
            text=True, capture_output=True)
        assert configured.returncode != 0


def _check_explicit_suite_scope():
    """Exercise the real shell selection; the recorders do not claim science."""
    with tempfile.TemporaryDirectory(prefix="autotqft-suite-scope-") as root:
        scripts = os.path.join(root, "scripts")
        os.makedirs(scripts)
        os.mkdir(os.path.join(root, "prototype"))
        suite = os.path.join(scripts, "prepush_suites.sh")
        shutil.copy2(os.path.join(_HERE, "..", "prepush_suites.sh"), suite)
        for name in ("privacy_scan.sh", "test_privacy_scan.sh"):
            path = os.path.join(scripts, name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\nexit 0\n")
            os.chmod(path, 0o700)
        recorder = os.path.join(root, "record.py")
        with open(recorder, "w", encoding="utf-8") as handle:
            handle.write(
                "import json,os,sys\n"
                "with open(os.environ['SUITE_CALLS'],'a') as f: f.write(json.dumps(sys.argv[1:])+'\\n')\n"
                "if os.environ.get('SUITE_FAIL') in sys.argv[1:]: sys.exit(19)\n")
        executable = os.path.join(root, "interpreter")
        with open(executable, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/sh\nexec "$SUITE_PYTHON" "$SUITE_RECORDER" "$@"\n')
        os.chmod(executable, 0o700)
        calls_path = os.path.join(root, "calls.jsonl")
        env = dict(os.environ, AUTOTQFT_PYTHON=executable, JULIA_BIN=executable,
                   JULIA_VERIFY_PROJECT="selected-project", SUITE_PYTHON=sys.executable,
                   SUITE_RECORDER=recorder, SUITE_CALLS=calls_path)

        def run(*args, fail="", native=True):
            with open(calls_path, "w", encoding="utf-8"):
                pass
            selected_env = dict(env, SUITE_FAIL=fail)
            if not native:
                selected_env.pop("JULIA_BIN", None)
                selected_env.pop("JULIA_VERIFY_PROJECT", None)
            result = subprocess.run(["sh", suite, *args], cwd=root,
                env=selected_env, text=True, capture_output=True)
            with open(calls_path, encoding="utf-8") as handle:
                calls = [json.loads(line) for line in handle]
            return result, calls

        modules = ("autotqft.dshworker_test", "autotqft.search.programs.method_development_test")
        agent_qualification = "autotqft.realization.tqft_qualification_test.AgentQualificationTest"
        def program_call(call):
            return any(arg == module or arg.startswith(module + ".") for arg in call for module in modules)

        ordinary, ordinary_calls = run(native=False)
        explicit, explicit_calls = run("--common", "--common", native=False)
        assert ordinary.returncode == explicit.returncode == 0, (ordinary.stderr, explicit.stderr)
        assert ordinary_calls == explicit_calls
        assert "DEVELOPMENT PUSH GATE PASS" in ordinary.stdout
        assert not any("fusion_rings_test.py" in call or
                       any(arg.endswith(".jl") for arg in call) for call in ordinary_calls)

        domain_calls = {}
        for scope, sentinel in (
                ("--theory", "fusion_rings_test.py"),
                ("--fullchain", "autotqft/realization/operator_program_test.py"),
                ("--numerical", "autotqft.realization.numerical_jobs_test.JobsTest.test_ed_source_files_reopened_before_first_and_repeated_collection")):
            result, calls = run(scope, native=scope == "--theory")
            assert result.returncode == 0, result.stderr
            assert any(sentinel in call for call in calls)
            assert not any("scripts/source_lifecycle_inventory.py" in call for call in calls)
            assert "DEVELOPMENT PUSH GATE PASS" not in result.stdout
            domain_calls[scope] = calls
        assert not any("fusion_rings_test.py" in call or any(arg.endswith(".jl") for arg in call)
                       for scope in ("--fullchain", "--numerical") for call in domain_calls[scope])

        selected, = [call for call in domain_calls["--theory"] if program_call(call)]
        expanded, expanded_calls = run("--theory-regressions")
        assert expanded.returncode == 0, expanded.stderr
        complete, = [call for call in expanded_calls if program_call(call)]
        assert all(module not in selected for module in modules)
        assert all(any(arg.startswith(module + ".") for arg in selected) for module in modules)
        assert complete == ["-B", "-m", "unittest", "-v", *modules, agent_qualification]
        assert [c for c in domain_calls["--theory"] if not program_call(c)] == [
            c for c in expanded_calls if not program_call(c)]
        assert "COMPLETE WORKER/METHOD REGRESSIONS PASS" in expanded.stdout

        # Overlapping responsibility scopes select shared work only once. Broad
        # theory classes/modules replace their smaller common subsets.
        combined, combined_calls = run("--common", "--theory", "--fullchain", "--numerical")
        repeated, repeated_calls = run("--numerical", "--common", "--theory", "--theory", "--fullchain")
        assert combined.returncode == repeated.returncode == 0
        assert combined_calls == repeated_calls
        assert len(combined_calls) == len({tuple(call) for call in combined_calls})
        selected_ids = [arg for call in combined_calls if "unittest" in call
                        for arg in call[call.index("-v")+1:]]
        assert len(selected_ids) == len(set(selected_ids))
        assert "autotqft.verification.category_test.CategoryCoreTest" in selected_ids
        assert "autotqft.verification.category_test.CategoryCoreTest.test_adverse_and_incomplete_are_distinct" not in selected_ids
        both, both_calls = run("--common", "--theory", "--theory-regressions")
        assert both.returncode == 0
        assert [call for call in both_calls if program_call(call)] == [complete]

        for args in (("--unknown",), ("--theory-regressions", "--unknown"),
                     ("--common", "--help"), ("--help", "--unknown")):
            result, calls = run(*args)
            assert result.returncode == 2 and calls == []
            assert "PASS" not in result.stdout
        result, calls = run("--help")
        assert result.returncode == 0 and calls == [] and "--theory-regressions" in result.stdout
        missing, calls = run("--common", "--theory", native=False)
        assert missing.returncode != 0 and calls == []
        assert "PASS" not in missing.stdout
        for args, failing in (((), "autotqft/evidence/exact_json_test.py"),
                              (("--theory",), "fusion_rings_test.py"),
                              (("--fullchain",), "autotqft/realization/operator_program_test.py"),
                              (("--numerical",), "autotqft.realization.numerical_jobs_test.JobsTest.test_ed_source_files_reopened_before_first_and_repeated_collection"),
                              (("--theory-regressions",), modules[1]),
                              (("--theory-regressions",), agent_qualification),
                              (("--common", "--theory-regressions"), modules[1])):
            result, calls = run(*args, fail=failing)
            assert result.returncode == 19 and failing in calls[-1]
            assert "PASS" not in result.stdout


def main():
    module = _load_module()
    _check_native_exact_commit_boundary()
    _check_installer_boundary()
    _check_explicit_suite_scope()

    with open(_SETTINGS_PATH, encoding="utf-8") as handle:
        settings = json.load(handle)
    configured = [
        hook
        for group in settings["hooks"]["PreToolUse"]
        for hook in group["hooks"]
        if "prepush_gate.py" in hook.get("command", "")
    ]
    assert len(configured) == 1
    assert "timeout" not in configured[0]

    returncode, calls, stderr = _invoke(
        module, "git push origin main", native_installed=True)
    assert returncode == 0
    assert calls == []
    assert "no duplicate" in stderr

    returncode, calls, stderr = _invoke(
        module, "git push origin main")
    assert returncode == 2
    assert calls == []
    assert "install_githooks.sh" in stderr
    assert "harness timeout" in stderr

    returncode, calls, _stderr = _invoke(
        module, "git stash push -m checkpoint")
    assert returncode == 0
    assert calls == []

    print(
        "prepush_gate_test: exact native HEAD/worktree binding, native "
        "delegation and suite failure propagation, fail-closed hook "
        "installation/missing-native handling, explicit suite scope, "
        "no harness timeout or hosted scientific execution, and stash "
        "exclusion pass")


if __name__ == "__main__":
    main()
