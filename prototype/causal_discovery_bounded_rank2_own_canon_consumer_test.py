#!/usr/bin/env python3
"""Focused/adversarial checks for the bounded-rank2 own-canon successor."""

import copy
import json
import os
import tempfile

import canonical_identity as CI
import causal_discovery_bounded_rank2_own_canon_consumer as CONSUMER
import causal_discovery_bounded_rank2_pilot as PILOT
import solver_verifier_own_canon_reference_scope as SCOPE
import solver_verifier_own_canon_scalar_reference_index as INDEX


def _must_fail(action, expected):
    try:
        action()
    except expected as exc:
        if type(exc) is expected:
            return
        raise AssertionError("successor collapsed an error subtype")
    raise AssertionError("successor accepted an off-contract mutation")


def _operational_document(plan, sources, selected_file_binding):
    """One valid full-plan index document with no exact-supported rows."""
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
    return document


def _signature(marker=0):
    return CI.canonical_json({
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [],
        "saturated_kernel_basis": [],
        "invariant_vector": [] if marker == 0 else [marker],
    })


def _r_identity(cohort_ring, marker=0):
    coordinates = PILOT.SURVIVOR.COORDINATES._logical_coordinates(
        cohort_ring["input_spec"], include_r=True)
    n_payload = coordinates["N"]["payload"]
    return PILOT.SURVIVOR.K2.mint_spine_identity(
        "R", n_payload["basis_labels"], n_payload["unit_label"],
        PILOT.SURVIVOR._sparse_n(n_payload),
        canonical_f_orbit_signature=_signature(),
        canonical_joint_fr_orbit_signature=_signature(marker))


def _fake_pilot(identities):
    rows = []
    for ordinal, identity in enumerate(identities, start=1):
        rows.append({
            "survivor_locator": {
                "survivor_ordinal": ordinal,
                "cohort_ordinal": 1,
                "ring_id": "R1_001",
                "parent_verification_ordinal": 1,
                "braiding_attempt_ordinal": 1,
                "child_verification_ordinal": ordinal,
                "parent_receipt_id": "synthetic-parent-%d" % ordinal,
                "child_receipt_id": "synthetic-child-%d" % ordinal,
            },
            "survivor_identity_result": {
                "body": {"semantic_subject": copy.deepcopy(identity)}},
            "own_canon_status": "PENDING_NOT_EVALUATED",
        })
    return {
        "schema": PILOT.RESULT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": (
            "causal-discovery-bounded-rank2-result-sha256-" + "1" * 64),
        "body": {"identity_occurrences": rows},
    }


def _synthetic_scope(operational, plan, matched_identity):
    exact_rows = []
    for ordinal in (1, 2):
        row = {
            "child_ordinal": ordinal - 1,
            "child_action_id": "synthetic-child-action-%d" % ordinal,
            "pair_occurrence_id": "synthetic-pair-occurrence-%d" % ordinal,
            "parent_action_id": "synthetic-parent-action",
            "source_f_entry": {
                "schema": "scientific-artifact-reference@v1",
                "artifact_id": "synthetic-f-entry-%d" % ordinal,
                "artifact_schema": "kb-entry@v2",
                "media_type": "application/json",
                "byte_count": 1,
                "sha256": "%064x" % ordinal,
            },
            "source_r_entry": {
                "schema": "scientific-artifact-reference@v1",
                "artifact_id": "synthetic-r-entry-%d" % ordinal,
                "artifact_schema": "kb-entry@v2",
                "media_type": "application/json",
                "byte_count": 1,
                "sha256": "%064x" % (ordinal + 2),
            },
            "pair_disposition": INDEX.EXACT_SUPPORTED,
            "semantic_subject": copy.deepcopy(matched_identity),
        }
        exact_rows.append(row)
    fake_index_document = copy.deepcopy(operational)
    fake_index_document["body"]["child_actions"] = exact_rows
    fake_index = INDEX.OwnCanonReferenceIndex(
        fake_index_document, _factory_token=INDEX._INDEX_FACTORY)
    scope_document = SCOPE._document(
        plan.document, fake_index_document, SCOPE.REPO)
    return SCOPE._nonproduction_injected_scope(
        fake_index, scope_document,
        _token=SCOPE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)


def _remint_result(document):
    changed = copy.deepcopy(document)
    changed["result_id"] = CONSUMER._result_id(changed["body"])
    return changed


def main():
    plan = INDEX.plan_current_reference_index()
    sources = INDEX._validate_live_plan(plan)
    selected = INDEX._capture_selected_file_snapshot()[
        "selected_file_binding"]
    operational = _operational_document(plan, sources, selected)
    operational_index = INDEX.OwnCanonReferenceIndex(
        operational, _factory_token=INDEX._INDEX_FACTORY)

    cohort = PILOT.load_cohort()
    matched_identity = _r_identity(cohort["rings"][0])
    pending_identity = _r_identity(cohort["rings"][0], marker=1)
    assert matched_identity["id"] != pending_identity["id"]

    # Public freeze/reopen consumes an existing index.  Forbid every builder
    # and exact execution entry while the persisted scope is exercised.
    original_build = INDEX.build_current_reference_index
    original_execute = INDEX._execute

    def forbidden(*_arguments, **_keywords):
        raise AssertionError("scope reopen rebuilt or executed the index")

    INDEX.build_current_reference_index = forbidden
    INDEX._execute = forbidden
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-own-canon-reference-scope-focused-") as root:
            _must_fail(
                lambda: SCOPE._guard_new_file(
                    os.path.join(SCOPE.REPO, "kb", "forbidden-scope.json"),
                    SCOPE.REPO),
                SCOPE.OwnCanonReferenceScopeRejected)
            wrong_repo_path = os.path.join(root, "wrong-repo-scope.json")
            _must_fail(
                lambda: SCOPE.freeze_reference_scope(
                    plan, operational_index, output_path=wrong_repo_path,
                    repo=root),
                SCOPE.OwnCanonReferenceScopeRejected)
            assert not os.path.lexists(wrong_repo_path)
            stale_document = plan.document
            stale_document["body"]["object_tree_membership"][0]["source"][
                "sha256"] = "0" * 64
            stale_document["plan_id"] = INDEX._plan_id(
                stale_document["body"])
            stale_plan = INDEX.OwnCanonReferenceIndexPlan(
                stale_document, plan._parents, plan._children,
                _factory_token=INDEX._PLAN_FACTORY)
            rejected_path = os.path.join(root, "must-not-be-written.json")
            _must_fail(
                lambda: SCOPE.freeze_reference_scope(
                    stale_plan, operational_index,
                    output_path=rejected_path),
                SCOPE.OwnCanonReferenceScopeRejected)
            assert not os.path.lexists(rejected_path)

            scope_path = os.path.join(root, SCOPE.SCOPE_FILE)
            frozen_scope = SCOPE.freeze_reference_scope(
                plan, operational_index, output_path=scope_path)
            assert frozen_scope.lookup_exact_identity(
                matched_identity, level="R") == ()
            reopened_scope = SCOPE.reopen_reference_scope(scope_path)
            assert reopened_scope.document == frozen_scope.document
            assert reopened_scope.lookup_exact_identity(
                matched_identity, level="R") == ()
            body = reopened_scope.document["body"]
            assert body["persistent_artifact_emitted"] is True
            assert body[
                "standalone_durable_reference_scope_authority"] is False
            assert body["own_canon_universe_completeness_authority"] is False
            assert body["empty_lookup_interpreted_as_new_identity"] is False
            assert body["reopen_reruns_c4"] is False
            assert body["reopen_reruns_c5"] is False
            assert body["reopen_reruns_julia_sp2"] is False

            reminted = reopened_scope.document
            reminted["body"]["parent_disposition_counts"][
                INDEX.EXACT_SUPPORTED] += 1
            reminted["scope_id"] = SCOPE._scope_id(reminted["body"])
            forged_path = os.path.join(root, "reminted_scope.json")
            with open(forged_path, "xb") as handle:
                handle.write(CI.canonical_bytes(reminted))
            _must_fail(
                lambda: SCOPE.reopen_reference_scope(forged_path),
                SCOPE.OwnCanonReferenceScopeRejected)

            noncanonical_path = os.path.join(root, "noncanonical_scope.json")
            with open(noncanonical_path, "w", encoding="utf-8") as handle:
                json.dump(frozen_scope.document, handle, indent=2)
            _must_fail(
                lambda: SCOPE.reopen_reference_scope(noncanonical_path),
                SCOPE.OwnCanonReferenceScopeRejected)
    finally:
        INDEX.build_current_reference_index = original_build
        INDEX._execute = original_execute

    # The private synthetic phase checks positive multiplicity, empty=>pending,
    # and lookup reuse without pretending to be a public production run.
    synthetic_scope = _synthetic_scope(
        operational, plan, matched_identity)
    pilot = _fake_pilot(
        [matched_identity, matched_identity, pending_identity])
    pilot_raw = CI.canonical_bytes(pilot)
    original_lookup = INDEX.OwnCanonReferenceIndex.lookup_exact_identity
    lookup_ids = []

    def counted_lookup(index, identity, *, level="R"):
        lookup_ids.append(identity["id"])
        return original_lookup(index, identity, level=level)

    INDEX.OwnCanonReferenceIndex.lookup_exact_identity = counted_lookup
    try:
        result = CONSUMER._result_document(
            pilot, pilot_raw, synthetic_scope, CONSUMER.REPO)
    finally:
        INDEX.OwnCanonReferenceIndex.lookup_exact_identity = original_lookup
    assert lookup_ids == [matched_identity["id"], pending_identity["id"]]
    CONSUMER._schema_validator().validate(result)
    assert result["body"]["outcome"] == (
        "EXACT_KNOWN_MATCHES_WITH_PENDING_OCCURRENCES")
    assert result["body"]["candidate_identity_occurrence_count"] == 3
    assert result["body"]["unique_candidate_identity_count"] == 2
    assert result["body"]["exact_lookup_call_count"] == 2
    assert result["body"][
        "lookup_cache_reused_candidate_occurrence_count"] == 1
    rows = result["body"]["identity_occurrence_dispositions"]
    assert [row["status"] for row in rows] == [
        "EXACT_KNOWN_MATCH", "EXACT_KNOWN_MATCH",
        "PENDING_REFERENCE_SCOPE_UNRESOLVED"]
    assert [row["match_occurrence_count"] for row in rows] == [2, 2, 0]
    assert [row["child_action_id"]
            for row in rows[0]["reference_occurrences"]] == [
                "synthetic-child-action-1", "synthetic-child-action-2"]
    assert rows[2]["empty_lookup_interpreted_as_new_identity"] is False
    assert rows[2]["novelty_authority"] is False
    assert all(row["status"] == "NOT_EVALUATED"
               for row in result["body"]["external_databases"])
    assert result["body"]["reference_index_build_count"] == 0
    assert result["body"]["c4_execution_count"] == 0
    assert result["body"]["c5_execution_count"] == 0
    assert result["body"]["julia_sp2_execution_count"] == 0
    _must_fail(
        lambda: CONSUMER._validate_immediate_result(
            result, result, pilot_raw, synthetic_scope, CONSUMER.REPO),
        CONSUMER.BoundedRank2OwnCanonConsumerRejected)

    def forbidden_lookup(*_arguments, **_keywords):
        raise AssertionError("immediate persistence check repeated lookup")

    INDEX.OwnCanonReferenceIndex.lookup_exact_identity = forbidden_lookup
    try:
        assert CONSUMER._validate_immediate_result(
            result, result, pilot_raw, synthetic_scope, CONSUMER.REPO,
            _token=CONSUMER._IMMEDIATE_VALIDATION_TOKEN) == result
    finally:
        INDEX.OwnCanonReferenceIndex.lookup_exact_identity = original_lookup
    CONSUMER._validate_with_inputs(
        result, pilot, pilot_raw, synthetic_scope, CONSUMER.REPO)

    dropped = copy.deepcopy(result)
    dropped["body"]["identity_occurrence_dispositions"][0][
        "reference_occurrences"].pop()
    dropped["body"]["identity_occurrence_dispositions"][0][
        "match_occurrence_count"] = 1
    dropped = _remint_result(dropped)
    _must_fail(
        lambda: CONSUMER._validate_with_inputs(
            dropped, pilot, pilot_raw, synthetic_scope, CONSUMER.REPO),
        CONSUMER.BoundedRank2OwnCanonConsumerRejected)

    promoted_empty = copy.deepcopy(result)
    promoted_empty["body"]["identity_occurrence_dispositions"][2][
        "status"] = "EXACT_KNOWN_MATCH"
    promoted_empty["body"]["identity_occurrence_dispositions"][2][
        "positive_exact_known_match_authority"] = True
    promoted_empty = _remint_result(promoted_empty)
    _must_fail(
        lambda: CONSUMER._validate_with_inputs(
            promoted_empty, pilot, pilot_raw, synthetic_scope, CONSUMER.REPO),
        CONSUMER.BoundedRank2OwnCanonConsumerRejected)

    external = copy.deepcopy(result)
    external["body"]["external_databases"][0]["status"] = "MATCHED"
    external = _remint_result(external)
    _must_fail(
        lambda: CONSUMER._validate_with_inputs(
            external, pilot, pilot_raw, synthetic_scope, CONSUMER.REPO),
        CONSUMER.BoundedRank2OwnCanonConsumerRejected)

    higher = copy.deepcopy(result)
    higher["body"]["novelty_authority"] = True
    higher = _remint_result(higher)
    _must_fail(
        lambda: CONSUMER._validate_with_inputs(
            higher, pilot, pilot_raw, synthetic_scope, CONSUMER.REPO),
        CONSUMER.BoundedRank2OwnCanonConsumerRejected)

    # The public route has no injectable scope/index/callback capability, and
    # malformed pilot input fails before any reference source is touched.
    _must_fail(
        lambda: CONSUMER.run(
            pilot_result_root="/absent-pilot",
            reference_scope_path="/absent-scope",
            output_dir="/absent-output", scope=synthetic_scope),
        TypeError)
    reference_touched = []
    original_owner_reopen = SCOPE.reopen_reference_scope

    def touched(*_arguments, **_keywords):
        reference_touched.append(True)
        raise AssertionError("reference scope opened before pilot validation")

    SCOPE.reopen_reference_scope = touched
    try:
        _must_fail(
            lambda: CONSUMER.run(
                pilot_result_root="/absent-pilot",
                reference_scope_path="/absent-scope",
                output_dir="/absent-output"),
            CONSUMER.BoundedRank2OwnCanonConsumerRejected)
    finally:
        SCOPE.reopen_reference_scope = original_owner_reopen
    assert reference_touched == []

    print(
        "causal_discovery_bounded_rank2_own_canon_consumer_test: PASS; "
        "public persisted scope reopened without build/C4/C5/Julia-SP2, "
        "synthetic exact matches retained both source occurrences, duplicate "
        "candidate lookup was cached, empty lookup stayed pending, and all "
        "external/higher authorities remained false")


if __name__ == "__main__":
    main()
