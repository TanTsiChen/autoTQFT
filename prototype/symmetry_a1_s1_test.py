"""Exact release, mutation, firewall, and origin controls for A1 WZW S1."""

import copy
import hashlib
import json
import os
from pathlib import Path
import sys

import jsonschema

from autotqft.evidence import exact_json as CI
import category_l0_canon as L0_CANON
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import symmetry_a1_s1 as A1
from autotqft.completion import quantum_group as A1_CONSTRUCTION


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


def _recorded_family():
    """Fixed complete test inputs, not a replacement historical run reader."""
    root = Path(HERE).parent / "symmetry/a1_s1_levels_1_4_release_v1"
    artifacts = [CI.loads_exact_json(
        (root / f"members/level-{level:04d}/artifact.json").read_text())
        for level in (1, 2, 3, 4)]
    family = CI.loads_exact_json((root / "family_replay.json").read_text())["family_replay"]
    return artifacts, family


def main():
    release_root = os.path.join(
        os.path.dirname(HERE), "symmetry/a1_s1_levels_1_4_release_v1")
    original_bytes = {p.relative_to(release_root): p.read_bytes()
                      for p in Path(release_root).rglob("*") if p.is_file()}
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    manifest = A1.load_manifest(MANIFEST_PATH)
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
        assert candidate["data_profile"] == A1_CONSTRUCTION.DATA_PROFILE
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
    level_five = A1_CONSTRUCTION.generate_primary(5)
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
    assert CI.canonical_bytes(A1_CONSTRUCTION.generate_primary(
        2, environment=clean_environment)) == CI.canonical_bytes(
            A1_CONSTRUCTION.generate_primary(2, environment=poisoned_environment))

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
        "construction_ruleset": A1_CONSTRUCTION.RULESET,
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

    # Recheck all actual mathematical consumers of the closed four-member
    # aggregate. Its old producer remains at preserved source; do not build a
    # replacement family envelope merely to exercise these propositions.
    released_artifacts, family = _recorded_family()
    assert [CI.canonical_bytes(value) for value in released_artifacts] == canonical_artifacts
    assert family["family_cover_grade"] == "FAMILY_PARAMETER_COVER_REPLAYED"
    assert family["independent_replay"] == independent
    canon, documents = L0_CANON.load_canon(os.path.dirname(HERE))
    rank_rows = {row["categorical_rank"]: row for row in canon["rank_files"]}
    identities = {rank: ORIGIN.validate_l0_replay(document["replay"],
        K2.mint_based_ring_identity, K2.validate_based_ring_identity)
        for rank, document in documents.items()}
    for artifact, member in zip(artifacts, family["members"], strict=True):
        spec = _candidate(artifact)["spec"]
        assert member["ordinary_spine_integration"] == A1.ordinary_spine_integration(spec)
        matches = [(rank, position) for rank, group in identities.items()
            for position, identity in enumerate(group, 1)
            if identity == _candidate(artifact)["based_ring_identity"]]
        match = member["released_l0_match"]
        assert matches == [(match["categorical_rank"], match["canon_position"])]
        rank, position = matches[0]
        assert match["based_ring_identity"] == identities[rank][position - 1]
        assert match["rank_file_sha256"] == rank_rows[rank]["sha256"]
        assert match["accepted_ring_sha256"] == hashlib.sha256(CI.canonical_bytes(
            documents[rank]["replay"]["rings"][position - 1])).hexdigest()
        assert member["artifact_sha256"] == hashlib.sha256(CI.canonical_bytes(artifact)).hexdigest()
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


    # Preserve the closed origin-v2 experiment's mathematical distinction in
    # the current scientific owner: one N does not identify a full category.
    # Reverify all four original R2 N/F/R inputs and both ordinary identities;
    # do not retain an unused origin envelope just to test this proposition.
    cross_root = Path(HERE).parent / (
        "symmetry/a1_s1_category_crosspath_level_1_release_v1/evidence")
    cross_original = {p: p.read_bytes() for p in cross_root.rglob("*")
                      if p.is_file()}
    cross = CI.loads_exact_json(
        cross_original[cross_root / "crosspath_replay.json"].decode())
    rows = cross["category_presentations"]
    assert len(rows) == 4
    target = family["members"][0]["ordinary_spine_integration"]
    actual_identities = []
    for ordinal, row in enumerate(rows, 1):
        f_index, r_index = divmod(ordinal - 1, 2)
        relative = (
            f"category/R2_001/solved_R2_001_{f_index + 1}_R{r_index + 1}.json")
        assert row["pair_ordinal"] == ordinal and row["spec"] == relative
        raw = cross_original[cross_root / relative]
        assert hashlib.sha256(raw).hexdigest() == row["spec_sha256"]
        actual = A1.ordinary_spine_integration(
            CI.loads_exact_json(raw.decode()))
        assert actual == row["ordinary_spine_integration"]
        assert actual["f_spine_identity"]["payload"]["based_ring_identity"] == (
            target["f_spine_identity"]["payload"]["based_ring_identity"])
        assert (actual == target) == (ordinal == 4)
        actual_identities.append(actual)
    assert len({row["r_spine_identity"]["id"]
                for row in actual_identities}) == 4
    assert cross["unique_exact_joint_f_r_match_pair_ordinal"] == 4
    assert cross["symmetry_phase"]["ordinary_spine_integration"] == target
    assert all(p.read_bytes() == raw for p, raw in cross_original.items())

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
        "construction_ruleset": A1_CONSTRUCTION.RULESET,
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
            A1_CONSTRUCTION.RULESET: A1.released_origin_adapter},
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)
    assert validated_origin == origin

    assert {p.relative_to(release_root): p.read_bytes()
            for p in Path(release_root).rglob("*") if p.is_file()} == original_bytes

    print(
        "A1 S1 release controls pass: finite manifest levels 1-4, "
        "exact q-6j N/F/R, level-5 no-cap control, source firewall, "
        "independent formula reconstruction, pentagon, both hexagons, "
        "modular cross-check, mutation rejection, exact family cover, "
        "real released-L0 matches, ordinary exact scalar spine identities, "
        "and fresh dual-origin replay")


if __name__ == "__main__":
    main()
