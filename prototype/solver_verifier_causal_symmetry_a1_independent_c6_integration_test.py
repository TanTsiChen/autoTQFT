#!/usr/bin/env python3
"""Real levels 1--4 primary-to-independent-C6 integration control."""

import os
import tempfile
import time

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_construction_membership as SOURCE
import solver_verifier_causal_symmetry_a1_independent_c6 as C6
import solver_verifier_causal_symmetry_a1_independent_c6_runner as RUNNER
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_contract as CONTRACT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
LEVELS = (1, 2, 3, 4)
RANKS = (2, 3, 4, 5)


def _document(execution, reference):
    raw = execution.artifact_bytes(reference["artifact_id"])
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def main():
    started = time.monotonic()
    poison = {
        "AUTOTQFT_EXTERNAL_DB_ROOT": "/forbidden/external-root",
        "ANYONWIKI_DIR": "/forbidden/anyonwiki",
        "GANNONHOEHN_DIR": "/forbidden/gannon-hoehn",
        "KAC_ARCHIVE": "/forbidden/kac-archive",
        "KAC_BIN": "/forbidden/kac-bin",
        "KAC_SOURCE_CAPTURE": "/forbidden/kac-source",
        "KAC_VALIDATION_DERIVED": "/forbidden/kac-derived",
        "KB_DIR": "/forbidden/prior-product",
    }
    environment = dict(os.environ)
    environment.update(poison)
    stages = {}
    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-symmetry-a1-independent-c6-") as temporary:
        stage_started = time.monotonic()
        attempts = [
            ATTEMPT.supervise_a1_member(
                level,
                base_directory=temporary,
                attempt_nonce="real-a1-independent-c6-level-%d" % level,
                invocation_ordinal=level,
                environment=environment)
            for level in LEVELS]
        stages["construction"] = time.monotonic() - stage_started
        stage_started = time.monotonic()
        package, assignments = PACKAGE.build_levels_1_4_package(
            attempts,
            family_release_directory=FAMILY_RELEASE,
            crosspath_release_directory=CROSSPATH_RELEASE)
        PACKAGE.publish_package(package, assignments, temporary)
        resolved = PACKAGE.load_package(temporary, package["package_id"])
        stages["package"] = time.monotonic() - stage_started
        stage_started = time.monotonic()
        construction = SOURCE.execute_construction_membership(
            resolved, environment=environment)
        stages["construction_membership"] = (
            time.monotonic() - stage_started)
        stage_started = time.monotonic()
        primary = PRIMARY.execute_primary_qualification(
            construction, environment=environment)
        stages["primary"] = time.monotonic() - stage_started
        stage_started = time.monotonic()
        execution = C6.execute_independent_c6(
            primary, environment=environment)
        stages["independent_c6"] = time.monotonic() - stage_started

    body = execution.result["body"]
    assert body["levels"] == list(LEVELS)
    assert body["ranks"] == list(RANKS)
    assert body["member_count"] == 4
    assert body["independent_n_replay_execution_count"] == 4
    assert body["fusion_execution_count"] == 4
    assert body["braided_presentation_count"] == 4
    assert body["braided_attempt_count"] == 4
    assert body["braided_kernel_execution_count"] == 4
    assert body["all_independent_local_validity_replays_proved"] is True
    assert body["independent_c6_assurance_established"] is False
    assert body["two_path_c6_assurance_established"] is False
    assert all(body[field] is True for field in C6._METHOD_TRUE_FIELDS)
    assert all(body[field] is False for field in C6._AUTHORITY_FALSE_FIELDS)
    assert len({
        row["based_ring_identity"]["artifact_id"]
        for row in body["members"]}) == 4
    assert len({
        row["fusion_projection"]["artifact_id"]
        for row in body["members"]}) == 4
    assert len({
        row["physical_presentation"]["artifact_id"]
        for row in body["members"]}) == 4

    for level, row in zip(LEVELS, body["members"]):
        assert row["level"] == level
        assert row["rank"] == level + 1
        assert row["n_outcome"] == "PROVED"
        assert row["fusion_outcome"] == "PROVED"
        assert row["braided_outcome"] == "PROVED"
        assert set(row["execution_counts"].values()) == {1}
        member = C6.validate_member(_document(
            execution, row["qualification"]))
        mbody = member["body"]
        assert mbody["member_independent_local_validity_established"] is True
        assert mbody["independent_c6_assurance_established"] is False
        assert mbody["two_path_c6_assurance_established"] is False
        assert mbody["matrix_transport_counts"]["rank"] == level + 1
        f_receipt = _document(
            execution, row["independent_fusion_validity_receipt"])
        r_receipt = _document(
            execution, row["independent_braided_validity_receipt"])
        CONTRACT.validate_verification_receipt(f_receipt)
        CONTRACT.validate_verification_receipt(r_receipt)
        assert f_receipt["body"]["verifier_role"] == (
            "independent_exact_replay")
        assert r_receipt["body"]["verifier_role"] == (
            "independent_exact_replay")
        assert f_receipt["body"]["subject"] == row["fusion_projection"]
        assert r_receipt["body"]["subject"] == row[
            "physical_presentation"]
        assert f_receipt["body"]["implementation"] == body[
            "implementation"]
        assert r_receipt["body"]["implementation"] == body[
            "implementation"]
        assert f_receipt["body"]["implementation"]["artifact_id"] not in (
            f_receipt["body"]["parent_implementation_ids"])
        assert r_receipt["body"]["implementation"]["artifact_id"] not in (
            r_receipt["body"]["parent_implementation_ids"])

    kernel_input = _document(execution, body["kernel_input"])
    kernel = _document(execution, body["kernel_result"])
    RUNNER.validate_kernel_output(kernel, kernel_input)
    assert kernel["one_fresh_process"] is True
    assert kernel["each_fusion_proof_computed_once"] is True
    assert kernel["braided_children_reused_independently_proved_f"] is True
    assert kernel["primary_verifier_imported"] is False
    assert kernel["equivalence_computed"] is False
    assert kernel["category_identity_computed"] is False

    implementation = _document(execution, body["implementation"])
    component_names = [
        row["logical_name"] for row in implementation["body"]["components"]]
    assert not any(name.endswith("/Verify.jl") for name in component_names)
    assert not any(name.endswith("/A1WZW.jl") for name in component_names)
    assert implementation["body"]["shared_based_ring_context"] is False
    assert implementation["body"]["independent_cas_assurance"] is False
    assert all(name not in RUNNER.scrubbed_environment(environment)
               for name in poison)

    elapsed = time.monotonic() - started
    print(
        "solver_verifier_causal_symmetry_a1_independent_c6_integration_test: "
        "real construction, primary qualification, independent dense N, "
        "four complete F pentagon replays, and four dependent R two-hexagon "
        "replays passed in %.2fs; exact execution counts, implementation "
        "independence, subject isolation, source firewall, and all authority "
        "ceilings passed; stages=%s" % (
            elapsed,
            ",".join(
                "%s=%.2f" % item for item in stages.items())))


if __name__ == "__main__":
    main()
