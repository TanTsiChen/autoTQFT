#!/usr/bin/env python3
"""Real Julia integration control for A1 primary qualification stages 1--2.

This scientific-milestone control uses the actual A1 constructors, actual
fresh construction-membership replays, registered typed N/F/R transports,
subject-bound primary F and parent-dependent R verifiers, and receipt-bound
SP2 identity computation
implementation. Timing wrappers only observe completed calls; no scientific
double or caller-selected verifier is used.
"""

import os
import tempfile
import time

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import exact_runtime_attestation as RUNTIME
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_construction_membership as SOURCE
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as QUALIFY
import solver_verifier_contract as CONTRACT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
LEVELS = (1, 2, 3, 4)
EXPECTED_PHYSICAL_COUNTS = (
    (4, 1, 1), (10, 14, 5), (20, 71, 13), (35, 238, 26))
EXPECTED_LOGICAL_COUNTS = (
    (8, 8, 4), (27, 36, 10), (64, 120, 20), (125, 329, 35))


def _document(execution, reference):
    raw = execution.artifact_bytes(reference["artifact_id"])
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def main():
    started = time.monotonic()
    poison = {
        "AUTOTQFT_EXTERNAL_DB_ROOT":
            "/poison/a1-primary-qualification/external-root",
        "ANYONWIKI_DIR": "/poison/a1-primary-qualification/anyonwiki",
        "GANNONHOEHN_DIR": "/poison/a1-primary-qualification/ghy",
        "KAC_ARCHIVE": "/poison/a1-primary-qualification/kac-archive",
        "KAC_BIN": "/poison/a1-primary-qualification/kac-bin",
        "KAC_SOURCE_CAPTURE": "/poison/a1-primary-qualification/kac-source",
        "KAC_VALIDATION_DERIVED":
            "/poison/a1-primary-qualification/kac-derived",
        "KB_DIR": "/poison/a1-primary-qualification/prior-product",
    }
    environment = dict(os.environ)
    environment.update(poison)
    timings = {"F": [], "R": [], "SP2": []}

    original_fusion = QUALIFY.LOCAL.execute_fusion_parent
    original_child = QUALIFY.LOCAL.execute_braided_child
    original_spine = QUALIFY._ordinary_spine_integration_bound

    def timed_fusion(reference, raw, *, environment=None):
        level = len(CI.loads_exact_json(raw.decode("utf-8"))["labels"]) - 1
        begin = time.monotonic()
        result = original_fusion(reference, raw, environment=environment)
        timings["F"].append((level, time.monotonic() - begin))
        return result

    def timed_child(parent, reference, raw, *, environment=None):
        level = len(CI.loads_exact_json(raw.decode("utf-8"))["labels"]) - 1
        begin = time.monotonic()
        result = original_child(
            parent, reference, raw, environment=environment)
        timings["R"].append((level, time.monotonic() - begin))
        return result

    def timed_spine(
            spec, implementation_sources, local_validity_dependency, *,
            environment=None):
        level = len(spec["labels"]) - 1
        begin = time.monotonic()
        result = original_spine(
            spec, implementation_sources, local_validity_dependency,
            environment=environment)
        timings["SP2"].append((level, time.monotonic() - begin))
        return result

    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-real-a1-primary-qualification-") as temporary:
            attempts = [
                ATTEMPT.supervise_a1_member(
                    level, base_directory=temporary,
                    attempt_nonce="real-a1-primary-level-%d" % level,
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

            source_execution = SOURCE.execute_construction_membership(
                resolved, environment=environment)
            membership_seconds = time.monotonic() - started

            QUALIFY.LOCAL.execute_fusion_parent = timed_fusion
            QUALIFY.LOCAL.execute_braided_child = timed_child
            QUALIFY._ordinary_spine_integration_bound = timed_spine
            execution = QUALIFY.execute_primary_qualification(
                source_execution, environment=environment)
            total_seconds = time.monotonic() - started
            qualification_seconds = total_seconds - membership_seconds
            result = execution.result
            body = result["body"]

            assert body["levels"] == list(LEVELS)
            assert body["ranks"] == [2, 3, 4, 5]
            assert body["member_count"] == 4
            assert body["source_lane"] == "symmetry_coordinates"
            assert body["typed_logical_n_f_r_transport_established"] is True
            assert body["fresh_primary_fusion_validity_established"] is True
            assert body[
                "fresh_parent_dependent_braided_validity_established"] is True
            assert body["primary_sp2_identity_established"] is True
            assert body["shared_fusion_family_context_assumed"] is False
            assert body["shared_fusion_family_quotient_computed"] is False
            assert body["cross_member_equivalence_inferred"] is False
            assert all(body[field] is False for field in QUALIFY._FALSE_FIELDS)
            assert [level for level, _seconds in timings["F"]] == list(LEVELS)
            assert [level for level, _seconds in timings["R"]] == list(LEVELS)
            assert [level for level, _seconds in timings["SP2"]] == list(LEVELS)

            based_ring_ids = set()
            f_identity_ids = set()
            r_identity_ids = set()
            f_kernel_ids = set()
            r_kernel_ids = set()
            for index, row in enumerate(body["members"]):
                level = LEVELS[index]
                assert row["level"] == level
                assert row["rank"] == level + 1
                based_ring_ids.add(row["based_ring_identity"]["artifact_id"])
                f_identity_ids.add(row[
                    "primary_f_sp2_identity"]["artifact_id"])
                r_identity_ids.add(row[
                    "primary_r_sp2_identity"]["artifact_id"])

                qualification = QUALIFY.validate_qualification(
                    _document(execution, row["qualification"]))
                qbody = qualification["body"]
                transport = QUALIFY.validate_transport(
                    _document(execution, row["logical_transport"]))
                tbody = transport["body"]
                counts = tbody["coordinate_counts"]
                assert tuple(counts[key] for key in (
                    "physical_n_nonzero_rows",
                    "physical_f_nonunit_coordinates",
                    "physical_r_nonunit_coordinates")) == (
                        EXPECTED_PHYSICAL_COUNTS[index])
                assert tuple(counts[key] for key in (
                    "logical_n_dense_coordinates",
                    "logical_f_all_admissible_coordinates",
                    "logical_r_all_admissible_coordinates")) == (
                        EXPECTED_LOGICAL_COUNTS[index])

                logical_n = _document(execution, tbody["logical_n"])
                logical_f = _document(execution, tbody["logical_f"])
                logical_r = _document(execution, tbody["logical_r"])
                N_ARTIFACT.validate_logical_presentation_identity(logical_n)
                F_ARTIFACT.validate_logical_presentation_identity(logical_f)
                R_ARTIFACT.validate_logical_presentation_identity(logical_r)
                assert CI.compare_identity_for_write(
                    logical_f["payload"]["n_logical_presentation"], logical_n)
                assert CI.compare_identity_for_write(
                    logical_r["payload"]["f_logical_presentation"], logical_f)

                f_receipt = CONTRACT.loads_exact_document(
                    execution.artifact_bytes(row[
                        "primary_fusion_validity_receipt"]["artifact_id"]))
                r_receipt = CONTRACT.loads_exact_document(
                    execution.artifact_bytes(row[
                        "primary_braided_validity_receipt"]["artifact_id"]))
                assert f_receipt["body"]["outcome"] == "PROVED"
                assert f_receipt["body"]["verifier_role"] == "primary_exact"
                assert r_receipt["body"]["outcome"] == "PROVED"
                assert r_receipt["body"]["verifier_role"] == "dependent_exact"
                assert r_receipt["body"]["parent_receipt_ids"] == [
                    f_receipt["receipt_id"]]
                f_kernel_ids.add(
                    QUALIFY.LOCAL._one_typed_kernel_reference(
                        f_receipt, QUALIFY.LOCAL.F_KERNEL_SCHEMA)[
                            "artifact_id"])
                r_kernel_ids.add(
                    QUALIFY.LOCAL._one_typed_kernel_reference(
                        r_receipt, QUALIFY.LOCAL.R_KERNEL_SCHEMA)[
                            "artifact_id"])
                assert [item["predicate_id"] for item in r_receipt["body"][
                    "predicate_plan"]] == [
                        "parent_receipt_contract", "parent_nf_binding",
                        "braided_coherence"]

                f_identity = _document(
                    execution, row["primary_f_sp2_identity"])
                r_identity = _document(
                    execution, row["primary_r_sp2_identity"])
                K2.validate_spine_identity(f_identity, expected_level="F")
                K2.validate_spine_identity(r_identity, expected_level="R")
                assert CI.compare_identity_for_write(
                    K2.expected_f_parent_identity(r_identity), f_identity)
                assert qbody["primary_sp2_identity_established"] is True
                assert qbody["independent_c6_assurance_established"] is False
                assert qbody["independent_c7_assurance_established"] is False
                assert qbody["category_identity_authority"] is False
                assert qbody["admission_authority"] is False
                assert qbody["release_authority"] is False
                assert qbody["writer_authority"] is False
                assert qbody["product_authority"] is False

            assert len(based_ring_ids) == 4
            assert len(f_identity_ids) == 4
            assert len(r_identity_ids) == 4
            assert len(f_kernel_ids) == 4
            assert len(r_kernel_ids) == 4

            runtime = _document(
                execution, body["primary_qualification_runtime"])
            RUNTIME.validate_recorded(runtime, repo=REPO)
            implementation = _document(
                execution, body["primary_qualification_implementation"])
            assert implementation["body"][
                "registered_typed_nfr_transport_used"] is True
            assert implementation["body"][
                "complete_coordinate_universes_redecoded"] is True
            assert implementation["body"][
                "one_distinct_based_ring_context_per_member"] is True
            assert implementation["body"][
                "shared_fusion_family_context_assumed"] is False
            assert implementation["body"]["independent_c6_claimed"] is False
            assert implementation["body"]["independent_c7_claimed"] is False

            poison_bytes = [value.encode("utf-8") for value in poison.values()]
            for artifact_id in execution.artifact_ids:
                raw = execution.artifact_bytes(artifact_id)
                assert all(value not in raw for value in poison_bytes), artifact_id
            artifact_count = len(execution.artifact_ids)
    finally:
        QUALIFY.LOCAL.execute_fusion_parent = original_fusion
        QUALIFY.LOCAL.execute_braided_child = original_child
        QUALIFY._ordinary_spine_integration_bound = original_spine

    stage_text = ",".join(
        "%s%d=%.2f" % (kind, level, seconds)
        for kind in ("F", "R", "SP2")
        for level, seconds in timings[kind])
    print(
        "solver_verifier_causal_symmetry_a1_primary_qualification_"
        "integration_test: REAL levels 1--4 typed N/F/R transport + fresh "
        "subject-bound primary F/no-pentagon dependent-R validity + primary "
        "receipt-bound identity-only SP2 remint passed; "
        "physical_counts=%s logical_counts=%s artifact_count=%d "
        "construction_seconds=%.2f package_ready_seconds=%.2f "
        "construction_membership_ready_seconds=%.2f "
        "primary_qualification_seconds=%.2f total_seconds=%.2f stages=%s; "
        "four distinct based rings/ranks, no shared-family quotient, and all "
        "independent-C6/C7/admission/release/writer/product authorities false"
        % (EXPECTED_PHYSICAL_COUNTS, EXPECTED_LOGICAL_COUNTS, artifact_count,
           construction_seconds, package_seconds, membership_seconds,
           qualification_seconds, total_seconds, stage_text))


if __name__ == "__main__":
    main()
