"""Focused controls for the claim-scoped development-push hook."""

import contextlib
import importlib.util
import io
import json
import os


_HERE = os.path.dirname(os.path.abspath(__file__))
_MODULE_PATH = os.path.join(_HERE, "prepush_gate.py")


def _load_module():
    spec = importlib.util.spec_from_file_location(
        "autotqft_prepush_gate_under_test", _MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _Result:
    def __init__(self, returncode):
        self.returncode = returncode


def _invoke(module, command, behavior, *, native_installed=False):
    calls = []

    def fake_run(*args, **kwargs):
        calls.append((args, kwargs))
        if isinstance(behavior, BaseException):
            raise behavior
        return _Result(behavior)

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


def main():
    module = _load_module()

    returncode, calls, stderr = _invoke(
        module, "git push origin main", 0, native_installed=True)
    assert returncode == 0
    assert calls == []
    assert "no duplicate" in stderr

    returncode, calls, stderr = _invoke(
        module, "git push origin main", 0)
    assert returncode == 0
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] == [
        "sh", "/repository/scripts/prepush_suites.sh"]
    assert kwargs == {"cwd": "/repository"}
    assert "no scientific milestone" in stderr

    returncode, calls, stderr = _invoke(
        module, "git push origin main", 7)
    assert returncode == 2
    assert len(calls) == 1
    assert "exit 7" in stderr

    returncode, calls, stderr = _invoke(
        module, "git push origin main", OSError("unavailable"))
    assert returncode == 2
    assert len(calls) == 1
    assert "could not run" in stderr

    returncode, calls, _stderr = _invoke(
        module, "git stash push -m checkpoint", 0)
    assert returncode == 0
    assert calls == []

    print(
        "prepush_gate_test: native delegation, single fallback execution, "
        "failure, start-error, and stash exclusion controls pass")


if __name__ == "__main__":
    main()
