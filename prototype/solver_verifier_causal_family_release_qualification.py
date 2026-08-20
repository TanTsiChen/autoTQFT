"""Exact release-basis join for one verified causal scalar family.

This layer performs no solver, category-algebra, or orbit calculation.  It
joins one freshly reopened finite-family package with the already completed
primary identity, independent C6, independent C7, and candidate-admission
executions.  Every presentation must occur exactly once in every input.

The output remints the ADR-0042 mathematical identity and membership for each
exact logical presentation, while computing the common based-ring remint once
after exact equality of every logical N.  It retains one assurance per
presentation and one category class per complete mathematical identity.

This is still an authority-free candidate join.  A later driver must execute
the complete verifier from durable package bytes in a fresh process, publish
the joined closure, and establish the reviewed trust/current-view boundary
before any released record or database write is possible.
"""

import copy
import hashlib
import os

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_causal_family_admission as ADMISSION
import solver_verifier_causal_family_identity as IDENTITY
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_causal_family_independent_c7 as C7
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-family-release-basis@v1-candidate"
ASSURANCE_SCHEMA = (
    "scientific-causal-family-membership-assurance@v1-candidate")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-family-release-basis-join-implementation@v1-candidate")
AUTHORITY = (
    "complete_candidate_family_release_basis_join_"
    "no_fresh_composite_no_current_view_no_writer")
ASSURANCE_AUTHORITY = (
    "complete_candidate_membership_evidence_join_"
    "no_fresh_composite_no_release")

RESULT_PREFIX = "causal-family-release-basis-sha256-"
RESULT_TAG = "autotqft-causal-family-release-basis@v1"
ASSURANCE_PREFIX = "causal-family-membership-assurance-sha256-"
ASSURANCE_TAG = "autotqft-causal-family-membership-assurance@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))

_TRUE_FIELDS = (
    "candidate_release_basis_qualification_established",
    "complete_package_presentation_domain_joined",
    "all_ordinary_local_validity_receipts_proved",
    "all_independent_c6_receipts_proved",
    "all_primary_and_independent_c7_identities_equal",
    "all_candidate_admission_members_bound",
    "complete_spec_v3_logical_roundtrips_checked",
    "complete_n_scalar_multiplicity_free_eligibility_checked",
    "common_based_ring_computed_once_after_exact_n_equality",
    "one_membership_per_presentation",
    "one_category_class_per_complete_mathematical_identity",
    "all_origin_occurrences_retained",
    "fusion_and_braided_membership_profiles_kept_separate",
)

_FALSE_FIELDS = (
    "solver_invoked",
    "category_algebra_recomputed",
    "equivalence_orbit_search_recomputed",
    "independent_c6_recomputed_by_join",
    "independent_c7_recomputed_by_join",
    "fresh_process_composite_assurance_established",
    "complete_execution_source_closure_established",
    "released_roots_established",
    "released_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
)

_ASSURANCE_TRUE_FIELDS = (
    "complete_exact_spec_v3_logical_roundtrip",
    "complete_n_scalar_multiplicity_free_eligibility",
    "ordinary_local_validity_proved",
    "independent_c6_local_validity_proved",
    "primary_complete_identity_established",
    "independent_c7_identity_agreement_established",
    "candidate_admission_established",
    "all_origin_occurrences_retained",
    "exact_f_parentage_established",
    "candidate_release_basis_joined",
)

_ASSURANCE_FALSE_FIELDS = (
    "category_algebra_recomputed_by_join",
    "identity_orbit_recomputed_by_join",
    "fresh_process_composite_assurance_established",
    "released_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
)


class CausalFamilyReleaseQualificationRejected(ValueError):
    """The complete family release-basis join failed closed."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            label + " is not one complete exact identity") from exc
    if not same:
        raise CausalFamilyReleaseQualificationRejected(
            label + " changed exact identity")
    return left


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalFamilyReleaseQualificationRejected(
            label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference["artifact_schema"], label)
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalFamilyReleaseQualificationRejected(
            label + " bytes differ from their exact reference")
    return raw


def _assurance_reference(document):
    validate_assurance(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["assurance_id"], ASSURANCE_SCHEMA, raw)


def _implementation_snapshot():
    with open(__file__, "rb") as handle:
        raw = handle.read()
    reference = CONTRACT.artifact_reference(
        "causal-family-release-basis-join-implementation-sha256-" +
        _sha256(raw), IMPLEMENTATION_SCHEMA, raw, media_type="text/plain")
    return reference, raw


def validate_assurance(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            "family membership assurance is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "assurance_id", "body"} or
            exact["schema"] != ASSURANCE_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyReleaseQualificationRejected(
            "family membership assurance envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "category_level", "source_package",
        "primary_identity_result", "independent_c6_result",
        "independent_c7_result", "candidate_admission_result",
        "join_implementation", "presentation", "logical_presentation",
        "production_spec_v3", "ordinary_receipt",
        "independent_c6_receipt", "independent_fusion_c6_receipt",
        "primary_sp2_identity", "independent_sp2_identity",
        "mathematical_category_identity", "membership_claim",
        "fusion_parent_assurance", "selection_qualification",
        "finite_domain_coverage_receipt", "source_attempt_terminal",
        "origin_artifacts", "quotient_member_index",
        "quotient_orbit_index", "admission_category_ordinal",
        "admission_member_ordinal", *_ASSURANCE_TRUE_FIELDS,
        *_ASSURANCE_FALSE_FIELDS,
    }
    level = body.get("category_level")
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != ASSURANCE_AUTHORITY or
            level not in {"F", "R"} or
            any(body[field] is not True
                for field in _ASSURANCE_TRUE_FIELDS) or
            any(body[field] is not False
                for field in _ASSURANCE_FALSE_FIELDS)):
        raise CausalFamilyReleaseQualificationRejected(
            "family membership assurance crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("primary_identity_result", IDENTITY.SCHEMA),
            ("independent_c6_result", C6.SCHEMA),
            ("independent_c7_result", C7.SCHEMA),
            ("candidate_admission_result", ADMISSION.SCHEMA),
            ("join_implementation", IMPLEMENTATION_SCHEMA),
            ("presentation", (
                "complete-exact-nf-presentation@v1" if level == "F" else
                "complete-exact-nfr-presentation@v1")),
            ("logical_presentation", (
                C7.F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
                C7.R_ARTIFACT.LOGICAL_SCHEMA)),
            ("production_spec_v3", DBS.SPEC_V3),
            ("ordinary_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_c6_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("selection_qualification", PACKAGE.BATCH_ARCHIVE.SELECTION_SCHEMA),
            ("finite_domain_coverage_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("source_attempt_terminal", PACKAGE.ATTEMPT.TERMINAL_SCHEMA)):
        _validate_reference(body[field], schema, "assurance " + field)
    parent_c6 = body["independent_fusion_c6_receipt"]
    parent_assurance = body["fusion_parent_assurance"]
    if level == "F":
        if parent_c6 is not None or parent_assurance is not None:
            raise CausalFamilyReleaseQualificationRejected(
                "F assurance acquired an F parent")
    else:
        _validate_reference(
            parent_c6, CONTRACT.RECEIPT_SCHEMA,
            "R assurance independent F receipt")
        _validate_reference(
            parent_assurance, ASSURANCE_SCHEMA,
            "R assurance F parent assurance")
    try:
        K2.validate_spine_identity(
            body["primary_sp2_identity"], expected_level=level)
        K2.validate_spine_identity(
            body["independent_sp2_identity"], expected_level=level)
        RELEASE.validate_mathematical_identity(
            body["mathematical_category_identity"], expected_level=level)
        RELEASE.validate_membership(body["membership_claim"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            "assurance identity or membership is invalid") from exc
    _same_identity(
        body["primary_sp2_identity"], body["independent_sp2_identity"],
        "assurance primary/independent SP2")
    membership_body = body["membership_claim"]["canonical_identity"][
        "payload"]
    if (
            membership_body["category_level"] != level or
            membership_body["presentation"] !=
                body["logical_presentation"] or
            not CI.compare_identity_for_write(
                membership_body["mathematical_category_identity"],
                body["mathematical_category_identity"])):
        raise CausalFamilyReleaseQualificationRejected(
            "assurance changed its exact membership proposition")
    origins = body["origin_artifacts"]
    if (
            not isinstance(origins, list) or not origins or
            origins != sorted(origins, key=lambda row: row["artifact_id"]) or
            len(origins) != len({row["artifact_id"] for row in origins})):
        raise CausalFamilyReleaseQualificationRejected(
            "assurance origin occurrence set is incomplete or repeated")
    for reference in origins:
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError,
                jsonschema.ValidationError) as exc:
            raise CausalFamilyReleaseQualificationRejected(
                "assurance origin is not an exact artifact") from exc
    for field in (
            "quotient_member_index", "quotient_orbit_index",
            "admission_category_ordinal", "admission_member_ordinal"):
        value = body[field]
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise CausalFamilyReleaseQualificationRejected(
                "assurance index accounting is invalid")
    if exact["assurance_id"] != _content_id(
            ASSURANCE_PREFIX, ASSURANCE_TAG, body):
        raise CausalFamilyReleaseQualificationRejected(
            "family membership assurance address changed")
    return exact


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "qualification_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "source_lane", "source_package",
        "primary_identity_result", "independent_c6_result",
        "independent_c7_result", "candidate_admission_result",
        "join_implementation", "assurances", "membership_documents",
        "category_classes",
        "presentation_count", "membership_count", "assurance_count",
        "category_class_count", "fusion_category_class_count",
        "braided_category_class_count", "origin_occurrence_count",
        *_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis result crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("primary_identity_result", IDENTITY.SCHEMA),
            ("independent_c6_result", C6.SCHEMA),
            ("independent_c7_result", C7.SCHEMA),
            ("candidate_admission_result", ADMISSION.SCHEMA),
            ("join_implementation", IMPLEMENTATION_SCHEMA)):
        _validate_reference(body[field], schema, "qualification " + field)
    assurances = body["assurances"]
    memberships = body["membership_documents"]
    categories = body["category_classes"]
    if (
            not isinstance(assurances, list) or not assurances or
            not isinstance(memberships, list) or not memberships or
            not isinstance(categories, list) or not categories):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis retained an empty evidence domain")
    assurance_by_membership = {}
    assurance_ids = set()
    presentation_ids = []
    origin_count = 0
    for assurance in assurances:
        validate_assurance(assurance)
        assurance_body = assurance["body"]
        membership_ref = RELEASE.membership_reference(
            assurance_body["membership_claim"])
        membership_id = membership_ref["artifact_id"]
        if membership_id in assurance_by_membership:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis repeats one membership assurance")
        assurance_id = assurance["assurance_id"]
        if assurance_id in assurance_ids:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis repeats one assurance identity")
        assurance_ids.add(assurance_id)
        assurance_by_membership[membership_id] = assurance
        presentation_ids.append(
            assurance_body["presentation"]["artifact_id"])
        origin_count += len(assurance_body["origin_artifacts"])
    if len(presentation_ids) != len(set(presentation_ids)):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis repeats one presentation")
    if assurances != sorted(
            assurances,
            key=lambda row: row["body"]["presentation"]["artifact_id"]):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis assurances are not canonical")
    membership_by_id = {}
    for membership in memberships:
        try:
            RELEASE.validate_membership(membership)
            reference = RELEASE.membership_reference(membership)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis membership is invalid") from exc
        artifact_id = reference["artifact_id"]
        if artifact_id in membership_by_id:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis repeats one membership document")
        membership_by_id[artifact_id] = membership
    if memberships != sorted(
            memberships,
            key=lambda row: RELEASE.membership_reference(row)["artifact_id"]):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis memberships are not canonical")
    if set(membership_by_id) != set(assurance_by_membership):
        raise CausalFamilyReleaseQualificationRejected(
            "membership and assurance domains differ")
    assurance_by_id = {}
    source_fields = (
        "source_package", "primary_identity_result",
        "independent_c6_result", "independent_c7_result",
        "candidate_admission_result", "join_implementation")
    for membership_id, assurance in assurance_by_membership.items():
        assurance_body = assurance["body"]
        membership = membership_by_id[membership_id]
        if (
                RELEASE.membership_reference(
                    assurance_body["membership_claim"]) !=
                    RELEASE.membership_reference(membership) or
                CI.canonical_bytes(assurance_body["membership_claim"]) !=
                    CI.canonical_bytes(membership) or
                any(assurance_body[field] != body[field]
                    for field in source_fields)):
            raise CausalFamilyReleaseQualificationRejected(
                "family assurance changed its membership or source roots")
        assurance_reference = _assurance_reference(assurance)
        assurance_id = assurance_reference["artifact_id"]
        if assurance_id in assurance_by_id:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis repeats an assurance reference")
        assurance_by_id[assurance_id] = assurance
    for membership_id, assurance in assurance_by_membership.items():
        assurance_body = assurance["body"]
        membership_body = membership_by_id[membership_id][
            "canonical_identity"]["payload"]
        parent_membership_ref = membership_body["fusion_parent_membership"]
        parent_assurance_ref = assurance_body["fusion_parent_assurance"]
        if assurance_body["category_level"] == "F":
            if parent_membership_ref is not None or parent_assurance_ref is not None:
                raise CausalFamilyReleaseQualificationRejected(
                    "F family membership acquired a parent")
            continue
        parent_assurance = assurance_by_id.get(
            parent_assurance_ref["artifact_id"])
        if parent_assurance is None:
            raise CausalFamilyReleaseQualificationRejected(
                "R family assurance names an absent F assurance")
        parent_body = parent_assurance["body"]
        if (
                parent_body["category_level"] != "F" or
                RELEASE.membership_reference(
                    parent_body["membership_claim"]) != parent_membership_ref or
                assurance_body["independent_fusion_c6_receipt"] !=
                    parent_body["independent_c6_receipt"]):
            raise CausalFamilyReleaseQualificationRejected(
                "R family assurance changed its exact F evidence parent")
    class_members = []
    class_keys = set()
    levels = {"F": 0, "R": 0}
    for category in categories:
        if (
                not isinstance(category, dict) or
                set(category) != {
                    "level", "mathematical_category_identity",
                    "qualified_members",
                    "presentation_count", "origin_occurrence_count"} or
                category["level"] not in levels or
                not isinstance(category["qualified_members"], list) or
                not category["qualified_members"]):
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis category class changed")
        level = category["level"]
        try:
            RELEASE.validate_mathematical_identity(
                category["mathematical_category_identity"],
                expected_level=level)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyReleaseQualificationRejected(
                "family category class identity is invalid") from exc
        class_key = (level, category["mathematical_category_identity"]["id"])
        if class_key in class_keys:
            raise CausalFamilyReleaseQualificationRejected(
                "family release-basis repeats a mathematical category class")
        class_keys.add(class_key)
        qualified = category["qualified_members"]
        if any(
                not isinstance(row, dict) or
                set(row) != {"membership_claim", "assurance_claim"}
                for row in qualified):
            raise CausalFamilyReleaseQualificationRejected(
                "family category class binding changed")
        membership_ids = [
            row["membership_claim"]["artifact_id"] for row in qualified]
        class_assurance_ids = [
            row["assurance_claim"]["artifact_id"] for row in qualified]
        if (
                membership_ids != sorted(membership_ids) or
                len(membership_ids) != len(set(membership_ids)) or
                len(class_assurance_ids) != len(set(class_assurance_ids)) or
                len(membership_ids) != len(class_assurance_ids)):
            raise CausalFamilyReleaseQualificationRejected(
                "family category class evidence accounting changed")
        class_origin_count = 0
        for binding in qualified:
            membership_ref = binding["membership_claim"]
            assurance_ref = binding["assurance_claim"]
            _validate_reference(
                membership_ref, RELEASE.MEMBERSHIP_SCHEMA,
                "category class membership")
            _validate_reference(
                assurance_ref, ASSURANCE_SCHEMA,
                "category class assurance")
            membership = membership_by_id.get(membership_ref["artifact_id"])
            assurance = assurance_by_membership.get(
                membership_ref["artifact_id"])
            if (
                    membership is None or assurance is None or
                    _assurance_reference(assurance) != assurance_ref):
                raise CausalFamilyReleaseQualificationRejected(
                    "family category class names absent evidence")
            membership_body = membership["canonical_identity"]["payload"]
            if (
                    membership_body["category_level"] != level or
                    not CI.compare_identity_for_write(
                        membership_body["mathematical_category_identity"],
                        category["mathematical_category_identity"])):
                raise CausalFamilyReleaseQualificationRejected(
                    "family category class changed mathematical identity")
            class_origin_count += len(
                assurance["body"]["origin_artifacts"])
            class_members.append(membership_ref["artifact_id"])
        if (
                category["presentation_count"] != len(membership_ids) or
                category["origin_occurrence_count"] != class_origin_count):
            raise CausalFamilyReleaseQualificationRejected(
                "family category class counts changed")
        levels[level] += 1
    if categories != sorted(
            categories,
            key=lambda row: (
                row["level"],
                row["mathematical_category_identity"]["id"])):
        raise CausalFamilyReleaseQualificationRejected(
            "family mathematical category classes are not canonical")
    if (
            len(class_members) != len(set(class_members)) or
            set(class_members) != set(membership_by_id)):
        raise CausalFamilyReleaseQualificationRejected(
            "family category classes do not partition memberships")
    integer_fields = (
        "presentation_count", "membership_count", "assurance_count",
        "category_class_count", "fusion_category_class_count",
        "braided_category_class_count", "origin_occurrence_count")
    if any(
            not isinstance(body[field], int) or isinstance(body[field], bool)
            or body[field] < 0 for field in integer_fields):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis counts are invalid")
    if (
            body["presentation_count"] != len(presentation_ids) or
            body["membership_count"] != len(memberships) or
            body["assurance_count"] != len(assurances) or
            body["category_class_count"] != len(categories) or
            body["fusion_category_class_count"] != levels["F"] or
            body["braided_category_class_count"] != levels["R"] or
            body["origin_occurrence_count"] != origin_count):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis aggregate accounting changed")
    if exact["qualification_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalFamilyReleaseQualificationRejected(
            "family release-basis result address changed")
    return exact


def _load_exact_document(execution, reference, label):
    try:
        raw = execution.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            label + " is absent from its execution closure") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalFamilyReleaseQualificationRejected(
            label + " bytes are not canonical")
    return document, raw


def _package_inventory(resolved_package):
    package = resolved_package.document
    rows = {}
    for family in package["body"]["families"]:
        level = "F" if family["family_kind"] == "fusion" else "R"
        parent = _copy_exact(family["parent_fusion_presentation"])
        for member in family["presentations"]:
            presentation = member["presentation"]
            presentation_id = presentation["artifact_id"]
            if presentation_id in rows:
                raise CausalFamilyReleaseQualificationRejected(
                    "source package repeats one presentation")
            raw = resolved_package.artifact_bytes(presentation_id)
            _reference_matches_raw(
                presentation, raw, "source package presentation")
            try:
                spec = CI.loads_exact_json(raw.decode("utf-8"))
                DBS.validate_spec_v3(spec)
            except (TypeError, UnicodeDecodeError, ValueError,
                    jsonschema.ValidationError) as exc:
                raise CausalFamilyReleaseQualificationRejected(
                    "source package presentation is not exact spec@v3") \
                    from exc
            if CI.canonical_bytes(spec) != raw:
                raise CausalFamilyReleaseQualificationRejected(
                    "source package spec@v3 bytes are not canonical")
            if (
                    spec["indexing"] != "scalar@v1" or
                    spec["multiplicity_free"] is not True or
                    spec["unrecognised"] != [] or
                    any(row[3] not in {0, 1} for row in spec["N"])):
                raise CausalFamilyReleaseQualificationRejected(
                    "release basis requires complete scalar multiplicity-free N")
            rows[presentation_id] = {
                "level": level,
                "presentation": _copy_exact(presentation),
                "parent_fusion_presentation": parent,
                "spec": spec,
                "spec_raw": raw,
                "ordinary_receipt": _copy_exact(
                    member["verification_receipt"]),
                "selection_qualification": _copy_exact(
                    member["selection_qualification"]),
                "origin_artifacts": _copy_exact(member["origin_artifacts"]),
                "source_attempt_terminal": _copy_exact(
                    family["attempt_terminal"]),
                "finite_domain_coverage_receipt": _copy_exact(
                    family["coverage_receipt"]),
            }
    if not rows:
        raise CausalFamilyReleaseQualificationRejected(
            "source package has no presentations")
    return package, rows


def _row_maps(identity_result, c6_result, c7_result, admission_result):
    def indexed(fusion, braided):
        result = {}
        for level, values in (("F", fusion), ("R", braided)):
            for row in values:
                presentation_id = row["presentation"]["artifact_id"]
                if presentation_id in result:
                    raise CausalFamilyReleaseQualificationRejected(
                        "one family result repeats a presentation")
                result[presentation_id] = (level, row)
        return result

    identity = indexed(
        identity_result["body"]["fusion_presentations"],
        identity_result["body"]["braided_presentations"])
    c6 = indexed(
        c6_result["body"]["fusion_replays"],
        c6_result["body"]["braided_replays"])
    c7 = indexed(
        c7_result["body"]["fusion_replays"],
        c7_result["body"]["braided_replays"])
    admission = {}
    for category_ordinal, category in enumerate(
            admission_result["body"]["categories"], 1):
        for member_ordinal, member in enumerate(
                category["presentations"], 1):
            presentation_id = member["presentation"]["artifact_id"]
            if presentation_id in admission:
                raise CausalFamilyReleaseQualificationRejected(
                    "candidate admission repeats a presentation")
            admission[presentation_id] = (
                category["level"], category, member,
                category_ordinal, member_ordinal)
    return identity, c6, c7, admission


def _remint_memberships(package_rows, c7_rows, c7_execution):
    prepared = {}
    common_n = None
    for presentation_id in sorted(package_rows):
        source = package_rows[presentation_id]
        level, c7_row = c7_rows[presentation_id]
        logical_ref = c7_row["logical_presentation"]
        logical, _raw = _load_exact_document(
            c7_execution, logical_ref,
            level + " independent C7 logical presentation")
        try:
            n_logical, _f_logical = RELEASE._validate_spec_logical_roundtrip(
                source["spec"], logical, level)
        except (KeyError, TypeError, ValueError,
                jsonschema.ValidationError) as exc:
            raise CausalFamilyReleaseQualificationRejected(
                "spec@v3-to-logical release remint failed") from exc
        if common_n is None:
            common_n = n_logical
        else:
            _same_identity(
                n_logical, common_n,
                "family release remint common logical N")
        prepared[presentation_id] = {
            "level": level,
            "logical": logical,
            "logical_reference": _copy_exact(logical_ref),
            "sp2": _copy_exact(c7_row["independent_category_identity"]),
        }
    try:
        common_based_ring = RELEASE._based_ring_from_complete_n(common_n)
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise CausalFamilyReleaseQualificationRejected(
            "family release remint could not construct the common based ring") \
            from exc

    mathematical = {}
    memberships = {}
    for level in ("F", "R"):
        for presentation_id in sorted(prepared):
            row = prepared[presentation_id]
            if row["level"] != level:
                continue
            sp2 = row["sp2"]
            try:
                K2.validate_spine_identity(sp2, expected_level=level)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyReleaseQualificationRejected(
                    "family release remint received an invalid SP2") from exc
            _same_identity(
                sp2["payload"]["based_ring_identity"], common_based_ring,
                "family release remint SP2/common based ring")
            source = package_rows[presentation_id]
            if level == "F":
                parent_math = None
                parent_membership = None
            else:
                parent_id = source["parent_fusion_presentation"][
                    "artifact_id"]
                try:
                    parent_math = mathematical[parent_id]
                    parent_membership = memberships[parent_id]
                except KeyError as exc:
                    raise CausalFamilyReleaseQualificationRejected(
                        "R release remint lacks its exact F parent") from exc
                expected_parent = RELEASE._expected_f_math_from_r_payload(
                    sp2["payload"])
                _same_identity(
                    parent_math, expected_parent,
                    "R release remint mathematical F projection")
            body = RELEASE._math_body(
                level, sp2["payload"], parent_math)
            identity = RELEASE._mint("math_" + level.lower(), body)
            RELEASE.validate_mathematical_identity(
                identity, expected_level=level)
            membership = RELEASE.build_membership_candidate(
                identity, row["logical_reference"],
                fusion_parent=parent_membership)
            mathematical[presentation_id] = identity
            memberships[presentation_id] = membership
    return prepared, mathematical, memberships


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "family release-basis artifact")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "family release-basis artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


class CausalFamilyReleaseQualificationExecution:
    """Process-local authority-free release-basis result and evidence."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalFamilyReleaseQualificationRejected(
                "family release qualification lacks its exact factory")
        validated = validate_result(result)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(validated))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("family release qualification is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("family release qualification is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("family release qualification is process-local")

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
            raise CausalFamilyReleaseQualificationRejected(
                "artifact is outside this family release qualification") \
                from exc


def execute_family_release_basis_qualification(
        resolved_package, identity_execution, c6_execution, c7_execution,
        admission_execution):
    """Join one complete positive scalar family without rerunning mathematics."""
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalFiniteFamilyPackage):
        raise CausalFamilyReleaseQualificationRejected(
            "family release qualification requires a reopened package")
    for execution, expected, label in (
            (identity_execution, IDENTITY.CausalFamilyIdentityExecution,
             "primary identity"),
            (c6_execution, C6.CausalFamilyIndependentC6Execution,
             "independent C6"),
            (c7_execution, C7.CausalFamilyIndependentC7Execution,
             "independent C7"),
            (admission_execution, ADMISSION.CausalFamilyAdmissionExecution,
             "candidate admission")):
        if not isinstance(execution, expected):
            raise CausalFamilyReleaseQualificationRejected(
                "family release qualification requires the exact " + label +
                " capability")

    package, package_rows = _package_inventory(resolved_package)
    package_raw = CI.canonical_bytes(package)
    package_ref = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    identity_result = identity_execution.result
    c6_result = c6_execution.result
    c7_result = c7_execution.result
    admission_result = admission_execution.result
    identity_ref = IDENTITY.result_reference(identity_result)
    c6_ref = C6.result_reference(c6_result)
    c7_ref = C7.result_reference(c7_result)
    admission_ref = ADMISSION.result_reference(admission_result)
    if (
            identity_result["body"]["source_package"] != package_ref or
            c6_result["body"]["source_package"] != package_ref or
            c7_result["body"]["source_package"] != package_ref or
            admission_result["body"]["source_package"] != package_ref or
            c7_result["body"]["primary_identity_result"] != identity_ref or
            admission_result["body"]["identity_consistency_result"] !=
                identity_ref):
        raise CausalFamilyReleaseQualificationRejected(
            "family release inputs do not share one exact package/identity")
    for execution, reference, label in (
            (identity_execution, identity_ref, "primary identity result"),
            (c6_execution, c6_ref, "independent C6 result"),
            (c7_execution, c7_ref, "independent C7 result"),
            (admission_execution, admission_ref, "candidate admission result")):
        _load_exact_document(execution, reference, label)
        try:
            upstream_package_raw = execution.artifact_bytes(
                package_ref["artifact_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyReleaseQualificationRejected(
                label + " omitted the source package") from exc
        if upstream_package_raw != package_raw:
            raise CausalFamilyReleaseQualificationRejected(
                label + " changed the source package bytes")
    if (
            c6_result["body"]["independent_c6_assurance_established"] is not
                True or
            c6_result["body"]["all_presentations_independently_proved"] is not
                True or
            c7_result["body"]["independent_c7_assurance_established"] is not
                True or
            admission_result["body"]["candidate_admission_established"] is not
                True):
        raise CausalFamilyReleaseQualificationRejected(
            "family release basis contains a non-positive prerequisite")

    identity_rows, c6_rows, c7_rows, admission_rows = _row_maps(
        identity_result, c6_result, c7_result, admission_result)
    domain = set(package_rows)
    if any(set(rows) != domain for rows in (
            identity_rows, c6_rows, c7_rows, admission_rows)):
        raise CausalFamilyReleaseQualificationRejected(
            "family release prerequisite presentation domains differ")
    prepared, mathematical, memberships = _remint_memberships(
        package_rows, c7_rows, c7_execution)
    implementation_ref, implementation_raw = _implementation_snapshot()

    assurance_by_presentation = {}
    for level in ("F", "R"):
        for presentation_id in sorted(domain):
            source = package_rows[presentation_id]
            if source["level"] != level:
                continue
            identity_level, identity_row = identity_rows[presentation_id]
            c6_level, c6_row = c6_rows[presentation_id]
            c7_level, c7_row = c7_rows[presentation_id]
            (admission_level, admission_category, admission_member,
             category_ordinal, member_ordinal) = admission_rows[presentation_id]
            if {identity_level, c6_level, c7_level, admission_level} != {
                    level}:
                raise CausalFamilyReleaseQualificationRejected(
                    "family release prerequisite levels differ")
            presentation = source["presentation"]
            ordinary_ref = source["ordinary_receipt"]
            if (
                    identity_row["presentation"] != presentation or
                    c6_row["presentation"] != presentation or
                    c7_row["presentation"] != presentation or
                    admission_member["presentation"] != presentation or
                    identity_row["verification_receipt"] != ordinary_ref or
                    c6_row["ordinary_receipt"] != ordinary_ref or
                    admission_member["verification_receipt"] != ordinary_ref or
                    admission_member["selection_qualification"] !=
                        source["selection_qualification"] or
                    admission_member["finite_domain_coverage_receipt"] !=
                        source["finite_domain_coverage_receipt"] or
                    admission_member["source_attempt_terminal"] !=
                        source["source_attempt_terminal"] or
                    admission_member["origin_artifacts"] !=
                        source["origin_artifacts"]):
                raise CausalFamilyReleaseQualificationRejected(
                    "family release prerequisite changed package evidence")
            for row in (identity_row, c6_row, c7_row, admission_member):
                parent = row.get("parent_fusion_presentation")
                if parent != source["parent_fusion_presentation"]:
                    raise CausalFamilyReleaseQualificationRejected(
                        "family release prerequisite changed F parentage")
            primary_sp2 = identity_row["category_identity"]
            _same_identity(
                c7_row["primary_category_identity"], primary_sp2,
                "family release C7/primary SP2")
            _same_identity(
                c7_row["independent_category_identity"], primary_sp2,
                "family release independent/primary SP2")
            _same_identity(
                admission_category["category_identity"], primary_sp2,
                "family release admission/primary SP2")
            _same_identity(
                prepared[presentation_id]["sp2"], primary_sp2,
                "family release remint/primary SP2")

            ordinary, _raw = _load_exact_document(
                identity_execution, ordinary_ref,
                level + " ordinary local-validity receipt")
            independent_ref = c6_row["independent_receipt"]
            independent, _raw = _load_exact_document(
                c6_execution, independent_ref,
                level + " independent C6 receipt")
            try:
                CONTRACT.validate_verification_receipt(ordinary)
                CONTRACT.validate_verification_receipt(independent)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyReleaseQualificationRejected(
                    "family release local-validity receipt is invalid") from exc
            if (
                    ordinary["body"]["subject"] != presentation or
                    ordinary["body"]["outcome"] != "PROVED" or
                    independent["body"]["subject"] != presentation or
                    independent["body"]["outcome"] != "PROVED" or
                    independent["body"]["verifier_role"] !=
                        "independent_exact_replay" or
                    independent["body"]["parent_receipt_ids"] != [
                        ordinary["receipt_id"]]):
                raise CausalFamilyReleaseQualificationRejected(
                    "family release local-validity evidence is not complete")
            parent_c6 = None
            parent_assurance = None
            if level == "R":
                parent_id = source["parent_fusion_presentation"]["artifact_id"]
                parent_c6 = c6_rows[parent_id][1]["independent_receipt"]
                if c6_row["independent_fusion_receipt"] != parent_c6:
                    raise CausalFamilyReleaseQualificationRejected(
                        "R assurance changed its independent F receipt")
                parent_assurance = _assurance_reference(
                    assurance_by_presentation[parent_id])
            spec_ref = RELEASE.production_spec_reference(source["spec_raw"])
            assurance_body = {
                "activation": "scientific-milestone-candidate",
                "authority": ASSURANCE_AUTHORITY,
                "category_level": level,
                "source_package": package_ref,
                "primary_identity_result": identity_ref,
                "independent_c6_result": c6_ref,
                "independent_c7_result": c7_ref,
                "candidate_admission_result": admission_ref,
                "join_implementation": implementation_ref,
                "presentation": _copy_exact(presentation),
                "logical_presentation": _copy_exact(
                    prepared[presentation_id]["logical_reference"]),
                "production_spec_v3": spec_ref,
                "ordinary_receipt": _copy_exact(ordinary_ref),
                "independent_c6_receipt": _copy_exact(independent_ref),
                "independent_fusion_c6_receipt": _copy_exact(parent_c6),
                "primary_sp2_identity": _copy_exact(primary_sp2),
                "independent_sp2_identity": _copy_exact(
                    c7_row["independent_category_identity"]),
                "mathematical_category_identity": _copy_exact(
                    mathematical[presentation_id]),
                "membership_claim": _copy_exact(memberships[presentation_id]),
                "fusion_parent_assurance": parent_assurance,
                "selection_qualification": _copy_exact(
                    source["selection_qualification"]),
                "finite_domain_coverage_receipt": _copy_exact(
                    source["finite_domain_coverage_receipt"]),
                "source_attempt_terminal": _copy_exact(
                    source["source_attempt_terminal"]),
                "origin_artifacts": _copy_exact(source["origin_artifacts"]),
                "quotient_member_index": identity_row[
                    "quotient_member_index"],
                "quotient_orbit_index": identity_row[
                    "quotient_orbit_index"],
                "admission_category_ordinal": category_ordinal,
                "admission_member_ordinal": member_ordinal,
                **{field: True for field in _ASSURANCE_TRUE_FIELDS},
                **{field: False for field in _ASSURANCE_FALSE_FIELDS},
            }
            assurance = {
                "schema": ASSURANCE_SCHEMA,
                "canonicalizer": CONTRACT.CANONICALIZER,
                "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
                "assurance_id": _content_id(
                    ASSURANCE_PREFIX, ASSURANCE_TAG, assurance_body),
                "body": assurance_body,
            }
            validate_assurance(assurance)
            assurance_by_presentation[presentation_id] = assurance

    grouped = {}
    for presentation_id in sorted(domain):
        source = package_rows[presentation_id]
        level = source["level"]
        identity = mathematical[presentation_id]
        key = (level, identity["id"])
        value = grouped.get(key)
        if value is None:
            value = {
                "level": level,
                "mathematical_category_identity": _copy_exact(identity),
                "qualified_members": [],
                "presentation_count": 0,
                "origin_occurrence_count": 0,
            }
            grouped[key] = value
        else:
            _same_identity(
                value["mathematical_category_identity"], identity,
                "family release equal-address category class")
        membership_ref = RELEASE.membership_reference(
            memberships[presentation_id])
        assurance_ref = _assurance_reference(
            assurance_by_presentation[presentation_id])
        value["qualified_members"].append({
            "membership_claim": membership_ref,
            "assurance_claim": assurance_ref,
        })
        value["presentation_count"] += 1
        value["origin_occurrence_count"] += len(
            source["origin_artifacts"])
    categories = list(grouped.values())
    for category in categories:
        category["qualified_members"].sort(
            key=lambda row: row["membership_claim"]["artifact_id"])
    categories.sort(key=lambda row: (
        row["level"], row["mathematical_category_identity"]["id"]))

    assurances = [
        assurance_by_presentation[presentation_id]
        for presentation_id in sorted(domain)]
    membership_documents = sorted(
        memberships.values(),
        key=lambda document: RELEASE.membership_reference(document)[
            "artifact_id"])
    origin_count = sum(
        len(package_rows[presentation_id]["origin_artifacts"])
        for presentation_id in domain)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": package["body"]["source_lane"],
        "source_package": package_ref,
        "primary_identity_result": identity_ref,
        "independent_c6_result": c6_ref,
        "independent_c7_result": c7_ref,
        "candidate_admission_result": admission_ref,
        "join_implementation": implementation_ref,
        "assurances": assurances,
        "membership_documents": membership_documents,
        "category_classes": categories,
        "presentation_count": len(domain),
        "membership_count": len(membership_documents),
        "assurance_count": len(assurances),
        "category_class_count": len(categories),
        "fusion_category_class_count": sum(
            row["level"] == "F" for row in categories),
        "braided_category_class_count": sum(
            row["level"] == "R" for row in categories),
        "origin_occurrence_count": origin_count,
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "qualification_id": _content_id(
            RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    validate_result(result)

    artifacts = {}
    for execution in (
            identity_execution, c6_execution, c7_execution,
            admission_execution):
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            prior = artifacts.get(artifact_id)
            if prior is not None and prior != raw:
                raise CI.IdentityCollisionError(
                    "upstream family evidence has an unequal-byte collision")
            artifacts[artifact_id] = raw
    _put_artifact(artifacts, implementation_ref, implementation_raw)
    for presentation_id in sorted(domain):
        spec_ref = RELEASE.production_spec_reference(
            package_rows[presentation_id]["spec_raw"])
        _put_artifact(
            artifacts, spec_ref, package_rows[presentation_id]["spec_raw"])
        membership = memberships[presentation_id]
        _put_artifact(
            artifacts, RELEASE.membership_reference(membership),
            CI.canonical_bytes(membership))
        assurance = assurance_by_presentation[presentation_id]
        _put_artifact(
            artifacts, _assurance_reference(assurance),
            CI.canonical_bytes(assurance))
    result_raw = CI.canonical_bytes(result)
    result_ref = CONTRACT.artifact_reference(
        result["qualification_id"], SCHEMA, result_raw)
    _put_artifact(artifacts, result_ref, result_raw)
    return CausalFamilyReleaseQualificationExecution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)


def result_reference(document):
    validated = validate_result(document)
    raw = CI.canonical_bytes(validated)
    return CONTRACT.artifact_reference(
        validated["qualification_id"], SCHEMA, raw)
