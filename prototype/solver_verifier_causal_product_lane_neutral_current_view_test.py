#!/usr/bin/env python3
"""Focused compatibility controls for lane-neutral current-view input."""

import copy
import os
import sys
import tempfile

import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_causal_product_current_view_test as PRODUCT_TEST
import solver_verifier_lane_neutral_factorized_siblings_a1_product_projection \
    as PROJECTION
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("lane-neutral current view accepted " + label)


def progress(phase, state):
    print(
        "LANE_NEUTRAL_CURRENT_VIEW_TEST phase=%s state=%s authority=false" %
        (phase, state), file=sys.stderr, flush=True)


def _lane_neutral_member(member, package_name):
    changed = copy.deepcopy(member)
    changed["assurance_occurrences"][0]["assurance_claim"] = (
        PRODUCT_TEST.reference(
            package_name + "-assurance", PACKAGE.ASSURANCE_SCHEMA))
    changed["assurance_occurrences"][0]["source_release_package"] = (
        PRODUCT_TEST.reference(package_name, PACKAGE.SCHEMA))
    return changed


def _cheap_contract():
    identity, _distinct, logical, membership, _other_membership = (
        PRODUCT_TEST.exact_membership_inputs())
    physical_a = PRODUCT_TEST.reference(
        "lane-neutral-physical-a", "complete-exact-nf-presentation@v1")
    physical_b = PRODUCT_TEST.reference(
        "lane-neutral-physical-b", "complete-exact-nf-presentation@v1")
    old_member = PRODUCT_TEST.member(
        membership, logical, physical_a,
        assurance_name="legacy-assurance",
        package_name="legacy-package", origin_name="legacy-origin")
    new_member = _lane_neutral_member(PRODUCT_TEST.member(
        membership, logical, physical_b,
        assurance_name="lane-neutral-assurance",
        package_name="placeholder", origin_name="lane-neutral-origin",
        lane="symmetry_coordinates",
        modes=["source_blind_discovery"]), "lane-neutral-package")
    old_record = PRODUCT._build_record("F", identity, [old_member])
    new_record = PRODUCT._build_record("F", identity, [new_member])
    new_member_second = copy.deepcopy(new_member)
    new_member_second["physical_presentations"] = [physical_a]
    new_occurrence = new_member_second["assurance_occurrences"][0]
    new_occurrence["assurance_claim"] = PRODUCT_TEST.reference(
        "lane-neutral-package-assurance-second", PACKAGE.ASSURANCE_SCHEMA)
    new_occurrence["physical_presentation"] = physical_a
    new_occurrence["origin_artifacts"] = [PRODUCT_TEST.reference(
        "lane-neutral-origin-second",
        "scientific-proposal-origin@v1-candidate")]
    folded = PRODUCT._build_projected_category_record(
        "F", identity, [new_member, new_member_second])
    assert folded["body"]["membership_count"] == 1
    assert folded["body"]["physical_presentation_count"] == 2
    assert folded["body"]["assurance_occurrence_count"] == 2
    merged = PRODUCT._merge_records(old_record, new_record)
    packages = merged["body"]["source_release_packages"]
    assert {row["artifact_schema"] for row in packages} == {
        PRODUCT.RELEASE_PACKAGE.SCHEMA, PACKAGE.SCHEMA}
    assert {
        occurrence["assurance_claim"]["artifact_schema"]
        for occurrence in merged["body"]["memberships"][0][
            "assurance_occurrences"]
    } == {PRODUCT.QUALIFICATION.ASSURANCE_SCHEMA, PACKAGE.ASSURANCE_SCHEMA}
    assert merged["body"]["membership_count"] == 1
    assert merged["body"]["physical_presentation_count"] == 2
    assert merged["body"]["assurance_occurrence_count"] == 2
    assert merged["body"]["source_lanes"] == [
        "category_coordinates", "symmetry_coordinates"]

    empty = PRODUCT.ResolvedCausalProductCurrentView(
        PRODUCT._empty_snapshot(), None, {})
    records = {merged["body"]["record_key"]: merged}
    snapshot = PRODUCT._build_snapshot(empty, records, packages)
    assert snapshot["body"]["release_package_count"] == 2
    assert snapshot["body"]["record_count"] == 1
    assert snapshot["body"]["membership_count"] == 1
    head = PRODUCT._build_head(snapshot, None)
    receipt = PRODUCT._receipt(
        outcome="COMMITTED", package_reference=packages[1],
        expected_head_revision_id=None, head=head, snapshot=snapshot,
        objects_published=1, objects_idempotent=0,
        head_root_publication="PUBLISHED",
        active_head_replacement="REPLACED")
    assert receipt["body"]["release_package"]["artifact_schema"] in {
        PRODUCT.RELEASE_PACKAGE.SCHEMA, PACKAGE.SCHEMA}
    assert all(
        receipt["body"][field] is False
        for field in PRODUCT._FALSE_AUTHORITY_FIELDS)

    changed = copy.deepcopy(merged)
    changed["body"]["source_release_packages"][0]["artifact_schema"] = (
        "unknown-release-package@v1")
    changed["record_id"] = PRODUCT._content_id(
        PRODUCT.RECORD_PREFIX, PRODUCT.RECORD_TAG, changed["body"])
    rejects(
        lambda: PRODUCT.validate_record(changed),
        "an unlisted source-package profile")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-lane-neutral-current-view-negative-") as root:
        product = os.path.join(root, "product")
        rejects(
            lambda: PRODUCT.apply_lane_neutral_release_package_projection(
                product, object(), expected_head_revision_id=None),
            "a caller-created projection substitute")
        assert not os.path.lexists(product)


def _real_contract():
    archive = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_RELEASE_PACKAGE_ARCHIVE")
    manifest_id = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_RELEASE_PACKAGE_MANIFEST_ID")
    if archive is None and manifest_id is None:
        return "UNRUN"
    if not archive or not manifest_id:
        raise AssertionError(
            "real package archive and manifest must be supplied together")
    progress("compile-profile-registry", "STARTED")
    registry = PACKAGE.compile_release_package_profile_registry_candidate()
    progress("compile-profile-registry", "RETURNED")
    progress("load-closed-package", "STARTED")
    closure = ARCHIVE.DurableClosureArchiveSession(registry).load(
        archive, manifest_id)
    progress("load-closed-package", "RETURNED")
    progress("open-resolved-package", "STARTED")
    resolved = PACKAGE.open_resolved_release_package(closure)
    progress("open-resolved-package", "RETURNED")
    progress("project-package", "STARTED")
    projection = PROJECTION.project_release_package(resolved)
    progress("project-package", "RETURNED")
    assert projection.source_release_package_document == resolved.document
    assert all(getattr(projection, field) is False for field in (
        "scientific_authority", "current_view_authority",
        "writer_authority", "product_authority"))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-lane-neutral-current-view-real-") as root:
        product = os.path.join(root, "product")
        progress("commit-current-view", "STARTED")
        first = PRODUCT.apply_lane_neutral_release_package_projection(
            product, projection, expected_head_revision_id=None)
        progress("commit-current-view", "RETURNED")
        assert first["body"]["outcome"] == "COMMITTED"
        progress("reopen-committed-view", "STARTED")
        current = PRODUCT.open_current_view(
            product,
            expected_head_revision_id=first["body"]["active_head"][
                "artifact_id"])
        progress("reopen-committed-view", "RETURNED")
        body = current.snapshot["body"]
        expected_memberships = len({
            member["membership_claim"]["artifact_id"]
            for category in projection.category_classes
            for member in category["qualified_presentations"]})
        expected_physical = len({
            physical["artifact_id"]
            for category in projection.category_classes
            for member in category["qualified_presentations"]
            for physical in member["physical_presentations"]})
        assert (
            body["record_count"], body["fusion_category_count"],
            body["braided_category_count"], body["membership_count"]
        ) == (9, 4, 5, expected_memberships)
        assert body["physical_presentation_count"] == expected_physical
        assert body["assurance_occurrence_count"] == 12
        assert body["source_lanes"] == [
            "category_coordinates", "symmetry_coordinates"]
        progress("recover-commit-response", "STARTED")
        recovered = PRODUCT.apply_lane_neutral_release_package_projection(
            product, projection, expected_head_revision_id=None)
        progress("recover-commit-response", "RETURNED")
        assert recovered["body"]["outcome"] == "RECOVERED_COMMIT"
        progress("idempotent-reapply", "STARTED")
        idempotent = PRODUCT.apply_lane_neutral_release_package_projection(
            product, projection,
            expected_head_revision_id=current.head_revision_id)
        progress("idempotent-reapply", "RETURNED")
        assert idempotent["body"]["outcome"] == "IDEMPOTENT"
        progress("reopen-idempotent-view", "STARTED")
        reopened = PRODUCT.open_current_view(product)
        progress("reopen-idempotent-view", "RETURNED")
        assert reopened.snapshot == current.snapshot
    return "PASS"


def main():
    _cheap_contract()
    real = _real_contract()
    print(
        "solver_verifier_causal_product_lane_neutral_current_view_test="
        "PASS package_profiles=2 shared_transaction=true durable_dispatch=true "
        "real=%s authority=false" % real)


if __name__ == "__main__":
    main()
