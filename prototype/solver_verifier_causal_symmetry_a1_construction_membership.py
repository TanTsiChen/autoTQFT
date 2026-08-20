"""Fresh, authority-limited A1 construction-presentation membership.

This is the first mathematical consumer of the raw causal A1 levels 1--4
package.  For every retained member it binds the exact finite-manifest member,
construction identity, proposal presentation, and proposal origins, then runs
the independent q-integer/q-6j reconstruction in a fresh Julia process.  That
replay compares every exact F and R coordinate and invokes the general exact
pentagon/hexagon verifier.

The result proves only that each exact ``spec@v3`` presentation is the output
of the selected A1 construction at the stated finite-manifest point.  The
formula implementation is independent of the primary ``A1WZW.jl`` producer,
but the replay deliberately shares ``Verify.jl`` with the ordinary verifier.
Consequently this module does *not* claim independent C6, SP2 identity/C7,
equivalence, admission, release, current-view, writer, or product authority.
Historical family/cross-path evidence remains a dependency of the raw package;
it is never promoted to a fresh verdict here.

Formula/convention source inherited from the independently reconstructed A1
replay: scientific-ref: Bonderson_SU2k_q6j_FR@caltech_thesis_2007, Section 5.4.
"""

import hashlib
import os

import canonical_identity as CI
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import symmetry_a1_s1 as A1


SCHEMA = (
    "scientific-causal-a1-construction-membership-result@v1-candidate")
MEMBERSHIP_SCHEMA = (
    "scientific-causal-a1-construction-presentation-membership@v1-candidate")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-a1-construction-membership-implementation@v1-candidate")

AUTHORITY = (
    "fresh_a1_construction_presentation_membership_evidence_no_category_"
    "identity_no_admission_no_release_no_writer")
MEMBERSHIP_AUTHORITY = (
    "one_fresh_a1_formula_to_exact_presentation_membership_no_category_"
    "identity_no_admission_no_release")
IMPLEMENTATION_AUTHORITY = (
    "selected_current_byte_a1_independent_formula_replay_components_"
    "shared_general_verifier_no_independent_c6")

RESULT_PREFIX = "causal-a1-construction-membership-result-sha256-"
MEMBERSHIP_PREFIX = "causal-a1-construction-membership-sha256-"
IMPLEMENTATION_PREFIX = (
    "causal-a1-construction-membership-implementation-sha256-")
COMPONENT_PREFIX = "causal-a1-construction-membership-component-sha256-"
REPLAY_PREFIX = "causal-a1-construction-replay-sha256-"

RESULT_TAG = "autotqft-causal-a1-construction-membership-result@v1"
MEMBERSHIP_TAG = "autotqft-causal-a1-construction-membership@v1"
IMPLEMENTATION_TAG = (
    "autotqft-causal-a1-construction-membership-implementation@v1")
COMPONENT_TAG = "autotqft-causal-a1-construction-membership-component@v1"
REPLAY_TAG = "autotqft-causal-a1-construction-replay@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_LEVELS = (1, 2, 3, 4)

# This is a selected execution slice, not a claim that Python's complete import
# graph has been frozen.  The scientific replay kernel and pinned Julia
# environment are all present; the explicit authority field below keeps the
# remaining transitive-source closure obligation open for release.
_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_symmetry_a1_construction_membership.py",
    "prototype/solver_verifier_causal_symmetry_a1_package.py",
    "prototype/solver_verifier_contract.py",
    "prototype/symmetry_a1_s1.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/kb_identity_v2.py",
    "prototype/spine_origin.py",
    "prototype/theory_candidate.py",
    "prototype/jl/symmetry_a1_s1_replay.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "requirements.txt",
)

_TRUE_FIELDS = (
    "source_package_freshly_resolved",
    "finite_manifest_membership_exactly_bound",
    "complete_exact_n_f_r_presentations_bound",
    "selected_replay_component_bytes_bound",
    "pinned_exact_runtime_attested",
    "external_source_inputs_removed",
    "independent_formula_reconstruction_passed",
    "pentagon_and_both_hexagons_replayed",
    "general_verifier_replay_passed",
    "construction_presentation_membership_established",
    "one_membership_per_manifest_member",
)

_FALSE_FIELDS = (
    "primary_a1_generator_reinvoked",
    "complete_transitive_source_closure_authority",
    "independent_c6_assurance_established",
    "primary_sp2_identity_established",
    "independent_c7_assurance_established",
    "equivalence_authority",
    "category_identity_authority",
    "construction_to_category_identity_membership_established",
    "admission_authority",
    "release_qualification_established",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "category_rank_census_authority",
    "unbounded_family_census_authority",
    "scientific_authority",
)

# The order is a dependency contract, not an assertion that these stages have
# completed.  In particular, a construction replay using Verify.jl cannot be
# relabelled as the separately implemented C6 assurance.
SUCCESSOR_REQUIREMENTS = (
    {
        "ordinal": 1,
        "stage": "typed_logical_n_f_r_transport",
        "required_scope": "lossless_complete_exact_presentation_transport",
        "status": "REQUIRED_CURRENT_BYTE",
    },
    {
        "ordinal": 2,
        "stage": "primary_local_validity_and_sp2_identity",
        "required_scope": "one_complete_f_and_joint_f_r_presentation",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 3,
        "stage": "independent_c6_local_validity",
        "required_scope": "implementation_distinct_from_primary_verify_jl",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 4,
        "stage": "independent_c7_sp2_identity",
        "required_scope": "complete_aut_n_and_scalar_gauge_orbit_replay",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 5,
        "stage": "admission_and_construction_to_category_membership",
        "required_scope": "exact_presentation_identity_and_all_origins",
        "status": "REQUIRED_CURRENT_BYTE",
    },
    {
        "ordinal": 6,
        "stage": "release_basis_qualification_and_durable_package",
        "required_scope": "independent_c6_c7_join_without_old_verdict_reuse",
        "status": "REQUIRED_FRESH",
    },
    {
        "ordinal": 7,
        "stage": "common_current_view_writer",
        "required_scope": "qualified_symmetry_package_only",
        "status": "REQUIRED_RELEASE_DECISION",
    },
)

_MEMBERSHIP_FIELDS = {
    "activation", "authority", "source_package", "source_lane", "level",
    "construction_ruleset", "data_profile", "category_output_profile",
    "family_manifest_identity", "family_member_identity",
    "construction_replay_identity", "construction_artifact",
    "physical_presentation", "proposal_origins", "implementation",
    "runtime_contract", "fresh_construction_replay",
    *_TRUE_FIELDS, *_FALSE_FIELDS,
}

_RESULT_FIELDS = {
    "activation", "authority", "source_package", "source_lane",
    "package_profile", "construction_ruleset", "data_profile",
    "implementation", "runtime_contract", "members",
    "successor_requirements", "member_count", "levels",
    *_TRUE_FIELDS, *_FALSE_FIELDS,
}

_MEMBER_ROW_FIELDS = {
    "level", "physical_presentation", "construction_replay_identity",
    "fresh_construction_replay", "construction_membership",
}


class CausalA1ConstructionMembershipRejected(ValueError):
    """The raw package or fresh construction-membership proof failed closed."""


class CausalA1ConstructionMembershipUnavailable(RuntimeError):
    """The pinned exact runtime needed by the fresh replay was unavailable."""


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            label + " is not an exact artifact reference") from exc
    allowed = {schema} if isinstance(schema, str) else set(schema)
    if reference["artifact_schema"] not in allowed:
        raise CausalA1ConstructionMembershipRejected(
            label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference.get("artifact_schema"), label)
    if not isinstance(raw, bytes):
        raise CausalA1ConstructionMembershipRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalA1ConstructionMembershipRejected(
            label + " bytes differ from their exact reference")
    return raw


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            label + " is not one exact identity") from exc
    if not same:
        raise CausalA1ConstructionMembershipRejected(
            label + " changed exact identity")
    return left


def _loads_resolved(resolved, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, TypeError, ValueError, UnicodeDecodeError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            label + " is absent or is not exact JSON") from exc
    _reference_matches_raw(reference, raw, label)
    if CI.canonical_bytes(document) != raw:
        raise CausalA1ConstructionMembershipRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _component_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        COMPONENT_TAG, relative, _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot():
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        path = os.path.join(_REPO, *relative.split("/"))
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalA1ConstructionMembershipRejected(
                "construction-membership component is unavailable: " +
                relative) from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "a1-independent-formula-plus-general-verifier-replay@v1",
        "components": rows,
        "primary_a1_wzw_jl_component_included": False,
        "primary_a1_generator_invoked": False,
        "independent_formula_implementation": True,
        "general_verify_jl_shared_with_primary": True,
        "independent_c6_claimed": False,
        "selected_component_bytes_bound": True,
        "complete_transitive_python_import_closure_claimed": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    return document, raw, reference, sources


def _runtime_environment(environment):
    clean = A1._source_blind_environment(
        os.environ if environment is None else environment)
    try:
        julia, project = A1._julia_runtime()
    except ValueError as exc:
        raise CausalA1ConstructionMembershipUnavailable(
            "the exact A1 Julia runtime is unavailable") from exc
    # A1's current launcher resolves these two values before applying the
    # caller environment.  Record that actual selection, rather than a path
    # supplied only to the attestation subprocess.
    clean["JULIA_BIN"] = julia
    clean["JULIA_VERIFY_PROJECT"] = project
    return A1._source_blind_environment(clean)


def _validate_candidate_structure(candidate, member_identity, level, spec):
    required = {
        "schema", "construction_ruleset", "family_member_id",
        "data_profile", "product_spine_eligible", "coordinates",
        "formula_contract", "standard_zeta", "qfactorial_index_max", "spec",
        "based_ring_identity", "coverage", "producer_checks",
        "claim_boundaries",
    }
    if (
            not isinstance(candidate, dict) or set(candidate) != required or
            candidate["schema"] != A1.CANDIDATE_SCHEMA or
            candidate["construction_ruleset"] != A1.RULESET or
            candidate["family_member_id"] != member_identity["id"] or
            candidate["data_profile"] != A1.DATA_PROFILE or
            candidate["product_spine_eligible"] is not True or
            candidate["coordinates"] !=
                member_identity["payload"]["coordinates"] or
            candidate["coordinates"]["level"] != level or
            candidate["formula_contract"] != A1.FORMULA_CONTRACT or
            candidate["qfactorial_index_max"] != 2 * level + 1 or
            candidate["producer_checks"] != A1.PRODUCER_CHECKS or
            candidate["claim_boundaries"] != {
                "braided_fusion_category_presentation": True,
                "pentagon_and_hexagon_authority_requires_independent_replay":
                    True,
                "compatible_unitarity_claimed": False,
                "microscopic_realization_claimed": False,
            }):
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction candidate changed its fixed profile")
    try:
        A1._validate_algnum(candidate["standard_zeta"])
        DBS.validate_spec_v3(candidate["spec"])
        K2.validate_based_ring_identity(candidate["based_ring_identity"])
    except Exception as exc:
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction candidate is not exact complete data") from exc
    if (
            CI.canonical_bytes(candidate["spec"]) !=
                CI.canonical_bytes(spec) or
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != [] or
            spec["labels"] != [str(value) for value in range(level + 1)] or
            spec["unit"] != "0" or
            candidate["coverage"] != {
                "fusion_nonzero_row_count": len(spec["N"]),
                "required_all_nonunit_F_key_count": len(spec["F"]),
                "emitted_all_nonunit_F_key_count": len(spec["F"]),
                "required_all_nonunit_R_key_count": len(spec["R"]),
                "emitted_all_nonunit_R_key_count": len(spec["R"]),
            }):
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction candidate differs from its exact presentation")
    expected_ring = K2.mint_based_ring_identity(
        spec["labels"], spec["unit"], spec["N"])
    _same_identity(
        candidate["based_ring_identity"], expected_ring,
        "A1 construction based ring")
    return candidate


def _member_input(resolved, member):
    level = member["level"]
    presentation, _presentation_raw = _loads_resolved(
        resolved, member["presentation"], ADAPTER.BRAIDED_PRESENTATION_PROFILE,
        "A1 construction presentation")
    artifact, _artifact_raw = _loads_resolved(
        resolved, member["family_member_artifact"], A1.ARTIFACT_SCHEMA,
        "A1 construction artifact")
    manifest_reference = resolved.document["body"]["family_manifest_identity"]
    manifest_identity, _manifest_raw = _loads_resolved(
        resolved, manifest_reference,
        "canonical-identity@v1", "A1 family-manifest identity")
    member_identity, _member_raw = _loads_resolved(
        resolved, member["family_member_identity"],
        "canonical-identity@v1", "A1 family-member identity")
    construction_identity, _construction_raw = _loads_resolved(
        resolved, member["construction_replay_identity"],
        "canonical-identity@v1", "A1 construction-replay identity")
    if (
            artifact != {
                "schema": A1.ARTIFACT_SCHEMA,
                "family_manifest_identity": manifest_identity,
                "family_member_identity": member_identity,
                "construction_replay_identity": construction_identity,
            }):
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction artifact differs from its exact identities")
    try:
        CI.validate_identity(
            manifest_identity,
            expected_domain=A1.ORIGIN.FAMILY_MANIFEST_DOMAIN,
            expected_namespace="FM")
        manifest = A1.validate_manifest(manifest_identity["payload"])
        expected_manifest = CI.mint_identity(
            A1.ORIGIN.FAMILY_MANIFEST_DOMAIN, "FM", manifest)
        CI.validate_identity(
            member_identity,
            expected_domain=A1.ORIGIN.FAMILY_MEMBER_DOMAIN,
            expected_namespace="FPM")
        expected_member = CI.mint_identity(
            A1.ORIGIN.FAMILY_MEMBER_DOMAIN, "FPM",
            A1._member_payload(manifest_identity, manifest, level))
        CI.validate_identity(
            construction_identity,
            expected_domain=A1.ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
            expected_namespace="CR")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction identities do not remint structurally") from exc
    _same_identity(
        manifest_identity, expected_manifest, "A1 family-manifest identity")
    _same_identity(member_identity, expected_member, "A1 family-member identity")
    replay = construction_identity["payload"]
    if (
            not isinstance(replay, dict) or
            set(replay) != {
                "schema", "construction_ruleset", "admission_grade",
                "family_manifest_id", "family_member_id",
                "verification_contract", "candidate"} or
            replay["schema"] != A1.REPLAY_SCHEMA or
            replay["construction_ruleset"] != A1.RULESET or
            replay["admission_grade"] != A1.ADMISSION_GRADE or
            replay["family_manifest_id"] != manifest_identity["id"] or
            replay["family_member_id"] != member_identity["id"] or
            replay["verification_contract"] != {
                "formula_reconstruction":
                    "independent_q_integer_quotient_q6j@v1",
                "fusion_verifier": "Verify.verify_fusion_category",
                "braiding_verifier": "Verify.verify_braided",
                "classification_crosscheck": "Verify.verify_modular",
                "fresh_reexecution_required_for_authority": True,
            }):
        raise CausalA1ConstructionMembershipRejected(
            "A1 construction-replay identity changed its contract")
    _validate_candidate_structure(
        replay["candidate"], member_identity, level, presentation)
    expected_construction = CI.mint_identity(
        A1.ORIGIN.CONSTRUCTION_REPLAY_DOMAIN, "CR", replay)
    _same_identity(
        construction_identity, expected_construction,
        "A1 construction-replay identity")
    return presentation, artifact, manifest_reference


def _validate_fresh_replay(replay, level, presentation):
    required = {
        "schema", "construction_ruleset", "admission_grade",
        "replayed_levels", "F_key_counts", "R_key_counts",
        "modular_classes", "formula_reconstruction_passed",
        "pentagon_passed", "both_hexagons_passed",
        "fresh_general_verifier_replay_passed",
    }
    if (
            not isinstance(replay, dict) or set(replay) != required or
            replay["schema"] != A1.INDEPENDENT_SCHEMA or
            replay["construction_ruleset"] != A1.RULESET or
            replay["admission_grade"] != A1.ADMISSION_GRADE or
            replay["replayed_levels"] != [level] or
            replay["F_key_counts"] != [len(presentation["F"])] or
            replay["R_key_counts"] != [len(presentation["R"])] or
            replay["modular_classes"] != ["MTC_pseudounitary"] or
            any(replay[field] is not True for field in (
                "formula_reconstruction_passed", "pentagon_passed",
                "both_hexagons_passed",
                "fresh_general_verifier_replay_passed"))):
        raise CausalA1ConstructionMembershipRejected(
            "fresh A1 construction replay did not prove the exact member")
    return _copy_exact(replay)


def _replay_reference(replay):
    raw = CI.canonical_bytes(replay)
    artifact_id = REPLAY_PREFIX + _sha256(CI.canonical_bytes([
        REPLAY_TAG, A1.INDEPENDENT_SCHEMA, len(raw), _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, A1.INDEPENDENT_SCHEMA, raw), raw


def _no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_FIELDS):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership crossed a downstream authority boundary")


def validate_membership(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            "construction membership is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "membership_id", "body"} or
            exact["schema"] != MEMBERSHIP_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _MEMBERSHIP_FIELDS):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != MEMBERSHIP_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["level"] not in _LEVELS or
            body["construction_ruleset"] != A1.RULESET or
            body["data_profile"] != A1.DATA_PROFILE or
            body["category_output_profile"] !=
                ADAPTER.BRAIDED_PRESENTATION_PROFILE or
            any(body[field] is not True for field in _TRUE_FIELDS)):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership changed its fixed scientific scope")
    _no_authority(body)
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("family_manifest_identity", "canonical-identity@v1"),
            ("family_member_identity", "canonical-identity@v1"),
            ("construction_replay_identity", "canonical-identity@v1"),
            ("construction_artifact", A1.ARTIFACT_SCHEMA),
            ("physical_presentation", ADAPTER.BRAIDED_PRESENTATION_PROFILE),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("runtime_contract", RUNTIME.SCHEMA),
            ("fresh_construction_replay", A1.INDEPENDENT_SCHEMA)):
        _validate_reference(body[field], schema, "construction " + field)
    origins = body["proposal_origins"]
    if (
            not isinstance(origins, list) or not origins or
            origins != sorted(origins, key=lambda row: row["artifact_id"])):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership origins are not canonical")
    for reference in origins:
        _validate_reference(reference, ADAPTER.ORIGIN_SCHEMA,
                            "construction proposal origin")
    if len({row["artifact_id"] for row in origins}) != len(origins):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership repeats a proposal origin")
    if exact["membership_id"] != _content_id(
            MEMBERSHIP_PREFIX, MEMBERSHIP_TAG, body):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership address changed")
    return exact


def membership_reference(document):
    exact = validate_membership(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["membership_id"], MEMBERSHIP_SCHEMA, raw)


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1ConstructionMembershipRejected(
            "construction-membership result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm", "result_id",
                "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _RESULT_FIELDS):
        raise CausalA1ConstructionMembershipRejected(
            "construction-membership result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["package_profile"] != PACKAGE.PACKAGE_PROFILE or
            body["construction_ruleset"] != A1.RULESET or
            body["data_profile"] != A1.DATA_PROFILE or
            body["levels"] != list(_LEVELS) or
            body["member_count"] != len(_LEVELS) or
            body["successor_requirements"] !=
                [_copy_exact(row) for row in SUCCESSOR_REQUIREMENTS] or
            any(body[field] is not True for field in _TRUE_FIELDS)):
        raise CausalA1ConstructionMembershipRejected(
            "construction-membership result changed its fixed scope")
    _no_authority(body)
    _validate_reference(
        body["source_package"], PACKAGE.SCHEMA,
        "construction-membership source package")
    _validate_reference(
        body["implementation"], IMPLEMENTATION_SCHEMA,
        "construction-membership implementation")
    _validate_reference(
        body["runtime_contract"], RUNTIME.SCHEMA,
        "construction-membership runtime")
    members = body["members"]
    if (
            not isinstance(members, list) or
            [row.get("level") for row in members
             if isinstance(row, dict)] != list(_LEVELS) or
            any(not isinstance(row, dict) or
                set(row) != _MEMBER_ROW_FIELDS for row in members)):
        raise CausalA1ConstructionMembershipRejected(
            "construction-membership member accounting changed")
    for row in members:
        _validate_reference(
            row["physical_presentation"],
            ADAPTER.BRAIDED_PRESENTATION_PROFILE,
            "construction result presentation")
        _validate_reference(
            row["construction_replay_identity"], "canonical-identity@v1",
            "construction result identity")
        _validate_reference(
            row["fresh_construction_replay"], A1.INDEPENDENT_SCHEMA,
            "construction result replay")
        _validate_reference(
            row["construction_membership"], MEMBERSHIP_SCHEMA,
            "construction result membership")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalA1ConstructionMembershipRejected(
            "construction-membership result address changed")
    return exact


def result_reference(document):
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact["result_id"], SCHEMA, raw)


_EXECUTION_FACTORY_TOKEN = object()


class CausalA1ConstructionMembershipExecution:
    """Nonserializable exact result plus its complete process-local evidence."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalA1ConstructionMembershipRejected(
                "construction-membership execution lacks its fresh factory")
        exact = validate_result(result)
        for row in exact["body"]["members"]:
            reference = row["construction_membership"]
            try:
                raw = artifacts[reference["artifact_id"]]
                _reference_matches_raw(
                    reference, raw, "construction membership evidence")
                membership = validate_membership(
                    CI.loads_exact_json(raw.decode("utf-8")))
            except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
                if isinstance(exc, CausalA1ConstructionMembershipRejected):
                    raise
                raise CausalA1ConstructionMembershipRejected(
                    "construction membership evidence is unavailable") from exc
            body = membership["body"]
            if (
                    body["source_package"] != exact["body"]["source_package"] or
                    body["implementation"] != exact["body"]["implementation"] or
                    body["runtime_contract"] !=
                        exact["body"]["runtime_contract"] or
                    body["level"] != row["level"] or
                    body["physical_presentation"] !=
                        row["physical_presentation"] or
                    body["construction_replay_identity"] !=
                        row["construction_replay_identity"] or
                    body["fresh_construction_replay"] !=
                        row["fresh_construction_replay"]):
                raise CausalA1ConstructionMembershipRejected(
                    "construction membership differs from its result row")
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("construction-membership executions are immutable")

    def __reduce__(self):
        raise TypeError("construction-membership executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("construction-membership executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1ConstructionMembershipRejected(
                "artifact is outside this construction-membership execution") \
                from exc


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "construction-membership artifact")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "construction-membership artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


def execute_construction_membership(resolved_package, *, environment=None):
    """Freshly establish A1 construction membership for levels 1--4 only."""
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalA1FamilyPackage):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership requires a freshly reopened A1 package")
    package = resolved_package.document
    if (
            package["body"]["source_lane"] != "symmetry_coordinates" or
            package["body"]["parameter_points"] !=
                [{"level": level} for level in _LEVELS]):
        raise CausalA1ConstructionMembershipRejected(
            "construction membership requires the exact A1 levels 1--4 package")
    package_raw = CI.canonical_bytes(package)
    package_reference = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    implementation, implementation_raw, implementation_reference, sources = (
        _implementation_snapshot())
    clean = _runtime_environment(environment)
    try:
        runtime = RUNTIME.observe(
            clean,
            observation_context="first_positive_fresh_replay_process",
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise CausalA1ConstructionMembershipUnavailable(
            "the pinned exact A1 replay runtime could not be attested") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)

    artifacts = {}
    _put_artifact(artifacts, package_reference, package_raw)
    package_index = {
        reference["artifact_id"]: reference
        for reference in package["body"]["artifact_index"]}
    if set(package_index) != set(resolved_package.artifact_ids):
        raise CausalA1ConstructionMembershipRejected(
            "resolved A1 package object set changed after reopen")
    for artifact_id in resolved_package.artifact_ids:
        _put_artifact(
            artifacts, package_index[artifact_id],
            resolved_package.artifact_bytes(artifact_id))
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"], sources[row["logical_name"]])
    _put_artifact(artifacts, runtime_reference, runtime_raw)

    rows = []
    for member in package["body"]["members"]:
        level = member["level"]
        presentation, construction_artifact, manifest_reference = _member_input(
            resolved_package, member)
        try:
            fresh = A1.independent_replay(
                [construction_artifact], environment=clean)
        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            raise CausalA1ConstructionMembershipRejected(
                "fresh A1 construction replay failed for level %d" % level) \
                from exc
        fresh = _validate_fresh_replay(fresh, level, presentation)
        fresh_reference, fresh_raw = _replay_reference(fresh)
        _put_artifact(artifacts, fresh_reference, fresh_raw)

        construction_artifact_reference = member["family_member_artifact"]
        body = {
            "activation": "scientific-milestone-candidate",
            "authority": MEMBERSHIP_AUTHORITY,
            "source_package": package_reference,
            "source_lane": "symmetry_coordinates",
            "level": level,
            "construction_ruleset": A1.RULESET,
            "data_profile": A1.DATA_PROFILE,
            "category_output_profile": ADAPTER.BRAIDED_PRESENTATION_PROFILE,
            "family_manifest_identity": manifest_reference,
            "family_member_identity": member["family_member_identity"],
            "construction_replay_identity":
                member["construction_replay_identity"],
            "construction_artifact": construction_artifact_reference,
            "physical_presentation": member["presentation"],
            "proposal_origins": _copy_exact(member["origin_artifacts"]),
            "implementation": implementation_reference,
            "runtime_contract": runtime_reference,
            "fresh_construction_replay": fresh_reference,
            **{field: True for field in _TRUE_FIELDS},
            **{field: False for field in _FALSE_FIELDS},
        }
        membership = {
            "schema": MEMBERSHIP_SCHEMA,
            "canonicalizer": CONTRACT.CANONICALIZER,
            "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
            "membership_id": _content_id(
                MEMBERSHIP_PREFIX, MEMBERSHIP_TAG, body),
            "body": body,
        }
        validate_membership(membership)
        membership_raw = CI.canonical_bytes(membership)
        membership_ref = membership_reference(membership)
        _put_artifact(artifacts, membership_ref, membership_raw)
        rows.append({
            "level": level,
            "physical_presentation": member["presentation"],
            "construction_replay_identity":
                member["construction_replay_identity"],
            "fresh_construction_replay": fresh_reference,
            "construction_membership": membership_ref,
        })

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_package": package_reference,
        "source_lane": "symmetry_coordinates",
        "package_profile": PACKAGE.PACKAGE_PROFILE,
        "construction_ruleset": A1.RULESET,
        "data_profile": A1.DATA_PROFILE,
        "implementation": implementation_reference,
        "runtime_contract": runtime_reference,
        "members": rows,
        "successor_requirements": [
            _copy_exact(row) for row in SUCCESSOR_REQUIREMENTS],
        "member_count": len(rows),
        "levels": [row["level"] for row in rows],
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    validate_result(result)
    result_raw = CI.canonical_bytes(result)
    _put_artifact(artifacts, result_reference(result), result_raw)
    return CausalA1ConstructionMembershipExecution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)
