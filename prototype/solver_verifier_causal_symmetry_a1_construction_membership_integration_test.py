#!/usr/bin/env python3
"""Real Julia integration control for causal A1 construction membership.

This is an explicit scientific-milestone control, not an ordinary development
push test.  It performs the complete levels 1--4 constructor and independent
formula/general-verifier replay with the pinned exact runtime.  No replay
double or caller-selected scientific callback is used.
"""

import os
import tempfile
import time

import canonical_identity as CI
import exact_runtime_attestation as RUNTIME
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_construction_membership as MEMBERSHIP
import solver_verifier_causal_symmetry_a1_package as PACKAGE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
LEVELS = (1, 2, 3, 4)
EXPECTED_F_COUNTS = (1, 14, 71, 238)
EXPECTED_R_COUNTS = (1, 5, 13, 26)


def _document(execution, reference):
    raw = execution.artifact_bytes(reference["artifact_id"])
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def main():
    started = time.monotonic()
    poison = {
        "AUTOTQFT_EXTERNAL_DB_ROOT":
            "/poison/a1-integration/external-root-not-readable",
        "ANYONWIKI_DIR": "/poison/a1-integration/anyonwiki-not-readable",
        "GANNONHOEHN_DIR": "/poison/a1-integration/ghy-not-readable",
        "KAC_ARCHIVE": "/poison/a1-integration/kac-archive-not-readable",
        "KAC_BIN": "/poison/a1-integration/kac-bin-not-executable",
        "KAC_SOURCE_CAPTURE":
            "/poison/a1-integration/kac-source-not-readable",
        "KAC_VALIDATION_DERIVED":
            "/poison/a1-integration/kac-derived-not-readable",
        "KB_DIR": "/poison/a1-integration/prior-product-not-readable",
    }
    environment = dict(os.environ)
    environment.update(poison)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-a1-construction-membership-") as temporary:
        attempts = [
            ATTEMPT.supervise_a1_member(
                level, base_directory=temporary,
                attempt_nonce="real-a1-membership-level-%d" % level,
                invocation_ordinal=level, environment=environment)
            for level in LEVELS]
        construction_seconds = time.monotonic() - started

        package, assignments = PACKAGE.build_levels_1_4_package(
            attempts, family_release_directory=FAMILY_RELEASE,
            crosspath_release_directory=CROSSPATH_RELEASE)
        publication = PACKAGE.publish_package(
            package, assignments, temporary)
        assert publication["physical_package_replayed"] is True
        resolved = PACKAGE.load_package(temporary, package["package_id"])
        package_seconds = time.monotonic() - started

        execution = MEMBERSHIP.execute_construction_membership(
            resolved, environment=environment)
        total_seconds = time.monotonic() - started
        replay_seconds = total_seconds - package_seconds
        result = execution.result
        body = result["body"]

        assert body["levels"] == list(LEVELS)
        assert body["member_count"] == len(LEVELS)
        assert body["source_lane"] == "symmetry_coordinates"
        assert body["construction_ruleset"] == MEMBERSHIP.A1.RULESET
        assert body["construction_presentation_membership_established"] is True
        assert body["independent_formula_reconstruction_passed"] is True
        assert body["pentagon_and_both_hexagons_replayed"] is True
        assert body["general_verifier_replay_passed"] is True
        assert all(body[field] is False for field in MEMBERSHIP._FALSE_FIELDS)

        memberships = [
            row["construction_membership"] for row in body["members"]]
        assert len(memberships) == 4
        assert len({row["artifact_id"] for row in memberships}) == 4
        for index, row in enumerate(body["members"]):
            level = LEVELS[index]
            assert row["level"] == level
            replay = _document(execution, row["fresh_construction_replay"])
            assert replay == {
                "schema": MEMBERSHIP.A1.INDEPENDENT_SCHEMA,
                "construction_ruleset": MEMBERSHIP.A1.RULESET,
                "admission_grade": MEMBERSHIP.A1.ADMISSION_GRADE,
                "replayed_levels": [level],
                "F_key_counts": [EXPECTED_F_COUNTS[index]],
                "R_key_counts": [EXPECTED_R_COUNTS[index]],
                "modular_classes": ["MTC_pseudounitary"],
                "formula_reconstruction_passed": True,
                "pentagon_passed": True,
                "both_hexagons_passed": True,
                "fresh_general_verifier_replay_passed": True,
            }
            membership = MEMBERSHIP.validate_membership(
                _document(execution, row["construction_membership"]))
            membership_body = membership["body"]
            assert membership_body["level"] == level
            assert membership_body["physical_presentation"] == row[
                "physical_presentation"]
            assert membership_body["construction_replay_identity"] == row[
                "construction_replay_identity"]
            assert membership_body["proposal_origins"]
            assert all(
                membership_body[field] is False
                for field in (
                    "independent_c6_assurance_established",
                    "primary_sp2_identity_established",
                    "independent_c7_assurance_established",
                    "category_identity_authority",
                    "construction_to_category_identity_membership_established",
                    "admission_authority",
                    "release_qualification_established",
                    "release_authority",
                    "current_view_authority",
                    "writer_authority",
                    "product_authority",
                    "scientific_authority",
                ))

        runtime = _document(execution, body["runtime_contract"])
        RUNTIME.validate_recorded(runtime, repo=REPO)
        implementation = _document(execution, body["implementation"])
        implementation_body = implementation["body"]
        assert implementation_body[
            "independent_formula_implementation"] is True
        assert implementation_body[
            "general_verify_jl_shared_with_primary"] is True
        assert implementation_body["independent_c6_claimed"] is False
        assert implementation_body[
            "primary_a1_wzw_jl_component_included"] is False
        component_names = {
            row["logical_name"] for row in implementation_body["components"]}
        assert "prototype/jl/symmetry_a1_s1_replay.jl" in component_names
        assert "prototype/jl/src/Verify.jl" in component_names
        assert "prototype/jl/src/Exact.jl" in component_names
        assert "prototype/jl/src/A1WZW.jl" not in component_names

        poison_bytes = [value.encode("utf-8") for value in poison.values()]
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            assert all(value not in raw for value in poison_bytes), artifact_id

    print(
        "solver_verifier_causal_symmetry_a1_construction_membership_"
        "integration_test: REAL levels 1--4 supervise/package/reopen/fresh "
        "formula+general-verifier membership passed; construction_seconds="
        "%.2f package_ready_seconds=%.2f fresh_replay_seconds=%.2f "
        "total_seconds=%.2f; shared Verify.jl is explicitly not independent "
        "C6 and all SP2/C7/admission/release/writer/product authorities remain "
        "false" % (
            construction_seconds, package_seconds, replay_seconds,
            total_seconds))


if __name__ == "__main__":
    main()
