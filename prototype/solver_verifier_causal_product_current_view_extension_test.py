#!/usr/bin/env python3
"""Real two-package existing-identity current-view extension control.

This control deliberately does not manufacture product records or membership
rows.  It runs two complete source-blind rank-one scalar families, differing
only by an exact relabelling of their sole simple object.  Each family closes
its F and R solution domains, exact quotients, and terminal accounting before
being published as a causal finite-family package.  A fresh isolated verifier
then computes identity, independent C6, independent C7, admission, and release
qualification and publishes one durable release package.

The two independently rooted packages must have the same complete
mathematical F and R identities but distinct logical presentations and release
memberships.  Applying them in order therefore exercises a genuine generation
two extension through load_package -> prepare -> publish -> reopen/reconstruct.
No artificial record, member, assurance, or package capability enters the
writer.
"""

import copy
import os
import subprocess
import sys
import tempfile

import canonical_identity as CI
import solver_verifier_braiding_domain_accounting as ACCOUNTING
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_finite_family_package as FAMILY_PACKAGE
import solver_verifier_causal_full_atlas_test as FULL_ATLAS
import solver_verifier_causal_product_application_router as ROUTER
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_causal_family_release_package as RELEASE_PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_postarchive_quotient_candidate as POST_QUOTIENT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_scalar_braiding_coverage as R_COVERAGE
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_coverage as F_COVERAGE
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT
import solver_verifier_solution_domain as DOMAIN


def _rank_one_n(label):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_CAUSAL_PRODUCT_EXTENSION",
        "cat": "causal-product-rank-one-extension",
        "labels": [label],
        "unit": label,
        "N": [[label, label, label, 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _poisoned_environment(temporary):
    environment = dict(os.environ)
    forbidden = set(ADAPTER.CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}
    poison_values = []
    for key in sorted(forbidden):
        value = os.path.join(temporary, "forbidden-answer-input", key)
        environment[key] = value
        poison_values.append(value.encode("utf-8"))
    return environment, tuple(poison_values)


def _resolved_positive_family(state, verifications):
    batch = state["batch_state"]
    bundle = batch["v1_bundle"]
    proposals = {
        row["proposal_artifact"]["artifact_id"]:
            row["proposal_artifact"]
        for row in bundle["body"]["proposals"]}
    subject_bytes = {
        proposal_id: batch["resolver"][proposal_id]
        for proposal_id in proposals}
    receipts = {
        verification.proposal_id: verification.receipt
        for verification in verifications}
    mode = state["terminal"]["body"]["mode"]
    route = state["request"]["body"]["solver_route_profile"]
    if mode == "fusion_atlas":
        proposition = "fusion-category-validity@v1"
    elif (
            mode == "braiding" and route ==
            "scalar-hexagon-enumeration-normal-return-batch@v1"):
        proposition = "braided-fusion-category-validity@v1"
    else:
        raise AssertionError("extension fixture selected an unexpected mode")
    family = FAMILY.build_frozen_parent_family(
        proposition,
        [{
            "subject_reference": proposals[proposal_id],
            "subject_bytes": subject_bytes[proposal_id],
            "receipt": receipts[proposal_id],
        } for proposal_id in sorted(proposals)])
    receipt_bytes = {
        receipt["receipt_id"]: CI.canonical_bytes(receipt)
        for receipt in receipts.values()}
    resolved = FAMILY.resolve_frozen_parent_family(
        family, subject_bytes_by_id=subject_bytes,
        receipt_bytes_by_id=receipt_bytes)
    return bundle, proposals, subject_bytes, receipts, receipt_bytes, resolved


def _build_real_release_package(
        archive_directory, label, run_name, invocation_base,
        poisoned_environment):
    """Run and publish one complete rank-one causal release package."""
    scientific_environment = ADAPTER._scrubbed_environment(
        poisoned_environment)
    n_raw = CI.canonical_bytes(_rank_one_n(label))
    n_reference = CONTRACT.artifact_reference(
        "causal-product-rank-one-%s-n" % label,
        "complete-exact-n-presentation@v1", n_raw)

    fusion_attempt = ATTEMPT.supervise_scalar_fusion_atlas(
        n_reference, n_raw, base_directory=archive_directory,
        attempt_nonce=run_name + "-fusion-atlas",
        invocation_ordinal=invocation_base,
        environment=poisoned_environment,
        source_mode="source_blind_production")
    fusion_verifications = tuple(fusion_attempt.verify_many())
    assert len(fusion_attempt.proposal_ids) == len(fusion_verifications) == 1
    assert fusion_verifications[0].receipt["body"]["outcome"] == "PROVED"

    fusion_state = ATTEMPT._open_completed_attempt_state(
        archive_directory, fusion_attempt.attempt_id,
        fusion_attempt.terminal_manifest_id)
    (fusion_bundle, _fusion_proposals, fusion_subject_bytes,
     fusion_receipts, fusion_receipt_bytes, resolved_fusion_family) = (
        _resolved_positive_family(fusion_state, fusion_verifications))
    fusion_request = fusion_state["request"]
    certificate_rows = fusion_bundle["body"]["certificate_candidates"]
    assert len(certificate_rows) == 1
    coverage_reference = certificate_rows[0]["artifact"]
    coverage_raw = fusion_state["batch_state"]["resolver"][
        coverage_reference["artifact_id"]]
    coverage = F_COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
        coverage_raw)
    witness_rows = coverage["body"]["witness_artifacts"]
    witness_bytes = {
        row["logical_name"]: fusion_state["batch_state"]["resolver"][
            row["artifact"]["artifact_id"]]
        for row in witness_rows}
    fusion_c8_input = DOMAIN.build_solution_domain_family_input(
        fusion_request, fusion_bundle, resolved_fusion_family,
        coverage_candidate_bytes=coverage_raw,
        disposition_receipts_by_proposal_id=fusion_receipts)
    resolved_fusion_c8 = DOMAIN.resolve_solution_domain_family_input(
        fusion_c8_input,
        request_bytes=CI.canonical_bytes(fusion_request),
        bundle_bytes=CI.canonical_bytes(fusion_bundle),
        resolved_positive_family=resolved_fusion_family,
        coverage_candidate_bytes=coverage_raw,
        proposal_bytes_by_id=fusion_subject_bytes,
        receipt_bytes_by_id=fusion_receipt_bytes,
        request_domain_bytes_by_id={
            n_reference["artifact_id"]: n_raw})
    fusion_c8 = F_COVERAGE.execute_scalar_fusion_solution_family_coverage(
        resolved_fusion_c8,
        witness_bytes_by_logical_name=witness_bytes,
        environment=scientific_environment)
    assert fusion_c8.receipt["body"]["outcome"] == "PROVED"

    package_objects = FULL_ATLAS._PackageObjects()
    fusion_state, fusion_presentation_rows = (
        FULL_ATLAS._package_presentation_rows(
            package_objects, fusion_attempt, fusion_verifications))
    package_objects.add_execution(fusion_c8)
    fusion_quotient_candidate = (
        POST_QUOTIENT.propose_scalar_fusion_quotient_candidate(
            resolved_fusion_c8, fusion_c8))
    archived_fusion_quotient = POST_QUOTIENT.archive_quotient_candidate(
        fusion_quotient_candidate,
        os.path.join(archive_directory, run_name + "-fusion-quotient"))
    fusion_quotient = F_QUOTIENT.execute_scalar_fusion_global_quotient(
        resolved_fusion_c8, fusion_c8, archived_fusion_quotient.resolve(),
        environment=scientific_environment)
    assert fusion_quotient.receipt["body"]["outcome"] == "PROVED"
    assert archived_fusion_quotient.resolve()["body"]["quotient_claim"][
        "orbits"] == [[1]]
    package_objects.add_execution(fusion_quotient)

    parent = fusion_verifications[0]
    braiding_attempt = ATTEMPT.supervise_scalar_braiding_family(
        parent, base_directory=archive_directory,
        attempt_nonce=run_name + "-braiding-family",
        invocation_ordinal=invocation_base + 1,
        environment=poisoned_environment,
        source_mode="source_blind_production")
    braided_verifications = tuple(braiding_attempt.verify_many(
        parent_verification=parent))
    assert len(braiding_attempt.proposal_ids) == len(
        braided_verifications) == 1
    assert braided_verifications[0].receipt["body"]["outcome"] == "PROVED"

    candidate, candidate_witnesses = (
        ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
            braiding_attempt, parent, environment=poisoned_environment))
    archived_candidate = ATTEMPT.archive_scalar_braiding_coverage_candidate(
        candidate, candidate_witnesses,
        os.path.join(archive_directory, run_name + "-braiding-coverage"))
    archived_coverage, archived_witnesses = archived_candidate.resolve()
    braiding_state = ATTEMPT._open_completed_attempt_state(
        archive_directory, braiding_attempt.attempt_id,
        braiding_attempt.terminal_manifest_id)
    (braiding_bundle, _braiding_proposals, braiding_subject_bytes,
     braiding_receipts, braiding_receipt_bytes, resolved_braided_family) = (
        _resolved_positive_family(braiding_state, braided_verifications))
    braiding_request = braiding_state["request"]
    coverage_candidate_raw = CI.canonical_bytes(archived_coverage)
    braiding_c8_input = DOMAIN.build_solution_domain_family_input(
        braiding_request, braiding_bundle, resolved_braided_family,
        coverage_candidate_bytes=coverage_candidate_raw,
        coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
        coverage_candidate_reference=R_COVERAGE.candidate_reference(
            archived_coverage),
        disposition_receipts_by_proposal_id=braiding_receipts)
    request_domain_references = {
        reference["artifact_id"]: reference
        for reference in [
            *braiding_request["body"]["input_artifacts"],
            braiding_request["body"]["exact_coordinate_domain"],
        ]}
    resolved_braiding_c8 = DOMAIN.resolve_solution_domain_family_input(
        braiding_c8_input,
        request_bytes=CI.canonical_bytes(braiding_request),
        bundle_bytes=CI.canonical_bytes(braiding_bundle),
        resolved_positive_family=resolved_braided_family,
        coverage_candidate_bytes=coverage_candidate_raw,
        proposal_bytes_by_id=braiding_subject_bytes,
        receipt_bytes_by_id=braiding_receipt_bytes,
        request_domain_bytes_by_id={
            artifact_id: parent.execution.artifact_bytes(artifact_id)
            for artifact_id in request_domain_references})
    braiding_c8 = R_COVERAGE.execute_scalar_braiding_solution_family_coverage(
        resolved_braiding_c8,
        witness_bytes_by_logical_name=archived_witnesses,
        environment=scientific_environment)
    assert braiding_c8.receipt["body"]["outcome"] == "PROVED"
    assert archived_coverage["body"]["coverage"]["extracted"] == 1

    braiding_state, braided_presentation_rows = (
        FULL_ATLAS._package_presentation_rows(
            package_objects, braiding_attempt, braided_verifications))
    package_objects.add_execution(braiding_c8)
    parent_reference = braiding_state["intent"]["body"][
        "upstream_parent_binding"]["parent_presentation"]
    package_braiding_family = {
        "family_kind": "braiding",
        "parent_fusion_presentation": copy.deepcopy(parent_reference),
        "attempt_id": braiding_attempt.attempt_id,
        "terminal_manifest_id": braiding_attempt.terminal_manifest_id,
        "attempt_terminal": ATTEMPT.terminal_reference(
            braiding_state["terminal"]),
        "terminal_kind": "nonempty_solution_family",
        "presentations": braided_presentation_rows,
        "coverage_receipt": CONTRACT.document_reference(
            braiding_c8.receipt),
        "family_quotient_receipt": None,
    }

    global_braided_members = []
    global_braided_subject_bytes = {}
    global_braided_receipt_bytes = {}
    for child in braided_verifications:
        reference = child.receipt["body"]["subject"]
        raw = child.execution.artifact_bytes(reference["artifact_id"])
        global_braided_members.append({
            "subject_reference": reference,
            "subject_bytes": raw,
            "receipt": child.receipt,
        })
        global_braided_subject_bytes[reference["artifact_id"]] = raw
        global_braided_receipt_bytes[child.receipt["receipt_id"]] = (
            CI.canonical_bytes(child.receipt))
    global_braided_family = FAMILY.build_frozen_parent_family(
        "braided-fusion-category-validity@v1", global_braided_members)
    resolved_global_braided_family = FAMILY.resolve_frozen_parent_family(
        global_braided_family,
        subject_bytes_by_id=global_braided_subject_bytes,
        receipt_bytes_by_id=global_braided_receipt_bytes)
    coverage_groups = [{
        "resolved_input": resolved_braiding_c8,
        "coverage_execution": braiding_c8,
    }]
    joint_quotient_candidate = (
        POST_QUOTIENT.propose_scalar_braiding_quotient_candidate(
            resolved_global_braided_family, coverage_groups))
    archived_joint_quotient = POST_QUOTIENT.archive_quotient_candidate(
        joint_quotient_candidate,
        os.path.join(archive_directory, run_name + "-joint-quotient"))
    joint_quotient = R_QUOTIENT.execute_scalar_braiding_global_quotient(
        resolved_global_braided_family, coverage_groups,
        archived_joint_quotient.resolve(), environment=scientific_environment)
    assert joint_quotient.receipt["body"]["outcome"] == "PROVED"
    assert archived_joint_quotient.resolve()["body"]["quotient_claim"][
        "orbits"] == [[1]]

    accounting_input = ACCOUNTING.build_braiding_domain_accounting_input(
        resolved_fusion_family, coverage_groups, [], joint_quotient)
    accounting = ACCOUNTING.execute_braiding_domain_accounting(
        accounting_input, resolved_fusion_family, coverage_groups, [],
        joint_quotient, environment=scientific_environment)
    assert accounting.receipt["body"]["outcome"] == "PROVED"

    families = [{
        "family_kind": "fusion",
        "parent_fusion_presentation": None,
        "attempt_id": fusion_attempt.attempt_id,
        "terminal_manifest_id": fusion_attempt.terminal_manifest_id,
        "attempt_terminal": ATTEMPT.terminal_reference(
            fusion_state["terminal"]),
        "terminal_kind": "nonempty_solution_family",
        "presentations": fusion_presentation_rows,
        "coverage_receipt": CONTRACT.document_reference(fusion_c8.receipt),
        "family_quotient_receipt": CONTRACT.document_reference(
            fusion_quotient.receipt),
    }, package_braiding_family]
    package_objects.add_execution(joint_quotient)
    package_objects.add_execution(accounting)
    families.sort(key=lambda row: (
        0 if row["family_kind"] == "fusion" else 1,
        "" if row["parent_fusion_presentation"] is None else
        row["parent_fusion_presentation"]["artifact_id"],
        row["attempt_id"],
    ))
    source_package = FAMILY_PACKAGE.build_package(
        source_lane="category_coordinates", families=families,
        global_joint_quotient_receipt=CONTRACT.document_reference(
            joint_quotient.receipt),
        terminal_domain_accounting_receipt=CONTRACT.document_reference(
            accounting.receipt),
        artifact_references=package_objects.references.values())
    publication = FAMILY_PACKAGE.publish_package(
        source_package, package_objects.assignments(), archive_directory)
    assert publication["physical_package_replayed"] is True
    assert FAMILY_PACKAGE.load_package(
        archive_directory, source_package["package_id"]).document == (
            source_package)

    output_path = os.path.join(
        archive_directory, run_name + "-fresh-release-output.json")
    driver = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "run_solver_verifier_causal_family_release.py")
    completed = subprocess.run(
        [
            sys.executable, "-I", driver,
            "--archive-directory", archive_directory,
            "--package-id", source_package["package_id"],
            "--output", output_path,
        ],
        env=scientific_environment, check=False, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    assert completed.returncode == 0, completed.stderr
    with open(output_path, "rb") as handle:
        output_raw = handle.read()
    output = CI.loads_exact_json(output_raw.decode("utf-8"))
    assert CI.canonical_bytes(output) == output_raw
    assert output["root_publication"] == "PUBLISHED"
    assert output["objects_published_before_root"] is True
    assert output["fresh_physical_reload_complete"] is True
    assert all(output[field] is False for field in (
        "released_authority", "current_view_authority",
        "writer_authority", "product_authority"))
    resolved_release = RELEASE_PACKAGE.load_package(
        archive_directory, output["release_package_id"])
    assert resolved_release.document["body"]["source_package"] == (
        CONTRACT.artifact_reference(
            source_package["package_id"], FAMILY_PACKAGE.SCHEMA,
            CI.canonical_bytes(source_package)))
    return resolved_release


def _qualification_projection(resolved_release):
    qualification = resolved_release.qualification
    assurances = {
        assurance["assurance_id"]: assurance
        for assurance in qualification["body"]["assurances"]}
    rows = {}
    for category in qualification["body"]["category_classes"]:
        assert len(category["qualified_members"]) == 1
        binding = category["qualified_members"][0]
        assurance = assurances[binding["assurance_claim"]["artifact_id"]]
        body = assurance["body"]
        rows[category["level"]] = {
            "mathematical_identity": copy.deepcopy(
                category["mathematical_category_identity"]),
            "membership": copy.deepcopy(binding["membership_claim"]),
            "logical_presentation": copy.deepcopy(
                body["logical_presentation"]),
            "physical_presentation": copy.deepcopy(body["presentation"]),
            "assurance": copy.deepcopy(binding["assurance_claim"]),
            "origins": copy.deepcopy(body["origin_artifacts"]),
        }
    assert set(rows) == {"F", "R"}
    return rows


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_product_current_view_extension_test: "
            "runtime unavailable; no scientific verdict")
        return

    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-product-extension-") as temporary:
        poisoned_environment, poison_values = _poisoned_environment(temporary)
        first_release = _build_real_release_package(
            temporary, "1", "rank-one-label-1", 101,
            poisoned_environment)
        second_release = _build_real_release_package(
            temporary, "e", "rank-one-label-e", 201,
            poisoned_environment)
        first_release_id = first_release.document["package_id"]
        second_release_id = second_release.document["package_id"]
        assert first_release_id != second_release_id

        first_projection = _qualification_projection(first_release)
        second_projection = _qualification_projection(second_release)
        for level in ("F", "R"):
            assert first_projection[level]["mathematical_identity"] == (
                second_projection[level]["mathematical_identity"])
            assert first_projection[level]["membership"] != (
                second_projection[level]["membership"])
            assert first_projection[level]["logical_presentation"] != (
                second_projection[level]["logical_presentation"])
            assert first_projection[level]["physical_presentation"] != (
                second_projection[level]["physical_presentation"])
            assert first_projection[level]["assurance"] != (
                second_projection[level]["assurance"])

        for resolved in (first_release, second_release):
            assert all(
                poison not in resolved.artifact_bytes(artifact_id)
                for artifact_id in resolved.artifact_ids
                for poison in poison_values)

        product_directory = os.path.join(temporary, "candidate-product")
        first_application = ROUTER.execute(
            ROUTER.build_request(
                first_release_id, expected_head_revision_id=None),
            product_directory, temporary)
        assert first_application["body"]["outcome"] == (
            "ROUTED_SUPPORTED_PROFILE")
        assert first_application["body"]["routing_binding"] == (
            RELEASE_PACKAGE.routing_binding(first_release.document))
        first_write = first_application["body"]["write_receipt"]
        assert first_write["body"]["outcome"] == "COMMITTED"
        first_head_id = first_write["body"]["active_head"]["artifact_id"]
        first_view = PRODUCT.open_current_view(
            product_directory, expected_head_revision_id=first_head_id)
        assert first_view.snapshot["body"]["generation"] == 1
        assert first_view.snapshot["body"]["record_count"] == 2
        assert first_view.snapshot["body"]["membership_count"] == 2
        assert first_view.snapshot["body"]["assurance_occurrence_count"] == 2

        second_write = PRODUCT.apply_release_package(
            product_directory, temporary, second_release_id,
            expected_head_revision_id=first_head_id)
        assert second_write["body"]["outcome"] == "COMMITTED"
        second_head_id = second_write["body"]["active_head"]["artifact_id"]
        assert second_head_id != first_head_id
        second_view = PRODUCT.open_current_view(
            product_directory, expected_head_revision_id=second_head_id)
        second_snapshot = second_view.snapshot["body"]
        assert second_snapshot["generation"] == 2
        assert second_snapshot["record_count"] == 2
        assert second_snapshot["fusion_category_count"] == 1
        assert second_snapshot["braided_category_count"] == 1
        assert second_snapshot["membership_count"] == 4
        assert second_snapshot["logical_presentation_count"] == 4
        assert second_snapshot["physical_presentation_count"] == 4
        assert second_snapshot["assurance_occurrence_count"] == 4
        assert second_snapshot["assurance_artifact_count"] == 4
        assert second_snapshot["release_package_count"] == 2
        assert {
            row["artifact_id"] for row in
            second_snapshot["applied_release_packages"]
        } == {first_release_id, second_release_id}
        assert set(first_view.records) == set(second_view.records)
        for record in second_view.records.values():
            body = record["body"]
            assert body["membership_count"] == 2
            assert body["logical_presentation_count"] == 2
            assert body["physical_presentation_count"] == 2
            assert body["assurance_occurrence_count"] == 2
            assert len(body["memberships"]) == 2
            assert {
                occurrence["source_release_package"]["artifact_id"]
                for member in body["memberships"]
                for occurrence in member["assurance_occurrences"]
            } == {first_release_id, second_release_id}

        recovered = PRODUCT.apply_release_package(
            product_directory, temporary, second_release_id,
            expected_head_revision_id=first_head_id)
        assert recovered["body"]["outcome"] == "RECOVERED_COMMIT"
        assert recovered["body"]["product_mutation_performed"] is False
        assert recovered["body"]["commit_response_loss_recovered"] is True
        idempotent = PRODUCT.apply_release_package(
            product_directory, temporary, second_release_id,
            expected_head_revision_id=second_head_id)
        assert idempotent["body"]["outcome"] == "IDEMPOTENT"
        assert idempotent["body"]["product_mutation_performed"] is False

        second_clean_directory = os.path.join(
            temporary, "candidate-product-second-clean")
        clean_first = PRODUCT.apply_release_package(
            second_clean_directory, temporary, first_release_id,
            expected_head_revision_id=None)
        clean_second = PRODUCT.apply_release_package(
            second_clean_directory, temporary, second_release_id,
            expected_head_revision_id=clean_first["body"]["active_head"][
                "artifact_id"])
        assert clean_second["body"]["active_head"]["artifact_id"] == (
            second_head_id)
        clean_view = PRODUCT.open_current_view(
            second_clean_directory,
            expected_head_revision_id=second_head_id)
        assert clean_view.snapshot == second_view.snapshot
        assert clean_view.records == second_view.records

        product_objects = os.path.join(
            product_directory, PRODUCT._OBJECT_DIRECTORY)
        for name in os.listdir(product_objects):
            with open(os.path.join(product_objects, name), "rb") as handle:
                raw = handle.read()
            assert all(poison not in raw for poison in poison_values)

    print(
        "solver_verifier_causal_product_current_view_extension_test: two "
        "independently rooted, fully verified rank-one F/R release packages "
        "with equal mathematical identities and distinct exact memberships "
        "extended one product to generation two; fresh reconstruction, "
        "lost-response recovery, idempotent retry, deterministic clean replay, "
        "and the external/KB source-value firewall pass")


if __name__ == "__main__":
    main()
