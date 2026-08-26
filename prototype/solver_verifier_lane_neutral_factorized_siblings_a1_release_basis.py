"""Release-basis candidate for both factorized siblings and A1 levels 1--4.

The six-member admission already owns every local validity, identity, and
cross-lane dependency.  This module reuses the existing generic per-member
F/R assurance and release-partition primitives, but gives the larger finite
scope its own root contract: two rank-two factorized braided members, four A1
members, five braided identity classes, and the one exact sibling/A1 join.

No producer, verifier, category algebra, qualification, external comparison,
release, current-view, writer, or product route is invoked.  Every serialized
authority remains false.
"""

from __future__ import annotations

import builtins
import hashlib
import os

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_release_basis as BASIS
import solver_verifier_lane_neutral_verified_category as COMMON


ROOT_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-basis-root@v1-"
    "candidate")
ROOT_BODY_SCHEMA = (
    "scientific-lane-neutral-factorized-siblings-a1-release-basis-root-"
    "body@v1")
ROOT_PREFIX = (
    "lane-neutral-factorized-siblings-a1-release-basis-root-sha256-")
ROOT_TAG = (
    "autotqft-lane-neutral-factorized-siblings-a1-release-basis-root@v1")
ROOT_AUTHORITY = (
    "exact_six_member_factorized_siblings_a1_release_basis_partition_no_"
    "release")

SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scientific_lane_neutral_factorized_siblings_a1_release_basis_v1_"
    "candidate.schema.json")

_TRUE_ROOT_FIELDS = (
    "exact_admission_scope_consumed",
    "every_member_f_and_r_assured_once",
    "selected_braided_scope_exactly_frozen",
    "complete_identity_partition_retained",
    "complete_transitive_evidence_resolution_required",
    "category_algebra_not_recomputed",
)
_FALSE_AUTHORITY_FIELDS = BASIS._FALSE_AUTHORITY_FIELDS


class FactorizedSiblingsA1ReleaseBasisRejected(ValueError):
    """The exact six-member release-basis proposition changed."""


def _build_public_api():
    rejected = FactorizedSiblingsA1ReleaseBasisRejected
    root_schema = ROOT_SCHEMA
    root_body_schema = ROOT_BODY_SCHEMA
    root_prefix = ROOT_PREFIX
    root_tag = ROOT_TAG
    root_authority = ROOT_AUTHORITY
    schema_path = SCHEMA_PATH
    true_fields = tuple(_TRUE_ROOT_FIELDS)
    false_fields = tuple(_FALSE_AUTHORITY_FIELDS)
    member_count = 6
    assurance_count = 12
    class_count = 5
    pair_count = 11
    selected_route = "category_factorized_v1"
    sibling_route = "category_factorized_sibling_v1"
    symmetry_route = "symmetry_a1_v1"
    source_path = __file__
    public = {}

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json
    artifact_reference = CONTRACT.artifact_reference
    validate_reference = CONTRACT._validate_artifact_reference
    validate_admission = ADMISSION.validate_admission
    validate_admission_with_artifacts = (
        ADMISSION.validate_admission_with_artifacts)
    admission_reference = ADMISSION.admission_reference
    validate_member = COMMON.validate_member
    validate_member_with_artifacts = COMMON.validate_member_with_artifacts
    member_reference = COMMON.member_reference
    route_name = EVIDENCE.route_name
    build_assurance_batch = (
        BASIS.build_assurance_exact_join_batch_candidate)
    validate_assurance = BASIS.validate_assurance
    validate_assurance_batch = (
        BASIS.validate_assurance_exact_join_batch_candidate)
    assurance_reference = BASIS.assurance_reference
    build_scope = RELEASE.build_selected_scope
    validate_scope = RELEASE.validate_selected_scope
    scope_reference = RELEASE.selected_scope_reference
    build_partition = RELEASE.build_partition_candidate
    validate_partition = RELEASE.validate_partition
    partition_reference = RELEASE.partition_reference
    validate_pair = RELEASE.validate_pair_disposition
    pair_reference = RELEASE.pair_disposition_reference
    validate_partition_with_dependencies = (
        RELEASE.validate_partition_with_dependencies)
    dependency_occurrence_type = CLOSURE.DependencyOccurrence
    artifact_profile_type = CLOSURE.ArtifactProfile
    common_schema = COMMON.SCHEMA
    admission_schema = ADMISSION.SCHEMA
    membership_schema = RELEASE.MEMBERSHIP_SCHEMA
    scope_schema = RELEASE.SCOPE_SCHEMA
    partition_schema = RELEASE.PARTITION_SCHEMA
    pair_schema = RELEASE.PAIR_SCHEMA
    assurance_schema = BASIS.ASSURANCE_SCHEMA
    support_schema = BASIS.SUPPORT_ROW_SCHEMA
    canonicalizer = CONTRACT.CANONICALIZER
    digest_algorithm = CONTRACT.DIGEST_ALGORITHM
    json_validator_type = jsonschema.Draft202012Validator
    json_validation_error = jsonschema.ValidationError
    json_schema_error = jsonschema.SchemaError
    sha256 = hashlib.sha256
    open_file = builtins.open

    try:
        with open_file(source_path, "rb") as handle:
            source_raw = handle.read()
        with open_file(schema_path, "rb") as handle:
            schema_raw = handle.read()
        schema_document = loads_exact_json(schema_raw.decode("utf-8"))
        json_validator_type.check_schema(schema_document)
        schema_validator = json_validator_type(schema_document)
    except (OSError, UnicodeError, TypeError, ValueError,
            json_schema_error) as exc:
        raise RuntimeError(
            "factorized-siblings/A1 release-basis schema unavailable") \
            from exc
    source_digest = sha256(source_raw).hexdigest()
    schema_digest = sha256(schema_raw).hexdigest()

    guarded = (
        (CI, "canonical_bytes", canonical_bytes),
        (CI, "loads_exact_json", loads_exact_json),
        (CONTRACT, "artifact_reference", artifact_reference),
        (CONTRACT, "_validate_artifact_reference", validate_reference),
        (CONTRACT, "CANONICALIZER", canonicalizer),
        (CONTRACT, "DIGEST_ALGORITHM", digest_algorithm),
        (ADMISSION, "validate_admission", validate_admission),
        (ADMISSION, "validate_admission_with_artifacts",
         validate_admission_with_artifacts),
        (ADMISSION, "admission_reference", admission_reference),
        (ADMISSION, "SCHEMA", admission_schema),
        (COMMON, "validate_member", validate_member),
        (COMMON, "validate_member_with_artifacts",
         validate_member_with_artifacts),
        (COMMON, "member_reference", member_reference),
        (COMMON, "SCHEMA", common_schema),
        (EVIDENCE, "route_name", route_name),
        (BASIS, "build_assurance_exact_join_batch_candidate",
         build_assurance_batch),
        (BASIS, "validate_assurance", validate_assurance),
        (BASIS, "validate_assurance_exact_join_batch_candidate",
         validate_assurance_batch),
        (BASIS, "assurance_reference", assurance_reference),
        (BASIS, "ASSURANCE_SCHEMA", assurance_schema),
        (BASIS, "SUPPORT_ROW_SCHEMA", support_schema),
        (BASIS, "_FALSE_AUTHORITY_FIELDS", false_fields),
        (RELEASE, "build_selected_scope", build_scope),
        (RELEASE, "validate_selected_scope", validate_scope),
        (RELEASE, "selected_scope_reference", scope_reference),
        (RELEASE, "build_partition_candidate", build_partition),
        (RELEASE, "validate_partition", validate_partition),
        (RELEASE, "partition_reference", partition_reference),
        (RELEASE, "validate_pair_disposition", validate_pair),
        (RELEASE, "pair_disposition_reference", pair_reference),
        (RELEASE, "validate_partition_with_dependencies",
         validate_partition_with_dependencies),
        (RELEASE, "MEMBERSHIP_SCHEMA", membership_schema),
        (RELEASE, "SCOPE_SCHEMA", scope_schema),
        (RELEASE, "PARTITION_SCHEMA", partition_schema),
        (RELEASE, "PAIR_SCHEMA", pair_schema),
        (CLOSURE, "DependencyOccurrence", dependency_occurrence_type),
        (CLOSURE, "ArtifactProfile", artifact_profile_type),
        (jsonschema, "Draft202012Validator", json_validator_type),
        (jsonschema, "ValidationError", json_validation_error),
        (jsonschema, "SchemaError", json_schema_error),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected(
                "factorized-siblings/A1 release-basis callpoints changed")
        if (
                globals().get("validate_factorized_siblings_a1_release_"
                              "basis_root") is not public.get("validate") or
                globals().get("build_factorized_siblings_a1_release_basis_"
                              "candidate") is not public.get("build") or
                globals().get("factorized_siblings_a1_release_basis_root_"
                              "reference") is not public.get("reference") or
                globals().get("loads_factorized_siblings_a1_release_basis_"
                              "root") is not public.get("loads") or
                globals().get("validate_factorized_siblings_a1_release_"
                              "basis_root_with_artifacts") is not
                    public.get("validate_with_artifacts") or
                globals().get("factorized_siblings_a1_release_basis_root_"
                              "occurrences") is not public.get("occurrences") or
                globals().get("factorized_siblings_a1_release_basis_root_"
                              "profile") is not public.get("profile")):
            raise rejected(
                "factorized-siblings/A1 release-basis public route changed")
        if (
                (ROOT_SCHEMA, ROOT_BODY_SCHEMA, ROOT_PREFIX, ROOT_TAG,
                 ROOT_AUTHORITY, SCHEMA_PATH, tuple(_TRUE_ROOT_FIELDS),
                 tuple(_FALSE_AUTHORITY_FIELDS)) !=
                (root_schema, root_body_schema, root_prefix, root_tag,
                 root_authority, schema_path, true_fields, false_fields)):
            raise rejected(
                "factorized-siblings/A1 release-basis protocol changed")
        try:
            with open_file(source_path, "rb") as handle:
                current_source = handle.read()
            with open_file(schema_path, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise rejected(
                "factorized-siblings/A1 release-basis source unavailable") \
                from exc
        if (
                current_source != source_raw or
                sha256(current_source).hexdigest() != source_digest or
                current_schema != schema_raw or
                sha256(current_schema).hexdigest() != schema_digest):
            raise rejected(
                "factorized-siblings/A1 release-basis source changed")

    def copy_exact(value):
        try:
            return loads_exact_json(canonical_bytes(value).decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected(
                "factorized-siblings/A1 release-basis value is not exact JSON") \
                from exc

    def digest(value):
        raw = value if type(value) is bytes else canonical_bytes(value)
        return sha256(raw).hexdigest()

    def content_id(body):
        return root_prefix + digest([root_tag, body])

    def validate_ref(reference, schema, label):
        try:
            validate_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise rejected(label + " is not an exact reference") from exc
        if reference["artifact_schema"] != schema:
            raise rejected(label + " changed profile")
        return reference

    def reference_matches(reference, raw, label):
        if type(raw) is not bytes:
            raise rejected(label + " is not exact bytes")
        expected = artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
        if expected != reference:
            raise rejected(label + " differs from its exact bytes")

    def load_document(artifacts, reference, validator, label):
        try:
            raw = artifacts[reference["artifact_id"]]
            reference_matches(reference, raw, label)
            document = loads_exact_json(raw.decode("utf-8"))
            if canonical_bytes(document) != raw:
                raise rejected(label + " is not canonical exact JSON")
            return validator(document)
        except (KeyError, UnicodeError, TypeError, ValueError) as exc:
            if isinstance(exc, rejected):
                raise
            raise rejected(label + " is absent or invalid") from exc

    def membership_reference(member, level):
        if level == "F":
            return member["body"]["fusion_membership"]
        if level == "R":
            return member["body"]["braided_membership"]
        raise rejected("release-basis category level changed")

    def validate_supports(rows):
        if type(rows) is not list or len(rows) != assurance_count:
            raise rejected("release-basis support count changed")
        if rows != sorted(rows, key=lambda row: (
                row["source_member"]["artifact_id"],
                row["category_level"])):
            raise rejected("release-basis supports are not ordered")
        keys = []
        for row in rows:
            if (
                    type(row) is not dict or
                    set(row) != {
                        "schema", "source_member", "category_level",
                        "membership", "assurance"} or
                    row["schema"] != support_schema or
                    row["category_level"] not in {"F", "R"}):
                raise rejected("release-basis support changed shape")
            validate_ref(row["source_member"], common_schema,
                         "release-basis support member")
            validate_ref(row["membership"], membership_schema,
                         "release-basis support membership")
            validate_ref(row["assurance"], assurance_schema,
                         "release-basis support assurance")
            keys.append((
                row["source_member"]["artifact_id"], row["category_level"]))
        if len(keys) != len(set(keys)):
            raise rejected("release-basis support repeated a member level")
        return rows

    def validate_member_scope(members):
        if type(members) not in {tuple, list} or len(members) != member_count:
            raise rejected("release-basis requires exactly six members")
        routes = [route_name(member) for member in members]
        selected = [member for member in members
                    if route_name(member) == selected_route]
        sibling = [member for member in members
                   if route_name(member) == sibling_route]
        symmetry = sorted(
            (member for member in members
             if route_name(member) == symmetry_route),
            key=lambda row: row["body"]["simple_object_rank"])
        if (
                len(selected) != 1 or len(sibling) != 1 or
                routes.count(symmetry_route) != 4 or
                [member["body"]["simple_object_rank"]
                 for member in symmetry] != [2, 3, 4, 5] or
                selected[0]["body"]["simple_object_rank"] != 2 or
                sibling[0]["body"]["simple_object_rank"] != 2 or
                selected[0]["body"][
                    "fusion_mathematical_category_identity"] !=
                    sibling[0]["body"][
                        "fusion_mathematical_category_identity"] or
                selected[0]["body"][
                    "braided_mathematical_category_identity"] ==
                    symmetry[0]["body"][
                        "braided_mathematical_category_identity"] or
                sibling[0]["body"][
                    "braided_mathematical_category_identity"] !=
                    symmetry[0]["body"][
                        "braided_mathematical_category_identity"]):
            raise rejected("release-basis member scope changed")
        return tuple(members)

    def validate_admission_scope(admission):
        body = admission["body"]
        if (
                body["source_member_count"] != member_count or
                body["membership_count"] != assurance_count or
                body["category_class_count"] != 9 or
                body["fusion_category_class_count"] != 4 or
                body["braided_category_class_count"] != class_count or
                body["cross_lane_join_count"] != 1 or
                len(body["cross_lane_joins"]) != 1):
            raise rejected("release-basis admission scope changed")
        return admission

    def validate_root_impl(document):
        exact = copy_exact(document)
        try:
            schema_validator.validate(exact)
        except json_validation_error as exc:
            raise rejected("release-basis root schema rejected document") \
                from exc
        body = exact["body"]
        if (
                exact["schema"] != root_schema or
                exact["canonicalizer"] != canonicalizer or
                exact["digest_algorithm"] != digest_algorithm or
                exact["root_id"] != content_id(body) or
                body["schema"] != root_body_schema or
                body["activation"] != "release-candidate" or
                body["authority"] != root_authority or
                body["member_count"] != member_count or
                body["assurance_count"] != assurance_count or
                body["class_count"] != class_count or
                body["pair_proof_count"] != pair_count or
                any(body[field] is not True for field in true_fields) or
                any(body[field] is not False for field in false_fields)):
            raise rejected("release-basis root crossed its finite boundary")
        validate_ref(body["source_admission"], admission_schema,
                     "release-basis source admission")
        members = body["source_members"]
        if (
                members != sorted(
                    members, key=lambda row: row["artifact_id"]) or
                len({row["artifact_id"] for row in members}) != member_count):
            raise rejected("release-basis member accounting changed")
        for reference in members:
            validate_ref(reference, common_schema,
                         "release-basis source member")
        supports = validate_supports(body["supports"])
        validate_ref(body["selected_scope"], scope_schema,
                     "release-basis selected scope")
        validate_ref(body["partition"], partition_schema,
                     "release-basis partition")
        pairs = body["pair_dispositions"]
        if (
                pairs != sorted(
                    pairs, key=lambda row: row["artifact_id"]) or
                len({row["artifact_id"] for row in pairs}) != pair_count):
            raise rejected("release-basis pair accounting changed")
        for reference in pairs:
            validate_ref(reference, pair_schema,
                         "release-basis pair disposition")
        if (
                body["member_accounting_sha256"] != digest(members) or
                body["support_accounting_sha256"] != digest(supports) or
                body["pair_accounting_sha256"] != digest(pairs)):
            raise rejected("release-basis accounting digest changed")
        return exact

    def root_reference_impl(document):
        exact = validate_root_impl(document)
        raw = canonical_bytes(exact)
        return artifact_reference(
            exact["root_id"], root_schema, raw,
            media_type="application/json")

    def loads_root_impl(raw):
        if type(raw) is not bytes:
            raise rejected("release-basis root requires exact bytes")
        try:
            document = loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise rejected("release-basis root bytes are invalid") from exc
        if canonical_bytes(document) != raw:
            raise rejected("release-basis root bytes are not canonical")
        return validate_root_impl(document)

    def validate_with_artifacts_impl(document, artifacts):
        exact = validate_root_impl(document)
        if type(artifacts) is not dict or any(
                type(key) is not str or type(raw) is not bytes
                for key, raw in artifacts.items()):
            raise rejected("release-basis artifacts are not an exact map")
        body = exact["body"]
        admission = load_document(
            artifacts, body["source_admission"], validate_admission,
            "release-basis admission")
        validate_admission_with_artifacts(admission, artifacts)
        validate_admission_scope(admission)
        admitted = sorted(
            (row["member"] for row in admission["body"]["source_members"]),
            key=lambda row: row["artifact_id"])
        if admitted != body["source_members"]:
            raise rejected("release-basis changed admitted members")
        members = tuple(load_document(
            artifacts, reference, validate_member,
            "release-basis member") for reference in admitted)
        for member in members:
            validate_member_with_artifacts(member, artifacts)
        validate_member_scope(members)
        by_id = {
            member_reference(member)["artifact_id"]: member
            for member in members}
        expected_supports = []
        assurance_joins = []
        for row in body["supports"]:
            assurance = load_document(
                artifacts, row["assurance"], validate_assurance,
                "release-basis assurance")
            member = by_id.get(row["source_member"]["artifact_id"])
            if member is None:
                raise rejected("release-basis assurance member is absent")
            membership = load_document(
                artifacts, assurance["body"]["membership_claim"],
                RELEASE.validate_membership,
                "release-basis assurance membership")
            assurance_joins.append((assurance, member, membership))
            if (
                    row["source_member"] != member_reference(member) or
                    row["membership"] != membership_reference(
                        member, row["category_level"]) or
                    row["assurance"] != assurance_reference(assurance) or
                    assurance["body"]["source_admission"] !=
                        body["source_admission"]):
                raise rejected("release-basis assurance join changed")
            expected_supports.append(copy_exact(row))
        if validate_assurance_batch(
                admission, tuple(assurance_joins)) != tuple(
                    row[0] for row in assurance_joins):
            raise rejected("release-basis assurance batch changed")
        validate_supports(expected_supports)
        scope = load_document(
            artifacts, body["selected_scope"], validate_scope,
            "release-basis selected scope")
        r_memberships = [load_document(
            artifacts, member["body"]["braided_membership"],
            RELEASE.validate_membership, "release-basis R membership")
            for member in members]
        if scope != build_scope(r_memberships):
            raise rejected("release-basis selected scope changed")
        partition = load_document(
            artifacts, body["partition"], validate_partition,
            "release-basis partition")
        pairs = tuple(load_document(
            artifacts, reference, validate_pair,
            "release-basis pair disposition")
            for reference in body["pair_dispositions"])
        validate_partition_with_dependencies(partition, scope, pairs)
        partition_body = partition["canonical_identity"]["payload"]
        expected_pairs = sorted(
            (proof["pair_disposition"]
             for proof in partition_body["proofs"]),
            key=lambda row: row["artifact_id"])
        if (
                body["selected_scope"] != scope_reference(scope) or
                body["partition"] != partition_reference(partition) or
                body["pair_dispositions"] != expected_pairs or
                partition_body["class_count"] != class_count or
                len(partition_body["proofs"]) != pair_count):
            raise rejected("release-basis partition changed")
        return exact

    def build_impl(admission, members, artifacts):
        require_callpoints()
        exact_admission = validate_admission(admission)
        validate_admission_with_artifacts(exact_admission, artifacts)
        validate_admission_scope(exact_admission)
        exact_members = tuple(validate_member(member) for member in members)
        for member in exact_members:
            validate_member_with_artifacts(member, artifacts)
        validate_member_scope(exact_members)
        exact_members = tuple(sorted(
            exact_members,
            key=lambda member: member_reference(member)["artifact_id"]))
        admitted = sorted(
            (row["member"] for row in exact_admission["body"][
                "source_members"]), key=lambda row: row["artifact_id"])
        member_refs = [member_reference(member) for member in exact_members]
        if admitted != member_refs:
            raise rejected("release-basis received a different member scope")
        generated = dict(artifacts)
        assignments = []

        def record(document, reference, label):
            raw = canonical_bytes(document)
            prior = generated.get(reference["artifact_id"])
            if prior is not None:
                reference_matches(reference, prior, label)
                if prior != raw:
                    raise rejected(label + " collided with different bytes")
                return
            generated[reference["artifact_id"]] = raw
            assignments.append((copy_exact(reference), raw))

        assurances = []
        supports = []
        assurance_inputs = []
        for member in exact_members:
            for level in ("F", "R"):
                membership = load_document(
                    generated, membership_reference(member, level),
                    RELEASE.validate_membership,
                    "release-basis assurance membership")
                assurance_inputs.append((member, membership, level))
        built_assurances = build_assurance_batch(
            exact_admission, tuple(assurance_inputs))
        if len(built_assurances) != len(assurance_inputs):
            raise rejected("release-basis assurance batch count changed")
        for (member, _membership, level), assurance in zip(
                assurance_inputs, built_assurances):
            reference = assurance_reference(assurance)
            record(assurance, reference, "release-basis assurance")
            assurances.append(assurance)
            supports.append({
                "schema": support_schema,
                "source_member": member_reference(member),
                "category_level": level,
                "membership": copy_exact(
                    membership_reference(member, level)),
                "assurance": reference,
            })
        supports.sort(key=lambda row: (
            row["source_member"]["artifact_id"], row["category_level"]))
        validate_supports(supports)
        r_memberships = [load_document(
            generated, member["body"]["braided_membership"],
            RELEASE.validate_membership, "release-basis R membership")
            for member in exact_members]
        scope = build_scope(r_memberships)
        partition_result = build_partition(scope)
        partition = partition_result["partition"]
        pairs = tuple(partition_result["pair_dispositions"])
        for document, reference in (
                (scope, scope_reference(scope)),
                (partition, partition_reference(partition)),
                *((pair, pair_reference(pair)) for pair in pairs)):
            record(document, reference, "release-basis identity artifact")
        pair_refs = sorted(
            (pair_reference(pair) for pair in pairs),
            key=lambda row: row["artifact_id"])
        body = {
            "schema": root_body_schema,
            "activation": "release-candidate",
            "authority": root_authority,
            "source_admission": admission_reference(exact_admission),
            "source_members": member_refs,
            "supports": supports,
            "selected_scope": scope_reference(scope),
            "partition": partition_reference(partition),
            "pair_dispositions": pair_refs,
            "member_count": len(member_refs),
            "assurance_count": len(supports),
            "class_count": partition["canonical_identity"]["payload"][
                "class_count"],
            "pair_proof_count": len(pair_refs),
            "member_accounting_sha256": digest(member_refs),
            "support_accounting_sha256": digest(supports),
            "pair_accounting_sha256": digest(pair_refs),
            **{field: True for field in true_fields},
            **{field: False for field in false_fields},
        }
        root = {
            "schema": root_schema,
            "canonicalizer": canonicalizer,
            "digest_algorithm": digest_algorithm,
            "root_id": content_id(body),
            "body": body,
        }
        reference = root_reference_impl(root)
        record(root, reference, "release-basis root")
        validate_with_artifacts_impl(root, generated)
        assignments.sort(key=lambda row: row[0]["artifact_id"])
        return {
            "root": root,
            "assurances": tuple(assurances),
            "selected_scope": scope,
            "partition": partition,
            "pair_dispositions": pairs,
            "generated_assignments": tuple(assignments),
            "scientific_authority": False,
            "release_qualification_established": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    def occurrences_impl(document):
        body = validate_root_impl(document)["body"]
        rows = [
            ("source_admission", "admission", body["source_admission"]),
            ("selected_scope", "selected-scope", body["selected_scope"]),
            ("identity_partition", "partition", body["partition"]),
        ]
        rows.extend(
            ("source_member", "member-%08d" % index, reference)
            for index, reference in enumerate(body["source_members"], 1))
        rows.extend(
            ("release_basis_assurance", "assurance-%08d" % index,
             row["assurance"])
            for index, row in enumerate(body["supports"], 1))
        rows.extend(
            ("pair_disposition", "pair-%08d" % index, reference)
            for index, reference in enumerate(body["pair_dispositions"], 1))
        return tuple(dependency_occurrence_type(*row) for row in rows)

    def profile_impl():
        return artifact_profile_type(
            artifact_schema=root_schema,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "lane-neutral-factorized-siblings-a1-release-basis-root-"
                "content-address@v1"),
            dependency_extraction_profile=(
                "lane-neutral-factorized-siblings-a1-release-basis-root-"
                "occurrences@v1"),
            dependency_rules=(
                ("source_admission", (admission_schema,)),
                ("source_member", (common_schema,)),
                ("release_basis_assurance", (assurance_schema,)),
                ("selected_scope", (scope_schema,)),
                ("identity_partition", (partition_schema,)),
                ("pair_disposition", (pair_schema,)),
            ),
            validator=loads_root_impl,
            dependency_extractor=occurrences_impl)

    public.update({
        "validate": validate_root_impl,
        "build": build_impl,
        "reference": root_reference_impl,
        "loads": loads_root_impl,
        "validate_with_artifacts": validate_with_artifacts_impl,
        "occurrences": occurrences_impl,
        "profile": profile_impl,
    })
    return (
        validate_root_impl, build_impl, root_reference_impl, loads_root_impl,
        validate_with_artifacts_impl, occurrences_impl, profile_impl)


(
    validate_factorized_siblings_a1_release_basis_root,
    build_factorized_siblings_a1_release_basis_candidate,
    factorized_siblings_a1_release_basis_root_reference,
    loads_factorized_siblings_a1_release_basis_root,
    validate_factorized_siblings_a1_release_basis_root_with_artifacts,
    factorized_siblings_a1_release_basis_root_occurrences,
    factorized_siblings_a1_release_basis_root_profile,
) = _build_public_api()
del _build_public_api
