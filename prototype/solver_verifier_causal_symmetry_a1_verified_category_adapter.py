"""A1 levels 1--4 adapter into the lane-neutral category handoff.

The production entry consumes only the exact process-local independent-C7
capability.  It follows the already-validated C7 -> C6 -> primary transport ->
construction-origin chain, then invokes the ADR-0042 lane-neutral remint and
membership builders.  It never reruns construction or category algebra and
does not call admission, reference, release, current-view, writer, or product
code.
"""

import hashlib
import os
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_construction_membership as CONSTRUCTION
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON


SCHEMA = "scientific-causal-a1-verified-category-handoff@v1-candidate"
AUTHORITY = (
    "four_exact_a1_braided_members_lane_neutral_adr0042_membership_"
    "candidates_no_admission_no_release_no_reference_no_writer")
RESULT_PREFIX = "causal-a1-verified-category-handoff-sha256-"
RESULT_TAG = "autotqft-causal-a1-verified-category-handoff@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_causal_a1_verified_category_handoff_v1_candidate.schema.json")
_LEVELS = (1, 2, 3, 4)
_RANKS = (2, 3, 4, 5)

_TRUE_FIELDS = (
    "exact_four_member_source_scope_bound",
    "exact_a1_level_rank_bijection_bound",
    "source_c7_process_local_capability_required",
    "source_c7_member_identity_join_replayed",
    "source_c6_two_path_validity_join_replayed",
    "primary_transport_construction_origin_chain_bound",
    "lane_neutral_adr0042_f_and_r_memberships_built",
    "all_four_braided_members_retained",
    "level_1_crosspath_support_retained",
    "category_algebra_not_recomputed",
)

_FALSE_FIELDS = (
    "standalone_durable_authority",
    "focused_synthetic_compilation_authority",
    "cross_lane_common_membership_merge_established",
    "construction_recomputed",
    "c6_recomputed",
    "c7_recomputed",
    "global_equivalence_quotient_authority",
    "category_admission_authority",
    "release_qualification_established",
    "release_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "solution_family_exhaustion_authority",
    "symmetry_family_exhaustion_authority",
    "category_rank_census_authority",
    "external_union_authority",
    "genesis_authority",
    "scientific_authority",
)


class CausalA1VerifiedCategoryHandoffRejected(ValueError):
    """The exact A1-to-common category handoff failed closed."""


_FACTORY_TOKEN = object()
_SOURCE_COMPILE_TOKEN = object()
_SYNTHETIC_TEST_TOKEN = object()

# Public production-route identities are captured once.  A replacement module
# attribute is rejected before the replacement callable can run.
_PRODUCTION_C7_EXECUTION_TYPE = C7.CausalA1IndependentC7Execution
_PRODUCTION_C7_RESULT_PROPERTY = C7.CausalA1IndependentC7Execution.result
_PRODUCTION_C7_ARTIFACT_IDS_PROPERTY = (
    C7.CausalA1IndependentC7Execution.artifact_ids)
_PRODUCTION_C7_SOURCE_IDS_PROPERTY = (
    C7.CausalA1IndependentC7Execution.source_c6_artifact_ids)
_PRODUCTION_C7_ARTIFACT_BYTES = (
    C7.CausalA1IndependentC7Execution.artifact_bytes)
_PRODUCTION_C7_VALIDATE_EXECUTION = C7.validate_execution
_PRODUCTION_C7_VALIDATE_RESULT = C7.validate_result
_PRODUCTION_C7_RESULT_REFERENCE = C7.result_reference
_PRODUCTION_C7_VALIDATE_MEMBER = C7.validate_member
_PRODUCTION_C6_VALIDATE_MEMBER = C6.validate_member
_PRODUCTION_PRIMARY_VALIDATE_QUALIFICATION = PRIMARY.validate_qualification
_PRODUCTION_CONSTRUCTION_VALIDATE_MEMBERSHIP = (
    CONSTRUCTION.validate_membership)
_PRODUCTION_COMMON_BUILD_MEMBER = COMMON.build_braided_member_candidate
_PRODUCTION_COMMON_VALIDATE_MEMBER = COMMON.validate_member
_PRODUCTION_COMMON_VALIDATE_WITH_ARTIFACTS = (
    COMMON.validate_member_with_artifacts)

_PRODUCTION_ROUTE_BINDINGS = (
    (C7, "validate_execution", _PRODUCTION_C7_VALIDATE_EXECUTION),
    (C7, "validate_result", _PRODUCTION_C7_VALIDATE_RESULT),
    (C7, "result_reference", _PRODUCTION_C7_RESULT_REFERENCE),
    (C7, "validate_member", _PRODUCTION_C7_VALIDATE_MEMBER),
    (C6, "validate_member", _PRODUCTION_C6_VALIDATE_MEMBER),
    (PRIMARY, "validate_qualification",
     _PRODUCTION_PRIMARY_VALIDATE_QUALIFICATION),
    (CONSTRUCTION, "validate_membership",
     _PRODUCTION_CONSTRUCTION_VALIDATE_MEMBERSHIP),
    (COMMON, "build_braided_member_candidate",
     _PRODUCTION_COMMON_BUILD_MEMBER),
    (COMMON, "validate_member", _PRODUCTION_COMMON_VALIDATE_MEMBER),
    (COMMON, "validate_member_with_artifacts",
     _PRODUCTION_COMMON_VALIDATE_WITH_ARTIFACTS),
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return RESULT_PREFIX + _sha256([RESULT_TAG, body])


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 verified-category schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 verified-category schema rejected the document") from exc


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " changed artifact profile")
    return reference


def _reference_for_document(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw)


def _load_raw(loader, reference, label):
    _validate_reference(reference, reference["artifact_schema"], label)
    try:
        raw = loader(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " exact bytes are absent") from exc
    if not isinstance(raw, bytes):
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " differs from its exact reference")
    return raw


def _load_json(loader, reference, schema, label):
    _validate_reference(reference, schema, label)
    raw = _load_raw(loader, reference, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " is not canonical exact JSON")
    return document


def _same_identity(left, right, label):
    try:
        same = (
            left.get("id") == right.get("id") and
            CI.compare_identity_for_write(left, right))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " is not an exact identity") from exc
    if not same:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " identities differ")
    return left


def _same_reference(left, right, label):
    if left != right:
        raise CausalA1VerifiedCategoryHandoffRejected(
            label + " exact references differ")
    return left


def _put(store, reference, raw):
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "A1 verified-category output address collision")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "generated output differs from its exact reference")
    store[reference["artifact_id"]] = raw


def _generated_index(store):
    rows = []
    for artifact_id in sorted(store):
        raw, schema = store[artifact_id]
        rows.append(CONTRACT.artifact_reference(artifact_id, schema, raw))
    return rows


def _member_ref(document):
    _PRODUCTION_COMMON_VALIDATE_MEMBER(document)
    return _reference_for_document(document, "member_id", COMMON.SCHEMA)


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 verified-category result is not exact JSON") from exc
    _schema_validate(exact)
    body = exact["body"]
    rows = body["members"]
    generated = body["generated_artifact_index"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            exact["result_id"] != _content_id(body) or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            body["member_count"] != 4 or
            [row["level"] for row in rows] != list(_LEVELS) or
            [row["rank"] for row in rows] != list(_RANKS) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS) or
            generated != sorted(
                generated, key=lambda ref: ref["artifact_id"]) or
            len({ref["artifact_id"] for ref in generated}) != len(generated) or
            body["generated_artifact_count"] != len(generated) or
            body["generated_artifact_index_sha256"] != _sha256(generated)):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 verified-category result crossed its candidate boundary")
    _validate_reference(
        body["source_c7_result"], C7.SCHEMA, "source C7 result")
    required_generated = set()
    based_ring_ids = set()
    braided_memberships = set()
    for row in rows:
        if row["rank"] != row["level"] + 1:
            raise CausalA1VerifiedCategoryHandoffRejected(
                "A1 handoff level/rank bijection changed")
        for field, schema in (
                ("based_ring_identity", "canonical-identity@v1"),
                ("source_c7_member", C7.MEMBER_SCHEMA),
                ("source_c6_member", C6.MEMBER_SCHEMA),
                ("source_primary_qualification",
                 PRIMARY.QUALIFICATION_SCHEMA),
                ("source_construction_membership",
                 CONSTRUCTION.MEMBERSHIP_SCHEMA),
                ("verified_category_member", COMMON.SCHEMA),
                ("fusion_membership", COMMON.RELEASE.MEMBERSHIP_SCHEMA),
                ("braided_membership", COMMON.RELEASE.MEMBERSHIP_SCHEMA)):
            _validate_reference(row[field], schema, "member " + field)
        COMMON.RELEASE.validate_mathematical_identity(
            row["braided_mathematical_category_identity"],
            expected_level="R")
        crosspath = row["level_1_crosspath_support"]
        if row["level"] == 1:
            _validate_reference(
                crosspath, "symmetry-category-crosspath-replay@v1",
                "level-one crosspath support")
        elif crosspath is not None:
            raise CausalA1VerifiedCategoryHandoffRejected(
                "A1 level two-through-four acquired crosspath support")
        based_ring_ids.add(row["based_ring_identity"]["artifact_id"])
        braided_memberships.add(row["braided_membership"]["artifact_id"])
        required_generated.update((
            row["verified_category_member"]["artifact_id"],
            row["fusion_membership"]["artifact_id"],
            row["braided_membership"]["artifact_id"],
        ))
    if len(based_ring_ids) != 4 or len(braided_memberships) != 4:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff collapsed distinct source members")
    generated_ids = {ref["artifact_id"] for ref in generated}
    if not required_generated.issubset(generated_ids):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff generated index omitted a member root")
    return exact


def result_reference(document):
    exact = validate_result(document)
    return _reference_for_document(document, "result_id", SCHEMA)


def _validate_source_member(row, result_reference, loader):
    level = row["level"]
    c7_member = _PRODUCTION_C7_VALIDATE_MEMBER(_load_json(
        loader, row["member"], C7.MEMBER_SCHEMA, "source C7 member"))
    c7_body = c7_member["body"]
    if (
            c7_body["level"] != level or
            c7_body["rank"] != row["rank"] or
            c7_body["independent_r_sp2_identity"] !=
                row["category_identity"] or
            c7_body["based_ring_identity"] != row["based_ring_identity"]):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "source C7 result/member join changed")

    c6_member = _PRODUCTION_C6_VALIDATE_MEMBER(_load_json(
        loader, c7_body["source_c6_member"], C6.MEMBER_SCHEMA,
        "source C6 member"))
    c6_body = c6_member["body"]
    if (
            c6_body["level"] != level or c6_body["rank"] != row["rank"] or
            c6_body["based_ring_identity"] != c7_body["based_ring_identity"] or
            c6_body["fusion_projection"] != c7_body["fusion_subject"] or
            c6_body["physical_presentation"] != c7_body["braided_subject"] or
            c6_body["logical_f"] != c7_body["logical_f"] or
            c6_body["logical_r"] != c7_body["logical_r"]):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "source C7/C6 member join changed")
    for path_name, prefix in (("fusion_path", "fusion"),
                              ("braided_path", "braided")):
        path = c6_body[path_name]
        for path_field, c7_field in (
                ("primary_receipt", "primary_" + prefix + "_c6_receipt"),
                ("independent_receipt",
                 "independent_" + prefix + "_c6_receipt"),
                ("assurance_receipt", prefix + "_c6_assurance_receipt")):
            _same_reference(
                path[path_field], c7_body[c7_field],
                "source C7/C6 " + prefix + " receipt")

    qualification = _PRODUCTION_PRIMARY_VALIDATE_QUALIFICATION(_load_json(
        loader, c6_body["source_primary_qualification"],
        PRIMARY.QUALIFICATION_SCHEMA, "source primary qualification"))
    qbody = qualification["body"]
    for left, right, label in (
            (qbody["based_ring_identity"], c6_body["based_ring_identity"],
             "primary/C6 based ring"),
            (qbody["physical_presentation"],
             c6_body["physical_presentation"], "primary/C6 physical R"),
            (qbody["fusion_projection"], c6_body["fusion_projection"],
             "primary/C6 physical F"),
            (qbody["logical_n"], c6_body["logical_n"],
             "primary/C6 logical N"),
            (qbody["logical_f"], c6_body["logical_f"],
             "primary/C6 logical F"),
            (qbody["logical_r"], c6_body["logical_r"],
             "primary/C6 logical R"),
            (qbody["primary_fusion_validity_receipt"],
             c6_body["fusion_path"]["primary_receipt"],
             "primary/C6 F receipt"),
            (qbody["primary_braided_validity_receipt"],
             c6_body["braided_path"]["primary_receipt"],
             "primary/C6 R receipt")):
        _same_reference(left, right, label)
    if qbody["level"] != level or qbody["rank"] != row["rank"]:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "primary qualification level/rank changed")

    f_identity = _load_json(
        loader, qbody["primary_f_sp2_identity"], "canonical-identity@v1",
        "primary F SP2 identity")
    r_identity = _load_json(
        loader, qbody["primary_r_sp2_identity"], "canonical-identity@v1",
        "primary R SP2 identity")
    K2.validate_spine_identity(f_identity, expected_level="F")
    K2.validate_spine_identity(r_identity, expected_level="R")
    based_ring = _load_json(
        loader, qbody["based_ring_identity"], "canonical-identity@v1",
        "source based-ring identity")
    K2.validate_based_ring_identity(based_ring)
    _same_identity(
        based_ring, f_identity["payload"]["based_ring_identity"],
        "based ring/F SP2")
    _same_identity(f_identity, c7_body["primary_f_sp2_identity"],
                   "primary/C7 F SP2")
    _same_identity(r_identity, c7_body["primary_r_sp2_identity"],
                   "primary/C7 R SP2")
    _same_identity(f_identity, c7_body["independent_f_sp2_identity"],
                   "independent C7 F SP2")
    _same_identity(r_identity, c7_body["independent_r_sp2_identity"],
                   "independent C7 R SP2")

    construction = _PRODUCTION_CONSTRUCTION_VALIDATE_MEMBERSHIP(_load_json(
        loader, qbody["source_construction_membership"],
        CONSTRUCTION.MEMBERSHIP_SCHEMA, "source construction membership"))
    construction_body = construction["body"]
    if (
            construction_body["level"] != level or
            construction_body["source_lane"] != "symmetry_coordinates" or
            construction_body["physical_presentation"] !=
                qbody["physical_presentation"] or
            construction_body["source_package"] != qbody["source_package"]):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "construction/primary exact member join changed")

    logical_n = _load_json(
        loader, qbody["logical_n"], N_ARTIFACT.LOGICAL_SCHEMA, "logical N")
    logical_f = _load_json(
        loader, qbody["logical_f"], F_ARTIFACT.LOGICAL_SCHEMA, "logical F")
    logical_r = _load_json(
        loader, qbody["logical_r"], R_ARTIFACT.LOGICAL_SCHEMA, "logical R")
    N_ARTIFACT.validate_logical_presentation_identity(logical_n)
    F_ARTIFACT.validate_logical_presentation_identity(logical_f)
    R_ARTIFACT.validate_logical_presentation_identity(logical_r)

    # Content-bind all origins here.  The generic layer intentionally treats
    # these profiles as opaque bytes; the A1 typed membership fixes the exact
    # complete origin list and semantics.
    for index, origin in enumerate(construction_body["proposal_origins"]):
        _load_raw(loader, origin, "proposal origin " + str(index))
    if level == 1:
        _load_raw(
            loader, c7_body["level_1_category_crosspath"],
            "level-one crosspath support")

    common_member, assignments = _PRODUCTION_COMMON_BUILD_MEMBER(
        source_lane="symmetry_coordinates",
        source_member_key="causal-a1/level-%04d" % level,
        simple_object_rank=row["rank"],
        source_execution_root=result_reference,
        local_validity_assurance=c7_body["source_c6_member"],
        identity_assurance=row["member"],
        origin_evidence=qbody["source_construction_membership"],
        origin_support=construction_body["proposal_origins"],
        physical_fusion_presentation=c6_body["fusion_projection"],
        physical_braided_presentation=c6_body["physical_presentation"],
        logical_n=logical_n, logical_f=logical_f, logical_r=logical_r,
        primary_fusion_validity_receipt=
            c6_body["fusion_path"]["primary_receipt"],
        independent_fusion_validity_receipt=
            c6_body["fusion_path"]["independent_receipt"],
        fusion_assurance_receipt=
            c6_body["fusion_path"]["assurance_receipt"],
        primary_braided_validity_receipt=
            c6_body["braided_path"]["primary_receipt"],
        independent_braided_validity_receipt=
            c6_body["braided_path"]["independent_receipt"],
        braided_assurance_receipt=
            c6_body["braided_path"]["assurance_receipt"],
        fusion_source_sp2_identity=f_identity,
        braided_source_sp2_identity=r_identity)
    member_reference = _member_ref(common_member)
    return {
        "level": level,
        "rank": row["rank"],
        "based_ring_identity": _copy_exact(row["based_ring_identity"]),
        "source_c7_member": _copy_exact(row["member"]),
        "source_c6_member": _copy_exact(c7_body["source_c6_member"]),
        "source_primary_qualification": _copy_exact(
            c6_body["source_primary_qualification"]),
        "source_construction_membership": _copy_exact(
            qbody["source_construction_membership"]),
        "verified_category_member": member_reference,
        "fusion_membership": _copy_exact(
            common_member["body"]["fusion_membership"]),
        "braided_membership": _copy_exact(
            common_member["body"]["braided_membership"]),
        "braided_mathematical_category_identity": _copy_exact(
            common_member["body"]["braided_mathematical_category_identity"]),
        "level_1_crosspath_support": _copy_exact(
            c7_body["level_1_category_crosspath"]),
    }, common_member, assignments


def _compile_source(source_result, loader, *, _factory_token=None):
    if _factory_token not in {_SOURCE_COMPILE_TOKEN, _SYNTHETIC_TEST_TOKEN}:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 source compilation lacks its exact private factory")
    source = _PRODUCTION_C7_VALIDATE_RESULT(source_result)
    source_reference = _PRODUCTION_C7_RESULT_REFERENCE(source)
    _load_raw(loader, source_reference, "source C7 result")
    generated = {}
    rows = []
    common_members = []
    for row in source["body"]["members"]:
        output_row, member, assignments = _validate_source_member(
            row, source_reference, loader)
        member_ref = output_row["verified_category_member"]
        member_raw = CI.canonical_bytes(member)
        generated[member_ref["artifact_id"]] = (member_raw, COMMON.SCHEMA)
        for reference, raw in assignments:
            prior = generated.get(reference["artifact_id"])
            value = (raw, reference["artifact_schema"])
            if prior is not None and prior != value:
                raise CI.IdentityCollisionError(
                    "A1 handoff generated address collision")
            generated[reference["artifact_id"]] = value
        rows.append(output_row)
        common_members.append(member)
    index = _generated_index(generated)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "source_c7_result": source_reference,
        "levels": list(_LEVELS),
        "ranks": list(_RANKS),
        "members": rows,
        "member_count": len(rows),
        "generated_artifact_index": index,
        "generated_artifact_count": len(index),
        "generated_artifact_index_sha256": _sha256(index),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(body),
        "body": body,
    }
    validate_result(result)
    combined = {
        artifact_id: loader(artifact_id)
        for artifact_id in set(
            reference["artifact_id"]
            for member in common_members
            for reference in (
                member["body"]["source_execution_root"],
                member["body"]["local_validity_assurance"],
                member["body"]["identity_assurance"],
                member["body"]["origin_evidence"],
                *member["body"]["origin_support"],
                member["body"]["physical_fusion_presentation"],
                member["body"]["physical_braided_presentation"],
                member["body"]["logical_n"], member["body"]["logical_f"],
                member["body"]["logical_r"],
                member["body"]["primary_fusion_validity_receipt"],
                member["body"]["independent_fusion_validity_receipt"],
                member["body"]["fusion_assurance_receipt"],
                member["body"]["primary_braided_validity_receipt"],
                member["body"]["independent_braided_validity_receipt"],
                member["body"]["braided_assurance_receipt"],
            ))}
    combined.update({artifact_id: raw for artifact_id, (raw, _schema)
                     in generated.items()})
    for member in common_members:
        _PRODUCTION_COMMON_VALIDATE_WITH_ARTIFACTS(member, combined)
    return result, generated


def _compile_validated_source(source_result, loader, *, _test_token=None):
    """Private focused seam; public callers must use the C7 capability route."""
    if _test_token is not _SYNTHETIC_TEST_TOKEN:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "synthetic A1 handoff compilation is test-private")
    return _compile_source(
        source_result, loader, _factory_token=_SYNTHETIC_TEST_TOKEN)


def _require_production_c7(c7_execution):
    if any(getattr(module, name, None) is not expected
           for module, name, expected in _PRODUCTION_ROUTE_BINDINGS):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 public handoff route changed after adapter import")
    if (
            C7.CausalA1IndependentC7Execution is not
                _PRODUCTION_C7_EXECUTION_TYPE or
            C7.CausalA1IndependentC7Execution.result is not
                _PRODUCTION_C7_RESULT_PROPERTY or
            C7.CausalA1IndependentC7Execution.artifact_ids is not
                _PRODUCTION_C7_ARTIFACT_IDS_PROPERTY or
            C7.CausalA1IndependentC7Execution.source_c6_artifact_ids is not
                _PRODUCTION_C7_SOURCE_IDS_PROPERTY or
            C7.CausalA1IndependentC7Execution.artifact_bytes is not
                _PRODUCTION_C7_ARTIFACT_BYTES or
            C7.validate_execution is not _PRODUCTION_C7_VALIDATE_EXECUTION):
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 public C7 route changed after adapter import")
    if type(c7_execution) is not _PRODUCTION_C7_EXECUTION_TYPE:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff requires the exact process-local C7 capability")
    return _PRODUCTION_C7_VALIDATE_EXECUTION(c7_execution)


class CausalA1VerifiedCategoryHandoffExecution:
    """Immutable process-local handoff retaining its exact C7 capability."""

    __slots__ = ("_source", "_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, source, result, generated, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CausalA1VerifiedCategoryHandoffRejected(
                "A1 handoff execution lacks its exact factory")
        _require_production_c7(source)
        exact = validate_result(result)
        if _generated_index(generated) != exact["body"][
                "generated_artifact_index"]:
            raise CausalA1VerifiedCategoryHandoffRejected(
                "A1 handoff factory output differs from its generated index")
        result_raw = CI.canonical_bytes(exact)
        artifacts = {
            artifact_id: raw for artifact_id, (raw, _schema) in generated.items()}
        result_ref = result_reference(exact)
        artifacts[result_ref["artifact_id"]] = result_raw
        object.__setattr__(self, "_source", source)
        object.__setattr__(self, "_result_raw", result_raw)
        object.__setattr__(self, "_artifact_bytes", artifacts)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("A1 verified-category handoffs are immutable")

    def __reduce__(self):
        raise TypeError("A1 verified-category handoffs are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("A1 verified-category handoffs are process-local")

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
            raise CausalA1VerifiedCategoryHandoffRejected(
                "artifact is outside this A1 handoff execution") from exc


def compile_verified_category_handoff(c7_execution):
    """Compile A1 levels 1--4 from the exact production C7 capability."""
    source = _require_production_c7(c7_execution)
    result, generated = _compile_source(
        source, c7_execution.artifact_bytes,
        _factory_token=_SOURCE_COMPILE_TOKEN)
    return CausalA1VerifiedCategoryHandoffExecution(
        c7_execution, result, generated, _factory_token=_FACTORY_TOKEN)


def validate_execution(execution):
    if type(execution) is not CausalA1VerifiedCategoryHandoffExecution:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff validation requires its process-local capability")
    source = _require_production_c7(execution._source)
    expected, generated = _compile_source(
        source, execution._source.artifact_bytes,
        _factory_token=_SOURCE_COMPILE_TOKEN)
    if expected != execution.result:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff result differs from its exact source")
    expected_bytes = {
        artifact_id: raw for artifact_id, (raw, _schema) in generated.items()}
    result_ref = result_reference(expected)
    expected_bytes[result_ref["artifact_id"]] = CI.canonical_bytes(expected)
    if expected_bytes != execution._artifact_bytes:
        raise CausalA1VerifiedCategoryHandoffRejected(
            "A1 handoff output inventory changed")
    return expected
