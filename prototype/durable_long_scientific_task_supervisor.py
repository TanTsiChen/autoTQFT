#!/usr/bin/env python3
"""Durable, verdict-inert supervision for one direct long-task argv.

The wrapper owns operational telemetry only.  It cannot grant scientific,
admission, equivalence, novelty, product, writer, or release authority.
Every launch is opt-in, bound to a clean detached exact Git checkout and to
fresh external state/output paths, and remains queryable after the client
which requested it exits.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import errno
import fcntl
import hashlib
import json
import os
import re
import resource
import signal
import stat
import subprocess
import sys
import time
from typing import Any


STATE_SCHEMA = "autotqft-durable-long-task-state@v1"
LAUNCH_SCHEMA = "autotqft-durable-long-task-launch@v1"
CLAIM_SCHEMA = "autotqft-durable-long-task-output-claim@v1"
STATE_FILE = "state.json"
LAUNCH_FILE = "launch.json"
STDOUT_FILE = "stdout.log"
STDERR_FILE = "stderr.log"
SUPERVISOR_LOG_FILE = "supervisor.log"
SUPERVISOR_LOCK_FILE = "supervisor.lock"
OUTPUT_CLAIM_SUFFIX = ".autotqft-long-task-claim"

_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_TASK_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_LAUNCH_ID_PREFIX = "autotqft-durable-long-task-launch-sha256:"
_STATE_DIGEST_PREFIX = "autotqft-durable-long-task-state-sha256:"
_ACK_TIMEOUT_SECONDS = 15.0
_TERMINAL_OPERATIONAL_STATES = frozenset({
    "PROCESS_EXITED_ZERO",
    "PROCESS_EXITED_NONZERO",
    "PROCESS_EXITED_SIGNAL",
})
_NONTERMINAL_OPERATIONAL_STATES = frozenset({
    "PREPARED_NOT_STARTED",
    "CHILD_STARTED",
    "PROCESS_RUNNING",
    "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT",
    "SUPERVISOR_PRECHILD_FAILURE_NO_WAIT_STATUS",
    "SUPERVISOR_FAILURE_NO_WAIT_STATUS",
})
_AUTHORITY_BOUNDARY = {
    "admission_authority": False,
    "campaign_completion_authority": False,
    "category_equivalence_authority": False,
    "novelty_authority": False,
    "product_authority": False,
    "release_authority": False,
    "scientific_authority": False,
    "three_database_unmatched_authority": False,
    "validity_authority": False,
    "writer_authority": False,
    "telemetry_verdict_inert": True,
}


class DurableLongTaskRejected(RuntimeError):
    """An operational binding or state invariant was not established."""


def _reject(message: str) -> None:
    raise DurableLongTaskRejected(message)


def _canonical_bytes(value: Any) -> bytes:
    return (json.dumps(
        value, ensure_ascii=True, allow_nan=False, sort_keys=True,
        separators=(",", ":")) + "\n").encode("utf-8")


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _utc_from_ns(epoch_ns: int) -> str:
    return datetime.fromtimestamp(
        epoch_ns / 1_000_000_000, tz=timezone.utc).isoformat(
            timespec="microseconds").replace("+00:00", "Z")


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_number(value: Any) -> bool:
    return type(value) in (int, float)


def _exact_fields(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if type(value) is not dict or set(value) != fields:
        _reject("%s fields are not exact" % label)
    return value


def _authority_boundary() -> dict[str, bool]:
    return dict(_AUTHORITY_BOUNDARY)


def _require_authority_boundary(value: Any, label: str) -> None:
    if type(value) is not dict or value != _AUTHORITY_BOUNDARY:
        _reject("%s authority boundary changed" % label)
    if any(value[key] is not False for key in value if key != "telemetry_verdict_inert"):
        _reject("%s grants authority" % label)
    if value["telemetry_verdict_inert"] is not True:
        _reject("%s telemetry is not verdict-inert" % label)


def _kind_from_mode(mode: int) -> str:
    if stat.S_ISREG(mode):
        return "regular_file"
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISLNK(mode):
        return "symbolic_link"
    if stat.S_ISFIFO(mode):
        return "fifo"
    if stat.S_ISSOCK(mode):
        return "socket"
    if stat.S_ISCHR(mode):
        return "character_device"
    if stat.S_ISBLK(mode):
        return "block_device"
    return "other"


def _open_path_nofollow(path: str, flags: int, mode: int = 0o600) -> int:
    """Open an absolute path while refusing symlinks in every component."""
    if type(path) is not str or not os.path.isabs(path) or "\x00" in path:
        _reject("a no-follow path is malformed")
    normalized = os.path.abspath(path)
    components = [part for part in normalized.split(os.sep) if part]
    directory_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(os.sep, directory_flags)
    try:
        if not components:
            return os.dup(descriptor)
        for component in components[:-1]:
            following = os.open(
                component, directory_flags | nofollow, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = following
        return os.open(
            components[-1], flags | nofollow, mode, dir_fd=descriptor)
    finally:
        os.close(descriptor)


def _path_binding(path: str, label: str,
                  allowed_kinds: set[str] | None = None) -> dict[str, Any]:
    direct = os.path.abspath(path)
    try:
        descriptor = _open_path_nofollow(
            direct, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        _reject("%s is unavailable or traverses a symlink" % label)
    try:
        metadata = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    kind = _kind_from_mode(metadata.st_mode)
    if allowed_kinds is not None and kind not in allowed_kinds:
        _reject("%s has a prohibited filesystem kind" % label)
    return {
        "path": direct,
        "kind": kind,
        "device": int(metadata.st_dev),
        "inode": int(metadata.st_ino),
    }


def _validate_path_binding(value: Any, label: str,
                           allowed_kinds: set[str] | None = None) -> None:
    binding = _exact_fields(
        value, {"path", "kind", "device", "inode"}, label)
    if (type(binding["path"]) is not str or not os.path.isabs(binding["path"]) or
            type(binding["kind"]) is not str or
            not _is_int(binding["device"]) or binding["device"] < 0 or
            not _is_int(binding["inode"]) or binding["inode"] <= 0):
        _reject("%s path binding is malformed" % label)
    if allowed_kinds is not None and binding["kind"] not in allowed_kinds:
        _reject("%s path kind is prohibited" % label)


def _same_path_binding(expected: dict[str, Any], label: str) -> bool:
    try:
        current = _path_binding(expected["path"], label)
    except (DurableLongTaskRejected, KeyError, TypeError):
        return False
    return current == expected


def _fsync_directory(path: str) -> None:
    descriptor = _open_path_nofollow(
        path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new_bytes(path: str, raw: bytes, mode: int = 0o600) -> None:
    descriptor = _open_path_nofollow(
        path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(descriptor)
    _fsync_directory(os.path.dirname(path))


def _atomic_write_json(path: str, value: Any) -> None:
    parent = os.path.dirname(path)
    temporary = os.path.join(
        parent, ".%s.tmp-%d-%d" % (
            os.path.basename(path), os.getpid(), time.time_ns()))
    try:
        _write_new_bytes(temporary, _canonical_bytes(value))
        os.replace(temporary, path)
        _fsync_directory(parent)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def _load_canonical_json(path: str, label: str) -> dict[str, Any]:
    try:
        descriptor = _open_path_nofollow(path, os.O_RDONLY)
        with os.fdopen(descriptor, "rb") as stream:
            raw = stream.read()
        value = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        _reject("%s is unavailable, linked, or malformed" % label)
    if type(value) is not dict or raw != _canonical_bytes(value):
        _reject("%s is not a canonical JSON object" % label)
    return value


def _run_git(repo: str, arguments: list[str], *, allow_failure: bool = False):
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0 and not allow_failure:
        _reject("could not inspect exact Git checkout")
    return completed


def _source_file_binding(path: str, repo: str, commit: str,
                         label: str) -> dict[str, Any]:
    direct = os.path.abspath(path)
    try:
        inside = os.path.commonpath([repo, direct]) == repo
    except ValueError:
        inside = False
    if not inside:
        _reject("%s must be inside the repository" % label)
    path_binding = _path_binding(direct, label, {"regular_file"})
    relative = os.path.relpath(direct, repo).replace(os.sep, "/")
    tracked = _run_git(
        repo, ["cat-file", "-e", "%s:%s" % (commit, relative)],
        allow_failure=True)
    if tracked.returncode != 0:
        _reject("%s is not tracked by the expected commit" % label)
    committed = _run_git(repo, ["show", "%s:%s" % (commit, relative)]).stdout
    descriptor = _open_path_nofollow(direct, os.O_RDONLY)
    with os.fdopen(descriptor, "rb") as stream:
        raw = stream.read()
    if committed != raw:
        _reject("%s differs from the expected commit" % label)
    return {
        "path": direct,
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _sha256_bytes(raw),
        "path_binding": path_binding,
    }


def _validate_source_file_binding(value: Any, label: str) -> None:
    binding = _exact_fields(value, {
        "path", "relative_path", "byte_count", "sha256", "path_binding"}, label)
    if (type(binding["path"]) is not str or not os.path.isabs(binding["path"]) or
            type(binding["relative_path"]) is not str or
            not _is_int(binding["byte_count"]) or binding["byte_count"] < 0 or
            type(binding["sha256"]) is not str or
            re.fullmatch(r"[0-9a-f]{64}", binding["sha256"]) is None):
        _reject("%s source binding is malformed" % label)
    _validate_path_binding(binding["path_binding"], label, {"regular_file"})
    if binding["path_binding"]["path"] != binding["path"]:
        _reject("%s path fields disagree" % label)
    if (os.path.isabs(binding["relative_path"]) or
            binding["relative_path"] in ("", ".") or
            ".." in binding["relative_path"].split("/")):
        _reject("%s relative path is malformed" % label)


def _require_clean_detached_exact_checkout(
        repo: str, expected_commit: str, supervisor_path: str,
        entrypoint: str) -> dict[str, Any]:
    root = os.path.abspath(repo)
    repo_binding = _path_binding(root, "repository root", {"directory"})
    top = _run_git(root, ["rev-parse", "--show-toplevel"]).stdout.decode().strip()
    if os.path.abspath(top) != root:
        _reject("repository root differs from the requested root")
    if type(expected_commit) is not str or _HEX40.fullmatch(expected_commit) is None:
        _reject("expected commit must be a lowercase 40-hex object ID")
    actual = _run_git(root, ["rev-parse", "HEAD"]).stdout.decode("ascii").strip()
    if actual != expected_commit:
        _reject("checkout HEAD differs from the expected commit")
    symbolic = _run_git(root, ["symbolic-ref", "--quiet", "HEAD"], allow_failure=True)
    if symbolic.returncode == 0:
        _reject("long-task checkout must be detached")
    if symbolic.returncode != 1:
        _reject("could not establish detached checkout state")
    dirty = _run_git(root, ["status", "--porcelain=v1", "-z", "--untracked-files=all"])
    if dirty.stdout:
        _reject("long-task checkout must be clean")
    return {
        "repo": root,
        "commit": actual,
        "detached": True,
        "clean": True,
        "repo_binding": repo_binding,
        "supervisor_source": _source_file_binding(
            supervisor_path, root, actual, "supervisor source"),
        "entrypoint_source": _source_file_binding(
            entrypoint, root, actual, "task entrypoint"),
    }


def _validate_checkout(value: Any) -> None:
    checkout = _exact_fields(value, {
        "repo", "commit", "detached", "clean", "repo_binding",
        "supervisor_source", "entrypoint_source"}, "checkout")
    if (type(checkout["repo"]) is not str or not os.path.isabs(checkout["repo"]) or
            type(checkout["commit"]) is not str or
            _HEX40.fullmatch(checkout["commit"]) is None or
            checkout["detached"] is not True or checkout["clean"] is not True):
        _reject("checkout binding is malformed")
    _validate_path_binding(checkout["repo_binding"], "checkout repository", {"directory"})
    if checkout["repo_binding"]["path"] != checkout["repo"]:
        _reject("checkout repository path binding differs")
    _validate_source_file_binding(checkout["supervisor_source"], "supervisor source")
    _validate_source_file_binding(checkout["entrypoint_source"], "entrypoint source")
    for key in ("supervisor_source", "entrypoint_source"):
        source = checkout[key]
        expected = os.path.join(
            checkout["repo"], *source["relative_path"].split("/"))
        if source["path"] != expected:
            _reject("checkout source path and relative path disagree")


def _require_same_checkout(binding: dict[str, Any], supervisor_path: str,
                           entrypoint: str) -> dict[str, Any]:
    try:
        current = _require_clean_detached_exact_checkout(
            binding["repo"], binding["commit"], supervisor_path, entrypoint)
    except DurableLongTaskRejected as exc:
        return {"same_clean_detached_exact_commit": False, "error": str(exc)}
    same = current == binding
    return {
        "same_clean_detached_exact_commit": same,
        "error": None if same else "checkout binding changed",
    }


def _path_contains(parent: str, child: str) -> bool:
    try:
        return os.path.commonpath([parent, child]) == parent
    except ValueError:
        return False


def _require_bidirectional_disjoint(left: str, right: str, label: str) -> None:
    if _path_contains(left, right) or _path_contains(right, left):
        _reject("%s paths overlap in either direction" % label)


def _require_fresh_external_path(path: str, repo: str, label: str) -> str:
    if type(path) is not str or not os.path.isabs(path) or "\x00" in path:
        _reject("%s must be an absolute path" % label)
    direct = os.path.abspath(path)
    parent = os.path.dirname(direct)
    _path_binding(parent, "%s parent" % label, {"directory"})
    _require_bidirectional_disjoint(direct, repo, "%s/repository" % label)
    try:
        descriptor = _open_path_nofollow(
            direct, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except FileNotFoundError:
        return direct
    except OSError as exc:
        if exc.errno == errno.ENOENT:
            return direct
        _reject("%s target is linked or inaccessible" % label)
    else:
        os.close(descriptor)
        _reject("%s must not already exist" % label)


def _require_progress_paths(paths: list[str], output_path: str) -> list[str]:
    selected = paths or [output_path]
    normalized: list[str] = []
    for path in selected:
        if type(path) is not str or not os.path.isabs(path) or "\x00" in path:
            _reject("progress paths must be absolute")
        direct = os.path.abspath(path)
        if not _path_contains(output_path, direct):
            _reject("progress paths must equal or descend from the fresh output")
        if direct not in normalized:
            normalized.append(direct)
    return normalized


def _protected_input_bindings(
        paths: list[str], repo: str, mutable_paths: list[str]) -> list[dict[str, Any]]:
    selected = list(paths)
    if repo not in [os.path.abspath(path) for path in selected]:
        selected.append(repo)
    bindings: list[dict[str, Any]] = []
    identities: set[str] = set()
    for path in selected:
        if type(path) is not str or not os.path.isabs(path):
            _reject("protected input roots must be absolute")
        binding = _path_binding(
            os.path.abspath(path), "protected input root",
            {"regular_file", "directory"})
        if binding["path"] in identities:
            continue
        for mutable in mutable_paths:
            _require_bidirectional_disjoint(
                binding["path"], mutable, "protected input/mutable")
        identities.add(binding["path"])
        bindings.append(binding)
    return bindings


def _environment_binding(environment: dict[str, str]) -> dict[str, Any]:
    pairs = sorted(environment.items())
    if any(type(key) is not str or type(value) is not str or
           "\x00" in key or "\x00" in value for key, value in pairs):
        _reject("environment is malformed")
    return {
        "variable_count": len(pairs),
        "variable_names": [key for key, _value in pairs],
        "canonical_name_value_sha256": _sha256_bytes(_canonical_bytes(pairs)),
        "raw_values_persisted": False,
    }


def _validate_environment_binding(value: Any) -> None:
    binding = _exact_fields(value, {
        "variable_count", "variable_names", "canonical_name_value_sha256",
        "raw_values_persisted"}, "environment")
    if (not _is_int(binding["variable_count"]) or binding["variable_count"] < 0 or
            type(binding["variable_names"]) is not list or
            any(type(name) is not str for name in binding["variable_names"]) or
            binding["variable_names"] != sorted(binding["variable_names"]) or
            len(set(binding["variable_names"])) != len(binding["variable_names"]) or
            len(binding["variable_names"]) != binding["variable_count"] or
            type(binding["canonical_name_value_sha256"]) is not str or
            re.fullmatch(r"[0-9a-f]{64}", binding["canonical_name_value_sha256"]) is None or
            binding["raw_values_persisted"] is not False):
        _reject("environment binding is malformed")


def _external_executable_binding(path: str) -> dict[str, Any]:
    if type(path) is not str or not os.path.isabs(path):
        _reject("command executable must be absolute")
    direct = os.path.abspath(path)
    binding = _path_binding(direct, "command executable", {"regular_file"})
    descriptor = _open_path_nofollow(direct, os.O_RDONLY)
    with os.fdopen(descriptor, "rb") as stream:
        raw = stream.read()
    return {
        "path": direct,
        "byte_count": len(raw),
        "sha256": _sha256_bytes(raw),
        "path_binding": binding,
    }


def _validate_executable_binding(value: Any) -> None:
    binding = _exact_fields(
        value, {"path", "byte_count", "sha256", "path_binding"},
        "command executable")
    if (type(binding["path"]) is not str or not os.path.isabs(binding["path"]) or
            not _is_int(binding["byte_count"]) or binding["byte_count"] < 0 or
            type(binding["sha256"]) is not str or
            re.fullmatch(r"[0-9a-f]{64}", binding["sha256"]) is None):
        _reject("command executable binding is malformed")
    _validate_path_binding(binding["path_binding"], "command executable", {"regular_file"})
    if binding["path_binding"]["path"] != binding["path"]:
        _reject("command executable paths differ")


def _command_binding(argv: list[str], entrypoint: str,
                     output_path: str) -> dict[str, Any]:
    if argv and argv[0] == "--":
        argv = argv[1:]
    if not argv or any(type(value) is not str or not value or "\x00" in value
                       for value in argv):
        _reject("direct command argv is malformed")
    if argv.count(entrypoint) != 1:
        _reject("tracked entrypoint must occur exactly once in command argv")
    if argv.count(output_path) != 1:
        _reject("fresh output path must occur exactly once in command argv")
    raw_argv = list(argv)
    return {
        "argv": raw_argv,
        "argv_sha256": _sha256_bytes(_canonical_bytes(raw_argv)),
        "raw_argv_persisted": True,
        "shell_used": False,
        "executable": _external_executable_binding(raw_argv[0]),
    }


def _validate_command_binding(value: Any) -> None:
    binding = _exact_fields(value, {
        "argv", "argv_sha256", "raw_argv_persisted", "shell_used", "executable"},
        "command")
    if (type(binding["argv"]) is not list or not binding["argv"] or
            any(type(part) is not str or not part or "\x00" in part
                for part in binding["argv"]) or
            type(binding["argv_sha256"]) is not str or
            binding["argv_sha256"] != _sha256_bytes(_canonical_bytes(binding["argv"])) or
            binding["raw_argv_persisted"] is not True or
            binding["shell_used"] is not False):
        _reject("command binding is malformed")
    _validate_executable_binding(binding["executable"])
    if binding["argv"][0] != binding["executable"]["path"]:
        _reject("command argv executable differs from executable binding")


def _same_external_executable(binding: dict[str, Any]) -> bool:
    try:
        return _external_executable_binding(binding["path"]) == binding
    except (DurableLongTaskRejected, KeyError, TypeError):
        return False


def _launch_id(launch_body: dict[str, Any]) -> str:
    return _LAUNCH_ID_PREFIX + _sha256_bytes(_canonical_bytes(launch_body))


def _state_digest(state: dict[str, Any]) -> str:
    body = dict(state)
    body.pop("state_sha256", None)
    return _STATE_DIGEST_PREFIX + _sha256_bytes(_canonical_bytes(body))


def _validate_launch(value: Any) -> dict[str, Any]:
    launch = _exact_fields(value, {
        "schema", "launch_id", "task_id", "checkout", "entrypoint",
        "state_directory", "state_directory_binding", "output_path",
        "output_claim_path", "progress_paths", "protected_input_roots",
        "heartbeat_seconds", "command", "environment", "authority_boundaries"},
        "durable launch")
    if launch["schema"] != LAUNCH_SCHEMA:
        _reject("durable launch schema changed")
    body = dict(launch)
    claimed_id = body.pop("launch_id")
    if type(claimed_id) is not str or claimed_id != _launch_id(body):
        _reject("durable launch ID does not recompute")
    if type(launch["task_id"]) is not str or _TASK_ID.fullmatch(launch["task_id"]) is None:
        _reject("task ID is malformed")
    _validate_checkout(launch["checkout"])
    if (type(launch["entrypoint"]) is not str or
            launch["entrypoint"] != launch["checkout"]["entrypoint_source"]["path"]):
        _reject("entrypoint differs from checkout binding")
    for key in ("state_directory", "output_path", "output_claim_path"):
        if type(launch[key]) is not str or not os.path.isabs(launch[key]):
            _reject("launch path is malformed")
    _validate_path_binding(
        launch["state_directory_binding"], "state directory", {"directory"})
    if launch["state_directory_binding"]["path"] != launch["state_directory"]:
        _reject("state directory path binding differs")
    if launch["output_claim_path"] != launch["output_path"] + OUTPUT_CLAIM_SUFFIX:
        _reject("output claim path differs")
    if (type(launch["progress_paths"]) is not list or not launch["progress_paths"] or
            any(type(path) is not str or not os.path.isabs(path)
                for path in launch["progress_paths"]) or
            len(set(launch["progress_paths"])) != len(launch["progress_paths"])):
        _reject("progress paths are malformed")
    if any(not _path_contains(launch["output_path"], path)
           for path in launch["progress_paths"]):
        _reject("progress path is outside output")
    if type(launch["protected_input_roots"]) is not list or not launch["protected_input_roots"]:
        _reject("protected input roots are absent")
    protected_paths: list[str] = []
    for index, binding in enumerate(launch["protected_input_roots"]):
        _validate_path_binding(
            binding, "protected input %d" % index, {"regular_file", "directory"})
        if binding["path"] in protected_paths:
            _reject("protected input roots repeat")
        protected_paths.append(binding["path"])
    if launch["checkout"]["repo_binding"] not in launch["protected_input_roots"]:
        _reject("checkout repository is not a protected input root")
    mutable_roots = [
        launch["state_directory"], launch["output_path"],
        launch["output_claim_path"], *launch["progress_paths"]]
    _require_bidirectional_disjoint(
        launch["state_directory"], launch["output_path"], "state/output")
    _require_bidirectional_disjoint(
        launch["state_directory"], launch["output_claim_path"], "state/claim")
    _require_bidirectional_disjoint(
        launch["output_path"], launch["output_claim_path"], "output/claim")
    for progress_path in launch["progress_paths"]:
        _require_bidirectional_disjoint(
            progress_path, launch["state_directory"], "progress/state")
        _require_bidirectional_disjoint(
            progress_path, launch["output_claim_path"], "progress/claim")
    for protected_path in protected_paths:
        for mutable in mutable_roots:
            _require_bidirectional_disjoint(
                protected_path, mutable, "protected input/mutable")
    if (not _is_number(launch["heartbeat_seconds"]) or
            not 0.05 <= float(launch["heartbeat_seconds"]) <= 60.0):
        _reject("heartbeat seconds are malformed")
    _validate_command_binding(launch["command"])
    if launch["command"]["argv"].count(launch["entrypoint"]) != 1:
        _reject("entrypoint command binding changed")
    if launch["command"]["argv"].count(launch["output_path"]) != 1:
        _reject("output command binding changed")
    _validate_environment_binding(launch["environment"])
    _require_authority_boundary(launch["authority_boundaries"], "launch")
    return launch


def _claim_for_launch(launch: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": CLAIM_SCHEMA,
        "launch_id": launch["launch_id"],
        "task_id": launch["task_id"],
        "state_directory": launch["state_directory"],
        "state_directory_binding": launch["state_directory_binding"],
        "output_path": launch["output_path"],
        "authority_boundaries": _authority_boundary(),
    }


def _validate_claim(value: Any, launch: dict[str, Any]) -> dict[str, Any]:
    claim = _exact_fields(value, {
        "schema", "launch_id", "task_id", "state_directory",
        "state_directory_binding", "output_path", "authority_boundaries"},
        "output claim")
    _validate_path_binding(claim["state_directory_binding"], "claim state", {"directory"})
    _require_authority_boundary(claim["authority_boundaries"], "claim")
    if claim != _claim_for_launch(launch):
        _reject("output claim does not exactly match launch")
    return claim


def _progress_row(path: str) -> dict[str, Any]:
    return {
        "path": path,
        "exists": False,
        "regular_file_count": 0,
        "directory_count": 0,
        "symlink_count": 0,
        "other_count": 0,
        "regular_file_bytes": 0,
        "latest_mtime_ns": None,
        "scan_error": None,
    }


def _account_metadata(row: dict[str, Any], metadata: os.stat_result) -> None:
    previous = row["latest_mtime_ns"]
    row["latest_mtime_ns"] = (
        metadata.st_mtime_ns if previous is None else
        max(previous, metadata.st_mtime_ns))
    kind = _kind_from_mode(metadata.st_mode)
    if kind == "regular_file":
        row["regular_file_count"] += 1
        row["regular_file_bytes"] += metadata.st_size
    elif kind == "directory":
        row["directory_count"] += 1
    elif kind == "symbolic_link":
        row["symlink_count"] += 1
    else:
        row["other_count"] += 1


def _scan_directory_fd(descriptor: int, row: dict[str, Any]) -> None:
    with os.scandir(descriptor) as entries:
        for entry in entries:
            try:
                metadata = entry.stat(follow_symlinks=False)
                _account_metadata(row, metadata)
                if stat.S_ISDIR(metadata.st_mode):
                    child = os.open(
                        entry.name,
                        os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) |
                        getattr(os, "O_NOFOLLOW", 0), dir_fd=descriptor)
                    try:
                        _scan_directory_fd(child, row)
                    finally:
                        os.close(child)
            except OSError as exc:
                if row["scan_error"] is None:
                    row["scan_error"] = type(exc).__name__


def _path_progress(path: str) -> dict[str, Any]:
    row = _progress_row(path)
    try:
        descriptor = _open_path_nofollow(
            path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENOTDIR):
            row["exists"] = True
            row["scan_error"] = "SYMLINK_COMPONENT_REJECTED"
        elif exc.errno != errno.ENOENT:
            row["scan_error"] = type(exc).__name__
        return row
    try:
        row["exists"] = True
        metadata = os.fstat(descriptor)
        _account_metadata(row, metadata)
        if stat.S_ISDIR(metadata.st_mode):
            _scan_directory_fd(descriptor, row)
    except OSError as exc:
        row["scan_error"] = type(exc).__name__
    finally:
        os.close(descriptor)
    return row


def _progress_snapshot(paths: list[str]) -> list[dict[str, Any]]:
    return [_path_progress(path) for path in paths]


def _validate_progress(value: Any, launch: dict[str, Any]) -> None:
    if type(value) is not list or len(value) not in (0, len(launch["progress_paths"])):
        _reject("progress snapshot has wrong length")
    if not value:
        return
    fields = {"path", "exists", "regular_file_count", "directory_count",
              "symlink_count", "other_count", "regular_file_bytes",
              "latest_mtime_ns", "scan_error"}
    for row, expected_path in zip(value, launch["progress_paths"]):
        row = _exact_fields(row, fields, "progress row")
        if row["path"] != expected_path or type(row["exists"]) is not bool:
            _reject("progress row identity is malformed")
        for key in ("regular_file_count", "directory_count", "symlink_count",
                    "other_count", "regular_file_bytes"):
            if not _is_int(row[key]) or row[key] < 0:
                _reject("progress row counter is malformed")
        if (row["latest_mtime_ns"] is not None and
                (not _is_int(row["latest_mtime_ns"]) or row["latest_mtime_ns"] < 0)):
            _reject("progress row mtime is malformed")
        if row["scan_error"] is not None and type(row["scan_error"]) is not str:
            _reject("progress row error is malformed")


def _file_observation(path: str) -> dict[str, Any]:
    try:
        descriptor = _open_path_nofollow(path, os.O_RDONLY)
        with os.fdopen(descriptor, "rb") as stream:
            raw = stream.read()
    except OSError as exc:
        return {"available": False, "error": type(exc).__name__,
                "byte_count": None, "sha256": None}
    return {"available": True, "error": None,
            "byte_count": len(raw), "sha256": _sha256_bytes(raw)}


def _validate_file_observation(value: Any, label: str) -> None:
    observation = _exact_fields(
        value, {"available", "error", "byte_count", "sha256"}, label)
    if type(observation["available"]) is not bool:
        _reject("%s availability is malformed" % label)
    if observation["available"]:
        if (observation["error"] is not None or
                not _is_int(observation["byte_count"]) or observation["byte_count"] < 0 or
                type(observation["sha256"]) is not str or
                re.fullmatch(r"[0-9a-f]{64}", observation["sha256"]) is None):
            _reject("%s available observation is malformed" % label)
    elif (type(observation["error"]) is not str or
          observation["byte_count"] is not None or observation["sha256"] is not None):
        _reject("%s unavailable observation is malformed" % label)


def _termination(returncode: int) -> dict[str, Any]:
    return {
        "wait_status_available": True,
        "exit_code": returncode if returncode >= 0 else None,
        "signal_number": -returncode if returncode < 0 else None,
        "signal_name": signal.Signals(-returncode).name if returncode < 0 else None,
        "zero_exit_is_scientific_pass": False,
    }


def _validate_termination(value: Any) -> None:
    termination = _exact_fields(value, {
        "wait_status_available", "exit_code", "signal_number", "signal_name",
        "zero_exit_is_scientific_pass"}, "termination")
    if termination["wait_status_available"] is not True:
        _reject("recorded termination lacks a real wait status")
    if termination["zero_exit_is_scientific_pass"] is not False:
        _reject("termination grants scientific authority")
    exit_code = termination["exit_code"]
    signal_number = termination["signal_number"]
    if exit_code is not None:
        if not _is_int(exit_code) or exit_code < 0 or signal_number is not None or termination["signal_name"] is not None:
            _reject("exit termination is malformed")
    else:
        if (not _is_int(signal_number) or signal_number <= 0 or
                type(termination["signal_name"]) is not str):
            _reject("signal termination is malformed")


def _validate_timing(value: Any, final: bool) -> None:
    running_fields = {"started_at_epoch_ns", "started_at_utc",
                      "wall_seconds_observed", "timing_is_operational_only"}
    final_fields = running_fields | {
        "exited_at_epoch_ns", "exited_at_utc", "user_cpu_seconds_observed",
        "system_cpu_seconds_observed", "max_rss_platform_units_observed",
        "swaps_observed"}
    timing = _exact_fields(value, final_fields if final else running_fields, "timing")
    for key in ("started_at_epoch_ns", * (("exited_at_epoch_ns",) if final else ())):
        if not _is_int(timing[key]) or timing[key] < 0:
            _reject("timing epoch is malformed")
    for key in ("started_at_utc", * (("exited_at_utc",) if final else ())):
        if type(timing[key]) is not str:
            _reject("timing UTC field is malformed")
    numeric = ["wall_seconds_observed"]
    if final:
        numeric.extend(["user_cpu_seconds_observed", "system_cpu_seconds_observed",
                        "max_rss_platform_units_observed", "swaps_observed"])
    if any(not _is_number(timing[key]) or timing[key] < 0 for key in numeric):
        _reject("timing measurement is malformed")
    if timing["timing_is_operational_only"] is not True:
        _reject("timing is not operational-only")


_STATE_FIELDS = {
    "schema", "launch_id", "task_id", "state_directory_binding",
    "state_sequence", "previous_state_sha256", "state_sha256",
    "operational_status", "created_at_epoch_ns", "created_at_utc",
    "supervisor_pid", "supervisor_pgid", "child_pid", "child_pgid",
    "heartbeat_sequence", "heartbeat_at_epoch_ns", "heartbeat_at_utc",
    "process_group_drained", "progress", "timing", "termination",
    "stdout", "stderr", "checkout_at_exit", "executable_unchanged_at_exit",
    "protected_inputs_at_exit", "postflight_complete", "failure",
    "authority_boundaries",
}


def _validate_state(value: Any, launch: dict[str, Any]) -> dict[str, Any]:
    state = _exact_fields(value, _STATE_FIELDS, "durable state")
    if state["schema"] != STATE_SCHEMA or state["launch_id"] != launch["launch_id"] or state["task_id"] != launch["task_id"]:
        _reject("state identity differs from launch")
    if (not _is_int(state["state_sequence"]) or state["state_sequence"] < 0 or
            (state["previous_state_sha256"] is not None and
             (type(state["previous_state_sha256"]) is not str or
              re.fullmatch(
                  re.escape(_STATE_DIGEST_PREFIX) + r"[0-9a-f]{64}",
                  state["previous_state_sha256"]) is None)) or
            type(state["state_sha256"]) is not str or
            state["state_sha256"] != _state_digest(state)):
        _reject("state self-hash or sequence is malformed")
    if ((state["state_sequence"] == 0) !=
            (state["previous_state_sha256"] is None)):
        _reject("state hash-chain origin is malformed")
    _validate_path_binding(state["state_directory_binding"], "state directory", {"directory"})
    if state["state_directory_binding"] != launch["state_directory_binding"]:
        _reject("state directory binding differs from launch")
    status_value = state["operational_status"]
    if status_value not in _TERMINAL_OPERATIONAL_STATES | _NONTERMINAL_OPERATIONAL_STATES:
        _reject("operational status is unknown")
    if (not _is_int(state["created_at_epoch_ns"]) or state["created_at_epoch_ns"] < 0 or
            type(state["created_at_utc"]) is not str or
            not _is_int(state["heartbeat_sequence"]) or state["heartbeat_sequence"] < 0):
        _reject("state time or heartbeat sequence is malformed")
    for key in ("supervisor_pid", "supervisor_pgid", "child_pid", "child_pgid"):
        if state[key] is not None and (not _is_int(state[key]) or state[key] <= 0):
            _reject("state process identity is malformed")
    for key in ("heartbeat_at_epoch_ns",):
        if state[key] is not None and (not _is_int(state[key]) or state[key] < 0):
            _reject("heartbeat epoch is malformed")
    if state["heartbeat_at_utc"] is not None and type(state["heartbeat_at_utc"]) is not str:
        _reject("heartbeat UTC is malformed")
    if state["process_group_drained"] is not None and type(state["process_group_drained"]) is not bool:
        _reject("process-group drained flag is not boolean")
    _validate_progress(state["progress"], launch)
    _require_authority_boundary(state["authority_boundaries"], "state")
    prepared = status_value == "PREPARED_NOT_STARTED"
    has_child = state["child_pid"] is not None and state["child_pgid"] is not None
    has_wait = state["termination"] is not None
    terminal = status_value in _TERMINAL_OPERATIONAL_STATES
    draining = status_value == "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"
    failure_status = status_value in {
        "SUPERVISOR_PRECHILD_FAILURE_NO_WAIT_STATUS",
        "SUPERVISOR_FAILURE_NO_WAIT_STATUS"}
    if prepared:
        if any(state[key] is not None for key in (
                "supervisor_pid", "supervisor_pgid", "child_pid", "child_pgid",
                "heartbeat_at_epoch_ns", "heartbeat_at_utc", "process_group_drained",
                "timing", "termination", "failure")):
            _reject("prepared state claims activity")
        if state["progress"] != [] or state["postflight_complete"] is not False:
            _reject("prepared state contains progress or postflight")
    else:
        if state["supervisor_pid"] is None or state["supervisor_pgid"] is None:
            _reject("active state lacks supervisor identity")
    if status_value == "SUPERVISOR_PRECHILD_FAILURE_NO_WAIT_STATUS" and has_child:
        _reject("prechild failure contains child identity")
    if status_value in {"CHILD_STARTED", "PROCESS_RUNNING", "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"} | _TERMINAL_OPERATIONAL_STATES and not has_child:
        _reject("child state lacks child identity")
    if has_child and state["child_pid"] != state["child_pgid"]:
        _reject("child process and process-group identities differ")
    if status_value == "CHILD_STARTED" and state["progress"] != []:
        _reject("minimal child-started record contains fallible progress")
    if status_value in ({"PROCESS_RUNNING", "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"} |
                        _TERMINAL_OPERATIONAL_STATES) and not state["progress"]:
        _reject("running/wait state lacks its full progress vector")
    if has_wait:
        _validate_termination(state["termination"])
    if (terminal or draining) != has_wait:
        _reject("wait status and operational status disagree")
    if terminal and state["process_group_drained"] is not True:
        _reject("terminal state has a nonempty process group")
    if draining and state["process_group_drained"] is not False:
        _reject("draining state must record a nonempty process group")
    if status_value in {"CHILD_STARTED", "PROCESS_RUNNING"} and state["process_group_drained"] is not False:
        _reject("live child state must record an undrained group")
    if not has_wait and terminal:
        _reject("no-wait state is terminal")
    if failure_status:
        if (has_wait or type(state["failure"]) is not dict or
                state["process_group_drained"] is not None):
            _reject("no-wait failure state is malformed")
        _exact_fields(state["failure"], {"type", "message"}, "failure")
        if any(type(state["failure"][key]) is not str for key in ("type", "message")):
            _reject("failure details are malformed")
    elif state["failure"] is not None:
        _reject("nonfailure state contains failure details")
    if terminal:
        exit_code = state["termination"]["exit_code"]
        if status_value == "PROCESS_EXITED_ZERO" and exit_code != 0:
            _reject("zero terminal state lacks exit code zero")
        if (status_value == "PROCESS_EXITED_NONZERO" and
                (not _is_int(exit_code) or exit_code <= 0)):
            _reject("nonzero terminal state lacks a positive exit code")
        if status_value == "PROCESS_EXITED_SIGNAL" and exit_code is not None:
            _reject("signal terminal state contains an exit code")
    if state["timing"] is not None:
        _validate_timing(state["timing"], state["postflight_complete"] is True)
    if type(state["postflight_complete"]) is not bool:
        _reject("postflight flag is not boolean")
    if state["postflight_complete"]:
        if not terminal:
            _reject("nonterminal state claims complete postflight")
        _validate_file_observation(state["stdout"], "stdout")
        _validate_file_observation(state["stderr"], "stderr")
        checkout_exit = _exact_fields(
            state["checkout_at_exit"], {"same_clean_detached_exact_commit", "error"},
            "checkout at exit")
        if type(checkout_exit["same_clean_detached_exact_commit"]) is not bool:
            _reject("checkout-at-exit boolean is malformed")
        if checkout_exit["error"] is not None and type(checkout_exit["error"]) is not str:
            _reject("checkout-at-exit error is malformed")
        if type(state["executable_unchanged_at_exit"]) is not bool:
            _reject("executable-at-exit boolean is malformed")
        if (type(state["protected_inputs_at_exit"]) is not list or
                len(state["protected_inputs_at_exit"]) != len(launch["protected_input_roots"]) or
                any(type(item) is not bool for item in state["protected_inputs_at_exit"])):
            _reject("protected-input exit observations are malformed")
    else:
        if any(state[key] is not None for key in (
                "stdout", "stderr", "checkout_at_exit",
                "executable_unchanged_at_exit", "protected_inputs_at_exit")):
            _reject("incomplete postflight contains final observations")
    return state


def _initial_state(launch: dict[str, Any]) -> dict[str, Any]:
    now = time.time_ns()
    state = {
        "schema": STATE_SCHEMA, "launch_id": launch["launch_id"],
        "task_id": launch["task_id"],
        "state_directory_binding": launch["state_directory_binding"],
        "state_sequence": 0, "previous_state_sha256": None,
        "state_sha256": "",
        "operational_status": "PREPARED_NOT_STARTED",
        "created_at_epoch_ns": now, "created_at_utc": _utc_from_ns(now),
        "supervisor_pid": None, "supervisor_pgid": None,
        "child_pid": None, "child_pgid": None,
        "heartbeat_sequence": 0, "heartbeat_at_epoch_ns": None,
        "heartbeat_at_utc": None, "process_group_drained": None,
        "progress": [], "timing": None, "termination": None,
        "stdout": None, "stderr": None, "checkout_at_exit": None,
        "executable_unchanged_at_exit": None, "protected_inputs_at_exit": None,
        "postflight_complete": False, "failure": None,
        "authority_boundaries": _authority_boundary(),
    }
    state["state_sha256"] = _state_digest(state)
    return state


def _heartbeat_base(state: dict[str, Any], status_value: str) -> dict[str, Any]:
    now = time.time_ns()
    updated = dict(state)
    updated.update({
        "state_sequence": int(state["state_sequence"]) + 1,
        "previous_state_sha256": state["state_sha256"],
        "state_sha256": "",
        "operational_status": status_value,
        "supervisor_pid": os.getpid(), "supervisor_pgid": os.getpgrp(),
        "heartbeat_sequence": int(state["heartbeat_sequence"]) + 1,
        "heartbeat_at_epoch_ns": now, "heartbeat_at_utc": _utc_from_ns(now),
        "authority_boundaries": _authority_boundary(),
    })
    return updated


def _seal_state(state: dict[str, Any]) -> dict[str, Any]:
    state["state_sha256"] = _state_digest(state)
    return state


def _child_started_state(state: dict[str, Any], child_pid: int,
                         started_epoch_ns: int) -> dict[str, Any]:
    updated = _heartbeat_base(state, "CHILD_STARTED")
    updated.update({
        "child_pid": child_pid, "child_pgid": child_pid,
        "process_group_drained": False,
        "timing": {
            "started_at_epoch_ns": started_epoch_ns,
            "started_at_utc": _utc_from_ns(started_epoch_ns),
            "wall_seconds_observed": 0.0,
            "timing_is_operational_only": True,
        },
    })
    return _seal_state(updated)


def _running_state(state: dict[str, Any], launch: dict[str, Any],
                   started_epoch_ns: int, started_monotonic_ns: int,
                   status_value: str = "PROCESS_RUNNING") -> dict[str, Any]:
    updated = _heartbeat_base(state, status_value)
    updated.update({
        "progress": _progress_snapshot(launch["progress_paths"]),
        "timing": {
            "started_at_epoch_ns": started_epoch_ns,
            "started_at_utc": _utc_from_ns(started_epoch_ns),
            "wall_seconds_observed": max(
                0.0, (time.monotonic_ns() - started_monotonic_ns) / 1_000_000_000),
            "timing_is_operational_only": True,
        },
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _draining_heartbeat_state(
        state: dict[str, Any], launch: dict[str, Any], returncode: int,
        started_epoch_ns: int, started_monotonic_ns: int) -> dict[str, Any]:
    updated = _heartbeat_base(
        state, "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT")
    updated.update({
        "progress": _progress_snapshot(launch["progress_paths"]),
        "timing": {
            "started_at_epoch_ns": started_epoch_ns,
            "started_at_utc": _utc_from_ns(started_epoch_ns),
            "wall_seconds_observed": max(
                0.0, (time.monotonic_ns() - started_monotonic_ns) /
                1_000_000_000),
            "timing_is_operational_only": True,
        },
        "termination": _termination(returncode),
        "process_group_drained": False,
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _direct_wait_state(state: dict[str, Any], returncode: int) -> dict[str, Any]:
    """Record wait status before any fallible progress or postflight work."""
    updated = _heartbeat_base(state, "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT")
    updated.update({
        "termination": _termination(returncode),
        "process_group_drained": False,
        "postflight_complete": False,
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _terminal_status(returncode: int) -> str:
    if returncode == 0:
        return "PROCESS_EXITED_ZERO"
    if returncode < 0:
        return "PROCESS_EXITED_SIGNAL"
    return "PROCESS_EXITED_NONZERO"


def _terminal_minimal_state(state: dict[str, Any], returncode: int) -> dict[str, Any]:
    updated = _heartbeat_base(state, _terminal_status(returncode))
    updated.update({
        "termination": _termination(returncode),
        "process_group_drained": True,
        "postflight_complete": False,
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _final_state(state: dict[str, Any], returncode: int,
                 launch: dict[str, Any], started_epoch_ns: int,
                 started_monotonic_ns: int, stdout_path: str,
                 stderr_path: str) -> dict[str, Any]:
    now = time.time_ns()
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    updated = _heartbeat_base(state, _terminal_status(returncode))
    updated.update({
        "progress": _progress_snapshot(launch["progress_paths"]),
        "timing": {
            "started_at_epoch_ns": started_epoch_ns,
            "started_at_utc": _utc_from_ns(started_epoch_ns),
            "exited_at_epoch_ns": now, "exited_at_utc": _utc_from_ns(now),
            "wall_seconds_observed": max(
                0.0, (time.monotonic_ns() - started_monotonic_ns) / 1_000_000_000),
            "user_cpu_seconds_observed": max(0.0, float(usage.ru_utime)),
            "system_cpu_seconds_observed": max(0.0, float(usage.ru_stime)),
            "max_rss_platform_units_observed": max(0, int(usage.ru_maxrss)),
            "swaps_observed": max(0, int(usage.ru_nswap)),
            "timing_is_operational_only": True,
        },
        "termination": _termination(returncode), "process_group_drained": True,
        "stdout": _file_observation(stdout_path),
        "stderr": _file_observation(stderr_path),
        "checkout_at_exit": _require_same_checkout(
            launch["checkout"], __file__, launch["entrypoint"]),
        "executable_unchanged_at_exit": _same_external_executable(
            launch["command"]["executable"]),
        "protected_inputs_at_exit": [
            _same_path_binding(binding, "protected input")
            for binding in launch["protected_input_roots"]],
        "postflight_complete": True, "failure": None,
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _failure_state(state: dict[str, Any], exc: BaseException,
                   prechild: bool) -> dict[str, Any]:
    updated = _heartbeat_base(
        state, "SUPERVISOR_PRECHILD_FAILURE_NO_WAIT_STATUS" if prechild
        else "SUPERVISOR_FAILURE_NO_WAIT_STATUS")
    updated.update({
        "termination": None, "process_group_drained": None,
        "postflight_complete": False,
        "failure": {"type": type(exc).__name__, "message": str(exc)},
        "stdout": None, "stderr": None, "checkout_at_exit": None,
        "executable_unchanged_at_exit": None, "protected_inputs_at_exit": None,
        "authority_boundaries": _authority_boundary(),
    })
    return _seal_state(updated)


def _persist_state(path: str, state: dict[str, Any],
                   launch: dict[str, Any]) -> None:
    _validate_state(state, launch)
    prior = _validate_state(
        _load_canonical_json(path, "prior durable operational state"), launch)
    if (state["state_sequence"] != prior["state_sequence"] + 1 or
            state["previous_state_sha256"] != prior["state_sha256"]):
        _reject("state write does not extend the persisted hash chain")
    _atomic_write_json(path, state)


def _persist_initial_state(path: str, state: dict[str, Any],
                           launch: dict[str, Any]) -> None:
    _validate_state(state, launch)
    if state["state_sequence"] != 0 or state["previous_state_sha256"] is not None:
        _reject("initial state is not a hash-chain origin")
    _write_new_bytes(path, _canonical_bytes(state))


def _process_group_exists(pgid: Any) -> bool:
    if not _is_int(pgid) or pgid <= 0:
        return False
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _pid_exists(pid: Any) -> bool:
    if not _is_int(pid) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _load_joined_state(state_directory: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    direct = os.path.abspath(state_directory)
    binding = _path_binding(direct, "state directory", {"directory"})
    launch = _validate_launch(_load_canonical_json(
        os.path.join(direct, LAUNCH_FILE), "durable launch binding"))
    if launch["state_directory"] != direct or launch["state_directory_binding"] != binding:
        _reject("queried state directory differs from launch binding")
    claim = _validate_claim(_load_canonical_json(
        launch["output_claim_path"], "exclusive output claim"), launch)
    state = _validate_state(_load_canonical_json(
        os.path.join(direct, STATE_FILE), "durable operational state"), launch)
    return launch, state, claim


def _supervise(state_directory: str, expected_launch_id: str,
               expected_state_device: int, expected_state_inode: int) -> int:
    direct = os.path.abspath(state_directory)
    actual_binding = _path_binding(direct, "state directory", {"directory"})
    if (type(expected_launch_id) is not str or
            not _is_int(expected_state_device) or not _is_int(expected_state_inode) or
            actual_binding["device"] != expected_state_device or
            actual_binding["inode"] != expected_state_inode):
        _reject("internal child argv state-directory binding differs")
    lock_path = os.path.join(direct, SUPERVISOR_LOCK_FILE)
    lock_descriptor = _open_path_nofollow(
        lock_path, os.O_RDWR | os.O_CREAT, 0o600)
    lock_stream = os.fdopen(lock_descriptor, "a+")
    try:
        try:
            fcntl.flock(lock_stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            _reject("a durable supervisor already owns this state directory")
        launch, state, _claim = _load_joined_state(direct)
        if launch["launch_id"] != expected_launch_id:
            _reject("internal child argv launch ID differs")
        if state["operational_status"] != "PREPARED_NOT_STARTED":
            _reject("durable state is not eligible for a first child launch")
        state_path = os.path.join(direct, STATE_FILE)
        stdout_path = os.path.join(direct, STDOUT_FILE)
        stderr_path = os.path.join(direct, STDERR_FILE)
        child = None
        wait_recorded = False
        try:
            if _environment_binding(dict(os.environ)) != launch["environment"]:
                _reject("detached supervisor environment differs from launch binding")
            checkout = _require_clean_detached_exact_checkout(
                launch["checkout"]["repo"], launch["checkout"]["commit"],
                __file__, launch["entrypoint"])
            if checkout != launch["checkout"]:
                _reject("detached supervisor checkout differs from launch binding")
            if not _same_external_executable(launch["command"]["executable"]):
                _reject("command executable changed before child launch")
            try:
                output_descriptor = _open_path_nofollow(
                    launch["output_path"], os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
            except FileNotFoundError:
                pass
            else:
                os.close(output_descriptor)
                _reject("fresh output appeared before child launch")
            _validate_claim(_load_canonical_json(
                launch["output_claim_path"], "exclusive output claim"), launch)
            stdout_descriptor = _open_path_nofollow(
                stdout_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            stderr_descriptor = _open_path_nofollow(
                stderr_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(stdout_descriptor, "wb", buffering=0) as stdout_stream, os.fdopen(
                    stderr_descriptor, "wb", buffering=0) as stderr_stream:
                if not all(_same_path_binding(binding, "protected input")
                           for binding in launch["protected_input_roots"]):
                    _reject("a protected input root changed before child launch")
                started_epoch_ns = time.time_ns()
                started_monotonic_ns = time.monotonic_ns()
                child = subprocess.Popen(
                    launch["command"]["argv"], cwd=launch["checkout"]["repo"],
                    env=dict(os.environ), stdin=subprocess.DEVNULL,
                    stdout=stdout_stream, stderr=stderr_stream,
                    start_new_session=True)
                # This minimal child identity record precedes fallible progress.
                state = _child_started_state(state, child.pid, started_epoch_ns)
                _persist_state(state_path, state, launch)
                state = _running_state(
                    state, launch, started_epoch_ns, started_monotonic_ns)
                _persist_state(state_path, state, launch)
                heartbeat = float(launch["heartbeat_seconds"])
                next_heartbeat = time.monotonic() + heartbeat
                returncode: int | None = None
                while returncode is None:
                    returncode = child.poll()
                    if returncode is not None:
                        # Persist real wait status before fallible progress.
                        state = _direct_wait_state(state, returncode)
                        _persist_state(state_path, state, launch)
                        wait_recorded = True
                        break
                    now = time.monotonic()
                    if now >= next_heartbeat:
                        state = _running_state(
                            state, launch, started_epoch_ns, started_monotonic_ns)
                        _persist_state(state_path, state, launch)
                        next_heartbeat = now + heartbeat
                    time.sleep(min(0.05, max(0.005, next_heartbeat - now)))
                while _process_group_exists(child.pid):
                    now = time.monotonic()
                    if now >= next_heartbeat:
                        state = _draining_heartbeat_state(
                            state, launch, returncode, started_epoch_ns,
                            started_monotonic_ns)
                        _persist_state(state_path, state, launch)
                        next_heartbeat = now + heartbeat
                    time.sleep(min(0.05, max(0.005, next_heartbeat - now)))
                state = _terminal_minimal_state(state, returncode)
                _persist_state(state_path, state, launch)
                stdout_stream.flush(); os.fsync(stdout_stream.fileno())
                stderr_stream.flush(); os.fsync(stderr_stream.fileno())
            state = _final_state(
                state, returncode, launch, started_epoch_ns,
                started_monotonic_ns, stdout_path, stderr_path)
            _persist_state(state_path, state, launch)
            return 0
        except BaseException as exc:
            try:
                if not wait_recorded:
                    state = _failure_state(state, exc, child is None)
                    _persist_state(state_path, state, launch)
                # With a real wait status, the last already-fsynced draining or
                # terminal record is the authoritative operational evidence.
            except BaseException:
                pass
            raise
    finally:
        lock_stream.close()


def _prepare_launch_body(arguments: argparse.Namespace,
                         command: list[str]) -> dict[str, Any]:
    repo = os.path.abspath(arguments.repo)
    entrypoint = os.path.abspath(arguments.entrypoint)
    checkout = _require_clean_detached_exact_checkout(
        repo, arguments.expected_commit, __file__, entrypoint)
    state_directory = _require_fresh_external_path(
        arguments.state_dir, repo, "state directory")
    output_path = _require_fresh_external_path(
        arguments.output_path, repo, "task output")
    claim_path = output_path + OUTPUT_CLAIM_SUFFIX
    _require_fresh_external_path(claim_path, repo, "output claim")
    _require_bidirectional_disjoint(state_directory, output_path, "state/output")
    _require_bidirectional_disjoint(state_directory, claim_path, "state/claim")
    _require_bidirectional_disjoint(output_path, claim_path, "output/claim")
    progress_paths = _require_progress_paths(list(arguments.progress_path), output_path)
    for path in progress_paths:
        _require_bidirectional_disjoint(path, state_directory, "progress/state")
        _require_bidirectional_disjoint(path, claim_path, "progress/claim")
    mutable_paths = [state_directory, output_path, claim_path, *progress_paths]
    protected = _protected_input_bindings(
        list(arguments.protected_input_root), repo, mutable_paths)
    if (not _is_number(arguments.heartbeat_seconds) or
            not 0.05 <= float(arguments.heartbeat_seconds) <= 60.0):
        _reject("heartbeat seconds must be between 0.05 and 60")
    if type(arguments.task_id) is not str or _TASK_ID.fullmatch(arguments.task_id) is None:
        _reject("task ID is malformed")
    environment = _environment_binding(dict(os.environ))
    return {
        "schema": LAUNCH_SCHEMA, "task_id": arguments.task_id,
        "checkout": checkout, "entrypoint": entrypoint,
        "state_directory": state_directory, "output_path": output_path,
        "output_claim_path": claim_path, "progress_paths": progress_paths,
        "protected_input_roots": protected,
        "heartbeat_seconds": arguments.heartbeat_seconds,
        "command": _command_binding(command, entrypoint, output_path),
        "environment": environment,
        "authority_boundaries": _authority_boundary(),
    }


def _launch(arguments: argparse.Namespace, command: list[str]) -> int:
    if arguments.run is not True:
        _reject("launch requires --run; default is no run")
    body = _prepare_launch_body(arguments, command)
    state_directory = body["state_directory"]
    if state_directory == body["output_claim_path"]:
        _reject("state directory and output claim must differ")
    try:
        os.mkdir(state_directory, 0o700)
    except FileExistsError:
        _reject("state directory was created concurrently")
    _fsync_directory(os.path.dirname(state_directory))
    body["state_directory_binding"] = _path_binding(
        state_directory, "state directory", {"directory"})
    launch = {**body, "launch_id": _launch_id(body)}
    _validate_launch(launch)
    launch_path = os.path.join(state_directory, LAUNCH_FILE)
    state_path = os.path.join(state_directory, STATE_FILE)
    _write_new_bytes(launch_path, _canonical_bytes(launch))
    _persist_initial_state(state_path, _initial_state(launch), launch)
    try:
        _write_new_bytes(
            launch["output_claim_path"], _canonical_bytes(_claim_for_launch(launch)))
    except FileExistsError:
        _reject("task output was claimed concurrently")
    supervisor_log_path = os.path.join(state_directory, SUPERVISOR_LOG_FILE)
    log_descriptor = _open_path_nofollow(
        supervisor_log_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(log_descriptor, "wb", buffering=0) as supervisor_log:
        binding = launch["state_directory_binding"]
        process = subprocess.Popen(
            [os.path.realpath(sys.executable), "-B", __file__, "_supervise",
             "--state-dir", state_directory,
             "--expected-launch-id", launch["launch_id"],
             "--expected-state-device", str(binding["device"]),
             "--expected-state-inode", str(binding["inode"])],
            cwd=launch["checkout"]["repo"], env=dict(os.environ),
            stdin=subprocess.DEVNULL, stdout=supervisor_log,
            stderr=subprocess.STDOUT, start_new_session=True)
    deadline = time.monotonic() + _ACK_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        _joined_launch, current, _claim = _load_joined_state(state_directory)
        status_value = current["operational_status"]
        exact_supervisor = (
            current["supervisor_pid"] == process.pid and
            current["supervisor_pgid"] == process.pid)
        wait_ack = (
            status_value in ({"PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"} |
                             _TERMINAL_OPERATIONAL_STATES) and
            current["termination"] is not None and
            current["termination"]["wait_status_available"] is True)
        live_ack = status_value in {"CHILD_STARTED", "PROCESS_RUNNING"}
        if exact_supervisor and (live_ack or wait_ack):
            print("launched task_id=%s supervisor_pid=%d state=%s output=%s" % (
                launch["task_id"], process.pid, state_directory, launch["output_path"]))
            return 0
        if process.poll() is not None:
            _reject(
                "detached supervisor exited without a running or real-wait terminal ACK; "
                "state is preserved for explicit reconciliation at %s" % state_directory)
        time.sleep(0.02)
    _reject(
        "ACK_TIMEOUT_MAY_BE_LIVE_REQUIRE_STATUS_RECONCILE: detached supervisor "
        "was not killed; query state at %s (supervisor_pid=%d)" % (
            state_directory, process.pid))


def _status_observation(state: dict[str, Any]) -> dict[str, Any]:
    supervisor_exists = _pid_exists(state["supervisor_pid"])
    child_group_exists = _process_group_exists(state["child_pgid"])
    status_value = state["operational_status"]
    if status_value in _TERMINAL_OPERATIONAL_STATES:
        observed = "RECORDED_REAL_WAIT_TERMINAL_GROUP_DRAINED"
    elif supervisor_exists and child_group_exists:
        observed = "SUPERVISOR_AND_CHILD_GROUP_OBSERVED"
    elif supervisor_exists:
        observed = "SUPERVISOR_OBSERVED_NONTERMINAL"
    elif child_group_exists:
        observed = "SUPERVISOR_MISSING_CHILD_GROUP_UNVERIFIED"
    else:
        observed = "NONTERMINAL_WITHOUT_RECORDED_WAIT_TERMINAL"
    heartbeat_ns = state["heartbeat_at_epoch_ns"]
    return {
        "observed_status": observed,
        "supervisor_pid_exists": supervisor_exists,
        "child_process_group_exists_unverified": child_group_exists,
        "heartbeat_age_seconds": (
            None if heartbeat_ns is None else
            max(0.0, (time.time_ns() - heartbeat_ns) / 1_000_000_000)),
        "process_probe_is_scientific_evidence": False,
        "authority_boundaries": _authority_boundary(),
    }


def _status(arguments: argparse.Namespace) -> int:
    launch, state, claim = _load_joined_state(arguments.state_dir)
    observation = _status_observation(state)
    if arguments.json:
        sys.stdout.buffer.write(_canonical_bytes({
            "launch": launch, "state": state, "claim": claim,
            "observation": observation}))
    else:
        termination = state["termination"] or {}
        print(
            "task_id=%s operational_status=%s observed_status=%s "
            "supervisor_pid=%s child_pgid=%s exit_code=%s signal=%s "
            "heartbeat_age_seconds=%s scientific_authority=false" % (
                state["task_id"], state["operational_status"],
                observation["observed_status"], state["supervisor_pid"],
                state["child_pgid"], termination.get("exit_code"),
                termination.get("signal_name"),
                observation["heartbeat_age_seconds"]))
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="durably supervise one long verdict-inert direct argv")
    subparsers = parser.add_subparsers(dest="action")
    launch = subparsers.add_parser("launch")
    launch.add_argument("--run", action="store_true")
    launch.add_argument("--task-id", required=True)
    launch.add_argument("--state-dir", required=True)
    launch.add_argument("--output-path", required=True)
    launch.add_argument("--repo", required=True)
    launch.add_argument("--expected-commit", required=True)
    launch.add_argument("--entrypoint", required=True)
    launch.add_argument("--heartbeat-seconds", type=float, default=30.0)
    launch.add_argument("--progress-path", action="append", default=[])
    launch.add_argument("--protected-input-root", action="append", default=[])
    launch.add_argument("command", nargs=argparse.REMAINDER)
    status = subparsers.add_parser("status")
    status.add_argument("--state-dir", required=True)
    status.add_argument("--json", action="store_true")
    supervise = subparsers.add_parser("_supervise", help=argparse.SUPPRESS)
    supervise.add_argument("--state-dir", required=True)
    supervise.add_argument("--expected-launch-id", required=True)
    supervise.add_argument("--expected-state-device", required=True, type=int)
    supervise.add_argument("--expected-state-inode", required=True, type=int)
    return parser


def _dispatch(argv: list[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        if arguments.action == "launch":
            return _launch(arguments, list(arguments.command))
        if arguments.action == "status":
            return _status(arguments)
        if arguments.action == "_supervise":
            return _supervise(
                arguments.state_dir, arguments.expected_launch_id,
                arguments.expected_state_device, arguments.expected_state_inode)
        parser.print_help()
        return 0
    except DurableLongTaskRejected as exc:
        parser.error(str(exc))
    return 2


# Public operations are closed over a checked set of definitions and external
# callpoints.  A one-fault direct-definition or alias replacement is rejected
# before any launch/status action.  This is tamper evidence, not a sandbox.
_DEFINITION_NAMES = (
    "_reject", "_canonical_bytes", "_sha256_bytes", "_utc_from_ns",
    "_is_int", "_is_number", "_exact_fields", "_authority_boundary",
    "_require_authority_boundary", "_kind_from_mode", "_open_path_nofollow",
    "_path_binding", "_validate_path_binding", "_same_path_binding",
    "_fsync_directory", "_write_new_bytes", "_atomic_write_json",
    "_load_canonical_json", "_run_git", "_source_file_binding",
    "_validate_source_file_binding", "_require_clean_detached_exact_checkout",
    "_validate_checkout", "_require_same_checkout", "_path_contains",
    "_require_bidirectional_disjoint", "_require_fresh_external_path",
    "_require_progress_paths", "_protected_input_bindings",
    "_environment_binding", "_validate_environment_binding",
    "_external_executable_binding", "_validate_executable_binding",
    "_command_binding", "_validate_command_binding", "_same_external_executable",
    "_launch_id", "_state_digest", "_validate_launch", "_claim_for_launch", "_validate_claim",
    "_progress_row", "_account_metadata", "_scan_directory_fd",
    "_path_progress", "_progress_snapshot", "_validate_progress",
    "_file_observation", "_validate_file_observation", "_termination",
    "_validate_termination", "_validate_timing", "_validate_state",
    "_initial_state", "_heartbeat_base", "_seal_state", "_child_started_state",
    "_running_state", "_draining_heartbeat_state", "_direct_wait_state", "_terminal_status",
    "_terminal_minimal_state", "_final_state", "_failure_state",
    "_persist_state", "_persist_initial_state", "_process_group_exists", "_pid_exists",
    "_load_joined_state", "_supervise", "_prepare_launch_body", "_launch",
    "_status_observation", "_status", "_parser", "_dispatch",
)
_PRODUCTION_DISPATCH = _dispatch


def _guard_public_closure(
        _expected_names: tuple[str, ...] = _DEFINITION_NAMES,
        _expected_definitions: tuple[Any, ...] = tuple(
            globals()[name] for name in _DEFINITION_NAMES),
        _expected_dispatch: Any = _dispatch,
        _expected_externals: tuple[Any, ...] = (
            subprocess.Popen, subprocess.run, hashlib.sha256, json.loads,
            os.open, os.replace, os.fsync, os.mkdir, os.kill, os.killpg,
            fcntl.flock),
        _expected_reject: Any = _reject) -> None:
    """Fail closed using expectations captured outside replaceable globals."""
    current = tuple(globals().get(name) for name in _expected_names)
    if len(current) != len(_expected_definitions) or any(
            actual is not expected for actual, expected in zip(
                current, _expected_definitions)):
        _expected_reject("sealed production definition closure changed")
    if globals().get("_PRODUCTION_DISPATCH") is not _expected_dispatch:
        _expected_reject("sealed production alias closure changed")
    external = (
        subprocess.Popen, subprocess.run, hashlib.sha256, json.loads, os.open,
        os.replace, os.fsync, os.mkdir, os.kill, os.killpg, fcntl.flock,
    )
    if any(actual is not expected for actual, expected in zip(
            external, _expected_externals)):
        _expected_reject("sealed external callpoint closure changed")


def main(
        argv: list[str] | None = None,
        _expected_guard: Any = _guard_public_closure,
        _expected_dispatch: Any = _dispatch,
        _expected_reject: Any = _reject) -> int:
    """Public entry closed over the original guard and dispatch definitions."""
    if globals().get("_guard_public_closure") is not _expected_guard:
        _expected_reject("sealed public guard definition changed")
    if globals().get("_PRODUCTION_DISPATCH") is not _expected_dispatch:
        _expected_reject("sealed public dispatch alias changed")
    _expected_guard()
    return _expected_dispatch(argv)


if __name__ == "__main__":
    raise SystemExit(main())
