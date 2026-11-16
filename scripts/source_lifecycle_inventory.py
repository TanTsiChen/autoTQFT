#!/usr/bin/env python3
"""Check the explicit lifecycle of every executable repository source."""

from __future__ import annotations

import argparse
import ast
import csv
import importlib.util
import os
from pathlib import Path, PurePosixPath
import re
import subprocess


REPO = Path(__file__).resolve().parent.parent
INVENTORY = REPO / "scripts" / "source_lifecycle_inventory.csv"
LIFECYCLES = {"live-core", "claim-scoped", "historical", "retire"}
SOURCE_SUFFIXES = {".py", ".jl", ".sh", ".lean", ".ts", ".cpp"}
WORKFLOW_SUFFIXES = {".yml", ".yaml"}
JULIA_ROOTS = {
    "prototype/jl/algebraic_products.jl",
    "prototype/jl/category_verify.jl",
    "prototype/jl/category_compare.jl",
    "prototype/jl/category_properties.jl",
    "prototype/jl/tqft_qualification.jl",
    "prototype/jl/unitary_modular_driver.jl",
    "prototype/jl/scalar_identity_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
}


def repository_paths(repo=REPO):
    completed = subprocess.run(
        [
            "git", "-C", os.fspath(repo), "ls-files", "-z",
            "--cached", "--others", "--exclude-standard",
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return sorted(
        os.fsdecode(raw)
        for raw in completed.stdout.split(b"\0")
        if raw and (repo / os.fsdecode(raw)).is_file()
    )


def is_executable_source(path, repo=REPO):
    relative = PurePosixPath(path)
    if relative.suffix in SOURCE_SUFFIXES:
        return True
    if (
            relative.parts[:2] == (".github", "workflows") and
            relative.suffix in WORKFLOW_SUFFIXES):
        return True
    if relative.name == "Dockerfile":
        return True
    if not relative.suffix:
        try:
            return (repo / path).read_bytes().startswith(b"#!")
        except OSError:
            return False
    return False


def source_paths(repo=REPO):
    return {
        path for path in repository_paths(repo)
        if is_executable_source(path, repo)
    }


def load_inventory(path=INVENTORY):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["path", "lifecycle"]:
            raise ValueError("source lifecycle inventory header changed")
        rows = list(reader)
    inventory = {}
    for row in rows:
        if set(row) != {"path", "lifecycle"}:
            raise ValueError("source lifecycle inventory row changed shape")
        path = row["path"]
        lifecycle = row["lifecycle"]
        if (
                not path or path.startswith("/") or "\\" in path or
                PurePosixPath(path).as_posix() != path or
                ".." in PurePosixPath(path).parts):
            raise ValueError("source lifecycle path is not normalized")
        if path in inventory:
            raise ValueError("source lifecycle path is duplicated: " + path)
        if lifecycle not in LIFECYCLES:
            raise ValueError("invalid source lifecycle for " + path)
        inventory[path] = lifecycle
    if list(inventory) != sorted(inventory):
        raise ValueError("source lifecycle inventory is not path-sorted")
    return inventory


def validate_inventory(inventory, sources):
    missing = sorted(sources - set(inventory))
    stale = sorted(set(inventory) - sources)
    if missing:
        raise ValueError(
            "executable sources lack lifecycle review: " + ", ".join(missing[:8]))
    if stale:
        raise ValueError(
            "lifecycle rows do not name executable sources: " +
            ", ".join(stale[:8]))
    for path, lifecycle in inventory.items():
        if (
                lifecycle == "live-core" and
                PurePosixPath(path).parent == PurePosixPath("prototype") and
                path.endswith(".py")):
            raise ValueError("flat prototype Python cannot be live-core: " + path)
        if lifecycle == "live-core" and (
                path.endswith(("_test.py", "_test.jl")) or
                PurePosixPath(path).name.startswith("test_")):
            raise ValueError("qualification source cannot be live-core: " + path)


def _python_module(path):
    relative = PurePosixPath(path)
    parts = list(relative.parts)
    if parts and parts[0] == "prototype":
        parts = parts[1:]
    if not parts or not parts[-1].endswith(".py"):
        return None
    if parts[-1] == "__init__.py":
        parts.pop()
    else:
        parts[-1] = parts[-1][:-3]
    return ".".join(parts)


def _local_python_modules(inventory):
    modules = {}
    for path in inventory:
        module = _python_module(path)
        if module:
            modules.setdefault(module, set()).add(path)
    return modules


def _import_names(tree, module, is_package):
    package = module if is_package else module.rpartition(".")[0]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if not package:
                    continue
                name = importlib.util.resolve_name(
                    "." * node.level + (node.module or ""), package)
            else:
                name = node.module or ""
            if name:
                yield name
            for alias in node.names:
                if name and alias.name != "*":
                    yield name + "." + alias.name


def _stage(path):
    parts = PurePosixPath(path).parts
    return parts[2] if parts[:2] == ("prototype", "autotqft") else None


def _validate_private_cross_stage_calls(
        tree, path, module, is_package, modules, inventory):
    package = module if is_package else module.rpartition(".")[0]
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname and alias.name in modules:
                    aliases[alias.asname] = alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if not package:
                    continue
                imported = importlib.util.resolve_name(
                    "." * node.level + (node.module or ""), package)
            else:
                imported = node.module or ""
            for alias in node.names:
                target = imported + "." + alias.name if imported else alias.name
                if target in modules:
                    aliases[alias.asname or alias.name] = target
                elif alias.name.startswith("_") and imported in modules:
                    for target_path in modules[imported]:
                        if _stage(target_path) != _stage(path):
                            raise ValueError(
                                f"live scientific Python {path} imports private "
                                f"cross-stage name {imported}.{alias.name}")
    for node in ast.walk(tree):
        if (
                isinstance(node, ast.Attribute) and
                node.attr.startswith("_") and
                isinstance(node.value, ast.Name) and
                node.value.id in aliases):
            target = aliases[node.value.id]
            for target_path in modules[target]:
                if (
                        inventory[target_path] == "live-core" and
                        _stage(target_path) != _stage(path)):
                    raise ValueError(
                        f"live scientific Python {path} calls private "
                        f"cross-stage name {target}.{node.attr}")


def _validate_live_python(inventory, repo):
    modules = _local_python_modules(inventory)
    for path, lifecycle in inventory.items():
        if lifecycle != "live-core" or not path.startswith("prototype/autotqft/"):
            continue
        for parent in PurePosixPath(path).parents:
            if parent == PurePosixPath("prototype"):
                break
            initializer = parent.joinpath("__init__.py").as_posix()
            if (
                    initializer in inventory and
                    inventory[initializer] != "live-core"):
                raise ValueError(
                    f"live scientific Python {path} executes "
                    f"{inventory[initializer]} package initializer "
                    f"{initializer}")
        text = (repo / path).read_text(encoding="utf-8")
        tree = ast.parse(text, filename=path)
        if "sys.path" in text:
            raise ValueError("live scientific Python mutates or inspects sys.path: " + path)
        module = _python_module(path)
        is_package = PurePosixPath(path).name == "__init__.py"
        _validate_private_cross_stage_calls(
            tree, path, module, is_package, modules, inventory)
        for imported in _import_names(
                tree, module, is_package):
            for target in modules.get(imported, ()):
                if inventory[target] != "live-core":
                    raise ValueError(
                        f"live scientific Python {path} imports "
                        f"{inventory[target]} source {target}")


_JULIA_JOINED_INCLUDE = re.compile(
    r"include\s*\(\s*joinpath\s*\(\s*@__DIR__\s*,(?P<args>.*?)\)\s*\)",
    re.DOTALL,
)
_JULIA_DIRECT_INCLUDE = re.compile(r'include\s*\(\s*"([^"]+\.jl)"\s*\)')
_QUOTED = re.compile(r'"([^"]+)"')


def _julia_includes(path, text):
    parent = PurePosixPath(path).parent
    for match in _JULIA_JOINED_INCLUDE.finditer(text):
        parts = _QUOTED.findall(match.group("args"))
        if parts:
            yield (parent.joinpath(*parts)).as_posix()
    for child in _JULIA_DIRECT_INCLUDE.findall(text):
        yield parent.joinpath(child).as_posix()


def _validate_live_julia(inventory, repo):
    for root in JULIA_ROOTS:
        if inventory.get(root) != "live-core":
            raise ValueError("current exact Julia root is not live-core: " + root)
    for path, lifecycle in inventory.items():
        if lifecycle != "live-core" or not path.endswith(".jl"):
            continue
        text = (repo / path).read_text(encoding="utf-8")
        for child in _julia_includes(path, text):
            if child not in inventory:
                raise ValueError(f"live Julia include is unclassified: {path} -> {child}")
            if inventory[child] != "live-core":
                raise ValueError(
                    f"live Julia {path} includes {inventory[child]} source {child}")


def validate_live_boundaries(inventory, repo=REPO):
    _validate_live_python(inventory, repo)
    _validate_live_julia(inventory, repo)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="validate executable-source lifecycle coverage")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--list", choices=sorted(LIFECYCLES))
    args = parser.parse_args(argv)
    inventory = load_inventory()
    validate_inventory(inventory, source_paths())
    validate_live_boundaries(inventory)
    if args.list:
        for path, lifecycle in inventory.items():
            if lifecycle == args.list:
                print(path)
        return
    counts = {
        lifecycle: sum(value == lifecycle for value in inventory.values())
        for lifecycle in sorted(LIFECYCLES)
    }
    print(
        "source_lifecycle_inventory: PASS " +
        " ".join(f"{key}={value}" for key, value in counts.items()))


if __name__ == "__main__":
    main()
