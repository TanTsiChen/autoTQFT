#!/usr/bin/env python3
"""Inventory tracked implementation languages and static backend boundaries.

The report is a deterministic, read-only architecture aid.  Role labels and
backend signals are lexical heuristics: they do not prove that a path executes,
owns a scientific proposition, or should be migrated.  Scientific and release
authority therefore remain false regardless of the counts reported here.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterator


REPO = Path(__file__).resolve().parent.parent
SCHEMA = "language-backend-inventory@v1"
LANGUAGE_BY_SUFFIX = {
    ".c": "c",
    ".cc": "cpp",
    ".cpp": "cpp",
    ".cxx": "cpp",
    ".h": "c_header",
    ".hh": "cpp_header",
    ".hpp": "cpp_header",
    ".jl": "julia",
    ".json": "json",
    ".lean": "lean",
    ".md": "markdown",
    ".py": "python",
    ".rs": "rust",
    ".sh": "shell",
}

PYTHON_PROCESS_RE = re.compile(
    r"\bsubprocess\.(?:Popen|run|call|check_call|check_output)\b")
PYTHON_SYMPY_RE = re.compile(r"(?m)^\s*(?:from\s+sympy\b|import\s+sympy\b)")
JULIA_IMPORT_TEMPLATE = r"(?m)^\s*(?:using|import)\s+(?:[^\n#]*\b)?{name}\b"


def _tracked_paths(repo: Path) -> list[str]:
    completed = subprocess.run(
        ["git", "-C", os.fspath(repo), "ls-files", "-z"],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return sorted(
        os.fsdecode(item)
        for item in completed.stdout.split(b"\0")
        if item
    )


def _resolved_commit(repo: Path, revision: str) -> str:
    if not isinstance(revision, str) or not revision.strip():
        raise ValueError("inventory revision must be a nonempty string")
    completed = subprocess.run(
        [
            "git", "-C", os.fspath(repo), "rev-parse", "--verify",
            revision.strip() + "^{commit}",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return completed.stdout.strip()


def _revision_entries(repo: Path, commit: str) -> list[tuple[str, str]]:
    completed = subprocess.run(
        [
            "git", "-C", os.fspath(repo), "ls-tree", "-r", "-z",
            "--full-tree", commit,
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    entries = []
    for record in completed.stdout.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        _mode, kind, raw_oid = metadata.split(b" ", 2)
        if kind != b"blob":
            continue
        path = os.fsdecode(raw_path)
        if Path(path).suffix.lower() in LANGUAGE_BY_SUFFIX:
            entries.append((path, raw_oid.decode("ascii")))
    return sorted(entries)


def _revision_files(
        repo: Path, commit: str) -> Iterator[tuple[str, bytes]]:
    """Yield selected path/blob pairs without checking out the revision."""

    entries = _revision_entries(repo, commit)
    process = subprocess.Popen(
        ["git", "-C", os.fspath(repo), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if process.stdin is None or process.stdout is None or process.stderr is None:
        process.kill()
        process.wait()
        raise RuntimeError("unable to open git cat-file batch pipes")
    try:
        for path, oid in entries:
            process.stdin.write(oid.encode("ascii") + b"\n")
            process.stdin.flush()
            header = process.stdout.readline().rstrip(b"\n")
            fields = header.split(b" ")
            if len(fields) != 3 or fields[0] != oid.encode("ascii"):
                raise RuntimeError("unexpected git cat-file batch header")
            if fields[1] != b"blob":
                raise RuntimeError("inventory tree entry did not resolve to a blob")
            size = int(fields[2])
            data = process.stdout.read(size)
            terminator = process.stdout.read(1)
            if len(data) != size or terminator != b"\n":
                raise RuntimeError("truncated git cat-file batch response")
            yield path, data
        process.stdin.close()
        error = process.stderr.read()
        returncode = process.wait()
        if returncode != 0:
            raise subprocess.CalledProcessError(
                returncode, process.args, stderr=error)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


def _line_count(data: bytes) -> int:
    if not data:
        return 0
    return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)


def _test_like(path: str) -> bool:
    parts = Path(path).parts
    name = parts[-1]
    return (
        "test" in parts
        or "tests" in parts
        or name.endswith(("_test.py", "_test.jl"))
        or name.startswith("test_")
    )


def _role(path: str, language: str) -> str:
    """Return a navigation hint, never an execution or authority decision."""

    if _test_like(path):
        return "test_or_qualification"
    if language == "python":
        if path.startswith("scripts/"):
            return "repository_control_or_tooling"
        if path.startswith("prototype/"):
            return "prototype_control_or_implementation"
    if language == "julia":
        if path.startswith("prototype/jl/src/"):
            return "exact_library_candidate"
        if path.startswith("prototype/jl/"):
            return "driver_replay_or_implementation_candidate"
    if path.startswith("docs/") or path.endswith(".md"):
        return "documentation"
    return "other"


def _signals(path: str, language: str, text: str) -> set[str]:
    signals: set[str] = set()
    if language == "python":
        julia_reference = (
            "JULIA_" in text
            or ".jl" in text
            or re.search(r"\bjulia\b", text, re.IGNORECASE) is not None
        )
        if julia_reference:
            signals.add("python_julia_reference")
        if julia_reference and PYTHON_PROCESS_RE.search(text):
            signals.add("python_direct_julia_process_candidate")
        if PYTHON_PROCESS_RE.search(text):
            signals.add("python_process_boundary")
        if PYTHON_SYMPY_RE.search(text):
            signals.add("python_sympy_import")
        if (
            "GAP_BIN" in text
            or re.search(r"\bgap(?:\.sh)?\b", text, re.IGNORECASE)
        ):
            signals.add("python_gap_reference")
    elif language == "julia":
        for package in ("Singular", "Nemo", "Hecke", "JSON"):
            if re.search(
                    JULIA_IMPORT_TEMPLATE.format(name=package), text):
                signals.add("julia_import_" + package.lower())
        if (
            "Threads." in text
            or "Threads.@" in text
            or re.search(r"\bBase\.Threads\b", text)
        ):
            signals.add("julia_threads_reference")
        if re.search(r"Dict\s*\{\s*String\s*,\s*Any\s*\}", text):
            signals.add("julia_dynamic_json_shape_candidate")
    return signals


def analyze_text(path: str, data: bytes) -> dict:
    """Analyze one tracked text candidate for tests and inventory assembly."""

    suffix = Path(path).suffix.lower()
    language = LANGUAGE_BY_SUFFIX.get(suffix)
    if language is None:
        raise ValueError("unsupported inventory suffix: " + suffix)
    text = data.decode("utf-8", errors="replace")
    return {
        "language": language,
        "lines": _line_count(data),
        "role_hint": _role(path, language),
        "signals": sorted(_signals(path, language, text)),
    }


def build_inventory(repo: Path = REPO, revision: str | None = None) -> dict:
    repo = repo.resolve()
    resolved_revision = None
    if revision is None:
        source_files = (
            (relative, (repo / relative).read_bytes())
            for relative in _tracked_paths(repo)
            if Path(relative).suffix.lower() in LANGUAGE_BY_SUFFIX
        )
    else:
        resolved_revision = _resolved_commit(repo, revision)
        source_files = _revision_files(repo, resolved_revision)
    language_files: Counter[str] = Counter()
    language_lines: Counter[str] = Counter()
    role_files: dict[str, Counter[str]] = defaultdict(Counter)
    role_paths: dict[str, dict[str, list[str]]] = defaultdict(
        lambda: defaultdict(list))
    signal_paths: dict[str, list[str]] = defaultdict(list)

    for relative, data in source_files:
        analysis = analyze_text(relative, data)
        language = analysis["language"]
        language_files[language] += 1
        language_lines[language] += analysis["lines"]
        role_files[language][analysis["role_hint"]] += 1
        role_paths[language][analysis["role_hint"]].append(relative)
        for signal in analysis["signals"]:
            signal_paths[signal].append(relative)

    languages = {
        language: {
            "files": language_files[language],
            "lines": language_lines[language],
            "role_hint_files": dict(sorted(role_files[language].items())),
            "role_hint_paths": {
                role: sorted(paths)
                for role, paths in sorted(role_paths[language].items())
            },
        }
        for language in sorted(set(LANGUAGE_BY_SUFFIX.values()))
    }
    static_signals = {
        signal: {
            "file_count": len(paths),
            "paths": sorted(paths),
        }
        for signal, paths in sorted(signal_paths.items())
    }
    return {
        "schema": SCHEMA,
        "scope": {
            "tracked_files_only": True,
            "extension_selected": True,
            "source_kind": (
                "git_revision" if resolved_revision is not None else "worktree"),
            "resolved_revision": resolved_revision,
            "runtime_reachability_proved": False,
            "role_classification": "lexical_heuristic_only",
            "migration_authority": False,
            "scientific_authority": False,
            "release_authority": False,
        },
        "languages": languages,
        "static_backend_signals": static_signals,
    }


def _human_report(document: dict) -> str:
    scope = document["scope"]
    source = (
        scope["resolved_revision"]
        if scope["source_kind"] == "git_revision"
        else "tracked paths with current worktree bytes"
    )
    lines = [
        "Tracked language/backend inventory",
        "source: " + source,
        "classification: lexical heuristic only; no migration or scientific authority",
        "",
        "Language totals:",
    ]
    for language, record in document["languages"].items():
        lines.append(
            f"  {language:12s} {record['files']:6d} files "
            f"{record['lines']:9d} lines")
    lines.extend(("", "Static backend signals:"))
    for signal, record in document["static_backend_signals"].items():
        lines.append(f"  {signal:42s} {record['file_count']:6d} files")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", type=Path, default=REPO,
        help="Git worktree to inventory (default: repository containing script)")
    parser.add_argument(
        "--revision",
        help="read tracked blobs from this Git commit instead of worktree bytes")
    parser.add_argument(
        "--json", action="store_true", help="emit canonical JSON instead of text")
    args = parser.parse_args()
    document = build_inventory(args.repo, revision=args.revision)
    if args.json:
        print(json.dumps(document, indent=2, sort_keys=True))
    else:
        print(_human_report(document), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
