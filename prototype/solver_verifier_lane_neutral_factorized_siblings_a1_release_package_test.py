#!/usr/bin/env python3
"""Focused exact controls for the six-member lane-neutral package."""

import copy
import sys

import canonical_identity as CI
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE
import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification \
    as QUALIFICATION
import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification_test \
    as QUALIFICATION_TEST


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("six-member release package accepted " + label)


def progress(phase, state):
    print(
        "FACTORIZED_SIBLINGS_A1_RELEASE_PACKAGE_TEST phase=%s state=%s "
        "authority=false" % (phase, state),
        file=sys.stderr, flush=True)


def _package_projection_fixture():
    progress("qualification-fixture", "STARTED")
    qualification, artifacts, *_unused = QUALIFICATION_TEST._fixture()
    progress("qualification-fixture", "RETURNED")
    root_reference = QUALIFICATION.release_qualification_reference(
        qualification)
    references = {root_reference["artifact_id"]: root_reference}
    for occurrence in QUALIFICATION.release_qualification_occurrences(
            qualification):
        reference = occurrence.reference
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise AssertionError(
                "focused qualification has unequal exact references")
        references[reference["artifact_id"]] = reference
    assignments = tuple(
        (references[artifact_id], artifacts[artifact_id])
        for artifact_id in sorted(references))
    progress("package-compile", "STARTED")
    package, _generated, package_artifacts = (
        PACKAGE._compile_package_documents(
            qualification, artifacts, assignments))
    progress("package-compile", "RETURNED")
    progress("package-replay", "STARTED")
    assert PACKAGE.validate_package_with_artifacts(
        package, package_artifacts) == package
    progress("package-replay", "RETURNED")
    return qualification, package, package_artifacts


def main():
    progress("guard", "STARTED")
    original_projection = PACKAGE._projection
    forged_entered = []

    def forged_projection(*_args, **_kwargs):
        forged_entered.append(True)
        return original_projection(*_args, **_kwargs)

    PACKAGE._projection = forged_projection
    try:
        rejects(
            PACKAGE.compile_release_package_profile_registry_candidate,
            "replaced local projection")
    finally:
        PACKAGE._projection = original_projection
    assert forged_entered == []

    original_ci = PACKAGE.CI
    PACKAGE.CI = object()
    try:
        rejects(
            PACKAGE.compile_release_package_profile_registry_candidate,
            "replaced dependency owner")
    finally:
        PACKAGE.CI = original_ci

    original_sha256 = PACKAGE.hashlib.sha256
    PACKAGE.hashlib.sha256 = lambda *_args, **_kwargs: None
    try:
        rejects(
            PACKAGE.compile_release_package_profile_registry_candidate,
            "replaced hashing callpoint")
    finally:
        PACKAGE.hashlib.sha256 = original_sha256
    progress("guard", "RETURNED")

    progress("projection-fixture", "STARTED")
    qualification, root, artifacts = _package_projection_fixture()
    progress("projection-fixture", "RETURNED")
    progress("package-validation", "STARTED")
    rejects(
        lambda: PACKAGE.build_release_package_candidate(qualification),
        "a qualification document without its resolved closure")
    assert qualification["qualification_id"] == (
        root["body"]["source_qualification"]["artifact_id"])
    body = root["body"]
    assert (
        body["member_count"], body["support_count"],
        body["assurance_count"], body["category_class_count"],
        body["fusion_category_class_count"],
        body["braided_category_class_count"]
    ) == (6, 12, 12, 9, 4, 5)
    assert body["source_lanes"] == [
        "category_coordinates", "symmetry_coordinates"]
    assert len(body["contained_membership_bridge_domain"]) == 2
    assert sum(
        row["presentation_count"] for row in body["category_classes"]
    ) == 12
    assert body["artifact_count"] == len(body["artifact_index"])
    assert body["package_module_source"]["artifact_schema"] == (
        "python-source@v1")
    assert body["package_schema_source"]["artifact_schema"] == (
        "json-schema-source@v1")
    assert all(body[field] is True for field in PACKAGE._TRUE_PACKAGE_FIELDS)
    assert all(
        body[field] is False for field in PACKAGE._FALSE_AUTHORITY_FIELDS)

    assurances = [
        PACKAGE.loads_assurance(artifacts[reference["artifact_id"]])
        for reference in body["assurances"]]
    assert len(assurances) == 12
    package_occurrences = PACKAGE.package_occurrences(root)
    assert len({row.occurrence for row in package_occurrences}) == len(
        package_occurrences)
    for assurance in assurances:
        occurrences = PACKAGE.assurance_occurrences(assurance)
        assert len({row.occurrence for row in occurrences}) == len(
            occurrences)
    assert {row["body"]["category_level"] for row in assurances} == {
        "F", "R"}
    assert all(
        row["body"]["fresh_verifier_receipt_proved"] is True
        for row in assurances)

    registry = PACKAGE.compile_release_package_profile_registry_candidate()
    assert len(registry._profiles) == PACKAGE.PROFILE_COUNT == 164
    assert PACKAGE.SCHEMA in registry._profiles
    assert PACKAGE.ASSURANCE_SCHEMA in registry._profiles
    assert registry.document["registry_id"] == (
        "closed-artifact-profile-registry-sha256-"
        "e898f93deff2f987962901cce8bfe6c2f10edffa56fc72c128436d86c38e161d")
    progress("package-validation", "RETURNED")

    progress("adversarial", "STARTED")
    changed = copy.deepcopy(root)
    changed["body"]["member_count"] = True
    rejects(lambda: PACKAGE.validate_package(changed), "bool as member count")

    changed = copy.deepcopy(root)
    changed["body"]["source_lanes"].reverse()
    changed["package_id"] = PACKAGE._content_id(
        PACKAGE.PACKAGE_PREFIX, PACKAGE.PACKAGE_TAG, changed["body"])
    rejects(lambda: PACKAGE.validate_package(changed), "reordered lanes")

    changed_artifacts = dict(artifacts)
    assurance_id = body["assurances"][0]["artifact_id"]
    changed_artifacts[assurance_id] += b" "
    rejects(
        lambda: PACKAGE.validate_package_with_artifacts(
            root, changed_artifacts),
        "tampered qualified support bytes")

    changed_artifacts = dict(artifacts)
    schema_source_id = body["package_schema_source"]["artifact_id"]
    changed_artifacts[schema_source_id] += b" "
    rejects(
        lambda: PACKAGE.validate_package_with_artifacts(
            root, changed_artifacts),
        "tampered package schema source bytes")

    changed_assurance = copy.deepcopy(assurances[0])
    changed_assurance["body"]["fresh_verifier_receipt"] = (
        assurances[1]["body"]["fresh_verifier_receipt"])
    changed_assurance["assurance_id"] = PACKAGE._content_id(
        PACKAGE.ASSURANCE_PREFIX, PACKAGE.ASSURANCE_TAG,
        changed_assurance["body"])
    PACKAGE.validate_assurance(changed_assurance)
    changed_reference = PACKAGE.assurance_reference(changed_assurance)
    changed_artifacts = dict(artifacts)
    changed_artifacts[changed_reference["artifact_id"]] = CI.canonical_bytes(
        changed_assurance)
    changed_root = copy.deepcopy(root)
    old_reference = changed_root["body"]["assurances"][0]
    changed_root["body"]["assurances"][0] = changed_reference
    changed_root["body"]["assurances"].sort(
        key=lambda row: row["artifact_id"])
    for category in changed_root["body"]["category_classes"]:
        for member in category["qualified_members"]:
            if member["assurance_claim"] == old_reference:
                member["assurance_claim"] = changed_reference
        category["qualified_members"].sort(
            key=lambda row: row["membership_claim"]["artifact_id"])
    changed_root["package_id"] = PACKAGE._content_id(
        PACKAGE.PACKAGE_PREFIX, PACKAGE.PACKAGE_TAG,
        changed_root["body"])
    PACKAGE.validate_package(changed_root)
    rejects(
        lambda: PACKAGE.validate_package_with_artifacts(
            changed_root, changed_artifacts),
        "a fresh receipt joined to another qualified support")
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_release_package_"
        "test=PASS members=6 supports=12 classes=9 profiles=164 "
        "projection_replay=true physical_reopen=real-archive-only "
        "authority=false")


if __name__ == "__main__":
    main()
