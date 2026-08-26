#!/usr/bin/env python3
"""Focused controls for the lane-neutral product application route."""

import copy
import os
import sys
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_product_application_router as ROUTER
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_causal_product_current_view_test as PRODUCT_TEST
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("lane-neutral product router accepted " + label)


def progress(phase, state):
    print(
        "LANE_NEUTRAL_APPLICATION_ROUTER_TEST phase=%s state=%s "
        "authority=false" % (phase, state),
        file=sys.stderr, flush=True)


def _domain():
    return [
        {
            "category_level": "F",
            "categorical_profile": "fusion-category@v1",
            "mathematical_ruleset": "equivalence@v1",
        },
        {
            "category_level": "R",
            "categorical_profile": "braided-fusion-category@v1",
            "mathematical_ruleset": "equivalence@v1-joint-fr-gauge@2",
        },
    ]


def _binding_fixture():
    package_id = PACKAGE.PACKAGE_PREFIX + "a" * 64
    raw = CI.canonical_bytes({"package_id": package_id})
    reference = CONTRACT.artifact_reference(
        package_id, PACKAGE.SCHEMA, raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": ROUTER.AUTHORITY,
        "release_package": reference,
        "source_lanes": ["category_coordinates", "symmetry_coordinates"],
        "contained_membership_bridge_domain": _domain(),
        "domain_derivation_rule":
            "package-category-classes-exact-projection@v1",
        "package_document_exactly_validated": True,
        "full_package_replay_deferred_until_supported": True,
        "category_algebra_invoked_by_router": False,
        **{field: False for field in ROUTER._FALSE_AUTHORITY_FIELDS},
    }
    binding = ROUTER.validate_lane_neutral_binding({
        "schema": ROUTER.LANE_NEUTRAL_BINDING_SCHEMA,
        "binding_id": ROUTER._content_id(
            ROUTER.LANE_NEUTRAL_BINDING_PREFIX,
            ROUTER.LANE_NEUTRAL_BINDING_TAG, body),
        "body": body,
    })
    return binding, reference


def _receipt(request, package_reference):
    identity, _distinct, logical, membership, _other = (
        PRODUCT_TEST.exact_membership_inputs())
    physical = PRODUCT_TEST.reference(
        "lane-neutral-router-physical",
        "complete-exact-nf-presentation@v1")
    member = PRODUCT_TEST.member(
        membership, logical, physical,
        assurance_name="lane-neutral-router-assurance-placeholder",
        package_name="lane-neutral-router-package-placeholder",
        origin_name="lane-neutral-router-origin")
    occurrence = member["assurance_occurrences"][0]
    occurrence["assurance_claim"] = PRODUCT_TEST.reference(
        "lane-neutral-router-assurance", PACKAGE.ASSURANCE_SCHEMA)
    occurrence["source_release_package"] = copy.deepcopy(package_reference)
    record = PRODUCT._build_record("F", identity, [member])
    current = PRODUCT.ResolvedCausalProductCurrentView(
        PRODUCT._empty_snapshot(), None, {})
    snapshot = PRODUCT._build_snapshot(
        current, {record["body"]["record_key"]: record},
        [package_reference])
    head = PRODUCT._build_head(snapshot, None)
    return PRODUCT._receipt(
        outcome="COMMITTED", package_reference=package_reference,
        expected_head_revision_id=request["body"][
            "expected_head_revision_id"],
        head=head, snapshot=snapshot, objects_published=1,
        objects_idempotent=0, head_root_publication="PUBLISHED",
        active_head_replacement="REPLACED")


def _cheap_contract():
    binding, package_reference = _binding_fixture()
    request = ROUTER.build_request(
        package_reference["artifact_id"], expected_head_revision_id=None)
    assert ROUTER._validate_binding(
        binding, package_reference["artifact_id"]) == binding
    assert ROUTER._supported(binding) is True
    receipt = _receipt(request, package_reference)
    result = ROUTER._build_result(
        request, binding, outcome="ROUTED_SUPPORTED_PROFILE",
        reason=None, receipt=receipt)
    assert result["body"]["writer_receipt_present"] is True
    assert result["body"]["write_receipt"] == receipt
    assert all(
        result["body"][field] is False
        for field in ROUTER._FALSE_AUTHORITY_FIELDS)

    changed = copy.deepcopy(binding)
    changed["body"]["source_lanes"].reverse()
    changed["binding_id"] = ROUTER._content_id(
        ROUTER.LANE_NEUTRAL_BINDING_PREFIX,
        ROUTER.LANE_NEUTRAL_BINDING_TAG, changed["body"])
    rejects(
        lambda: ROUTER.validate_lane_neutral_binding(changed),
        "noncanonical source lanes")

    changed = copy.deepcopy(binding)
    changed["body"]["contained_membership_bridge_domain"][0][
        "categorical_profile"] = "unsupported-profile@v1"
    changed["binding_id"] = ROUTER._content_id(
        ROUTER.LANE_NEUTRAL_BINDING_PREFIX,
        ROUTER.LANE_NEUTRAL_BINDING_TAG, changed["body"])
    changed = ROUTER.validate_lane_neutral_binding(changed)
    assert ROUTER._supported(changed) is False
    indeterminate = ROUTER._build_result(
        request, changed, outcome="INDETERMINATE",
        reason="UNSUPPORTED_PROFILE_BRIDGE", receipt=None)
    assert indeterminate["body"]["writer_receipt_present"] is False

    original_root_load = ROUTER.load_lane_neutral_routing_binding
    original_closure_load = ARCHIVE.DurableClosureArchiveSession.load
    full_replay_entered = []

    def selected_root(_archive, selected_package_id):
        assert selected_package_id == package_reference["artifact_id"]
        return changed

    def forbidden_full_replay(*_arguments, **_keywords):
        full_replay_entered.append(True)
        raise AssertionError("unsupported route entered full replay")

    ROUTER.load_lane_neutral_routing_binding = selected_root
    ARCHIVE.DurableClosureArchiveSession.load = forbidden_full_replay
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-lane-neutral-router-unsupported-") as root:
            product = os.path.join(root, "product")
            routed_indeterminate = ROUTER.execute_lane_neutral_archive(
                request, product, os.path.join(root, "archive"),
                "unused-manifest-id")
            assert not os.path.lexists(product)
    finally:
        ROUTER.load_lane_neutral_routing_binding = original_root_load
        ARCHIVE.DurableClosureArchiveSession.load = original_closure_load
    assert full_replay_entered == []
    assert routed_indeterminate["body"]["outcome"] == "INDETERMINATE"

    ROUTER.load_lane_neutral_routing_binding = (
        lambda _archive, _package_id: binding)

    def failed_full_replay(*_arguments, **_keywords):
        raise ValueError("focused missing complete closure")

    ARCHIVE.DurableClosureArchiveSession.load = failed_full_replay
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-lane-neutral-router-replay-failure-") as root:
            product = os.path.join(root, "product")
            rejects(
                lambda: ROUTER.execute_lane_neutral_archive(
                    request, product, os.path.join(root, "archive"),
                    "missing-manifest"),
                "a supported root without its complete closure")
            assert not os.path.lexists(product)
    finally:
        ROUTER.load_lane_neutral_routing_binding = original_root_load
        ARCHIVE.DurableClosureArchiveSession.load = original_closure_load

    changed_receipt = copy.deepcopy(receipt)
    changed_receipt["body"]["release_package"] = PRODUCT_TEST.reference(
        "another-lane-neutral-package", PACKAGE.SCHEMA)
    changed_receipt["receipt_id"] = PRODUCT._content_id(
        PRODUCT.RECEIPT_PREFIX, PRODUCT.RECEIPT_TAG,
        changed_receipt["body"])
    PRODUCT.validate_receipt(changed_receipt)
    rejects(
        lambda: ROUTER._build_result(
            request, binding, outcome="ROUTED_SUPPORTED_PROFILE",
            reason=None, receipt=changed_receipt),
        "a receipt for another lane-neutral package")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-lane-neutral-router-negative-") as root:
        product = os.path.join(root, "product")
        rejects(
            lambda: ROUTER.execute(
                request, product, os.path.join(root, "archive")),
            "the legacy archive route for a lane-neutral request")
        rejects(
            lambda: ROUTER.execute_lane_neutral_archive(
                request, product, os.path.join(root, "absent-archive"),
                "closed-artifact-closure-manifest-sha256-" + "0" * 64),
            "an absent lane-neutral package root")
        assert not os.path.lexists(product)


def _real_contract():
    archive = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_RELEASE_PACKAGE_ARCHIVE")
    manifest_id = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_RELEASE_PACKAGE_MANIFEST_ID")
    package_id = os.environ.get(
        "AUTOTQFT_LANE_NEUTRAL_RELEASE_PACKAGE_ID")
    if archive is None and manifest_id is None and package_id is None:
        return "UNRUN"
    if not archive or not manifest_id or not package_id:
        raise AssertionError(
            "real package archive, manifest, and package id must be supplied "
            "together")
    progress("load-routing-document", "STARTED")
    binding = ROUTER.load_lane_neutral_routing_binding(archive, package_id)
    progress("load-routing-document", "RETURNED")
    request = ROUTER.build_request(
        package_id, expected_head_revision_id=None)
    assert ROUTER._supported(binding) is True
    with tempfile.TemporaryDirectory(
            prefix="autotqft-lane-neutral-router-real-") as root:
        product = os.path.join(root, "product")
        progress("route-replay-write", "STARTED")
        result = ROUTER.execute_lane_neutral_archive(
            request, product, archive, manifest_id)
        progress("route-replay-write", "RETURNED")
        assert result["body"]["outcome"] == "ROUTED_SUPPORTED_PROFILE"
        progress("public-reopen", "STARTED")
        current = PRODUCT.open_current_view(product)
        progress("public-reopen", "RETURNED")
        assert (
            current.snapshot["body"]["record_count"],
            current.snapshot["body"]["membership_count"],
            current.snapshot["body"]["physical_presentation_count"],
            current.snapshot["body"]["assurance_occurrence_count"]
        ) == (9, 11, 11, 12)
        assert result["body"]["write_receipt"]["body"][
            "current_snapshot"] == PRODUCT.snapshot_reference(
                current.snapshot)
    return "PASS"


def main():
    _cheap_contract()
    real = _real_contract()
    print(
        "solver_verifier_causal_product_lane_neutral_application_router_"
        "test=PASS root_routing=true full_replay_before_write=true "
        "real=%s authority=false" % real)


if __name__ == "__main__":
    main()
