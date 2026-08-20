#!/usr/bin/env python3
"""Focused adversarial controls for package-bound product routing."""

import copy
import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_product_application_router as ROUTER
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_causal_product_current_view_test as PRODUCT_TEST
import solver_verifier_contract as CONTRACT


def reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("product application router accepted " + label)


def routing_binding(domain, *, source_lane="category_coordinates", root="a"):
    package = PRODUCT.RELEASE_PACKAGE
    descriptor_body = {
        "activation": "scientific-milestone-candidate",
        "authority": (
            "package_declared_profile_routing_only_no_scientific_"
            "or_writer_authority"),
        "release_package_schema": package.SCHEMA,
        "source_lane": source_lane,
        "contained_membership_bridge_domain": sorted(
            copy.deepcopy(domain), key=package._bridge_key),
        "domain_derivation_rule": (
            "qualification-category-classes-exact-projection@v1"),
        "category_validity_authority": False,
        "category_identity_authority": False,
        "released_writer_authority": False,
        "product_authority": False,
    }
    descriptor = package.validate_routing_descriptor({
        "schema": package.ROUTING_DESCRIPTOR_SCHEMA,
        "descriptor_id": package._descriptor_id(descriptor_body),
        "body": descriptor_body,
    })
    content_root = root * 64
    package_id = package._package_id_from_binding(descriptor, content_root)
    return package.validate_routing_binding({
        "schema": package.ROUTING_BINDING_SCHEMA,
        "release_package_schema": package.SCHEMA,
        "release_package_id": package_id,
        "package_content_root_sha256": content_root,
        "routing_descriptor": descriptor,
    })


def fake_receipt(request):
    (identity, _distinct_identity, logical, membership,
     _distinct_membership) = PRODUCT_TEST.exact_membership_inputs()
    physical = PRODUCT_TEST.reference(
        "router-physical", "complete-exact-nf-presentation@v1")
    record = PRODUCT._build_record("F", identity, [PRODUCT_TEST.member(
        membership, logical, physical, assurance_name="router-assurance",
        package_name="router-package", origin_name="router-origin")])
    raw = CI.canonical_bytes({
        "package": request["body"]["release_package_id"]})
    reference = CONTRACT.artifact_reference(
        request["body"]["release_package_id"],
        PRODUCT.RELEASE_PACKAGE.SCHEMA, raw)
    current = PRODUCT.ResolvedCausalProductCurrentView(
        PRODUCT._empty_snapshot(), None, {})
    snapshot = PRODUCT._build_snapshot(
        current, {record["body"]["record_key"]: record}, [reference])
    head = PRODUCT._build_head(snapshot, None)
    return PRODUCT._receipt(
        outcome="COMMITTED", package_reference=reference,
        expected_head_revision_id=request["body"][
            "expected_head_revision_id"],
        head=head, snapshot=snapshot, objects_published=1,
        objects_idempotent=0, head_root_publication="PUBLISHED",
        active_head_replacement="REPLACED")


def main():
    scalar_domain = [
        {
            "category_level": "F",
            "categorical_profile": "fusion-category@v1",
            "mathematical_ruleset": "equivalence@v1",
        },
        {
            "category_level": "R",
            "categorical_profile": "braided-fusion-category@v1",
            "mathematical_ruleset": (
                "equivalence@v1-joint-fr-gauge@2"),
        },
    ]
    scalar_binding = routing_binding(scalar_domain)
    scalar = ROUTER.build_request(
        scalar_binding["release_package_id"],
        expected_head_revision_id=None)
    assert ROUTER._supported(scalar_binding) is True
    assert isinstance(ROUTER._SUPPORTED_BRIDGE_KEYS, frozenset)

    original_load = PRODUCT.RELEASE_PACKAGE.load_routing_binding
    original_apply = PRODUCT.apply_release_package
    loads = []
    calls = []
    observer = object()

    def accepted_load(archive_directory, package_id):
        loads.append((archive_directory, package_id))
        return scalar_binding

    def accepted_apply(
            product_directory, archive_directory, selected_package_id,
            *, expected_head_revision_id, _publication_observer=None):
        calls.append((
            product_directory, archive_directory, selected_package_id,
            expected_head_revision_id, _publication_observer))
        return fake_receipt(scalar)

    PRODUCT.RELEASE_PACKAGE.load_routing_binding = accepted_load
    PRODUCT.apply_release_package = accepted_apply
    try:
        routed = ROUTER.execute(
            scalar, "/focused/product", "/focused/archive",
            _publication_observer=observer)
    finally:
        PRODUCT.RELEASE_PACKAGE.load_routing_binding = original_load
        PRODUCT.apply_release_package = original_apply
    assert loads == [(
        "/focused/archive", scalar_binding["release_package_id"])]
    assert calls == [(
        "/focused/product", "/focused/archive",
        scalar_binding["release_package_id"], None, observer)]
    assert routed["body"]["outcome"] == "ROUTED_SUPPORTED_PROFILE"
    assert routed["body"]["writer_receipt_present"] is True
    assert all(
        routed["body"][field] is False
        for field in ROUTER._FALSE_AUTHORITY_FIELDS)

    matrix_binding = routing_binding([{
        "category_level": "F",
        "categorical_profile": "fusion-category-multiplicity@v2",
        "mathematical_ruleset": "equivalence@v2",
    }], root="b")
    unsupported = ROUTER.build_request(
        matrix_binding["release_package_id"],
        expected_head_revision_id=None)
    assert ROUTER._supported(matrix_binding) is False

    with tempfile.TemporaryDirectory(
            prefix="autotqft-product-router-") as temporary:
        product = os.path.join(temporary, "candidate-product")
        archive = os.path.join(temporary, "routing-archive")

        def matrix_load(archive_directory, package_id):
            assert archive_directory == archive
            assert package_id == matrix_binding["release_package_id"]
            return matrix_binding

        def forbidden_apply(*_args, **_kwargs):
            raise AssertionError("unsupported routing invoked the writer")

        PRODUCT.RELEASE_PACKAGE.load_routing_binding = matrix_load
        PRODUCT.apply_release_package = forbidden_apply
        try:
            indeterminate = ROUTER.execute(unsupported, product, archive)
        finally:
            PRODUCT.RELEASE_PACKAGE.load_routing_binding = original_load
            PRODUCT.apply_release_package = original_apply
        assert not os.path.lexists(product)
    assert indeterminate["body"]["outcome"] == "INDETERMINATE"
    assert indeterminate["body"]["reason"] == (
        "UNSUPPORTED_PROFILE_BRIDGE")
    assert indeterminate["body"]["writer_receipt_present"] is False
    assert indeterminate["body"]["write_receipt"] is None

    # A complete-N or other future logical profile is well-formed but outside
    # this writer's current capability; it is nonterminal, not malformed.
    future_binding = routing_binding([{
        "category_level": "N",
        "categorical_profile": "based-ring@v2",
        "mathematical_ruleset": "equivalence@v2",
    }], root="c")
    assert ROUTER._supported(future_binding) is False

    # Paths, controls, and private strings cannot enter the package-declared
    # logical domain or the request identity.
    changed_descriptor = copy.deepcopy(
        future_binding["routing_descriptor"])
    changed_descriptor["body"]["contained_membership_bridge_domain"][0][
        "categorical_profile"] = "/tmp/private-profile"
    changed_descriptor["descriptor_id"] = (
        PRODUCT.RELEASE_PACKAGE._descriptor_id(
            changed_descriptor["body"]))
    reject(
        lambda: PRODUCT.RELEASE_PACKAGE.validate_routing_descriptor(
            changed_descriptor),
        "a machine-local profile token")
    changed = copy.deepcopy(scalar)
    changed["body"]["source_lane"] = "/tmp/private-lane"
    changed["request_id"] = ROUTER._content_id(
        ROUTER.REQUEST_PREFIX, ROUTER.REQUEST_TAG, changed["body"])
    reject(lambda: ROUTER.validate_request(changed), "an extra path field")

    changed = copy.deepcopy(indeterminate)
    changed["body"]["writer_receipt_present"] = True
    changed["result_id"] = ROUTER._content_id(
        ROUTER.RESULT_PREFIX, ROUTER.RESULT_TAG, changed["body"])
    reject(lambda: ROUTER.validate_result(changed), "unsupported receipt")

    changed = copy.deepcopy(indeterminate)
    changed["body"]["category_identity_authority"] = True
    changed["result_id"] = ROUTER._content_id(
        ROUTER.RESULT_PREFIX, ROUTER.RESULT_TAG, changed["body"])
    reject(lambda: ROUTER.validate_result(changed), "identity authority")

    changed = copy.deepcopy(indeterminate)
    changed["body"]["routing_binding"] = scalar_binding
    changed["result_id"] = ROUTER._content_id(
        ROUTER.RESULT_PREFIX, ROUTER.RESULT_TAG, changed["body"])
    reject(lambda: ROUTER.validate_result(changed), "another package binding")

    def missing_root(*_args, **_kwargs):
        raise PRODUCT.RELEASE_PACKAGE.CausalFamilyReleasePackageRejected(
            "missing root")

    PRODUCT.RELEASE_PACKAGE.load_routing_binding = missing_root
    try:
        reject(
            lambda: ROUTER.execute(
                unsupported, "/absent-product", "/absent-archive"),
            "a missing package as unsupported content")
    finally:
        PRODUCT.RELEASE_PACKAGE.load_routing_binding = original_load

    print(
        "solver_verifier_causal_product_application_router_test: package-"
        "bound capability routing, exact forwarding, and unsupported-profile "
        "INDETERMINATE no-write semantics pass")


if __name__ == "__main__":
    main()
