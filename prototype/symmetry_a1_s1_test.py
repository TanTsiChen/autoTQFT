"""Exact release, mutation, firewall, and origin controls for A1 WZW S1."""

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(
    HERE, "campaigns", "symmetry_a1_s1_release_v1.json")
SCHEMA_PATH = os.path.join(
    HERE, "schemas", "symmetry_a1_s1_artifact_v1.schema.json")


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
    raise AssertionError("invalid A1 S1 input accepted: " + label)


def _candidate(artifact):
    return artifact[
        "construction_replay_identity"]["payload"]["candidate"]


def _assert_no_float(value):
    if isinstance(value, float):
        raise AssertionError("A1 S1 artifact contains floating-point data")
    if isinstance(value, list):
        for item in value:
            _assert_no_float(item)
    elif isinstance(value, dict):
        for item in value.values():
            _assert_no_float(item)


def _identity_binding(path, identity, storage):
    raw = CI.canonical_bytes(identity)
    storage[path] = raw
    return {
        "artifact": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_identity": identity,
    }


def _exercise_historical_run():
    """Recorded implementation bytes are not current-attempt resume pins."""
    repo = os.path.dirname(HERE)
    root = os.path.join(repo, CAMPAIGN.RELEASE_ROOT_RELATIVE)
    with patch.object(A1, "validate_artifact", side_effect=AssertionError(
            "recorded reading must not reconstruct a category")):
        run, artifacts, replay = CAMPAIGN.load_evidence(
            root, fresh_validate_members=False)
    assert [row["level"] for row in run["parameter_points"]] == [1, 2, 3, 4]
    assert len(artifacts) == 4 and replay["run"] == run
    CAMPAIGN._validate_historical_implementation(repo, run)
    recorded = {row["file"] for row in run["implementation"]["files"]}
    rejects(lambda: CAMPAIGN._validate_run(
        run, expected_implementation_files=(*recorded, "future/control.py")),
        "historical inventory reused as a current attempt")
    actual_git = CAMPAIGN._git
    def historical_only(repo, *arguments):
        assert arguments[0] not in ("status", "rev-parse")
        assert not any("HEAD" in argument for argument in arguments)
        return actual_git(repo, *arguments)
    with patch.object(CAMPAIGN, "_git", side_effect=historical_only):
        assert CAMPAIGN.load_evidence(
            root, fresh_validate_members=False)[0] == run
        CAMPAIGN._validate_historical_implementation(repo, run)

    def remint(rows):
        changed = copy.deepcopy(run)
        changed["implementation"] = {
            "files": rows,
            "file_set_sha256": hashlib.sha256(
                CI.canonical_bytes(rows)).hexdigest(),
        }
        return changed

    rows = run["implementation"]["files"]
    for invalid in ([], rows[::-1], rows + [rows[-1]], rows[1:]):
        rejects(lambda: CAMPAIGN._validate_run(remint(invalid)),
                "empty, reordered, duplicated or manifest-less inventory")
    rejects(lambda: CAMPAIGN._validate_run(
        remint(rows[:-1]), expected_implementation_files=recorded),
        "omitted dependency in a freshly bound attempt")
    for path in ("/absolute", "../escape", "a//b", "a/./b", "a\\b", "a\0b"):
        changed = copy.deepcopy(rows)
        changed[0]["file"] = path
        rejects(lambda: CAMPAIGN._validate_run(remint(changed)),
                "nonportable recorded source path")
    changed = copy.deepcopy(rows)
    changed[-1]["sha256"] = "0" * 64
    rejects(lambda: CAMPAIGN._validate_historical_implementation(
        repo, remint(changed)), "changed historically committed source bytes")
    changed = copy.deepcopy(run)
    changed["code_snapshot"] = "0" * 40
    rejects(lambda: CAMPAIGN._validate_historical_implementation(repo, changed),
            "unavailable producing commit")
    changed = copy.deepcopy(run)
    changed["implementation"]["file_set_sha256"] = "0" * 64
    rejects(lambda: CAMPAIGN._validate_run(changed), "stale inventory digest")


def main():
    release_root = os.path.join(
        os.path.dirname(HERE), *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
    original_bytes = {p.relative_to(release_root): p.read_bytes()
                      for p in Path(release_root).rglob("*") if p.is_file()}
    _exercise_historical_run()
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    manifest = A1.load_manifest(MANIFEST_PATH)
    campaign_manifest, campaign_manifest_raw = CAMPAIGN._exact_json_file(
        MANIFEST_PATH,
        "test A1 S1 family manifest",
        require_canonical=False)
    assert campaign_manifest == manifest
    with open(MANIFEST_PATH, "rb") as manifest_handle:
        assert campaign_manifest_raw == manifest_handle.read()
    artifacts = A1.build_manifest_artifacts(manifest)
    assert len(artifacts) == 4
    assert [
        _candidate(artifact)["coordinates"]["level"]
        for artifact in artifacts
    ] == [1, 2, 3, 4]

    expected_counts = [
        (4, 1, 1),
        (10, 14, 5),
        (20, 71, 13),
        (35, 238, 26),
    ]
    canonical_artifacts = []
    for artifact, (n_count, f_count, r_count) in zip(
            artifacts, expected_counts):
        jsonschema.validate(artifact, schema)
        _assert_no_float(artifact)
        canonical_artifacts.append(CI.canonical_bytes(artifact))
        candidate = _candidate(artifact)
        level = candidate["coordinates"]["level"]
        spec = candidate["spec"]
        assert spec["labels"] == [
            str(label) for label in range(level + 1)]
        assert len(spec["N"]) == n_count
        assert len(spec["F"]) == f_count
        assert len(spec["R"]) == r_count
        assert candidate["coverage"] == {
            "fusion_nonzero_row_count": n_count,
            "required_all_nonunit_F_key_count": f_count,
            "emitted_all_nonunit_F_key_count": f_count,
            "required_all_nonunit_R_key_count": r_count,
            "emitted_all_nonunit_R_key_count": r_count,
        }
        assert candidate["qfactorial_index_max"] == 2 * level + 1
        assert candidate["data_profile"] == A1.DATA_PROFILE
        assert candidate["product_spine_eligible"] is True
        assert candidate["claim_boundaries"] == {
            "braided_fusion_category_presentation": True,
            "pentagon_and_hexagon_authority_requires_independent_replay": True,
            "compatible_unitarity_claimed": False,
            "microscopic_realization_claimed": False,
        }
    assert len(set(canonical_artifacts)) == 4

    # Fixed convention controls: level one is the positive semion orientation.
    level_one = _candidate(artifacts[0])["spec"]
    assert level_one["F"] == {
        "1|1|1|1|0|0": {"rat": [-1, 1]}}
    assert level_one["R"] == {
        "1|1|0": {
            "coeffs": [1, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 2,
        }}

    # The released manifest ends at four by proposition, not capability.  A
    # source-blind exact primary member beyond it remains constructible but
    # receives no family-coverage claim until a successor manifest lists it.
    level_five = A1.generate_primary(5)
    assert level_five["level"] == 5
    assert len(level_five["spec"]["F"]) > 238
    rejects(
        lambda: A1.build_artifact(manifest, 5),
        "unlisted level admitted under the finite manifest",
        "outside this released family manifest")

    unsorted = copy.deepcopy(manifest)
    unsorted["parameter_points"] = [{"level": 2}, {"level": 1}]
    rejects(
        lambda: A1.validate_manifest(unsorted),
        "unsorted finite parameter set",
        "finite exact set")
    external = copy.deepcopy(manifest)
    external["external_source_input_used"] = True
    rejects(
        lambda: A1.validate_manifest(external),
        "external source enabled in blind construction")
    hidden_cap = copy.deepcopy(manifest)
    hidden_cap["claim_boundaries"][
        "largest_listed_level_is_capability_boundary"] = True
    rejects(
        lambda: A1.validate_manifest(hidden_cap),
        "finite release mislabelled as a capability boundary",
        "claim boundaries")
    self_upgraded = copy.deepcopy(manifest)
    self_upgraded["claim_boundaries"][
        "compatible_unitarity_claimed"] = True
    rejects(
        lambda: A1.validate_manifest(self_upgraded),
        "N/F/R manifest self-upgraded to compatible unitarity",
        "claim boundaries")

    # The materializer explicitly removes all external-database variables.
    clean_environment = dict(os.environ)
    for name in A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        clean_environment.pop(name, None)
    poisoned_environment = dict(clean_environment)
    for name in A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        poisoned_environment[name] = HERE
    assert CI.canonical_bytes(A1.generate_primary(
        2, environment=clean_environment)) == CI.canonical_bytes(
            A1.generate_primary(2, environment=poisoned_environment))

    # Primary regeneration rejects any exact F mutation.  Independently, the
    # second q-6j implementation and the general verifier reject it without
    # relying on identity-digest failure.
    changed = copy.deepcopy(artifacts[0])
    changed_candidate = _candidate(changed)
    changed_candidate["spec"]["F"]["1|1|1|1|0|0"] = {
        "rat": [1, 1]}
    rejects(
        lambda: A1.validate_artifact(changed),
        "changed F value under a stale construction identity",
        "digest does not bind")
    independent = A1.independent_replay(
        artifacts,
        rejected=[{
            "label": "changed level-one F value",
            "artifact": changed,
        }])
    assert independent == {
        "schema": A1.INDEPENDENT_SCHEMA,
        "construction_ruleset": A1.RULESET,
        "admission_grade": A1.ADMISSION_GRADE,
        "replayed_levels": [1, 2, 3, 4],
        "F_key_counts": [1, 14, 71, 238],
        "R_key_counts": [1, 5, 13, 26],
        "modular_classes": ["MTC_pseudounitary"] * 4,
        "formula_reconstruction_passed": True,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "fresh_general_verifier_replay_passed": True,
    }

    # The family-level claim is the exact finite manifest, not four unrelated
    # positive examples.  It also crosses the two proposal coordinates only at
    # their proper layers: one unique released L0 based-ring leaf and the
    # ordinary exact scalar F/R spine identity.
    family = A1.build_family_replay(
        manifest,
        artifacts,
        repo=os.path.dirname(HERE),
        independent_replay_result=independent)
    assert family["family_cover_grade"] == A1.FAMILY_COVER_GRADE
    assert family["parameter_points"] == [
        {"level": 1}, {"level": 2}, {"level": 3}, {"level": 4}]
    assert [
        (row["level"],
         row["released_l0_match"]["categorical_rank"],
         row["released_l0_match"]["canon_position"])
        for row in family["members"]
    ] == [(1, 2, 1), (2, 3, 1), (3, 4, 2), (4, 5, 3)]
    assert all(
        row["ordinary_spine_integration"][
            "fusion_equivalence_ruleset"] == "equivalence@v1" and
        row["ordinary_spine_integration"][
            "braided_equivalence_ruleset"] ==
                "equivalence@v1-joint-fr-gauge@2"
        for row in family["members"])
    assert len({
        row["ordinary_spine_integration"]["r_spine_identity"]["id"]
        for row in family["members"]
    }) == 4


    # The committed writer release must be exactly the family just freshly
    # reconstructed above.  Historical implementation bytes are authenticated
    # at the bound producer commit; no second mathematical replay is needed
    # merely to compare the same in-process exact result with persisted bytes.
    released_run, released_artifacts, released = CAMPAIGN.load_evidence(
        release_root, fresh_validate_members=False)
    CAMPAIGN._validate_historical_implementation(
        os.path.dirname(HERE), released_run)
    assert released_run["code_snapshot"] == (
        "613ebcf9f469d8031bf8b135510661c9dac2400e")
    assert [CI.canonical_bytes(value) for value in released_artifacts] == [
        CI.canonical_bytes(value) for value in artifacts]
    assert released["family_replay"] == family
    assert released["checks"] == CAMPAIGN.REPLAY_CHECKS
    # Exercise both reader entries against the complete result computed above,
    # not a fabricated positive or a second identical mathematical execution.
    def completed_family(manifest, supplied, *, repo):
        assert manifest == campaign_manifest and supplied == artifacts
        assert repo == os.path.dirname(HERE)
        return family
    with patch.object(A1, "build_family_replay", side_effect=completed_family) as replay:
        assert CAMPAIGN.validate_campaign(MANIFEST_PATH, release_root) == released
        assert CAMPAIGN.validate_promoted_release() == released
        assert replay.call_count == 2
        with tempfile.TemporaryDirectory(prefix="a1-wrong-manifest-") as temporary:
            wrong_manifest = Path(temporary) / "manifest.json"
            wrong_manifest.write_bytes(campaign_manifest_raw + b" ")
            rejects(lambda: CAMPAIGN.validate_campaign(wrong_manifest, release_root),
                    "changed historical manifest", "manifest binding")
            assert replay.call_count == 2

    # The fixed writer is retired. Read its complete retained output without
    # algebra, and corrupt only a disposable copy to exercise the same guards.
    with patch.object(A1, "validate_artifact", side_effect=AssertionError(
            "recorded reading must not reconstruct a category")):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-a1-s1-campaign-test-") as run_root:
            shutil.copytree(release_root, run_root, dirs_exist_ok=True)
            persisted = released
            loaded_run, loaded_artifacts, loaded_replay = (
                CAMPAIGN.load_evidence(run_root, fresh_validate_members=False))
            assert loaded_run == released_run
            assert [CI.canonical_bytes(value) for value in loaded_artifacts] == [
                CI.canonical_bytes(value) for value in artifacts]
            assert loaded_replay == persisted

            replay_path = os.path.join(
                run_root, CAMPAIGN.REPLAY_FILE)
            escaped = copy.deepcopy(persisted)
            escaped["persisted_members"][0]["artifact"] = "../artifact.json"
            with open(replay_path, "wb") as handle:
                handle.write(CI.canonical_bytes(escaped))
            rejects(
                lambda: CAMPAIGN.load_evidence(run_root, fresh_validate_members=False),
                "persisted member path escaped its exact evidence slot",
                "member binding is malformed")
            with open(replay_path, "wb") as handle:
                handle.write(CI.canonical_bytes(persisted))

            changed_path = os.path.join(
                run_root,
                "members",
                "level-0001",
                "family_member_identity.json")
            changed_identity = copy.deepcopy(
                artifacts[0]["family_member_identity"])
            changed_identity["payload"]["coverage_ordinal"] = 2
            with open(changed_path, "wb") as handle:
                handle.write(CI.canonical_bytes(changed_identity))
            rejects(
                lambda: CAMPAIGN.load_evidence(run_root, fresh_validate_members=False),
                "mutated recorded family-member identity",
                "identity differs")

    # A released symmetry origin gets authority only through a fresh replay,
    # and every member inside the real released ranks-1--7 L0 window carries
    # the separate matching category-coordinate origin.  The test validator
    # below authorizes only the already validated committed canon bytes; the
    # production clean-genesis writer still supplies its fixed fresh L0 replay
    # validator.
    first = artifacts[0]
    manifest_identity = first["family_manifest_identity"]
    member_identity = first["family_member_identity"]
    replay_identity = first["construction_replay_identity"]
    candidate = _candidate(first)
    based_ring_identity = candidate["based_ring_identity"]
    storage = {}
    canon_manifest, canon_documents = L0_CANON.load_canon(
        os.path.dirname(HERE))
    rank_document = canon_documents[2]
    l0_replay = rank_document["replay"]
    l0_replay_raw = CI.canonical_bytes(l0_replay)
    l0_replay_path = "category-l0/rank-0002/replay.json"
    storage[l0_replay_path] = l0_replay_raw
    category_origin = ORIGIN.category_origin_for_replay(
        l0_replay_path,
        l0_replay_raw,
        l0_replay,
        family["members"][0]["released_l0_match"]["canon_position"],
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)

    def released_canon_validator(
            *, replay_binding, replay_bytes, replay):
        assert replay_bytes == l0_replay_raw
        assert replay == l0_replay
        assert canon_manifest["release_sha256"] == family[
            "released_l0_canon"]["release_sha256"]
        return {
            "claim_grade": "REPLAYED_EXHAUSTION",
            "replay_sha256": replay_binding["sha256"],
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
        }

    evidence = {
        "schema": ORIGIN.SYMMETRY_EVIDENCE_SCHEMA,
        "construction_ruleset": A1.RULESET,
        "admission_grade": A1.ADMISSION_GRADE,
        "family_manifest": _identity_binding(
            "symmetry/a1/s1/manifest.json",
            manifest_identity,
            storage),
        "family_member": _identity_binding(
            "symmetry/a1/s1/level-1-member.json",
            member_identity,
            storage),
        "construction_replay": _identity_binding(
            "symmetry/a1/s1/level-1-replay.json",
            replay_identity,
            storage),
        "l0_crosscheck": {
            "state": "MATCHED_REPLAYED_L0",
            "declared_window": {
                "categorical_rank_window_max": 7,
                "fusion_multiplicity_window_max": 1,
            },
            "category_origin": category_origin,
        },
    }
    origin = {
        "schema": ORIGIN.SCHEMA,
        "lane": ORIGIN.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": evidence,
    }
    validated_origin = ORIGIN.validate_spine_origin(
        origin,
        based_ring_identity,
        artifact_loader=lambda path: storage[path],
        l0_replay_validator=released_canon_validator,
        released_l0_window={
            "categorical_rank_window_max": 7,
            "fusion_multiplicity_window_max": 1,
        },
        symmetry_validators={
            A1.RULESET: A1.released_origin_adapter},
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)
    assert validated_origin == origin

    assert {p.relative_to(release_root): p.read_bytes()
            for p in Path(release_root).rglob("*") if p.is_file()} == original_bytes
    for name in ("_write_or_compare", "_persist_member", "materialize_evidence",
                 "run_campaign", "promote_campaign"):
        assert not hasattr(CAMPAIGN, name)

    print(
        "A1 S1 release controls pass: finite manifest levels 1-4, "
        "exact q-6j N/F/R, level-5 no-cap control, source firewall, "
        "independent formula reconstruction, pentagon, both hexagons, "
        "modular cross-check, mutation rejection, exact family cover, "
        "real released-L0 matches, ordinary exact scalar spine identities, "
        "and fresh dual-origin replay")


if __name__ == "__main__":
    main()
