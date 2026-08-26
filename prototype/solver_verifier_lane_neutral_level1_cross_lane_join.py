#!/usr/bin/env python3
"""Exact level-one join of category- and symmetry-coordinate members.

Both inputs must already satisfy the common lane-neutral verified-category
contract with all of their exact supporting bytes.  This module compares only
the two existing ADR-0042 braided memberships, retains both distinct
presentation memberships and both origin sets, and records the existing
complete-identity pair disposition.  It performs no category algebra,
equivalence search, admission, release, reference lookup, or product write.
"""

import builtins
import hashlib
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL


SCHEMA = "scientific-lane-neutral-level1-cross-lane-join@v1-candidate"
AUTHORITY = (
    "exact_level_one_category_symmetry_identity_join_retaining_both_"
    "memberships_and_origins_no_admission_no_release_no_writer")
JOIN_PREFIX = "lane-neutral-level1-cross-lane-join-sha256-"
JOIN_TAG = "autotqft-lane-neutral-level1-cross-lane-join@v1"

SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scientific_lane_neutral_level1_cross_lane_join_v1_candidate."
    "schema.json")

_TRUE_FIELDS = (
    "exact_category_member_validated",
    "exact_symmetry_member_validated",
    "same_complete_braided_mathematical_identity",
    "distinct_presentation_memberships_retained",
    "category_origins_retained",
    "symmetry_origins_retained",
    "origin_sets_kept_outside_mathematical_identity",
    "category_algebra_not_recomputed",
)
_FALSE_FIELDS = (
    "standalone_durable_authority",
    "scientific_authority",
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
    "external_union_authority",
    "genesis_authority",
)


class LaneNeutralLevelOneJoinRejected(ValueError):
    """The two exact member graphs do not support the claimed join."""


def _build_public_api():
    rejected = LaneNeutralLevelOneJoinRejected
    schema_name = SCHEMA
    authority = AUTHORITY
    join_prefix = JOIN_PREFIX
    join_tag = JOIN_TAG
    schema_path = SCHEMA_PATH
    source_path = __file__
    true_fields = _TRUE_FIELDS
    false_fields = _FALSE_FIELDS
    canonicalizer = CONTRACT.CANONICALIZER
    digest_algorithm = CONTRACT.DIGEST_ALGORITHM

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    loads_membership = RELEASE.loads_membership
    membership_reference = RELEASE.membership_reference
    validate_math = RELEASE.validate_mathematical_identity
    compare_memberships = RELEASE.compare_memberships
    validate_pair = RELEASE.validate_pair_disposition
    validate_pair_with_dependencies = RELEASE.validate_pair_with_dependencies
    pair_reference = RELEASE.pair_disposition_reference
    loads_pair = RELEASE.loads_pair_disposition
    dependency_occurrence_type = CLOSURE.DependencyOccurrence
    artifact_profile_type = CLOSURE.ArtifactProfile
    proposal_origin_schema = PROPOSAL.ORIGIN_SCHEMA
    sha256 = hashlib.sha256
    open_file = builtins.open
    json_validator_type = jsonschema.Draft202012Validator
    json_validation_error = jsonschema.ValidationError
    json_schema_error = jsonschema.SchemaError

    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()

    try:
        with open_file(schema_path, "rb") as handle:
            schema_raw = handle.read()
        schema_document = loads_exact_json(schema_raw.decode("utf-8"))
        json_validator_type.check_schema(schema_document)
        schema_validator = json_validator_type(schema_document)
    except (OSError, UnicodeError, TypeError, ValueError,
            json_schema_error) as exc:
        raise RuntimeError("level-one cross-lane join schema unavailable") \
            from exc

    guarded_callpoints = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (RELEASE, "loads_membership", loads_membership),
        (RELEASE, "membership_reference", membership_reference),
        (RELEASE, "validate_mathematical_identity", validate_math),
        (RELEASE, "compare_memberships", compare_memberships),
        (RELEASE, "validate_pair_disposition", validate_pair),
        (RELEASE, "validate_pair_with_dependencies",
         validate_pair_with_dependencies),
        (RELEASE, "pair_disposition_reference", pair_reference),
        (RELEASE, "loads_pair_disposition", loads_pair),
        (CLOSURE, "DependencyOccurrence", dependency_occurrence_type),
        (CLOSURE, "ArtifactProfile", artifact_profile_type),
        (PROPOSAL, "ORIGIN_SCHEMA", proposal_origin_schema),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
        (jsonschema, "Draft202012Validator", json_validator_type),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded_callpoints):
            raise rejected("level-one cross-lane join callpoints changed")
        try:
            with open_file(source_path, "rb") as handle:
                current_source = handle.read()
            with open_file(schema_path, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise rejected("level-one cross-lane join source unavailable") \
                from exc
        if (current_source != source_raw or
                sha256(current_source).hexdigest() != source_digest or
                current_schema != schema_raw):
            raise rejected(
                "level-one cross-lane join source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("level-one cross-lane value is not exact JSON") \
                from exc

    def join_id(body):
        return join_prefix + sha256(canonical_bytes([
            join_tag, body])).hexdigest()

    def reference_matches(reference, raw, label):
        try:
            validate_artifact_reference(reference)
            expected = artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " is not an exact artifact") from exc
        if expected != reference:
            raise rejected(label + " differs from its exact bytes")
        return raw

    def load_document(artifacts, reference, loader, label):
        try:
            raw = artifacts[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise rejected(label + " exact bytes are absent") from exc
        if type(raw) is not bytes:
            raise rejected(label + " is not exact bytes")
        reference_matches(reference, raw, label)
        try:
            document = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(document) != raw:
                raise rejected(label + " is not canonical exact JSON")
            return loader(raw)
        except (UnicodeError, TypeError, ValueError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " document is invalid") from exc

    def validate_join(document):
        require_callpoints()
        exact = copy_exact(document)
        try:
            schema_validator.validate(exact)
        except json_validation_error as exc:
            raise rejected("level-one cross-lane join schema rejected") \
                from exc
        body = exact["body"]
        if (
                exact["schema"] != schema_name or
                exact["canonicalizer"] != canonicalizer or
                exact["digest_algorithm"] != digest_algorithm or
                exact["join_id"] != join_id(body) or
                body["activation"] != "scientific-milestone-candidate" or
                body["authority"] != authority or
                body["category_source_lane"] != "category_coordinates" or
                body["symmetry_source_lane"] != "symmetry_coordinates" or
                body["simple_object_rank"] != 2 or
                body["category_member"] == body["symmetry_member"] or
                body["category_braided_membership"] ==
                    body["symmetry_braided_membership"] or
                {row["artifact_id"]
                 for row in body["category_origin_support"]} &
                    {row["artifact_id"]
                     for row in body["symmetry_origin_support"]} or
                any(body[field] is not True for field in true_fields) or
                any(body[field] is not False for field in false_fields)):
            raise rejected(
                "level-one cross-lane join crossed its candidate boundary")
        for field, expected_schema in (
                ("category_member", COMMON.SCHEMA),
                ("symmetry_member", COMMON.SCHEMA),
                ("category_braided_membership", RELEASE.MEMBERSHIP_SCHEMA),
                ("symmetry_braided_membership", RELEASE.MEMBERSHIP_SCHEMA),
                ("pair_disposition", RELEASE.PAIR_SCHEMA)):
            reference = body[field]
            try:
                validate_artifact_reference(reference)
            except (KeyError, TypeError, ValueError) as exc:
                raise rejected(field + " is not an exact reference") from exc
            if reference["artifact_schema"] != expected_schema:
                raise rejected(field + " has the wrong artifact schema")
        for lane in ("category", "symmetry"):
            origins = body[lane + "_origin_support"]
            if (not origins or origins != sorted(
                    origins, key=lambda row: row["artifact_id"]) or
                    len({row["artifact_id"] for row in origins}) !=
                        len(origins)):
                raise rejected(lane + " origins are not exact and canonical")
            for reference in origins:
                try:
                    validate_artifact_reference(reference)
                except (KeyError, TypeError, ValueError) as exc:
                    raise rejected(lane + " origin is invalid") from exc
        validate_math(
            body["braided_mathematical_category_identity"],
            expected_level="R")
        return exact

    def validate_join_with_artifacts(document, artifacts):
        exact = validate_join(document)
        if type(artifacts) is not dict:
            raise rejected("level-one join requires exact artifact bytes")
        body = exact["body"]
        category_member = load_document(
            artifacts, body["category_member"],
            lambda raw: validate_member(loads_exact_json(raw.decode("utf-8"))),
            "category member")
        symmetry_member = load_document(
            artifacts, body["symmetry_member"],
            lambda raw: validate_member(loads_exact_json(raw.decode("utf-8"))),
            "symmetry member")
        validate_member_with_artifacts(category_member, artifacts)
        validate_member_with_artifacts(symmetry_member, artifacts)
        category_body = category_member["body"]
        symmetry_body = symmetry_member["body"]
        if (
                category_body["source_lane"] != "category_coordinates" or
                symmetry_body["source_lane"] != "symmetry_coordinates" or
                category_body["simple_object_rank"] != 2 or
                symmetry_body["simple_object_rank"] != 2 or
                body["category_source_member_key"] !=
                    category_body["source_member_key"] or
                body["symmetry_source_member_key"] !=
                    symmetry_body["source_member_key"] or
                body["category_braided_membership"] !=
                    category_body["braided_membership"] or
                body["symmetry_braided_membership"] !=
                    symmetry_body["braided_membership"] or
                body["category_origin_support"] !=
                    category_body["origin_support"] or
                body["symmetry_origin_support"] !=
                    symmetry_body["origin_support"]):
            raise rejected("level-one join changed either source member")
        category_membership = load_document(
            artifacts, body["category_braided_membership"], loads_membership,
            "category braided membership")
        symmetry_membership = load_document(
            artifacts, body["symmetry_braided_membership"], loads_membership,
            "symmetry braided membership")
        pair = load_document(
            artifacts, body["pair_disposition"], loads_pair,
            "cross-lane pair disposition")
        validate_pair_with_dependencies(
            pair, category_membership, symmetry_membership)
        pair_body = pair["canonical_identity"]["payload"]
        if pair_body["disposition"] != "EQUIVALENT":
            raise rejected("level-one cross-lane pair is not equivalent")
        category_math = category_body[
            "braided_mathematical_category_identity"]
        symmetry_math = symmetry_body[
            "braided_mathematical_category_identity"]
        if (
                category_math != symmetry_math or
                body["braided_mathematical_category_identity"] !=
                    category_math):
            raise rejected("level-one cross-lane mathematical identity differs")
        return exact

    def join_reference(document):
        exact = validate_join(document)
        raw = canonical_bytes(exact)
        return artifact_reference(
            exact["join_id"], schema_name, raw,
            media_type="application/json")

    def dependency_occurrence(role, occurrence, reference, schema):
        try:
            validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(
                "level-one join dependency is not an exact reference") \
                from exc
        if reference["artifact_schema"] != schema:
            raise rejected(
                "level-one join dependency crossed its registered profile")
        return dependency_occurrence_type(
            role=role, occurrence=occurrence,
            reference=copy_exact(reference))

    def join_dependency_occurrences(document):
        """Enumerate every direct exact reference occurrence in one join."""
        exact = validate_join(document)
        body = exact["body"]
        rows = [
            dependency_occurrence(
                "source_member", "category-member",
                body["category_member"], COMMON.SCHEMA),
            dependency_occurrence(
                "source_member", "symmetry-member",
                body["symmetry_member"], COMMON.SCHEMA),
            dependency_occurrence(
                "source_membership", "category-braided-membership",
                body["category_braided_membership"],
                RELEASE.MEMBERSHIP_SCHEMA),
            dependency_occurrence(
                "source_membership", "symmetry-braided-membership",
                body["symmetry_braided_membership"],
                RELEASE.MEMBERSHIP_SCHEMA),
            dependency_occurrence(
                "pair_disposition", "pair-disposition",
                body["pair_disposition"], RELEASE.PAIR_SCHEMA),
        ]
        for lane in ("category", "symmetry"):
            for index, reference in enumerate(
                    body[lane + "_origin_support"], start=1):
                rows.append(dependency_occurrence(
                    "source_origin",
                    "%s-origin-%08d" % (lane, index), reference,
                    proposal_origin_schema))
        return tuple(rows)

    def join_artifact_profile():
        """Return the no-authority direct-dependency profile for one join."""
        def loads_profile(raw):
            if type(raw) is not bytes:
                raise rejected("level-one join profile requires exact bytes")
            try:
                document = loads_exact_json(raw.decode("utf-8"))
            except (UnicodeError, TypeError, ValueError) as exc:
                raise rejected(
                    "level-one join profile requires exact JSON") from exc
            if canonical_bytes(document) != raw:
                raise rejected(
                    "level-one join profile requires canonical bytes")
            return validate_join(document)

        return artifact_profile_type(
            artifact_schema=schema_name,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "lane-neutral-level1-cross-lane-join-content-address@v1"),
            dependency_extraction_profile=(
                "lane-neutral-level1-join-complete-direct-occurrences@v1"),
            dependency_rules=(
                ("pair_disposition", (RELEASE.PAIR_SCHEMA,)),
                ("source_member", (COMMON.SCHEMA,)),
                ("source_membership", (RELEASE.MEMBERSHIP_SCHEMA,)),
                ("source_origin", (proposal_origin_schema,)),
            ),
            validator=loads_profile,
            dependency_extractor=join_dependency_occurrences)

    def build_level_one_cross_lane_join(
            category_member, category_artifacts,
            symmetry_member, symmetry_artifacts):
        require_callpoints()
        category_member = validate_member(category_member)
        symmetry_member = validate_member(symmetry_member)
        combined = {}
        for source in (category_artifacts, symmetry_artifacts):
            if type(source) is not dict:
                raise rejected("source member artifacts must be exact maps")
            for artifact_id, raw in source.items():
                if type(artifact_id) is not str or type(raw) is not bytes:
                    raise rejected("source artifact map is not exact bytes")
                prior = combined.get(artifact_id)
                if prior is not None and prior != raw:
                    raise rejected("cross-lane source address has unequal bytes")
                combined[artifact_id] = raw
        category_member_raw = canonical_bytes(category_member)
        symmetry_member_raw = canonical_bytes(symmetry_member)
        category_member_ref = member_reference(category_member)
        symmetry_member_ref = member_reference(symmetry_member)
        combined[category_member_ref["artifact_id"]] = category_member_raw
        combined[symmetry_member_ref["artifact_id"]] = symmetry_member_raw
        validate_member_with_artifacts(category_member, combined)
        validate_member_with_artifacts(symmetry_member, combined)
        category_body = category_member["body"]
        symmetry_body = symmetry_member["body"]
        if (
                category_body["source_lane"] != "category_coordinates" or
                symmetry_body["source_lane"] != "symmetry_coordinates" or
                category_body["simple_object_rank"] != 2 or
                symmetry_body["simple_object_rank"] != 2):
            raise rejected(
                "level-one join requires exact category/symmetry rank-two members")
        category_membership = load_document(
            combined, category_body["braided_membership"], loads_membership,
            "category braided membership")
        symmetry_membership = load_document(
            combined, symmetry_body["braided_membership"], loads_membership,
            "symmetry braided membership")
        if membership_reference(category_membership) == membership_reference(
                symmetry_membership):
            raise rejected(
                "level-one join requires two distinct presentation memberships")
        category_origins = copy_exact(category_body["origin_support"])
        symmetry_origins = copy_exact(symmetry_body["origin_support"])
        if ({row["artifact_id"] for row in category_origins} &
                {row["artifact_id"] for row in symmetry_origins}):
            raise rejected("category and symmetry origins are not disjoint")
        pair = compare_memberships(category_membership, symmetry_membership)
        validate_pair_with_dependencies(
            pair, category_membership, symmetry_membership)
        if pair["canonical_identity"]["payload"]["disposition"] != (
                "EQUIVALENT"):
            raise rejected(
                "level-one category and symmetry members are not identical")
        category_math = category_body[
            "braided_mathematical_category_identity"]
        if category_math != symmetry_body[
                "braided_mathematical_category_identity"]:
            raise rejected("level-one member mathematical identities differ")
        pair_ref = pair_reference(pair)
        pair_raw = canonical_bytes(pair)
        combined[pair_ref["artifact_id"]] = pair_raw
        body = {
            "activation": "scientific-milestone-candidate",
            "authority": authority,
            "category_source_lane": "category_coordinates",
            "symmetry_source_lane": "symmetry_coordinates",
            "simple_object_rank": 2,
            "category_source_member_key":
                category_body["source_member_key"],
            "symmetry_source_member_key":
                symmetry_body["source_member_key"],
            "category_member": category_member_ref,
            "symmetry_member": symmetry_member_ref,
            "category_braided_membership":
                copy_exact(category_body["braided_membership"]),
            "symmetry_braided_membership":
                copy_exact(symmetry_body["braided_membership"]),
            "category_origin_support": category_origins,
            "symmetry_origin_support": symmetry_origins,
            "pair_disposition": pair_ref,
            "braided_mathematical_category_identity":
                copy_exact(category_math),
            **{field: True for field in true_fields},
            **{field: False for field in false_fields},
        }
        document = {
            "schema": schema_name,
            "canonicalizer": canonicalizer,
            "digest_algorithm": digest_algorithm,
            "join_id": join_id(body),
            "body": body,
        }
        validate_join(document)
        join_ref = join_reference(document)
        join_raw = canonical_bytes(document)
        combined[join_ref["artifact_id"]] = join_raw
        validate_join_with_artifacts(document, combined)
        assignments = tuple(sorted((
            (pair_ref, pair_raw),
            (join_ref, join_raw),
        ), key=lambda row: row[0]["artifact_id"]))
        return document, assignments

    return (
        build_level_one_cross_lane_join,
        validate_join,
        validate_join_with_artifacts,
        join_reference,
        join_dependency_occurrences,
        join_artifact_profile,
    )


(
    build_level_one_cross_lane_join,
    validate_join,
    validate_join_with_artifacts,
    join_reference,
    join_dependency_occurrences,
    join_artifact_profile,
) = _build_public_api()
del _build_public_api
