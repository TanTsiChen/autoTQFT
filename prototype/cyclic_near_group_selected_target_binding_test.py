#!/usr/bin/env python3
"""Focused structural and selected-byte controls for the Z14 target binding."""

import copy
import json
from pathlib import Path
import tempfile

import cyclic_near_group_selected_target_binding as TARGET


def _must_reject(action):
    try:
        action()
    except (TARGET.SelectedTargetRejected,
            TARGET.SelectedTargetUnavailable):
        return
    raise AssertionError("selected target binding accepted invalid input")


def _remint(document):
    document["artifact_id"] = TARGET._target_artifact_id(document["body"])
    return document


def main():
    selected = TARGET.reopen_selected_z14_target()
    body = selected.document["body"]
    assert len(selected.raw) == TARGET.SELECTED_FILE_BYTE_COUNT
    assert selected.reference["artifact_id"] == TARGET.SELECTED_ARTIFACT_ID
    assert selected.reference["sha256"] == TARGET.SELECTED_FILE_SHA256
    assert body["order"] == 14
    assert body["base_branch_count"] == 36
    assert body["equation_denominator"][
        "per_branch_residual_count"] == 239
    assert body["equation_denominator"][
        "all_branch_residual_slot_count"] == 8604
    assert selected.exact_source_blind_rederivation_executed is False
    assert selected.backend_executed is False
    assert all(getattr(selected, field) is False for field in (
        "scientific_authority", "execution_authority", "resume_authority",
        "standalone_authority", "category_validity_authority",
        "category_existence_authority", "category_identity_authority",
        "candidate_search_completeness_authority", "negative_authority",
        "proposal_method_authority", "migration_authority",
        "release_authority", "writer_authority", "product_authority"))

    z5 = TARGET._REPO / "prototype" / "campaigns" / (
        "cyclic_near_group_z5_calibration_target_v1.json")
    z5_document, _z5_raw = TARGET.reopen_equation_target_structure(z5)
    assert z5_document["body"]["order"] == 5
    _must_reject(lambda: TARGET.reopen_selected_z14_target(z5))

    wrong_id = copy.deepcopy(selected.document)
    wrong_id["artifact_id"] = TARGET.TARGET_ID_PREFIX + "0" * 64
    _must_reject(lambda: TARGET.validate_equation_target_structure(wrong_id))

    wrong_multiplicity = copy.deepcopy(selected.document)
    wrong_multiplicity["body"]["multiplicity"] = 13
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(wrong_multiplicity)))

    missing_parameter = copy.deepcopy(selected.document)
    missing_parameter["body"]["pairing_parameters"].pop()
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(missing_parameter)))

    short_matrix = copy.deepcopy(selected.document)
    short_matrix["body"]["pairings"][0]["matrix"][0].pop()
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(short_matrix)))

    repeated_branch = copy.deepcopy(selected.document)
    repeated_branch["body"]["branches"][1]["branch_key"] = (
        repeated_branch["body"]["branches"][0]["branch_key"])
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(repeated_branch)))

    short_a = copy.deepcopy(selected.document)
    short_a["body"]["branches"][0]["a"].pop()
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(short_a)))

    wrong_denominator = copy.deepcopy(selected.document)
    wrong_denominator["body"]["equation_denominator"][
        "per_branch_residual_count"] += 1
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(wrong_denominator)))

    authority = copy.deepcopy(selected.document)
    authority["body"]["authorities"]["execution_authority"] = True
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(authority)))

    firewall = copy.deepcopy(selected.document)
    firewall["body"]["source_firewall"][
        "external_database_rows_in_target"] = True
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(firewall)))

    huge_order = copy.deepcopy(selected.document)
    huge_order["body"]["order"] = 10 ** 9
    huge_order["body"]["multiplicity"] = 10 ** 9
    _must_reject(lambda: TARGET.validate_equation_target_structure(
        _remint(huge_order)))

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        exact = root / "exact.json"
        exact.write_bytes(selected.raw)
        assert TARGET.reopen_selected_z14_target(exact).reference == (
            selected.reference)

        noncanonical = root / "noncanonical.json"
        noncanonical.write_text(
            json.dumps(selected.document, indent=2), encoding="utf-8")
        _must_reject(lambda: TARGET.reopen_equation_target_structure(
            noncanonical))

        changed = copy.deepcopy(selected.document)
        changed["body"]["target_key"] = "different-selected-target"
        _remint(changed)
        changed_path = root / "changed.json"
        changed_path.write_bytes(TARGET.CI.canonical_bytes(changed))
        _must_reject(lambda: TARGET.reopen_selected_z14_target(changed_path))

        linked = root / "linked.json"
        linked.symlink_to(exact)
        _must_reject(lambda: TARGET.reopen_equation_target_structure(linked))

    print(
        "cyclic_near_group_selected_target_binding_test: real Z14 binding, "
        "generic Z5 structure, exact ID, unit-parameter, matrix, branch, "
        "a-coordinate, residual-denominator, authority, canonical-byte, "
        "source-firewall, selected-byte, direct-file, bounded-rejection, and "
        "all-false-authority controls pass")


if __name__ == "__main__":
    main()
