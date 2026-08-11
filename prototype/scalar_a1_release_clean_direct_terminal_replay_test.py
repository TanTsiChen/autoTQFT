"""Fast exact and adversarial controls for clean direct terminal replay."""

import ast
import copy
import hashlib
import os
import sys
import tempfile

import canonical_identity as CI
import scalar_a1_release_clean_direct_terminal_replay as REPLAY


def _rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError):
        return
    raise AssertionError("invalid clean replay evidence accepted: " + label)


def _guard_probe():
    raise AssertionError("fatal algebra profile guard did not intercept call")


def _ordinary_probe():
    return True


def _candidate():
    fixed = REPLAY._fixed_reference_expectations()
    roots = REPLAY._route_root_reference_expectations()
    unloaded_modules = sorted({
        module for module, _name in REPLAY._fatal_entrypoints()})
    body = {
        "activation": "local-clean-replay-candidate",
        "authority": REPLAY.AUTHORITY,
        **copy.deepcopy(fixed),
        "route_runtime_root_bindings": [
            {"role": role, "artifact": copy.deepcopy(roots[role])}
            for role in REPLAY._ROUTE_ROOT_IDS
        ],
        "artifact_count": 1015,
        "typed_occurrence_count": 6639,
        "route_manifest_count": 4,
        "assurance_count": 4,
        "membership_count": 4,
        "pair_disposition_count": 1,
        "selected_scope_count": 1,
        "partition_count": 1,
        "pair_qualification_count": 1,
        "partition_qualification_count": 1,
        "membership_origin_support_count": 4,
        "partition_origin_support_count": 1,
        "origin_lane_facts": [
            {"route": route, "category_level": level,
             "lanes": [lane], "selected_origin_count": 1}
            for route, lane in (
                ("a1_symmetry", "symmetry_coordinates"),
                ("scalar_category", "category_coordinates"))
            for level in ("F", "R")
        ],
        "fatal_algebra_entrypoints": REPLAY._entrypoint_rows(
            REPLAY._fatal_entrypoints()),
        "fatal_algebra_entrypoint_count": len(REPLAY._fatal_entrypoints()),
        "registered_fatal_algebra_entrypoints_invoked": [],
        "registered_fatal_algebra_entrypoints_not_invoked": True,
        "registered_algebra_entrypoints_guarded_during_import": True,
        "registered_algebra_entrypoints_guarded_during_replay": True,
        "loaded_registered_algebra_entrypoints_guarded": [],
        "loaded_registered_algebra_entrypoint_count": 0,
        "unloaded_registered_algebra_modules_import_blocked":
            unloaded_modules,
        "unloaded_registered_algebra_module_count": len(unloaded_modules),
        "loaded_function_object_code_guard_active_during_replay": True,
        "registered_algebra_module_reimport_blocked_during_replay": True,
        "registered_algebra_entrypoint_inventory_complete": False,
        "algebra_entrypoint_guard_scope": (
            "registered-exact-source-import-profile-then-loaded-function-"
            "object-and-late-module-import-guards"),
        "subprocess_and_other_thread_execution_guarded": False,
        "forbidden_predecessor_modules_present_before": [],
        "forbidden_predecessor_modules_present_after": [],
        "forbidden_predecessor_import_guard_active": True,
        "direct_profile_compiler_selected": True,
        "exact_archive_physical_closure_replayed": True,
        "high_level_qualification_and_origin_joins_replayed": True,
        "registered_category_algebra_entrypoint_invoked": False,
        "complete_category_algebra_nonexecution_established": False,
        "historical_vertical_imported": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "complete_execution_influence_closure_established": False,
        "exact_source_byte_closure_established": False,
        "portable_package_complete": False,
        "out_of_package_trust_selected": False,
        "fresh_release_replay_complete": False,
        **{field: False for field in REPLAY._FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": REPLAY.SCHEMA,
        "replay_version": REPLAY.REPLAY_VERSION,
        "replay_id": REPLAY._replay_id(body),
        "body": body,
    }


def _exact_document(path):
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    assert file_raw in {raw, raw + b"\n"}
    return document, raw


def _assert_persisted_full_replay_receipt():
    with open(REPLAY.CANDIDATE_PATH, "rb") as handle:
        file_raw = handle.read()
    # Repository JSON fixtures use one POSIX text-file newline.  The exact
    # replay transport does not: its scientific receipt bytes are the
    # canonical payload before that one repository-only terminator.
    assert file_raw.endswith(b"\n")
    assert not file_raw.endswith(b"\n\n")
    canonical = file_raw[:-1]
    assert len(canonical) == 11135
    assert hashlib.sha256(canonical).hexdigest() == (
        "4825385bbc3c855df9d64775f84b7f827d953c59d07e9aba5627fc41b4a5b4ea")
    receipt = REPLAY.loads_receipt(canonical)
    assert CI.canonical_bytes(receipt) == canonical
    assert receipt["replay_id"] == (
        "scalar-a1-release-clean-direct-terminal-replay-sha256-"
        "b1509ceddcede1ddb0341cd8bf3453d7e702bd7f2f37b610f14e3662af9af3e6")
    body = receipt["body"]
    assert body["artifact_count"] == 1015
    assert body["typed_occurrence_count"] == 6639
    assert body["loaded_registered_algebra_entrypoint_count"] == 31
    assert body["loaded_registered_algebra_entrypoints_guarded"] == (
        REPLAY._entrypoint_rows(REPLAY._fatal_entrypoints()))
    assert body["unloaded_registered_algebra_module_count"] == 0
    assert body["unloaded_registered_algebra_modules_import_blocked"] == []
    assert body["registered_fatal_algebra_entrypoints_not_invoked"] is True
    assert body["direct_profile_compiler_selected"] is True
    assert body["exact_archive_physical_closure_replayed"] is True
    assert body["high_level_qualification_and_origin_joins_replayed"] is True
    assert {
        (row["route"], row["category_level"], tuple(row["lanes"]))
        for row in body["origin_lane_facts"]
    } == {
        ("scalar_category", "F", ("category_coordinates",)),
        ("scalar_category", "R", ("category_coordinates",)),
        ("a1_symmetry", "F", ("symmetry_coordinates",)),
        ("a1_symmetry", "R", ("symmetry_coordinates",)),
    }
    for field in (
            "registered_algebra_entrypoint_inventory_complete",
            "complete_category_algebra_nonexecution_established",
            "independent_implementation",
            "independent_evidence",
            "complete_execution_influence_closure_established",
            "exact_source_byte_closure_established",
            "portable_package_complete",
            "out_of_package_trust_selected",
            "fresh_release_replay_complete",
            *REPLAY._FALSE_AUTHORITY_FIELDS):
        assert body[field] is False
    _rejects(
        lambda: REPLAY.loads_receipt(file_raw),
        "repository text terminator accepted as exact replay transport")


def _assert_fixed_references_come_from_exact_candidates():
    terminal, terminal_raw = _exact_document(os.path.join(
        REPLAY.REPO, "prototype",
        "scalar_a1_release_direct_downstream_occurrence_observation_v1_"
        "candidate.json"))
    indexed = {
        reference["artifact_id"]: reference
        for reference in terminal["body"]["artifact_index"]}
    expected = REPLAY._fixed_reference_expectations()
    assert expected["terminal_manifest"] == REPLAY._artifact_reference(
        terminal["manifest_id"], terminal["schema"],
        hashlib.sha256(terminal_raw).hexdigest(), len(terminal_raw))
    assert expected["terminal_root"] == indexed[REPLAY.TERMINAL_ROOT_ID]
    assert expected["profile_registry"] == terminal["body"][
        "profile_registry"]
    assert expected["downstream_runtime"] == indexed[
        REPLAY.DOWNSTREAM_RUNTIME_ID]

    runtime, runtime_raw = _exact_document(os.path.join(
        REPLAY.REPO, "prototype",
        "scalar_a1_release_runtime_contract_v1_candidate.json"))
    assert expected["route_runtime"] == REPLAY._artifact_reference(
        runtime["runtime_id"], runtime["schema"],
        hashlib.sha256(runtime_raw).hexdigest(), len(runtime_raw))
    roots = REPLAY._route_root_reference_expectations()
    assert roots["component_registry_root"] == runtime["body"][
        "route_component_registry_root"]
    assert roots["identity_registry_root"] == runtime["body"][
        "identity_registry_root"]
    assert roots["runtime_contract_root"] == REPLAY._artifact_reference(
        REPLAY._ROUTE_ROOT_IDS["runtime_contract_root"],
        "json-document-source@v1",
        hashlib.sha256(runtime_raw).hexdigest(), len(runtime_raw))


def _imported_modules(source):
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def main():
    _assert_fixed_references_come_from_exact_candidates()
    _assert_persisted_full_replay_receipt()
    with open(REPLAY.__file__, encoding="utf-8") as handle:
        imported = _imported_modules(handle.read())
    assert not (imported & REPLAY._FORBIDDEN_MODULES)
    assert not ({module for module, _name in REPLAY._fatal_entrypoints()} &
                imported)
    assert set(REPLAY._RUNTIME_MODULES.values()) == {
        "closed_artifact_archive",
        "closed_artifact_closure",
        "scalar_a1_release_direct_profile_subregistries",
        "scalar_a1_release_runtime_contract",
        "solver_verifier_category_v2_release_candidate",
        "solver_verifier_category_v2_release_origin_support_candidate",
        "solver_verifier_category_v2_release_qualification_candidate",
        "solver_verifier_category_v2_release_qualification_direct_runtime",
    }
    assert not (set(REPLAY._RUNTIME_MODULES.values()) &
                REPLAY._FORBIDDEN_MODULES)
    _rejects(
        lambda: REPLAY._RUNTIME_MODULES.__setitem__("QUAL", "substitute"),
        "mutable runtime import surface")
    _rejects(
        lambda: REPLAY._ROUTE_ROOT_IDS.__setitem__(
            "runtime_contract_root", "substitute"),
        "mutable fixed route-root surface")
    assert REPLAY._forbidden_imports_present() == []
    assert len(REPLAY._fatal_entrypoints()) == 31
    assert len(set(REPLAY._fatal_entrypoints())) == 31
    assert REPLAY._entrypoint_code_keys(REPLAY._fatal_entrypoints())

    probe_spec = ((
        "scalar_a1_release_clean_direct_terminal_replay_test",
        "_guard_probe"),)
    _rejects(
        lambda: _call_under_guard(probe_spec),
        "registered entrypoint call")
    assert sys.getprofile() is None
    _assert_unrelated_calls_do_not_resolve_paths(probe_spec)
    _rejects(
        _call_alias_under_sealed_guard,
        "loaded function-object alias call")
    _rejects(
        _import_under_sealed_guard,
        "late registered module import")
    _rejects(
        _reload_under_sealed_guard,
        "loaded registered module reload")
    _rejects(
        _remove_profile_guard,
        "profile guard removal")
    assert sys.getprofile() is None
    finder = REPLAY._ForbiddenModuleFinder({"forbidden_probe"})
    _rejects(
        lambda: finder.find_spec("forbidden_probe", None),
        "forbidden predecessor import")
    assert finder.find_spec("allowed_probe", None) is None

    document = _candidate()
    assert REPLAY.validate_receipt(document) == document
    canonical = CI.canonical_bytes(document)
    assert REPLAY.loads_receipt(canonical) == document
    assert REPLAY.REPO not in canonical.decode("utf-8")
    assert "/Users/" not in canonical.decode("utf-8")

    with tempfile.TemporaryDirectory(
            prefix="scalar-a1-clean-replay-test-") as directory:
        path = os.path.join(directory, "receipt.json")
        assert REPLAY._write_once(path, canonical) == "PUBLISHED"
        assert REPLAY._write_once(path, canonical) == "IDEMPOTENT"
        with open(path, "rb") as handle:
            assert handle.read() == canonical
        _rejects(
            lambda: REPLAY._write_once(path, canonical + b"\n"),
            "different immutable receipt output bytes")
        with open(path, "rb") as handle:
            assert handle.read() == canonical

    _rejects(
        lambda: REPLAY.loads_receipt(canonical + b"\n"),
        "noncanonical transport newline")
    _rejects(
        lambda: REPLAY.loads_receipt(b'{"schema":1,"schema":2}'),
        "duplicate exact-JSON key")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["registered_algebra_entrypoint_inventory_complete"] = True
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "finite guard promoted to complete inventory")
    changed = copy.deepcopy(document)
    changed["body"]["fatal_algebra_entrypoints"].pop()
    changed["body"]["fatal_algebra_entrypoint_count"] -= 1
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "missing registered entrypoint")
    changed = copy.deepcopy(document)
    changed["body"][
        "unloaded_registered_algebra_modules_import_blocked"].pop()
    changed["body"]["unloaded_registered_algebra_module_count"] -= 1
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "registered entrypoint absent from both replay guards")
    changed = copy.deepcopy(document)
    changed["body"]["terminal_root"]["byte_count"] += 1
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "fixed terminal reference metadata substitution")
    changed = copy.deepcopy(document)
    changed["body"]["origin_lane_facts"][0]["lanes"] = [
        "category_coordinates"]
    changed["replay_id"] = REPLAY._replay_id(changed["body"])
    _rejects(
        lambda: REPLAY.validate_receipt(changed),
        "persisted proposal-origin lane substitution")
    _rejects(
        lambda: REPLAY.validate_receipt(document, require_released=True),
        "candidate acquired released authority")

    print(
        "scalar_a1_release_clean_direct_terminal_replay_test: lazy import "
        "surface, 31 exact-source import-profile plus loaded-function/late-"
        "import guards, "
        "forbidden-predecessor import guard, fixed terminal/runtime/profile "
        "references, exact 1015/6639 receipt contract, canonical transport, "
        "and every no-authority boundary passed; archive integration, "
        "complete algebra nonexecution, complete execution influence, "
        "independent reconstruction, portable packaging, and release replay "
        "remain unclaimed")


def _call_under_guard(specs):
    with REPLAY._fatal_algebra_boundary(
            controls=specs, forbidden_modules=()) as (
                _controls, _invoked, _seal):
        _guard_probe()


def _remove_profile_guard():
    with REPLAY._fatal_algebra_boundary(
            controls=(), forbidden_modules=()) as (
                _controls, _invoked, _seal):
        sys.setprofile(None)


def _assert_unrelated_calls_do_not_resolve_paths(specs):
    original = REPLAY.os.path.realpath
    observed = []

    def recording(path):
        observed.append(path)
        return original(path)

    with REPLAY._fatal_algebra_boundary(
            controls=specs, forbidden_modules=()) as (
                _controls, _invoked, _seal):
        REPLAY.os.path.realpath = recording
        try:
            assert all(_ordinary_probe() for _index in range(1000))
        finally:
            REPLAY.os.path.realpath = original
    assert observed == []


def _call_alias_under_sealed_guard():
    alias = CI.canonical_json
    specs = (("canonical_identity", "canonical_json"),)
    with REPLAY._fatal_algebra_boundary(
            controls=specs, forbidden_modules=()) as (
                _controls, _invoked, seal):
        partition = seal()
        assert partition["loaded_entrypoints"] == [{
            "module": "canonical_identity",
            "callable": "canonical_json",
        }]
        assert partition["unloaded_modules"] == []
        alias({"probe": True})


def _import_under_sealed_guard():
    specs = (("symmetry_a1_s1", "generate_primary"),)
    assert "symmetry_a1_s1" not in sys.modules
    with REPLAY._fatal_algebra_boundary(
            controls=specs, forbidden_modules=()) as (
                _controls, _invoked, seal):
        partition = seal()
        assert partition["loaded_entrypoints"] == []
        assert partition["unloaded_modules"] == ["symmetry_a1_s1"]
        REPLAY.importlib.import_module("symmetry_a1_s1")


def _reload_under_sealed_guard():
    specs = (("canonical_identity", "canonical_json"),)
    with REPLAY._fatal_algebra_boundary(
            controls=specs, forbidden_modules=()) as (
                _controls, _invoked, seal):
        seal()
        REPLAY.importlib.reload(CI)


if __name__ == "__main__":
    main()
