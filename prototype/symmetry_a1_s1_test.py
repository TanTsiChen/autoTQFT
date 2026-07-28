"""Exact release, mutation, firewall, and origin controls for A1 WZW S1."""

import copy
import hashlib
import json
import os
import sys

import jsonschema

import canonical_identity as CI
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import symmetry_a1_s1 as A1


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


def main():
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

    # A released symmetry origin gets authority only through a fresh replay.
    first = artifacts[0]
    manifest_identity = first["family_manifest_identity"]
    member_identity = first["family_member_identity"]
    replay_identity = first["construction_replay_identity"]
    candidate = _candidate(first)
    based_ring_identity = candidate["based_ring_identity"]
    storage = {}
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
            "state": "OUTSIDE_DECLARED_L0_WINDOW",
            "declared_window": {
                "categorical_rank_window_max": 1,
                "fusion_multiplicity_window_max": 1,
            },
            "observed_categorical_rank": 2,
            "observed_fusion_multiplicity_max": 1,
            "outside_coordinates": ["categorical_rank"],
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
        l0_replay_validator=None,
        released_l0_window={
            "categorical_rank_window_max": 1,
            "fusion_multiplicity_window_max": 1,
        },
        symmetry_validators={
            A1.RULESET: A1.released_origin_adapter},
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)
    assert validated_origin == origin

    print(
        "A1 S1 release controls pass: finite manifest levels 1-4, "
        "exact q-6j N/F/R, level-5 no-cap control, source firewall, "
        "independent formula reconstruction, pentagon, both hexagons, "
        "modular cross-check, mutation rejection, and fresh origin replay")


if __name__ == "__main__":
    main()
