#!/usr/bin/env python3
"""Focused controls for fresh, authority-limited A1 construction membership."""

import copy
import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_construction_membership as MEMBERSHIP
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")


def _exact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def _primary(level):
    candidate = _exact(os.path.join(
        FAMILY_RELEASE, "members", "level-%04d" % level,
        "construction_replay_identity.json"))["payload"]["candidate"]
    return {
        "schema": ADAPTER.A1.PRIMARY_SCHEMA,
        "level": level,
        "standard_zeta": candidate["standard_zeta"],
        "qfactorial_index_max": candidate["qfactorial_index_max"],
        "spec": candidate["spec"],
        "coverage": candidate["coverage"],
        "producer_checks": candidate["producer_checks"],
    }


def _reject(action, label, expected=(TypeError, ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("construction membership accepted " + label)


def main():
    original_generate = ADAPTER.A1.generate_primary
    original_verify = ADAPTER.OBJECT.execute_closed_presentation
    original_independent = MEMBERSHIP.A1.independent_replay
    original_spine = MEMBERSHIP.A1.ordinary_spine_integration
    original_runtime = MEMBERSHIP.RUNTIME.observe
    original_julia_runtime = MEMBERSHIP.A1._julia_runtime
    generated = []
    replayed = []
    runtime_observations = []

    def generate(level, *, environment=None, launch_observer=None):
        assert callable(launch_observer)
        assert all(
            name not in environment
            for name in ADAPTER.A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT)
        launch_observer()
        generated.append(level)
        return copy.deepcopy(_primary(level))

    def forbidden(*_args, **_kwargs):
        raise AssertionError(
            "construction membership invoked a prohibited primary stage")

    def julia_runtime():
        return "/test-only/julia", os.path.join(REPO, "prototype", "jl")

    def observe(environment, *, observation_context,
                operational_timeout_seconds, repo):
        assert observation_context == "first_positive_fresh_replay_process"
        assert operational_timeout_seconds is None
        assert repo == REPO
        assert environment["JULIA_BIN"] == "/test-only/julia"
        assert environment["JULIA_VERIFY_PROJECT"] == os.path.join(
            REPO, "prototype", "jl")
        assert all(
            name not in environment
            for name in MEMBERSHIP.A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT)
        runtime_observations.append(observation_context)
        return {
            "schema": MEMBERSHIP.RUNTIME.SCHEMA,
            "attestation_id": "test-a1-construction-runtime-attestation",
            "observation_context": observation_context,
            "body": {},
        }

    def replay(artifacts, rejected=None, *, environment=None):
        assert len(artifacts) == 1
        assert rejected is None
        assert all(
            name not in environment
            for name in MEMBERSHIP.A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT)
        artifact = artifacts[0]
        candidate = artifact[
            "construction_replay_identity"]["payload"]["candidate"]
        level = candidate["coordinates"]["level"]
        spec = candidate["spec"]
        replayed.append(level)
        return {
            "schema": MEMBERSHIP.A1.INDEPENDENT_SCHEMA,
            "construction_ruleset": MEMBERSHIP.A1.RULESET,
            "admission_grade": MEMBERSHIP.A1.ADMISSION_GRADE,
            "replayed_levels": [level],
            "F_key_counts": [len(spec["F"])],
            "R_key_counts": [len(spec["R"])],
            "modular_classes": ["MTC_pseudounitary"],
            "formula_reconstruction_passed": True,
            "pentagon_passed": True,
            "both_hexagons_passed": True,
            "fresh_general_verifier_replay_passed": True,
        }

    ADAPTER.A1.generate_primary = generate
    MEMBERSHIP.A1._julia_runtime = julia_runtime
    MEMBERSHIP.RUNTIME.observe = observe
    try:
        with tempfile.TemporaryDirectory() as temporary:
            attempts = [
                ATTEMPT.supervise_a1_member(
                    level, base_directory=temporary,
                    attempt_nonce="a1-membership-level-%d" % level,
                    invocation_ordinal=level,
                    environment={
                        "ANYONWIKI_DIR": "/forbidden/anyonwiki",
                        "GANNONHOEHN_DIR": "/forbidden/ghy",
                        "KAC_BIN": "/forbidden/kac",
                        "KB_DIR": "/forbidden/prior-product",
                    })
                for level in (1, 2, 3, 4)]
            assert generated == [1, 2, 3, 4]
            package, assignments = PACKAGE.build_levels_1_4_package(
                attempts, family_release_directory=FAMILY_RELEASE,
                crosspath_release_directory=CROSSPATH_RELEASE)
            PACKAGE.publish_package(package, assignments, temporary)
            resolved = PACKAGE.load_package(
                temporary, package["package_id"])

            # From here onward, construction membership must use only the
            # independent replay; primary generation/verification/identity is
            # fatal in this focused orchestration control.
            ADAPTER.A1.generate_primary = forbidden
            ADAPTER.OBJECT.execute_closed_presentation = forbidden
            MEMBERSHIP.A1.ordinary_spine_integration = forbidden
            MEMBERSHIP.A1.independent_replay = replay

            execution = MEMBERSHIP.execute_construction_membership(
                resolved,
                environment={
                    "ANYONWIKI_DIR": "/forbidden/anyonwiki",
                    "GANNONHOEHN_DIR": "/forbidden/ghy",
                    "KAC_ARCHIVE": "/forbidden/kac",
                    "KB_DIR": "/forbidden/prior-product",
                })
            result = execution.result
            body = result["body"]
            assert replayed == [1, 2, 3, 4]
            assert runtime_observations == [
                "first_positive_fresh_replay_process"]
            assert body["levels"] == [1, 2, 3, 4]
            assert body["member_count"] == 4
            assert body["source_lane"] == "symmetry_coordinates"
            assert body["construction_presentation_membership_established"] \
                is True
            assert body["independent_formula_reconstruction_passed"] is True
            assert body["pentagon_and_both_hexagons_replayed"] is True
            assert all(body[field] is False
                       for field in MEMBERSHIP._FALSE_FIELDS)
            assert [row["stage"] for row in body["successor_requirements"]] == [
                "typed_logical_n_f_r_transport",
                "primary_local_validity_and_sp2_identity",
                "independent_c6_local_validity",
                "independent_c7_sp2_identity",
                "admission_and_construction_to_category_membership",
                "release_basis_qualification_and_durable_package",
                "common_current_view_writer",
            ]
            for row in body["members"]:
                membership_raw = execution.artifact_bytes(
                    row["construction_membership"]["artifact_id"])
                membership = MEMBERSHIP.validate_membership(
                    CI.loads_exact_json(membership_raw.decode("utf-8")))
                assert membership["body"]["level"] == row["level"]
                assert membership["body"][
                    "construction_to_category_identity_membership_established"] \
                    is False
                assert membership["body"]["independent_c6_assurance_established"] \
                    is False
                assert membership["body"]["independent_c7_assurance_established"] \
                    is False
                assert membership["body"]["proposal_origins"]
            assert MEMBERSHIP.result_reference(result)["artifact_id"] in (
                execution.artifact_ids)

            changed = copy.deepcopy(result)
            changed["body"]["writer_authority"] = True
            changed["result_id"] = MEMBERSHIP._content_id(
                MEMBERSHIP.RESULT_PREFIX, MEMBERSHIP.RESULT_TAG,
                changed["body"])
            _reject(
                lambda: MEMBERSHIP.validate_result(changed),
                "reminted writer authority")

            first = body["members"][0]["construction_membership"]
            changed_membership = CI.loads_exact_json(
                execution.artifact_bytes(first["artifact_id"]).decode("utf-8"))
            changed_membership["body"][
                "independent_c6_assurance_established"] = True
            changed_membership["membership_id"] = MEMBERSHIP._content_id(
                MEMBERSHIP.MEMBERSHIP_PREFIX, MEMBERSHIP.MEMBERSHIP_TAG,
                changed_membership["body"])
            _reject(
                lambda: MEMBERSHIP.validate_membership(changed_membership),
                "reminted independent-C6 authority")

            original_replay = MEMBERSHIP.A1.independent_replay

            def wrong_level(*args, **kwargs):
                value = original_replay(*args, **kwargs)
                value["replayed_levels"] = [99]
                return value

            MEMBERSHIP.A1.independent_replay = wrong_level
            _reject(
                lambda: MEMBERSHIP.execute_construction_membership(resolved),
                "a replay for another manifest point")

            _reject(
                lambda: MEMBERSHIP.CausalA1ConstructionMembershipExecution(
                    result, {}),
                "a directly fabricated process-local capability")
            _reject(
                lambda: execution.artifact_bytes("outside-execution"),
                "an artifact outside the execution")
    finally:
        ADAPTER.A1.generate_primary = original_generate
        ADAPTER.OBJECT.execute_closed_presentation = original_verify
        MEMBERSHIP.A1.independent_replay = original_independent
        MEMBERSHIP.A1.ordinary_spine_integration = original_spine
        MEMBERSHIP.RUNTIME.observe = original_runtime
        MEMBERSHIP.A1._julia_runtime = original_julia_runtime

    print(
        "solver_verifier_causal_symmetry_a1_construction_membership_test: "
        "four current-byte formula/general-verifier replays, exact package/"
        "origin binding, selected implementation/runtime evidence, successor "
        "contract, wrong-member/fabrication denial, and all identity/C6/C7/"
        "admission/release/writer/product ceilings passed")


if __name__ == "__main__":
    main()
