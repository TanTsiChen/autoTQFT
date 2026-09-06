"""Adversarial regression for the exact theory-boundary phase gate."""

import copy
import json
import os
import tempfile

import jsonschema

import theory_boundary_gate as GATE


def _must_fail(action, error_types=(ValueError, jsonschema.ValidationError)):
    try:
        action()
    except error_types:
        return
    raise AssertionError("off-contract theory boundary disposition was accepted")


def _write(path, value):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=1, sort_keys=True)


def main():
    blind = GATE.build_disposition("blind_product_generation")
    GATE.validate_disposition(blind)
    with open(os.path.join(os.path.dirname(__file__), "theory_boundary_registry.json"), encoding="utf-8") as handle:
        registered=json.load(handle)["entries"]
    current={row["id"] for row in registered if row["status"]!="retired"}
    assert blind["registry"]["entry_count"] == len(registered)
    assert blind["registry"]["nonretired_entry_count"] == len(current)
    assert {row["id"] for row in blind["entries"]} == current
    assert len(blind["blockers"]) == 14
    assert "nocat_content_replay_and_remint_boundary" in blind["blockers"]
    assert (
        "legacy_kb_positive_authority_and_spine_routing_boundary" in
        blind["blockers"])
    assert not blind["ready"]
    assert blind["blockers"] == sorted(blind["blockers"])
    assert [row["id"] for row in blind["entries"]] == sorted(
        row["id"] for row in blind["entries"])
    assert {
        row["id"] for row in blind["entries"]
        if row["disposition"] ==
        "DEFERRED_TO_POST_PRODUCT_VALIDATION_NO_PRODUCT_AUTHORITY"
    } == {
        "finite_external_convention_variant_sweep",
        "named_family_and_novelty_catalogue_scope",
    }

    genesis = GATE.build_disposition("genesis_release")
    GATE.validate_disposition(genesis)
    assert len(genesis["blockers"]) == 16
    assert not genesis["ready"]
    _must_fail(lambda: GATE.validate_disposition(
        blind, require_ready=True))

    mutations = []
    for path, value in (
            (("registry", "file_sha256"), "0" * 64),
            (("registry", "entry_count"), 62.0),
            (("ready",), True),
            (("blockers",), blind["blockers"][:-1]),
            (("entries", 0, "blocks_phase"),
             not blind["entries"][0]["blocks_phase"]),
            (("entries", 0, "disposition"),
             "EXCLUDED_FROM_BLIND_PRODUCT_AUTHORITY")):
        mutated = copy.deepcopy(blind)
        target = mutated
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        mutations.append(mutated)
    mutations.append(dict(blind, entries=blind["entries"][:-1]))
    for mutated in mutations:
        _must_fail(lambda mutated=mutated: GATE.validate_disposition(mutated))

    registry, _raw = GATE.load_registry()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-boundary-gate-") as root:
        registry_path = os.path.join(root, "registry.json")
        closed = copy.deepcopy(registry)
        for entry in closed["entries"]:
            if entry["status"] == "open_gap":
                entry["status"] = "active"
        _write(registry_path, closed)
        ready_blind = GATE.build_disposition(
            "blind_product_generation", registry_path)
        ready_genesis = GATE.build_disposition(
            "genesis_release", registry_path)
        assert ready_blind["ready"] and ready_genesis["ready"]
        GATE.validate_disposition(
            ready_blind, registry_path, require_ready=True)
        GATE.validate_disposition(
            ready_genesis, registry_path, require_ready=True)

        duplicate_path = os.path.join(root, "duplicate.json")
        with open(duplicate_path, "w", encoding="utf-8") as handle:
            handle.write(
                '{"schema":"theory-boundary-registry@v1",'
                '"schema":"theory-boundary-registry@v1","entries":[]}')
        _must_fail(lambda: GATE.load_registry(duplicate_path))

    print(
        "theory_boundary_gate_test: exact registry binding, phase separation, "
        "all-entry accounting, readiness, and mutations pass")


if __name__ == "__main__":
    main()
