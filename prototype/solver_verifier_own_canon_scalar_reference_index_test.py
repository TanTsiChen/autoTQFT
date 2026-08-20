#!/usr/bin/env python3
"""Focused/adversarial checks for current-v2 F/R reference indexing."""

import copy
import os
import tempfile

import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_own_canon_scalar_reference_index as INDEX


def _must_fail(action, expected=INDEX.OwnCanonReferenceIndexRejected):
    try:
        action()
    except expected as exc:
        if type(exc) is expected:
            return
        raise AssertionError("reference index collapsed an error subtype")
    raise AssertionError("reference index accepted an off-contract mutation")


def _focused_sources(plan):
    parent_ids = {"SOLVED:R1_001/1", "SOLVED:R2_001/1"}
    parents = tuple(
        row for row in plan._parents
        if row["source_f_entry"]["entry_id"] in parent_ids)
    parent_actions = {row["parent_action_id"] for row in parents}
    children = tuple(
        row for row in plan._children
        if row["parent_action_id"] in parent_actions and
        row["planned_action"] == "CURRENT_C5_THEN_R_SP2")
    assert len(parents) == len(parent_ids)
    assert children
    return parents, children


def _remint(document):
    document["index_id"] = INDEX._index_id(document["body"])
    return document


def _operational_document(plan, sources, selected_file_binding):
    """Build a valid terminal full-scope document without exact execution."""
    parents, children = sources
    parent_evidence = {
        row["parent_action_id"]: INDEX._base_parent(row) for row in parents}
    child_evidence = {
        row["child_action_id"]: INDEX._base_child(row) for row in children}
    for source in parents:
        if source["planned_action"] != "CURRENT_C4_THEN_F_SP2":
            continue
        row = parent_evidence[source["parent_action_id"]]
        row["execution_state"] = "C4_OPERATIONALLY_UNAVAILABLE"
        row["reference_disposition"] = INDEX.OPERATIONAL
        row["reason_code"] = "CURRENT_C4_OPERATIONALLY_UNAVAILABLE"
    for source in children:
        if source["planned_action"] != "CURRENT_C5_THEN_R_SP2":
            continue
        row = child_evidence[source["child_action_id"]]
        row["execution_state"] = "PARENT_C4_OPERATIONALLY_UNAVAILABLE"
        row["pair_disposition"] = INDEX.OPERATIONAL
        row["reason_code"] = "PARENT_C4_OPERATIONALLY_UNAVAILABLE"
    telemetry = {
        "verifier_session_count": 1,
        "c4_batch_request_count": 1,
        "c4_parent_item_count": sum(
            row["planned_action"] == "CURRENT_C4_THEN_F_SP2"
            for row in parents),
        "c5_batch_request_count": 0,
        "c5_child_item_count": 0,
        "c5_parent_load_count": 0,
        "parent_c4_rerun_per_child_count": 0,
        "identity_batch_request_count": 0,
        "identity_process_launch_attempt_count": 0,
        "identity_process_completed_count": 0,
        "identity_n_domain_count": 0,
        "identity_f_item_count": 0,
        "identity_r_item_count": 0,
    }
    document = INDEX._build_document(
        plan, parents, children, parent_evidence, child_evidence, telemetry,
        selected_file_binding,
        live_source_revalidated_at_build_start=True)
    INDEX._validate_index_document(
        document, plan, _already_validated_sources=(parents, children),
        _already_validated_selected_file_binding=selected_file_binding)
    return document, parents, children


def _reject_reminted(
        document, plan, sources, selected_file_binding, mutate):
    forged = copy.deepcopy(document)
    mutate(forged["body"])
    _remint(forged)
    _must_fail(lambda: INDEX._validate_index_document(
        forged, plan, _already_validated_sources=sources,
        _already_validated_selected_file_binding=selected_file_binding))


def _wrong_plan_nonpositive_receipt(receipt, outcome):
    body = copy.deepcopy(receipt["body"])
    body["predicate_plan"][-1]["proposition"] = (
        "generic-content-valid-but-wrong-lane-proposition@v1")
    body["execution_trace"][-1]["outcome"] = outcome
    body["outcome"] = outcome
    body["reuse_key"] = CONTRACT.verification_reuse_key(body)
    document = CONTRACT._mint_document(CONTRACT.RECEIPT_SCHEMA, body)
    CONTRACT.validate_verification_receipt(document)
    return document


def main():
    plan = INDEX.plan_current_reference_index()
    validated_sources = INDEX._validate_live_plan(plan)
    selected_file_snapshot = INDEX._capture_selected_file_snapshot()
    selected_file_binding = selected_file_snapshot["selected_file_binding"]
    for omitted in (
            "prototype/jl/src/Spine.jl",
            "prototype/jl/src/GaugeClasses.jl"):
        incomplete = copy.deepcopy(selected_file_snapshot)
        incomplete["julia_runtime_files"] = tuple(
            row for row in incomplete["julia_runtime_files"]
            if row[0] != omitted)
        with tempfile.TemporaryDirectory(
                prefix="autotqft-focused-julia-snapshot-") as temporary:
            _must_fail(lambda incomplete=incomplete, temporary=temporary:
                       INDEX._materialize_julia_snapshot(
                           incomplete, os.path.realpath(temporary)))
    body = plan.document["body"]
    counts = body["record_counts"]

    # Counts are derived here, not frozen as this focused control's claim.
    assert counts["complete_occurrence_count"] == (
        counts["object_tree_occurrence_count"] +
        counts["positive_witness_occurrence_count"])
    assert counts["current_v2_count"] == (
        counts["current_v2_f_parent_count"] +
        counts["current_v2_r_child_count"] +
        counts["current_v2_source_negative_assertion_count"])
    assert len(body["parent_actions"]) == counts[
        "current_v2_f_parent_count"]
    assert len(body["child_actions"]) == counts[
        "current_v2_r_child_count"]
    assert [row["tree_ordinal"] for row in body[
        "object_tree_membership"]] == list(range(
            counts["object_tree_occurrence_count"]))
    assert [row["occurrence_ordinal"] for row in body[
        "complete_occurrence_membership"]] == list(range(
            counts["complete_occurrence_count"]))
    v1_occurrences = [
        row for row in body["object_tree_membership"]
        if row["lane_action"] == "V1_OUTSIDE_CURRENT_LANE"]
    assert len(v1_occurrences) == counts["v1_outside_lane_count"]
    assert len({row["tree_ordinal"] for row in v1_occurrences}) == len(
        v1_occurrences)
    assert len({row["source"]["repo_file"] for row in v1_occurrences}) == len(
        v1_occurrences)
    first_v1_path = os.path.join(
        INDEX._REPO, *v1_occurrences[0]["source"]["repo_file"].split("/"))
    with open(first_v1_path, "rb") as handle:
        first_v1 = INDEX.CANDIDATE._load_json_bytes(
            handle.read(), "focused v1 envelope", allow_float=True)
    malformed_v1 = copy.deepcopy(first_v1)
    malformed_v1.pop("id")
    _must_fail(lambda: INDEX._validate_entry_envelope(malformed_v1))
    witness_ids = [
        row["witness_occurrence_id"]
        for row in body["positive_witness_occurrences"]]
    assert len(set(witness_ids)) == len(witness_ids)
    assert all(value.startswith(
        "own-canon-v2-positive-witness-occurrence-sha256:")
        for value in witness_ids)

    assert all(
        row["source_assertion_kind"] == "SOURCE_NEGATIVE_ASSERTION" and
        row["source_assertion_state"] ==
            "SOURCE_NEGATIVE_ASSERTION_UNADJUDICATED_IN_THIS_INDEX" and
        row["mathematical_negative_established"] is False and
        row["record_disposition_authority"] is False
        for row in body["source_negative_assertions"])
    assert all(
        row["missing_r_child_negative_inference"] is False
        for row in [INDEX._base_parent(source) for source in plan._parents])
    assert any(
        row["r_child_source_state"] ==
            "SOURCE_ABSENT_NO_NEGATIVE_INFERENCE"
        for row in body["parent_actions"])

    try:
        copy.copy(plan)
    except TypeError:
        pass
    else:
        raise AssertionError("process-local plan was copied")
    stale = plan.document
    stale["body"]["object_tree_membership"][0]["source"]["sha256"] = "0" * 64
    stale["plan_id"] = INDEX._plan_id(stale["body"])
    forged = INDEX.OwnCanonReferenceIndexPlan(
        stale, plan._parents, plan._children,
        _factory_token=INDEX._PLAN_FACTORY)
    _must_fail(lambda: INDEX._validate_live_plan(forged))

    assert INDEX._outcome_disposition("DISPROVED") == (INDEX.REJECTED, True)
    assert INDEX._outcome_disposition("UNRESOLVED") == (
        INDEX.TYPED_UNRESOLVED, False)
    assert INDEX._outcome_disposition("IMPLEMENTATION_FAILURE") == (
        INDEX.OPERATIONAL, False)

    operational, parents_all, children_all = _operational_document(
        plan, validated_sources, selected_file_binding)
    sources = (parents_all, children_all)
    assert operational["body"][
        "selected_file_snapshot_captured_before_execution"] is True
    assert operational["body"][
        "python_loaded_code_equals_selected_file_snapshot_claimed"] is False
    assert operational["body"][
        "single_commit_or_coherent_repository_snapshot_claimed"] is False
    assert operational["body"][
        "julia_identity_repo_sources_read_from_captured_snapshot"] is True
    assert operational["body"][
        "c4_c5_worker_receipts_retain_own_runtime_bindings"] is True
    exact_parent_index = next(
        index for index, row in enumerate(parents_all)
        if row["planned_action"] == "CURRENT_C4_THEN_F_SP2")
    exact_child_index = next(
        index for index, row in enumerate(children_all)
        if row["planned_action"] == "CURRENT_C5_THEN_R_SP2")

    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["parent_actions"][exact_parent_index][
            "source_f_entry"].__setitem__("sha256", "0" * 64))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["parent_actions"][exact_parent_index].__setitem__(
            "identity_kernel", {"forged": True}))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["parent_actions"][exact_parent_index].__setitem__(
            "semantic_subject", {"forged": True}))
    for field in (
            "identity_kernel", "fusion_semantic_parent", "semantic_subject"):
        _reject_reminted(
            operational, plan, sources, selected_file_binding,
            lambda result, field=field: result["child_actions"][
                exact_child_index].__setitem__(field, {"forged": True}))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["parent_actions"][exact_parent_index].__setitem__(
            "fusion_receipt", {"forged": True}))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["child_actions"][exact_child_index].__setitem__(
            "braided_receipt", {"forged": True}))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["parent_disposition_counts"].__setitem__(
            INDEX.EXACT_SUPPORTED, False))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["child_disposition_counts"].__setitem__(
            INDEX.EXACT_SUPPORTED, False))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result["selected_file_snapshot"]["files"][0].__setitem__(
            "sha256", "0" * 64))
    _reject_reminted(
        operational, plan, sources, selected_file_binding,
        lambda result: result.__setitem__(
            "live_source_revalidated_at_build_start", False))
    for field in (
            "python_loaded_code_equals_selected_file_snapshot_claimed",
            "single_commit_or_coherent_repository_snapshot_claimed"):
        _reject_reminted(
            operational, plan, sources, selected_file_binding,
            lambda result, field=field: result.__setitem__(field, True))
    for field in (
            "selected_file_snapshot_captured_before_execution",
            "julia_identity_repo_sources_read_from_captured_snapshot",
            "c4_c5_worker_receipts_retain_own_runtime_bindings"):
        _reject_reminted(
            operational, plan, sources, selected_file_binding,
            lambda result, field=field: result.__setitem__(field, False))

    exception_child_source = next(
        row for row in children_all
        if row["planned_action"] == "CURRENT_C5_THEN_R_SP2")
    exception_parent_source = next(
        row for row in parents_all
        if row["parent_action_id"] ==
            exception_child_source["parent_action_id"])
    exception_children = tuple(
        row for row in children_all
        if row["planned_action"] == "CURRENT_C5_THEN_R_SP2" and
        row["parent_action_id"] ==
            exception_parent_source["parent_action_id"])
    fake_session = object.__new__(
        CAMPAIGN.LocalVerificationCampaignSession)
    original_primary_batch = (
        CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch)

    def reject_primary_request(_session, _items):
        raise CAMPAIGN.LocalVerificationCampaignRejected(
            "focused malformed request/worker protocol control")

    CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch = (
        reject_primary_request)
    try:
        failed_parents, failed_children, _telemetry = INDEX._execute(
            (exception_parent_source,), exception_children, fake_session,
            None, selected_file_snapshot)
    finally:
        CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch = (
            original_primary_batch)
    failed_parent = failed_parents[
        exception_parent_source["parent_action_id"]]
    assert failed_parent["reference_disposition"] == INDEX.OPERATIONAL
    assert failed_parent["execution_state"] == (
        "C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
    assert failed_parent["scientific_refutation_established"] is False
    assert all(
        row["pair_disposition"] == INDEX.OPERATIONAL and
        row["execution_state"] ==
            "PARENT_C4_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE" and
        row["scientific_pair_refutation_established"] is False
        for row in failed_children.values())

    expected_items = [("focused-item", "F")]
    expected_diagnostics = {
        "n_domain_count": 1,
        "orbit_context_construction_count": 1,
        "fusion_identity_evaluation_count": 1,
        "braided_identity_evaluation_count": 0,
        "one_process_for_complete_batch": True,
        "n_context_reused_within_group": True,
        "local_category_algebra_recomputed": False,
        "pairwise_comparison_computed": False,
        "catalogue_loaded": False,
    }
    identity_envelope = {
        "schema": INDEX.IDENTITY_BATCH_SCHEMA,
        "item_ids": ["focused-item"],
        "item_count": True,
        "result_count": 1,
        "results": [{}],
        "diagnostics": copy.deepcopy(expected_diagnostics),
    }
    _must_fail(
        lambda: INDEX._validate_identity_batch_envelope(
            identity_envelope, expected_items, expected_diagnostics),
        INDEX.OwnCanonReferenceIndexUnavailable)
    identity_envelope["item_count"] = 1
    identity_envelope["diagnostics"]["n_domain_count"] = True
    _must_fail(
        lambda: INDEX._validate_identity_batch_envelope(
            identity_envelope, expected_items, expected_diagnostics),
        INDEX.OwnCanonReferenceIndexUnavailable)

    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_own_canon_scalar_reference_index_test: "
            "source/accounting/adversarial checks PASS; exact runtime "
            "unavailable, so no C4/C5/SP2 verdict")
        return

    parents, children = _focused_sources(plan)
    with CAMPAIGN.LocalVerificationCampaignSession() as verifier:
        parent_evidence, child_evidence, telemetry = INDEX._execute(
            parents, children, verifier, os.environ,
            selected_file_snapshot)
    assert telemetry["c4_batch_request_count"] == 1
    assert telemetry["c4_parent_item_count"] == len(parents)
    assert telemetry["c5_batch_request_count"] == len(parents)
    assert telemetry["c5_parent_load_count"] == len(parents)
    assert telemetry["c5_child_item_count"] == len(children)
    assert telemetry["parent_c4_rerun_per_child_count"] == 0
    assert telemetry["identity_batch_request_count"] == 1
    assert telemetry["identity_process_launch_attempt_count"] == 1
    assert telemetry["identity_process_completed_count"] == 1
    assert telemetry["identity_f_item_count"] == len(parents)
    assert telemetry["identity_r_item_count"] == len(children)
    assert all(
        row["reference_disposition"] == INDEX.EXACT_SUPPORTED
        for row in parent_evidence.values())
    assert all(
        row["pair_disposition"] == INDEX.EXACT_SUPPORTED
        for row in child_evidence.values())
    for row in child_evidence.values():
        parent_row = parent_evidence[row["parent_action_id"]]
        INDEX._validate_exact_r_parent_join(row, parent_row)
        crossed_parent = copy.deepcopy(parent_row)
        crossed_parent["semantic_subject"] = copy.deepcopy(
            row["semantic_subject"])
        _must_fail(lambda row=row, crossed_parent=crossed_parent:
                   INDEX._validate_exact_r_parent_join(
                       row, crossed_parent))

    # Equal identities retain both source occurrences rather than overwriting
    # by identity ID.
    first_parent = copy.deepcopy(next(iter(parent_evidence.values())))
    repeated = copy.deepcopy(first_parent)
    repeated["parent_action_id"] += "-second-occurrence"
    bucket, = INDEX._identity_buckets(
        [first_parent, repeated], "reference_disposition", "parent_action_id")
    assert bucket["occurrence_action_ids"] == [
        first_parent["parent_action_id"], repeated["parent_action_id"]]

    first_child = copy.deepcopy(next(iter(child_evidence.values())))
    repeated_child = copy.deepcopy(first_child)
    repeated_child["child_action_id"] += "-second-occurrence"
    repeated_child["pair_occurrence_id"] += "-second-occurrence"
    lookup_document = copy.deepcopy(operational)
    lookup_document["body"]["parent_actions"] = [first_parent, repeated]
    lookup_document["body"]["child_actions"] = [
        first_child, repeated_child]
    lookup_index = INDEX.OwnCanonReferenceIndex(
        lookup_document, _factory_token=INDEX._INDEX_FACTORY)
    fusion_identity = copy.deepcopy(first_parent["semantic_subject"])
    braided_identity = copy.deepcopy(first_child["semantic_subject"])
    object.__setattr__(lookup_index, "_raw", b"not-a-readable-index-document")
    fusion_matches = lookup_index.lookup_exact_identity(
        fusion_identity, level="F")
    braided_matches = lookup_index.lookup_exact_identity(
        braided_identity, level="R")
    assert [row["parent_action_id"] for row in fusion_matches] == [
        first_parent["parent_action_id"], repeated["parent_action_id"]]
    assert [row["child_action_id"] for row in braided_matches] == [
        first_child["child_action_id"], repeated_child["child_action_id"]]
    try:
        lookup_index._fusion_lookup[fusion_identity["id"]] = ()
    except TypeError:
        pass
    else:
        raise AssertionError("exact identity lookup cache was mutable")

    # A valid C4 receipt with no C5 receipt is a legal operational branch;
    # neither a braided receipt nor an SP2 kernel may be grafted onto it.
    target_parent_action = first_child["parent_action_id"]
    target_parent = parent_evidence[target_parent_action]
    parent_index = next(
        index for index, row in enumerate(parents_all)
        if row["parent_action_id"] == target_parent_action)
    child_indices = [
        index for index, row in enumerate(children_all)
        if row["parent_action_id"] == target_parent_action and
        row["planned_action"] == "CURRENT_C5_THEN_R_SP2"]
    target_child_index = next(
        index for index in child_indices
        if children_all[index]["child_action_id"] ==
            first_child["child_action_id"])
    f_only = copy.deepcopy(operational)
    f_parent_row = f_only["body"]["parent_actions"][parent_index]
    f_parent_row["fusion_receipt"] = copy.deepcopy(
        target_parent["fusion_receipt"])
    f_parent_row["execution_state"] = "C4_PROVED_F_SP2_OPERATIONAL"
    f_parent_row["reference_disposition"] = INDEX.OPERATIONAL
    f_parent_row["reason_code"] = "F_SP2_OPERATIONALLY_UNAVAILABLE"
    for index in child_indices:
        child_row = f_only["body"]["child_actions"][index]
        child_row["fusion_receipt"] = copy.deepcopy(
            target_parent["fusion_receipt"])
        child_row["execution_state"] = "C5_OPERATIONALLY_UNAVAILABLE"
        child_row["pair_disposition"] = INDEX.OPERATIONAL
        child_row["reason_code"] = "CURRENT_C5_OPERATIONALLY_UNAVAILABLE"
    topology = f_only["body"]["execution_topology"]
    topology["c5_batch_request_count"] = 1
    topology["c5_child_item_count"] = len(child_indices)
    topology["c5_parent_load_count"] = 1
    topology["identity_batch_request_count"] = 1
    topology["identity_process_launch_attempt_count"] = 1
    topology["identity_n_domain_count"] = 1
    topology["identity_f_item_count"] = 1
    _remint(f_only)
    INDEX._validate_index_document(
        f_only, plan, _already_validated_sources=sources,
        _already_validated_selected_file_binding=selected_file_binding)

    c5_protocol = copy.deepcopy(f_only)
    for index in child_indices:
        child_row = c5_protocol["body"]["child_actions"][index]
        child_row["execution_state"] = (
            "C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
        child_row["reason_code"] = (
            "CURRENT_C5_REQUEST_OR_WORKER_PROTOCOL_UNAVAILABLE")
        assert child_row["scientific_pair_refutation_established"] is False
    _remint(c5_protocol)
    INDEX._validate_index_document(
        c5_protocol, plan, _already_validated_sources=sources,
        _already_validated_selected_file_binding=selected_file_binding)

    component_disagreement = copy.deepcopy(f_only)
    component_parent = component_disagreement["body"][
        "parent_actions"][parent_index]
    component_parent["execution_state"] = "F_SP2_COMPONENT_DISAGREEMENT"
    component_parent["reason_code"] = "F_SP2_COMPONENT_DISAGREEMENT"
    assert component_parent["reference_disposition"] == INDEX.OPERATIONAL
    assert component_parent["scientific_refutation_established"] is False
    component_child = component_disagreement["body"][
        "child_actions"][target_child_index]
    component_child["braided_receipt"] = copy.deepcopy(
        first_child["braided_receipt"])
    component_child["execution_state"] = "R_SP2_COMPONENT_DISAGREEMENT"
    component_child["reason_code"] = "R_SP2_COMPONENT_DISAGREEMENT"
    assert component_child["pair_disposition"] == INDEX.OPERATIONAL
    assert component_child["scientific_pair_refutation_established"] is False
    component_disagreement["body"]["execution_topology"][
        "identity_r_item_count"] = 1
    _remint(component_disagreement)
    INDEX._validate_index_document(
        component_disagreement, plan, _already_validated_sources=sources,
        _already_validated_selected_file_binding=selected_file_binding)

    rejected_component = copy.deepcopy(component_disagreement)
    rejected_component["body"]["parent_actions"][parent_index][
        "reference_disposition"] = INDEX.REJECTED
    rejected_component["body"]["parent_disposition_counts"][
        INDEX.OPERATIONAL] -= 1
    rejected_component["body"]["parent_disposition_counts"][
        INDEX.REJECTED] += 1
    _remint(rejected_component)
    _must_fail(lambda: INDEX._validate_index_document(
        rejected_component, plan, _already_validated_sources=sources,
        _already_validated_selected_file_binding=selected_file_binding))

    _reject_reminted(
        f_only, plan, sources, selected_file_binding,
        lambda result: result["child_actions"][
            target_child_index].__setitem__(
                "identity_kernel", copy.deepcopy(first_child[
                    "identity_kernel"])))
    _reject_reminted(
        f_only, plan, sources, selected_file_binding,
        lambda result: result["child_actions"][
            target_child_index].__setitem__(
                "braided_receipt", copy.deepcopy(first_child[
                    "braided_receipt"])))

    def inject_wrong_nonpositive(result, outcome):
        receipt = _wrong_plan_nonpositive_receipt(
            target_parent["fusion_receipt"], outcome)
        disposition, refutation = INDEX._outcome_disposition(outcome)
        parent_row = result["parent_actions"][parent_index]
        parent_row["fusion_receipt"] = receipt
        parent_row["execution_state"] = "C4_" + outcome
        parent_row["reference_disposition"] = disposition
        parent_row["reason_code"] = "CURRENT_C4_" + outcome
        parent_row["scientific_refutation_established"] = refutation
        result["parent_disposition_counts"][INDEX.OPERATIONAL] -= 1
        result["parent_disposition_counts"][disposition] += 1
        for index in child_indices:
            child_row = result["child_actions"][index]
            child_row["fusion_receipt"] = copy.deepcopy(receipt)
            child_row["execution_state"] = "PARENT_C4_" + outcome
            child_row["pair_disposition"] = disposition
            child_row["reason_code"] = "PARENT_C4_" + outcome
            child_row["scientific_pair_refutation_established"] = refutation
        result["child_disposition_counts"][INDEX.OPERATIONAL] -= len(
            child_indices)
        result["child_disposition_counts"][disposition] += len(child_indices)

    for outcome in ("DISPROVED", "UNRESOLVED"):
        _reject_reminted(
            operational, plan, sources, selected_file_binding,
            lambda result, outcome=outcome: inject_wrong_nonpositive(
                result, outcome))

    def inject_wrong_child_nonpositive(result, outcome):
        receipt = _wrong_plan_nonpositive_receipt(
            first_child["braided_receipt"], outcome)
        disposition, refutation = INDEX._outcome_disposition(outcome)
        child_row = result["child_actions"][target_child_index]
        child_row["braided_receipt"] = receipt
        child_row["execution_state"] = "C5_" + outcome
        child_row["pair_disposition"] = disposition
        child_row["reason_code"] = "CURRENT_C5_" + outcome
        child_row["scientific_pair_refutation_established"] = refutation
        result["child_disposition_counts"][INDEX.OPERATIONAL] -= 1
        result["child_disposition_counts"][disposition] += 1

    for outcome in ("DISPROVED", "UNRESOLVED"):
        _reject_reminted(
            f_only, plan, sources, selected_file_binding,
            lambda result, outcome=outcome: inject_wrong_child_nonpositive(
                result, outcome))

    print(
        "solver_verifier_own_canon_scalar_reference_index_test: complete "
        "source accounting and adversarial typing PASS; two distinct F "
        "parents used one C4 batch, their children used one C5 batch per "
        "parent, and one N-grouped ScalarOrbitIdentity process computed all "
        "focused F/R identities without C4 reruns")


if __name__ == "__main__":
    main()
