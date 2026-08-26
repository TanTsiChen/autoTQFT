"""Typed exact-dependency profiles for the A1 common-member source route.

The lane-neutral member points to four A1 evidence document types.  Their
existing validators establish each document's internal contract; these
profiles additionally retain every compact artifact-reference occurrence in
deterministic document order.  They do not resolve the transitive graph and
grant no scientific, admission, release, current-view, writer, or product
authority.  The immediate layer below those documents covers only schemas
with existing pure validators, plus canonical identities whose payloads are
proved reference-free.  A later registry successor must still provide typed
profiles for every remaining declared target before a closed-artifact
manifest can be built.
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

C7_RESULT_TARGETS = tuple(sorted({
    "canonical-identity@v1",
    C7.C6_ASSURANCE.SCHEMA,
    C7.IMPLEMENTATION_SCHEMA,
    C7.MEMBER_SCHEMA,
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

C7_IMPLEMENTATION_TARGETS = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)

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
