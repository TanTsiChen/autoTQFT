"""Lane-neutral package over one closed six-member release qualification.

The input qualification already owns the admitted category/A1 members, the
release-basis assurances and pair partition, and eleven fresh exact verifier
receipts.  This module adds no category algebra.  It projects that closed
graph into twelve membership-scoped package assurances and nine complete
mathematical identity classes, then places the projection and the original
qualification in one ordinary closed-artifact closure.

The result is deliberately still a candidate.  It is suitable input for a
later package adapter/current-view transaction, but grants no release,
current-view, writer, product, census, novelty, or genesis authority.
"""

from __future__ import annotations

import builtins
import hashlib
import os
import re

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification \
    as QUALIFICATION
import solver_verifier_lane_neutral_release_basis as SHARED_BASIS
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL


SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-package@"
    "v1-candidate")
ASSURANCE_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-qualified-support@"
    "v1-candidate")
BODY_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-package-body@v1")
ASSURANCE_BODY_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-qualified-support-body@v1")
PACKAGE_PREFIX = (
    "lane-neutral-factorized-siblings-a1-release-package-sha256-")
ASSURANCE_PREFIX = (
    "lane-neutral-factorized-siblings-a1-qualified-support-sha256-")
PACKAGE_TAG = (
    "autotqft-lane-neutral-factorized-siblings-a1-release-package@v1")
ASSURANCE_TAG = (
    "autotqft-lane-neutral-factorized-siblings-a1-qualified-support@v1")
AUTHORITY = (
    "closed_six_member_lane_neutral_release_package_no_writer_no_release")
ASSURANCE_AUTHORITY = (
    "exact_basis_and_fresh_verifier_support_join_no_writer_no_release")
PROFILE_COUNT = 164
PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "e898f93deff2f987962901cce8bfe6c2f10edffa56fc72c128436d86c38e161d")
SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scientific_lane_neutral_factorized_siblings_a1_release_package_"
    "v1_candidate.schema.json")
MODULE_SOURCE_NAME = (
    "prototype/solver_verifier_lane_neutral_factorized_siblings_a1_"
    "release_package.py")
SCHEMA_SOURCE_NAME = (
    "prototype/schemas/scientific_lane_neutral_factorized_siblings_a1_"
    "release_package_v1_candidate.schema.json")

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_LANES = frozenset({"category_coordinates", "symmetry_coordinates"})
_TRUE_ASSURANCE_FIELDS = (
    "source_qualification_exactly_bound",
    "source_member_exactly_bound",
    "basis_assurance_exactly_bound",
    "retained_primary_receipt_exactly_bound",
    "fresh_verifier_receipt_proved",
    "logical_physical_transport_retained",
    "all_origin_occurrences_retained",
    "category_algebra_not_recomputed",
)
_TRUE_PACKAGE_FIELDS = (
    "source_qualification_exactly_bound",
    "source_qualification_graph_transitively_retained",
    "every_member_f_and_r_supported_once",
    "all_basis_assurances_retained",
    "all_fresh_verifier_receipts_retained",
    "complete_mathematical_identity_partition_retained",
    "all_origin_occurrences_retained",
    "all_package_artifacts_indexed",
    "closed_artifact_reopen_required",
    "category_algebra_not_recomputed",
)
_FALSE_AUTHORITY_FIELDS = (
    "standalone_durable_authority",
    "scientific_authority",
    "category_admission_authority",
    "release_qualification_authority",
    "release_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "current_scope_authority",
    "domain_coverage_authority",
    "census_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)


class LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(ValueError):
    """The exact qualification/package projection failed closed."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package value is not exact JSON") from exc


def _sha256(value):
    raw = value if type(value) is bytes else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _load_schema_validator():
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


_SCHEMA_VALIDATOR = _load_schema_validator()


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _SCHEMA_VALIDATOR.validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package schema rejected the document") from exc


def _validate_reference(reference, schemas, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not an exact artifact reference") from exc
    if schemas is not None:
        allowed = (schemas,) if type(schemas) is str else tuple(schemas)
        if reference["artifact_schema"] not in allowed:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, None, label)
    if type(raw) is not bytes:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " differs from its exact bytes")
    return raw


def _source_reference(name, artifact_schema, media_type, raw):
    if (
            type(name) is not str or not name or
            artifact_schema not in {
                "python-source@v1", "json-schema-source@v1"} or
            media_type not in {"text/plain", "application/json"} or
            type(raw) is not bytes):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package source binding changed shape")
    return CONTRACT.artifact_reference(
        "lane-neutral-factorized-siblings-a1-release-package-source/" +
        name + "@sha256-" + _sha256(raw), artifact_schema, raw,
        media_type=media_type)


def _current_source_assignments():
    try:
        with open(os.path.abspath(__file__), "rb") as handle:
            module_raw = handle.read()
        with open(SCHEMA_PATH, "rb") as handle:
            schema_raw = handle.read()
    except OSError as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package source bytes are unavailable") from exc
    module_reference = _source_reference(
        MODULE_SOURCE_NAME, "python-source@v1", "text/plain", module_raw)
    schema_reference = _source_reference(
        SCHEMA_SOURCE_NAME, "json-schema-source@v1", "application/json",
        schema_raw)
    return (
        (module_reference, module_raw),
        (schema_reference, schema_raw),
    )


def _loads_json(raw, label="release-package artifact"):
    if type(raw) is not bytes:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not canonical JSON")
    return document


def _load_document(artifacts, reference, validator, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        return validator(_loads_json(raw, label))
    except Exception as exc:
        if isinstance(
                exc, LaneNeutralFactorizedSiblingsA1ReleasePackageRejected):
            raise
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " failed exact validation") from exc


def _validate_identity(identity, level, label):
    try:
        RELEASE.validate_mathematical_identity(identity, expected_level=level)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            label + " is not a complete mathematical identity") from exc
    return identity


def _validate_assurance_shape(document):
    exact = _copy_exact(document)
    _schema_validate(exact)
    if (
            type(exact) is not dict or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "assurance_id", "body"} or
            exact["schema"] != ASSURANCE_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            type(exact["body"]) is not dict):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "qualified support envelope changed")
    body = exact["body"]
    fields = {
        "schema", "activation", "authority", "source_qualification",
        "source_member", "source_basis_assurance",
        "retained_primary_receipt", "fresh_verifier_receipt",
        "category_level", "source_lane", "source_member_key",
        "simple_object_rank", "physical_presentation",
        "production_spec_v3", "logical_presentation",
        "membership_claim", "mathematical_category_identity",
        "origin_artifacts",
        *_TRUE_ASSURANCE_FIELDS, *_FALSE_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    physical_schema = (
        "complete-exact-nf-presentation@v1" if level == "F" else
        "complete-exact-nfr-presentation@v1")
    logical_schema = (
        COMMON.F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
        COMMON.R_ARTIFACT.LOGICAL_SCHEMA)
    if (
            set(body) != fields or
            body["schema"] != ASSURANCE_BODY_SCHEMA or
            body["activation"] != "release-package-candidate" or
            body["authority"] != ASSURANCE_AUTHORITY or
            level not in {"F", "R"} or
            body["source_lane"] not in _LANES or
            type(body["source_member_key"]) is not str or
            not body["source_member_key"] or
            type(body["simple_object_rank"]) is not int or
            body["simple_object_rank"] < 1 or
            any(body[field] is not True
                for field in _TRUE_ASSURANCE_FIELDS) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "qualified support crossed its candidate boundary")
    _validate_reference(
        body["source_qualification"], QUALIFICATION.SCHEMA,
        "qualified support source qualification")
    _validate_reference(
        body["source_member"], COMMON.SCHEMA,
        "qualified support source member")
    _validate_reference(
        body["source_basis_assurance"], SHARED_BASIS.ASSURANCE_SCHEMA,
        "qualified support basis assurance")
    for field in (
            "retained_primary_receipt", "fresh_verifier_receipt"):
        _validate_reference(
            body[field], CONTRACT.RECEIPT_SCHEMA,
            "qualified support " + field)
    _validate_reference(
        body["physical_presentation"], physical_schema,
        "qualified support physical presentation")
    _validate_reference(
        body["production_spec_v3"], "spec@v3",
        "qualified support production spec")
    _validate_reference(
        body["logical_presentation"], logical_schema,
        "qualified support logical presentation")
    _validate_reference(
        body["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
        "qualified support membership")
    _validate_identity(
        body["mathematical_category_identity"], level,
        "qualified support identity")
    origins = body["origin_artifacts"]
    if (
            type(origins) is not list or not origins or
            origins != sorted(origins, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in origins}) != len(origins)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "qualified support origins are not canonical")
    for reference in origins:
        _validate_reference(
            reference, PROPOSAL.ORIGIN_SCHEMA,
            "qualified support proposal origin")
    if exact["assurance_id"] != _content_id(
            ASSURANCE_PREFIX, ASSURANCE_TAG, body):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "qualified support address changed")
    return exact


def validate_assurance(document):
    """Validate one membership-scoped package support envelope."""
    _require_callpoints()
    return _validate_assurance_shape(document)


def assurance_reference(document):
    _require_callpoints()
    exact = validate_assurance(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["assurance_id"], ASSURANCE_SCHEMA, raw)


def loads_assurance(raw):
    _require_callpoints()
    return validate_assurance(_loads_json(raw, "qualified support"))


def _class_key(row):
    return (row["level"], row["mathematical_category_identity"]["id"])


def _profile_key(row):
    return (
        row["category_level"], row["categorical_profile"],
        row["mathematical_ruleset"])


def validate_package(document):
    """Validate the standalone package root without dependency bytes."""
    _require_callpoints()
    exact = _copy_exact(document)
    _schema_validate(exact)
    if (
            type(exact) is not dict or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "package_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            type(exact["body"]) is not dict):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "lane-neutral release-package envelope changed")
    body = exact["body"]
    fields = {
        "schema", "activation", "authority", "source_qualification",
        "source_basis", "package_module_source", "package_schema_source",
        "assurances", "category_classes",
        "artifact_index", "artifact_count",
        "source_lanes", "contained_membership_bridge_domain",
        "member_count", "support_count", "assurance_count",
        "category_class_count", "fusion_category_class_count",
        "braided_category_class_count", "origin_occurrence_count",
        *_TRUE_PACKAGE_FIELDS, *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != fields or body["schema"] != BODY_SCHEMA or
            body["activation"] != "release-package-candidate" or
            body["authority"] != AUTHORITY or
            body["member_count"] != 6 or body["support_count"] != 12 or
            body["assurance_count"] != 12 or
            body["category_class_count"] != 9 or
            body["fusion_category_class_count"] != 4 or
            body["braided_category_class_count"] != 5 or
            type(body["origin_occurrence_count"]) is not int or
            body["origin_occurrence_count"] < 12 or
            type(body["artifact_count"]) is not int or
            body["artifact_count"] < 1 or
            body["source_lanes"] != [
                "category_coordinates", "symmetry_coordinates"] or
            any(body[field] is not True for field in _TRUE_PACKAGE_FIELDS) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "lane-neutral release package crossed its finite boundary")
    _validate_reference(
        body["source_qualification"], QUALIFICATION.SCHEMA,
        "package source qualification")
    _validate_reference(
        body["source_basis"], BASIS.ROOT_SCHEMA, "package source basis")
    _validate_reference(
        body["package_module_source"], "python-source@v1",
        "package implementation source")
    _validate_reference(
        body["package_schema_source"], "json-schema-source@v1",
        "package strict schema source")
    assurances = body["assurances"]
    if (
            type(assurances) is not list or len(assurances) != 12 or
            assurances != sorted(
                assurances, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in assurances}) != 12):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package assurance references are not canonical")
    for reference in assurances:
        _validate_reference(
            reference, ASSURANCE_SCHEMA, "package qualified support")
    index = body["artifact_index"]
    if (
            type(index) is not list or len(index) != body["artifact_count"] or
            index != sorted(index, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in index}) != len(index)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package artifact index is not canonical")
    for reference in index:
        _validate_reference(reference, None, "package artifact index")
    categories = body["category_classes"]
    if (
            type(categories) is not list or len(categories) != 9 or
            categories != sorted(categories, key=_class_key) or
            len({_class_key(row) for row in categories}) != 9):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package category classes are not canonical")
    assurance_ids = {row["artifact_id"] for row in assurances}
    category_assurance_ids = []
    origin_count = 0
    for category in categories:
        if set(category) != {
                "level", "mathematical_category_identity",
                "qualified_members", "presentation_count",
                "origin_occurrence_count"}:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package category class changed shape")
        level = category["level"]
        _validate_identity(
            category["mathematical_category_identity"], level,
            "package category-class identity")
        members = category["qualified_members"]
        if (
                type(members) is not list or not members or
                members != sorted(
                    members,
                    key=lambda row: row["membership_claim"]["artifact_id"]) or
                category["presentation_count"] != len(members) or
                type(category["origin_occurrence_count"]) is not int or
                category["origin_occurrence_count"] < len(members)):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package category-class accounting changed")
        for member in members:
            if set(member) != {"membership_claim", "assurance_claim"}:
                raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                    "package qualified member changed shape")
            _validate_reference(
                member["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
                "package class membership")
            _validate_reference(
                member["assurance_claim"], ASSURANCE_SCHEMA,
                "package class assurance")
            category_assurance_ids.append(
                member["assurance_claim"]["artifact_id"])
        origin_count += category["origin_occurrence_count"]
    if (
            set(category_assurance_ids) != assurance_ids or
            len(category_assurance_ids) != 12 or
            origin_count != body["origin_occurrence_count"]):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package class/support accounting changed")
    domain = body["contained_membership_bridge_domain"]
    if (
            type(domain) is not list or not domain or
            domain != sorted(domain, key=_profile_key) or
            len({_profile_key(row) for row in domain}) != len(domain)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package routing domain is not canonical")
    for row in domain:
        if (
                set(row) != {
                    "category_level", "categorical_profile",
                    "mathematical_ruleset"} or
                row["category_level"] not in {"F", "R"} or
                any(type(row[field]) is not str or not row[field]
                    for field in (
                        "categorical_profile", "mathematical_ruleset"))):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package routing domain changed shape")
    if exact["package_id"] != _content_id(
            PACKAGE_PREFIX, PACKAGE_TAG, body):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "lane-neutral release-package address changed")
    return exact


def package_reference(document):
    _require_callpoints()
    exact = validate_package(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["package_id"], SCHEMA, raw)


def loads_package(raw):
    _require_callpoints()
    return validate_package(_loads_json(raw, "lane-neutral release package"))


def _assurance_document(qualification_reference, support, member, artifacts):
    level = support["category_level"]
    body = member["body"]
    physical = body[
        "physical_fusion_presentation" if level == "F" else
        "physical_braided_presentation"]
    logical = body["logical_f" if level == "F" else "logical_r"]
    membership = body[
        "fusion_membership" if level == "F" else "braided_membership"]
    identity = body[
        "fusion_mathematical_category_identity" if level == "F" else
        "braided_mathematical_category_identity"]
    assurance_body = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-package-candidate",
        "authority": ASSURANCE_AUTHORITY,
        "source_qualification": _copy_exact(qualification_reference),
        "source_member": _copy_exact(support["source_member"]),
        "source_basis_assurance": _copy_exact(
            support["basis_assurance"]),
        "retained_primary_receipt": _copy_exact(
            support["retained_primary_receipt"]),
        "fresh_verifier_receipt": _copy_exact(support["fresh_receipt"]),
        "category_level": level,
        "source_lane": body["source_lane"],
        "source_member_key": body["source_member_key"],
        "simple_object_rank": body["simple_object_rank"],
        "physical_presentation": _copy_exact(physical),
        "production_spec_v3": _copy_exact(support["production_spec"]),
        "logical_presentation": _copy_exact(logical),
        "membership_claim": _copy_exact(membership),
        "mathematical_category_identity": _copy_exact(identity),
        "origin_artifacts": _copy_exact(body["origin_support"]),
        **{field: True for field in _TRUE_ASSURANCE_FIELDS},
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_assurance({
        "schema": ASSURANCE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assurance_id": _content_id(
            ASSURANCE_PREFIX, ASSURANCE_TAG, assurance_body),
        "body": assurance_body,
    })


def _projection(qualification, artifacts):
    QUALIFICATION.validate_release_qualification_with_artifacts(
        qualification, artifacts)
    qualification_reference = QUALIFICATION.release_qualification_reference(
        qualification)
    basis = _load_document(
        artifacts, qualification["body"]["source_basis"],
        BASIS.validate_factorized_siblings_a1_release_basis_root,
        "package source basis")
    members = {}
    for reference in basis["body"]["source_members"]:
        member = _load_document(
            artifacts, reference, COMMON.validate_member,
            "package source member")
        COMMON.validate_member_with_artifacts(member, artifacts)
        members[reference["artifact_id"]] = member
    assurances = []
    for support in qualification["body"]["supports"]:
        member = members.get(support["source_member"]["artifact_id"])
        if member is None:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "qualification support names an absent member")
        assurances.append(_assurance_document(
            qualification_reference, support, member, artifacts))
    assurances.sort(key=lambda row: row["assurance_id"])
    if len(assurances) != 12 or len({
            row["assurance_id"] for row in assurances}) != 12:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "qualification changed its twelve support occurrences")
    grouped = {}
    domain = {}
    source_lanes = set()
    for assurance in assurances:
        body = assurance["body"]
        identity = body["mathematical_category_identity"]
        key = (body["category_level"], identity["id"])
        category = grouped.setdefault(key, {
            "level": body["category_level"],
            "mathematical_category_identity": _copy_exact(identity),
            "qualified_members": [],
            "presentation_count": 0,
            "origin_occurrence_count": 0,
        })
        if category["mathematical_category_identity"] != identity:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "equal category identity addresses have unequal payloads")
        category["qualified_members"].append({
            "membership_claim": _copy_exact(body["membership_claim"]),
            "assurance_claim": assurance_reference(assurance),
        })
        category["presentation_count"] += 1
        category["origin_occurrence_count"] += len(body["origin_artifacts"])
        payload = identity["payload"]
        route = {
            "category_level": body["category_level"],
            "categorical_profile": payload["categorical_profile"],
            "mathematical_ruleset": payload["mathematical_ruleset"],
        }
        domain[_profile_key(route)] = route
        source_lanes.add(body["source_lane"])
    categories = list(grouped.values())
    for category in categories:
        category["qualified_members"].sort(
            key=lambda row: row["membership_claim"]["artifact_id"])
    categories.sort(key=_class_key)
    return (
        basis, tuple(assurances), categories,
        [domain[key] for key in sorted(domain)], sorted(source_lanes))


def validate_package_with_artifacts(document, artifacts):
    """Replay every support join against the complete qualification graph."""
    _require_callpoints()
    exact = validate_package(document)
    if type(artifacts) is not dict or any(
            type(key) is not str or type(raw) is not bytes
            for key, raw in artifacts.items()):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package artifacts are not an exact byte map")
    qualification = _load_document(
        artifacts, exact["body"]["source_qualification"],
        QUALIFICATION.validate_release_qualification,
        "package source qualification")
    current_sources = _current_source_assignments()
    expected_source_references = {
        reference["artifact_schema"]: reference
        for reference, _raw in current_sources}
    if (
            exact["body"]["package_module_source"] !=
                expected_source_references["python-source@v1"] or
            exact["body"]["package_schema_source"] !=
                expected_source_references["json-schema-source@v1"]):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package implementation source closure changed")
    for reference, raw in current_sources:
        try:
            stored = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package implementation source is absent") from exc
        if stored != raw:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package implementation source bytes changed")
    for reference in exact["body"]["artifact_index"]:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package artifact index is incomplete") from exc
        _reference_matches_raw(reference, raw, "package indexed artifact")
    basis, assurances, categories, domain, lanes = _projection(
        qualification, artifacts)
    expected_assurance_refs = sorted(
        (assurance_reference(row) for row in assurances),
        key=lambda row: row["artifact_id"])
    for assurance in assurances:
        reference = assurance_reference(assurance)
        stored = _load_document(
            artifacts, reference, validate_assurance,
            "package support assurance")
        if stored != assurance:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package support assurance differs from exact projection")
    body = exact["body"]
    if (
            body["source_basis"] !=
                qualification["body"]["source_basis"] or
            body["source_basis"] !=
                BASIS.factorized_siblings_a1_release_basis_root_reference(
                    basis) or
            body["assurances"] != expected_assurance_refs or
            body["category_classes"] != categories or
            body["contained_membership_bridge_domain"] != domain or
            body["source_lanes"] != lanes or
            body["origin_occurrence_count"] != sum(
                len(row["body"]["origin_artifacts"])
                for row in assurances)):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package root differs from its exact qualification projection")
    return exact


def assurance_occurrences(document):
    _require_callpoints()
    body = validate_assurance(document)["body"]
    rows = [
        CLOSURE.DependencyOccurrence(
            "source_qualification", "qualification",
            body["source_qualification"]),
        CLOSURE.DependencyOccurrence(
            "source_member", "member", body["source_member"]),
        CLOSURE.DependencyOccurrence(
            "basis_assurance", "basis", body["source_basis_assurance"]),
        CLOSURE.DependencyOccurrence(
            "retained_receipt", "retained",
            body["retained_primary_receipt"]),
        CLOSURE.DependencyOccurrence(
            "fresh_receipt", "fresh", body["fresh_verifier_receipt"]),
        CLOSURE.DependencyOccurrence(
            "physical_presentation", "physical",
            body["physical_presentation"]),
        CLOSURE.DependencyOccurrence(
            "production_spec", "production", body["production_spec_v3"]),
        CLOSURE.DependencyOccurrence(
            "logical_presentation", "logical",
            body["logical_presentation"]),
        CLOSURE.DependencyOccurrence(
            "membership_claim", "membership", body["membership_claim"]),
    ]
    rows.extend(CLOSURE.DependencyOccurrence(
        "proposal_origin", "%08d" % index, reference)
        for index, reference in enumerate(body["origin_artifacts"], 1))
    return tuple(rows)


def package_occurrences(document):
    _require_callpoints()
    body = validate_package(document)["body"]
    rows = [
        CLOSURE.DependencyOccurrence(
            "source_qualification", "qualification",
            body["source_qualification"]),
        CLOSURE.DependencyOccurrence(
            "source_basis", "basis", body["source_basis"]),
        CLOSURE.DependencyOccurrence(
            "package_module_source", "module",
            body["package_module_source"]),
        CLOSURE.DependencyOccurrence(
            "package_schema_source", "schema",
            body["package_schema_source"]),
    ]
    rows.extend(CLOSURE.DependencyOccurrence(
        "qualified_support", "%08d" % index, reference)
        for index, reference in enumerate(body["assurances"], 1))
    return tuple(rows)


def compile_release_package_profile_registry_candidate():
    _require_callpoints()
    base = (
        QUALIFICATION.
        compile_release_qualification_profile_registry_candidate())
    profiles = dict(base._profiles)
    profiles[ASSURANCE_SCHEMA] = CLOSURE.ArtifactProfile(
        artifact_schema=ASSURANCE_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "lane-neutral-qualified-release-support-content-address@v1"),
        dependency_extraction_profile=(
            "lane-neutral-qualified-release-support-occurrences@v1"),
        dependency_rules=(
            ("basis_assurance", (SHARED_BASIS.ASSURANCE_SCHEMA,)),
            ("fresh_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ("logical_presentation", (
                COMMON.F_ARTIFACT.LOGICAL_SCHEMA,
                COMMON.R_ARTIFACT.LOGICAL_SCHEMA)),
            ("membership_claim", (RELEASE.MEMBERSHIP_SCHEMA,)),
            ("physical_presentation", (
                "complete-exact-nf-presentation@v1",
                "complete-exact-nfr-presentation@v1")),
            ("production_spec", ("spec@v3",)),
            ("proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),
            ("retained_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ("source_member", (COMMON.SCHEMA,)),
            ("source_qualification", (QUALIFICATION.SCHEMA,)),
        ),
        validator=loads_assurance,
        dependency_extractor=assurance_occurrences)
    profiles[SCHEMA] = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "lane-neutral-six-member-release-package-content-address@v1"),
        dependency_extraction_profile=(
            "lane-neutral-six-member-release-package-occurrences@v1"),
        dependency_rules=(
            ("package_module_source", ("python-source@v1",)),
            ("package_schema_source", ("json-schema-source@v1",)),
            ("qualified_support", (ASSURANCE_SCHEMA,)),
            ("source_basis", (BASIS.ROOT_SCHEMA,)),
            ("source_qualification", (QUALIFICATION.SCHEMA,)),
        ),
        validator=loads_package,
        dependency_extractor=package_occurrences)
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(profiles[key] for key in sorted(profiles)))
    if len(registry._profiles) != PROFILE_COUNT:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package profile count changed")
    if (
            PROFILE_REGISTRY_ID is not None and
            registry.document["registry_id"] != PROFILE_REGISTRY_ID):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package profile registry changed")
    return registry


def _qualification_assignments(resolved):
    if type(resolved) is not CLOSURE.ResolvedArtifactClosure:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release package requires an exact resolved qualification")
    base = (
        QUALIFICATION.
        compile_release_qualification_profile_registry_candidate())
    assignments = tuple(
        (resolved.artifact_reference(artifact_id),
         resolved.artifact_bytes(artifact_id))
        for artifact_id in resolved.artifact_ids)
    try:
        reopened = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), assignments, base)
    except Exception as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "source qualification closure failed fresh resolution") from exc
    if len(reopened.root_ids) != 1:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "source qualification closure changed its root count")
    root_raw = reopened.artifact_bytes(reopened.root_ids[0])
    qualification = QUALIFICATION.loads_release_qualification(root_raw)
    artifacts = {
        artifact_id: reopened.artifact_bytes(artifact_id)
        for artifact_id in reopened.artifact_ids}
    QUALIFICATION.validate_release_qualification_with_artifacts(
        qualification, artifacts)
    portable = tuple(
        (reopened.artifact_reference(artifact_id),
         reopened.artifact_bytes(artifact_id))
        for artifact_id in reopened.artifact_ids
        if reopened.artifact_reference(artifact_id)["artifact_schema"] !=
            CLOSURE.PROFILE_REGISTRY_SCHEMA)
    return qualification, artifacts, portable


def _compile_package_documents(qualification, artifacts, assignments):
    """Compile the deterministic package projection before closure replay."""
    if type(artifacts) is not dict or any(
            type(key) is not str or type(raw) is not bytes
            for key, raw in artifacts.items()):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package compilation requires an exact artifact byte map")
    if type(assignments) is not tuple or any(
            type(row) is not tuple or len(row) != 2 or
            type(row[0]) is not dict or type(row[1]) is not bytes
            for row in assignments):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package compilation requires exact source assignments")
    artifacts = dict(artifacts)
    basis, assurances, categories, domain, lanes = _projection(
        qualification, artifacts)
    qualification_reference = QUALIFICATION.release_qualification_reference(
        qualification)
    generated = list(assignments)
    for assurance in assurances:
        reference = assurance_reference(assurance)
        raw = CI.canonical_bytes(assurance)
        artifacts[reference["artifact_id"]] = raw
        generated.append((reference, raw))
    source_assignments = _current_source_assignments()
    for reference, raw in source_assignments:
        artifacts[reference["artifact_id"]] = raw
        generated.append((reference, raw))
    source_references = {
        reference["artifact_schema"]: reference
        for reference, _raw in source_assignments}
    indexed = {}
    for reference, raw in generated:
        _reference_matches_raw(reference, raw, "package generated assignment")
        prior = indexed.get(reference["artifact_id"])
        if prior is not None and prior != (reference, raw):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "package generated assignments collided")
        indexed[reference["artifact_id"]] = (_copy_exact(reference), raw)
    artifact_index = [indexed[key][0] for key in sorted(indexed)]
    package_body = {
        "schema": BODY_SCHEMA,
        "activation": "release-package-candidate",
        "authority": AUTHORITY,
        "source_qualification": qualification_reference,
        "source_basis": _copy_exact(qualification["body"]["source_basis"]),
        "package_module_source": _copy_exact(
            source_references["python-source@v1"]),
        "package_schema_source": _copy_exact(
            source_references["json-schema-source@v1"]),
        "assurances": sorted(
            (assurance_reference(row) for row in assurances),
            key=lambda row: row["artifact_id"]),
        "category_classes": categories,
        "artifact_index": artifact_index,
        "artifact_count": len(artifact_index),
        "source_lanes": lanes,
        "contained_membership_bridge_domain": domain,
        "member_count": 6,
        "support_count": 12,
        "assurance_count": 12,
        "category_class_count": len(categories),
        "fusion_category_class_count": sum(
            row["level"] == "F" for row in categories),
        "braided_category_class_count": sum(
            row["level"] == "R" for row in categories),
        "origin_occurrence_count": sum(
            len(row["body"]["origin_artifacts"])
            for row in assurances),
        **{field: True for field in _TRUE_PACKAGE_FIELDS},
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    package = validate_package({
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "package_id": _content_id(PACKAGE_PREFIX, PACKAGE_TAG, package_body),
        "body": package_body,
    })
    package_raw = CI.canonical_bytes(package)
    package_ref = package_reference(package)
    artifacts[package_ref["artifact_id"]] = package_raw
    generated.append((package_ref, package_raw))
    return package, tuple(generated), artifacts


def build_release_package_candidate(qualification_closure):
    """Build and resolve one package without invoking Julia or a writer."""
    _require_callpoints()
    qualification, artifacts, assignments = _qualification_assignments(
        qualification_closure)
    package, generated, _compiled_artifacts = _compile_package_documents(
        qualification, artifacts, assignments)
    package_ref = package_reference(package)
    registry = compile_release_package_profile_registry_candidate()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            (package_ref,), generated, registry)
        final_artifacts = {
            artifact_id: resolved.artifact_bytes(artifact_id)
            for artifact_id in resolved.artifact_ids}
        validate_package_with_artifacts(package, final_artifacts)
    except Exception as exc:
        if isinstance(
                exc, LaneNeutralFactorizedSiblingsA1ReleasePackageRejected):
            raise
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release package failed closed-artifact resolution") from exc
    if (
            resolved.root_ids != (package["package_id"],) or
            resolved.scientific_authority is not False):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release package closure crossed its candidate boundary")
    return resolved


def validate_resolved_release_package(resolved):
    """Freshly reopen one package closure without rerunning Julia."""
    _require_callpoints()
    if type(resolved) is not CLOSURE.ResolvedArtifactClosure:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "package validation requires an exact resolved closure")
    registry = compile_release_package_profile_registry_candidate()
    assignments = tuple(
        (resolved.artifact_reference(artifact_id),
         resolved.artifact_bytes(artifact_id))
        for artifact_id in resolved.artifact_ids)
    try:
        reopened = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), assignments, registry)
        if len(reopened.root_ids) != 1:
            raise ValueError("package root count changed")
        root = loads_package(reopened.artifact_bytes(reopened.root_ids[0]))
        artifacts = {
            artifact_id: reopened.artifact_bytes(artifact_id)
            for artifact_id in reopened.artifact_ids}
        validate_package_with_artifacts(root, artifacts)
    except Exception as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release package failed fresh durable-style reopen") from exc
    if (
            reopened.manifest_id != resolved.manifest_id or
            reopened.root_ids != resolved.root_ids or
            reopened.artifact_ids != resolved.artifact_ids):
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release package changed during fresh reopen")
    return root


class ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage:
    """Immutable process-local package view over its indexed exact objects."""

    __slots__ = ("_document_raw", "_artifact_bytes", "_sealed")

    def __init__(self, document, artifacts):
        exact = validate_package_with_artifacts(document, artifacts)
        expected = {
            reference["artifact_id"]
            for reference in exact["body"]["artifact_index"]}
        if set(artifacts) != expected:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "resolved package artifact map differs from its exact index")
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("resolved lane-neutral packages are immutable")

    def __reduce__(self):
        raise TypeError("resolved lane-neutral packages are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved lane-neutral packages are process-local")

    @property
    def document(self):
        return loads_package(self._document_raw)

    @property
    def qualification(self):
        reference = self.document["body"]["source_qualification"]
        return QUALIFICATION.loads_release_qualification(
            self._artifact_bytes[reference["artifact_id"]])

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "artifact is outside this lane-neutral release package") \
                from exc


def open_resolved_release_package(package_closure):
    """Validate one closed package and expose only its indexed objects."""
    _require_callpoints()
    document = validate_resolved_release_package(package_closure)
    artifacts = {
        reference["artifact_id"]:
            package_closure.artifact_bytes(reference["artifact_id"])
        for reference in document["body"]["artifact_index"]}
    return ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage(
        document, artifacts)


def _seal_callpoints():
    source_path = os.path.abspath(__file__)
    try:
        with builtins.open(source_path, "rb") as handle:
            source_raw = handle.read()
        with builtins.open(SCHEMA_PATH, "rb") as handle:
            schema_raw = handle.read()
    except OSError as exc:
        raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
            "release-package source seal is unavailable") from exc

    locals_at_import = {
        name: value for name, value in globals().items()
        if callable(value) and getattr(value, "__module__", None) == __name__
        and name not in {"_seal_callpoints", "_require_callpoints"}}

    def callable_contract(value):
        wrapped = getattr(value, "__wrapped__", None)
        return (
            getattr(value, "__code__", None),
            getattr(value, "__defaults__", None),
            None if getattr(value, "__kwdefaults__", None) is None else
            dict(value.__kwdefaults__),
            None if wrapped is None else (
                getattr(wrapped, "__code__", None),
                getattr(wrapped, "__defaults__", None),
                None if getattr(wrapped, "__kwdefaults__", None) is None else
                dict(wrapped.__kwdefaults__)),
        )

    local_contracts = {
        name: callable_contract(value)
        for name, value in locals_at_import.items()}
    owners = {
        "builtins": builtins,
        "hashlib": hashlib,
        "os": os,
        "jsonschema": jsonschema,
        "CI": CI,
        "CLOSURE": CLOSURE,
        "RELEASE": RELEASE,
        "CONTRACT": CONTRACT,
        "BASIS": BASIS,
        "QUALIFICATION": QUALIFICATION,
        "SHARED_BASIS": SHARED_BASIS,
        "COMMON": COMMON,
        "PROPOSAL": PROPOSAL,
    }
    externals = (
        (builtins, "open", builtins.open),
        (hashlib, "sha256", hashlib.sha256),
        (os, "path", os.path),
        (os.path, "abspath", os.path.abspath),
        (CI, "canonical_bytes", CI.canonical_bytes),
        (CI, "loads_exact_json", CI.loads_exact_json),
        (CONTRACT, "_validate_artifact_reference",
         CONTRACT._validate_artifact_reference),
        (CONTRACT, "artifact_reference", CONTRACT.artifact_reference),
        (CLOSURE, "ArtifactProfile", CLOSURE.ArtifactProfile),
        (CLOSURE, "DependencyOccurrence", CLOSURE.DependencyOccurrence),
        (CLOSURE, "ResolvedArtifactClosure",
         CLOSURE.ResolvedArtifactClosure),
        (CLOSURE, "build_and_resolve_closure",
         CLOSURE.build_and_resolve_closure),
        (CLOSURE, "compile_candidate_profile_registry",
         CLOSURE.compile_candidate_profile_registry),
        (CLOSURE, "resolve_closure", CLOSURE.resolve_closure),
        (RELEASE, "validate_mathematical_identity",
         RELEASE.validate_mathematical_identity),
        (BASIS, "factorized_siblings_a1_release_basis_root_reference",
         BASIS.factorized_siblings_a1_release_basis_root_reference),
        (BASIS, "validate_factorized_siblings_a1_release_basis_root",
         BASIS.validate_factorized_siblings_a1_release_basis_root),
        (QUALIFICATION,
         "compile_release_qualification_profile_registry_candidate",
         QUALIFICATION.
         compile_release_qualification_profile_registry_candidate),
        (QUALIFICATION, "loads_release_qualification",
         QUALIFICATION.loads_release_qualification),
        (QUALIFICATION, "release_qualification_reference",
         QUALIFICATION.release_qualification_reference),
        (QUALIFICATION, "validate_release_qualification",
         QUALIFICATION.validate_release_qualification),
        (QUALIFICATION, "validate_release_qualification_with_artifacts",
         QUALIFICATION.validate_release_qualification_with_artifacts),
        (COMMON, "validate_member", COMMON.validate_member),
        (COMMON, "validate_member_with_artifacts",
         COMMON.validate_member_with_artifacts),
        (COMMON, "F_ARTIFACT", COMMON.F_ARTIFACT),
        (COMMON, "R_ARTIFACT", COMMON.R_ARTIFACT),
        (jsonschema, "Draft202012Validator",
         jsonschema.Draft202012Validator),
        (jsonschema, "SchemaError", jsonschema.SchemaError),
        (jsonschema, "ValidationError", jsonschema.ValidationError),
    )
    external_contracts = tuple(
        callable_contract(value) for _owner, _name, value in externals)
    constants = (
        SCHEMA, ASSURANCE_SCHEMA, BODY_SCHEMA, ASSURANCE_BODY_SCHEMA,
        PACKAGE_PREFIX, ASSURANCE_PREFIX, PACKAGE_TAG, ASSURANCE_TAG,
        AUTHORITY, ASSURANCE_AUTHORITY, PROFILE_COUNT, PROFILE_REGISTRY_ID,
        SCHEMA_PATH, MODULE_SOURCE_NAME, SCHEMA_SOURCE_NAME,
        _HEX64, _LANES, _TRUE_ASSURANCE_FIELDS, _TRUE_PACKAGE_FIELDS,
        _FALSE_AUTHORITY_FIELDS, CONTRACT.CANONICALIZER,
        CONTRACT.DIGEST_ALGORITHM, CONTRACT.RECEIPT_SCHEMA,
        CLOSURE.PROFILE_REGISTRY_SCHEMA, RELEASE.MEMBERSHIP_SCHEMA,
        BASIS.ROOT_SCHEMA, SHARED_BASIS.ASSURANCE_SCHEMA,
        COMMON.SCHEMA, COMMON.F_ARTIFACT.LOGICAL_SCHEMA,
        COMMON.R_ARTIFACT.LOGICAL_SCHEMA, PROPOSAL.ORIGIN_SCHEMA,
    )
    schema_validator = _SCHEMA_VALIDATOR
    schema_validator_raw = CI.canonical_bytes(schema_validator.schema)

    def require():
        if any(globals().get(name) is not value
               for name, value in owners.items()):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package dependency owners changed")
        if any(globals().get(name) is not value
               for name, value in locals_at_import.items()):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package local callpoints changed")
        if any(callable_contract(value) != local_contracts[name]
               for name, value in locals_at_import.items()):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package local function contracts changed")
        if any(getattr(owner, name, None) is not value
               for owner, name, value in externals):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package dependency callpoints changed")
        if tuple(callable_contract(getattr(owner, name, None))
                 for owner, name, _value in externals) != external_contracts:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package dependency contracts changed")
        if (
                globals().get("_SCHEMA_VALIDATOR") is not schema_validator or
                CI.canonical_bytes(_SCHEMA_VALIDATOR.schema) !=
                schema_validator_raw):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package schema validator changed")
        if (
                (SCHEMA, ASSURANCE_SCHEMA, BODY_SCHEMA,
                 ASSURANCE_BODY_SCHEMA, PACKAGE_PREFIX, ASSURANCE_PREFIX,
                 PACKAGE_TAG, ASSURANCE_TAG, AUTHORITY,
                 ASSURANCE_AUTHORITY, PROFILE_COUNT, PROFILE_REGISTRY_ID,
                 SCHEMA_PATH, MODULE_SOURCE_NAME, SCHEMA_SOURCE_NAME,
                 _HEX64, _LANES, _TRUE_ASSURANCE_FIELDS,
                 _TRUE_PACKAGE_FIELDS,
                 _FALSE_AUTHORITY_FIELDS, CONTRACT.CANONICALIZER,
                 CONTRACT.DIGEST_ALGORITHM, CONTRACT.RECEIPT_SCHEMA,
                 CLOSURE.PROFILE_REGISTRY_SCHEMA,
                 RELEASE.MEMBERSHIP_SCHEMA, BASIS.ROOT_SCHEMA,
                 SHARED_BASIS.ASSURANCE_SCHEMA, COMMON.SCHEMA,
                 COMMON.F_ARTIFACT.LOGICAL_SCHEMA,
                 COMMON.R_ARTIFACT.LOGICAL_SCHEMA,
                 PROPOSAL.ORIGIN_SCHEMA) != constants):
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package protocol constants changed")
        try:
            with builtins.open(source_path, "rb") as handle:
                current_source = handle.read()
            with builtins.open(SCHEMA_PATH, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package sealed source is unavailable") from exc
        if current_source != source_raw or current_schema != schema_raw:
            raise LaneNeutralFactorizedSiblingsA1ReleasePackageRejected(
                "release-package source changed after import")

    return require


_require_callpoints = _seal_callpoints()
del _seal_callpoints
