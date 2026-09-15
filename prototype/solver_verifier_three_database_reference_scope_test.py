#!/usr/bin/env python3
"""Complete synthetic/adverse controls for recorded three-database routing.

The fixture is deliberately not authenticated source data. Actual invariant
and full-fibre differentials separately qualify their complete consumers.
"""

import copy
import hashlib
import os
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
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


def _document():
    policy, assignments = SCOPE.POLICY.read_policy()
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
    rows = []
    for ordinal, assignment in enumerate(assignments):
        key = (assignment["source_id"], assignment["record_id"])
        invariant = invariants[key]
        rows.append({
            "occurrence_ordinal": ordinal,
            "source_id": assignment["source_id"],
            "membership_projection_id": membership[key],
            "record_id": assignment["record_id"],
            "source_locator": locators[key],
            "channel": assignment["channel"],
            "reference_role": assignment["reference_role"],
            "novelty_applicability": assignment["novelty_applicability"],
            "comparison_capability": assignment["comparison_capability"],
            "native_selector_memberships": sorted(
                name for name in SCOPE._SELECTOR_NAMES
                if assignment["record_id"] in selectors[name]),
            "exact_invariant_evidence": SCOPE._copy_exact(invariant),
            "reference_action": SCOPE._reference_action(assignment, invariant),
        })
    body = {
        "authority": SCOPE.AUTHORITY,
        "implementation": {
            "profile": "three-database-reference-scope@candidate-v1",
            "files": [{"relative_path": "historical/component-%d.py" % i,
                       "byte_count": 1, "sha256": _hex("source-%d" % i)}
                      for i in range(7)],
            "complete_transitive_component_closure_claimed": False,
        },
        "policy_binding": {
            "schema": policy["schema"],
            "policy_id": policy["policy_id"],
            "canonical_sha256": SCOPE._sha256(SCOPE._canonical_bytes(policy)),
        },
        "live_union_replay_binding": {
            "selection_schema": selection["schema"],
            "selection_id": selection["selection_id"],
            "envelope_id": selection["envelope_id"],
            "selection_envelope": SCOPE._copy_exact(selection),
            "universe_bindings": universe_bindings,
            "live_replay_completed_before_persistence": True,
        },
        "native_selector_evidence": SCOPE._selector_evidence(
            selectors),
        "reference_occurrences": rows,
        "rank_n_routing_index": SCOPE._routing_index(rows),
        "action_semantics": {
            "exact_positive_allowed": False,
            "immediate_terminal_condition": "EXACT_RANK_MISMATCH_ONLY",
            "same_rank_with_complete_reference_n": (
                "COMPLETE_UNIT_FIXING_N_FIBRE_REQUIRED"),
            "complete_unit_fixing_n_fibre_empty": (
                "NECESSARY_EXCLUSION_TERMINAL_ELIGIBLE"),
            "complete_unit_fixing_n_fibre_nonempty": (
                "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED"),
            "same_rank_same_source_coordinate_n_key": "UNRESOLVED",
            "same_rank_different_source_coordinate_n_key": "UNRESOLVED",
            "same_rank_rank_only": "COMPATIBLE_RANK_FIBRE_UNRESOLVED",
            "reference_exact_data_unavailable": "UNRESOLVED",
            "kac_reference_role": "UNRESOLVED_BLOCKING",
        },
        "summary": SCOPE._summary(rows),
        "scope_built_once": True,
        "occurrence_multiplicity_preserved": True,
        "per_candidate_scope_rebuild": False,
        "candidate_c4_rerun": False,
        "candidate_c5_rerun": False,
        "candidate_julia_sp2_rerun": False,
        "persistent_artifact_emitted": True,
        **{field: False for field in SCOPE._FALSE_AUTHORITIES},
    }
    return {
        "schema": SCOPE.SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "scope_id": SCOPE._scope_id(body),
        "body": body,
    }


def _remint(document):
    document["scope_id"] = SCOPE._scope_id(document["body"])
    return document


def _invariant_input_controls():
    from source_universe_test import _invariant_body
    document = SCOPE.SOURCE.seal_exact_reference_invariants(_invariant_body())
    body = document["body"]
    fusion = body["invariants"]["fusion_tensor"]
    # Bound source-derived bytes need not use our canonical JSON whitespace.
    raw = CI.canonical_bytes(document) + b"\n"
    row = {"record_id": body["source_record_id"], "exact_invariant_evidence":
           _available(body["source_record_id"], rank=3, complete_n=True)}
    evidence = row["exact_invariant_evidence"]
    evidence.update(mapping_id=body["mapping_id"], profile_id=document["profile_id"],
                    source_coordinate_n_key=SCOPE._source_coordinate_n_key(fusion))
    binding = evidence["artifact_binding"]
    binding.update(file="invariant.json", byte_length=len(raw),
                   sha256=hashlib.sha256(raw).hexdigest())
    with tempfile.TemporaryDirectory(prefix="autotqft-reference-input-") as root:
        path = os.path.join(root, binding["file"])
        with open(path, "xb") as handle:
            handle.write(raw)
        cache = {}
        assert SCOPE._read_invariant("anyonwiki", row, root, cache) == (document, fusion)
        with patch.object(SCOPE, "open", side_effect=AssertionError("same file reopened"), create=True):
            assert SCOPE._read_invariant("anyonwiki", row, root, cache) == (document, fusion)
        for field in ("mapping_id", "profile_id", "source_coordinate_n_key"):
            changed = copy.deepcopy(row)
            changed["exact_invariant_evidence"][field] = "unequal"
            _must_fail(lambda: SCOPE._read_invariant("anyonwiki", changed, root, cache),
                       SCOPE.ThreeDatabaseReferenceScopeDisagreement)
        changed = copy.deepcopy(row)
        changed["exact_invariant_evidence"]["artifact_binding"]["sha256"] = "0" * 64
        for selected_cache in ({}, cache):
            _must_fail(lambda: SCOPE._read_invariant("anyonwiki", changed, root, selected_cache),
                       SCOPE.ThreeDatabaseReferenceScopeDisagreement)
        os.symlink(path, os.path.join(root, "link.json"))
        _must_fail(lambda: SCOPE._artifact_path(root, {"file": "link.json"}),
                   SCOPE.ThreeDatabaseReferenceScopeUnavailable)
        _must_fail(lambda: SCOPE._artifact_path(root, {"file": "../escape"}))
        assert open(path, "rb").read() == raw
    for roots in ({}, {"anyonwiki": "only-one-source"}):
        _must_fail(lambda: SCOPE.prepare_reference_inputs("unused", roots, [3]))


def main():
    _invariant_input_controls()
    document = _document()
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
        reopened, reopened_raw = SCOPE.reopen_reference_scope(path)
        assert reopened == document and reopened_raw == CI.canonical_bytes(document)
        roots = {key: temporary for key in SCOPE._SOURCE_ORDER}
        # Actual invariant correspondence is tested separately above and on
        # the original complete external cohort. This isolates routing.
        with patch.object(SCOPE, "_read_invariant", return_value=(None, None)):
            prepared = SCOPE.prepare_reference_inputs(path, roots, [2, 2])
        assert prepared["occurrence_count"] == 3848
        assert prepared["scope_reopen_count"] == 1
        assert list(prepared["actions_by_rank"]) == [2]
        actions = prepared["actions_by_rank"][2]
        assert sorted(x for bucket in actions.values() for x in bucket) == list(range(3848))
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

    for names in (
            ["same.py"] * 7,
            ["../escape.py"] + ["safe%d.py" % i for i in range(6)],
            ["/absolute.py"] + ["safe%d.py" % i for i in range(6)],
            ["a//b.py"] + ["safe%d.py" % i for i in range(6)],
            ["a\\\\b.py"] + ["safe%d.py" % i for i in range(6)]):
        forged = copy.deepcopy(document)
        for row, name in zip(forged["body"]["implementation"]["files"], names):
            row["relative_path"] = name
        _must_fail(lambda: SCOPE.validate_reference_scope(_remint(forged)))

    # A completed scope can refer to a retired producer. Shape/collision
    # checks are not source authentication, and no current file is requested.
    recorded = copy.deepcopy(document)
    recorded["body"]["implementation"]["files"][0]["sha256"] = "f" * 64
    _remint(recorded)
    validator = SCOPE._schema_validator()
    with patch.object(SCOPE, "_schema_validator", return_value=validator), \
            patch.object(SCOPE, "open", side_effect=AssertionError(
                "scope read requested current implementation bytes"), create=True):
        assert SCOPE.validate_reference_scope(recorded) == recorded

    for value in (True, 1.0, 0, -1, "2", None):
        _must_fail(lambda: SCOPE.prepare_reference_inputs("unused", roots, [value]))
    for values in (None, [1, True], [1, 1.0]):
        _must_fail(lambda: SCOPE.prepare_reference_inputs("unused", roots, values))
    base = dict(reference_role="CATEGORY_REFERENCE", novelty_applicability="APPLICABLE",
                comparison_capability="EXACT", exact_rank=2,
                fusion_tensor_state="COMPLETE_SOURCE_COORDINATE_N")
    cases = (({}, 1), ({"exact_rank": 3}, 0),
             ({"fusion_tensor_state": "RANK_ONLY"}, 2),
             ({"exact_rank": None}, 3),
             ({"comparison_capability": "NO_EXACT_COMPARISON", "exact_rank": None}, 4),
             ({"reference_role": "UNRESOLVED_REFERENCE_ROLE",
               "novelty_applicability": "NOT_APPLICABLE"}, 5),
             ({"novelty_applicability": "NOT_APPLICABLE", "exact_rank": 3}, 6))
    for update, index in cases:
        assert SCOPE._action(dict(base, **update), 2) == SCOPE.ACTION_KEYS[index]
    for mutate in (
            lambda d: d["body"]["implementation"]["files"][0].update(byte_count=True),
            lambda d: d["body"]["implementation"]["files"][0].update(sha256="wrong"),
            lambda d: d["body"]["policy_binding"].update(canonical_sha256="0" * 64),
            lambda d: d["body"]["reference_occurrences"].pop(),
            lambda d: d["body"]["reference_occurrences"].append(
                copy.deepcopy(d["body"]["reference_occurrences"][-1]))):
        forged = copy.deepcopy(document)
        mutate(forged)
        _must_fail(lambda: SCOPE.validate_reference_scope(_remint(forged)))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-three-db-unavailable-") as temporary:
        _must_fail(
            lambda: SCOPE.reopen_reference_scope(os.path.join(temporary, "absent")),
            SCOPE.ThreeDatabaseReferenceScopeUnavailable)
    assert not hasattr(SCOPE, "freeze_reference_scope")
    assert not hasattr(SCOPE, "_live_projection")

    print(
        "three_database_reference_scope=PASS records=3848 "
        "selectors=110/22/130 exact_positive=false real_campaign=not_run")


if __name__ == "__main__":
    main()
