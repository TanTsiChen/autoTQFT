"""Focused differential and import-boundary controls for physical replay."""

import ast
import copy
import os

import solver_verifier_causal_finite_family_package_independent_replay as REPLAY
import solver_verifier_causal_finite_family_package_test as PACKAGE_TEST


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPLAYER = os.path.join(
    _HERE,
    "solver_verifier_causal_finite_family_package_independent_replay.py")
_STANDARD_LIBRARY_IMPORTS = {
    "argparse", "hashlib", "json", "os", "re", "stat", "sys",
    "unicodedata",
}


def _rejects(action, label):
    try:
        action()
    except REPLAY.IndependentCausalFiniteFamilyReplayRejected:
        return
    raise AssertionError("independent family replayer accepted " + label)


def _remint(document):
    body = document["body"]
    document["package_id"] = REPLAY._document_id(
        REPLAY.PACKAGE_PREFIX, REPLAY.PACKAGE_TAG,
        REPLAY.PACKAGE_SCHEMA, body)
    return document


def main():
    tree = ast.parse(open(_REPLAYER, "rb").read(), filename=_REPLAYER)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            raise AssertionError(
                "independent physical replayer acquired a relative/local import")
    assert imports == _STANDARD_LIBRARY_IMPORTS
    forbidden_names = {
        "canonical_identity", "closed_artifact_archive",
        "closed_artifact_closure", "solver_verifier_contract",
        "solver_verifier_causal_category_attempt",
        "solver_verifier_causal_finite_family_package",
        "solver_verifier_normal_return_batch_archive_candidate",
    }
    assert not imports & forbidden_names

    registries = {
        "intent": PACKAGE_TEST.ATTEMPT._intent_registry().document,
        "terminal": PACKAGE_TEST.ATTEMPT._terminal_registry().document,
        "batch": (
            PACKAGE_TEST.BATCH_ARCHIVE
            .compile_normal_return_batch_archive_profile_registry_candidate()
            .document),
    }
    for kind, registry in registries.items():
        actual = {
            row["artifact_schema"]: row
            for row in registry["body"]["profiles"]}
        assert actual == REPLAY._expected_registry_profiles(kind)

    package, _assignments = PACKAGE_TEST._fixture()
    assert REPLAY._validate_package(package) == package

    changed = copy.deepcopy(package)
    changed["body"]["category_algebra_recomputed_during_packaging"] = True
    _rejects(
        lambda: REPLAY._validate_package(_remint(changed)),
        "a package that crossed its algebra boundary")

    changed = copy.deepcopy(package)
    changed["body"]["families"][1]["parent_fusion_presentation"] = copy.deepcopy(
        changed["body"]["families"][1]["presentations"][0]["presentation"])
    _rejects(
        lambda: REPLAY._validate_package(_remint(changed)),
        "a braiding family bound to a non-F parent")

    changed = copy.deepcopy(package)
    changed["body"]["families"][1]["presentations"][0][
        "origin_artifacts"] = []
    _rejects(
        lambda: REPLAY._validate_package(_remint(changed)),
        "a returned presentation without its owner set")

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": REPLAY.REPLAY_AUTHORITY,
        "package_id": package["package_id"],
        "package_sha256": "0" * 64,
        "source_lane": package["body"]["source_lane"],
        "family_count": package["body"]["family_count"],
        "fusion_presentation_count":
            package["body"]["fusion_presentation_count"],
        "braided_presentation_count":
            package["body"]["braided_presentation_count"],
        "empty_family_count": package["body"]["empty_family_count"],
        "package_artifact_count": len(package["body"]["artifact_index"]),
        "package_reference_occurrence_count": 1,
        "package_cross_archive_reference_count": 1,
        "attempt_count": package["body"]["family_count"],
        "archive_manifest_count": 3 * package["body"]["family_count"],
        "archive_artifact_occurrence_count": 1,
        "archive_unique_artifact_count": 1,
        "implementation_profile":
            "python-stdlib-only-fresh-process-independent-reader@v1",
        "implementation_byte_count": 1,
        "implementation_sha256": "1" * 64,
        **{field: True for field in REPLAY._REPLAY_TRUE_FIELDS},
        **{field: False for field in REPLAY._REPLAY_FALSE_FIELDS},
    }
    receipt = {
        "schema": REPLAY.REPLAY_SCHEMA,
        "receipt_id": REPLAY._document_id(
            REPLAY.REPLAY_PREFIX, REPLAY.REPLAY_TAG,
            REPLAY.REPLAY_SCHEMA, body),
        "body": body,
    }
    assert REPLAY.validate_replay_receipt(
        receipt, package_document=package) == receipt
    changed = copy.deepcopy(receipt)
    changed["body"]["mathematical_replay_complete"] = True
    changed["receipt_id"] = REPLAY._document_id(
        REPLAY.REPLAY_PREFIX, REPLAY.REPLAY_TAG,
        REPLAY.REPLAY_SCHEMA, changed["body"])
    _rejects(
        lambda: REPLAY.validate_replay_receipt(
            changed, package_document=package),
        "a physical replay promoted to mathematical replay")

    print(
        "solver_verifier_causal_finite_family_package_independent_replay_test: "
        "the reader has a standard-library-only import boundary, exactly "
        "replays the writer's package contract, rejects missing owners and "
        "wrong causal parents, and cannot promote physical replay to category "
        "algebra, identity, admission, writer, or scientific authority")


if __name__ == "__main__":
    main()
