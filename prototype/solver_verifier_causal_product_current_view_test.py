#!/usr/bin/env python3
"""Cheap structural controls for the causal current-view/writer candidate."""

import copy
import hashlib
import os
import tempfile

import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_candidate_test as RELEASE_TEST
import solver_verifier_contract as CONTRACT
import solver_verifier_causal_product_current_view as PRODUCT


def reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("causal product current view accepted " + label)


def reference(name, schema):
    raw = CI.canonical_bytes({"name": name, "schema": schema})
    return CONTRACT.artifact_reference(
        "causal-product-test-sha256-" + hashlib.sha256(
            CI.canonical_bytes([schema, name])).hexdigest(),
        schema, raw)


def member(
        membership_claim, logical_presentation, physical_presentation,
        *, assurance_name, package_name, origin_name,
        lane="category_coordinates", modes=None):
    return {
        "membership_claim": copy.deepcopy(membership_claim),
        "logical_presentation": copy.deepcopy(logical_presentation),
        "physical_presentations": [copy.deepcopy(physical_presentation)],
        "assurance_occurrences": [{
            "assurance_claim": reference(
                assurance_name, PRODUCT.QUALIFICATION.ASSURANCE_SCHEMA),
            "physical_presentation": copy.deepcopy(
                physical_presentation),
            "origin_artifacts": [reference(
                origin_name,
                "scientific-proposal-origin@v1-candidate")],
            "source_release_package": reference(
                package_name, PRODUCT.RELEASE_PACKAGE.SCHEMA),
            "source_lane": lane,
            "source_modes": (
                ["source_blind_production"] if modes is None else modes),
        }],
    }


def exact_membership_inputs():
    n = RELEASE_TEST._n_logical("g0")
    f = RELEASE_TEST._f_logical(n)
    spec = RELEASE.canonical_spec_v3_from_logical(f, level="F")
    spine = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[]")
    distinct_spine = K2.mint_spine_identity(
        "F", ["g0"], "g0", [["g0", "g0", "g0", 1]],
        canonical_f_orbit_signature="[1]")
    identity = RELEASE.remint_mathematical_identity(spine, f, spec)
    distinct_identity = RELEASE.remint_mathematical_identity(
        distinct_spine, f, spec)
    logical = RELEASE_TEST._logical_reference(
        f, RELEASE_TEST.F.LOGICAL_SCHEMA)[0]
    membership = RELEASE.build_membership_candidate(identity, logical)
    distinct_membership = RELEASE.build_membership_candidate(
        distinct_identity, logical)
    return (
        identity, distinct_identity, logical,
        RELEASE.membership_reference(membership),
        RELEASE.membership_reference(distinct_membership))


def main():
    empty = PRODUCT._empty_snapshot()
    assert empty["body"]["generation"] == 0
    assert empty["body"]["records"] == []
    assert empty["body"]["applied_release_packages"] == []
    assert empty["body"]["genesis_empty_state"] is True
    assert empty["body"][
        "external_source_influence_closure_established"] is False
    assert all(
        empty["body"][field] is False
        for field in PRODUCT._FALSE_AUTHORITY_FIELDS)

    changed_authority = copy.deepcopy(empty)
    changed_authority["body"]["product_authority"] = True
    changed_authority["snapshot_id"] = PRODUCT._content_id(
        PRODUCT.SNAPSHOT_PREFIX, PRODUCT.SNAPSHOT_TAG,
        changed_authority["body"])
    reject(
        lambda: PRODUCT.validate_snapshot(changed_authority),
        "product authority in an empty snapshot")

    hidden_generation = copy.deepcopy(empty)
    hidden_generation["body"]["generation"] = 1
    hidden_generation["body"]["genesis_empty_state"] = False
    hidden_generation["snapshot_id"] = PRODUCT._content_id(
        PRODUCT.SNAPSHOT_PREFIX, PRODUCT.SNAPSHOT_TAG,
        hidden_generation["body"])
    reject(
        lambda: PRODUCT.validate_snapshot(hidden_generation),
        "a nonempty generation with no records or packages")

    (identity, distinct_identity, logical, membership_ref,
     distinct_membership_ref) = exact_membership_inputs()
    physical_a = reference(
        "physical-a", "complete-exact-nf-presentation@v1")
    physical_b = reference(
        "physical-b", "complete-exact-nf-presentation@v1")
    first_member = member(
        membership_ref, logical, physical_a, assurance_name="assurance-a",
        package_name="package-a", origin_name="origin-a")
    second_occurrence = member(
        membership_ref, logical, physical_b, assurance_name="assurance-b",
        package_name="package-b", origin_name="origin-b",
        lane="symmetry_coordinates",
        modes=["source_blind_discovery"])
    first_record = PRODUCT._build_record("F", identity, [first_member])
    extended = PRODUCT._merge_records(
        first_record,
        PRODUCT._build_record("F", identity, [second_occurrence]))
    assert extended["body"]["membership_count"] == 1
    assert extended["body"]["physical_presentation_count"] == 2
    assert extended["body"]["logical_presentation_count"] == 1
    assert extended["body"]["assurance_occurrence_count"] == 2
    assert extended["body"]["assurance_artifact_count"] == 2
    assert extended["body"]["origin_occurrence_count"] == 2
    assert extended["body"]["origin_artifact_count"] == 2
    assert extended["body"]["source_lanes"] == [
        "category_coordinates", "symmetry_coordinates"]
    retained = extended["body"]["memberships"][0]
    assert len(retained["physical_presentations"]) == 2
    assert len(retained["assurance_occurrences"]) == 2
    assert PRODUCT._validate_snapshot_wide_ownership({
        extended["body"]["record_key"]: extended}) == {
            "membership_count": 1,
            "logical_presentation_count": 1,
            "physical_presentation_count": 2,
        }

    unequal_physical_reference = copy.deepcopy(extended)
    unequal_physical_reference["body"]["memberships"][0][
        "assurance_occurrences"][0]["physical_presentation"][
            "sha256"] = "0" * 64
    unequal_physical_reference["record_id"] = PRODUCT._content_id(
        PRODUCT.RECORD_PREFIX, PRODUCT.RECORD_TAG,
        unequal_physical_reference["body"])
    reject(
        lambda: PRODUCT.validate_record(unequal_physical_reference),
        "unequal physical-presentation references at one address")

    unequal_package_reference = copy.deepcopy(extended)
    unequal_package_reference["body"]["memberships"][0][
        "assurance_occurrences"][0]["source_release_package"][
            "sha256"] = "0" * 64
    unequal_package_reference["record_id"] = PRODUCT._content_id(
        PRODUCT.RECORD_PREFIX, PRODUCT.RECORD_TAG,
        unequal_package_reference["body"])
    reject(
        lambda: PRODUCT.validate_record(unequal_package_reference),
        "unequal source-package references at one address")

    conflicting_membership_record = PRODUCT._build_record(
        "F", distinct_identity, [first_member])
    reject(
        lambda: PRODUCT._validate_snapshot_wide_ownership({
            first_record["body"]["record_key"]: first_record,
            conflicting_membership_record["body"]["record_key"]:
                conflicting_membership_record,
        }),
        "one membership assigned to distinct category identities")

    logical_conflict_member = member(
        distinct_membership_ref, logical, physical_b,
        assurance_name="assurance-c", package_name="package-c",
        origin_name="origin-c")
    logical_conflict_record = PRODUCT._build_record(
        "F", distinct_identity, [logical_conflict_member])
    reject(
        lambda: PRODUCT._validate_snapshot_wide_ownership({
            first_record["body"]["record_key"]: first_record,
            logical_conflict_record["body"]["record_key"]:
                logical_conflict_record,
        }),
        "one logical presentation assigned to distinct memberships")

    other_n = RELEASE_TEST._n_logical("one")
    other_f = RELEASE_TEST._f_logical(other_n)
    other_logical = RELEASE_TEST._logical_reference(
        other_f, RELEASE_TEST.F.LOGICAL_SCHEMA)[0]
    other_membership = RELEASE.membership_reference(
        RELEASE.build_membership_candidate(
            distinct_identity, other_logical))
    physical_conflict_record = PRODUCT._build_record(
        "F", distinct_identity, [member(
            other_membership, other_logical, physical_a,
            assurance_name="assurance-d", package_name="package-d",
            origin_name="origin-d")])
    reject(
        lambda: PRODUCT._validate_snapshot_wide_ownership({
            first_record["body"]["record_key"]: first_record,
            physical_conflict_record["body"]["record_key"]:
                physical_conflict_record,
        }),
        "one physical presentation assigned to distinct memberships")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-product-structural-") as temporary:
        absent = os.path.join(temporary, "absent-product")
        current = PRODUCT.open_current_view(
            absent, expected_head_revision_id=None)
        assert current.head is None
        assert current.records == {}
        assert current.snapshot == empty

        invalid_input_product = os.path.join(
            temporary, "invalid-input-product")
        absent_release_archive = os.path.join(
            temporary, "absent-release-archive")
        absent_release_id = (
            PRODUCT.RELEASE_PACKAGE.PACKAGE_PREFIX + "0" * 64)
        reject(
            lambda: PRODUCT.apply_release_package(
                invalid_input_product, absent_release_archive,
                absent_release_id, expected_head_revision_id=None),
            "an unavailable release package")
        assert not os.path.lexists(invalid_input_product)
        assert not os.path.lexists(absent_release_archive)

        malformed = os.path.join(temporary, "malformed-product")
        os.mkdir(malformed)
        os.mkdir(os.path.join(malformed, PRODUCT._OBJECT_DIRECTORY))
        reject(
            lambda: PRODUCT.open_current_view(
                malformed, expected_head_revision_id=None),
            "a partial physical product layout")

        staged = os.path.join(temporary, "staged-product")
        (_product, _objects, _roots, _active, locks) = PRODUCT._layout(
            staged, create=True)
        with open(os.path.join(
                locks, ".causal-product-head-stage-orphan"), "wb") as handle:
            handle.write(b"interrupted-selector-stage")
        staged_view = PRODUCT.open_current_view(
            staged, expected_head_revision_id=None)
        assert staged_view.head is None
        assert staged_view.snapshot == empty

    print(
        "solver_verifier_causal_product_current_view_test: empty-state, "
        "authority, global ownership, occurrence retention, membership-key "
        "merge, lineage, invalid-input fail-before-write, and "
        "interruption-safe physical-layout controls pass")


if __name__ == "__main__":
    main()
