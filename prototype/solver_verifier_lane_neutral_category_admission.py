#!/usr/bin/env python3
"""Candidate admission shared by category and symmetry coordinate lanes.

The input is a finite set of already-built lane-neutral verified-category
members plus the exact artifacts needed to validate them.  Members are
partitioned by their complete ADR-0042 F/R mathematical identities.  Whenever
an R identity is shared across the two source lanes, an explicit validated
cross-lane join is mandatory and both presentation memberships and both origin
sets remain present.

This is a content-only admission candidate.  It performs no category algebra,
equivalence search, release, current-view lookup, writer transaction, or
product operation, and it grants no standalone or released authority.
"""

import builtins
import hashlib
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_level1_cross_lane_join as CROSS_LANE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL


SCHEMA = "scientific-lane-neutral-category-admission@v1-candidate"
AUTHORITY = (
    "candidate_common_category_admission_complete_identity_partition_"
    "no_release_no_current_view_no_writer")
ADMISSION_PREFIX = "lane-neutral-category-admission-sha256-"
ADMISSION_TAG = "autotqft-lane-neutral-category-admission@v1"

SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scientific_lane_neutral_category_admission_v1_candidate.schema.json")

_LANES = ("category_coordinates", "symmetry_coordinates")
_TRUE_FIELDS = (
    "candidate_admission_established",
    "exact_lane_neutral_members_validated",
    "all_membership_and_origin_evidence_retained",
    "category_classes_grouped_by_complete_identity",
    "fusion_parent_projection_replayed",
    "cross_lane_equal_braided_identities_require_explicit_join",
    "every_source_member_partitioned_once_per_level",
    "artifact_complete_validation_required",
    "standalone_document_validation_insufficient",
    "category_algebra_not_recomputed",
)
_FALSE_FIELDS = (
    "standalone_durable_authority",
    "scientific_authority",
    "global_equivalence_quotient_authority",
    "released_category_admission_authority",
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
)


class LaneNeutralCategoryAdmissionRejected(ValueError):
    """The common exact member admission failed closed."""


def _build_public_api():
    rejected = LaneNeutralCategoryAdmissionRejected
    schema_name = SCHEMA
    authority = AUTHORITY
    admission_prefix = ADMISSION_PREFIX
    admission_tag = ADMISSION_TAG
    schema_path = SCHEMA_PATH
    source_path = __file__
    lanes = _LANES
    true_fields = _TRUE_FIELDS
    false_fields = _FALSE_FIELDS
    canonicalizer = CONTRACT.CANONICALIZER
    digest_algorithm = CONTRACT.DIGEST_ALGORITHM

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    compare_identity = CI.compare_identity_for_write
    identity_collision_error = CI.IdentityCollisionError
    artifact_reference = CONTRACT.artifact_reference
    validate_artifact_reference = CONTRACT._validate_artifact_reference
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    validate_join = CROSS_LANE.validate_join
    validate_join_with_artifacts = CROSS_LANE.validate_join_with_artifacts
    join_reference = CROSS_LANE.join_reference
    validate_mathematical_identity = RELEASE.validate_mathematical_identity
    common_schema = COMMON.SCHEMA
    membership_schema = RELEASE.MEMBERSHIP_SCHEMA
    cross_lane_schema = CROSS_LANE.SCHEMA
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
        raise RuntimeError("lane-neutral admission schema unavailable") \
            from exc

    guarded_callpoints = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CI, "compare_identity_for_write", compare_identity),
        (CI, "IdentityCollisionError", identity_collision_error),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         validate_artifact_reference),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (CROSS_LANE, "validate_join", validate_join),
        (CROSS_LANE, "validate_join_with_artifacts",
         validate_join_with_artifacts),
        (CROSS_LANE, "join_reference", join_reference),
        (RELEASE, "validate_mathematical_identity",
         validate_mathematical_identity),
        (COMMON, "SCHEMA", common_schema),
        (RELEASE, "MEMBERSHIP_SCHEMA", membership_schema),
        (CROSS_LANE, "SCHEMA", cross_lane_schema),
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
            raise rejected("lane-neutral admission callpoints changed")
        try:
            with open_file(source_path, "rb") as handle:
                current_source = handle.read()
            with open_file(schema_path, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise rejected("lane-neutral admission source unavailable") \
                from exc
        if (current_source != source_raw or
                sha256(current_source).hexdigest() != source_digest or
                current_schema != schema_raw):
            raise rejected("lane-neutral admission source changed after import")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("lane-neutral admission value is not exact JSON") \
                from exc

    def admission_id(body):
        return admission_prefix + sha256(canonical_bytes([
            admission_tag, body])).hexdigest()

    def validate_reference(reference, expected_schema, label):
        try:
            validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " is not an exact artifact reference") \
                from exc
        if reference["artifact_schema"] != expected_schema:
            raise rejected(label + " changed artifact profile")
        return reference

    def reference_matches(reference, raw, label):
        validate_reference(reference, reference["artifact_schema"], label)
        if type(raw) is not bytes:
            raise rejected(label + " is not exact bytes")
        expected = artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
        if expected != reference:
            raise rejected(label + " differs from its exact bytes")
        return raw

    def load_document(artifacts, reference, loader, label):
        try:
            raw = artifacts[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise rejected(label + " exact bytes are absent") from exc
        reference_matches(reference, raw, label)
        try:
            document = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(document) != raw:
                raise rejected(label + " is not canonical exact JSON")
            return loader(document)
        except (UnicodeError, KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " document is invalid") from exc

    def same_identity(left, right, label):
        try:
            same = left["id"] == right["id"] and compare_identity(left, right)
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " is not a complete identity") from exc
        if not same:
            raise rejected(label + " changed exact identity")
        return left

    def class_sort_key(row):
        return (0 if row["level"] == "F" else 1,
                row["mathematical_category_identity"]["id"])

    def member_pair(left, right):
        return tuple(sorted((left["artifact_id"], right["artifact_id"])))

    def required_cross_lane_pairs(documents):
        expected = set()
        by_r_identity = {}
        for artifact_id, document in documents.items():
            identity_id = document["body"][
                "braided_mathematical_category_identity"]["id"]
            by_r_identity.setdefault(identity_id, []).append(artifact_id)
        for member_ids in by_r_identity.values():
            for left_index, left_id in enumerate(member_ids):
                for right_id in member_ids[left_index + 1:]:
                    left = documents[left_id]["body"]
                    right = documents[right_id]["body"]
                    if left["source_lane"] != right["source_lane"]:
                        expected.add(tuple(sorted((left_id, right_id))))
        return expected

    def validate_admission(document):
        require_callpoints()
        exact = copy_exact(document)
        try:
            schema_validator.validate(exact)
        except json_validation_error as exc:
            raise rejected("lane-neutral admission schema rejected") from exc
        body = exact["body"]
        if (
                exact["schema"] != schema_name or
                exact["canonicalizer"] != canonicalizer or
                exact["digest_algorithm"] != digest_algorithm or
                exact["admission_id"] != admission_id(body) or
                body["activation"] != "scientific-milestone-candidate" or
                body["authority"] != authority or
                body["source_lanes"] != sorted(body["source_lanes"]) or
                not body["source_lanes"] or
                any(lane not in lanes for lane in body["source_lanes"]) or
                len(body["source_lanes"]) !=
                    len(set(body["source_lanes"])) or
                any(body[field] is not True for field in true_fields) or
                any(body[field] is not False for field in false_fields)):
            raise rejected(
                "lane-neutral admission crossed its candidate boundary")

        source_members = body["source_members"]
        if (
                source_members != sorted(
                    source_members,
                    key=lambda row: row["member"]["artifact_id"]) or
                len({row["member"]["artifact_id"]
                     for row in source_members}) != len(source_members) or
                body["source_member_count"] != len(source_members)):
            raise rejected("lane-neutral source-member domain is not exact")
        observed_lanes = set()
        member_rows = {}
        origin_count = 0
        for row in source_members:
            validate_reference(row["member"], common_schema,
                               "admission source member")
            validate_reference(
                row["fusion_membership"], membership_schema,
                "admission fusion membership")
            validate_reference(
                row["braided_membership"], membership_schema,
                "admission braided membership")
            if (
                    row["source_lane"] not in lanes or
                    not row["source_member_key"] or
                    type(row["simple_object_rank"]) is not int or
                    row["simple_object_rank"] < 1 or
                    not row["origin_support"] or
                    row["origin_support"] != sorted(
                        row["origin_support"],
                        key=lambda ref: ref["artifact_id"]) or
                    len({ref["artifact_id"] for ref in row["origin_support"]})
                        != len(row["origin_support"])):
                raise rejected("lane-neutral source-member row changed")
            for reference in row["origin_support"]:
                try:
                    validate_artifact_reference(reference)
                except (KeyError, TypeError, ValueError) as exc:
                    raise rejected("source-member origin is invalid") from exc
            member_rows[row["member"]["artifact_id"]] = row
            observed_lanes.add(row["source_lane"])
            origin_count += len(row["origin_support"])
        if (
                sorted(observed_lanes) != body["source_lanes"] or
                origin_count != body["origin_occurrence_count"]):
            raise rejected("lane-neutral source-lane accounting changed")

        classes = body["category_classes"]
        if (
                classes != sorted(classes, key=class_sort_key) or
                body["category_class_count"] != len(classes)):
            raise rejected("lane-neutral category classes are not canonical")
        class_keys = set()
        seen_bindings = {"F": [], "R": []}
        level_counts = {"F": 0, "R": 0}
        for category in classes:
            level = category["level"]
            if level not in level_counts:
                raise rejected("lane-neutral admission category level changed")
            identity = category["mathematical_category_identity"]
            validate_mathematical_identity(identity, expected_level=level)
            key = (level, identity["id"])
            if key in class_keys:
                raise rejected("lane-neutral admission repeats a category")
            class_keys.add(key)
            parent = category["fusion_parent_identity"]
            if level == "F":
                if parent is not None:
                    raise rejected("fusion class acquired an F parent")
            else:
                validate_mathematical_identity(parent, expected_level="F")
            bindings = category["membership_bindings"]
            if (
                    bindings != sorted(
                        bindings,
                        key=lambda row: row["member"]["artifact_id"]) or
                    category["membership_count"] != len(bindings) or
                    not bindings):
                raise rejected("category membership bindings are not exact")
            for binding in bindings:
                member_ref = binding["member"]
                membership_ref = binding["membership"]
                validate_reference(
                    member_ref, common_schema, "class source member")
                validate_reference(
                    membership_ref, membership_schema,
                    "class membership")
                source = member_rows.get(member_ref["artifact_id"])
                if source is None:
                    raise rejected("category class names an absent member")
                expected_membership = source[
                    "fusion_membership" if level == "F" else
                    "braided_membership"]
                if membership_ref != expected_membership:
                    raise rejected("category class changed one membership")
                seen_bindings[level].append(member_ref["artifact_id"])
            level_counts[level] += 1
        expected_members = sorted(member_rows)
        if any(sorted(seen_bindings[level]) != expected_members
               for level in ("F", "R")):
            raise rejected(
                "source members do not partition exactly once per level")
        if (
                body["fusion_category_class_count"] != level_counts["F"] or
                body["braided_category_class_count"] != level_counts["R"] or
                body["membership_count"] != 2 * len(member_rows)):
            raise rejected("lane-neutral admission aggregate counts changed")

        joins = body["cross_lane_joins"]
        if (
                joins != sorted(joins, key=lambda ref: ref["artifact_id"]) or
                len({ref["artifact_id"] for ref in joins}) != len(joins) or
                body["cross_lane_join_count"] != len(joins)):
            raise rejected("cross-lane join index is not canonical")
        for reference in joins:
            validate_reference(
                reference, cross_lane_schema, "cross-lane join")
        return exact

    def admission_reference(document):
        exact = validate_admission(document)
        raw = canonical_bytes(exact)
        return artifact_reference(
            exact["admission_id"], schema_name, raw,
            media_type="application/json")

    def dependency_occurrence(role, occurrence, reference, schema):
        try:
            validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(
                "lane-neutral admission dependency is not exact") from exc
        if reference["artifact_schema"] != schema:
            raise rejected(
                "lane-neutral admission dependency crossed its profile")
        return dependency_occurrence_type(
            role=role, occurrence=occurrence,
            reference=copy_exact(reference))

    def admission_dependency_occurrences(document):
        """Enumerate every direct exact reference occurrence in admission."""
        exact = validate_admission(document)
        body = exact["body"]
        rows = []
        for member_index, source in enumerate(
                body["source_members"], start=1):
            prefix = "source-%08d" % member_index
            rows.extend((
                dependency_occurrence(
                    "source_member", prefix + "-member",
                    source["member"], common_schema),
                dependency_occurrence(
                    "source_membership", prefix + "-fusion-membership",
                    source["fusion_membership"], membership_schema),
                dependency_occurrence(
                    "source_membership", prefix + "-braided-membership",
                    source["braided_membership"], membership_schema),
            ))
            for origin_index, reference in enumerate(
                    source["origin_support"], start=1):
                rows.append(dependency_occurrence(
                    "source_origin",
                    prefix + "-origin-%08d" % origin_index,
                    reference, proposal_origin_schema))
        for class_index, category in enumerate(
                body["category_classes"], start=1):
            for binding_index, binding in enumerate(
                    category["membership_bindings"], start=1):
                prefix = "class-%08d-binding-%08d" % (
                    class_index, binding_index)
                rows.extend((
                    dependency_occurrence(
                        "class_member", prefix + "-member",
                        binding["member"], common_schema),
                    dependency_occurrence(
                        "class_membership", prefix + "-membership",
                        binding["membership"], membership_schema),
                ))
        for join_index, reference in enumerate(
                body["cross_lane_joins"], start=1):
            rows.append(dependency_occurrence(
                "cross_lane_join", "join-%08d" % join_index,
                reference, cross_lane_schema))
        return tuple(rows)

    def admission_artifact_profile():
        """Return the no-authority direct profile for one admission root."""
        def loads_profile(raw):
            if type(raw) is not bytes:
                raise rejected(
                    "lane-neutral admission profile requires exact bytes")
            try:
                document = loads_exact_json(raw.decode("utf-8"))
            except (UnicodeError, TypeError, ValueError) as exc:
                raise rejected(
                    "lane-neutral admission profile requires exact JSON") \
                    from exc
            if canonical_bytes(document) != raw:
                raise rejected(
                    "lane-neutral admission profile requires canonical bytes")
            return validate_admission(document)

        return artifact_profile_type(
            artifact_schema=schema_name,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "lane-neutral-category-admission-content-address@v1"),
            dependency_extraction_profile=(
                "lane-neutral-admission-complete-direct-occurrences@v1"),
            dependency_rules=(
                ("class_member", (common_schema,)),
                ("class_membership", (membership_schema,)),
                ("cross_lane_join", (cross_lane_schema,)),
                ("source_member", (common_schema,)),
                ("source_membership", (membership_schema,)),
                ("source_origin", (proposal_origin_schema,)),
            ),
            validator=loads_profile,
            dependency_extractor=admission_dependency_occurrences)

    def validated_inputs(source_members, cross_lane_joins, artifacts):
        if type(artifacts) is not dict:
            raise rejected("lane-neutral admission requires artifact bytes")
        if not isinstance(source_members, (list, tuple)) or not source_members:
            raise rejected("lane-neutral admission requires source members")
        if not isinstance(cross_lane_joins, (list, tuple)):
            raise rejected("cross-lane joins are not a finite sequence")
        rows = []
        documents = {}
        for document in source_members:
            exact = validate_member(document)
            reference = member_reference(exact)
            if reference["artifact_id"] in documents:
                raise rejected("lane-neutral admission repeats one member")
            reference_matches(
                reference, artifacts.get(reference["artifact_id"]),
                "lane-neutral source member")
            validate_member_with_artifacts(exact, artifacts)
            body = exact["body"]
            documents[reference["artifact_id"]] = exact
            rows.append({
                "member": copy_exact(reference),
                "source_lane": body["source_lane"],
                "source_member_key": body["source_member_key"],
                "simple_object_rank": body["simple_object_rank"],
                "origin_support": copy_exact(body["origin_support"]),
                "fusion_membership": copy_exact(body["fusion_membership"]),
                "braided_membership": copy_exact(
                    body["braided_membership"]),
            })
        rows.sort(key=lambda row: row["member"]["artifact_id"])

        join_documents = {}
        joined_pairs = {}
        for document in cross_lane_joins:
            exact = validate_join(document)
            reference = join_reference(exact)
            if reference["artifact_id"] in join_documents:
                raise rejected("lane-neutral admission repeats one join")
            reference_matches(
                reference, artifacts.get(reference["artifact_id"]),
                "lane-neutral cross-lane join")
            validate_join_with_artifacts(exact, artifacts)
            pair = member_pair(
                exact["body"]["category_member"],
                exact["body"]["symmetry_member"])
            if pair in joined_pairs:
                raise rejected("cross-lane member pair has multiple joins")
            joined_pairs[pair] = reference
            join_documents[reference["artifact_id"]] = exact

        if set(joined_pairs) != required_cross_lane_pairs(documents):
            raise rejected(
                "cross-lane equal braided identities lack an exact join")
        return rows, documents, join_documents, joined_pairs

    def build_classes(rows, documents):
        grouped = {}
        for row in rows:
            member_id = row["member"]["artifact_id"]
            body = documents[member_id]["body"]
            for level, identity_field, membership_field in (
                    ("F", "fusion_mathematical_category_identity",
                     "fusion_membership"),
                    ("R", "braided_mathematical_category_identity",
                     "braided_membership")):
                identity = body[identity_field]
                key = (level, identity["id"])
                parent = None if level == "F" else body[
                    "fusion_mathematical_category_identity"]
                prior = grouped.get(key)
                if prior is None:
                    grouped[key] = {
                        "level": level,
                        "mathematical_category_identity": copy_exact(identity),
                        "fusion_parent_identity": copy_exact(parent),
                        "membership_bindings": [{
                            "member": copy_exact(row["member"]),
                            "membership": copy_exact(body[membership_field]),
                        }],
                    }
                    continue
                same_identity(
                    prior["mathematical_category_identity"], identity,
                    "grouped mathematical category")
                if level == "R":
                    same_identity(
                        prior["fusion_parent_identity"], parent,
                        "grouped braided fusion parent")
                prior["membership_bindings"].append({
                    "member": copy_exact(row["member"]),
                    "membership": copy_exact(body[membership_field]),
                })
        classes = []
        for category in grouped.values():
            category["membership_bindings"].sort(
                key=lambda row: row["member"]["artifact_id"])
            category["membership_count"] = len(
                category["membership_bindings"])
            classes.append(category)
        classes.sort(key=class_sort_key)
        return classes

    def validate_admission_with_artifacts(document, artifacts):
        exact = validate_admission(document)
        if type(artifacts) is not dict:
            raise rejected("lane-neutral admission requires artifact bytes")
        body = exact["body"]
        member_documents = {}
        for row in body["source_members"]:
            member = load_document(
                artifacts, row["member"], validate_member,
                "admission source member")
            validate_member_with_artifacts(member, artifacts)
            member_body = member["body"]
            if row != {
                    "member": row["member"],
                    "source_lane": member_body["source_lane"],
                    "source_member_key": member_body["source_member_key"],
                    "simple_object_rank": member_body["simple_object_rank"],
                    "origin_support": member_body["origin_support"],
                    "fusion_membership": member_body["fusion_membership"],
                    "braided_membership": member_body[
                        "braided_membership"]}:
                raise rejected("admission source-member projection changed")
            member_documents[row["member"]["artifact_id"]] = member

        joined_pairs = {}
        for reference in body["cross_lane_joins"]:
            join = load_document(
                artifacts, reference, validate_join,
                "admission cross-lane join")
            validate_join_with_artifacts(join, artifacts)
            pair = member_pair(
                join["body"]["category_member"],
                join["body"]["symmetry_member"])
            if pair in joined_pairs:
                raise rejected("cross-lane member pair has multiple joins")
            joined_pairs[pair] = reference
        if set(joined_pairs) != required_cross_lane_pairs(member_documents):
            raise rejected(
                "cross-lane equal braided identities lack an exact join")
        rows = [{
            "member": member_reference(document),
            "source_lane": document["body"]["source_lane"],
            "source_member_key": document["body"]["source_member_key"],
            "simple_object_rank": document["body"]["simple_object_rank"],
            "origin_support": copy_exact(document["body"]["origin_support"]),
            "fusion_membership": copy_exact(
                document["body"]["fusion_membership"]),
            "braided_membership": copy_exact(
                document["body"]["braided_membership"]),
        } for document in member_documents.values()]
        rows.sort(key=lambda row: row["member"]["artifact_id"])
        documents = member_documents
        if rows != body["source_members"]:
            raise rejected("admission source-member reconstruction changed")
        expected_classes = build_classes(rows, documents)
        if expected_classes != body["category_classes"]:
            raise rejected("admission category partition changed")
        expected_join_refs = sorted(
            (copy_exact(reference) for reference in joined_pairs.values()),
            key=lambda ref: ref["artifact_id"])
        if expected_join_refs != body["cross_lane_joins"]:
            raise rejected("admission cross-lane join projection changed")
        return exact

    def build_admission_candidate(
            source_members, cross_lane_joins, artifacts):
        require_callpoints()
        rows, documents, join_documents, _joined_pairs = validated_inputs(
            source_members, cross_lane_joins, artifacts)
        classes = build_classes(rows, documents)
        source_lanes = sorted({row["source_lane"] for row in rows})
        join_refs = sorted(
            (join_reference(document)
             for document in join_documents.values()),
            key=lambda reference: reference["artifact_id"])
        body = {
            "activation": "scientific-milestone-candidate",
            "authority": authority,
            "source_lanes": source_lanes,
            "source_members": rows,
            "source_member_count": len(rows),
            "category_classes": classes,
            "category_class_count": len(classes),
            "fusion_category_class_count": sum(
                row["level"] == "F" for row in classes),
            "braided_category_class_count": sum(
                row["level"] == "R" for row in classes),
            "membership_count": 2 * len(rows),
            "origin_occurrence_count": sum(
                len(row["origin_support"]) for row in rows),
            "cross_lane_joins": join_refs,
            "cross_lane_join_count": len(join_refs),
            **{field: True for field in true_fields},
            **{field: False for field in false_fields},
        }
        document = {
            "schema": schema_name,
            "canonicalizer": canonicalizer,
            "digest_algorithm": digest_algorithm,
            "admission_id": admission_id(body),
            "body": body,
        }
        validate_admission(document)
        combined = dict(artifacts)
        reference = admission_reference(document)
        raw = canonical_bytes(document)
        prior = combined.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise identity_collision_error(
                "lane-neutral admission address has unequal bytes")
        combined[reference["artifact_id"]] = raw
        validate_admission_with_artifacts(document, combined)
        return document, ((reference, raw),)

    return (
        build_admission_candidate,
        validate_admission,
        validate_admission_with_artifacts,
        admission_reference,
        admission_dependency_occurrences,
        admission_artifact_profile,
    )


(
    build_admission_candidate,
    validate_admission,
    validate_admission_with_artifacts,
    admission_reference,
    admission_dependency_occurrences,
    admission_artifact_profile,
) = _build_public_api()
del _build_public_api
