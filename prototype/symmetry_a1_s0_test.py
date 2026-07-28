"""Exact positive and fail-closed controls for the A1 WZW S0 pilot."""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import jsonschema

import canonical_identity as CI
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import symmetry_a1_s0 as A1


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST_PATH = os.path.join(
    HERE, "campaigns", "symmetry_a1_s0_pilot_v1.json")
SCHEMA_PATH = os.path.join(
    HERE, "schemas",
    "symmetry_a1_s0_artifact_proposal_v1.schema.json")
EXTERNAL_SOURCE_ENVIRONMENT = {
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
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
    raise AssertionError("invalid A1 S0 input accepted: " + label)


def _candidate(artifact):
    return artifact[
        "construction_replay_identity"]["payload"]["candidate"]


def _identity_binding(path, identity, storage):
    raw = CI.canonical_bytes(identity)
    storage[path] = raw
    return {
        "artifact": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_identity": identity,
    }


def _intrinsic_candidate(candidate):
    projection = copy.deepcopy(candidate)
    projection.pop("family_member_id")
    return projection


def _assert_no_float(value):
    if isinstance(value, float):
        raise AssertionError("A1 S0 artifact contains floating-point data")
    if isinstance(value, list):
        for item in value:
            _assert_no_float(item)
    elif isinstance(value, dict):
        for item in value.values():
            _assert_no_float(item)


def _subprocess_digest(environment):
    code = r"""
import hashlib
import sys
sys.path.insert(0, "prototype")
import canonical_identity as CI
import symmetry_a1_s0 as A1
manifest = A1.load_manifest(
    "prototype/campaigns/symmetry_a1_s0_pilot_v1.json")
artifacts = A1.build_manifest_artifacts(manifest)
print(hashlib.sha256(b"\n".join(
    CI.canonical_bytes(artifact)
    for artifact in artifacts)).hexdigest())
"""
    completed = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=environment,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE)
    return completed.stdout.strip()


def _independent_julia_replay(artifacts, rejected):
    julia = os.environ.get("JULIA_BIN", "").strip()
    if not julia:
        raise AssertionError(
            "JULIA_BIN is required for independent A1 S0 replay")
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT",
        os.path.join(HERE, "jl"))
    script = os.path.join(
        HERE, "jl", "symmetry_a1_s0_replay.jl")
    document = {
        "accepted": artifacts,
        "rejected": rejected,
    }
    with tempfile.TemporaryDirectory() as temporary:
        control_path = os.path.join(
            temporary, "a1-s0-controls.json")
        with open(control_path, "w", encoding="utf-8") as handle:
            json.dump(
                document,
                handle,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True)
        completed = subprocess.run(
            [
                julia,
                "--project=" + project,
                "--startup-file=no",
                script,
                control_path,
            ],
            cwd=ROOT,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
        if completed.returncode != 0:
            raise AssertionError(
                "independent Julia A1 S0 replay failed:\n" +
                completed.stderr)
    return json.loads(completed.stdout)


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

    canonical_artifacts = []
    for artifact in artifacts:
        assert A1.validate_artifact(artifact) == artifact
        jsonschema.validate(artifact, schema)
        _assert_no_float(artifact)
        canonical_artifacts.append(CI.canonical_bytes(artifact))
        candidate = _candidate(artifact)
        level = candidate["coordinates"]["level"]
        assert candidate["simple_objects"] == [
            str(label) for label in range(level + 1)]
        assert candidate["coefficient_field"][
            "primitive_root_order"] == 8 * (level + 2)
        assert candidate["admission_grade"] == (
            "EXACT_N_ST_PRESENT")
        assert candidate["product_spine_eligible"] is False
        assert candidate["absent_layers"] == [
            "F", "R", "categorical_refinement_children",
            "microscopic_realization"]
        assert all(candidate["exact_checks"].values())
    assert len(set(canonical_artifacts)) == 4

    # Fixed low-level controls are independent of external catalogue labels.
    level_one = _candidate(artifacts[0])
    field_one = A1._field(1)
    s_one = [
        [field_one.deserialize(value) for value in row]
        for row in level_one["S_tilde"]
    ]
    assert s_one == [
        [field_one.one, field_one.one],
        [field_one.one, field_one.negate(field_one.one)],
    ]
    assert field_one.deserialize(level_one["theta"][1]) == (
        field_one.zeta_power(6))
    assert field_one.deserialize(
        level_one["topological_anomaly_phase"]) == (
            field_one.zeta_power(3))
    assert level_one["wzw_central_charge_lift"] == {
        "rat": [1, 1]}
    total_dimension_one = field_one.deserialize(
        level_one["total_quantum_dimension"])
    global_dimension_one = field_one.deserialize(
        level_one["global_dimension"])
    assert global_dimension_one == field_one.scale(
        field_one.one, 2)
    assert field_one.multiply(
        total_dimension_one, total_dimension_one) == (
            global_dimension_one)

    level_two = _candidate(artifacts[1])
    field_two = A1._field(2)
    dimension_two = field_two.deserialize(
        level_two["quantum_dimensions"][1])
    assert field_two.multiply(dimension_two, dimension_two) == (
        field_two.scale(field_two.one, 2))
    assert field_two.deserialize(level_two["S_tilde"][1][1]) == (
        field_two.zero)
    assert field_two.deserialize(level_two["theta"][2]) == (
        field_two.negate(field_two.one))
    assert level_two["wzw_central_charge_lift"] == {
        "rat": [3, 2]}
    assert field_two.deserialize(
        level_two["topological_anomaly_phase"]) == (
            field_two.zeta_power(6))

    # The family window is explicit and extensible.  Enlarging it changes
    # coverage-lineage identities, but not the intrinsic mathematical data at
    # any already-covered coordinate.
    rejects(
        lambda: A1.build_artifact(manifest, 5),
        "unlisted family parameter",
        "outside this family manifest")
    expanded_manifest = copy.deepcopy(manifest)
    expanded_manifest["id"] = (
        "a1-simply-connected-s0-structural-pilot-v1-plus-level-5")
    expanded_manifest["parameter_points"].append({"level": 5})
    expanded_artifacts = A1.build_manifest_artifacts(
        expanded_manifest)
    assert len(expanded_artifacts) == 5
    for old, expanded in zip(artifacts, expanded_artifacts[:4]):
        assert CI.canonical_bytes(
            _intrinsic_candidate(_candidate(old))) == (
                CI.canonical_bytes(
                    _intrinsic_candidate(_candidate(expanded))))
    assert _candidate(expanded_artifacts[-1])[
        "coordinates"]["level"] == 5

    unsorted_manifest = copy.deepcopy(manifest)
    unsorted_manifest["parameter_points"] = [
        {"level": 2}, {"level": 1}]
    rejects(
        lambda: A1.validate_manifest(unsorted_manifest),
        "unsorted family parameter set",
        "finite exact set")
    duplicate_manifest = copy.deepcopy(manifest)
    duplicate_manifest["parameter_points"].append({"level": 4})
    rejects(
        lambda: A1.validate_manifest(duplicate_manifest),
        "duplicate family parameter",
        "finite exact set")
    external_manifest = copy.deepcopy(manifest)
    external_manifest["external_source_input_used"] = True
    rejects(
        lambda: A1.validate_manifest(external_manifest),
        "external input in a production-blind manifest")
    product_manifest = copy.deepcopy(manifest)
    product_manifest["product_spine_eligible"] = True
    rejects(
        lambda: A1.validate_manifest(product_manifest),
        "S0 manifest marked product eligible")

    # A fresh process produces byte-identical artifacts whether external
    # database variables are absent or poisoned with existing local paths.
    clean_environment = dict(os.environ)
    for name in EXTERNAL_SOURCE_ENVIRONMENT:
        clean_environment.pop(name, None)
    poisoned_environment = dict(clean_environment)
    for name in EXTERNAL_SOURCE_ENVIRONMENT:
        poisoned_environment[name] = ROOT
    assert _subprocess_digest(clean_environment) == (
        _subprocess_digest(poisoned_environment))

    base_candidate = _candidate(artifacts[0])

    def changed_candidate(field_name, replacement):
        candidate = copy.deepcopy(base_candidate)
        candidate[field_name] = replacement(candidate[field_name])
        return lambda: A1.validate_candidate(candidate)

    rejects(
        changed_candidate(
            "fusion_coefficients", lambda rows: rows[:-1]),
        "changed exact fusion table",
        "fusion presentation")
    rejects(
        changed_candidate(
            "S_tilde",
            lambda matrix: [
                [
                    field_one.serialize(field_one.zero)
                    if row == 0 and column == 1 else value
                    for column, value in enumerate(values)
                ]
                for row, values in enumerate(matrix)
            ]),
        "changed S-tilde entry",
        "formula replay")
    rejects(
        changed_candidate(
            "theta",
            lambda twists: [
                twists[0],
                field_one.serialize(field_one.one)]),
        "changed theta entry",
        "formula replay")
    for field_name in (
            "global_dimension",
            "total_quantum_dimension",
            "topological_anomaly_phase"):
        rejects(
            changed_candidate(
                field_name,
                lambda _value: field_one.serialize(field_one.zero)),
            "changed " + field_name,
            field_name)
    rejects(
        changed_candidate(
            "wzw_central_charge_lift",
            lambda _charge: {"rat": [5, 1]}),
        "changed WZW central-charge lift",
        "central-charge lift")
    rejects(
        changed_candidate(
            "admission_grade",
            lambda _grade: ORIGIN.FULL_CATEGORY_GRADE),
        "S0 self-upgraded to a full category",
        "shape or grade")
    rejects(
        changed_candidate(
            "absent_layers",
            lambda layers: [
                layer for layer in layers if layer != "F"]),
        "S0 hides its absent F-symbol layer",
        "shape or grade")
    rejects(
        changed_candidate(
            "exact_checks",
            lambda checks: dict(checks, gauss=False)),
        "changed exact-check verdict",
        "shape or grade")
    rejects(
        lambda: field_one.deserialize(
            [[2, 2]] + [[0, 1]] * (field_one.degree - 1)),
        "unreduced rational coefficient",
        "not reduced")

    stale_artifact = copy.deepcopy(artifacts[0])
    stale_artifact["family_member_identity"] = (
        artifacts[1]["family_member_identity"])
    rejects(
        lambda: A1.validate_artifact(stale_artifact),
        "member identity from another coordinate")
    changed_identity = copy.deepcopy(artifacts[0])
    changed_identity["construction_replay_identity"][
        "payload"]["candidate"]["theta"][1] = (
            field_one.serialize(field_one.one))
    rejects(
        lambda: A1.validate_artifact(changed_identity),
        "changed replay payload under a stale identity digest",
        "digest does not bind")

    # The exact S0 replay can implement the symmetry-validator call shape, but
    # returns only its honest partial grade.  The product-origin boundary must
    # reject it even when a caller tries to label the evidence FULL.
    identity_storage = {}
    first_artifact = artifacts[0]
    manifest_identity = first_artifact[
        "family_manifest_identity"]
    member_identity = first_artifact[
        "family_member_identity"]
    replay_identity = first_artifact[
        "construction_replay_identity"]
    evidence = {
        "schema": ORIGIN.SYMMETRY_EVIDENCE_SCHEMA,
        "construction_ruleset": A1.RULESET,
        "admission_grade": ORIGIN.FULL_CATEGORY_GRADE,
        "family_manifest": _identity_binding(
            "symmetry/a1/manifest.json",
            manifest_identity,
            identity_storage),
        "family_member": _identity_binding(
            "symmetry/a1/level-1-member.json",
            member_identity,
            identity_storage),
        "construction_replay": _identity_binding(
            "symmetry/a1/level-1-replay.json",
            replay_identity,
            identity_storage),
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
    based_ring_identity = base_candidate["based_ring_identity"]
    origin = {
        "schema": ORIGIN.SCHEMA,
        "lane": ORIGIN.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": evidence,
    }
    result = A1.proposal_only_origin_adapter(
        evidence=evidence,
        artifacts={
            "family_manifest": manifest_identity,
            "family_member": member_identity,
            "construction_replay": replay_identity,
        },
        expected_based_ring_identity=based_ring_identity)
    assert result["admission_grade"] == A1.ADMISSION_GRADE
    rejects(
        lambda: ORIGIN.validate_spine_origin(
            origin,
            based_ring_identity,
            artifact_loader=lambda path: identity_storage[path],
            l0_replay_validator=None,
            released_l0_window={
                "categorical_rank_window_max": 1,
                "fusion_multiplicity_window_max": 1,
            },
            symmetry_validators={
                A1.RULESET:
                    A1.proposal_only_origin_adapter},
            mint_based_ring_identity=K2.mint_based_ring_identity,
            validate_based_ring_identity=
                K2.validate_based_ring_identity),
        "partial S0 replay at the product-origin boundary",
        "invalid authority")

    julia_mutation = copy.deepcopy(artifacts[0])
    julia_mutation["construction_replay_identity"][
        "payload"]["candidate"]["S_tilde"][0][1] = (
            field_one.serialize(field_one.zero))
    independent = _independent_julia_replay(
        artifacts,
        [{
            "label": "changed S-tilde entry",
            "artifact": julia_mutation,
        }])
    assert independent == {
        "schema": "symmetry-a1-s0-independent-replay@v1",
        "construction_ruleset": A1.RULESET,
        "admission_grade": A1.ADMISSION_GRADE,
        "full_category_authority": False,
        "replayed_levels": [1, 2, 3, 4],
        "all_exact_checks_passed": True,
    }

    print(
        "A1 S0 proposal controls pass: exact levels 1-4, schema, "
        "external-source firewall, prefix invariance, Python/Julia "
        "mutation rejection, and product-origin fail-closure")


if __name__ == "__main__":
    main()
