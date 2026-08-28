#!/usr/bin/env python3
"""Focused controls for the read-only language/backend inventory."""

import importlib.util
import os


HERE = os.path.dirname(os.path.abspath(__file__))
MODULE_PATH = os.path.join(HERE, "language_backend_inventory.py")


def _load_module():
    spec = importlib.util.spec_from_file_location(
        "autotqft_language_backend_inventory_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    module = _load_module()

    python_sample = module.analyze_text(
        "prototype/bridge.py",
        b"import subprocess\nimport sympy\nsubprocess.run([JULIA_BIN, 'x.jl'])\n",
    )
    assert python_sample == {
        "language": "python",
        "lines": 3,
        "role_hint": "prototype_control_or_implementation",
        "signals": [
            "python_direct_julia_process_candidate",
            "python_julia_reference",
            "python_process_boundary",
            "python_sympy_import",
        ],
    }

    julia_sample = module.analyze_text(
        "prototype/jl/src/Kernel.jl",
        b"using Nemo, Singular\nusing Base.Threads\nx = Dict{String, Any}()",
    )
    assert julia_sample == {
        "language": "julia",
        "lines": 3,
        "role_hint": "exact_library_candidate",
        "signals": [
            "julia_dynamic_json_shape_candidate",
            "julia_import_nemo",
            "julia_import_singular",
            "julia_threads_reference",
        ],
    }

    assert module._line_count(b"") == 0
    assert module._line_count(b"one") == 1
    assert module._line_count(b"one\ntwo\n") == 2

    document = module.build_inventory(module.REPO)
    assert document["schema"] == "language-backend-inventory@v1"
    assert document["scope"] == {
        "tracked_files_only": True,
        "extension_selected": True,
        "source_kind": "worktree",
        "resolved_revision": None,
        "runtime_reachability_proved": False,
        "role_classification": "lexical_heuristic_only",
        "migration_authority": False,
        "scientific_authority": False,
        "release_authority": False,
    }
    assert document["languages"]["python"]["files"] > 0
    assert document["languages"]["julia"]["files"] > 0
    for language, record in document["languages"].items():
        assert sum(record["role_hint_files"].values()) == record["files"]
        flattened = []
        for role, paths in record["role_hint_paths"].items():
            assert len(paths) == record["role_hint_files"][role]
            assert paths == sorted(set(paths))
            flattened.extend(paths)
        assert len(flattened) == len(set(flattened)) == record["files"]
    assert document["static_backend_signals"][
        "python_direct_julia_process_candidate"]["file_count"] > 0
    for record in document["static_backend_signals"].values():
        assert record["paths"] == sorted(set(record["paths"]))

    committed = module.build_inventory(module.REPO, revision="HEAD")
    assert committed["scope"]["source_kind"] == "git_revision"
    assert committed["scope"]["resolved_revision"] == module._resolved_commit(
        module.REPO, "HEAD")
    assert committed["languages"]["python"]["files"] > 0
    assert committed["languages"]["julia"]["files"] > 0

    print("language_backend_inventory_test: PASS")


if __name__ == "__main__":
    main()
