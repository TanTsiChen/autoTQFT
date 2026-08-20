"""Hermetic one-fault controls for AnyonWiki grading candidates."""

import copy

import jsonschema

import anyonwiki_grading_conflict as PRIMARY
import anyonwiki_grading_conflict_dossier as DOSSIER
import anyonwiki_grading_conflict_independent as INDEPENDENT


def _must_fail(action):
    try:
        action()
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid AnyonWiki grading evidence was accepted")


def _c4():
    return [
        ["1", "2", "3", "4"],
        ["2", "3", "4", "1"],
        ["3", "4", "1", "2"],
        ["4", "1", "2", "3"],
    ]


def _relabel_table(table, mapping):
    labels = ["1", "2", "3", "4"]
    inverse = {right: left for left, right in mapping.items()}
    result = []
    for left in labels:
        row = []
        for right in labels:
            product = table[
                int(mapping[left]) - 1][int(mapping[right]) - 1]
            row.append(inverse[product])
        result.append(row)
    return result


def _record():
    derived = _c4()
    source = _relabel_table(derived, {
        "1": "1", "2": "3", "3": "2", "4": "4"})
    degree = [[value, value] for value in ("1", "2", "3", "4")]
    total, compatible = PRIMARY._isomorphism_counts(
        source, derived, dict(degree), dict(degree))
    assert total > 0 and compatible == 0 and source != derived
    return {
        "ring": "FR_4_0_0_1",
        "source_record_id": "anyonwiki:based-ring:FR_4_0_0_1",
        "source_locator": "pages/Lists/losmffr.md#FR_4_0_0_1",
        "raw_artifacts": [
            {
                "role": "record_page",
                "relative_path": "pages/FRPages/FR_4_0_0_1.md",
                "item_id": "item:page",
                "byte_length": 11,
                "sha256": "1" * 64,
            },
            {
                "role": "fusion_table",
                "relative_path": "data/FusionRings/FR_4_0_0_1/multtab.csv",
                "item_id": "item:multtab",
                "byte_length": 13,
                "sha256": "2" * 64,
            },
        ],
        "source_group_name_token": r"\mathbb{Z}_4",
        "source_degree_by_basis_label": degree,
        "source_multiplication_table": source,
        "derived_degree_by_basis_label": degree,
        "derived_multiplication_table": derived,
        "source_group_axioms_hold": True,
        "source_group_name_matches_displayed_table": True,
        "source_group_name_isomorphism_count": total,
        "page_fusion_tensor_equals_csv": True,
        "source_degree_partition_equals_derived": True,
        "state": "GRADING_TABLE_CONFLICT",
        "first_exact_N_witness": {
            "a": "2",
            "b": "2",
            "c": "3",
            "N_abc": 1,
            "left_degree": "2",
            "right_degree": "2",
            "source_product_degree": "1",
            "output_degree": "3",
            "derived_product_degree": "3",
        },
        "abstract_group_isomorphism_count": total,
        "degree_map_compatible_group_isomorphism_count": compatible,
    }


def _inputs():
    return {
        "source_snapshot": {
            "identity_kind": "external_tree_sha256",
            "identity": "synthetic-snapshot@v1",
            "sha256": "3" * 64,
        },
        "source_registry": {
            "path": "sources/manifest.json",
            "sha256": "4" * 64,
        },
        "source_universe": {
            "schema": "source-local-universe@v1",
            "universe_id": "synthetic-universe",
            "sha256": "5" * 64,
        },
        "scientific_reference": {
            "reference_id": PRIMARY.REFERENCE_ID,
            "path": "docs/SCIENTIFIC_REFERENCES.md",
            "sha256": "6" * 64,
            "locator": "Section 3.6",
            "role": "universal grading homogeneity of a based ring",
        },
    }


def _certificate(module):
    record = _record()
    rows = [record]
    body = {
        "authority": module.AUTHORITY,
        "implementation": module._implementation(),
        "inputs": _inputs(),
        "theorem": module._theorem(),
        "records": rows,
        "summary": module._summary(rows),
        "claim_boundaries": dict(module._BOUNDARIES),
    }
    return {
        "schema": module.SCHEMA,
        "certificate_id": module._certificate_id(body),
        "body": body,
    }


def _remint(document, module):
    document["certificate_id"] = module._certificate_id(document["body"])
    return document


def _audit(primary, independent):
    pimpl = primary["body"]["implementation"]
    iimpl = independent["body"]["implementation"]
    body = {
        "authority": DOSSIER.AUDIT_AUTHORITY,
        "implementation": DOSSIER._implementation(),
        "certificates": {
            "primary": {
                "path": "validation/primary.json",
                "sha256": "7" * 64,
                "certificate_id": primary["certificate_id"],
                "implementation_id": pimpl["implementation_id"],
                "implementation_sha256": pimpl["implementation_sha256"],
            },
            "independent": {
                "path": "validation/independent.json",
                "sha256": "8" * 64,
                "certificate_id": independent["certificate_id"],
                "implementation_id": iimpl["implementation_id"],
                "implementation_sha256": iimpl["implementation_sha256"],
            },
        },
        "cross_checks": {
            "frozen_inputs_identical": True,
            "theorem_identical": True,
            "all_record_projections_identical": True,
            "full_record_accounting_both": True,
            "conflict_record_ids": [
                "anyonwiki:based-ring:FR_9_1_4_3",
                "anyonwiki:based-ring:FR_9_1_4_4",
                "anyonwiki:based-ring:FR_9_1_6_5",
            ],
            "shared_implementation_source_paths": [
                "docs/SCIENTIFIC_REFERENCES.md"],
            "primary_only_implementation_source_paths": [
                "prototype/anyonwiki_grading_conflict.py"],
            "independent_only_implementation_source_paths": [
                "prototype/anyonwiki_grading_conflict_independent.py"],
            "core_scientific_implementations_distinct": True,
        },
        "our_side_audits": {
            "source_acquisition": "PASSED_PINNED_SNAPSHOT",
            "parser": "PASSED_TWO_IMPLEMENTATIONS",
            "normalization": "PASSED_EXACT_LABELLED_COORDINATES",
            "entity_resolution": "PASSED_EXHAUSTIVE_SOURCE_RECORD_LOCAL",
            "conventions": "PASSED_EXHAUSTIVE_GROUP_RELABELINGS",
            "solver": "NOT_APPLICABLE_SOURCE_BLIND_FINITE_DERIVATION",
            "checker": "PASSED_TWO_IMPLEMENTATIONS",
        },
        "controls": {
            "source_record_count": 353,
            "grading_compatible_sibling_count": 350,
            "grading_conflict_count": 3,
            "group_axiom_pass_count": 353,
            "source_group_name_match_count": 353,
            "page_csv_exact_N_match_count": 353,
            "abstractly_isomorphic_conflict_count": 3,
            "degree_map_compatible_conflict_count": 0,
            "unresolved_count": 0,
            "all_sibling_records_retained": True,
        },
        "candidate_grade": "REFUTED_THEOREM_REPLAYED",
        "review_state": "PENDING",
        "claim_boundaries": dict(DOSSIER._BOUNDARIES),
    }
    return {
        "schema": DOSSIER.AUDIT_SCHEMA,
        "audit_id": DOSSIER._audit_id(body),
        "body": body,
    }


def main():
    primary = _certificate(PRIMARY)
    independent = _certificate(INDEPENDENT)
    PRIMARY.validate(primary)
    INDEPENDENT.validate(independent)
    assert primary["body"]["records"] == independent["body"]["records"]
    assert primary["body"]["implementation"] != independent[
        "body"]["implementation"]

    weak_witness = copy.deepcopy(primary)
    weak_witness["body"]["records"][0][
        "first_exact_N_witness"]["source_product_degree"] = "3"
    _remint(weak_witness, PRIMARY)
    _must_fail(lambda: PRIMARY.validate(weak_witness))

    compatible = copy.deepcopy(primary)
    compatible["body"]["records"][0][
        "degree_map_compatible_group_isomorphism_count"] = 1
    _remint(compatible, PRIMARY)
    _must_fail(lambda: PRIMARY.validate(compatible))

    nongroup = copy.deepcopy(primary)
    nongroup["body"]["records"][0]["source_multiplication_table"][1][1] = "2"
    _remint(nongroup, PRIMARY)
    _must_fail(lambda: PRIMARY.validate(nongroup))

    wrong_name = copy.deepcopy(primary)
    wrong_name["body"]["records"][0]["source_group_name_token"] = "D_4"
    _remint(wrong_name, PRIMARY)
    _must_fail(lambda: PRIMARY.validate(wrong_name))

    wrong_name_count = copy.deepcopy(independent)
    wrong_name_count["body"]["records"][0][
        "source_group_name_isomorphism_count"] += 1
    _remint(wrong_name_count, INDEPENDENT)
    _must_fail(lambda: INDEPENDENT.validate(wrong_name_count))

    authority = copy.deepcopy(independent)
    authority["body"]["claim_boundaries"]["external_error_claimed"] = True
    _remint(authority, INDEPENDENT)
    _must_fail(lambda: INDEPENDENT.validate(authority))

    stale_code = copy.deepcopy(independent)
    stale_code["body"]["implementation"]["implementation_sha256"] = "0" * 64
    _remint(stale_code, INDEPENDENT)
    _must_fail(lambda: INDEPENDENT.validate(stale_code))

    audit = _audit(primary, independent)
    DOSSIER.validate_audit(audit)
    reordered = copy.deepcopy(audit)
    reordered["body"]["cross_checks"]["conflict_record_ids"].reverse()
    reordered["audit_id"] = DOSSIER._audit_id(reordered["body"])
    _must_fail(lambda: DOSSIER.validate_audit(reordered))

    omitted = copy.deepcopy(audit)
    omitted["body"]["controls"]["source_record_count"] -= 1
    omitted["audit_id"] = DOSSIER._audit_id(omitted["body"])
    _must_fail(lambda: DOSSIER.validate_audit(omitted))

    weakened_control = copy.deepcopy(audit)
    weakened_control["body"]["controls"][
        "source_group_name_match_count"] -= 1
    weakened_control["audit_id"] = DOSSIER._audit_id(
        weakened_control["body"])
    _must_fail(lambda: DOSSIER.validate_audit(weakened_control))

    weakened_conflict = copy.deepcopy(audit)
    weakened_conflict["body"]["controls"][
        "abstractly_isomorphic_conflict_count"] -= 1
    weakened_conflict["audit_id"] = DOSSIER._audit_id(
        weakened_conflict["body"])
    _must_fail(lambda: DOSSIER.validate_audit(weakened_conflict))

    escalated = copy.deepcopy(audit)
    escalated["body"]["claim_boundaries"]["record_disposition_granted"] = True
    escalated["audit_id"] = DOSSIER._audit_id(escalated["body"])
    _must_fail(lambda: DOSSIER.validate_audit(escalated))

    print(
        "anyonwiki_grading_conflict_test=PASS exact homogeneity witness, "
        "exhaustive relabelling census, independent implementation, full-"
        "denominator audit, and authority one-fault controls")


if __name__ == "__main__":
    main()
