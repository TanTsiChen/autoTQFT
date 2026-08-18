"""Focused successor, report-binding, and route-replay controls."""

import copy
import hashlib
import json
import os
import tempfile

import anyonwiki_fp_dimension_conflict_admission_route as ROUTE
import anyonwiki_fp_dimension_conflict_dossier as DOSSIER
import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE
import anyonwiki_fp_dimension_conflict_review as REVIEW
import canonical_identity as CI
import external_error_dossier as EED
import external_error_dossier_admission as ADMISSION


def _must_fail(action, label):
    try:
        action()
    except (KeyError, OSError, TypeError, ValueError):
        return
    raise AssertionError("invalid reviewed FP evidence accepted: " + label)


def _raw_artifact(ring, role, relative):
    digest = hashlib.sha256((ring + "\0" + role).encode("ascii")).hexdigest()
    return {
        "role": role,
        "relative_path": relative,
        "item_id": "source-item-sha256:" + digest,
        "byte_length": 1,
        "sha256": digest,
    }


def _residual(label):
    row = {
        "kind": (
            "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE" if label is None
            else "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE"),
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
    }
    if label is not None:
        row["object_label"] = label
    return EVIDENCE._normalize_residual(row)


def _record(ring, rank, object_labels):
    residuals = [_residual(label) for label in object_labels] + [_residual(None)]
    residuals.sort(key=lambda row: row["assertion_key"])
    return {
        "ring": ring,
        "source_record_id": "anyonwiki:based-ring:" + ring,
        "source_locator": "pages/Lists/losmffr.md#" + ring,
        "raw_artifacts": [
            _raw_artifact(
                ring, "record_page", "pages/FRPages/%s.md" % ring),
            _raw_artifact(
                ring, "fusion_table",
                "data/FusionRings/%s/multtab.csv" % ring),
            _raw_artifact(
                ring, "decimal_table",
                "data/FusionRings/%s/qdims.csv" % ring),
        ],
        "rank": rank,
        "object_count": rank,
        "page_fusion_tensor_equals_csv": True,
        "based_ring_axioms_proved": True,
        "exact_symbolic_equality_count": rank + 1 - len(residuals),
        "golden_ratio_definition_proved": False,
        "page_decimal_unique_nearest_count": rank + 1,
        "csv_decimal_unique_nearest_count": rank + 1,
        "page_decimal_places": {"4": rank + 1},
        "csv_decimal_places": {"15": rank + 1},
        "state": "FP_SYMBOLIC_CONFLICT_CANDIDATE",
        "scientific_residuals": residuals,
    }


def _certificate(role, records):
    source_registry_raw = open(EVIDENCE.SOURCE_REGISTRY_PATH, "rb").read()
    source_registry = json.loads(source_registry_raw)
    snapshot = source_registry["sources"]["anyonwiki"][
        "public_membership_snapshot"]
    body = {
        "authority": EVIDENCE.AUTHORITY,
        "implementation": EVIDENCE._implementation(role),
        "inputs": {
            "source_snapshot": {
                "identity_kind": "external_tree_sha256",
                "identity": snapshot["identity"],
                "sha256": snapshot["sha256"],
            },
            "source_registry": {
                "path": "sources/manifest.json",
                "sha256": hashlib.sha256(source_registry_raw).hexdigest()},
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
    document = {
        "schema": EVIDENCE.SCHEMA,
        "certificate_id": EVIDENCE._certificate_id(body),
        "body": body,
    }
    return EVIDENCE.validate(document)


def _audit(primary, primary_raw, primary_path,
           independent, independent_raw, independent_path, root):
    summary = primary["body"]["summary"]
    keys = [
        key for key, _record_row, _residual_row in
        DOSSIER._candidate_rows(primary["body"]["records"])]
    p_paths = {
        row["path"] for row in primary["body"]["implementation"]["sources"]}
    i_paths = {
        row["path"] for row in independent["body"]["implementation"]["sources"]}
    body = {
        "authority": DOSSIER.AUDIT_AUTHORITY,
        "implementation": DOSSIER._implementation(),
        "certificates": {
            "primary": DOSSIER._certificate_binding(
                primary, primary_raw, primary_path, root),
            "independent": DOSSIER._certificate_binding(
                independent, independent_raw, independent_path, root),
        },
        "cross_checks": {
            "frozen_inputs_identical": True,
            "theorem_identical": True,
            "comparison_contract_identical": True,
            "all_record_projections_identical": True,
            "full_record_accounting_both": True,
            "candidate_assertion_keys": keys,
            "shared_implementation_source_paths": sorted(p_paths & i_paths),
            "primary_only_implementation_source_paths": sorted(p_paths - i_paths),
            "independent_only_implementation_source_paths": sorted(i_paths - p_paths),
            "core_scientific_implementations_distinct": True,
        },
        "our_side_audits": {
            "source_acquisition": "PASSED_PINNED_SNAPSHOT",
            "parser": "PASSED_TWO_IMPLEMENTATIONS",
            "normalization": "PASSED_EXACT_ROOT_IDENTITIES",
            "entity_resolution": "PASSED_EXHAUSTIVE_SOURCE_RECORD_LOCAL",
            "conventions": "PASSED_CLOSED_FP_FIELD_AND_PRECISION_GRAMMARS",
            "solver": "NOT_APPLICABLE_SOURCE_BLIND_FINITE_DERIVATION",
            "checker": "PASSED_TWO_IMPLEMENTATIONS",
        },
        "controls": dict(summary),
        "candidate_grade": "REFUTED_THEOREM_REPLAYED",
        "review_state": "PENDING",
        "claim_boundaries": dict(DOSSIER._BOUNDARIES),
    }
    return DOSSIER.validate_audit({
        "schema": DOSSIER.AUDIT_SCHEMA,
        "audit_id": DOSSIER._audit_id(body),
        "body": body,
    })


def _fixture(root):
    records = [
        _record("FR_3_1_0_3", 3, ()),
        _record("FR_5_1_0_10", 5, ()),
        _record("FR_6_1_0_14", 6, ()),
        _record("FR_8_1_0_36", 8, ("2", "3", "4", "5", "7", "8")),
    ]
    primary = _certificate(EVIDENCE.PRIMARY_ROLE, records)
    independent = _certificate(EVIDENCE.INDEPENDENT_ROLE, copy.deepcopy(records))
    primary_path = os.path.join(root, "evidence", "primary.json")
    independent_path = os.path.join(root, "evidence", "independent.json")
    audit_path = os.path.join(root, "evidence", "audit.json")
    DOSSIER._write_atomic(primary_path, primary)
    DOSSIER._write_atomic(independent_path, independent)
    primary_raw = open(primary_path, "rb").read()
    independent_raw = open(independent_path, "rb").read()
    audit = _audit(
        primary, primary_raw, primary_path,
        independent, independent_raw, independent_path, root)
    DOSSIER._write_atomic(audit_path, audit)
    pending = DOSSIER._build_dossiers(
        primary=primary, primary_path=primary_path,
        independent=independent, independent_path=independent_path,
        audit=audit, audit_path=audit_path, artifact_root=root)
    paths = {}
    for key, document in pending.items():
        path = os.path.join(root, "evidence", "pending", key.replace(":", "_") + ".json")
        DOSSIER._write_atomic(path, document)
        paths[key] = path
    return paths


def _contains_forbidden_result_semantics(value):
    if isinstance(value, dict):
        if any(key in value for key in (
                "record_disposition", "scientific_error_disposition")):
            return True
        return any(_contains_forbidden_result_semantics(row)
                   for row in value.values())
    if isinstance(value, list):
        return any(_contains_forbidden_result_semantics(row) for row in value)
    return False


def main():
    report_raw = REVIEW.load_report()
    manifest = REVIEW.parse_report(report_raw)
    assert tuple(manifest["assertion_keys"]) == REVIEW.EXPECTED_ASSERTION_KEYS

    with tempfile.TemporaryDirectory() as root:
        pending_paths = _fixture(root)
        reviewed = REVIEW.confirm_all(pending_paths, root)
        assert tuple(reviewed) == REVIEW.EXPECTED_ASSERTION_KEYS
        registry = ROUTE.registry()
        predecessor_ids = set()
        successor_ids = set()
        event_ids = set()
        for key, bundle in reviewed.items():
            dossier = bundle["dossier"]
            EED.validate(dossier)
            assert REVIEW.candidate_key(dossier) == key
            assert dossier["review"]["status"] == "CONFIRMED"
            assert dossier["review"]["event_id"] not in event_ids
            event_ids.add(dossier["review"]["event_id"])
            predecessor = json.loads(bundle["predecessor_raw"])
            predecessor_ids.add(predecessor["dossier_id"])
            successor_ids.add(dossier["dossier_id"])
            assert dossier["dossier_id"] != predecessor["dossier_id"]
            closure = REVIEW.artifact_closure(dossier, root, report_raw)
            receipt = ADMISSION.build_admission_receipt(
                bundle["dossier_raw"], closure, bundle["review_event_raw"],
                registry=registry, route_profile=ROUTE.ROUTE_PROFILE)
            assert receipt["body"]["item_evidence_state"] == "OPEN"
            assert all(value is False for value in
                       receipt["body"]["claim_boundaries"].values())
            assert not _contains_forbidden_result_semantics(receipt)
        assert len(predecessor_ids) == len(successor_ids) == len(event_ids) == 10
        assert predecessor_ids.isdisjoint(successor_ids)

        missing = dict(pending_paths)
        missing.pop(next(iter(missing)))
        _must_fail(
            lambda: REVIEW.confirm_all(missing, root),
            "missing reviewed assertion")

        crossed = dict(pending_paths)
        first, second = tuple(crossed)[:2]
        crossed[first], crossed[second] = crossed[second], crossed[first]
        _must_fail(
            lambda: REVIEW.confirm_all(crossed, root),
            "predecessor keyed to another assertion")

        first_bundle = reviewed[REVIEW.EXPECTED_ASSERTION_KEYS[0]]
        _must_fail(
            lambda: REVIEW.build_successor(
                first_bundle["predecessor_raw"],
                first_bundle["predecessor_path"], report_raw + b"\n"),
            "review report byte drift")

        forged = copy.deepcopy(first_bundle["dossier"])
        forged["claim"]["controls"][-1]["artifact"]["sha256"] = "0" * 64
        forged["dossier_id"] = first_bundle["dossier"]["dossier_id"]
        forged["review"]["event_id"] = ADMISSION.expected_review_event_id(forged)
        forged_raw = CI.canonical_bytes(forged)
        forged_event = ADMISSION.build_review_event_artifact(forged_raw)
        _must_fail(lambda: REVIEW.validate_successor(
            forged_raw, first_bundle["predecessor_raw"],
            first_bundle["predecessor_path"], report_raw, forged_event),
            "review-report reference drift")

        forged_predecessor = json.loads(first_bundle["predecessor_raw"])
        forged_predecessor["claim"]["source_assertion"][
            "asserted_meaning"] = "self-consistent but unreviewed replacement"
        forged_predecessor_path = os.path.join(
            root, "evidence", "pending", "forged-meaning.json")
        DOSSIER._write_atomic(forged_predecessor_path, forged_predecessor)
        forged_predecessor_raw = open(forged_predecessor_path, "rb").read()
        forged_successor, forged_successor_raw, forged_review_raw = (
            REVIEW.build_successor(
                forged_predecessor_raw,
                os.path.relpath(forged_predecessor_path, root).replace(
                    os.sep, "/"), report_raw))
        forged_closure = REVIEW.artifact_closure(
            forged_successor, root, report_raw)
        _must_fail(lambda: ADMISSION.build_admission_receipt(
            forged_successor_raw, forged_closure, forged_review_raw,
            registry=registry, route_profile=ROUTE.ROUTE_PROFILE),
            "self-consistent predecessor meaning replacement")

        closure = REVIEW.artifact_closure(
            first_bundle["dossier"], root, report_raw)
        primary_path = first_bundle["dossier"]["claim"][
            "exact_contradiction"]["certificate"]["path"]
        bad_closure = dict(closure)
        bad_closure[primary_path] += b"\n"
        _must_fail(lambda: ADMISSION.build_admission_receipt(
            first_bundle["dossier_raw"], bad_closure,
            first_bundle["review_event_raw"], registry=registry,
            route_profile=ROUTE.ROUTE_PROFILE), "primary certificate drift")

    print(
        "anyonwiki_fp_dimension_conflict_review_test=PASS "
        "review_report_exact_bytes successor_identity=10 fresh_child_route "
        "item_state=OPEN record_disposition=none all_authority=false")


if __name__ == "__main__":
    main()
