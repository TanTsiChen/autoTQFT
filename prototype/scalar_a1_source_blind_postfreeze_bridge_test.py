"""End-to-end controls for the exact source-blind post-freeze bridge."""

import copy
import os

import canonical_identity as CI
import scalar_a1_postfreeze_transport_verification_closure as TRANSPORT_CLOSURE
import scalar_a1_source_blind_postfreeze_bridge as BRIDGE


def _expect_rejected(operation, label):
    try:
        operation()
    except BRIDGE.ScalarA1PostfreezeBridgeRejected:
        return
    raise AssertionError(label + " was not rejected")


def _remint_handoff(document, assignments):
    changed = copy.deepcopy(document)
    changed["handoff_id"] = BRIDGE.HANDOFF_PREFIX + BRIDGE._sha256(
        CI.canonical_bytes([
            "autotqft-scalar-a1-postfreeze-handoff@v1",
            changed["body"],
        ]))
    changed_raw = CI.canonical_bytes(changed)
    changed_reference = BRIDGE.CONTRACT.artifact_reference(
        changed["handoff_id"], BRIDGE.HANDOFF_SCHEMA, changed_raw)
    changed_assignments = tuple(
        (changed_reference, changed_raw)
        if reference["artifact_schema"] == BRIDGE.HANDOFF_SCHEMA else
        (reference, raw)
        for reference, raw in assignments)
    return changed_raw, changed_assignments


def _transport_mutation_controls():
    release_root = os.path.join(
        BRIDGE.CROSSPATH.REPO,
        *BRIDGE.CROSSPATH.RELEASE_ROOT_RELATIVE.split("/"))
    n_raw = BRIDGE.CROSSPATH._file_bytes(
        os.path.join(release_root, "evidence", "category", "R2_001.json"),
        "bridge-test N input")
    f_raw = BRIDGE.CROSSPATH._file_bytes(
        os.path.join(
            release_root, "evidence", "category", "R2_001",
            "atlas_R2_001_2.json"),
        "bridge-test F source")
    source = BRIDGE._exact_spec(f_raw, "bridge-test F source")
    transported, transported_raw = BRIDGE._transport_spec(
        f_raw, n_raw, "fusion")
    assert transported["cat"] == ""
    assert source["cat"] != transported["cat"]
    assert all(
        source[field] == transported[field]
        for field in BRIDGE._SCIENCE_FIELDS)
    assert CI.canonical_bytes(transported) == transported_raw

    changed_n = BRIDGE._exact_spec(n_raw, "bridge-test N mutation")
    changed_n["N"][3][3] = 2
    changed_n_raw = CI.canonical_bytes(changed_n)
    _expect_rejected(
        lambda: BRIDGE._transport_spec(f_raw, changed_n_raw, "fusion"),
        "changed N parent")

    manifest_raw = BRIDGE.CROSSPATH._file_bytes(
        BRIDGE.CROSSPATH._repo_path(
            BRIDGE.CROSSPATH.REPO, BRIDGE.CROSSPATH.MANIFEST_RELATIVE),
        "bridge-test promoted manifest")
    manifest = BRIDGE._validate_promoted_manifest(manifest_raw)
    changed_manifest = copy.deepcopy(manifest)
    changed_manifest["phase_contract"][
        "comparison_starts_after_category_evidence_frozen"] = False
    _expect_rejected(
        lambda: BRIDGE._validate_promoted_manifest(
            CI.canonical_bytes(changed_manifest)),
        "changed promoted-manifest scientific phase contract")

    # Python considers True equal to integer 1.  Exact scientific JSON does
    # not: a boolean level must not pass an integer-valued manifest check.
    changed_manifest = copy.deepcopy(manifest)
    changed_manifest["symmetry_target"]["level"] = True
    _expect_rejected(
        lambda: BRIDGE._validate_promoted_manifest(
            CI.canonical_bytes(changed_manifest)),
        "boolean substituted for an exact integer level")


def main():
    _transport_mutation_controls()

    original_driver = BRIDGE.PROPOSAL._run_category_driver
    original_scalar_cr1 = BRIDGE.CR1.close_scalar_category_receipt_chain

    def forbidden_category_solver(*_args, **_kwargs):
        raise AssertionError(
            "post-freeze bridge invoked the category-coordinate solver")

    def forbidden_scalar_proposal_cr1(*_args, **_kwargs):
        raise AssertionError(
            "post-freeze transport was reinterpreted as a proposal CR-1")

    BRIDGE.PROPOSAL._run_category_driver = forbidden_category_solver
    BRIDGE.CR1.close_scalar_category_receipt_chain = (
        forbidden_scalar_proposal_cr1)
    try:
        frozen = BRIDGE.freeze_promoted_postfreeze_handoff()
        document = frozen["document"]
        body = document["body"]
        assert document["handoff_id"] == (
            "scalar-a1-postfreeze-handoff-sha256-"
            "364af0ddd2f90cd445e6ad8328252d1f7207e4d844d2e9dcb148f2a4c415c91d")
        assert body["source_artifact_count"] == 18
        assert len(frozen["assignments"]) == 36
        assert body["category_completeness"] == {
            "f_raw_solution_count": 2,
            "f_equivalence_orbit_count": 2,
            "joint_f_r_raw_solution_count": 4,
            "joint_f_r_equivalence_orbit_count": 4,
            "global_f_completeness_certified": True,
            "global_braided_completeness_certified": True,
        }
        assert len(body["fusion_presentations"]) == 2
        assert len(body["braided_presentations"]) == 4
        assert body["selected_intersection"]["pair_ordinal"] == 4
        fusion_transport = opened_transport = (
            BRIDGE._transport_batch_from_record(
                body["fusion_transport_batch"],
                BRIDGE._assignment_map(frozen["assignments"]), "fusion"))
        assert set(fusion_transport.presentation_ids) == {
            row["transport_artifact"]["artifact_id"]
            for row in body["fusion_presentations"]}
        assert all(
            not proposal_id.startswith("solver-proposal-sha256-")
            for proposal_id in fusion_transport.presentation_ids)
        transport_body = opened_transport.batch["body"]
        assert transport_body["producer_invocation_claimed"] is False
        assert transport_body["producer_normal_return_claimed"] is False
        assert transport_body[
            "raw_engine_candidate_accounting_claimed"] is False
        assert "execution_outcome" not in transport_body
        assert "raw_engine_candidates_seen" not in transport_body

        # Reopen only from the serialized handoff and exact assignments.
        opened = BRIDGE.open_postfreeze_handoff(
            frozen["raw"], tuple(frozen["assignments"]))
        assert opened["document"] == document

        omitted = tuple(
            row for row in frozen["assignments"]
            if row[0]["artifact_id"] !=
                body["category_result_source"]["artifact_id"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(frozen["raw"], omitted),
            "omitted source artifact")

        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                frozen["raw"],
                tuple(frozen["assignments"]) + (frozen["assignments"][0],)),
            "identical duplicate assignment")

        omitted_manifest = tuple(
            row for row in frozen["assignments"]
            if row[0]["artifact_id"] !=
                body["source_manifest"]["artifact_id"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                frozen["raw"], omitted_manifest),
            "omitted promoted manifest")

        changed = copy.deepcopy(document)
        changed["body"]["checks"][
            "all_f_and_joint_fr_siblings_retained"] = False
        changed_raw, changed_assignments = _remint_handoff(
            changed, frozen["assignments"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                changed_raw, changed_assignments),
            "self-consistent false completeness flag")

        changed = copy.deepcopy(document)
        changed["body"]["fusion_presentations"][0][
            "f_equivalence_orbit"] = 999
        changed_raw, changed_assignments = _remint_handoff(
            changed, frozen["assignments"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                changed_raw, changed_assignments),
            "self-consistent false F orbit metadata")

        changed = copy.deepcopy(document)
        changed["body"]["fusion_presentations"][0]["f_k"] = True
        changed_raw, changed_assignments = _remint_handoff(
            changed, frozen["assignments"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                changed_raw, changed_assignments),
            "boolean substituted for an exact F ordinal")

        changed = copy.deepcopy(document)
        changed["body"]["braided_presentations"][0][
            "terminal_verdict"] = "PROVED"
        changed_raw, changed_assignments = _remint_handoff(
            changed, frozen["assignments"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                changed_raw, changed_assignments),
            "self-consistent false R verdict metadata")

        changed = copy.deepcopy(document)
        changed["body"]["braided_presentations"][0][
            "source_cat"] = "forged-route-label"
        changed_raw, changed_assignments = _remint_handoff(
            changed, frozen["assignments"])
        _expect_rejected(
            lambda: BRIDGE.open_postfreeze_handoff(
                changed_raw, changed_assignments),
            "self-consistent false R source-cat metadata")

        verified = BRIDGE.verify_postfreeze_handoff(
            frozen["raw"], tuple(frozen["assignments"]))
        assert verified["selected_pair_ordinal"] == 4
        assert verified["all_f_sibling_receipts_proved"] is True
        assert verified["all_joint_fr_sibling_receipts_proved"] is True
        assert verified["category_solver_invoked_by_bridge"] is False
        assert verified[
            "category_producer_normal_return_claimed_by_bridge"] is False
        assert verified["scalar_proposal_cr1_integrated"] is False
        summary = verified[
            "scalar_transport_verification_summary"]["document"]["body"]
        assert summary["producer_invocation_claimed"] is False
        assert summary["producer_normal_return_claimed"] is False
        assert summary["raw_engine_candidate_accounting_claimed"] is False
        assert summary["proposal_cr1_integration_claimed"] is False
        assert len(summary["fusion_receipts"]) == 2
        assert len(summary["braiding_receipts"]) == 4
        transport_closure = (
            TRANSPORT_CLOSURE.close_verified_transport_handoff(
                frozen, verified))
        transport_resolved = transport_closure.fresh_resolve()
        assert transport_closure.root == verified[
            "scalar_transport_verification_summary"]["document"]
        assert transport_resolved.root_ids == (
            transport_closure.root["summary_id"],)
        assert len(transport_resolved.artifact_ids) == 89
        assert transport_resolved.manifest["body"][
            "dependency_occurrence_count"] == 296
        assert transport_closure.scientific_authority is False
        assert transport_closure.producer_causality_authority is False
        assert transport_closure.category_algebra_evaluations_during_closure == 0
        assert verified["a1_closure"].root["root_id"]
        assert all(
            verified[field] is False
            for field in BRIDGE._FALSE_AUTHORITY_FIELDS)
    finally:
        BRIDGE.PROPOSAL._run_category_driver = original_driver
        BRIDGE.CR1.close_scalar_category_receipt_chain = original_scalar_cr1

    print(
        "scalar_a1_source_blind_postfreeze_bridge_test: the replayed "
        "two-F/four-joint-FR source-blind tree crosses an exact serialized "
        "cat-only no-producer transport into the closed-object verifier, all "
        "six siblings verify and close with their complete typed source and "
        "receipt occurrences, the unique pair-4 intersection is retained, "
        "proposal CR-1 reinterpretation is forbidden, and every authority "
        "remains false")


if __name__ == "__main__":
    main()
