#!/usr/bin/env python3
"""Cheap exact controls for the six-member product projection boundary.

The existing synthetic six-member fixture intentionally contains placeholder
origin bytes and therefore is not a valid public positive for this stricter
projection.  The public positive gate uses the real closed package archive;
this focused test covers the origin contract, guards, and no-mint boundary.
"""

import copy

import canonical_identity as CI
import solver_verifier_lane_neutral_factorized_siblings_a1_product_projection \
    as PROJECTION
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE
import solver_verifier_proposal_adapters as ORIGIN


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("six-member product projection accepted " + label)


def _reference(name, schema):
    raw = CI.canonical_bytes({"schema": schema, "name": name})
    return PACKAGE.CONTRACT.artifact_reference(name, schema, raw), raw


def _origin_fixture(*, source_mode="source_blind_discovery"):
    input_reference, input_raw = _reference(
        "focused-projection-input", "focused-projection-input@v1")
    producer_reference, producer_raw = _reference(
        "focused-projection-producer", "focused-projection-producer@v1")
    proposal_reference, proposal_raw = _reference(
        "focused-projection-presentation",
        "complete-exact-nfr-presentation@v1")
    origin = ORIGIN._origin_document(
        "category_coordinates", "focused-projection-route", source_mode,
        [input_reference], [producer_reference], "focused-raw-origin", 1,
        proposal_reference)
    artifacts = {
        input_reference["artifact_id"]: input_raw,
        producer_reference["artifact_id"]: producer_raw,
        proposal_reference["artifact_id"]: proposal_raw,
    }
    return origin, artifacts


def main():
    resolved_type = (
        PACKAGE.ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage)
    original_artifact_ids = resolved_type.artifact_ids
    resolved_type.artifact_ids = property(lambda _self: ())
    try:
        rejects(
            PROJECTION._require_callpoints,
            "a replaced resolved-package property")
    finally:
        resolved_type.artifact_ids = original_artifact_ids
    PROJECTION._require_callpoints()

    projection_type = (
        PROJECTION.LaneNeutralFactorizedSiblingsA1ProductProjection)
    original_package_document = projection_type.source_release_package_document
    projection_type.source_release_package_document = property(
        lambda _self: {})
    try:
        rejects(
            PROJECTION._require_callpoints,
            "a replaced projected package-document property")
    finally:
        projection_type.source_release_package_document = (
            original_package_document)
    PROJECTION._require_callpoints()

    original_origin = PROJECTION._validate_origin
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(True)
        return "source_blind_discovery"

    PROJECTION._validate_origin = forged
    try:
        rejects(
            PROJECTION._require_callpoints,
            "a replaced local origin validator")
    finally:
        PROJECTION._validate_origin = original_origin
    assert entered == []

    original_dependency = PACKAGE.validate_package_with_artifacts
    PACKAGE.validate_package_with_artifacts = forged
    try:
        rejects(
            PROJECTION._require_callpoints,
            "a replaced package validator")
    finally:
        PACKAGE.validate_package_with_artifacts = original_dependency
    assert entered == []
    PROJECTION._require_callpoints()

    origin, artifacts = _origin_fixture()
    assert PROJECTION._validate_origin(
        origin, artifacts, "category_coordinates") == \
        "source_blind_discovery"
    copied = PROJECTION._copy_exact(origin)
    copied["body"]["route"] = "changed"
    assert origin["body"]["route"] == "focused-projection-route"

    synthetic, synthetic_artifacts = _origin_fixture(
        source_mode="synthetic_regression")
    rejects(
        lambda: PROJECTION._validate_origin(
            synthetic, synthetic_artifacts, "category_coordinates"),
        "a non-source-blind origin")
    rejects(
        lambda: PROJECTION._validate_origin(
            origin, artifacts, "symmetry_coordinates"),
        "an origin from another lane")

    missing = dict(artifacts)
    del missing[origin["body"]["proposal_artifact"]["artifact_id"]]
    rejects(
        lambda: PROJECTION._validate_origin(
            origin, missing, "category_coordinates"),
        "an absent origin presentation")

    changed = copy.deepcopy(origin)
    changed["body"]["solver_index"] = True
    changed["origin_id"] = "proposal-origin-sha256-" + \
        PROJECTION.hashlib.sha256(CI.canonical_bytes([
            "autotqft-scientific-proposal-origin@v1",
            changed["body"]])).hexdigest()
    rejects(
        lambda: PROJECTION._validate_origin(
            changed, artifacts, "category_coordinates"),
        "bool as solver index")

    changed = copy.deepcopy(origin)
    changed["body"]["writer_authority"] = True
    changed["origin_id"] = "proposal-origin-sha256-" + \
        PROJECTION.hashlib.sha256(CI.canonical_bytes([
            "autotqft-scientific-proposal-origin@v1",
            changed["body"]])).hexdigest()
    rejects(
        lambda: PROJECTION._validate_origin(
            changed, artifacts, "category_coordinates"),
        "writer authority in an origin")

    rejects(
        lambda: PROJECTION.project_release_package(object()),
        "an unvalidated package type")
    rejects(
        lambda: PROJECTION.LaneNeutralFactorizedSiblingsA1ProductProjection(),
        "caller construction")

    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_product_"
        "projection_test=PASS origin_contract=true guards=true "
        "public_positive=real-package-only authority=false")


if __name__ == "__main__":
    main()
