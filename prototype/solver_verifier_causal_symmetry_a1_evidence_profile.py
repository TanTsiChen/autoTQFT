"""Typed exact-dependency profiles for the A1 common-member source route.

The lane-neutral member points to four A1 evidence document types.  Their
existing validators establish each document's internal contract; these
profiles additionally retain every compact artifact-reference occurrence in
deterministic document order.  They do not resolve the transitive graph and
grant no scientific, admission, release, current-view, writer, or product
authority.  The complete profile set closes the direct schema frontier for
the selected A1 route.  A separate registry/closure successor must still
compile those profiles and prove that the typed traversal agrees with the
historical process-local source inventories before any transitive claim.
"""

from __future__ import annotations

import json
import math

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_contract as CONTRACT


ATTEMPT = CONSTRUCTION.PACKAGE.ATTEMPT
BATCH_ARCHIVE = CONSTRUCTION.PACKAGE.BATCH_ARCHIVE
BUNDLE_V2 = BATCH_ARCHIVE.BUNDLE_V2
NORMAL_RETURN_REPLAY = BATCH_ARCHIVE.REPLAY
REAL_BATCH_BRIDGE = BATCH_ARCHIVE.BRIDGE


DEPENDENCY_PROFILE = (
    "causal-a1-common-source-complete-direct-artifact-occurrences@v1")
IMMEDIATE_DEPENDENCY_PROFILE = (
    "causal-a1-common-source-immediate-dependency-occurrences@v1")

_REFERENCE_KEYS = frozenset({
    "schema", "artifact_id", "artifact_schema", "media_type",
    "byte_count", "sha256",
})

CONSTRUCTION_MEMBERSHIP_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    "complete-exact-nfr-presentation@v1",
    CONSTRUCTION.RUNTIME.SCHEMA,
    CONSTRUCTION.IMPLEMENTATION_SCHEMA,
    CONSTRUCTION.PACKAGE.SCHEMA,
    CONSTRUCTION.ADAPTER.ORIGIN_SCHEMA,
    CONSTRUCTION.A1.ARTIFACT_SCHEMA,
    CONSTRUCTION.A1.INDEPENDENT_SCHEMA,
}))

C6_MEMBER_TARGETS = tuple(sorted({
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.PRIMARY.RUNTIME.SCHEMA,
    C6.RUNNER.RUNTIME.SCHEMA,
    C6.RUNNER.IMPLEMENTATION_SCHEMA,
    C6.INDEPENDENT.MEMBER_SCHEMA,
    C6.PRIMARY.QUALIFICATION_SCHEMA,
    C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

C7_MEMBER_TARGETS = tuple(sorted({
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C7.C7_RUNTIME.SCHEMA,
    C7.C6_ASSURANCE.MEMBER_SCHEMA,
    C7.C7.MATH_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
    "symmetry-category-crosspath-replay@v1",
}))

C7_IMPLEMENTATION_TARGETS = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)

C7_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    C7.C6_ASSURANCE.SCHEMA,
    C7.C7.MATH_SCHEMA,
    C7.C7_RUNTIME.SCHEMA,
    C7.IMPLEMENTATION_SCHEMA,
    C7.MEMBER_SCHEMA,
    *C7_IMPLEMENTATION_TARGETS,
}))

# These four schemas are the first typed layer below the common A1 source
# documents.  Every non-leaf profile uses an existing pure document validator;
# none of these loaders executes Julia, category algebra, or a fresh verifier.
# The canonical-identity profile is deliberately restricted to reference-free
# payloads.  A generic canonical identity is not assumed to be dependency-free.
PRIMARY_QUALIFICATION_TARGETS = tuple(sorted({
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.PRIMARY.RUNTIME.SCHEMA,
    C6.PRIMARY.SOURCE.MEMBERSHIP_SCHEMA,
    C6.PRIMARY.PACKAGE.SCHEMA,
    C6.PRIMARY.TRANSPORT_SCHEMA,
    C6.PRIMARY.IMPLEMENTATION_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
    C6.PRIMARY.PRIMARY_SP2_SCHEMA,
}))

FAMILY_PACKAGE_TARGETS = tuple(sorted({
    "braided-result-replay@v1",
    "canonical-identity@v1",
    "complete-exact-nfr-presentation@v1",
    "hexagon-toric-witness@v1",
    "ring_pipeline_run@v1",
    "ring_result@v2",
    "scientific-archived-proposal-selection-qualification@v1-candidate",
    "scientific-causal-symmetry-attempt-terminal@v1-candidate",
    "scientific-proposal-origin@v1-candidate",
    "spec@v3",
    CONSTRUCTION.A1.ARTIFACT_SCHEMA,
    "symmetry-a1-s1-campaign-replay@v1",
    "symmetry-a1-s1-campaign-run@v1",
    "symmetry-category-crosspath-promotion@v1",
    "symmetry-category-crosspath-release@v1",
    "symmetry-category-crosspath-replay@v1",
    "symmetry-category-crosspath-run@v1",
    "witness@v1",
}))

CANONICAL_PACKAGE_LEAF_SCHEMAS = (
    "braided-result-replay@v1",
    "hexagon-toric-witness@v1",
    CONSTRUCTION.A1.ARTIFACT_SCHEMA,
    "symmetry-a1-s1-campaign-replay@v1",
    "symmetry-a1-s1-campaign-run@v1",
    CONSTRUCTION.A1.INDEPENDENT_SCHEMA,
    "symmetry-category-crosspath-promotion@v1",
    "symmetry-category-crosspath-release@v1",
    "symmetry-category-crosspath-replay@v1",
    "symmetry-category-crosspath-run@v1",
    "witness@v1",
)

RAW_PACKAGE_LEAF_SCHEMAS = (
    "ring_pipeline_run@v1",
    "ring_result@v2",
)

LOGICAL_TRANSPORT_TARGETS = tuple(sorted({
    "atlas-f-coordinate-blob@v1-candidate",
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-n-coordinate-blob@v1-candidate",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-r-coordinate-blob@v1-candidate",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    CONSTRUCTION.MEMBERSHIP_SCHEMA,
    CONSTRUCTION.PACKAGE.SCHEMA,
}))

IMPLEMENTATION_SOURCE_TARGETS = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)
PRIMARY_IMPLEMENTATION_TARGETS = IMPLEMENTATION_SOURCE_TARGETS

PRIMARY_SP2_TARGETS = tuple(sorted({
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA,
    C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

INDEPENDENT_MEMBER_TARGETS = tuple(sorted({
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-n-independent-based-ring-replay@v1",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.INDEPENDENT.RUNNER.RUNTIME.SCHEMA,
    C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
    C6.INDEPENDENT.F_TRANSPORT_SCHEMA,
    C6.INDEPENDENT.R_TRANSPORT_SCHEMA,
    C6.PRIMARY.QUALIFICATION_SCHEMA,
    C6.INDEPENDENT.RUNNER.KERNEL_INPUT_SCHEMA,
    C6.INDEPENDENT.RUNNER.KERNEL_OUTPUT_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

INDEPENDENT_INPUT_TARGETS = tuple(sorted({
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-n-independent-based-ring-replay@v1",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-r-logical-coordinate-presentation@v1",
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.INDEPENDENT.F_TRANSPORT_SCHEMA,
    C6.INDEPENDENT.R_TRANSPORT_SCHEMA,
    C6.PRIMARY.QUALIFICATION_SCHEMA,
    C6.PRIMARY.SCHEMA,
    C6.INDEPENDENT.RUNNER.KERNEL_INPUT_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

INDEPENDENT_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.INDEPENDENT.RUNNER.RUNTIME.SCHEMA,
    C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
    C6.INDEPENDENT.INPUT_SCHEMA,
    C6.INDEPENDENT.MEMBER_SCHEMA,
    C6.PRIMARY.SCHEMA,
    C6.INDEPENDENT.RUNNER.KERNEL_INPUT_SCHEMA,
    C6.INDEPENDENT.RUNNER.KERNEL_OUTPUT_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

CONSTRUCTION_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    "complete-exact-nfr-presentation@v1",
    C6.PRIMARY.SOURCE.RUNTIME.SCHEMA,
    C6.PRIMARY.SOURCE.IMPLEMENTATION_SCHEMA,
    C6.PRIMARY.SOURCE.MEMBERSHIP_SCHEMA,
    C6.PRIMARY.SOURCE.PACKAGE.SCHEMA,
    C6.PRIMARY.SOURCE.A1.INDEPENDENT_SCHEMA,
}))

PRIMARY_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    "complete-exact-nfr-presentation@v1",
    C6.PRIMARY.RUNTIME.SCHEMA,
    C6.PRIMARY.SOURCE.SCHEMA,
    C6.PRIMARY.SOURCE.MEMBERSHIP_SCHEMA,
    C6.PRIMARY.PACKAGE.SCHEMA,
    C6.PRIMARY.TRANSPORT_SCHEMA,
    C6.PRIMARY.QUALIFICATION_SCHEMA,
    C6.PRIMARY.IMPLEMENTATION_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

C6_SOURCE_CLOSURE_TARGETS = (
    C6.INDEPENDENT.SCHEMA,
    C6.PRIMARY.SCHEMA,
)

C6_JOIN_IMPLEMENTATION_TARGETS = ("python-source@v1",)

C6_JOIN_CONTEXT_TARGETS = tuple(sorted({
    C6.PRIMARY.RUNTIME.SCHEMA,
    C6.INDEPENDENT.RUNNER.RUNTIME.SCHEMA,
    C6.SOURCE_CLOSURE_SCHEMA,
    C6.IMPLEMENTATION_SCHEMA,
    "python-source@v1",
}))

C6_ASSURANCE_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    C6.JOIN_CONTEXT_SCHEMA,
    C6.IMPLEMENTATION_SCHEMA,
    C6.MEMBER_SCHEMA,
    C6.SOURCE_CLOSURE_SCHEMA,
    C6.INDEPENDENT.MEMBER_SCHEMA,
    C6.INDEPENDENT.SCHEMA,
    C6.PRIMARY.QUALIFICATION_SCHEMA,
    C6.PRIMARY.SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
}))

ARCHIVE_SELECTION_TARGETS = tuple(sorted({
    "complete-exact-nfr-presentation@v1",
    ATTEMPT.ADAPTER.ORIGIN_SCHEMA,
    REAL_BATCH_BRIDGE.SCHEMA,
    BATCH_ARCHIVE.ROOT_SCHEMA,
    NORMAL_RETURN_REPLAY.SCHEMA,
    CONTRACT.BUNDLE_SCHEMA,
    BUNDLE_V2.SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
    ATTEMPT.ADAPTER.A1.PRIMARY_SCHEMA,
}))

ATTEMPT_TERMINAL_TARGETS = tuple(sorted({
    ATTEMPT.INTENT_SCHEMA,
    BATCH_ARCHIVE.ROOT_SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
}))

ATTEMPT_INTENT_TARGETS = tuple(sorted({
    CONTRACT.REQUEST_SCHEMA,
    "symmetry-construction-ruleset@v1-candidate",
    "symmetry-constructor-parameter@v1-candidate",
    ATTEMPT.COMPONENT_SCHEMA,
}))

ARCHIVE_ROOT_TARGETS = tuple(sorted({
    "complete-exact-nfr-presentation@v1",
    ATTEMPT.ADAPTER.ORIGIN_SCHEMA,
    REAL_BATCH_BRIDGE.SCHEMA,
    NORMAL_RETURN_REPLAY.SCHEMA,
    CONTRACT.BUNDLE_SCHEMA,
    BUNDLE_V2.SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
    ATTEMPT.ADAPTER.A1.PRIMARY_SCHEMA,
    "symmetry-construction-ruleset@v1-candidate",
    "symmetry-constructor-parameter@v1-candidate",
}))

V2_BUNDLE_TARGETS = tuple(sorted({
    "complete-exact-nfr-presentation@v1",
    CONTRACT.REQUEST_SCHEMA,
    ATTEMPT.ADAPTER.A1.PRIMARY_SCHEMA,
    "symmetry-construction-ruleset@v1-candidate",
    "symmetry-constructor-parameter@v1-candidate",
}))

NORMAL_RETURN_REPLAY_TARGETS = tuple(sorted({
    "complete-exact-nfr-presentation@v1",
    ATTEMPT.ADAPTER.ORIGIN_SCHEMA,
    BUNDLE_V2.SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
    ATTEMPT.ADAPTER.A1.PRIMARY_SCHEMA,
    "symmetry-construction-ruleset@v1-candidate",
    "symmetry-constructor-parameter@v1-candidate",
}))

REAL_BATCH_BRIDGE_TARGETS = tuple(sorted({
    NORMAL_RETURN_REPLAY.SCHEMA,
    CONTRACT.BUNDLE_SCHEMA,
    BUNDLE_V2.SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
}))

# The inherited category-coordinate receipt profile is intentionally narrower
# than the complete A1 C6 execution trace.  These are the exact additional
# typed targets observed in the A1 primary, independent, and assurance
# receipts.  The combined registry overlays only these role-specific targets;
# it does not turn verification evidence into an arbitrary-schema edge.
A1_VERIFICATION_RECEIPT_RULE_ADDITIONS = (
    ("predicate_evidence", tuple(sorted({
        C6.INDEPENDENT.N_REPLAY.SCHEMA,
        C6.PRIMARY.RUNTIME.SCHEMA,
        C6.INDEPENDENT.RUNNER.RUNTIME.SCHEMA,
        C6.JOIN_CONTEXT_SCHEMA,
        C6.IMPLEMENTATION_SCHEMA,
        C6.SOURCE_CLOSURE_SCHEMA,
        C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
        C6.INDEPENDENT.INPUT_SCHEMA,
        C6.INDEPENDENT.MEMBER_SCHEMA,
        C6.PRIMARY.QUALIFICATION_SCHEMA,
        C6.INDEPENDENT.RUNNER.KERNEL_OUTPUT_SCHEMA,
        C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA,
        C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
        C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA,
    }))),
    ("runtime_contract", tuple(sorted({
        C6.INDEPENDENT.RUNNER.RUNTIME.SCHEMA,
        C6.JOIN_CONTEXT_SCHEMA,
    }))),
    ("verifier_implementation", tuple(sorted({
        C6.IMPLEMENTATION_SCHEMA,
        C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
        C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
    }))),
)
A1_VERIFICATION_RECEIPT_RULE_ADDITION_COUNT = 19


class CausalA1EvidenceProfileRejected(ValueError):
    """One A1 source document crossed its direct evidence profile."""


def _reject(message):
    raise CausalA1EvidenceProfileRejected(message)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _loads_exact(raw, validator, label):
    if type(raw) is not bytes:
        _reject(label + " profile requires exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            label + " profile requires exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " profile requires canonical exact JSON")
    try:
        return validator(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            label + " document failed its existing validator") from exc


def _walk_references(value):
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            if frozenset(value) != _REFERENCE_KEYS:
                _reject("A1 evidence contains a malformed compact reference")
            try:
                CONTRACT._validate_artifact_reference(value)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalA1EvidenceProfileRejected(
                    "A1 evidence contains an invalid compact reference") \
                    from exc
            yield _copy_exact(value)
            return
        for key in sorted(value):
            yield from _walk_references(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from _walk_references(item)


def _occurrences(document, validator, targets, label):
    try:
        exact = validator(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            label + " dependency extraction rejected its document") from exc
    references = tuple(_walk_references(exact))
    if not references:
        _reject(label + " lost every direct artifact dependency")
    allowed = frozenset(targets)
    if any(reference["artifact_schema"] not in allowed
           for reference in references):
        _reject(label + " crossed its registered dependency universe")
    return tuple(CLOSURE.DependencyOccurrence(
        role="embedded_artifact",
        occurrence="artifact-%08d" % ordinal,
        reference=reference)
        for ordinal, reference in enumerate(references, start=1))


def _profile(
        schema, validator, targets, label, *,
        dependency_profile=DEPENDENCY_PROFILE):
    def loads(raw):
        return _loads_exact(raw, validator, label)

    def occurrences(document):
        return _occurrences(document, validator, targets, label)

    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "causal-a1-" + label + "-content-address@v1"),
        dependency_extraction_profile=dependency_profile,
        dependency_rules=(("embedded_artifact", targets),),
        validator=loads,
        dependency_extractor=occurrences)


def _selected_snapshot_validator(snapshot_builder, label):
    def validate(document):
        try:
            exact = _copy_exact(document)
            selected = snapshot_builder()[0]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise CausalA1EvidenceProfileRejected(
                label + " selected implementation is unavailable") from exc
        if exact != selected:
            _reject(label + " differs from its selected implementation")
        return exact

    return validate


def _reference_free_identity(raw):
    document = _loads_exact(
        raw, CI.validate_identity, "reference-free-canonical-identity")
    if tuple(_walk_references(document)):
        _reject("canonical identity contains an unregistered dependency")
    return document


def _reference_free_identity_occurrences(document):
    exact = CI.validate_identity(document)
    if tuple(_walk_references(exact)):
        _reject("canonical identity contains an unregistered dependency")
    return ()


def _reference_free_identity_profile():
    return CLOSURE.ArtifactProfile(
        artifact_schema=CI.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "reference-free-canonical-identity-content-address@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_reference_free_identity,
        dependency_extractor=_reference_free_identity_occurrences)


def _independent_c7_math(raw):
    if type(raw) is not bytes:
        _reject("independent C7 math profile requires exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            _reject("independent C7 math is not canonical exact JSON")
        body = document["body"]
        exact = C7._validate_math(
            document, body["logical_presentation"],
            body["primary_semantic_subject"], level=body["level"])
    except CausalA1EvidenceProfileRejected:
        raise
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            "independent C7 math failed its complete existing replay") \
            from exc
    if tuple(_walk_references(exact)):
        _reject("independent C7 math hides a compact dependency")
    return exact


def _independent_c7_math_occurrences(document):
    exact = _independent_c7_math(CI.canonical_bytes(document))
    if tuple(_walk_references(exact)):
        _reject("independent C7 math hides a compact dependency")
    return ()


def _validate_n_replay_document(document):
    predicates = {
        "left_unit", "right_unit", "dual_unit", "dual_involution",
        "simple_unit_pairing", "associativity_left_regular",
        "dual_anti_involution", "frobenius_left", "frobenius_right",
    }
    if (
            not isinstance(document, dict) or set(document) != {
                "schema", "checker", "outcome", "predicate", "witness"} or
            document.get("schema") != C6.INDEPENDENT.N_REPLAY.SCHEMA or
            document.get("checker") != C6.INDEPENDENT.N_REPLAY.CHECKER or
            document.get("outcome") not in {"PROVED", "DISPROVED"} or
            not isinstance(document.get("witness"), dict)):
        _reject("independent N replay changed its local result envelope")
    if document["outcome"] == "PROVED":
        if document["predicate"] is not None or document["witness"] != {}:
            _reject("proved independent N replay retained a failure witness")
    elif (
            document["predicate"] not in predicates or
            not document["witness"]):
        _reject("disproved independent N replay lost its named witness")
    return document


def _n_replay_loader(raw):
    document = _loads_exact(
        raw, _validate_n_replay_document, "independent-n-replay")
    if tuple(_walk_references(document)):
        _reject("independent N replay hides a compact dependency")
    return document


def _n_replay_occurrences(document):
    _n_replay_loader(CI.canonical_bytes(document))
    return ()


def _validate_matrix_transport_document(document, *, braided):
    independent = C6.INDEPENDENT
    expected_ring = (
        "symmetry-a1-independent-c6-parent-bound-r" if braided else
        "symmetry-a1-independent-c6-parent-bound-f")
    expected_category = (
        "candidate-independent-braiding-presentation" if braided else
        "candidate-independent-presentation")
    try:
        independent.DBS.validate_spec_v3(document)
    except Exception as exc:
        raise CausalA1EvidenceProfileRejected(
            "independent matrix transport is not exact spec@v3") from exc
    labels = document.get("labels")
    if (
            document.get("schema") != "spec@v3" or
            document.get("indexing") != "multiplicity@v2" or
            document.get("ring") != expected_ring or
            document.get("cat") != expected_category or
            not isinstance(labels, list) or not labels or
            labels != ["o%d" % index for index in range(len(labels))] or
            document.get("unit") != "o0" or
            document.get("multiplicity_free") is not True or
            document.get("unrecognised") != [] or
            not document.get("N") or not document.get("F") or
            (bool(document.get("R")) is not braided)):
        _reject("independent matrix transport changed its A1 local scope")
    if tuple(_walk_references(document)):
        _reject("independent matrix transport hides a compact dependency")
    return document


def _matrix_transport_loader(*, braided):
    label = "braided" if braided else "fusion"

    def loads(raw):
        return _loads_exact(
            raw,
            lambda document: _validate_matrix_transport_document(
                document, braided=braided),
            "independent-" + label + "-transport")

    return loads


def _matrix_transport_occurrences(*, braided):
    loads = _matrix_transport_loader(braided=braided)

    def occurrences(document):
        loads(CI.canonical_bytes(document))
        return ()

    return occurrences


def _kernel_input_loader(raw):
    document = _loads_exact(
        raw, C6.INDEPENDENT.RUNNER.validate_kernel_input,
        "independent-c6-kernel-input")
    if tuple(_walk_references(document)):
        _reject("independent C6 kernel input hides a compact dependency")
    return document


def _kernel_input_occurrences(document):
    _kernel_input_loader(CI.canonical_bytes(document))
    return ()


def _validate_kernel_output_local(document):
    runner = C6.INDEPENDENT.RUNNER
    required = {
        "schema", "package_id", "fusion_results", "braided_results",
        "fusion_execution_count", "braided_presentation_count",
        "braided_attempt_count", "braided_kernel_execution_count",
        *runner._KERNEL_TRUE_FIELDS, *runner._KERNEL_FALSE_FIELDS,
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != runner.KERNEL_OUTPUT_SCHEMA or
            not isinstance(document.get("package_id"), str) or
            not document["package_id"] or
            any(document[field] is not True
                for field in runner._KERNEL_TRUE_FIELDS) or
            any(document[field] is not False
                for field in runner._KERNEL_FALSE_FIELDS)):
        _reject("independent C6 kernel output crossed its local boundary")
    fusion = document["fusion_results"]
    braided = document["braided_results"]
    if (
            not isinstance(fusion, list) or not fusion or
            not isinstance(braided, list) or len(braided) != len(fusion) or
            document["fusion_execution_count"] != len(fusion) or
            document["braided_presentation_count"] != len(braided)):
        _reject("independent C6 kernel output changed its finite domain")
    f_stage = {}
    for row in fusion:
        if (
                not isinstance(row, dict) or
                set(row) != {"presentation_id", "fusion"} or
                not isinstance(row["presentation_id"], str) or
                not row["presentation_id"] or
                row["presentation_id"] in f_stage):
            _reject("independent C6 kernel output repeated an F subject")
        try:
            f_stage[row["presentation_id"]] = runner._validate_stage(
                row["fusion"], "independent C6 local F")
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalA1EvidenceProfileRejected(
                "independent C6 kernel output has an invalid F stage") \
                from exc
    attempts = 0
    executions = 0
    r_ids = set()
    parents = []
    for row in braided:
        if (
                not isinstance(row, dict) or set(row) != {
                    "presentation_id", "parent_fusion_presentation_id",
                    "fusion_parent", "braided_kernel_executed", "braided"} or
                not isinstance(row["presentation_id"], str) or
                not row["presentation_id"] or
                row["presentation_id"] in r_ids or
                row["parent_fusion_presentation_id"] not in f_stage):
            _reject("independent C6 kernel output changed an R subject")
        r_ids.add(row["presentation_id"])
        parent_id = row["parent_fusion_presentation_id"]
        parents.append(parent_id)
        parent = f_stage[parent_id]
        if row["fusion_parent"] != parent:
            _reject("independent C6 kernel output changed an F parent")
        if parent["outcome"] == "PROVED":
            attempts += 1
            try:
                runner._validate_stage(row["braided"], "independent C6 local R")
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalA1EvidenceProfileRejected(
                    "independent C6 kernel output has an invalid R stage") \
                    from exc
            if not isinstance(row["braided_kernel_executed"], bool):
                _reject("independent C6 kernel output malformed an R flag")
            if row["braided_kernel_executed"]:
                executions += 1
            elif row["braided"]["outcome"] != "INPUT_INVALID":
                _reject("independent C6 kernel output skipped a valid R stage")
        elif (
                row["braided"] is not None or
                row["braided_kernel_executed"] is not False):
            _reject("independent C6 kernel output ran R after failed F")
    if (
            set(parents) != set(f_stage) or len(parents) != len(set(parents)) or
            document["braided_attempt_count"] != attempts or
            document["braided_kernel_execution_count"] != executions):
        _reject("independent C6 kernel output changed parent accounting")
    if tuple(_walk_references(document)):
        _reject("independent C6 kernel output hides a compact dependency")
    return document


def _kernel_output_loader(raw):
    return _loads_exact(
        raw, _validate_kernel_output_local,
        "independent-c6-kernel-output-local")


def _kernel_output_occurrences(document):
    _kernel_output_loader(CI.canonical_bytes(document))
    return ()


def _validate_independent_input(document):
    try:
        body = document["body"]
        exact = C6.INDEPENDENT._validate_input_manifest(document, {
            "source_primary_qualification":
                body["source_primary_qualification"],
            "kernel_input": body["kernel_input"],
        })
        tuple(_walk_references(exact))
        return exact
    except CausalA1EvidenceProfileRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            "independent C6 input failed its existing local validator") \
            from exc


def _require_authority_false(value, label):
    if isinstance(value, dict):
        for key, item in value.items():
            if key.endswith("_authority") and item is not False:
                _reject(label + " acquired authority at " + key)
            if key == "scientific_verdict" and item != "NONE":
                _reject(label + " acquired a scientific verdict")
            _require_authority_false(item, label)
    elif isinstance(value, list):
        for item in value:
            _require_authority_false(item, label)


def _validate_v2_bundle_local(document):
    try:
        BUNDLE_V2._schema_validator().validate(document)
    except Exception as exc:
        raise CausalA1EvidenceProfileRejected(
            "A1 archived v2 bundle failed its strict schema") from exc
    body = document["body"]
    proposals = body["proposals"]
    accounting = body["proposal_accounting"]
    if (
            document["schema"] != BUNDLE_V2.SCHEMA or
            document["canonicalizer"] != BUNDLE_V2.CANONICALIZER or
            document["digest_algorithm"] != BUNDLE_V2.DIGEST_ALGORITHM or
            document["bundle_id"] != BUNDLE_V2._bundle_id(body) or
            body["authority"] != BUNDLE_V2.AUTHORITY or
            body["execution_outcome"] != "COMPLETED" or
            not isinstance(proposals, list) or len(proposals) != 1 or
            accounting["adapter_declared_normal_return_presentations_observed"]
                != 1 or
            accounting["complete_presentations_retained"] != 1 or
            accounting["distinct_complete_presentations"] != 1 or
            accounting["byte_duplicate_materializations"] != 0 or
            accounting["emitted_distinct_proposals"] != 1 or
            len(accounting["invocations"]) != 1 or
            body["certificate_candidates"] != [] or
            body["resume_frontiers"] != []):
        _reject("A1 archived v2 bundle changed its one-return local scope")
    _require_authority_false(document, "A1 archived v2 bundle")
    return document


def _validate_normal_return_replay_local(document):
    try:
        NORMAL_RETURN_REPLAY._schema_validator().validate(document)
    except Exception as exc:
        raise CausalA1EvidenceProfileRejected(
            "A1 normal-return replay failed its strict schema") from exc
    body = document["body"]
    if (
            document["schema"] != NORMAL_RETURN_REPLAY.SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            document["receipt_id"] !=
                NORMAL_RETURN_REPLAY._receipt_id(body) or
            body["authority"] != NORMAL_RETURN_REPLAY.AUTHORITY or
            body["authenticated_proposition"] !=
                NORMAL_RETURN_REPLAY.AUTHENTICATED_PROPOSITION or
            body["solver_route_profile"] != NORMAL_RETURN_REPLAY.A1_ROUTE or
            body["invocation_ordinal"] != 1 or
            body["adapter_normal_return_batch_authenticated"] is not True or
            body["adapter_normal_return_batch_retention_authenticated"] is not
                True or
            body["authenticated_normal_return_presentation_count"] != 1 or
            body["distinct_proposal_count"] != 1 or
            body["byte_duplicate_materialization_count"] != 0 or
            len(body["proposal_artifacts"]) != 1 or
            len(body["reconstructed_presentations"]) != 1):
        _reject("A1 normal-return replay changed its one-return local scope")
    _require_authority_false(document, "A1 normal-return replay")
    return document


def _validate_real_batch_bridge_local(document):
    required_body = {
        "authority", "request_reference", "v1_proposal_bundle_reference",
        "v2_proposal_bundle_reference",
        "normal_return_replay_receipt_reference", "solver_route_profile",
        "bridged_declared_invocation_count", "v1_bundle_identity_preserved",
        "v2_bundle_identity_preserved", "normal_return_replay_completed",
        "producer_or_solver_reinvoked", "category_verifier_replayed",
        "source_adapter_factory_authenticated",
        "producer_normal_return_causally_established",
        "causal_invocation_provenance_authority", "process_local_only",
        "durable_handoff_authority",
        "arbitrary_interruption_losslessness_authority",
        "raw_candidate_disposition_authority", "coverage_authority",
        "equivalence_authority", "scientific_verdict", "verdict_authority",
        "category_identity_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "bridge_id",
                "body"} or
            document.get("schema") != REAL_BATCH_BRIDGE.SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        _reject("A1 real-batch bridge changed its local envelope")
    body = document["body"]
    if (
            document["bridge_id"] != REAL_BATCH_BRIDGE._bridge_id(body) or
            body["authority"] != REAL_BATCH_BRIDGE.AUTHORITY or
            body["solver_route_profile"] != NORMAL_RETURN_REPLAY.A1_ROUTE or
            body["bridged_declared_invocation_count"] != 1 or
            any(body[field] is not True for field in (
                "v1_bundle_identity_preserved", "v2_bundle_identity_preserved",
                "normal_return_replay_completed", "process_local_only")) or
            any(body[field] is not False for field in (
                "producer_or_solver_reinvoked", "category_verifier_replayed",
                "source_adapter_factory_authenticated",
                "producer_normal_return_causally_established"))):
        _reject("A1 real-batch bridge changed its one-return local scope")
    _require_authority_false(document, "A1 real-batch bridge")
    return document


def _component_bytes_loader(raw):
    if type(raw) is not bytes or not raw:
        _reject("A1 attempt producer component requires nonempty exact bytes")
    return raw


def _component_bytes_occurrences(raw):
    _component_bytes_loader(raw)
    return ()


def _validate_local_kernel_document(kernel, *, braided):
    local = C6.PRIMARY.LOCAL
    schema = local.R_KERNEL_SCHEMA if braided else local.F_KERNEL_SCHEMA
    label = "R" if braided else "F"
    try:
        local._validate_schema(kernel, schema)
        if kernel["scope"] != (
                local.R_KERNEL_SCOPE if braided else local.F_KERNEL_SCOPE):
            _reject(label + " local kernel scope changed")
        local._validate_authority_flags(kernel)
        local._validate_stage(kernel["contract"], label + " contract")
        if not braided:
            if kernel["contract"]["outcome"] != "PROVED":
                if (
                        kernel["fusion"] is not None or
                        kernel["fusion_predicate_evaluated"] is not False or
                        kernel["outcome"] !=
                            kernel["contract"]["outcome"]):
                    _reject("F local kernel continued after contract failure")
            else:
                if (
                        kernel["fusion"] is None or
                        kernel["fusion_predicate_evaluated"] is not True):
                    _reject("F local kernel omitted fusion evaluation")
                local._validate_stage(kernel["fusion"], "F fusion")
                if kernel["outcome"] != kernel["fusion"]["outcome"]:
                    _reject("F local kernel outcome changed")
            return kernel
        if (
                kernel["fusion_validity_recomputed"] is not False or
                kernel["pentagon_replayed"] is not False):
            _reject("R local kernel replayed its proved fusion parent")
        if kernel["contract"]["outcome"] != "PROVED":
            if (
                    kernel["parent_binding"] is not None or
                    kernel["braided"] is not None or
                    kernel["parent_fusion_receipt_consumed"] is not False or
                    kernel["parent_fusion_kernel_consumed"] is not False or
                    kernel["braided_child_predicate_evaluated"] is not False or
                    kernel["outcome"] != kernel["contract"]["outcome"]):
                _reject("R local kernel continued after contract failure")
            return kernel
        if (
                kernel["parent_binding"] is None or
                kernel["parent_fusion_receipt_consumed"] is not True or
                kernel["parent_fusion_kernel_consumed"] is not True):
            _reject("R local kernel omitted its typed fusion parent")
        local._validate_stage(kernel["parent_binding"], "R parent binding")
        if kernel["parent_binding"]["outcome"] != "PROVED":
            if (
                    kernel["braided"] is not None or
                    kernel["braided_child_predicate_evaluated"] is not False or
                    kernel["outcome"] !=
                        kernel["parent_binding"]["outcome"]):
                _reject("R local kernel continued after parent failure")
            return kernel
        if (
                kernel["braided"] is None or
                kernel["braided_child_predicate_evaluated"] is not True):
            _reject("R local kernel omitted braided evaluation")
        local._validate_stage(kernel["braided"], "R braided")
        if kernel["outcome"] != kernel["braided"]["outcome"]:
            _reject("R local kernel outcome changed")
        return kernel
    except CausalA1EvidenceProfileRejected:
        raise
    except (KeyError, TypeError, ValueError,
            local.jsonschema.ValidationError) as exc:
        raise CausalA1EvidenceProfileRejected(
            label + " local kernel failed structural replay") from exc


def _local_kernel_loader(*, braided):
    def loads(raw):
        if type(raw) is not bytes:
            _reject("local kernel profile requires exact bytes")
        try:
            kernel = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise CausalA1EvidenceProfileRejected(
                "local kernel profile requires exact JSON") from exc
        if CI.canonical_bytes(kernel) != raw:
            _reject("local kernel is not canonical exact JSON")
        exact = _validate_local_kernel_document(kernel, braided=braided)
        if tuple(_walk_references(exact)):
            _reject("local kernel hides a compact dependency")
        return exact

    return loads


def _local_kernel_occurrences(*, braided):
    loads = _local_kernel_loader(braided=braided)

    def occurrences(document):
        loads(CI.canonical_bytes(document))
        return ()

    return occurrences


def _validate_primary_sp2_document(spine):
    primary = C6.PRIMARY
    required = {
        "schema", "local_validity_dependency",
        "identity_computation_only", "fusion_validity_recomputed",
        "braided_validity_recomputed", "pentagon_replayed",
        "hexagon_replayed", "fusion_equivalence_ruleset",
        "braided_equivalence_ruleset", "subject_binding",
        "canonical_f_orbit_signature",
        "canonical_joint_fr_orbit_signature", "f_spine_identity",
        "r_spine_identity", "category_identity_authority",
        "independent_c7_authority", "release_authority",
    }
    dependency_fields = (
        ("physical_subject", "complete-exact-nfr-presentation@v1"),
        ("fusion_subject", "complete-exact-nf-presentation@v1"),
        ("fusion_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
        ("braided_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
        ("fusion_typed_kernel", primary.LOCAL.F_KERNEL_SCHEMA),
        ("braided_typed_kernel", primary.LOCAL.R_KERNEL_SCHEMA),
    )
    try:
        if (
                not isinstance(spine, dict) or set(spine) != required or
                spine["schema"] != primary.PRIMARY_SP2_SCHEMA or
                spine["identity_computation_only"] is not True or
                spine["fusion_validity_recomputed"] is not False or
                spine["braided_validity_recomputed"] is not False or
                spine["pentagon_replayed"] is not False or
                spine["hexagon_replayed"] is not False or
                spine["fusion_equivalence_ruleset"] != "equivalence@v1" or
                spine["braided_equivalence_ruleset"] !=
                    "equivalence@v1-joint-fr-gauge@2" or
                spine["category_identity_authority"] is not False or
                spine["independent_c7_authority"] is not False or
                spine["release_authority"] is not False):
            _reject("primary SP2 local envelope changed")
        binding = spine["subject_binding"]
        if (
                not isinstance(binding, dict) or
                set(binding) != {"artifact_schema", "byte_count", "sha256"} or
                binding["artifact_schema"] !=
                    primary.ADAPTER.BRAIDED_PRESENTATION_PROFILE or
                type(binding["byte_count"]) is not int or
                binding["byte_count"] < 0 or
                not isinstance(binding["sha256"], str) or
                len(binding["sha256"]) != 64 or
                any(character not in "0123456789abcdef"
                    for character in binding["sha256"])):
            _reject("primary SP2 subject binding changed")
        dependency = spine["local_validity_dependency"]
        if (
                not isinstance(dependency, dict) or
                set(dependency) != {
                    "schema", "physical_subject", "fusion_subject",
                    "fusion_validity_receipt", "braided_validity_receipt",
                    "fusion_typed_kernel", "braided_typed_kernel",
                    "fusion_validity_outcome", "braided_validity_outcome"} or
                dependency["schema"] !=
                    primary.PRIMARY_SP2_DEPENDENCY_SCHEMA or
                dependency["fusion_validity_outcome"] != "PROVED" or
                dependency["braided_validity_outcome"] != "PROVED"):
            _reject("primary SP2 local-validity dependency changed")
        for field, schema in dependency_fields:
            primary._validate_reference(
                dependency[field], schema, "primary SP2 " + field)
        f_identity = spine["f_spine_identity"]
        r_identity = spine["r_spine_identity"]
        primary.K2.validate_spine_identity(f_identity, expected_level="F")
        primary.K2.validate_spine_identity(r_identity, expected_level="R")
        if (
                f_identity["payload"]["canonical_f_orbit_signature"] !=
                    spine["canonical_f_orbit_signature"] or
                r_identity["payload"]["canonical_f_orbit_signature"] !=
                    spine["canonical_f_orbit_signature"] or
                r_identity["payload"][
                    "canonical_joint_fr_orbit_signature"] !=
                    spine["canonical_joint_fr_orbit_signature"] or
                primary.K2.expected_f_parent_identity(r_identity) !=
                    f_identity):
            _reject("primary SP2 internal F/R identity join changed")
        based_ring = f_identity["payload"]["based_ring_identity"]["payload"]
        expected_f = primary.K2.mint_spine_identity(
            "F", based_ring["labels"], based_ring["unit"], based_ring["N"],
            canonical_f_orbit_signature=
                spine["canonical_f_orbit_signature"])
        expected_r = primary.K2.mint_spine_identity(
            "R", based_ring["labels"], based_ring["unit"], based_ring["N"],
            canonical_f_orbit_signature=
                spine["canonical_f_orbit_signature"],
            canonical_joint_fr_orbit_signature=
                spine["canonical_joint_fr_orbit_signature"])
        if f_identity != expected_f or r_identity != expected_r:
            _reject("primary SP2 identities do not remint exactly")
        return spine
    except CausalA1EvidenceProfileRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1EvidenceProfileRejected(
            "primary SP2 failed local structural replay") from exc


def _reject_duplicate_keys(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            _reject("released package evidence contains a duplicate JSON key")
        value[key] = item
    return value


def _reject_nonfinite_constant(value):
    _reject("released package evidence contains non-finite JSON: " + value)


def _require_finite_json(value):
    if isinstance(value, float) and not math.isfinite(value):
        _reject("released package evidence contains a non-finite number")
    if isinstance(value, dict):
        for item in value.values():
            _require_finite_json(item)
    elif isinstance(value, list):
        for item in value:
            _require_finite_json(item)


def _require_reference_free(value):
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            _reject("released package leaf hides a compact dependency")
        for item in value.values():
            _require_reference_free(item)
    elif isinstance(value, list):
        for item in value:
            _require_reference_free(item)


def _package_leaf_loader(expected_schema, *, canonical):
    def loads(raw):
        if type(raw) is not bytes:
            _reject("released package leaf requires exact bytes")
        try:
            if canonical:
                document = CI.loads_exact_json(raw.decode("utf-8"))
                if CI.canonical_bytes(document) != raw:
                    _reject("released package leaf is not canonical exact JSON")
            else:
                document = json.loads(
                    raw.decode("utf-8"),
                    object_pairs_hook=_reject_duplicate_keys,
                    parse_constant=_reject_nonfinite_constant)
                _require_finite_json(document)
        except CausalA1EvidenceProfileRejected:
            raise
        except (UnicodeError, TypeError, ValueError) as exc:
            raise CausalA1EvidenceProfileRejected(
                "released package leaf is not exact JSON") from exc
        if (
                not isinstance(document, dict) or
                document.get("schema") != expected_schema):
            _reject("released package leaf changed artifact schema")
        _require_reference_free(document)
        return document

    return loads


def _package_leaf_occurrences(expected_schema):
    def occurrences(document):
        if (
                not isinstance(document, dict) or
                document.get("schema") != expected_schema):
            _reject("released package leaf changed artifact schema")
        _require_reference_free(document)
        return ()

    return occurrences


def _package_leaf_profile(schema, *, canonical):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile=(
            "autotqft-exact-json@v1" if canonical else
            "duplicate-key-rejecting-json-bytes@v1"),
        identity_validation_profile=(
            "a1-released-package-reference-free-content-address@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_package_leaf_loader(schema, canonical=canonical),
        dependency_extractor=_package_leaf_occurrences(schema))


def _coordinate_blob_profile(schema, decoder, label):
    def loads(raw):
        if type(raw) is not bytes:
            _reject(label + " coordinate blob requires exact bytes")
        try:
            decoding = decoder(raw)
            document = decoding["physical_blob"]["payload"]
        except (KeyError, TypeError, UnicodeError, ValueError) as exc:
            raise CausalA1EvidenceProfileRejected(
                label + " coordinate blob failed its existing decoder") \
                from exc
        if (
                not isinstance(document, dict) or
                document.get("schema") != schema or
                CI.canonical_bytes(document) != raw):
            _reject(label + " coordinate blob changed its exact document")
        if tuple(_walk_references(document)):
            _reject(label + " coordinate blob hides a compact dependency")
        return document

    def occurrences(document):
        exact = loads(CI.canonical_bytes(document))
        if tuple(_walk_references(exact)):
            _reject(label + " coordinate blob hides a compact dependency")
        return ()

    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "causal-a1-" + label + "-coordinate-blob-content-address@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=loads,
        dependency_extractor=occurrences)


def package_reference_free_artifact_profiles():
    """Describe raw package leaves; scientific joins stay package-owned."""
    return tuple(
        _package_leaf_profile(schema, canonical=True)
        for schema in CANONICAL_PACKAGE_LEAF_SCHEMAS) + tuple(
        _package_leaf_profile(schema, canonical=False)
        for schema in RAW_PACKAGE_LEAF_SCHEMAS)


def coordinate_blob_artifact_profiles():
    """Describe exact decoded coordinate blobs with no compact references."""
    return (
        _coordinate_blob_profile(
            C6.PRIMARY.N_ARTIFACT.BLOB_SCHEMA,
            C6.PRIMARY.N_ARTIFACT.decode_n_blob, "n"),
        _coordinate_blob_profile(
            C6.PRIMARY.F_ARTIFACT.BLOB_SCHEMA,
            C6.PRIMARY.F_ARTIFACT.decode_f_blob, "f"),
        _coordinate_blob_profile(
            C6.PRIMARY.R_ARTIFACT.BLOB_SCHEMA,
            C6.PRIMARY.R_ARTIFACT.decode_r_blob, "r"),
    )


def independent_c7_math_artifact_profile():
    """Describe a self-contained, fully replayed independent C7 transcript."""
    return CLOSURE.ArtifactProfile(
        artifact_schema=C7.C7.MATH_SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "causal-a1-independent-c7-complete-math-replay@v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_independent_c7_math,
        dependency_extractor=_independent_c7_math_occurrences)


def primary_sp2_artifact_profiles():
    """Describe local SP2 structure; its parent profile owns byte joins."""
    local = C6.PRIMARY.LOCAL
    return (
        CLOSURE.ArtifactProfile(
            artifact_schema=local.F_KERNEL_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-primary-f-kernel-local-structure@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_local_kernel_loader(braided=False),
            dependency_extractor=_local_kernel_occurrences(braided=False)),
        CLOSURE.ArtifactProfile(
            artifact_schema=local.R_KERNEL_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-primary-r-kernel-local-structure@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_local_kernel_loader(braided=True),
            dependency_extractor=_local_kernel_occurrences(braided=True)),
        _profile(
            C6.PRIMARY.PRIMARY_SP2_SCHEMA,
            _validate_primary_sp2_document, PRIMARY_SP2_TARGETS,
            "primary-sp2-local-structure",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
    )


def primary_dependency_artifact_profiles():
    """Describe typed transport and primary implementation dependencies."""
    return (
        _profile(
            C6.PRIMARY.TRANSPORT_SCHEMA,
            C6.PRIMARY.validate_transport,
            LOGICAL_TRANSPORT_TARGETS, "logical-nfr-transport",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.PRIMARY.IMPLEMENTATION_SCHEMA,
            C6.PRIMARY._validate_implementation,
            PRIMARY_IMPLEMENTATION_TARGETS,
            "primary-qualification-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
    )


def selected_implementation_artifact_profiles():
    """Describe three current A1 implementation source closures."""
    return (
        _profile(
            CONSTRUCTION.IMPLEMENTATION_SCHEMA,
            _selected_snapshot_validator(
                CONSTRUCTION._implementation_snapshot,
                "construction-membership-implementation"),
            IMPLEMENTATION_SOURCE_TARGETS,
            "construction-membership-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
            _selected_snapshot_validator(
                C6.PRIMARY.LOCAL._implementation_snapshot,
                "primary-local-validity-implementation"),
            IMPLEMENTATION_SOURCE_TARGETS,
            "primary-local-validity-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
            _selected_snapshot_validator(
                C6.INDEPENDENT.RUNNER.implementation_snapshot,
                "independent-c6-implementation"),
            IMPLEMENTATION_SOURCE_TARGETS,
            "independent-c6-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
    )


def c6_dependency_artifact_profiles():
    """Describe the finite C6 evidence subgraph below the common route.

    The N replay, matrix transports, and family-kernel documents are locally
    self-contained structures; their cross-document input/subject joins remain
    owned by the independent input, member, result, and process-local execution
    validators.  Likewise, the assurance
    source-closure document exposes its source-result compact reference but
    its historical inventory rows carry only id/length/digest triples.  This
    profile does not pretend those untyped rows are compact references.
    """
    independent = C6.INDEPENDENT
    return (
        CLOSURE.ArtifactProfile(
            artifact_schema=independent.N_REPLAY.SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-independent-n-replay-local-result@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_n_replay_loader,
            dependency_extractor=_n_replay_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=independent.F_TRANSPORT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-independent-f-transport-local-spec@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_matrix_transport_loader(braided=False),
            dependency_extractor=_matrix_transport_occurrences(
                braided=False)),
        CLOSURE.ArtifactProfile(
            artifact_schema=independent.R_TRANSPORT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-independent-r-transport-local-spec@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_matrix_transport_loader(braided=True),
            dependency_extractor=_matrix_transport_occurrences(
                braided=True)),
        CLOSURE.ArtifactProfile(
            artifact_schema=independent.RUNNER.KERNEL_INPUT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-independent-c6-kernel-input-structure@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_kernel_input_loader,
            dependency_extractor=_kernel_input_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=independent.RUNNER.KERNEL_OUTPUT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "causal-a1-independent-c6-kernel-output-local-structure@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_kernel_output_loader,
            dependency_extractor=_kernel_output_occurrences),
        _profile(
            independent.INPUT_SCHEMA, _validate_independent_input,
            INDEPENDENT_INPUT_TARGETS, "independent-c6-input",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            independent.MEMBER_SCHEMA, independent.validate_member,
            INDEPENDENT_MEMBER_TARGETS, "independent-c6-member",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            independent.SCHEMA, independent.validate_result,
            INDEPENDENT_RESULT_TARGETS, "independent-c6-result",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.PRIMARY.SOURCE.SCHEMA,
            C6.PRIMARY.SOURCE.validate_result,
            CONSTRUCTION_RESULT_TARGETS,
            "construction-membership-result",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.PRIMARY.SCHEMA, C6.PRIMARY.validate_result,
            PRIMARY_RESULT_TARGETS, "primary-qualification-result",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.SOURCE_CLOSURE_SCHEMA, C6.validate_source_closure,
            C6_SOURCE_CLOSURE_TARGETS, "c6-source-closure",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.IMPLEMENTATION_SCHEMA, C6.validate_implementation,
            C6_JOIN_IMPLEMENTATION_TARGETS, "c6-join-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.JOIN_CONTEXT_SCHEMA, C6.validate_join_context,
            C6_JOIN_CONTEXT_TARGETS, "c6-join-context",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.SCHEMA, C6.validate_result,
            C6_ASSURANCE_RESULT_TARGETS, "c6-assurance-result",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
    )


def a1_archive_artifact_profiles():
    """Describe the A1 attempt/archive subgraph without redoing persistence.

    Existing intent, terminal, archive-root, and selection validators retain
    their exact envelopes.  The v2 bundle, replay receipt, and bridge profiles
    validate strict local A1 normal-return structure; the existing physical
    attempt/archive reopen remains responsible for their request/bundle/owner
    cross-document joins.  No profile is a persistence or scientific claim.
    """
    return (
        _profile(
            BATCH_ARCHIVE.SELECTION_SCHEMA,
            BATCH_ARCHIVE.validate_selection_qualification,
            ARCHIVE_SELECTION_TARGETS, "a1-archive-selection",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            ATTEMPT.TERMINAL_SCHEMA, ATTEMPT.validate_terminal,
            ATTEMPT_TERMINAL_TARGETS, "a1-attempt-terminal",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            ATTEMPT.INTENT_SCHEMA, ATTEMPT.validate_intent,
            ATTEMPT_INTENT_TARGETS, "a1-attempt-intent",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            BATCH_ARCHIVE.ROOT_SCHEMA, BATCH_ARCHIVE.validate_archive_root,
            ARCHIVE_ROOT_TARGETS, "a1-normal-return-archive-root",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            BUNDLE_V2.SCHEMA, _validate_v2_bundle_local,
            V2_BUNDLE_TARGETS, "a1-v2-proposal-bundle-local",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            NORMAL_RETURN_REPLAY.SCHEMA,
            _validate_normal_return_replay_local,
            NORMAL_RETURN_REPLAY_TARGETS,
            "a1-normal-return-replay-local",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            REAL_BATCH_BRIDGE.SCHEMA, _validate_real_batch_bridge_local,
            REAL_BATCH_BRIDGE_TARGETS, "a1-real-batch-bridge-local",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        CLOSURE.ArtifactProfile(
            artifact_schema=ATTEMPT.COMPONENT_SCHEMA,
            media_type="application/octet-stream",
            byte_validation_profile="autotqft-exact-bytes@v1",
            identity_validation_profile=(
                "causal-a1-attempt-component-content-address@v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_component_bytes_loader,
            dependency_extractor=_component_bytes_occurrences),
    )


def all_a1_artifact_profiles():
    """Return the complete direct-profile set for the selected A1 route."""
    return (
        *common_source_artifact_profiles(),
        *immediate_dependency_artifact_profiles(),
        *package_reference_free_artifact_profiles(),
        *coordinate_blob_artifact_profiles(),
        independent_c7_math_artifact_profile(),
        *primary_sp2_artifact_profiles(),
        *primary_dependency_artifact_profiles(),
        *selected_implementation_artifact_profiles(),
        *c6_dependency_artifact_profiles(),
        *a1_archive_artifact_profiles(),
    )


def immediate_dependency_artifact_profiles():
    """Return the first typed layer below the four common source profiles."""
    return (
        _reference_free_identity_profile(),
        _profile(
            CONSTRUCTION.PACKAGE.SCHEMA,
            CONSTRUCTION.PACKAGE.validate_package,
            FAMILY_PACKAGE_TARGETS, "finite-family-package",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C6.PRIMARY.QUALIFICATION_SCHEMA,
            C6.PRIMARY.validate_qualification,
            PRIMARY_QUALIFICATION_TARGETS, "primary-qualification",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
        _profile(
            C7.IMPLEMENTATION_SCHEMA, C7.validate_implementation,
            C7_IMPLEMENTATION_TARGETS, "c7-implementation",
            dependency_profile=IMMEDIATE_DEPENDENCY_PROFILE),
    )


def common_source_artifact_profiles():
    """Return the four profiles directly selected by the common A1 route."""
    return (
        _profile(
            C6.MEMBER_SCHEMA, C6.validate_member, C6_MEMBER_TARGETS,
            "c6-member"),
        _profile(
            CONSTRUCTION.MEMBERSHIP_SCHEMA,
            CONSTRUCTION.validate_membership,
            CONSTRUCTION_MEMBERSHIP_TARGETS,
            "construction-membership"),
        _profile(
            C7.MEMBER_SCHEMA, C7.validate_member, C7_MEMBER_TARGETS,
            "c7-member"),
        _profile(
            C7.SCHEMA, C7.validate_result, C7_RESULT_TARGETS,
            "c7-result"),
    )
