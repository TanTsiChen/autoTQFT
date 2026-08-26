"""Closed profile universe for both factorized siblings plus A1.

The existing factorized-category/A1 registry remains byte-for-byte unchanged.
This successor widens only the common-member route and adds the five exact
process-local evidence envelopes used by the separately assured, previously
unselected braided sibling.  It describes dependency traversal only and
grants no scientific, admission, lifecycle, release, writer, or product
authority.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_category_a1_admission_profile_registry \
    as BASE
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_proposal_adapters as PROPOSAL
import theory_factorized_braided_source_reopen as FACTORIZED_SOURCE
import theory_factorized_braided_verified_sibling_member as MEMBER
import theory_factorized_braided_verified_sibling_source as SIBLING


BASE_PROFILE_COUNT = BASE.COMBINED_PROFILE_COUNT
NEW_EVIDENCE_PROFILE_COUNT = 8
CHANGED_BASE_PROFILE_COUNT = 3
COMBINED_PROFILE_COUNT = 157
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "fa2d19f9e3aacc7b5e6b54bdbe2870a79feb5165a25375b67d257b9667862170")

_NEW_SCHEMAS = frozenset({
    MEMBER.MEMBER_SET_SCHEMA,
    MEMBER.C6_ASSURANCE_SCHEMA,
    MEMBER.C7_ASSURANCE_SCHEMA,
    SIBLING.SOURCE_SCHEMA,
    SIBLING.IDENTITY_SET_SCHEMA,
    SURVIVOR.RESULT_SCHEMA,
    SURVIVOR.BATCH_RESULT_SCHEMA,
    ATTEMPT.TERMINAL_SCHEMA,
})
_FALSE_AUTHORITIES = tuple(MEMBER._FALSE_AUTHORITIES)


class LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
        ValueError):
    """The exact sibling/A1 profile universe changed."""


def _reject(message):
    raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
        message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _loads_exact(raw, label):
    if type(raw) is not bytes:
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _validate_reference(reference, schema=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
            "sibling evidence reference is invalid") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        _reject("sibling evidence reference changed schema")
    return reference


def _content_envelope(document, schema, prefix, id_field):
    if (
            type(document) is not dict or
            set(document) != {"schema", id_field, "body"} or
            document["schema"] != schema or
            document[id_field] !=
                prefix + _sha256(CI.canonical_bytes(document["body"]))):
        _reject("sibling evidence content envelope changed")
    return document


def _validate_indexed_root(document, schema, prefix, id_field):
    _content_envelope(document, schema, prefix, id_field)
    body = document["body"]
    if type(body) is not dict or any(
            body.get(field) is not False for field in _FALSE_AUTHORITIES):
        _reject("sibling indexed evidence gained authority")
    rows = body.get("artifact_index")
    if (
            type(rows) is not list or
            rows != sorted(rows, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in rows}) != len(rows)):
        _reject("sibling indexed evidence changed its exact index")
    for reference in rows:
        _validate_reference(reference)
    return document


def _member_set_loader(raw):
    return _validate_indexed_root(
        _loads_exact(raw, "sibling member set"), MEMBER.MEMBER_SET_SCHEMA,
        MEMBER._MEMBER_SET_PREFIX, "member_set_id")


def _c6_loader(raw):
    return _validate_indexed_root(
        _loads_exact(raw, "sibling C6 assurance"),
        MEMBER.C6_ASSURANCE_SCHEMA, MEMBER._C6_ASSURANCE_PREFIX,
        "assurance_id")


def _c7_loader(raw):
    return _validate_indexed_root(
        _loads_exact(raw, "sibling C7 assurance"),
        MEMBER.C7_ASSURANCE_SCHEMA, MEMBER._C7_ASSURANCE_PREFIX,
        "assurance_id")


def _validate_source_row(row, *, parent):
    expected = {
        "verification_ordinal", "proposal", "receipt",
        "selection_qualification", "origin_support"}
    if not parent:
        expected |= {
            "sibling_ordinal", "child_verification_ordinal",
            "selected_by_predecessor"}
    if type(row) is not dict or set(row) != expected:
        _reject("sibling source row changed fields")
    _validate_reference(
        row["proposal"],
        "complete-exact-nf-presentation@v1" if parent else
        "complete-exact-nfr-presentation@v1")
    _validate_reference(row["receipt"], CONTRACT.RECEIPT_SCHEMA)
    _validate_reference(
        row["selection_qualification"],
        ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA)
    origins = row["origin_support"]
    if (
            type(origins) is not list or not origins or
            origins != sorted(origins, key=lambda value: value["artifact_id"]) or
            len({value["artifact_id"] for value in origins}) != len(origins)):
        _reject("sibling source origin support changed")
    for reference in origins:
        _validate_reference(reference, PROPOSAL.ORIGIN_SCHEMA)


def _source_loader(raw):
    document = _loads_exact(raw, "sibling source")
    _content_envelope(
        document, SIBLING.SOURCE_SCHEMA, SIBLING._SOURCE_PREFIX, "source_id")
    body = document["body"]
    expected = {
        "source_parent_result", "source_selected_identity",
        "fusion_attempt_id", "fusion_terminal_manifest_id",
        "braiding_attempt_id", "braiding_terminal_manifest_id", "parent",
        "archived_fusion_count", "proved_fusion_count",
        "archived_child_count", "proved_sibling_count",
        "nonproved_child_count", "siblings", "producer_rerun",
        "source_result_deep_reopened", "completed_attempts_deep_reopened",
        "all_archived_children_accounted",
        "predecessor_selection_retained_not_privileged",
        *SIBLING._FALSE_AUTHORITIES,
    }
    if type(body) is not dict or set(body) != expected:
        _reject("sibling source body changed fields")
    if any(body[field] is not False for field in SIBLING._FALSE_AUTHORITIES):
        _reject("sibling source gained authority")
    _validate_reference(
        body["source_parent_result"], FACTORIZED_SOURCE.IDENTITY.BRAIDED.SCHEMA)
    _validate_reference(
        body["source_selected_identity"], FACTORIZED_SOURCE.IDENTITY.SCHEMA)
    _validate_source_row(body["parent"], parent=True)
    siblings = body["siblings"]
    if (
            type(siblings) is not list or len(siblings) != 2 or
            body["proved_sibling_count"] != 2 or
            [row.get("sibling_ordinal") for row in siblings] != [1, 2] or
            sum(row.get("selected_by_predecessor") is True
                for row in siblings) != 1):
        _reject("sibling source exact denominator changed")
    for row in siblings:
        _validate_source_row(row, parent=False)
    return document


def _identity_loader(raw):
    document = _loads_exact(raw, "sibling identity set")
    _content_envelope(
        document, SIBLING.IDENTITY_SET_SCHEMA, SIBLING._IDENTITY_PREFIX,
        "identity_set_id")
    body = document["body"]
    expected = {
        "source_id", "identity_batch", "sibling_count", "rows",
        "fresh_verifier_process_count", "c4_reexecution_count",
        "c5_reexecution_count", "sp2_batch_process_count", "producer_rerun",
        "all_receipts_byte_identical", "all_occurrences_evaluated",
        "atomic_sp2_batch", *SIBLING._FALSE_AUTHORITIES,
    }
    if type(body) is not dict or set(body) != expected:
        _reject("sibling identity body changed fields")
    if any(body[field] is not False for field in SIBLING._FALSE_AUTHORITIES):
        _reject("sibling identity set gained authority")
    _validate_reference(body["identity_batch"], SURVIVOR.BATCH_RESULT_SCHEMA)
    rows = body["rows"]
    if (
            type(rows) is not list or len(rows) != 2 or
            body["sibling_count"] != 2 or
            [row.get("sibling_ordinal") for row in rows] != [1, 2]):
        _reject("sibling identity exact denominator changed")
    for row in rows:
        if type(row) is not dict or set(row) != {
                "sibling_ordinal", "proposal", "identity_result"}:
            _reject("sibling identity row changed fields")
        _validate_reference(
            row["proposal"], "complete-exact-nfr-presentation@v1")
        _validate_reference(row["identity_result"], SURVIVOR.RESULT_SCHEMA)
    return document


def _survivor_result_loader(raw):
    document = _loads_exact(raw, "sibling survivor identity")
    try:
        return SURVIVOR._validate_document(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
            "sibling survivor identity is invalid") from exc


def _survivor_batch_loader(raw):
    document = _loads_exact(raw, "sibling survivor identity batch")
    try:
        return SURVIVOR._validate_batch_document(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
            "sibling survivor identity batch is invalid") from exc


def _terminal_loader(raw):
    try:
        return ATTEMPT.loads_terminal(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1AdmissionProfileRegistryRejected(
            "sibling attempt terminal is invalid") from exc


def _occurrence(role, occurrence, reference, schema=None):
    _validate_reference(reference, schema)
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def _indexed_occurrences(document):
    return tuple(
        _occurrence(
            "indexed_artifact", "artifact-%08d" % ordinal, reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _source_occurrences(document):
    body = document["body"]
    rows = [
        _occurrence(
            "source_parent_result", "parent-result",
            body["source_parent_result"],
            FACTORIZED_SOURCE.IDENTITY.BRAIDED.SCHEMA),
        _occurrence(
            "source_selected_identity", "selected-identity",
            body["source_selected_identity"], FACTORIZED_SOURCE.IDENTITY.SCHEMA),
    ]
    for name, row in (("parent", body["parent"]), *(
            ("sibling-%04d" % item["sibling_ordinal"], item)
            for item in body["siblings"])):
        prefix = "parent" if name == "parent" else "sibling"
        rows.extend((
            _occurrence(prefix + "_proposal", name + "-proposal",
                        row["proposal"]),
            _occurrence(prefix + "_receipt", name + "-receipt",
                        row["receipt"], CONTRACT.RECEIPT_SCHEMA),
            _occurrence(prefix + "_selection", name + "-selection",
                        row["selection_qualification"],
                        ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA),
        ))
        rows.extend(
            _occurrence(
                "origin_support", name + "-origin-%04d" % ordinal,
                reference, PROPOSAL.ORIGIN_SCHEMA)
            for ordinal, reference in enumerate(row["origin_support"], 1))
    return tuple(rows)


def _identity_occurrences(document):
    rows = [_occurrence(
        "identity_batch", "identity-batch",
        document["body"]["identity_batch"], SURVIVOR.BATCH_RESULT_SCHEMA)]
    for row in document["body"]["rows"]:
        ordinal = row["sibling_ordinal"]
        rows.extend((
            _occurrence(
                "sibling_proposal", "proposal-%04d" % ordinal,
                row["proposal"], "complete-exact-nfr-presentation@v1"),
            _occurrence(
                "identity_result", "identity-%04d" % ordinal,
                row["identity_result"], SURVIVOR.RESULT_SCHEMA),
        ))
    return tuple(rows)


def _survivor_result_occurrences(document):
    rows = []
    for lane, presentation_schema in (
            ("fusion", "complete-exact-nf-presentation@v1"),
            ("braided", "complete-exact-nfr-presentation@v1")):
        binding = document["body"][lane + "_archive_binding"]
        rows.extend((
            _occurrence(
                lane + "_terminal", lane + "-terminal",
                binding["terminal"], ATTEMPT.TERMINAL_SCHEMA),
            _occurrence(
                lane + "_selection", lane + "-selection",
                binding["selection_qualification"],
                ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA),
            _occurrence(
                lane + "_presentation", lane + "-presentation",
                binding["presentation"], presentation_schema),
            _occurrence(
                lane + "_receipt", lane + "-receipt",
                binding["receipt"], CONTRACT.RECEIPT_SCHEMA),
        ))
    return tuple(rows)


def _no_occurrences(_document):
    return ()


def _walk_artifact_references(value):
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            _validate_reference(value)
            yield _copy_exact(value)
            return
        for key in sorted(value):
            yield from _walk_artifact_references(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from _walk_artifact_references(item)


def _combined_selection_profile(base):
    """Retain A1 edges while treating deep-reopened sibling selections atomic."""
    if base.artifact_schema != ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA:
        _reject("sibling selection profile changed schema")
    rules = tuple(base.dependency_rules)
    targets = {
        schema for _role, schemas in rules for schema in schemas}
    category_marker = PROPOSAL.CATEGORY_OUTPUT_SCHEMA
    a1_marker = PROPOSAL.A1.PRIMARY_SCHEMA
    category_allowed = targets | {
        category_marker, "complete-exact-nf-presentation@v1"}

    def extractor(document):
        schemas = {
            reference["artifact_schema"]
            for reference in _walk_artifact_references(document)}
        if category_marker in schemas:
            if a1_marker in schemas or not schemas.issubset(category_allowed):
                _reject("factorized sibling selection mixed dependency routes")
            return ()
        if a1_marker not in schemas:
            _reject("selection omitted its exact producer route")
        return base.dependency_extractor(document)

    return CLOSURE.ArtifactProfile(
        artifact_schema=base.artifact_schema,
        media_type=base.media_type,
        byte_validation_profile=base.byte_validation_profile,
        identity_validation_profile=(
            "a1-complete-or-deep-reopened-factorized-sibling-selection-"
            "content-address@v1"),
        dependency_extraction_profile=(
            "a1-complete-or-factorized-sibling-selection-occurrences@v1"),
        dependency_rules=rules,
        validator=base.validator,
        dependency_extractor=extractor)


def _combined_receipt_profile(base):
    """Keep A1 receipt edges and atomize deep-reverified sibling receipts."""
    if base.artifact_schema != CONTRACT.RECEIPT_SCHEMA:
        _reject("sibling receipt profile changed schema")
    rules = tuple(base.dependency_rules)
    category_kernels = {
        "scientific-closed-object-kernel@v1-candidate",
        "scientific-braided-child-kernel@v1-candidate",
    }
    a1_markers = {
        schema for schema in BASE._A1_RECEIPT_MARKERS
        if schema.startswith("scientific-causal-a1-") or
        schema.startswith("scientific-symmetry-primary-") or
        schema == "atlas-n-independent-based-ring-replay@v1"}

    def extractor(document):
        occurrences = tuple(base.dependency_extractor(document))
        role = document["body"]["verifier_role"]
        if role not in {"primary_exact", "dependent_exact"}:
            return occurrences
        if not occurrences:
            return ()
        schemas = {
            occurrence.reference["artifact_schema"]
            for occurrence in occurrences}
        if schemas & a1_markers:
            if schemas & category_kernels:
                _reject("verification receipt mixed A1 and category routes")
            return occurrences
        if schemas & category_kernels:
            return ()
        _reject("verification receipt omitted its exact route marker")

    return CLOSURE.ArtifactProfile(
        artifact_schema=base.artifact_schema,
        media_type=base.media_type,
        byte_validation_profile=base.byte_validation_profile,
        identity_validation_profile=(
            "factorized-atomic-or-a1-complete-or-deep-reverified-sibling-"
            "receipt-content-address@v1"),
        dependency_extraction_profile=(
            "factorized-atomic-or-a1-complete-or-sibling-receipt-"
            "occurrences@v1"),
        dependency_rules=rules,
        validator=base.validator,
        dependency_extractor=extractor)


def _union_common_profile(base, sibling):
    if (
            base.artifact_schema != COMMON.SCHEMA or
            sibling.artifact_schema != COMMON.SCHEMA or
            base.media_type != sibling.media_type or
            base.byte_validation_profile != sibling.byte_validation_profile):
        _reject("sibling common-member profiles changed shape")
    base_rules = {role: set(values) for role, values in base.dependency_rules}
    sibling_rules = {
        role: set(values) for role, values in sibling.dependency_rules}
    if set(base_rules) != set(sibling_rules):
        _reject("sibling common-member dependency roles changed")
    rules = tuple(
        (role, tuple(sorted(base_rules[role] | sibling_rules[role])))
        for role in sorted(base_rules))

    def validator(raw):
        route = EVIDENCE.route_name(EVIDENCE.loads_member(raw))
        if route == "category_factorized_sibling_v1":
            return sibling.validator(raw)
        return base.validator(raw)

    def extractor(document):
        if EVIDENCE.route_name(document) == "category_factorized_sibling_v1":
            return sibling.dependency_extractor(document)
        return base.dependency_extractor(document)

    return CLOSURE.ArtifactProfile(
        artifact_schema=COMMON.SCHEMA,
        media_type=base.media_type,
        byte_validation_profile=base.byte_validation_profile,
        identity_validation_profile=(
            "factorized-selected-or-sibling-or-a1-member-content-address@v1"),
        dependency_extraction_profile=(
            "factorized-selected-or-sibling-or-a1-member-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def _new_profiles(all_schemas):
    indexed_rules = (("indexed_artifact", tuple(sorted(all_schemas))),)
    indexed = (
        (MEMBER.MEMBER_SET_SCHEMA, _member_set_loader),
        (MEMBER.C6_ASSURANCE_SCHEMA, _c6_loader),
        (MEMBER.C7_ASSURANCE_SCHEMA, _c7_loader),
    )
    profiles = [
        CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "factorized-sibling-indexed-root-content-address@v1"),
            dependency_extraction_profile=(
                "complete-factorized-sibling-artifact-index@v1"),
            dependency_rules=indexed_rules,
            validator=loader,
            dependency_extractor=_indexed_occurrences)
        for schema, loader in indexed]
    profiles.extend((
        CLOSURE.ArtifactProfile(
            artifact_schema=SIBLING.SOURCE_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "factorized-sibling-source-content-address@v1"),
            dependency_extraction_profile=(
                "complete-factorized-sibling-source-occurrences@v1"),
            dependency_rules=(
                ("source_parent_result",
                 (FACTORIZED_SOURCE.IDENTITY.BRAIDED.SCHEMA,)),
                ("source_selected_identity", (FACTORIZED_SOURCE.IDENTITY.SCHEMA,)),
                ("parent_proposal", ("complete-exact-nf-presentation@v1",)),
                ("parent_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("parent_selection", (ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,)),
                ("sibling_proposal", ("complete-exact-nfr-presentation@v1",)),
                ("sibling_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("sibling_selection", (ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,)),
                ("origin_support", (PROPOSAL.ORIGIN_SCHEMA,))),
            validator=_source_loader,
            dependency_extractor=_source_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=SIBLING.IDENTITY_SET_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "factorized-sibling-identity-set-content-address@v1"),
            dependency_extraction_profile=(
                "complete-factorized-sibling-identity-occurrences@v1"),
            dependency_rules=(
                ("identity_batch", (SURVIVOR.BATCH_RESULT_SCHEMA,)),
                ("sibling_proposal", ("complete-exact-nfr-presentation@v1",)),
                ("identity_result", (SURVIVOR.RESULT_SCHEMA,))),
            validator=_identity_loader,
            dependency_extractor=_identity_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=SURVIVOR.RESULT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "factorized-sibling-survivor-identity-content-address@v1"),
            dependency_extraction_profile=(
                "complete-factorized-sibling-survivor-bindings@v1"),
            dependency_rules=(
                ("fusion_terminal", (ATTEMPT.TERMINAL_SCHEMA,)),
                ("fusion_selection", (ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,)),
                ("fusion_presentation", ("complete-exact-nf-presentation@v1",)),
                ("fusion_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("braided_terminal", (ATTEMPT.TERMINAL_SCHEMA,)),
                ("braided_selection", (ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,)),
                ("braided_presentation", ("complete-exact-nfr-presentation@v1",)),
                ("braided_receipt", (CONTRACT.RECEIPT_SCHEMA,))),
            validator=_survivor_result_loader,
            dependency_extractor=_survivor_result_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=SURVIVOR.BATCH_RESULT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "factorized-sibling-survivor-batch-content-address@v1"),
            dependency_extraction_profile="embedded-results-no-references@v1",
            dependency_rules=(),
            validator=_survivor_batch_loader,
            dependency_extractor=_no_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=ATTEMPT.TERMINAL_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "process-local-deep-reopened-attempt-terminal-content-"
                "address@v1"),
            dependency_extraction_profile=(
                "process-local-upstream-validated-terminal-atomic@v1"),
            dependency_rules=(),
            validator=_terminal_loader,
            dependency_extractor=_no_occurrences),
    ))
    return tuple(profiles)


@lru_cache(maxsize=1)
def _compiled_registry_pair():
    base = BASE.compile_lane_neutral_factorized_category_a1_admission_profile_registry_candidate()
    base_profiles = dict(base._profiles)
    if len(base_profiles) != BASE_PROFILE_COUNT:
        _reject("factorized-category/A1 base registry changed count")
    sibling_member_profile = EVIDENCE.member_artifact_profile((
        "category_factorized_sibling_v1",))
    profiles = dict(base_profiles)
    profiles[COMMON.SCHEMA] = _union_common_profile(
        base_profiles[COMMON.SCHEMA], sibling_member_profile)
    profiles[ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA] = (
        _combined_selection_profile(
            base_profiles[ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA]))
    profiles[CONTRACT.RECEIPT_SCHEMA] = _combined_receipt_profile(
        base_profiles[CONTRACT.RECEIPT_SCHEMA])
    all_schemas = set(profiles) | set(_NEW_SCHEMAS)
    additions = _new_profiles(all_schemas)
    if (
            len(additions) != NEW_EVIDENCE_PROFILE_COUNT or
            {profile.artifact_schema for profile in additions} !=
                set(_NEW_SCHEMAS) or
            set(_NEW_SCHEMAS) & set(profiles)):
        _reject("factorized sibling evidence profiles changed universe")
    profiles.update({profile.artifact_schema: profile for profile in additions})
    registry = CLOSURE.compile_candidate_profile_registry(
        tuple(profiles[schema] for schema in sorted(profiles)))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    changed = {
        schema for schema, row in base_rows.items()
        if rows.get(schema) != row}
    dependency_targets = {
        schema
        for profile in profiles.values()
        for _role, schemas in profile.dependency_rules
        for schema in schemas}
    if (
            changed != {
                COMMON.SCHEMA, ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
                CONTRACT.RECEIPT_SCHEMA} or
            len(changed) != CHANGED_BASE_PROFILE_COUNT or
            len(rows) != COMBINED_PROFILE_COUNT or
            set(rows) != set(profiles) or
            dependency_targets - set(rows)):
        _reject("factorized sibling/A1 registry changed closure")
    return base, registry


def _compile_unchecked():
    return _compiled_registry_pair()[1]


def compile_lane_neutral_factorized_siblings_a1_admission_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        _reject("factorized sibling/A1 registry differs from its binding")
    return registry
