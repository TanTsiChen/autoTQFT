"""Candidate admission and exact-identity grouping for one causal family.

This is a light, non-algebraic bridge.  It consumes a freshly reopened
finite-family package and the process-local family SP2/quotient-consistency
execution derived from that exact package.  Every packaged presentation,
positive object receipt, selection, and origin occurrence is retained while
presentations are grouped into one candidate category record per complete
SP2 identity.

The result is not a current-database lookup, release, writer transaction, or
scientific census.  It cannot make an unbounded completeness claim and does
not recompute validity, equivalence, identity, or finite-domain coverage.
"""

import hashlib

import canonical_identity as CI
import kb_identity_v2 as K2
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_family_identity as IDENTITY
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


SCHEMA = "scientific-causal-family-category-admission@v1-candidate"
AUTHORITY = (
    "candidate_category_admission_grouped_by_complete_sp2_"
    "no_current_view_no_writer")
RESULT_PREFIX = "causal-family-category-admission-sha256-"
RESULT_TAG = "autotqft-causal-family-category-admission@v1"

_TRUE_FIELDS = (
    "candidate_admission_established",
    "all_packaged_presentations_admitted",
    "unique_category_record_per_complete_sp2",
    "quotient_identity_consistency_required",
    "exact_parent_projection_required",
    "every_presentation_retained",
    "every_positive_object_receipt_retained",
    "every_origin_occurrence_retained",
)

_FALSE_FIELDS = (
    "category_algebra_recomputed",
    "finite_domain_coverage_recomputed",
    "equivalence_recomputed",
    "identity_recomputed",
    "unbounded_completeness_claimed",
    "current_view_membership_established",
    "released_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
)

_CATEGORY_FIELDS = {
    "level", "category_identity", "equivalence_ruleset",
    "parent_fusion_category_identity", "quotient_orbit_index",
    "presentations", "presentation_count", "origin_occurrence_count",
}

_MEMBER_FIELDS = {
    "presentation", "parent_fusion_presentation", "verification_receipt",
    "selection_qualification", "origin_artifacts", "source_attempt_id",
    "source_terminal_manifest_id", "source_attempt_terminal",
    "finite_domain_coverage_receipt", "quotient_member_index",
}


class CausalFamilyAdmissionRejected(ValueError):
    """The exact admission/grouping contract failed closed."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return RESULT_PREFIX + _sha256(CI.canonical_bytes([RESULT_TAG, body]))


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            label + " is not one complete exact identity") from exc
    if not same:
        raise CausalFamilyAdmissionRejected(label + " changed exact identity")
    return left


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalFamilyAdmissionRejected(label + " changed profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference.get("artifact_schema"), label)
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            label + " cannot be reconstructed") from exc
    if expected != reference:
        raise CausalFamilyAdmissionRejected(
            label + " bytes differ from their exact reference")
    return raw


def _reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["admission_id"], SCHEMA, raw)


def _category_sort_key(row):
    return (0 if row["level"] == "F" else 1,
            row["category_identity"]["id"])


def _validate_member(member, level):
    if not isinstance(member, dict) or set(member) != _MEMBER_FIELDS:
        raise CausalFamilyAdmissionRejected(
            "candidate category member fields changed")
    presentation_schema = (
        ADAPTER.FUSION_PRESENTATION_PROFILE if level == "F" else
        ADAPTER.BRAIDED_PRESENTATION_PROFILE)
    _validate_reference(
        member["presentation"], presentation_schema,
        "candidate category presentation")
    _validate_reference(
        member["verification_receipt"], CONTRACT.RECEIPT_SCHEMA,
        "candidate category object receipt")
    _validate_reference(
        member["selection_qualification"], BATCH_ARCHIVE.SELECTION_SCHEMA,
        "candidate category selection")
    _validate_reference(
        member["source_attempt_terminal"], ATTEMPT.TERMINAL_SCHEMA,
        "candidate category attempt terminal")
    _validate_reference(
        member["finite_domain_coverage_receipt"], CONTRACT.RECEIPT_SCHEMA,
        "candidate category finite-domain coverage")
    parent = member["parent_fusion_presentation"]
    if level == "F":
        if parent is not None:
            raise CausalFamilyAdmissionRejected(
                "fusion candidate member acquired an F parent")
    else:
        _validate_reference(
            parent, ADAPTER.FUSION_PRESENTATION_PROFILE,
            "braided candidate member F parent")
    origins = member["origin_artifacts"]
    if (
            not isinstance(origins, list) or not origins or
            origins != sorted(origins, key=lambda row: row["artifact_id"]) or
            len(origins) != len({row["artifact_id"] for row in origins})):
        raise CausalFamilyAdmissionRejected(
            "candidate category origin owner set changed")
    for origin in origins:
        _validate_reference(
            origin, ADAPTER.ORIGIN_SCHEMA, "candidate category origin")
    for field, prefix in (
            ("source_attempt_id", "causal-category-attempt-sha256-"),
            ("source_terminal_manifest_id",
             "closed-artifact-closure-manifest-sha256-")):
        value = member[field]
        if (
                not isinstance(value, str) or not value.startswith(prefix) or
                len(value) != len(prefix) + 64 or
                any(character not in "0123456789abcdef"
                    for character in value[len(prefix):])):
            raise CausalFamilyAdmissionRejected(
                "candidate category source locator changed")
    index = member["quotient_member_index"]
    if (
            not isinstance(index, int) or isinstance(index, bool) or
            index < 1):
        raise CausalFamilyAdmissionRejected(
            "candidate category quotient member index is invalid")
    return member


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            "candidate family admission is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "admission_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyAdmissionRejected(
            "candidate family admission fields changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "source_lane", "source_package",
        "identity_consistency_result", "terminal_domain_accounting_receipt",
        "categories", "category_count", "fusion_category_count",
        "braided_category_count", "presentation_count",
        "origin_occurrence_count", "source_family_count",
        "source_empty_family_count", *_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFamilyAdmissionRejected(
            "candidate family admission crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("identity_consistency_result", IDENTITY.SCHEMA),
            ("terminal_domain_accounting_receipt", CONTRACT.RECEIPT_SCHEMA)):
        _validate_reference(body[field], schema, "candidate admission " + field)
    categories = body["categories"]
    if (
            not isinstance(categories, list) or not categories or
            categories != sorted(categories, key=_category_sort_key) or
            any(not isinstance(row, dict) or set(row) != _CATEGORY_FIELDS
                for row in categories)):
        raise CausalFamilyAdmissionRejected(
            "candidate category records are not canonical")
    category_ids = [row["category_identity"]["id"] for row in categories]
    if len(category_ids) != len(set(category_ids)):
        raise CausalFamilyAdmissionRejected(
            "candidate admission repeats one complete SP2 category")

    fusion_identities = {}
    all_members = []
    origin_occurrences = 0
    level_counts = {"F": 0, "R": 0}
    level_orbits = {"F": set(), "R": set()}
    level_member_indices = {"F": set(), "R": set()}
    for category in categories:
        level = category["level"]
        if level not in level_counts:
            raise CausalFamilyAdmissionRejected(
                "candidate category has an unsupported level")
        level_counts[level] += 1
        expected_ruleset = K2.SPINE_RULESETS[level]
        if category["equivalence_ruleset"] != expected_ruleset:
            raise CausalFamilyAdmissionRejected(
                "candidate category equivalence profile changed")
        try:
            K2.validate_spine_identity(
                category["category_identity"], expected_level=level)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyAdmissionRejected(
                "candidate category lacks a complete SP2 identity") from exc
        parent_identity = category["parent_fusion_category_identity"]
        if level == "F":
            if parent_identity is not None:
                raise CausalFamilyAdmissionRejected(
                    "fusion category record acquired an F parent")
            fusion_identities[category["category_identity"]["id"]] = (
                category["category_identity"])
        else:
            try:
                K2.validate_spine_identity(parent_identity, expected_level="F")
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyAdmissionRejected(
                    "braided category record lacks its F identity") from exc
            _same_identity(
                K2.expected_f_parent_identity(category["category_identity"]),
                parent_identity,
                "candidate category R-to-F projection")
        orbit = category["quotient_orbit_index"]
        if (
                not isinstance(orbit, int) or isinstance(orbit, bool) or
                orbit < 1 or orbit in level_orbits[level]):
            raise CausalFamilyAdmissionRejected(
                "candidate category quotient orbit is invalid or repeated")
        level_orbits[level].add(orbit)
        members = category["presentations"]
        if (
                not isinstance(members, list) or not members or
                members != sorted(
                    members,
                    key=lambda row: row["presentation"]["artifact_id"])):
            raise CausalFamilyAdmissionRejected(
                "candidate category presentations are not canonical")
        for member in members:
            _validate_member(member, level)
            index = member["quotient_member_index"]
            if index in level_member_indices[level]:
                raise CausalFamilyAdmissionRejected(
                    "candidate admission repeats a quotient member index")
            level_member_indices[level].add(index)
        if (
                any(member["quotient_member_index"] < 1 for member in members) or
                category["presentation_count"] != len(members) or
                category["origin_occurrence_count"] != sum(
                    len(member["origin_artifacts"]) for member in members)):
            raise CausalFamilyAdmissionRejected(
                "candidate category presentation/origin accounting changed")
        origin_occurrences += category["origin_occurrence_count"]
        all_members.extend((level, member) for member in members)

    fusion_identity_ids = set(fusion_identities)
    for category in categories:
        if category["level"] == "R":
            parent = category["parent_fusion_category_identity"]
            if parent["id"] not in fusion_identity_ids:
                raise CausalFamilyAdmissionRejected(
                    "braided candidate category parent was not admitted")
            _same_identity(
                parent, fusion_identities[parent["id"]],
                "braided candidate admitted F parent")
    presentation_ids = [
        member["presentation"]["artifact_id"]
        for _level, member in all_members]
    if len(presentation_ids) != len(set(presentation_ids)):
        raise CausalFamilyAdmissionRejected(
            "candidate admission repeats one presentation")
    for level in ("F", "R"):
        expected_orbits = set(range(1, level_counts[level] + 1))
        expected_members = set(range(
            1, sum(member_level == level
                   for member_level, _member in all_members) + 1))
        if (
                level_orbits[level] != expected_orbits or
                level_member_indices[level] != expected_members):
            raise CausalFamilyAdmissionRejected(
                "candidate admission quotient accounting is not complete")
    integer_fields = (
        "category_count", "fusion_category_count", "braided_category_count",
        "presentation_count", "origin_occurrence_count",
        "source_family_count", "source_empty_family_count",
    )
    if any(
            not isinstance(body[field], int) or isinstance(body[field], bool) or
            body[field] < 0 for field in integer_fields):
        raise CausalFamilyAdmissionRejected(
            "candidate family admission counts are invalid")
    if (
            body["category_count"] != len(categories) or
            body["fusion_category_count"] != level_counts["F"] or
            body["braided_category_count"] != level_counts["R"] or
            body["presentation_count"] != len(all_members) or
            body["origin_occurrence_count"] != origin_occurrences or
            body["source_family_count"] < 1 or
            body["source_empty_family_count"] > body["source_family_count"]):
        raise CausalFamilyAdmissionRejected(
            "candidate family admission aggregate accounting changed")
    if exact["admission_id"] != _content_id(body):
        raise CausalFamilyAdmissionRejected(
            "candidate family admission address changed")
    return exact


def _source_bindings(package, identity_result):
    package_rows = {}
    for family in package["body"]["families"]:
        for row in family["presentations"]:
            presentation_id = row["presentation"]["artifact_id"]
            if presentation_id in package_rows:
                raise CausalFamilyAdmissionRejected(
                    "source package repeats one presentation")
            package_rows[presentation_id] = {
                "level": "F" if family["family_kind"] == "fusion" else "R",
                "parent_fusion_presentation": _copy_exact(
                    family["parent_fusion_presentation"]),
                "verification_receipt": _copy_exact(
                    row["verification_receipt"]),
                "selection_qualification": _copy_exact(
                    row["selection_qualification"]),
                "origin_artifacts": _copy_exact(row["origin_artifacts"]),
                "source_attempt_id": family["attempt_id"],
                "source_terminal_manifest_id": family["terminal_manifest_id"],
                "source_attempt_terminal": _copy_exact(
                    family["attempt_terminal"]),
                "finite_domain_coverage_receipt": _copy_exact(
                    family["coverage_receipt"]),
            }
    identity_rows = {
        row["presentation"]["artifact_id"]: ("F", row)
        for row in identity_result["body"]["fusion_presentations"]}
    for row in identity_result["body"]["braided_presentations"]:
        presentation_id = row["presentation"]["artifact_id"]
        if presentation_id in identity_rows:
            raise CausalFamilyAdmissionRejected(
                "identity result repeats one presentation")
        identity_rows[presentation_id] = ("R", row)
    if set(identity_rows) != set(package_rows):
        raise CausalFamilyAdmissionRejected(
            "identity result and package presentation sets differ")
    return package_rows, identity_rows


def _build_categories(package, identity_result):
    package_rows, identity_rows = _source_bindings(package, identity_result)
    fusion_identity_by_presentation = {
        row["presentation"]["artifact_id"]: row["category_identity"]
        for row in identity_result["body"]["fusion_presentations"]}
    grouped = {}
    for presentation_id, (level, identity_row) in identity_rows.items():
        source = package_rows[presentation_id]
        if (
                source["level"] != level or
                source["verification_receipt"] !=
                    identity_row["verification_receipt"] or
                source["parent_fusion_presentation"] != identity_row.get(
                    "parent_fusion_presentation")):
            raise CausalFamilyAdmissionRejected(
                "candidate admission changed one package/identity binding")
        identity = identity_row["category_identity"]
        key = (level, identity["id"])
        parent_identity = None
        if level == "R":
            parent_id = source["parent_fusion_presentation"]["artifact_id"]
            try:
                parent_identity = fusion_identity_by_presentation[parent_id]
            except KeyError as exc:
                raise CausalFamilyAdmissionRejected(
                    "candidate admission R member lacks an F identity") from exc
            _same_identity(
                K2.expected_f_parent_identity(identity), parent_identity,
                "candidate admission R-to-F projection")
        member = {
            "presentation": _copy_exact(identity_row["presentation"]),
            "parent_fusion_presentation": _copy_exact(
                source["parent_fusion_presentation"]),
            "verification_receipt": _copy_exact(
                source["verification_receipt"]),
            "selection_qualification": _copy_exact(
                source["selection_qualification"]),
            "origin_artifacts": _copy_exact(source["origin_artifacts"]),
            "source_attempt_id": source["source_attempt_id"],
            "source_terminal_manifest_id":
                source["source_terminal_manifest_id"],
            "source_attempt_terminal": _copy_exact(
                source["source_attempt_terminal"]),
            "finite_domain_coverage_receipt": _copy_exact(
                source["finite_domain_coverage_receipt"]),
            "quotient_member_index": identity_row["quotient_member_index"],
        }
        prior = grouped.get(key)
        if prior is None:
            grouped[key] = {
                "level": level,
                "category_identity": _copy_exact(identity),
                "equivalence_ruleset": K2.SPINE_RULESETS[level],
                "parent_fusion_category_identity": _copy_exact(parent_identity),
                "quotient_orbit_index":
                    identity_row["quotient_orbit_index"],
                "presentations": [member],
            }
        else:
            _same_identity(
                prior["category_identity"], identity,
                "candidate admission equal-address category")
            if (
                    prior["quotient_orbit_index"] !=
                        identity_row["quotient_orbit_index"] or
                    prior["parent_fusion_category_identity"] !=
                        parent_identity):
                raise CausalFamilyAdmissionRejected(
                    "one complete identity crosses quotient or parent groups")
            prior["presentations"].append(member)
    categories = []
    for category in grouped.values():
        category["presentations"].sort(
            key=lambda row: row["presentation"]["artifact_id"])
        category["presentation_count"] = len(category["presentations"])
        category["origin_occurrence_count"] = sum(
            len(member["origin_artifacts"])
            for member in category["presentations"])
        categories.append(category)
    categories.sort(key=_category_sort_key)
    return categories


class CausalFamilyAdmissionExecution:
    """Process-local admission result and its exact upstream evidence."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalFamilyAdmissionRejected(
                "candidate admission execution lacks its exact factory")
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(validate_result(result)))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("candidate admission executions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("candidate admission executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("candidate admission executions are process-local")

    def __copy__(self):
        raise TypeError("candidate admission executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("candidate admission executions cannot be copied")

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
            raise CausalFamilyAdmissionRejected(
                "artifact is outside this candidate admission") from exc


def execute_family_candidate_admission(resolved_package, identity_execution):
    """Admit/group every packaged presentation without category algebra."""
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalFiniteFamilyPackage):
        raise CausalFamilyAdmissionRejected(
            "candidate admission requires a freshly reopened package")
    if not isinstance(
            identity_execution, IDENTITY.CausalFamilyIdentityExecution):
        raise CausalFamilyAdmissionRejected(
            "candidate admission requires the family identity capability")
    package = resolved_package.document
    identity_result = identity_execution.result
    package_raw = CI.canonical_bytes(package)
    package_reference = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    if identity_result["body"]["source_package"] != package_reference:
        raise CausalFamilyAdmissionRejected(
            "candidate admission identity result belongs to another package")
    try:
        _reference_matches_raw(
            package_reference,
            identity_execution.artifact_bytes(package["package_id"]),
            "candidate admission source package")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            "candidate admission source package is absent") from exc
    for artifact_id in resolved_package.artifact_ids:
        try:
            identity_raw = identity_execution.artifact_bytes(artifact_id)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyAdmissionRejected(
                "candidate admission identity closure omitted package evidence") \
                from exc
        if identity_raw != resolved_package.artifact_bytes(artifact_id):
            raise CausalFamilyAdmissionRejected(
                "candidate admission identity closure changed package evidence")
    identity_reference = IDENTITY.result_reference(identity_result)
    try:
        _reference_matches_raw(
            identity_reference,
            identity_execution.artifact_bytes(identity_result["result_id"]),
            "candidate admission identity result")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyAdmissionRejected(
            "candidate admission identity result bytes are absent") from exc

    categories = _build_categories(package, identity_result)
    fusion_count = sum(row["level"] == "F" for row in categories)
    braided_count = sum(row["level"] == "R" for row in categories)
    presentation_count = sum(
        row["presentation_count"] for row in categories)
    origin_count = sum(
        row["origin_occurrence_count"] for row in categories)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": package["body"]["source_lane"],
        "source_package": package_reference,
        "identity_consistency_result": identity_reference,
        "terminal_domain_accounting_receipt": _copy_exact(
            package["body"]["terminal_domain_accounting_receipt"]),
        "categories": categories,
        "category_count": len(categories),
        "fusion_category_count": fusion_count,
        "braided_category_count": braided_count,
        "presentation_count": presentation_count,
        "origin_occurrence_count": origin_count,
        "source_family_count": package["body"]["family_count"],
        "source_empty_family_count": package["body"]["empty_family_count"],
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "admission_id": _content_id(body),
        "body": body,
    }
    validate_result(result)
    artifacts = {
        artifact_id: identity_execution.artifact_bytes(artifact_id)
        for artifact_id in identity_execution.artifact_ids}
    result_raw = CI.canonical_bytes(result)
    result_reference = _reference(result)
    prior = artifacts.get(result_reference["artifact_id"])
    if prior is not None and prior != result_raw:
        raise CI.IdentityCollisionError(
            "candidate admission address has unequal exact bytes")
    artifacts[result_reference["artifact_id"]] = result_raw
    return CausalFamilyAdmissionExecution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)


def result_reference(document):
    validate_result(document)
    return _reference(document)
