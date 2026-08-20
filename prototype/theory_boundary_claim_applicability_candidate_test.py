"""One-fault regressions for fail-closed structural boundary declarations.

The candidate is deliberately exercised without artifact paths or a
semantic/learned selector.  Caller roots are checked only relative to the
registry graph: no subject bytes or deterministic scope compiler exist yet,
so even a structurally clear declaration must remain non-launch-ready.
"""

import copy
import contextlib
import hashlib
import io
import json
import os
import tempfile

import theory_boundary_claim_applicability_candidate as APP
import theory_boundary_gate as GATE


def _must_fail(action, error_types=(TypeError, ValueError), contains=None):
    try:
        action()
    except error_types as exc:
        if contains is not None:
            assert contains in str(exc), exc
        return
    raise AssertionError("off-contract claim-scoped boundary artifact was accepted")


def _subject(schema, payload):
    raw = payload.encode("ascii")
    return {
        "artifact_schema": schema,
        "byte_count": len(raw),
        "content_sha256": hashlib.sha256(raw).hexdigest(),
    }


def _declarations(roots, registry_path=GATE.DEFAULT_REGISTRY):
    closure = APP.declared_closure(roots, registry_path)
    return (
        roots,
        closure["selected_boundary_ids"],
        closure["declared_dependency_edges"],
    )


def _build_manifest(registry_path=GATE.DEFAULT_REGISTRY):
    clean_roots, clean_selected, clean_edges = _declarations(
        ["a1_levels_1_4_released_family_window"], registry_path)
    external_roots, external_selected, external_edges = _declarations([
        "external_validation_depth_windows",
        "finite_external_convention_variant_sweep",
    ], registry_path)
    return APP.build_claim_manifest(
        clean_product_subject_manifest=_subject(
            "clean-product-manifest@v1-candidate", "clean-product-bytes"),
        clean_product_root_boundary_ids=clean_roots,
        clean_product_selected_boundary_ids=clean_selected,
        clean_product_declared_dependency_edges=clean_edges,
        external_validation_subject_manifest=_subject(
            "external-validation-manifest@v1-candidate",
            "external-validation-bytes"),
        external_validation_root_boundary_ids=external_roots,
        external_validation_selected_boundary_ids=external_selected,
        external_validation_declared_dependency_edges=external_edges,
        registry_path=registry_path,
    )


def _builder_arguments():
    clean_roots, clean_selected, clean_edges = _declarations(
        ["a1_levels_1_4_released_family_window"])
    external_roots, external_selected, external_edges = _declarations([
        "external_validation_depth_windows",
        "finite_external_convention_variant_sweep",
    ])
    return {
        "clean_product_subject_manifest": _subject(
            "clean-product-manifest@v1-candidate", "clean-product-bytes"),
        "clean_product_root_boundary_ids": clean_roots,
        "clean_product_selected_boundary_ids": clean_selected,
        "clean_product_declared_dependency_edges": clean_edges,
        "external_validation_subject_manifest": _subject(
            "external-validation-manifest@v1-candidate",
            "external-validation-bytes"),
        "external_validation_root_boundary_ids": external_roots,
        "external_validation_selected_boundary_ids": external_selected,
        "external_validation_declared_dependency_edges": external_edges,
    }


def _write(path, value):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=1, sort_keys=True)


def main():
    manifest = _build_manifest()
    assert APP.validate_claim_manifest(manifest) == manifest
    clean = manifest["body"]["clean_product_manifest_proposition"]["body"]
    external = manifest["body"]["external_validation_proposition"]["body"]
    assert clean["declared_source_blind_role"] is True
    assert external["declared_source_blind_role"] is False
    assert clean["subject_bytes_replayed"] is False
    assert external["subject_bytes_replayed"] is False
    assert clean["deterministic_scope_compiler_used"] is False
    assert external["deterministic_scope_compiler_used"] is False
    assert clean["blind_product_authority"] is False
    assert external["blind_product_authority"] is False
    assert not any("path" in key for key in clean["subject_manifest"])
    assert not any("path" in key for key in external["subject_manifest"])

    blind = APP.build_phase_applicability(
        "blind_product_generation", manifest)
    assert APP.validate_phase_applicability(blind) == blind
    _must_fail(
        lambda: APP.validate_phase_applicability(blind, require_ready=True),
        contains=APP.SCOPE_POLICY_STATUS)
    assert GATE.build_claim_scoped_disposition(
        "blind_product_generation", manifest) == blind
    assert GATE.validate_claim_scoped_disposition(blind) == blind
    blind_body = blind["body"]
    assert blind_body["applied_proposition_roles"] == [APP.CLEAN_ROLE]
    assert blind_body["deferred_proposition_roles"] == [APP.EXTERNAL_ROLE]
    assert blind_body["structural_selected_closure_clear"] is True
    assert blind_body["scope_policy_status"] == APP.SCOPE_POLICY_STATUS
    assert blind_body["scope_policy_resolved"] is False
    assert blind_body["phase_launch_ready"] is False
    assert blind_body["ready"] is False and blind_body["blockers"] == []
    assert blind_body["next_human_decision"] == APP.NEXT_HUMAN_DECISION
    assert blind_body["phase_boundaries"] == {
        "caller_declared_roots_have_launch_authority": False,
        "subject_bytes_replayed": False,
        "deterministic_scope_compiler_used": False,
        "every_phase_selected_open_gap_blocks": True,
        "external_validation_has_blind_product_authority": False,
        "diagnostic_scope_has_product_authority": False,
        "unselected_registry_entries_enter_claim": False,
        "unselected_registry_entries_have_claim_authority": False,
        "learned_selector_used": False,
        "path_identity_used": False,
        "scientific_authority": False,
        "release_authority": False,
        "genesis_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    blind_ids = set(blind_body["selected_boundary_ids"])
    assert "a1_levels_1_4_released_family_window" in blind_ids
    assert "l0_exhaustion_artifact_boundary" in blind_ids
    assert "symmetry_family_parameter_windows" not in blind_ids
    assert "fusion_multiplicity_release_window" not in blind_ids
    assert "finite_external_convention_variant_sweep" not in blind_ids

    genesis = APP.build_phase_applicability("genesis_release", manifest)
    assert APP.validate_phase_applicability(genesis) == genesis
    _must_fail(lambda: APP.validate_phase_applicability(
        genesis, require_ready=True))
    genesis_body = genesis["body"]
    assert genesis_body["applied_proposition_roles"] == list(APP.ROLES)
    assert genesis_body["deferred_proposition_roles"] == []
    assert genesis_body["ready"] is False
    assert genesis_body["phase_launch_ready"] is False
    assert genesis_body["structural_selected_closure_clear"] is False
    assert genesis_body["blockers"] == [
        "finite_external_convention_variant_sweep"]
    for row in genesis_body["entries"]:
        if row["registry_status"] == "open_gap":
            assert row["blocks_phase"] is True
            assert row["id"] in genesis_body["blockers"]
        assert row["gate_grants_product_authority"] is False
    diagnostic = next(
        row for row in genesis_body["entries"]
        if row["id"] == "external_validation_depth_windows")
    assert diagnostic["disposition"] == (
        "DIAGNOSTIC_SCOPE_BOUND_NO_PRODUCT_AUTHORITY")
    assert diagnostic["blocks_phase"] is False
    genesis_ids = set(genesis_body["selected_boundary_ids"])
    assert "symmetry_family_parameter_windows" not in genesis_ids
    assert "fusion_multiplicity_release_window" not in genesis_ids

    # A self-consistent omitted-root/cross-role declaration used to obtain a
    # ready result: arbitrary descriptor bytes plus an external Kac root could
    # be labelled as the clean role.  Structural closure may still be useful
    # as future compiler input, but it must never create launch readiness.
    attack = _builder_arguments()
    attack["clean_product_subject_manifest"] = _subject(
        "fabricated-clean@v1-candidate", "no persisted subject exists")
    clean_attack = _declarations(["kac_external_capture_window"])
    (
        attack["clean_product_root_boundary_ids"],
        attack["clean_product_selected_boundary_ids"],
        attack["clean_product_declared_dependency_edges"],
    ) = clean_attack
    attack["external_validation_subject_manifest"] = _subject(
        "fabricated-external@v1-candidate",
        "no persisted external subject exists")
    external_attack = _declarations(["artifact_identity_and_replay_controls"])
    (
        attack["external_validation_root_boundary_ids"],
        attack["external_validation_selected_boundary_ids"],
        attack["external_validation_declared_dependency_edges"],
    ) = external_attack
    attack_manifest = APP.build_claim_manifest(**attack)
    for phase in GATE.PHASES:
        attack_result = APP.build_phase_applicability(
            phase, attack_manifest)
        assert attack_result["body"][
            "structural_selected_closure_clear"] is True
        assert attack_result["body"]["scope_policy_resolved"] is False
        assert attack_result["body"]["phase_launch_ready"] is False
        assert attack_result["body"]["ready"] is False
        _must_fail(
            lambda attack_result=attack_result:
                APP.validate_phase_applicability(
                    attack_result, require_ready=True),
            contains=APP.SCOPE_POLICY_STATUS)

    # Relative-to-declared-root failures: no omitted selected node, invented
    # root, duplicated/reordered edge, or stale/cross-registry closure passes.
    bad_argument_sets = []

    missing_selected = _builder_arguments()
    missing_selected["clean_product_selected_boundary_ids"] = (
        missing_selected["clean_product_selected_boundary_ids"][:-1])
    bad_argument_sets.append(missing_selected)

    unknown = _builder_arguments()
    unknown["clean_product_root_boundary_ids"] = ["unknown_boundary"]
    unknown["clean_product_selected_boundary_ids"] = ["unknown_boundary"]
    unknown["clean_product_declared_dependency_edges"] = []
    bad_argument_sets.append(unknown)

    duplicate_selected = _builder_arguments()
    duplicate_selected["clean_product_selected_boundary_ids"] = sorted(
        duplicate_selected["clean_product_selected_boundary_ids"] + [
            duplicate_selected["clean_product_selected_boundary_ids"][0]])
    bad_argument_sets.append(duplicate_selected)

    missing_edge = _builder_arguments()
    missing_edge["clean_product_declared_dependency_edges"] = (
        missing_edge["clean_product_declared_dependency_edges"][:-1])
    bad_argument_sets.append(missing_edge)

    duplicate_edge = _builder_arguments()
    duplicate_edge["clean_product_declared_dependency_edges"] = sorted(
        duplicate_edge["clean_product_declared_dependency_edges"] + [
            copy.deepcopy(
                duplicate_edge["clean_product_declared_dependency_edges"][0])],
        key=lambda row: (
            row["parent_boundary_id"], row["dependency_boundary_id"]))
    bad_argument_sets.append(duplicate_edge)

    reversed_edges = _builder_arguments()
    reversed_edges["clean_product_declared_dependency_edges"] = list(
        reversed(reversed_edges["clean_product_declared_dependency_edges"]))
    bad_argument_sets.append(reversed_edges)

    cross_registry = _builder_arguments()
    cross_registry["clean_product_declared_dependency_edges"][0][
        "registry_file_sha256"] = "0" * 64
    bad_argument_sets.append(cross_registry)

    subject_path = _builder_arguments()
    subject_path["clean_product_subject_manifest"]["path"] = (
        "invented/product.json")
    bad_argument_sets.append(subject_path)

    boolean_size = _builder_arguments()
    boolean_size["clean_product_subject_manifest"]["byte_count"] = True
    bad_argument_sets.append(boolean_size)

    for arguments in bad_argument_sets:
        _must_fail(lambda arguments=arguments: APP.build_claim_manifest(
            **arguments))

    manifest_mutations = []
    for mutate in (
            lambda value: value.__setitem__("manifest_id", "x"),
            lambda value: value["body"]["claim_boundaries"].__setitem__(
                "learned_selector_used", True),
            lambda value: value["body"][
                "clean_product_manifest_proposition"].__setitem__(
                    "proposition_id", "x"),
            lambda value: value["body"]["registry"].__setitem__(
                "file_sha256", "0" * 64),
            lambda value: value["body"][
                "external_validation_proposition"]["body"][
                    "subject_manifest"].__setitem__(
                        "path", "invented/external.json")):
        mutated = copy.deepcopy(manifest)
        mutate(mutated)
        manifest_mutations.append(mutated)
    for mutated in manifest_mutations:
        _must_fail(lambda mutated=mutated: APP.validate_claim_manifest(mutated))

    applicability_mutations = []
    for mutate in (
            lambda value: value.__setitem__("applicability_id", "x"),
            lambda value: value["body"].__setitem__("authority", "release"),
            lambda value: value["body"].__setitem__("ready", True),
            lambda value: value["body"].__setitem__(
                "scope_policy_resolved", True),
            lambda value: value["body"].__setitem__(
                "phase_launch_ready", True),
            lambda value: value["body"]["phase_boundaries"].__setitem__(
                "product_authority", True),
            lambda value: value["body"].__setitem__(
                "selected_boundary_ids",
                value["body"]["selected_boundary_ids"] + [
                    "fusion_multiplicity_release_window"]),
            lambda value: value["body"]["entries"][0].__setitem__(
                "gate_grants_product_authority", True)):
        mutated = copy.deepcopy(blind)
        mutate(mutated)
        applicability_mutations.append(mutated)
    for mutated in applicability_mutations:
        _must_fail(lambda mutated=mutated:
                   APP.validate_phase_applicability(mutated))

    registry, _raw = GATE.load_registry()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-boundary-claim-") as root:
        manifest_path = os.path.join(root, "manifest.json")
        applicability_path = os.path.join(root, "applicability.json")
        _write(manifest_path, manifest)
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            assert GATE.main([
                "build-claim-candidate", "blind_product_generation",
                manifest_path,
            ]) == 0
        command_applicability = json.loads(captured.getvalue())
        assert command_applicability == blind
        _write(applicability_path, command_applicability)
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            assert GATE.main([
                "validate-claim-candidate", applicability_path,
            ]) == 0
        assert captured.getvalue().startswith(
            "theory boundary structural declaration: "
            "blind_product_generation")
        _must_fail(
            lambda: GATE.main([
                "validate-claim-candidate", applicability_path,
                "--require-ready",
            ]),
            contains=APP.SCOPE_POLICY_STATUS)

        stale_path = os.path.join(root, "stale.json")
        stale = copy.deepcopy(registry)
        stale["scope"]["interpretation"] += " (mutated registry bytes)"
        _write(stale_path, stale)
        _must_fail(lambda: APP.validate_claim_manifest(manifest, stale_path))

        duplicate_path = os.path.join(root, "duplicate-edge.json")
        duplicate_registry = copy.deepcopy(registry)
        duplicate_registry["claim_dependency_edges"].append(copy.deepcopy(
            duplicate_registry["claim_dependency_edges"][0]))
        duplicate_registry["claim_dependency_edges"].sort(
            key=lambda row: (
                row["parent_boundary_id"], row["dependency_boundary_id"]))
        _write(duplicate_path, duplicate_registry)
        _must_fail(lambda: APP.registry_binding(duplicate_path))

        unknown_path = os.path.join(root, "unknown-edge.json")
        unknown_registry = copy.deepcopy(registry)
        unknown_registry["claim_dependency_edges"].append({
            "parent_boundary_id": "a1_levels_1_4_released_family_window",
            "dependency_boundary_id": "unknown_boundary",
        })
        unknown_registry["claim_dependency_edges"].sort(
            key=lambda row: (
                row["parent_boundary_id"], row["dependency_boundary_id"]))
        _write(unknown_path, unknown_registry)
        _must_fail(lambda: APP.registry_binding(unknown_path))

        cycle_path = os.path.join(root, "cycle.json")
        cycle_registry = copy.deepcopy(registry)
        cycle_registry["claim_dependency_edges"].append({
            "parent_boundary_id": "artifact_identity_and_replay_controls",
            "dependency_boundary_id":
                "a1_levels_1_4_released_family_window",
        })
        cycle_registry["claim_dependency_edges"].sort(
            key=lambda row: (
                row["parent_boundary_id"], row["dependency_boundary_id"]))
        _write(cycle_path, cycle_registry)
        _must_fail(lambda: APP.registry_binding(cycle_path))

        # Registry v1 predates the claim dependency graph.  Its historical
        # all-entry gate remains valid, while the successor candidate requires
        # the graph and therefore rejects these same bytes.
        legacy_v1_path = os.path.join(root, "legacy-v1-no-graph.json")
        legacy_v1 = copy.deepcopy(registry)
        legacy_v1.pop("claim_dependency_edges")
        _write(legacy_v1_path, legacy_v1)
        loaded_legacy, _legacy_raw = GATE.load_registry(legacy_v1_path)
        assert loaded_legacy == legacy_v1
        legacy_disposition = GATE.build_disposition(
            "blind_product_generation", legacy_v1_path)
        assert GATE.validate_disposition(
            legacy_disposition, legacy_v1_path) == legacy_disposition
        _must_fail(lambda: APP.registry_binding(legacy_v1_path))

    print(
        "theory_boundary_claim_applicability_candidate_test: fail-closed "
        "caller declarations, registry-relative closure, unresolved scope "
        "policy, legacy-v1 compatibility, and one-fault mutations pass")


if __name__ == "__main__":
    main()
