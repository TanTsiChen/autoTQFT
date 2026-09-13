"""Released finite-manifest A1 WZW q-6j N/F/R construction lane.

The Python layer owns portable manifests, exact identities, schemas, and the
source firewall.  A Julia/Nemo primary materializer emits exact ``spec@v3``
values.  A separate Julia implementation reconstructs every formula and runs
the general pentagon/hexagon verifier afresh before the origin adapter can
return ``FULL_CATEGORY_REPLAYED``.

The first manifest is finite by proposition.  Its largest listed level is not
a capability boundary, default search cutoff, or permanent scientific limit.

Formula/convention source: scientific-ref:
Bonderson_SU2k_q6j_FR@caltech_thesis_2007, Section 5.4.  The precise doubled-
spin and square-root-of-q translation is documented in `jl/src/A1WZW.jl` and
is independently reconstructed by the replay path.
"""

import copy
import json
import os
import shutil
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
import db_schema
import kb_identity_v2 as K2
import spine_origin as ORIGIN


MANIFEST_SCHEMA = "symmetry-family-manifest@v1"
MEMBER_SCHEMA = "symmetry-family-member@v1"
CANDIDATE_SCHEMA = "symmetry-a1-s1-candidate@v1"
REPLAY_SCHEMA = "symmetry-construction-replay@v1"
ARTIFACT_SCHEMA = "symmetry-a1-s1-artifact@v1"
PRIMARY_SCHEMA = "symmetry-a1-s1-primary-output@v1"
INDEPENDENT_SCHEMA = "symmetry-a1-s1-independent-replay@v1"
SPINE_INTEGRATION_SCHEMA = "symmetry-a1-s1-spine-integration@v1"
RULESET = "a1-wzw-q6j-fr@v1"
DATA_PROFILE = "COMPLETE_EXACT_N_F_R"
ADMISSION_GRADE = ORIGIN.FULL_CATEGORY_GRADE

FORMULA_CONTRACT = {
    "label_convention": "doubled_spins_0_through_level",
    "root_convention":
        "zeta=exp(2*pi*i/(8*(level+2)));q=zeta^4",
    "q_integer_convention":
        "[n]=(q^n-q^(-n))/(q-q^(-1))",
    "F_index_convention":
        "F[a|b|c|d|e|f]=[F^{abc}_d]_{e,f}",
    "F_gauge":
        "(-1)^((a+b+c+d)/2)*sqrt([e+1][f+1])*q6j(a,b,e;c,d,f);positive_triangle_square_roots",
    "R_index_convention": "R[a|b|c]=R^{ab}_c",
    "R_orientation":
        "(-1)^((a+b-c)/2)*zeta^(c(c+2)-a(a+2)-b(b+2))",
}

PRODUCER_CHECKS = {
    "exact_level_fusion_rule": True,
    "complete_allowed_nonunit_F_key_universe": True,
    "complete_allowed_nonunit_R_key_universe": True,
    "positive_qfactorials_fix_square_root_gauge": True,
    "pentagon_or_hexagon_authority_claimed": False,
}

# Inputs forbidden to a source-blind producer. The seven external-source
# variables and the internal prior-product KB_DIR have distinct provenance,
# but neither may affect proposal or construction.
FORBIDDEN_BLIND_INPUT_ENVIRONMENT = {
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
}

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_DEFAULT_PROJECT = os.path.join(_HERE, "jl")
_PRIMARY_SCRIPT = os.path.join(
    _HERE, "jl", "symmetry_a1_s1_generate.jl")
_REPLAY_SCRIPT = os.path.join(
    _HERE, "jl", "symmetry_a1_s1_replay.jl")
_SPINE_INTEGRATION_SCRIPT = os.path.join(
    _HERE, "jl", "symmetry_a1_s1_spine_identity.jl")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def fusion_rows(level):
    """Return the exact nonzero A1 level-k fusion rows."""
    if not _is_int(level) or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    return [
        [str(left), str(right), str(target), 1]
        for left in range(level + 1)
        for right in range(level + 1)
        for target in range(level + 1)
        if (
            (left + right + target) % 2 == 0 and
            abs(left - right) <= target <=
            min(left + right, 2 * level - left - right))
    ]


def _julia_runtime():
    executable = os.environ.get("JULIA_BIN", "").strip()
    if not executable:
        executable = shutil.which("julia") or ""
    if not executable:
        raise ValueError("JULIA_BIN is required for the exact A1 S1 lane")
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", _DEFAULT_PROJECT).strip()
    if not os.path.isfile(executable) and shutil.which(executable) is None:
        raise ValueError("configured Julia executable is unavailable")
    if not os.path.isdir(project):
        raise ValueError("configured Julia verification project is unavailable")
    return executable, project


def _source_blind_environment(base=None):
    environment = dict(os.environ if base is None else base)
    for name in FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        environment.pop(name, None)
    return environment


def _run_json(command, *, environment=None, launch_observer=None):
    scientific_environment = _source_blind_environment(environment)
    if launch_observer is None:
        completed = subprocess.run(
            command,
            cwd=_ROOT,
            env=scientific_environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            text=True)
        returncode = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    else:
        if not callable(launch_observer):
            raise TypeError("A1 S1 launch observer is not callable")
        process = None
        try:
            process = subprocess.Popen(
                command,
                cwd=_ROOT,
                env=scientific_environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True)
            launch_observer()
            stdout, stderr = process.communicate()
            returncode = process.returncode
        except BaseException:
            if process is not None and process.poll() is None:
                process.terminate()
                process.communicate()
            raise
    if returncode != 0:
        detail = stderr.strip()
        raise ValueError(
            "exact A1 S1 subprocess failed" +
            (": " + detail if detail else ""))
    try:
        return CI.loads_exact_json(stdout)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError(
            "exact A1 S1 subprocess emitted invalid exact JSON") from exc


def _validate_algnum(value):
    if not isinstance(value, dict):
        raise ValueError("A1 exact algebraic value is not an object")
    fields = set(value)
    if fields == {"rat"}:
        pair = value["rat"]
        if (
                not isinstance(pair, list) or len(pair) != 2 or
                not all(_is_int(item) for item in pair) or
                pair[1] <= 0):
            raise ValueError("A1 exact rational value is malformed")
        return value
    if fields == {"coeffs", "root_order", "root_index"}:
        coefficients = value["coeffs"]
        if (
                not isinstance(coefficients, list) or
                len(coefficients) < 3 or
                not all(_is_int(item) for item in coefficients) or
                coefficients[-1] <= 0 or
                value["root_order"] !=
                    "real_imag_lex_exact@v1" or
                not _is_int(value["root_index"]) or
                not 1 <= value["root_index"] < len(coefficients)):
            raise ValueError("A1 indexed exact algebraic value is malformed")
        return value
    raise ValueError("A1 exact algebraic value uses an unsupported field set")


def validate_primary_output(output, expected_level=None):
    required = {
        "schema", "level", "standard_zeta",
        "qfactorial_index_max", "spec", "coverage",
        "producer_checks",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != PRIMARY_SCHEMA or
            not _is_int(output.get("level")) or
            output["level"] <= 0 or
            (expected_level is not None and
             output["level"] != expected_level) or
            output.get("qfactorial_index_max") !=
                2 * output["level"] + 1 or
            output.get("producer_checks") != PRODUCER_CHECKS):
        raise ValueError("invalid A1 S1 primary output")
    _validate_algnum(output["standard_zeta"])
    db_schema.validate_spec_v3(output["spec"])
    level = output["level"]
    spec = output["spec"]
    if (
            spec["indexing"] != "scalar@v1" or
            spec["ring"] != "A1-level-%d-fusion-ring" % level or
            spec["cat"] !=
                "A1-level-%d-positive-q6j-gauge" % level or
            spec["labels"] != [str(label) for label in range(level + 1)] or
            spec["unit"] != "0" or
            spec["N"] != fusion_rows(level) or
            spec["unrecognised"] != [] or
            spec["multiplicity_free"] is not True):
        raise ValueError("A1 S1 primary spec envelope changed")
    coverage = output["coverage"]
    expected_coverage = {
        "fusion_nonzero_row_count": len(spec["N"]),
        "required_all_nonunit_F_key_count": len(spec["F"]),
        "emitted_all_nonunit_F_key_count": len(spec["F"]),
        "required_all_nonunit_R_key_count": len(spec["R"]),
        "emitted_all_nonunit_R_key_count": len(spec["R"]),
    }
    if coverage != expected_coverage:
        raise ValueError("A1 S1 primary coverage statement is inconsistent")
    CI.canonical_bytes(output)
    return output


def generate_primary(level, *, environment=None, launch_observer=None):
    if not _is_int(level) or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    julia, project = _julia_runtime()
    output = _run_json(
        [
            julia,
            "--project=" + project,
            "--startup-file=no",
            _PRIMARY_SCRIPT,
            str(level),
        ],
        environment=environment,
        launch_observer=launch_observer)
    return validate_primary_output(output, expected_level=level)


def validate_manifest(manifest):
    required = {
        "schema", "id", "status", "coordinate_system",
        "construction_ruleset", "data_profile", "admission_grade",
        "parameter_points", "completeness_claim", "scope_role",
        "formula_contract", "exact_value_contract",
        "external_source_input_used", "product_origin_eligible",
        "claim_boundaries", "mathematical_sources",
    }
    if (
            not isinstance(manifest, dict) or set(manifest) != required or
            manifest.get("schema") != MANIFEST_SCHEMA or
            manifest.get("status") != "released_finite_manifest" or
            manifest.get("construction_ruleset") != RULESET or
            manifest.get("data_profile") != DATA_PROFILE or
            manifest.get("admission_grade") != ADMISSION_GRADE or
            manifest.get("scope_role") !=
                "released_finite_parameter_manifest_not_permanent_family_boundary" or
            manifest.get("formula_contract") != FORMULA_CONTRACT or
            manifest.get("exact_value_contract") !=
                "spec@v3-real_imag_lex_exact@v1" or
            manifest.get("external_source_input_used") is not False or
            manifest.get("product_origin_eligible") is not True or
            not isinstance(manifest.get("id"), str) or
            not manifest["id"] or
            not isinstance(manifest.get("completeness_claim"), str) or
            not manifest["completeness_claim"]):
        raise ValueError("invalid A1 S1 family manifest")
    if manifest["coordinate_system"] != {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "parameter": "positive_integer_level",
    }:
        raise ValueError("A1 S1 coordinate system is not exact")
    points = manifest["parameter_points"]
    if (
            not isinstance(points, list) or not points or
            any(
                not isinstance(point, dict) or set(point) != {"level"} or
                not _is_int(point["level"]) or point["level"] <= 0
                for point in points) or
            [point["level"] for point in points] !=
                sorted({point["level"] for point in points})):
        raise ValueError("A1 S1 parameter manifest is not a finite exact set")
    if manifest["claim_boundaries"] != {
            "listed_levels_complete": True,
            "unlisted_levels_claimed": False,
            "largest_listed_level_is_capability_boundary": False,
            "largest_listed_level_is_permanent_scientific_boundary": False,
            "other_global_forms_claimed": False,
            "other_root_data_claimed": False,
            "category_rank_census_claimed": False,
            "compatible_unitarity_claimed": False,
            "microscopic_realization_claimed": False,
    }:
        raise ValueError("A1 S1 claim boundaries changed")
    sources = manifest["mathematical_sources"]
    if (
            not isinstance(sources, list) or len(sources) < 2 or
            any(
                not isinstance(source, dict) or
                set(source) != {
                    "role", "citation", "locator", "locator_kind"} or
                not all(
                    isinstance(source[field], str) and source[field]
                    for field in source) or
                source["locator_kind"] not in {
                    "primary_literature", "independent_implementation"}
                for source in sources) or
            len({source["locator"] for source in sources}) != len(sources)):
        raise ValueError("A1 S1 mathematical source list is invalid")
    CI.canonical_bytes(manifest)
    return manifest


def load_manifest(path):
    with open(path, encoding="utf-8") as handle:
        manifest = CI.loads_exact_json(handle.read())
    return validate_manifest(manifest)


def _member_payload(manifest_identity, manifest, level):
    levels = [point["level"] for point in manifest["parameter_points"]]
    if level not in levels:
        raise ValueError("A1 level is outside this released family manifest")
    return {
        "schema": MEMBER_SCHEMA,
        "family_manifest_id": manifest_identity["id"],
        "construction_ruleset": RULESET,
        "admission_grade": ADMISSION_GRADE,
        "coverage_ordinal": levels.index(level) + 1,
        "coordinates": {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "level": level,
        },
    }


def _candidate(member_identity, level, *, environment=None):
    primary = generate_primary(level, environment=environment)
    spec = primary["spec"]
    based_ring_identity = K2.mint_based_ring_identity(
        spec["labels"], spec["unit"], spec["N"])
    K2.validate_based_ring_identity(based_ring_identity)
    return {
        "schema": CANDIDATE_SCHEMA,
        "construction_ruleset": RULESET,
        "family_member_id": member_identity["id"],
        "data_profile": DATA_PROFILE,
        "product_spine_eligible": True,
        "coordinates": copy.deepcopy(
            member_identity["payload"]["coordinates"]),
        "formula_contract": copy.deepcopy(FORMULA_CONTRACT),
        "standard_zeta": primary["standard_zeta"],
        "qfactorial_index_max": primary["qfactorial_index_max"],
        "spec": spec,
        "based_ring_identity": based_ring_identity,
        "coverage": primary["coverage"],
        "producer_checks": primary["producer_checks"],
        "claim_boundaries": {
            "braided_fusion_category_presentation": True,
            "pentagon_and_hexagon_authority_requires_independent_replay": True,
            "compatible_unitarity_claimed": False,
            "microscopic_realization_claimed": False,
        },
    }


def validate_candidate(
        candidate, expected_member_identity=None, *, environment=None):
    required = {
        "schema", "construction_ruleset", "family_member_id",
        "data_profile", "product_spine_eligible", "coordinates",
        "formula_contract", "standard_zeta", "qfactorial_index_max",
        "spec", "based_ring_identity", "coverage", "producer_checks",
        "claim_boundaries",
    }
    if (
            not isinstance(candidate, dict) or set(candidate) != required or
            candidate.get("schema") != CANDIDATE_SCHEMA or
            candidate.get("construction_ruleset") != RULESET or
            candidate.get("data_profile") != DATA_PROFILE or
            candidate.get("product_spine_eligible") is not True or
            candidate.get("formula_contract") != FORMULA_CONTRACT or
            candidate.get("producer_checks") != PRODUCER_CHECKS or
            candidate.get("claim_boundaries") != {
                "braided_fusion_category_presentation": True,
                "pentagon_and_hexagon_authority_requires_independent_replay": True,
                "compatible_unitarity_claimed": False,
                "microscopic_realization_claimed": False,
            }):
        raise ValueError("invalid A1 S1 candidate shape or profile")
    coordinates = candidate["coordinates"]
    if (
            not isinstance(coordinates, dict) or
            set(coordinates) != {
                "root_datum", "global_form", "chiral_orientation", "level"} or
            coordinates.get("root_datum") != "A1" or
            coordinates.get("global_form") != "simply_connected_SU2" or
            coordinates.get("chiral_orientation") !=
                "positive_standard_zeta" or
            not _is_int(coordinates.get("level")) or
            coordinates["level"] <= 0):
        raise ValueError("invalid A1 S1 candidate coordinates")
    level = coordinates["level"]
    if (
            expected_member_identity is not None and
            (candidate["family_member_id"] !=
             expected_member_identity["id"] or
             coordinates !=
             expected_member_identity["payload"]["coordinates"])):
        raise ValueError("A1 S1 candidate member binding is stale")
    db_schema.validate_spec_v3(candidate["spec"])
    K2.validate_based_ring_identity(candidate["based_ring_identity"])
    spec = candidate["spec"]
    expected_based_ring = K2.mint_based_ring_identity(
        spec["labels"], spec["unit"], spec["N"])
    if not CI.compare_identity_for_write(
            expected_based_ring, candidate["based_ring_identity"]):
        raise ValueError("A1 S1 based-ring identity is inconsistent")
    primary = generate_primary(level, environment=environment)
    expected_fields = {
        "standard_zeta": primary["standard_zeta"],
        "qfactorial_index_max": primary["qfactorial_index_max"],
        "spec": primary["spec"],
        "coverage": primary["coverage"],
        "producer_checks": primary["producer_checks"],
    }
    actual_fields = {
        field: candidate[field] for field in expected_fields}
    if CI.canonical_bytes(actual_fields) != CI.canonical_bytes(expected_fields):
        raise ValueError("A1 S1 primary formula replay changed")
    CI.canonical_bytes(candidate)
    return candidate


def build_artifact(manifest, level, *, environment=None):
    validate_manifest(manifest)
    manifest_identity = CI.mint_identity(
        ORIGIN.FAMILY_MANIFEST_DOMAIN, "FM", manifest)
    member_identity = CI.mint_identity(
        ORIGIN.FAMILY_MEMBER_DOMAIN,
        "FPM",
        _member_payload(manifest_identity, manifest, level))
    candidate = _candidate(
        member_identity, level, environment=environment)
    replay_payload = {
        "schema": REPLAY_SCHEMA,
        "construction_ruleset": RULESET,
        "admission_grade": ADMISSION_GRADE,
        "family_manifest_id": manifest_identity["id"],
        "family_member_id": member_identity["id"],
        "verification_contract": {
            "formula_reconstruction": "independent_q_integer_quotient_q6j@v1",
            "fusion_verifier": "Verify.verify_fusion_category",
            "braiding_verifier": "Verify.verify_braided",
            "classification_crosscheck": "Verify.verify_modular",
            "fresh_reexecution_required_for_authority": True,
        },
        "candidate": candidate,
    }
    replay_identity = CI.mint_identity(
        ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        "CR",
        replay_payload)
    artifact = {
        "schema": ARTIFACT_SCHEMA,
        "family_manifest_identity": manifest_identity,
        "family_member_identity": member_identity,
        "construction_replay_identity": replay_identity,
    }
    return validate_artifact(artifact, environment=environment)


def validate_artifact(artifact, *, environment=None):
    if (
            not isinstance(artifact, dict) or
            set(artifact) != {
                "schema", "family_manifest_identity",
                "family_member_identity", "construction_replay_identity"} or
            artifact.get("schema") != ARTIFACT_SCHEMA):
        raise ValueError("invalid A1 S1 artifact shape")
    manifest_identity = artifact["family_manifest_identity"]
    member_identity = artifact["family_member_identity"]
    replay_identity = artifact["construction_replay_identity"]
    CI.validate_identity(
        manifest_identity,
        expected_domain=ORIGIN.FAMILY_MANIFEST_DOMAIN,
        expected_namespace="FM")
    manifest = validate_manifest(manifest_identity["payload"])
    CI.validate_identity(
        member_identity,
        expected_domain=ORIGIN.FAMILY_MEMBER_DOMAIN,
        expected_namespace="FPM")
    member = member_identity["payload"]
    if (
            not isinstance(member, dict) or
            set(member) != {
                "schema", "family_manifest_id", "construction_ruleset",
                "admission_grade", "coverage_ordinal", "coordinates"} or
            member.get("schema") != MEMBER_SCHEMA or
            member.get("family_manifest_id") != manifest_identity["id"] or
            member.get("construction_ruleset") != RULESET or
            member.get("admission_grade") != ADMISSION_GRADE):
        raise ValueError("invalid A1 S1 family-member identity")
    coordinates = member.get("coordinates")
    level = coordinates.get("level") if isinstance(coordinates, dict) else None
    expected_member = CI.mint_identity(
        ORIGIN.FAMILY_MEMBER_DOMAIN,
        "FPM",
        _member_payload(manifest_identity, manifest, level))
    if not CI.compare_identity_for_write(expected_member, member_identity):
        raise ValueError("A1 S1 family-member remint differs")
    CI.validate_identity(
        replay_identity,
        expected_domain=ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        expected_namespace="CR")
    replay = replay_identity["payload"]
    if (
            not isinstance(replay, dict) or
            set(replay) != {
                "schema", "construction_ruleset", "admission_grade",
                "family_manifest_id", "family_member_id",
                "verification_contract", "candidate"} or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("construction_ruleset") != RULESET or
            replay.get("admission_grade") != ADMISSION_GRADE or
            replay.get("family_manifest_id") != manifest_identity["id"] or
            replay.get("family_member_id") != member_identity["id"] or
            replay.get("verification_contract") != {
                "formula_reconstruction":
                    "independent_q_integer_quotient_q6j@v1",
                "fusion_verifier": "Verify.verify_fusion_category",
                "braiding_verifier": "Verify.verify_braided",
                "classification_crosscheck": "Verify.verify_modular",
                "fresh_reexecution_required_for_authority": True,
            }):
        raise ValueError("invalid A1 S1 construction replay")
    validate_candidate(
        replay["candidate"],
        expected_member_identity=member_identity,
        environment=environment)
    expected_replay = CI.mint_identity(
        ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        "CR",
        replay)
    if not CI.compare_identity_for_write(expected_replay, replay_identity):
        raise ValueError("A1 S1 construction-replay remint differs")
    CI.canonical_bytes(artifact)
    return artifact


def _independent_replay_process(
        artifacts, rejected, *, environment=None):
    julia, project = _julia_runtime()
    document = {
        "accepted": artifacts,
        "rejected": rejected,
    }
    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-s1-replay-") as temporary:
        control_path = os.path.join(temporary, "controls.json")
        with open(control_path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        output = _run_json(
            [
                julia,
                "--project=" + project,
                "--startup-file=no",
                _REPLAY_SCRIPT,
                control_path,
            ],
            environment=environment)
    required = {
        "schema", "construction_ruleset", "admission_grade",
        "replayed_levels", "F_key_counts", "R_key_counts",
        "modular_classes", "formula_reconstruction_passed",
        "pentagon_passed", "both_hexagons_passed",
        "fresh_general_verifier_replay_passed",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != INDEPENDENT_SCHEMA or
            output.get("construction_ruleset") != RULESET or
            output.get("admission_grade") != ADMISSION_GRADE or
            any(output.get(field) is not True for field in (
                "formula_reconstruction_passed", "pentagon_passed",
                "both_hexagons_passed",
                "fresh_general_verifier_replay_passed")) or
            output.get("modular_classes") !=
                ["MTC_pseudounitary"] * len(artifacts)):
        raise ValueError("A1 S1 independent replay returned invalid authority")
    return output


def independent_replay(artifacts, rejected=None, *, environment=None):
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError("A1 S1 independent replay requires artifacts")
    rejected = [] if rejected is None else rejected
    if not isinstance(rejected, list):
        raise ValueError("A1 S1 rejected controls must be an array")
    # Keep exact algebraic state member-local.  On some backends, sequentially
    # constructing several unrelated QQBar composita in one process retains
    # backend caches after the first verdict.  A fresh process per member is a
    # scientific isolation boundary as well as a lifetime correction: no
    # member can inherit a root embedding or field state from another.  It
    # does not reduce the manifest and every listed member is still replayed.
    outputs = []
    for index, artifact in enumerate(artifacts):
        outputs.append(_independent_replay_process(
            [artifact],
            rejected if index == 0 else [],
            environment=environment))
    return {
        "schema": INDEPENDENT_SCHEMA,
        "construction_ruleset": RULESET,
        "admission_grade": ADMISSION_GRADE,
        "replayed_levels": [
            level for output in outputs
            for level in output["replayed_levels"]],
        "F_key_counts": [
            count for output in outputs
            for count in output["F_key_counts"]],
        "R_key_counts": [
            count for output in outputs
            for count in output["R_key_counts"]],
        "modular_classes": [
            value for output in outputs
            for value in output["modular_classes"]],
        "formula_reconstruction_passed": True,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "fresh_general_verifier_replay_passed": True,
    }


def released_origin_adapter(
        *, evidence, artifacts, expected_based_ring_identity):
    if (
            not isinstance(evidence, dict) or
            evidence.get("construction_ruleset") != RULESET or
            evidence.get("admission_grade") != ADMISSION_GRADE or
            set(artifacts) != {
                "family_manifest", "family_member", "construction_replay"}):
        raise ValueError("invalid A1 S1 released-origin adapter input")
    artifact = {
        "schema": ARTIFACT_SCHEMA,
        "family_manifest_identity": artifacts["family_manifest"],
        "family_member_identity": artifacts["family_member"],
        "construction_replay_identity": artifacts["construction_replay"],
    }
    validate_artifact(artifact)
    candidate = artifacts[
        "construction_replay"]["payload"]["candidate"]
    based_ring_identity = candidate["based_ring_identity"]
    if not CI.compare_identity_for_write(
            expected_based_ring_identity, based_ring_identity):
        raise ValueError("A1 S1 origin resolves to a different based ring")
    replay = independent_replay([artifact])
    level = candidate["coordinates"]["level"]
    if replay["replayed_levels"] != [level]:
        raise ValueError("A1 S1 fresh replay resolved a different member")
    return {
        "admission_grade": ADMISSION_GRADE,
        "based_ring_identity": based_ring_identity,
    }


def ordinary_spine_integration(spec, *, environment=None):
    """Mint the ordinary scalar F/R identities for one proved A1 spec.

    The construction lane does not define a private category-equivalence
    relation.  This adapter invokes the general exact verifier and the common
    scalar ``equivalence@v1`` / joint-F/R canonicalization in a Julia process,
    then independently remints both full identities through the Python
    identity registry.  Agreement is byte-for-byte, not address-only.
    """
    db_schema.validate_spec_v3(spec)
    if (
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            spec.get("unrecognised") != []):
        raise ValueError(
            "A1 S1 ordinary spine integration requires complete scalar data")
    julia, project = _julia_runtime()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-s1-spine-") as temporary:
        path = os.path.join(temporary, "spec.json")
        with open(path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        result = _run_json(
            [
                julia,
                "--project=" + project,
                "--startup-file=no",
                _SPINE_INTEGRATION_SCRIPT,
                path,
            ],
            environment=environment)
    required = {
        "schema", "fusion_verifier_outcome", "braided_verifier_outcome",
        "fusion_equivalence_ruleset", "braided_equivalence_ruleset",
        "canonical_f_orbit_signature",
        "canonical_joint_fr_orbit_signature",
        "f_spine_identity", "r_spine_identity",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            result.get("schema") != SPINE_INTEGRATION_SCHEMA or
            result.get("fusion_verifier_outcome") != "PROVED" or
            result.get("braided_verifier_outcome") != "PROVED" or
            result.get("fusion_equivalence_ruleset") != "equivalence@v1" or
            result.get("braided_equivalence_ruleset") !=
                "equivalence@v1-joint-fr-gauge@2"):
        raise ValueError("invalid A1 S1 ordinary spine integration result")
    f_identity = result["f_spine_identity"]
    r_identity = result["r_spine_identity"]
    K2.validate_spine_identity(f_identity, expected_level="F")
    K2.validate_spine_identity(r_identity, expected_level="R")
    expected_f = K2.mint_spine_identity(
        "F", spec["labels"], spec["unit"], spec["N"],
        canonical_f_orbit_signature=
            result["canonical_f_orbit_signature"])
    expected_r = K2.mint_spine_identity(
        "R", spec["labels"], spec["unit"], spec["N"],
        canonical_f_orbit_signature=
            result["canonical_f_orbit_signature"],
        canonical_joint_fr_orbit_signature=
            result["canonical_joint_fr_orbit_signature"])
    if (
            not CI.compare_identity_for_write(expected_f, f_identity) or
            not CI.compare_identity_for_write(expected_r, r_identity) or
            not CI.compare_identity_for_write(
                K2.expected_f_parent_identity(r_identity), f_identity)):
        raise ValueError(
            "Python and Julia disagree on the ordinary A1 S1 spine identity")
    CI.canonical_bytes(result)
    return result


def build_manifest_artifacts(manifest, *, environment=None):
    validate_manifest(manifest)
    artifacts = [
        build_artifact(
            manifest, point["level"], environment=environment)
        for point in manifest["parameter_points"]
    ]
    member_ids = [
        artifact["family_member_identity"]["id"]
        for artifact in artifacts]
    if len(member_ids) != len(set(member_ids)):
        raise ValueError("A1 S1 manifest repeats a member identity")
    return artifacts
