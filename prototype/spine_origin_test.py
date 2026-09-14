"""Fail-closed controls for the proposed typed product-spine origin."""

import copy
import hashlib
import json
import os
import sys
import tempfile
import types

import jsonschema

from autotqft.evidence import exact_json as CI
import kb_identity_v2 as K2
import spine_origin as ORIGIN


HERE = os.path.dirname(os.path.abspath(__file__))
RELEASED_L0_WINDOW = {
    "categorical_rank_window_max": 6,
    "fusion_multiplicity_window_max": 1,
}


def rejects(function, label, contains=None):
    try:
        function()
    except (
            ValueError,
            CI.IdentityCollisionError,
            jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid typed spine origin accepted: " + label)


def _z2_leaf():
    return {
        "schema": "l0-accepted-ring@v1",
        "rank": 2,
        "dual": [1, 2],
        "aut_order": 1,
        "pair_count": 0,
        "canonical_cellvec": [0],
        "N": [
            ["1", "1", "1", 1],
            ["1", "2", "2", 1],
            ["2", "1", "2", 1],
            ["2", "2", "1", 1],
        ],
    }


def _l0_replay(leaf):
    rings = [leaf]
    return {
        "schema": "l0-exhaustion-replay@v1",
        "plan_id": "L0P-sha256-" + "1" * 64,
        "plan_sha256": "2" * 64,
        "code_snapshot": "3" * 40,
        "enumerator_ruleset":
            "enum-multfree@v1-duality-frobenius-associativity-stabilizer",
        "rank": leaf["rank"],
        "fusion_multiplicity_window_max": 1,
        "replayed_subtrees": 1,
        "accepted_ring_count": len(rings),
        "accepted_ring_encoding": "canonical-exact-json-lines@v1",
        "accepted_ring_list_sha256": hashlib.sha256(b"\n".join(
            CI.canonical_bytes(ring) for ring in rings)).hexdigest(),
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
        "rings": rings,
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
        based_ring_identity, suffix, l0_crosscheck, artifacts):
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
            "member": suffix,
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
    evidence = {
        "schema": ORIGIN.SYMMETRY_EVIDENCE_SCHEMA,
        "construction_ruleset": "wzw-control@v1",
        "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
        "family_manifest": _identity_binding(
            "symmetry/%s-manifest.json" % suffix,
            manifest,
            artifacts),
        "family_member": _identity_binding(
            "symmetry/%s-member.json" % suffix,
            member,
            artifacts),
        "construction_replay": _identity_binding(
            "symmetry/%s-replay.json" % suffix,
            replay,
            artifacts),
        "l0_crosscheck": l0_crosscheck,
    }
    origin = {
        "schema": ORIGIN.SCHEMA,
        "lane": ORIGIN.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": evidence,
    }

    def validator(
            *, evidence, artifacts, expected_based_ring_identity):
        manifest_payload = artifacts["family_manifest"]["payload"]
        member_payload = artifacts["family_member"]["payload"]
        replay_payload = artifacts["construction_replay"]["payload"]
        if (
                manifest_payload["family"] != "A1" or
                member_payload["family_manifest_id"] !=
                    artifacts["family_manifest"]["id"] or
                replay_payload["family_member_id"] !=
                    artifacts["family_member"]["id"] or
                replay_payload["admission_grade"] !=
                    ORIGIN.FULL_CATEGORY_GRADE or
                evidence["admission_grade"] !=
                    ORIGIN.FULL_CATEGORY_GRADE):
            raise ValueError("symmetry construction control is inconsistent")
        return {
            "admission_grade": replay_payload["admission_grade"],
            "based_ring_identity":
                replay_payload["based_ring_identity"],
        }

    return origin, validator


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


def _validate(
        origin, expected, artifacts, validators=None,
        l0_replay_validator=_released_l0_replay_control,
        released_l0_window=RELEASED_L0_WINDOW):
    return ORIGIN.validate_spine_origin(
        origin,
        expected,
        artifact_loader=lambda path: artifacts[path],
        l0_replay_validator=l0_replay_validator,
        released_l0_window=released_l0_window,
        symmetry_validators=validators or {},
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)


def main():
    schema = json.load(open(os.path.join(
        HERE, "schemas", "spine_origin_v1_proposal.schema.json")))
    jsonschema.Draft202012Validator.check_schema(schema)
    root_loader = ORIGIN.artifact_loader_from_root(HERE)
    for unsafe_path in (
            "/absolute.json",
            "../escape.json",
            "nested/../escape.json",
            "windows\\machine.json",
            "double//segment.json",
            "trailing/"):
        rejects(
            lambda path=unsafe_path: root_loader(path),
            "nonportable origin artifact path " + unsafe_path,
            "not portable")

    artifacts = {}
    replay = _l0_replay(_z2_leaf())
    replay_raw = CI.canonical_bytes(replay)
    replay_path = "l0/rank-2/replay.json"
    artifacts[replay_path] = replay_raw
    category_origin = ORIGIN.category_origin_for_replay(
        replay_path,
        replay_raw,
        replay,
        1,
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)
    z2_identity = K2.mint_based_ring_identity(
        ["1", "2"], "1", replay["rings"][0]["N"])
    assert category_origin["based_ring_identity_id"] == z2_identity["id"]
    assert _validate(
        category_origin, z2_identity, artifacts) == category_origin
    jsonschema.validate(category_origin, schema)

    with tempfile.TemporaryDirectory() as evidence_root:
        campaign_root = os.path.join(
            evidence_root, "l0", "rank-2")
        os.makedirs(campaign_root)
        persisted_replay = os.path.join(
            campaign_root, "replay.json")
        with open(persisted_replay, "wb") as handle:
            handle.write(replay_raw)
        with open(
                os.path.join(campaign_root, "plan.json"),
                "wb") as handle:
            handle.write(b"{}")
        commands = []

        def successful_reexecution(command):
            commands.append(command)
            with open(command[-1], "wb") as handle:
                handle.write(replay_raw)
            return types.SimpleNamespace(returncode=0)

        julia_replay_validator = (
            ORIGIN._l0_replay_validator_from_julia(
                evidence_root=evidence_root,
                julia_executable=sys.executable,
                julia_project=os.path.join(HERE, "jl"),
                campaign_script=os.path.join(
                    HERE, "jl", "l0_exhaustion_campaign.jl"),
                command_runner=successful_reexecution))
        assert ORIGIN.validate_spine_origin(
            category_origin,
            z2_identity,
            artifact_loader=ORIGIN.artifact_loader_from_root(
                evidence_root),
            l0_replay_validator=julia_replay_validator,
            released_l0_window=RELEASED_L0_WINDOW,
            symmetry_validators={},
            mint_based_ring_identity=K2.mint_based_ring_identity,
            validate_based_ring_identity=
                K2.validate_based_ring_identity) == category_origin
        assert len(commands) == 1
        assert commands[0][3] == "replay"
        assert commands[0][4] == os.path.realpath(campaign_root)

        def changed_reexecution(command):
            with open(command[-1], "wb") as handle:
                handle.write(b"{}")
            return types.SimpleNamespace(returncode=0)

        changed_replay_validator = (
            ORIGIN._l0_replay_validator_from_julia(
                evidence_root=evidence_root,
                julia_executable=sys.executable,
                julia_project=os.path.join(HERE, "jl"),
                campaign_script=os.path.join(
                    HERE, "jl", "l0_exhaustion_campaign.jl"),
                command_runner=changed_reexecution))
        rejects(
            lambda: changed_replay_validator(
                replay_binding=category_origin["evidence"]["replay"],
                replay_bytes=replay_raw,
                replay=replay),
            "fresh L0 reexecution changes exact replay bytes",
            "changed replay bytes")

        failed_replay_validator = (
            ORIGIN._l0_replay_validator_from_julia(
                evidence_root=evidence_root,
                julia_executable=sys.executable,
                julia_project=os.path.join(HERE, "jl"),
                campaign_script=os.path.join(
                    HERE, "jl", "l0_exhaustion_campaign.jl"),
                command_runner=lambda _command:
                    types.SimpleNamespace(returncode=1)))
        rejects(
            lambda: failed_replay_validator(
                replay_binding=category_origin["evidence"]["replay"],
                replay_bytes=replay_raw,
                replay=replay),
            "failed fresh L0 reexecution",
            "fresh reexecution failed")

    rejects(
        lambda: _validate(
            category_origin,
            z2_identity,
            artifacts,
            l0_replay_validator=None),
        "category replay without released replay authority",
        "no released L0 replay validator")

    rejects(
        lambda: _validate(
            category_origin,
            z2_identity,
            artifacts,
            released_l0_window={
                "categorical_rank_window_max": 1,
                "fusion_multiplicity_window_max": 1,
            }),
        "category replay outside the released L0 window",
        "outside the released L0 window")

    changed_binding = copy.deepcopy(category_origin)
    changed_binding["evidence"]["accepted_ring_sha256"] = "0" * 64
    rejects(
        lambda: _validate(changed_binding, z2_identity, artifacts),
        "changed accepted-ring digest",
        "leaf digest")

    changed_replay = copy.deepcopy(replay)
    changed_replay["plan_id"] = "L0P-sha256-" + "9" * 64
    changed_raw = CI.canonical_bytes(changed_replay)
    changed_path = "l0/changed-rank-2/replay.json"
    artifacts[changed_path] = changed_raw
    changed_origin = copy.deepcopy(category_origin)
    changed_origin["evidence"]["replay"] = {
        "artifact": changed_path,
        "sha256": hashlib.sha256(changed_raw).hexdigest(),
    }
    rejects(
        lambda: _validate(changed_origin, z2_identity, artifacts),
        "changed replay under a recomputed artifact hash",
        "does not bind")

    invalid_leaf = _z2_leaf()
    invalid_leaf["canonical_cellvec"] = [1]
    invalid_leaf["N"][-1] = ["2", "2", "2", 1]
    invalid_replay = _l0_replay(invalid_leaf)
    invalid_raw = CI.canonical_bytes(invalid_replay)
    rejects(
        lambda: ORIGIN.category_origin_for_replay(
            "l0/rank-2/invalid-replay.json",
            invalid_raw,
            invalid_replay,
            1,
            K2.mint_based_ring_identity,
            K2.validate_based_ring_identity),
        "self-consistent metadata around a non-based-ring leaf",
        "independent exact based-ring replay")

    wrong_rank_replay = copy.deepcopy(replay)
    wrong_rank_replay["rank"] = 3
    rejects(
        lambda: ORIGIN.category_origin_for_replay(
            "l0/rank-3/wrong-rank-replay.json",
            CI.canonical_bytes(wrong_rank_replay),
            wrong_rank_replay,
            1,
            K2.mint_based_ring_identity,
            K2.validate_based_ring_identity),
        "L0 replay whose leaf has a different categorical rank",
        "accepted-ring union")

    large_coefficient = 2 ** 100
    large_identity = K2.mint_based_ring_identity(
        ["1", "x"], "1", [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", large_coefficient],
        ])
    outside_crosscheck = {
        "state": "OUTSIDE_DECLARED_L0_WINDOW",
        "declared_window": RELEASED_L0_WINDOW,
        "observed_categorical_rank": 2,
        "observed_fusion_multiplicity_max": large_coefficient,
        "outside_coordinates": ["fusion_multiplicity"],
    }
    outside_origin, outside_validator = _symmetry_origin(
        large_identity, "outside", outside_crosscheck, artifacts)
    assert _validate(
        outside_origin,
        large_identity,
        artifacts,
        {"wzw-control@v1": outside_validator}) == outside_origin
    jsonschema.validate(outside_origin, schema)

    rejects(
        lambda: _validate(
            outside_origin, large_identity, artifacts),
        "unregistered symmetry construction ruleset",
        "no released validator")

    self_selected_window = copy.deepcopy(outside_origin)
    self_selected_window["evidence"]["l0_crosscheck"][
        "declared_window"] = {
            "categorical_rank_window_max": 1,
            "fusion_multiplicity_window_max": 1,
        }
    self_selected_window["evidence"]["l0_crosscheck"][
        "outside_coordinates"] = [
            "categorical_rank",
            "fusion_multiplicity",
        ]
    rejects(
        lambda: _validate(
            self_selected_window,
            large_identity,
            artifacts,
            {"wzw-control@v1": outside_validator}),
        "symmetry record self-selects a smaller L0 window",
        "does not use the released L0 window")

    false_outside = copy.deepcopy(outside_origin)
    false_outside["evidence"]["l0_crosscheck"][
        "observed_fusion_multiplicity_max"] = 1
    rejects(
        lambda: _validate(
            false_outside,
            large_identity,
            artifacts,
            {"wzw-control@v1": outside_validator}),
        "false outside-window coordinates",
        "falsely claims")

    def wrong_ring_validator(**_kwargs):
        return {
            "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
            "based_ring_identity": z2_identity,
        }

    rejects(
        lambda: _validate(
            outside_origin,
            large_identity,
            artifacts,
            {"wzw-control@v1": wrong_ring_validator}),
        "symmetry validator returns a different exact based ring",
        "different based ring")

    matched_crosscheck = {
        "state": "MATCHED_REPLAYED_L0",
        "declared_window": RELEASED_L0_WINDOW,
        "category_origin": category_origin,
    }
    matched_origin, matched_validator = _symmetry_origin(
        z2_identity, "matched", matched_crosscheck, artifacts)
    assert _validate(
        matched_origin,
        z2_identity,
        artifacts,
        {"wzw-control@v1": matched_validator}) == matched_origin

    missing_match = copy.deepcopy(matched_origin)
    missing_match["evidence"]["l0_crosscheck"] = {
        "state": "OUTSIDE_DECLARED_L0_WINDOW",
        "declared_window": {
            "categorical_rank_window_max": 6,
            "fusion_multiplicity_window_max": 1,
        },
        "observed_categorical_rank": 2,
        "observed_fusion_multiplicity_max": 1,
        "outside_coordinates": ["categorical_rank"],
    }
    rejects(
        lambda: _validate(
            missing_match,
            z2_identity,
            artifacts,
            {"wzw-control@v1": matched_validator}),
        "in-window symmetry object without an L0 match",
        "falsely claims")

    print(
        "spine_origin_test: category L0 binding, symmetry construction "
        "binding, window cross-checks, and fail-closed controls pass")


if __name__ == "__main__":
    main()
