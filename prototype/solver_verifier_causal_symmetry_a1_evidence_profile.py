"""Direct exact-dependency profiles for the A1 common-member source route.

The lane-neutral member points to four A1 evidence document types.  Their
existing validators establish each document's internal contract; these
profiles additionally retain every compact artifact-reference occurrence in
deterministic document order.  They do not resolve the transitive graph and
grant no scientific, admission, release, current-view, writer, or product
authority.  A later registry successor must provide typed profiles for every
declared target before any closed-artifact manifest can be built.
"""

from __future__ import annotations

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_c6_assurance as C6
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_contract as CONTRACT


DEPENDENCY_PROFILE = (
    "causal-a1-common-source-complete-direct-artifact-occurrences@v1")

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


def _profile(schema, validator, targets, label):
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
        dependency_extraction_profile=DEPENDENCY_PROFILE,
        dependency_rules=(("embedded_artifact", targets),),
        validator=loads,
        dependency_extractor=occurrences)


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
