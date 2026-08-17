"""Cheap exact joins and adversarial controls for family admission."""

import copy

import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_family_admission as ADMISSION
import solver_verifier_causal_family_identity as IDENTITY
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


_LABELS = ["1", "x"]
_N = [
    ["1", "1", "1", 1],
    ["1", "x", "x", 1],
    ["x", "1", "x", 1],
    ["x", "x", "1", 1],
]


def _ref(artifact_id, schema):
    raw = CI.canonical_bytes({"fixture": artifact_id})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _identity(level, f_marker, joint_marker=None):
    keywords = {
        "canonical_f_orbit_signature": CI.canonical_json(
            {"fixture_f_signature": f_marker})}
    if level == "R":
        keywords["canonical_joint_fr_orbit_signature"] = CI.canonical_json(
            {"fixture_joint_signature": joint_marker})
    return K2.mint_spine_identity(level, _LABELS, "1", _N, **keywords)


def _fixture():
    f_presentations = [
        _ref("admission-fixture-f-1", ADAPTER.FUSION_PRESENTATION_PROFILE),
        _ref("admission-fixture-f-2", ADAPTER.FUSION_PRESENTATION_PROFILE),
    ]
    r_presentations = [
        _ref("admission-fixture-r-%d" % index,
             ADAPTER.BRAIDED_PRESENTATION_PROFILE)
        for index in range(1, 5)]
    f_identities = [_identity("F", marker) for marker in (1, 2)]
    r_identities = [
        _identity("R", 1, 1), _identity("R", 1, 2),
        _identity("R", 2, 1), _identity("R", 2, 2),
    ]

    f_receipts = [
        _ref("admission-fixture-f-receipt-%d" % index,
             CONTRACT.RECEIPT_SCHEMA)
        for index in range(1, 3)]
    r_receipts = [
        _ref("admission-fixture-r-receipt-%d" % index,
             CONTRACT.RECEIPT_SCHEMA)
        for index in range(1, 5)]

    def presentation_row(presentation, receipt, marker, origin_count=1):
        return {
            "presentation": presentation,
            "verification_receipt": receipt,
            "selection_qualification": _ref(
                "admission-fixture-selection-" + marker,
                BATCH_ARCHIVE.SELECTION_SCHEMA),
            "origin_artifacts": [
                _ref(
                    "admission-fixture-origin-%s-%d" % (marker, index),
                    ADAPTER.ORIGIN_SCHEMA)
                for index in range(1, origin_count + 1)],
        }

    def family(kind, ordinal, rows, parent=None):
        digit = str(ordinal)
        return {
            "family_kind": kind,
            "parent_fusion_presentation": parent,
            "attempt_id":
                "causal-category-attempt-sha256-" + digit * 64,
            "terminal_manifest_id":
                "closed-artifact-closure-manifest-sha256-" + digit * 64,
            "attempt_terminal": _ref(
                "admission-fixture-terminal-%d" % ordinal,
                ATTEMPT.TERMINAL_SCHEMA),
            "coverage_receipt": _ref(
                "admission-fixture-coverage-%d" % ordinal,
                CONTRACT.RECEIPT_SCHEMA),
            "presentations": rows,
        }

    families = [
        family("fusion", 1, [
            presentation_row(
                f_presentations[0], f_receipts[0], "f-1", origin_count=2),
            presentation_row(f_presentations[1], f_receipts[1], "f-2"),
        ]),
        family("braiding", 2, [
            presentation_row(r_presentations[0], r_receipts[0], "r-1"),
            presentation_row(r_presentations[1], r_receipts[1], "r-2"),
        ], f_presentations[0]),
        family("braiding", 3, [
            presentation_row(r_presentations[2], r_receipts[2], "r-3"),
            presentation_row(r_presentations[3], r_receipts[3], "r-4"),
        ], f_presentations[1]),
    ]
    package = {"body": {"families": families}}
    identity_result = {"body": {
        "fusion_presentations": [{
            "presentation": f_presentations[index],
            "verification_receipt": f_receipts[index],
            "category_identity": f_identities[index],
            "quotient_member_index": index + 1,
            "quotient_orbit_index": index + 1,
        } for index in range(2)],
        "braided_presentations": [{
            "presentation": r_presentations[index],
            "parent_fusion_presentation": f_presentations[index // 2],
            "verification_receipt": r_receipts[index],
            "category_identity": r_identities[index],
            "quotient_member_index": index + 1,
            "quotient_orbit_index": index + 1,
        } for index in range(4)],
    }}
    return package, identity_result


def _document(categories, *, family_count=3, empty_count=0):
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": ADMISSION.AUTHORITY,
        "source_lane": "category_coordinates",
        "source_package": _ref(
            "admission-fixture-package", PACKAGE.SCHEMA),
        "identity_consistency_result": _ref(
            "admission-fixture-identity", IDENTITY.SCHEMA),
        "terminal_domain_accounting_receipt": _ref(
            "admission-fixture-accounting", CONTRACT.RECEIPT_SCHEMA),
        "categories": categories,
        "category_count": len(categories),
        "fusion_category_count": sum(
            row["level"] == "F" for row in categories),
        "braided_category_count": sum(
            row["level"] == "R" for row in categories),
        "presentation_count": sum(
            row["presentation_count"] for row in categories),
        "origin_occurrence_count": sum(
            row["origin_occurrence_count"] for row in categories),
        "source_family_count": family_count,
        "source_empty_family_count": empty_count,
        **{field: True for field in ADMISSION._TRUE_FIELDS},
        **{field: False for field in ADMISSION._FALSE_FIELDS},
    }
    return {
        "schema": ADMISSION.SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "admission_id": ADMISSION._content_id(body),
        "body": body,
    }


def _remint(document):
    document["admission_id"] = ADMISSION._content_id(document["body"])
    return document


def _rejects(action, label):
    try:
        action()
    except ADMISSION.CausalFamilyAdmissionRejected:
        return
    raise AssertionError("candidate family admission accepted " + label)


def main():
    package, identity_result = _fixture()
    categories = ADMISSION._build_categories(package, identity_result)
    assert len(categories) == 6
    assert sum(row["presentation_count"] for row in categories) == 6
    assert sum(row["origin_occurrence_count"] for row in categories) == 7
    document = _document(categories)
    assert ADMISSION.validate_result(document) == document

    # Admission groups an already established identity; it does not choose a
    # display representative or discard repeated presentations/origins.
    fusion_only_package = copy.deepcopy(package)
    fusion_only_package["body"]["families"] = [
        fusion_only_package["body"]["families"][0]]
    fusion_only_identity = copy.deepcopy(identity_result)
    fusion_only_identity["body"]["braided_presentations"] = []
    fusion_only_identity["body"]["fusion_presentations"][1][
        "category_identity"] = copy.deepcopy(
            fusion_only_identity["body"]["fusion_presentations"][0][
                "category_identity"])
    fusion_only_identity["body"]["fusion_presentations"][1][
        "quotient_orbit_index"] = 1
    grouped = ADMISSION._build_categories(
        fusion_only_package, fusion_only_identity)
    assert len(grouped) == 1
    assert grouped[0]["presentation_count"] == 2
    assert grouped[0]["origin_occurrence_count"] == 3
    grouped_document = _document(grouped, family_count=1)
    assert ADMISSION.validate_result(grouped_document) == grouped_document

    changed_identity = copy.deepcopy(fusion_only_identity)
    changed_identity["body"]["fusion_presentations"][1][
        "quotient_orbit_index"] = 2
    _rejects(
        lambda: ADMISSION._build_categories(
            fusion_only_package, changed_identity),
        "one identity crossing two quotient orbits")

    changed_package = copy.deepcopy(package)
    changed_package["body"]["families"][0]["presentations"][0][
        "verification_receipt"] = _ref(
            "admission-fixture-wrong-receipt", CONTRACT.RECEIPT_SCHEMA)
    _rejects(
        lambda: ADMISSION._build_categories(
            changed_package, identity_result),
        "a package/identity receipt mismatch")

    changed = copy.deepcopy(document)
    braided_category = next(
        row for row in changed["body"]["categories"] if row["level"] == "R")
    current_parent_id = braided_category[
        "parent_fusion_category_identity"]["id"]
    wrong_parent = next(
        row["category_identity"] for row in changed["body"]["categories"]
        if row["level"] == "F" and
        row["category_identity"]["id"] != current_parent_id)
    braided_category["parent_fusion_category_identity"] = copy.deepcopy(
        wrong_parent)
    _rejects(
        lambda: ADMISSION.validate_result(_remint(changed)),
        "a braided category attached to the wrong admitted F identity")

    changed = copy.deepcopy(document)
    changed["body"]["current_view_membership_established"] = True
    _rejects(
        lambda: ADMISSION.validate_result(_remint(changed)),
        "current-view authority")

    changed = copy.deepcopy(document)
    changed["body"]["categories"][0]["presentations"][0][
        "origin_artifacts"].append(copy.deepcopy(
            changed["body"]["categories"][0]["presentations"][0][
                "origin_artifacts"][0]))
    changed["body"]["categories"][0]["origin_occurrence_count"] += 1
    changed["body"]["origin_occurrence_count"] += 1
    _rejects(
        lambda: ADMISSION.validate_result(_remint(changed)),
        "a duplicated origin occurrence")

    _rejects(
        lambda: ADMISSION.CausalFamilyAdmissionExecution(document, {}),
        "a caller-forged process capability")

    print(
        "solver_verifier_causal_family_admission_test: exact package/identity "
        "joins produced one candidate record per complete SP2 while retaining "
        "all presentation and origin occurrences; repeated presentations of "
        "one identity grouped without loss, and quotient-crossing, receipt, "
        "F-parent, authority, duplicate-origin, and forged-capability controls "
        "passed")


if __name__ == "__main__":
    main()
