"""End-to-end controls for the exact source-blind post-freeze bridge."""

import copy
import os

import canonical_identity as CI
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


def main():
    _transport_mutation_controls()

    original_driver = BRIDGE.PROPOSAL._run_category_driver

    def forbidden_category_solver(*_args, **_kwargs):
        raise AssertionError(
            "post-freeze bridge invoked the category-coordinate solver")

    BRIDGE.PROPOSAL._run_category_driver = forbidden_category_solver
    try:
        frozen = BRIDGE.freeze_promoted_postfreeze_handoff()
        document = frozen["document"]
        body = document["body"]
        assert document["handoff_id"] == (
            "scalar-a1-postfreeze-handoff-sha256-"
            "038e0dca28d10e37686b04a3f525dbb8e73d760fab54f009836b8dfc91faef43")
        assert body["source_artifact_count"] == 18
        assert len(frozen["assignments"]) == 38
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
        assert verified["scalar_closure"].root["root_id"] != (
            verified["a1_closure"].root["root_id"])
        assert all(
            verified[field] is False
            for field in BRIDGE._FALSE_AUTHORITY_FIELDS)
    finally:
        BRIDGE.PROPOSAL._run_category_driver = original_driver

    print(
        "scalar_a1_source_blind_postfreeze_bridge_test: the replayed "
        "two-F/four-joint-FR source-blind tree crosses an exact serialized "
        "cat-only transport into ordinary proposal/verifier/CR-1, all six "
        "siblings verify, the unique pair-4 intersection closes, and every "
        "authority remains false")


if __name__ == "__main__":
    main()
