#!/usr/bin/env python3
"""Adversarial checks for the executable-source lifecycle inventory."""

import copy

import source_lifecycle_inventory as INVENTORY


def _must_fail(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("invalid source lifecycle inventory was accepted")


def main():
    inventory = INVENTORY.load_inventory()
    sources = INVENTORY.source_paths()
    INVENTORY.validate_inventory(inventory, sources)
    INVENTORY.validate_live_boundaries(inventory)

    missing = copy.copy(inventory)
    missing.pop(next(iter(missing)))
    _must_fail(lambda: INVENTORY.validate_inventory(missing, sources))

    _must_fail(lambda: INVENTORY.validate_inventory(
        inventory, sources | {"unreviewed_source.py"}))

    invalid = copy.copy(inventory)
    invalid["prototype/category_l0_release.py"] = "live-core"
    _must_fail(lambda: INVENTORY.validate_inventory(invalid, sources))

    crossed = copy.copy(inventory)
    crossed["prototype/autotqft/evidence/exact_json.py"] = "claim-scoped"
    _must_fail(lambda: INVENTORY.validate_live_boundaries(crossed))

    crossed = copy.copy(inventory)
    crossed["prototype/autotqft/__init__.py"] = "claim-scoped"
    _must_fail(lambda: INVENTORY.validate_live_boundaries(crossed))

    crossed = copy.copy(inventory)
    crossed["prototype/jl/src/ScalarIdentity.jl"] = "claim-scoped"
    _must_fail(lambda: INVENTORY.validate_live_boundaries(crossed))

    synthetic = {
        "prototype/autotqft/search/source.py": "live-core",
        "prototype/autotqft/evidence/target.py": "live-core",
    }
    modules = INVENTORY._local_python_modules(synthetic)
    _must_fail(lambda: INVENTORY._validate_private_cross_stage_calls(
        INVENTORY.ast.parse(
            "from autotqft.evidence import target as TARGET\nTARGET._hidden()\n"),
        "prototype/autotqft/search/source.py",
        "autotqft.search.source",
        False,
        modules,
        synthetic))

    print("source_lifecycle_inventory_test: PASS")


if __name__ == "__main__":
    main()
