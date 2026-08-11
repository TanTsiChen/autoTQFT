"""Wrong-category and authority controls for symmetry origin v2."""

import copy
import hashlib
import inspect
import os

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON
import kb_identity_v2 as K2
import spine_origin as V1
import spine_origin_v2 as V2
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as CAMPAIGN
import symmetry_a1_s1_crosspath as CROSSPATH


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MANIFEST_PATH = os.path.join(
    HERE, "campaigns", "symmetry_a1_s1_release_v1.json")
RELEASE_ROOT = os.path.join(
    REPO, *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
A1_RELEASE_LEVELS = (1, 2, 3, 4)
WINDOW = {
    "categorical_rank_window_max": 7,
    "fusion_multiplicity_window_max": 1,
}


def rejects(function, label, contains=None):
    try:
        function()
    except (
            ValueError, CI.IdentityCollisionError,
            jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid symmetry origin v2 accepted: " + label)


def _identity_binding(path, identity, storage):
    raw = CI.canonical_bytes(identity)
    storage[path] = raw
    return {
        "artifact": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_identity": identity,
    }


def _fixture(level=1, *, released=None, canon_documents=None):
    if released is None:
        released = CAMPAIGN.load_evidence(
            RELEASE_ROOT, fresh_validate_members=False)
    _run, artifacts, persisted = released
    matches = [
        artifact for artifact in artifacts
        if artifact["family_member_identity"]["payload"]["coordinates"][
            "level"] == level]
    family_matches = [
        row for row in persisted["family_replay"]["members"]
        if row["level"] == level]
    if len(matches) != 1 or len(family_matches) != 1:
        raise AssertionError("released A1 fixture lacks one exact level member")
    artifact = matches[0]
    family_row = family_matches[0]
    assert family_row["family_member_identity_id"] == (
        artifact["family_member_identity"]["id"])
    candidate = artifact[
        "construction_replay_identity"]["payload"]["candidate"]
    based_ring_identity = candidate["based_ring_identity"]

    if canon_documents is None:
        _canon_manifest, canon_documents = L0_CANON.load_canon(REPO)
    l0_match = family_row["released_l0_match"]
    rank = l0_match["categorical_rank"]
    assert rank == level + 1
    l0_replay = canon_documents[rank]["replay"]
    l0_raw = CI.canonical_bytes(l0_replay)
    l0_path = "category-l0/rank-%04d/replay.json" % rank
    storage = {l0_path: l0_raw}
    category_origin = V1.category_origin_for_replay(
        l0_path,
        l0_raw,
        l0_replay,
        l0_match["canon_position"],
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)

    legacy = {
        "schema": V1.SCHEMA,
        "lane": V1.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": {
            "schema": V1.SYMMETRY_EVIDENCE_SCHEMA,
            "construction_ruleset": A1.RULESET,
            "admission_grade": A1.ADMISSION_GRADE,
            "family_manifest": _identity_binding(
                "symmetry/a1/s1/manifest.json",
                artifact["family_manifest_identity"], storage),
            "family_member": _identity_binding(
                "symmetry/a1/s1/level-%04d-member.json" % level,
                artifact["family_member_identity"], storage),
            "construction_replay": _identity_binding(
                "symmetry/a1/s1/level-%04d-replay.json" % level,
                artifact["construction_replay_identity"], storage),
            "l0_crosscheck": {
                "state": "MATCHED_REPLAYED_L0",
                "declared_window": WINDOW,
                "category_origin": category_origin,
            },
        },
    }

    def l0_validator(*, replay_binding, replay_bytes, replay):
        assert replay_bytes == l0_raw
        assert replay == l0_replay
        assert sorted(canon_documents) == list(range(1, 8))
        return {
            "claim_grade": "REPLAYED_EXHAUSTION",
            "replay_sha256": replay_binding["sha256"],
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
        }

    return (
        legacy, storage, l0_validator,
        family_row["ordinary_spine_integration"])


def _level_one_crosspath():
    _release, crosspath = CROSSPATH.validate_promoted_release(repo=REPO)
    assert crosspath["unique_exact_joint_f_r_match_pair_ordinal"] == 4
    return (
        crosspath["category_presentations"],
        crosspath["symmetry_phase"]["ordinary_spine_integration"])


def _validate(origin, storage, l0_validator):
    return V2.validate_candidate(
        origin,
        origin["evidence"]["braided_category_identity"][
            "canonical_identity"],
        artifact_loader=lambda path: storage[path],
        l0_replay_validator=l0_validator,
        released_l0_window=WINDOW,
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)


def main():
    released = CAMPAIGN.load_evidence(
        RELEASE_ROOT, fresh_validate_members=False)
    _canon_manifest, canon_documents = L0_CANON.load_canon(REPO)
    positives = {}
    for level in A1_RELEASE_LEVELS:
        legacy, storage, l0_validator, symmetry = _fixture(
            level, released=released, canon_documents=canon_documents)
        correct = V2.mint_candidate(
            legacy,
            symmetry["f_spine_identity"],
            symmetry["r_spine_identity"])
        assert _validate(correct, storage, l0_validator) == correct
        assert correct["evidence"]["legacy_origin"]["evidence"][
            "family_member"]["canonical_identity"]["payload"][
                "coordinates"]["level"] == level
        assert all(correct[field] is False for field in (
            "released_authority", "current_view_authority",
            "writer_authority", "product_authority"))
        positives[level] = (
            legacy, storage, l0_validator, symmetry, correct)
    assert len({
        row[4]["evidence"]["braided_category_identity"]["id"]
        for row in positives.values()
    }) == len(A1_RELEASE_LEVELS)

    legacy, storage, l0_validator, symmetry, correct = positives[1]
    rows, crosspath_symmetry = _level_one_crosspath()
    assert CI.compare_identity_for_write(
        symmetry["f_spine_identity"],
        crosspath_symmetry["f_spine_identity"])
    assert CI.compare_identity_for_write(
        symmetry["r_spine_identity"],
        crosspath_symmetry["r_spine_identity"])

    # The released level-1 category solve has four exact braided orbits over
    # the same based ring.  Only pair 4 is the positive-chiral A1 construction.
    for row in rows[:3]:
        other = row["ordinary_spine_integration"]
        wrong = V2.mint_candidate(
            legacy,
            other["f_spine_identity"],
            other["r_spine_identity"])
        assert wrong["based_ring_identity_id"] == (
            correct["based_ring_identity_id"])
        rejects(
            lambda wrong=wrong: _validate(
                wrong, storage, l0_validator),
            "same based ring but another exact F/R category",
            "different complete category")

    rejects(
        lambda: V2.mint_candidate(
            legacy,
            rows[0]["ordinary_spine_integration"]["f_spine_identity"],
            symmetry["r_spine_identity"]),
        "R target paired with the wrong F parent",
        "another F parent")

    weakened = copy.deepcopy(correct)
    weakened["product_authority"] = True
    rejects(
        lambda: _validate(weakened, storage, l0_validator),
        "candidate self-granted product authority")

    mutated_storage = dict(storage)
    replay_path = legacy["evidence"]["construction_replay"]["artifact"]
    mutated_storage[replay_path] = storage[replay_path] + b"\n"
    rejects(
        lambda: _validate(correct, mutated_storage, l0_validator),
        "construction replay bytes changed",
        "digest mismatch")

    mutated_during_load = copy.deepcopy(correct)

    def mutating_loader(path):
        mutated_during_load["product_authority"] = True
        return storage[path]

    rejects(
        lambda: V2.validate_candidate(
            mutated_during_load,
            symmetry["r_spine_identity"],
            artifact_loader=mutating_loader,
            l0_replay_validator=l0_validator,
            released_l0_window=WINDOW,
            mint_based_ring_identity=K2.mint_based_ring_identity,
            validate_based_ring_identity=K2.validate_based_ring_identity),
        "artifact loader mutates the origin after initial validation",
        "changed during artifact loading")

    mutated_during_l0 = copy.deepcopy(correct)

    def mutating_l0_validator(**arguments):
        mutated_during_l0["product_authority"] = True
        return l0_validator(**arguments)

    rejects(
        lambda: V2.validate_candidate(
            mutated_during_l0,
            symmetry["r_spine_identity"],
            artifact_loader=lambda path: storage[path],
            l0_replay_validator=mutating_l0_validator,
            released_l0_window=WINDOW,
            mint_based_ring_identity=K2.mint_based_ring_identity,
            validate_based_ring_identity=K2.validate_based_ring_identity),
        "L0 replay validator mutates the outer origin",
        "changed during v1 replay")

    # A self-consistent artifact cannot declare a new family manifest to be
    # released merely by setting its status field.  The v2 A1 adapter accepts
    # only the exact committed finite release identity.
    alternate_manifest = copy.deepcopy(A1.load_manifest(MANIFEST_PATH))
    alternate_manifest["id"] = "uncommitted-a1-family-control"
    alternate_manifest["parameter_points"].append({"level": 5})
    alternate_artifact = A1.build_artifact(alternate_manifest, 1)
    alternate_storage = dict(storage)
    alternate_legacy = copy.deepcopy(legacy)
    for role, identity_role in (
            ("family_manifest", "family_manifest_identity"),
            ("family_member", "family_member_identity"),
            ("construction_replay", "construction_replay_identity")):
        old_path = alternate_legacy["evidence"][role]["artifact"]
        alternate_legacy["evidence"][role] = _identity_binding(
            old_path, alternate_artifact[identity_role], alternate_storage)
    alternate = V2.mint_candidate(
        alternate_legacy,
        symmetry["f_spine_identity"],
        symmetry["r_spine_identity"])
    rejects(
        lambda: _validate(
            alternate, alternate_storage, l0_validator),
        "self-declared but uncommitted family manifest",
        "uncommitted family manifest")

    # A caller cannot replace the full-category proof with an echo callback.
    # This was an actual candidate-soundness gap in the first draft: the
    # callback could return the expected identities without reading the A1
    # construction.  The ruleset adapter is now fixed inside the module.
    assert "full_category_validators" not in inspect.signature(
        V2.validate_candidate).parameters

    unsupported_ruleset = copy.deepcopy(correct)
    unsupported_ruleset["evidence"]["legacy_origin"]["evidence"][
        "construction_ruleset"] = "caller-echo-validator@forbidden"
    rejects(
        lambda: V2.validate_candidate(
            unsupported_ruleset,
            symmetry["r_spine_identity"],
            artifact_loader=lambda path: storage[path],
            l0_replay_validator=l0_validator,
            released_l0_window=WINDOW,
            mint_based_ring_identity=K2.mint_based_ring_identity,
            validate_based_ring_identity=K2.validate_based_ring_identity),
        "caller-selected full-category ruleset validator",
        "no full-category validator")

    print(
        "symmetry origin v2 candidate test: PASS "
        "(released A1 levels 1-4 each bind their exact F/R target; the "
        "level-1 crosspath's three same-N wrong categories are rejected; all "
        "downstream authority remains false)")


if __name__ == "__main__":
    main()
