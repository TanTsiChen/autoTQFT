"""Science-first controls for normalized immutable spine records."""

import copy
import hashlib
import json
import os
from dataclasses import replace

import jsonschema

import canonical_identity as CI
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import spine_record as SR


HERE = os.path.dirname(os.path.abspath(__file__))
RELEASED_L0_WINDOW = {
    "categorical_rank_window_max": 6,
    "fusion_multiplicity_window_max": 1,
}
EDGE_EVIDENCE_PROFILE = "exact-edge-assertion-control@v1"


def rejects(function, label, contains=None, exception=ValueError):
    try:
        function()
    except exception as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError(
        "invalid normalized spine record accepted: " + label)


def _rank_two_leaf(cell, rows):
    return {
        "schema": "l0-accepted-ring@v1",
        "rank": 2,
        "dual": [1, 2],
        "aut_order": 1,
        "pair_count": 0,
        "canonical_cellvec": [cell],
        "N": rows,
    }


def _l0_replay(leaves):
    leaves = sorted(
        leaves,
        key=lambda leaf: (
            leaf["pair_count"],
            tuple(leaf["canonical_cellvec"])))
    return {
        "schema": "l0-exhaustion-replay@v1",
        "plan_id": "L0P-sha256-" + "1" * 64,
        "plan_sha256": "2" * 64,
        "code_snapshot": "3" * 40,
        "enumerator_ruleset":
            "enum-multfree@v1-duality-frobenius-associativity-stabilizer",
        "rank": 2,
        "fusion_multiplicity_window_max": 1,
        "replayed_subtrees": 1,
        "accepted_ring_count": len(leaves),
        "accepted_ring_encoding": "canonical-exact-json-lines@v1",
        "accepted_ring_list_sha256": hashlib.sha256(b"\n".join(
            CI.canonical_bytes(leaf) for leaf in leaves)).hexdigest(),
        "checks": {
            "deterministic_plan_rebuilt": True,
            "prefix_cover_exact": True,
            "all_subtrees_completed": True,
            "all_subtrees_freshly_replayed": True,
            "all_counters_reproduced": True,
            "all_accepted_leaf_digests_reproduced": True,
            "all_accepted_rings_rung0_proved": True,
            "accepted_ring_union_disjoint": True,
        },
        "scientific_exhaustion_claim": True,
        "claim_grade": "REPLAYED_EXHAUSTION",
        "rings": leaves,
    }


def _released_l0_replay_control(
        *, replay_binding, replay_bytes, replay):
    assert replay_binding["sha256"] == hashlib.sha256(
        replay_bytes).hexdigest()
    return {
        "claim_grade": replay["claim_grade"],
        "replay_sha256": replay_binding["sha256"],
        "plan_id": replay["plan_id"],
        "plan_sha256": replay["plan_sha256"],
        "accepted_ring_list_sha256":
            replay["accepted_ring_list_sha256"],
    }


def _identity_binding(path, identity, artifacts):
    raw = CI.canonical_bytes(identity)
    artifacts[path] = raw
    return {
        "artifact": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_identity": identity,
    }


def _symmetry_origin(
        based_ring_identity, category_origin, artifacts):
    manifest = CI.mint_identity(
        ORIGIN.FAMILY_MANIFEST_DOMAIN,
        "FM",
        {
            "schema": "symmetry-family-manifest-control@v1",
            "family": "A1",
        })
    member = CI.mint_identity(
        ORIGIN.FAMILY_MEMBER_DOMAIN,
        "FPM",
        {
            "schema": "symmetry-family-member-control@v1",
            "family_manifest_id": manifest["id"],
            "member": "level-1",
        })
    replay = CI.mint_identity(
        ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        "CR",
        {
            "schema": "symmetry-construction-replay-control@v1",
            "family_member_id": member["id"],
            "based_ring_identity": based_ring_identity,
            "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
        })
    origin = {
        "schema": ORIGIN.SCHEMA,
        "lane": ORIGIN.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": {
            "schema": ORIGIN.SYMMETRY_EVIDENCE_SCHEMA,
            "construction_ruleset": "wzw-control@v1",
            "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
            "family_manifest": _identity_binding(
                "symmetry/manifest.json", manifest, artifacts),
            "family_member": _identity_binding(
                "symmetry/member.json", member, artifacts),
            "construction_replay": _identity_binding(
                "symmetry/replay.json", replay, artifacts),
            "l0_crosscheck": {
                "state": "MATCHED_REPLAYED_L0",
                "declared_window": RELEASED_L0_WINDOW,
                "category_origin": category_origin,
            },
        },
    }

    def validator(
            *, evidence, artifacts, expected_based_ring_identity):
        replay_payload = artifacts["construction_replay"]["payload"]
        if (
                evidence["construction_ruleset"] != "wzw-control@v1" or
                replay_payload["based_ring_identity"] !=
                    expected_based_ring_identity):
            raise ValueError(
                "symmetry origin control resolves a different ring")
        return {
            "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
            "based_ring_identity":
                replay_payload["based_ring_identity"],
        }

    return origin, validator


def _external_identity_validator(identity, *, role):
    return {
        "schema": SR.EXTERNAL_IDENTITY_VERDICT_SCHEMA,
        "role": role,
        "outcome": "VALID",
        "validated_identity": identity,
    }


def _profile_validator(kind, profile, exclusive):
    def validate(body):
        claim = exclusive(body) if callable(exclusive) else exclusive
        return {
            "schema": SR.PROFILE_VERDICT_SCHEMA,
            "edge_kind": kind,
            "profile": profile,
            "outcome": "VALID",
            "validated_body": body,
            "exclusive_claim": claim,
        }

    return validate


def _membership_exclusive(body):
    spine = body["spine_object"]["canonical_identity"]
    return {
        "schema": SR.EXCLUSIVE_CLAIM_SCHEMA,
        "key": {
            "schema": "spine-membership-exclusivity-key@v1",
            "membership_profile": body["membership_profile"],
            "member_record": body["member_record"],
            "spine_identity_domain": spine["domain"],
            "spine_level": spine["payload"]["level"],
        },
        "value": body["spine_object"],
    }


def _correspondence_exclusive(body):
    spine = body["theory_spine"]["canonical_identity"]
    return {
        "schema": SR.EXCLUSIVE_CLAIM_SCHEMA,
        "key": {
            "schema": "realization-correspondence-exclusivity-key@v1",
            "correspondence_profile":
                body["correspondence_profile"],
            "realization_record": body["realization_record"],
            "spine_identity_domain": spine["domain"],
            "spine_level": spine["payload"]["level"],
        },
        "value": body["theory_spine"],
    }


def _canonical_artifact_replay(raw):
    document = CI.loads_exact_json(raw.decode("utf-8"))
    if CI.canonical_bytes(document) != raw:
        raise ValueError("edge evidence control is not canonical")
    return document


def _edge_evidence(artifacts, path, kind, claim):
    assertion = {
        "schema": SR.EDGE_ASSERTION_SCHEMA,
        "edge_kind": kind,
        "claim": claim,
    }
    replay = {
        "schema": SR.EVIDENCE_REPLAY_SCHEMA,
        "profile": EDGE_EVIDENCE_PROFILE,
        "outcome": "PROVED",
        "assertion": assertion,
    }
    raw = CI.canonical_bytes(replay)
    artifacts[path] = raw
    return SR.canonical_evidence_reference(
        path,
        hashlib.sha256(raw).hexdigest(),
        EDGE_EVIDENCE_PROFILE,
        "PROVED")


def _edge_claim(schema, **fields):
    return {"schema": schema, **fields}


def _add_edge(edge_resolvers, kind, document):
    identity = document["canonical_identity"]
    edge_resolvers[kind][identity["id"]] = identity
    return document


def main():
    schema = json.load(open(os.path.join(
        HERE,
        "schemas",
        "normalized_spine_records_v1_proposal.schema.json")))
    jsonschema.Draft202012Validator.check_schema(schema)

    z2_rows = [
        ["1", "1", "1", 1],
        ["1", "x", "x", 1],
        ["x", "1", "x", 1],
        ["x", "x", "1", 1],
    ]
    fibonacci_rows = z2_rows + [["x", "x", "x", 1]]
    z2_spine = K2.mint_spine_identity(
        "NOCAT", ["1", "x"], "1", z2_rows)
    fibonacci_spine = K2.mint_spine_identity(
        "NOCAT", ["1", "x"], "1", fibonacci_rows)
    assert z2_spine["id"] != fibonacci_spine["id"]
    spine_resolver = {
        z2_spine["id"]: z2_spine,
        fibonacci_spine["id"]: fibonacci_spine,
    }

    artifacts = {}
    replay = _l0_replay([
        _rank_two_leaf(0, [
            ["1", "1", "1", 1],
            ["1", "2", "2", 1],
            ["2", "1", "2", 1],
            ["2", "2", "1", 1],
        ]),
        _rank_two_leaf(1, [
            ["1", "1", "1", 1],
            ["1", "2", "2", 1],
            ["2", "1", "2", 1],
            ["2", "2", "1", 1],
            ["2", "2", "2", 1],
        ]),
    ])
    replay_raw = CI.canonical_bytes(replay)
    replay_path = "l0/rank-2/replay.json"
    artifacts[replay_path] = replay_raw
    z2_category_origin = ORIGIN.category_origin_for_replay(
        replay_path,
        replay_raw,
        replay,
        1,
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)
    fibonacci_category_origin = ORIGIN.category_origin_for_replay(
        replay_path,
        replay_raw,
        replay,
        2,
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)
    z2_symmetry_origin, symmetry_validator = _symmetry_origin(
        z2_spine["payload"]["based_ring_identity"],
        z2_category_origin,
        artifacts)

    member = CI.mint_identity(
        "autotqft.test.entry-record@v1",
        "TE",
        {"schema": "test-entry-record@v1", "row": "entry-1"})
    realization = CI.mint_identity(
        "autotqft.test.realization-record@v1",
        "TR",
        {"schema": "test-realization-record@v1", "model": "model-1"})
    member_resolver = {member["id"]: member}
    realization_resolver = {realization["id"]: realization}

    provenance_profile = "solver-provenance-control@v1"
    membership_profile = "entry-membership-control@v1"
    relation_profile = "exact-parent-projection-control@v1"
    correspondence_profile = "exact-realization-control@v1"
    edge_resolvers = {
        "origin": {},
        "provenance": {},
        "membership": {},
        "relation": {},
        "correspondence": {},
    }
    event_artifacts = {
        "events/exact-replay.bin": b"event-v3-exact-replay-control",
    }
    context = SR.ValidationContext(
        spine_resolver=spine_resolver,
        edge_resolvers=edge_resolvers,
        evidence_artifact_loader=lambda path: artifacts[path],
        evidence_validators={
            EDGE_EVIDENCE_PROFILE: _canonical_artifact_replay,
        },
        provenance_validators={
            provenance_profile: _profile_validator(
                "provenance", provenance_profile, None),
        },
        membership_validators={
            membership_profile: _profile_validator(
                "membership",
                membership_profile,
                _membership_exclusive),
        },
        relation_validators={
            relation_profile: _profile_validator(
                "relation", relation_profile, None),
        },
        correspondence_validators={
            correspondence_profile: _profile_validator(
                "correspondence",
                correspondence_profile,
                _correspondence_exclusive),
        },
        member_resolver=member_resolver,
        member_identity_validators={
            member["domain"]: _external_identity_validator,
        },
        realization_resolver=realization_resolver,
        realization_identity_validators={
            realization["domain"]: _external_identity_validator,
        },
        event_resolver={},
        event_evidence_artifact_loader=
            lambda path: event_artifacts[path],
        event_evidence_validators={
            "event-replay-control@v1":
                lambda _raw: {
                    "profile": "event-replay-control@v1",
                    "outcome": "PROVED",
                },
        },
        origin_artifact_loader=lambda path: artifacts[path],
        l0_replay_validator=_released_l0_replay_control,
        released_l0_window=RELEASED_L0_WINDOW,
        symmetry_origin_validators={
            "wzw-control@v1": symmetry_validator,
        },
    )

    z2_category_edge = _add_edge(
        edge_resolvers,
        "origin",
        SR.mint_origin_edge(
            z2_spine, z2_category_origin, context))
    z2_symmetry_edge = _add_edge(
        edge_resolvers,
        "origin",
        SR.mint_origin_edge(
            z2_spine, z2_symmetry_origin, context))
    fibonacci_category_edge = _add_edge(
        edge_resolvers,
        "origin",
        SR.mint_origin_edge(
            fibonacci_spine,
            fibonacci_category_origin,
            context))
    assert z2_category_edge["edge_id"] != z2_symmetry_edge["edge_id"]

    z2_ref = K2.canonical_identity_reference(z2_spine)
    fibonacci_ref = K2.canonical_identity_reference(
        fibonacci_spine)
    member_ref = K2.canonical_identity_reference(member)
    realization_ref = K2.canonical_identity_reference(realization)

    provenance_context = {
        "source": "solver-control",
        "ring_name": "presentation-local-z2",
        "representative": "source-row-17",
        "enumerator_orbit_size": 1,
    }
    provenance_claim = _edge_claim(
        SR.PROVENANCE_EDGE_BODY_SCHEMA,
        spine_object=z2_ref,
        provenance_profile=provenance_profile,
        source_context=provenance_context)
    provenance_evidence = _edge_evidence(
        artifacts,
        "edges/provenance-z2.json",
        "provenance",
        provenance_claim)
    provenance_edge = _add_edge(
        edge_resolvers,
        "provenance",
        SR.mint_provenance_edge(
            z2_spine,
            provenance_profile,
            provenance_context,
            [provenance_evidence],
            context))

    membership_context = {
        "source_table": "test-entry-table@v1",
        "source_row": "entry-1",
    }
    membership_claim = _edge_claim(
        SR.MEMBERSHIP_EDGE_BODY_SCHEMA,
        member_record=member_ref,
        spine_object=z2_ref,
        membership_profile=membership_profile,
        source_context=membership_context)
    membership_evidence = _edge_evidence(
        artifacts,
        "edges/membership-z2.json",
        "membership",
        membership_claim)
    membership_edge = _add_edge(
        edge_resolvers,
        "membership",
        SR.mint_membership_edge(
            member,
            z2_spine,
            membership_profile,
            membership_context,
            [membership_evidence],
            context))

    relation_context = {"projection": "same-based-ring-control"}
    relation_claim = _edge_claim(
        SR.RELATION_EDGE_BODY_SCHEMA,
        source_spine=z2_ref,
        target_spine=fibonacci_ref,
        relation_profile=relation_profile,
        relation_context=relation_context)
    relation_evidence = _edge_evidence(
        artifacts,
        "edges/relation.json",
        "relation",
        relation_claim)
    relation_edge = _add_edge(
        edge_resolvers,
        "relation",
        SR.mint_relation_edge(
            z2_spine,
            fibonacci_spine,
            relation_profile,
            relation_context,
            [relation_evidence],
            context))

    correspondence_context = {
        "realization_lane": "exact-diagonalization-control",
    }
    correspondence_claim = _edge_claim(
        SR.CORRESPONDENCE_EDGE_BODY_SCHEMA,
        theory_spine=z2_ref,
        realization_record=realization_ref,
        correspondence_profile=correspondence_profile,
        correspondence_context=correspondence_context)
    correspondence_evidence = _edge_evidence(
        artifacts,
        "edges/correspondence-z2.json",
        "correspondence",
        correspondence_claim)
    correspondence_edge = _add_edge(
        edge_resolvers,
        "correspondence",
        SR.mint_correspondence_edge(
            z2_spine,
            realization,
            correspondence_profile,
            correspondence_context,
            [correspondence_evidence],
            context))

    event_path = "events/exact-replay.bin"
    event_body = {
        "schema": K2.EVENT_V3_BODY_SCHEMA,
        "subject": z2_ref,
        "evidence_validity": "VALID",
        "reason_code": "exact_replay_control",
        "evidence": [{
            "path": event_path,
            "sha256": hashlib.sha256(
                event_artifacts[event_path]).hexdigest(),
            "profile": "event-replay-control@v1",
            "outcome": "PROVED",
        }],
    }
    event = K2.mint_validity_event_v3(event_body, seq=1)
    event_identity = event["canonical_identity"]
    context.event_resolver[event_identity["id"]] = event_identity

    record_a = SR.mint_spine_record(
        z2_spine,
        origin_edges=[z2_category_edge, z2_symmetry_edge],
        provenance_edges=[provenance_edge],
        membership_edges=[membership_edge],
        relation_edges=[relation_edge],
        realization_correspondence_edges=[
            correspondence_edge],
        evidence_events=[event_identity],
        context=context)
    record_reordered = SR.mint_spine_record(
        z2_spine,
        origin_edges=[z2_symmetry_edge, z2_category_edge],
        provenance_edges=[provenance_edge],
        membership_edges=[membership_edge],
        relation_edges=[relation_edge],
        realization_correspondence_edges=[
            correspondence_edge],
        evidence_events=[event_identity],
        context=context)
    assert record_a == record_reordered
    assert len(
        record_a["canonical_identity"]["payload"][
            "origin_edges"]) == 2
    assert "ring_name" not in record_a["canonical_identity"]["payload"]
    assert (
        provenance_edge["canonical_identity"]["payload"][
            "source_context"]["ring_name"] ==
        "presentation-local-z2")
    rejects(
        lambda: SR.mint_spine_record(
            z2_spine,
            origin_edges=[z2_symmetry_edge],
            context=context),
        "in-window symmetry edge without separate category edge",
        "lacks its separate exact category-origin edge")

    for document in (
            z2_category_edge,
            z2_symmetry_edge,
            fibonacci_category_edge,
            provenance_edge,
            membership_edge,
            relation_edge,
            correspondence_edge,
            record_a):
        jsonschema.validate(document, schema)

    record_a_before = CI.canonical_bytes(record_a)
    second_provenance_context = {
        "source": "independent-control",
        "source_row": "observation-2",
    }
    second_provenance_claim = _edge_claim(
        SR.PROVENANCE_EDGE_BODY_SCHEMA,
        spine_object=z2_ref,
        provenance_profile=provenance_profile,
        source_context=second_provenance_context)
    second_provenance_evidence = _edge_evidence(
        artifacts,
        "edges/provenance-z2-second.json",
        "provenance",
        second_provenance_claim)
    second_provenance_edge = _add_edge(
        edge_resolvers,
        "provenance",
        SR.mint_provenance_edge(
            z2_spine,
            provenance_profile,
            second_provenance_context,
            [second_provenance_evidence],
            context))
    record_resolver = {
        record_a["record_id"]: record_a["canonical_identity"],
    }
    record_b = SR.mint_spine_record(
        z2_spine,
        origin_edges=[z2_category_edge, z2_symmetry_edge],
        provenance_edges=[
            second_provenance_edge, provenance_edge],
        membership_edges=[membership_edge],
        relation_edges=[relation_edge],
        realization_correspondence_edges=[
            correspondence_edge],
        evidence_events=[event_identity],
        supersedes=[record_a],
        context=context,
        record_resolver=record_resolver)
    assert record_b["record_id"] != record_a["record_id"]
    assert CI.canonical_bytes(record_a) == record_a_before
    result = SR.validate_record_set(
        [record_b, record_a], context)
    assert result["active_heads"] == {
        z2_spine["id"]: [record_b["record_id"]],
    }
    jsonschema.validate(record_b, schema)

    fibonacci_membership_claim = _edge_claim(
        SR.MEMBERSHIP_EDGE_BODY_SCHEMA,
        member_record=member_ref,
        spine_object=fibonacci_ref,
        membership_profile=membership_profile,
        source_context=membership_context)
    fibonacci_membership_evidence = _edge_evidence(
        artifacts,
        "edges/membership-fibonacci.json",
        "membership",
        fibonacci_membership_claim)
    fibonacci_membership_edge = _add_edge(
        edge_resolvers,
        "membership",
        SR.mint_membership_edge(
            member,
            fibonacci_spine,
            membership_profile,
            membership_context,
            [fibonacci_membership_evidence],
            context))
    fibonacci_record = SR.mint_spine_record(
        fibonacci_spine,
        origin_edges=[fibonacci_category_edge],
        membership_edges=[fibonacci_membership_edge],
        context=context)
    rejects(
        lambda: SR.validate_record_set(
            [record_a, record_b, fibonacci_record],
            context),
        "same member assigned to two same-level spines",
        "exclusive scientific claims disagree",
        SR.ScientificRecordConflict)

    sibling = SR.mint_spine_record(
        z2_spine,
        origin_edges=[z2_category_edge, z2_symmetry_edge],
        provenance_edges=[provenance_edge],
        membership_edges=[membership_edge],
        relation_edges=[],
        realization_correspondence_edges=[
            correspondence_edge],
        evidence_events=[event_identity],
        supersedes=[record_a],
        context=context,
        record_resolver=record_resolver)
    rejects(
        lambda: SR.validate_record_set(
            [record_a, record_b, sibling], context),
        "two unsuperseded sibling revisions",
        "multiple unsuperseded",
        SR.ScientificRecordConflict)

    wrong_member = CI.mint_identity(
        member["domain"],
        "TE",
        {"schema": "test-entry-record@v1", "row": "entry-2"})
    wrong_member_context = replace(
        context,
        member_resolver={member["id"]: wrong_member})
    rejects(
        lambda: SR.validate_membership_edge(
            membership_edge, wrong_member_context),
        "member address resolves to different exact envelope",
        "differs from the expected envelope")

    original_artifact = artifacts[
        provenance_evidence["path"]]
    artifacts[provenance_evidence["path"]] = b"changed"
    rejects(
        lambda: SR.validate_provenance_edge(
            provenance_edge, context),
        "changed provenance evidence bytes",
        "artifact bytes changed")
    artifacts[provenance_evidence["path"]] = original_artifact

    unknown_evidence_profile = "unreleased-edge-evidence@v1"
    unknown_evidence_replay = {
        "schema": SR.EVIDENCE_REPLAY_SCHEMA,
        "profile": unknown_evidence_profile,
        "outcome": "PROVED",
        "assertion": {
            "schema": SR.EDGE_ASSERTION_SCHEMA,
            "edge_kind": "provenance",
            "claim": provenance_claim,
        },
    }
    unknown_evidence_path = "edges/unknown-evidence.json"
    unknown_evidence_raw = CI.canonical_bytes(
        unknown_evidence_replay)
    artifacts[unknown_evidence_path] = unknown_evidence_raw
    unknown_evidence_reference = SR.canonical_evidence_reference(
        unknown_evidence_path,
        hashlib.sha256(unknown_evidence_raw).hexdigest(),
        unknown_evidence_profile,
        "PROVED")
    rejects(
        lambda: SR.mint_provenance_edge(
            z2_spine,
            provenance_profile,
            provenance_context,
            [unknown_evidence_reference],
            context),
        "unknown evidence replay profile",
        "evidence profile has no released validator")

    unknown_profile = "unreleased-provenance-profile@v1"
    unknown_claim = _edge_claim(
        SR.PROVENANCE_EDGE_BODY_SCHEMA,
        spine_object=z2_ref,
        provenance_profile=unknown_profile,
        source_context={})
    unknown_evidence = _edge_evidence(
        artifacts,
        "edges/unknown-provenance.json",
        "provenance",
        unknown_claim)
    rejects(
        lambda: SR.mint_provenance_edge(
            z2_spine,
            unknown_profile,
            {},
            [unknown_evidence],
            context),
        "unknown provenance profile",
        "no released validator")

    caller_identity = CI.mint_identity(
        "autotqft.caller-selected-edge@v1",
        "PV",
        provenance_edge["canonical_identity"]["payload"])
    caller_edge = {
        "schema": SR.PROVENANCE_EDGE_SCHEMA,
        "edge_id": caller_identity["id"],
        "canonical_identity": caller_identity,
    }
    rejects(
        lambda: SR.validate_provenance_edge(
            caller_edge, context),
        "caller-selected edge domain",
        "domain mismatch")

    wrong_exclusivity_context = replace(
        context,
        membership_validators={
            membership_profile: _profile_validator(
                "membership", membership_profile, None),
        })
    rejects(
        lambda: SR.validate_membership_edge(
            membership_edge, wrong_exclusivity_context),
        "membership validator suppresses mandatory exclusivity",
        "mandatory exclusivity semantics")

    expanded_body = copy.deepcopy(
        record_a["canonical_identity"]["payload"])
    expanded_body["ring_name"] = "forbidden-global-presentation"
    expanded_identity = SR._mint_registered(
        SR._RECORD_PROFILE, expanded_body)
    expanded_record = SR._document("record", expanded_identity)
    rejects(
        lambda: SR.validate_spine_record(
            expanded_record, context),
        "presentation-local field promoted to record",
        "invalid normalized spine-record body")

    unresolved_revision = SR.mint_spine_record(
        z2_spine,
        origin_edges=[z2_category_edge, z2_symmetry_edge],
        supersedes=[record_a],
        context=context,
        record_resolver=record_resolver)
    rejects(
        lambda: SR.validate_spine_record(
            unresolved_revision,
            context,
            record_resolver={}),
        "superseded revision absent from the closed history",
        "does not resolve")

    domains = SR.registered_domains()
    assert set(domains) == {
        "origin", "provenance", "membership",
        "relation", "correspondence", "record",
    }
    assert len(set(domains.values())) == 6
    print(
        "spine_record_test: normalized immutable edges, exact endpoint "
        "and evidence closure, lossless revisions, and typed scientific "
        "conflicts pass")
    return {
        "spine": z2_spine,
        "context": context,
        "record_history": [record_a, record_b],
        "active_record": record_b,
    }


if __name__ == "__main__":
    main()
