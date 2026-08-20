"""Focused structural controls for source-bound FP candidate evidence."""

import copy
import os
import sys

import jsonschema

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE


def _must_fail(action):
    try:
        action()
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("mutated FP candidate evidence was accepted")


def _artifact(role, path, suffix):
    return {
        "role": role,
        "relative_path": path,
        "item_id": "source-item-sha256:" + suffix * 64,
        "byte_length": 1,
        "sha256": suffix * 64,
    }


def _document():
    ring = "FR_2_1_0_2"
    residual = EVIDENCE._normalize_residual({
        "kind": "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE",
        "object_label": "2",
        "source_token": "1",
        "source_exact_identity": {
            "minimal_polynomial_coefficients": [1, -1],
            "root_index": 1,
            "root_order": "ascending_real_roots_exact@v1",
        },
        "derived_exact_identity": {
            "minimal_polynomial_coefficients": [1, -1, -1],
            "root_index": 2,
            "root_order": "ascending_real_roots_exact@v1",
        },
    })
    records = [{
        "ring": ring,
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "source_locator": "pages/Lists/losmffr.md#" + ring,
        "raw_artifacts": [
            _artifact("record_page", "pages/FRPages/%s.md" % ring, "a"),
            _artifact(
                "fusion_table", "data/FusionRings/%s/multtab.csv" % ring,
                "b"),
            _artifact(
                "decimal_table", "data/FusionRings/%s/qdims.csv" % ring,
                "c"),
        ],
        "rank": 2,
        "object_count": 2,
        "page_fusion_tensor_equals_csv": True,
        "based_ring_axioms_proved": True,
        "exact_symbolic_equality_count": 2,
        "golden_ratio_definition_proved": False,
        "page_decimal_unique_nearest_count": 3,
        "csv_decimal_unique_nearest_count": 3,
        "page_decimal_places": {"5": 3},
        "csv_decimal_places": {"15": 3},
        "state": "FP_SYMBOLIC_CONFLICT_CANDIDATE",
        "scientific_residuals": [residual],
    }]
    body = {
        "authority": EVIDENCE.AUTHORITY,
        "implementation": EVIDENCE._implementation(EVIDENCE.PRIMARY_ROLE),
        "inputs": {
            "source_snapshot": {
                "identity_kind": "external_tree_sha256",
                "identity": "fixture",
                "sha256": "d" * 64,
            },
            "source_registry": {
                "path": "sources/manifest.json", "sha256": "e" * 64},
            "source_universe": {
                "schema": "source-local-universe@v1",
                "universe_id": "source-local-universe-sha256:" + "f" * 64,
                "sha256": "1" * 64,
            },
            "scientific_reference": EVIDENCE._reference(),
        },
        "theorem": EVIDENCE._theorem(),
        "comparison_contract": EVIDENCE._comparison_contract(),
        "records": records,
        "summary": EVIDENCE._summary(records),
        "claim_boundaries": dict(EVIDENCE._BOUNDARIES),
    }
    return {
        "schema": EVIDENCE.SCHEMA,
        "certificate_id": EVIDENCE._certificate_id(body),
        "body": body,
    }


def _reseal(document):
    document["certificate_id"] = EVIDENCE._certificate_id(document["body"])
    return document


def main():
    document = _document()
    EVIDENCE.validate(document)

    forged = copy.deepcopy(document)
    forged["body"]["records"][0]["scientific_residuals"][0][
        "derived_exact_identity"] = forged["body"]["records"][0][
            "scientific_residuals"][0]["source_exact_identity"]
    _must_fail(lambda: EVIDENCE.validate(_reseal(forged)))

    forged = copy.deepcopy(document)
    forged["body"]["records"][0]["exact_symbolic_equality_count"] = True
    _must_fail(lambda: EVIDENCE.validate(_reseal(forged)))

    forged = copy.deepcopy(document)
    forged["body"]["records"][0]["raw_artifacts"].pop()
    _must_fail(lambda: EVIDENCE.validate(_reseal(forged)))

    forged = copy.deepcopy(document)
    forged["body"]["records"][0]["state"] = "FP_SYMBOLIC_MATCH"
    _must_fail(lambda: EVIDENCE.validate(_reseal(forged)))

    forged = copy.deepcopy(document)
    forged["body"]["claim_boundaries"]["external_error_claimed"] = True
    _must_fail(lambda: EVIDENCE.validate(_reseal(forged)))

    print(
        "anyonwiki_fp_dimension_conflict_evidence_test=PASS "
        "exact_roots terminal_accounting source_binding authority_ceiling")


if __name__ == "__main__":
    main()
