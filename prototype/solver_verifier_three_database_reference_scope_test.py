#!/usr/bin/env python3
"""Cheap synthetic/adversarial checks for the three-database scope scaffold."""

import copy
import hashlib
import inspect
import os
import tempfile

import canonical_identity as CI
import solver_verifier_three_database_reference_scope as SCOPE


def _must_fail(action, error=SCOPE.ThreeDatabaseReferenceScopeRejected):
    try:
        action()
    except error:
        return
    raise AssertionError("expected %s" % error.__name__)


def _hex(label):
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def _available(record_id, *, rank, complete_n):
    return {
        "state": "AVAILABLE",
        "mapping_id": record_id + ":synthetic-exact-invariants@v1",
        "unavailable_reason": None,
        "artifact_binding": {
            "file": "mappings/synthetic/%s.json" % _hex(record_id),
            "byte_length": 101,
            "sha256": _hex("artifact:" + record_id),
            "schema": "exact-reference-invariants@v1",
            "artifact_layer": "validation_derived",
            "source_assertion": False,
        },
        "profile_id": "exact-reference-invariants-sha256:" + _hex(
            "profile:" + record_id),
        "rank": rank,
        "fusion_tensor_state": (
            "COMPLETE_SOURCE_COORDINATE_N" if complete_n else "UNAVAILABLE"),
        "source_coordinate_n_key": (
            "source-coordinate-n-sha256:" + _hex("N:" + record_id)
            if complete_n else None),
    }


def _unavailable(record_id):
    return {
        "state": "UNAVAILABLE",
        "mapping_id": record_id + ":synthetic-exact-invariants@v1",
        "unavailable_reason": "SOURCE_PARSE_UNRESOLVED",
        "artifact_binding": None,
        "profile_id": None,
        "rank": None,
        "fusion_tensor_state": "UNAVAILABLE",
        "source_coordinate_n_key": None,
    }


def _projection():
    policy = SCOPE.POLICY.load_policy()
    assignments = SCOPE.POLICY.expand_record_assignments(policy)
    selectors = SCOPE._policy_selector_sets(assignments)
    membership = {}
    locators = {}
    invariants = {}
    for row in assignments:
        source_id = row["source_id"]
        record_id = row["record_id"]
        key = (source_id, record_id)
        locators[key] = "synthetic/%s/%s" % (source_id, _hex(record_id))
        if row["comparison_capability"] == "NO_EXACT_COMPARISON":
            invariants[key] = _unavailable(record_id)
        elif row["comparison_capability"] == (
                "EXACT_RANK_AND_N_NECESSARY_ONLY"):
            rank = {"anyonwiki": 2, "kac": 4}.get(source_id, 3)
            invariants[key] = _available(
                record_id, rank=rank, complete_n=True)
        else:
            rank = 3 if source_id == "gannon_hoehn" else 4
            invariants[key] = _available(
                record_id, rank=rank, complete_n=False)
    universe_bindings = SCOPE._policy_universe_bindings(policy)
    policy_universes = {
        row["source_id"]: row
        for row in policy["body"]["bindings"]["source_registry"][
            "projection"]["universes"]}
    projections = []
    identities = []
    for source_id in SCOPE._SOURCE_ORDER:
        record_ids = [
            row["record_id"] for row in assignments
            if row["source_id"] == source_id]
        projection_body = {
            "source_id": source_id,
            "snapshot": policy_universes[source_id]["snapshot"],
            "universe_definition_id": policy_universes[source_id][
                "universe_definition_id"],
            "record_memberships": [{
                "record_id": record_id,
                "source_locator": locators[(source_id, record_id)],
            } for record_id in record_ids],
            "enumeration": {
                "source_record_count": len(record_ids),
                "deduplicated_before_accounting": False,
            },
        }
        projection = {
            "schema": SCOPE.UNION.MEMBERSHIP_PROJECTION_SCHEMA,
            "membership_projection_id": SCOPE.UNION._membership_projection_id(
                projection_body),
            "body": projection_body,
        }
        SCOPE.UNION._validate_membership_projection(projection)
        projections.append(projection)
        for record_id in record_ids:
            membership[(source_id, record_id)] = projection[
                "membership_projection_id"]
            identities.append({
                "source_id": source_id,
                "membership_projection_id": projection[
                    "membership_projection_id"],
                "record_id": record_id,
            })
    counts = dict(SCOPE._SOURCE_COUNTS)
    core = {
        "selection_role": SCOPE.UNION.SELECTION_ROLE,
        "membership_sources": list(SCOPE._SOURCE_ORDER),
        "membership_projections": projections,
        "record_identities": identities,
        "enumeration": {
            "source_count": 3,
            "source_record_counts": counts,
            "total_record_count": 3848,
            "deduplicated_before_accounting": False,
            "every_selected_record_identity_accounted_exactly_once": True,
        },
    }
    selection_id = SCOPE.UNION._selection_core_id(core)
    selection_body = {
        "authority": SCOPE.UNION.AUTHORITY,
        "selection_core": core,
        "replay_evidence": {
            "membership_registry_projection_sha256": _hex(
                "synthetic-registry-projection"),
            "universe_bindings": universe_bindings,
        },
        "claim_boundaries": SCOPE.UNION._claim_boundaries(),
    }
    selection = {
        "schema": SCOPE.UNION.SCHEMA,
        "selection_id": selection_id,
        "envelope_id": SCOPE.UNION._envelope_id(
            selection_id, selection_body),
        "body": selection_body,
    }
    SCOPE.UNION.validate_selection_envelope(selection)
    return {
        "policy": policy,
        "selection": selection,
        "assignments": assignments,
        "membership_by_key": membership,
        "locator_by_key": locators,
        "invariant_by_key": invariants,
        "selector_sets": selectors,
        "universe_bindings": universe_bindings,
    }


def _remint(document):
    document["scope_id"] = SCOPE._scope_id(document["body"])
    return document


def main():
    projection = _projection()
    _must_fail(lambda: SCOPE._nonproduction_document_from_projection(
        projection))
    document = SCOPE._nonproduction_document_from_projection(
        projection, _token=SCOPE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    assert SCOPE.validate_reference_scope(document) == document
    body = document["body"]
    assert len(body["reference_occurrences"]) == 3848
    assert body["summary"]["source_record_counts"] == {
        "anyonwiki": 2745, "gannon_hoehn": 677, "kac": 426}
    assert [row["record_count"] for row in body[
        "native_selector_evidence"]] == [110, 22, 130]
    assert body["rank_n_routing_index"][
        "different_source_coordinate_n_key_is_exclusion"] is False
    assert body["rank_n_routing_index"]["n_key_is_category_identity"] is False
    assert body["action_semantics"]["exact_positive_allowed"] is False
    assert body["action_semantics"][
        "same_rank_different_source_coordinate_n_key"] == "UNRESOLVED"
    assert body["action_semantics"]["kac_reference_role"] == (
        "UNRESOLVED_BLOCKING")
    assert not any(body[field] for field in SCOPE._FALSE_AUTHORITIES)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-three-db-scope-focused-") as temporary:
        path = os.path.join(temporary, SCOPE.SCOPE_FILE)
        with open(path, "xb") as handle:
            handle.write(CI.canonical_bytes(document))
        reopened = SCOPE.reopen_reference_scope(path)
        assert reopened.document == document
        assert len(reopened.rank_occurrence_ordinals(2)) == 2745
        first_n = body["rank_n_routing_index"][
            "source_coordinate_n_routing_buckets"][0]
        assert reopened.source_coordinate_n_routing_ordinals(
            first_n["rank"], first_n["source_coordinate_n_key"]) == tuple(
                first_n["occurrence_ordinals"])
        assert reopened.source_coordinate_n_routing_ordinals(
            first_n["rank"],
            "source-coordinate-n-sha256:" + "0" * 64) == ()
        plan = reopened.plan_candidate_exact_rank(2)
        assert SCOPE.validate_rank_n_action_plan(plan, reopened) == plan
        actions = plan["body"]["occurrence_actions"]
        assert {
            key: len(values) for key, values in actions.items()
        } == {
            "exact_rank_mismatch_terminal_eligible_occurrence_ordinals": 655,
            "complete_unit_fixing_n_fibre_required_occurrence_ordinals": 2092,
            "compatible_rank_fibre_unresolved_occurrence_ordinals": 0,
            "reference_exact_rank_unavailable_occurrence_ordinals": 0,
            "no_exact_comparison_unresolved_occurrence_ordinals": 22,
            "kac_reference_role_unresolved_occurrence_ordinals": 426,
            "noncategory_not_applicable_occurrence_ordinals": 653,
        }
        assert plan["body"]["exact_positive_allowed"] is False
        assert plan["body"][
            "different_source_coordinate_n_key_is_exclusion"] is False
        forged_plan = copy.deepcopy(plan)
        forged_plan["body"]["occurrence_actions"][
            "complete_unit_fixing_n_fibre_required_occurrence_ordinals"] = []
        forged_plan["plan_id"] = SCOPE._action_plan_id(forged_plan["body"])
        _must_fail(lambda: SCOPE.validate_rank_n_action_plan(
            forged_plan, reopened))
        _must_fail(lambda: reopened.plan_candidate_exact_rank(True))
        _must_fail(lambda: setattr(reopened, "_rank", {}), AttributeError)

    selector_forgery = copy.deepcopy(document)
    fibre = next(
        row for row in selector_forgery["body"]["reference_occurrences"]
        if row["reference_role"] ==
            "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE")
    fibre["native_selector_memberships"] = []
    _must_fail(lambda: SCOPE.validate_reference_scope(
        _remint(selector_forgery)))

    role_forgery = copy.deepcopy(document)
    role_forgery["body"]["reference_occurrences"][0][
        "reference_role"] = "NONCATEGORY_ASSOCIATED_RECORD"
    _must_fail(lambda: SCOPE.validate_reference_scope(_remint(role_forgery)))

    routing_forgery = copy.deepcopy(document)
    n_row = next(
        row for row in routing_forgery["body"]["reference_occurrences"]
        if row["exact_invariant_evidence"]["source_coordinate_n_key"])
    n_row["exact_invariant_evidence"]["source_coordinate_n_key"] = (
        "source-coordinate-n-sha256:" + "f" * 64)
    _must_fail(lambda: SCOPE.validate_reference_scope(
        _remint(routing_forgery)))

    unavailable_forgery = copy.deepcopy(document)
    missing = next(
        row for row in unavailable_forgery["body"]["reference_occurrences"]
        if row["exact_invariant_evidence"]["state"] == "UNAVAILABLE")
    missing["exact_invariant_evidence"]["rank"] = 2
    _must_fail(lambda: SCOPE.validate_reference_scope(
        _remint(unavailable_forgery)))

    binding_forgery = copy.deepcopy(document)
    binding_forgery["body"]["live_union_replay_binding"][
        "universe_bindings"][0]["source_record_count"] -= 1
    _must_fail(lambda: SCOPE.validate_reference_scope(
        _remint(binding_forgery)))

    public = inspect.signature(SCOPE.freeze_reference_scope).parameters
    assert list(public) == [
        "selection", "universes", "source_registry", "artifact_roots",
        "anyonwiki_root", "output_path", "repo"]
    assert not any("callback" in name or "inject" in name for name in public)
    assert SCOPE._PRODUCTION_UNION_REPLAY is SCOPE.UNION.replay_selection
    assert SCOPE._PRODUCTION_POLICY_LOAD is SCOPE.POLICY.load_policy
    assert SCOPE._PRODUCTION_ANYONWIKI_SESSION_TYPE is (
        SCOPE.ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-three-db-unavailable-") as temporary:
        output = os.path.join(temporary, SCOPE.SCOPE_FILE)
        _must_fail(
            lambda: SCOPE.reopen_reference_scope(output),
            SCOPE.ThreeDatabaseReferenceScopeUnavailable)
        missing_roots = {
            source_id: os.path.join(temporary, "missing-" + source_id)
            for source_id in SCOPE._SOURCE_ORDER}
        _must_fail(lambda: SCOPE.freeze_reference_scope(
            {}, [], source_registry={}, artifact_roots=missing_roots,
            anyonwiki_root=os.path.join(temporary, "missing-anyonwiki"),
            output_path=output),
            SCOPE.ThreeDatabaseReferenceScopeUnavailable)
        assert not os.path.lexists(output)

        original = SCOPE._PRODUCTION_UNION_REPLAY
        try:
            SCOPE._PRODUCTION_UNION_REPLAY = lambda *_args, **_kwargs: {}
            _must_fail(lambda: SCOPE.freeze_reference_scope(
                {}, [], source_registry={}, artifact_roots=missing_roots,
                anyonwiki_root=os.path.join(temporary, "missing-anyonwiki"),
                output_path=output))
            assert not os.path.lexists(output)
        finally:
            SCOPE._PRODUCTION_UNION_REPLAY = original

        entered = []

        def injected(*_args, **_kwargs):
            entered.append(True)
            raise AssertionError("injected callpoint entered production")

        original = SCOPE.UNION.select_external_record_union
        try:
            SCOPE.UNION.select_external_record_union = injected
            _must_fail(lambda: SCOPE.freeze_reference_scope(
                {}, [], source_registry={}, artifact_roots=missing_roots,
                anyonwiki_root=os.path.join(temporary, "missing-anyonwiki"),
                output_path=output))
            assert entered == [] and not os.path.lexists(output)
        finally:
            SCOPE.UNION.select_external_record_union = original

        original = SCOPE.ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession.build
        try:
            SCOPE.ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession.build = injected
            _must_fail(lambda: SCOPE.freeze_reference_scope(
                {}, [], source_registry={}, artifact_roots=missing_roots,
                anyonwiki_root=os.path.join(temporary, "missing-anyonwiki"),
                output_path=output))
            assert entered == [] and not os.path.lexists(output)
        finally:
            SCOPE.ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession.build = original

    print(
        "three_database_reference_scope=PASS records=3848 "
        "selectors=110/22/130 exact_positive=false real_campaign=not_run")


if __name__ == "__main__":
    main()
