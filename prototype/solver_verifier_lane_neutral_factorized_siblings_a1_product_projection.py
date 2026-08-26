"""Process-local product projection for the six-member release package.

This module is the narrow compatibility boundary between the lane-neutral
factorized-siblings/A1 package and a future package-neutral product
transaction.  It does not mint product records, current-view documents, or
writer authority.  Every returned row remains tied to the exact source
package and its closed artifact bytes.
"""

from __future__ import annotations

import hashlib

import canonical_identity as CI
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE


_SOURCE_BLIND_MODES = frozenset({
    "source_blind_discovery", "source_blind_production"})
_LANES = frozenset({"category_coordinates", "symmetry_coordinates"})
_ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"


class LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(ValueError):
    """The exact package could not be projected without changing meaning."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "product projection value is not exact JSON") from exc


def _reference_matches_raw(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " is not an exact artifact reference") from exc
    if type(raw) is not bytes:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " differs from its exact bytes")
    return raw


def _load_json_artifact(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " is absent from the source package") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            label + " is not canonical JSON")
    return document


def _validate_origin(document, artifacts, lane):
    fields = {
        "schema", "canonicalizer", "digest_algorithm", "origin_id", "body"}
    body_fields = {
        "authority", "lane", "route", "source_mode", "input_artifacts",
        "producer_artifacts", "raw_origin_id", "solver_index",
        "proposal_artifact", "scientific_verdict", "coverage_authority",
        "equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (
            type(document) is not dict or set(document) != fields or
            document["schema"] != _ORIGIN_SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            type(document["body"]) is not dict or
            set(document["body"]) != body_fields):
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "package proposal origin changed shape")
    body = document["body"]
    if (
            body["authority"] !=
                "untrusted_proposal_origin_no_verdict_no_identity_no_writer" or
            body["lane"] != lane or lane not in _LANES or
            type(body["route"]) is not str or not body["route"] or
            body["source_mode"] not in _SOURCE_BLIND_MODES or
            type(body["raw_origin_id"]) is not str or
            not body["raw_origin_id"] or
            type(body["solver_index"]) is not int or
            body["solver_index"] < 1 or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "package proposal origin is not source-blind and authority-free")
    for field in ("input_artifacts", "producer_artifacts"):
        references = body[field]
        if (
                type(references) is not list or not references or
                len({row["artifact_id"] for row in references}) !=
                    len(references)):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "package proposal origin has invalid " + field)
        for reference in references:
            try:
                raw = artifacts[reference["artifact_id"]]
            except (KeyError, TypeError) as exc:
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "package proposal origin dependency is absent") from exc
            _reference_matches_raw(
                reference, raw, "package proposal origin dependency")
    try:
        proposal_raw = artifacts[body["proposal_artifact"]["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "package proposal origin presentation is absent") from exc
    _reference_matches_raw(
        body["proposal_artifact"], proposal_raw,
        "package proposal origin presentation")
    expected_id = "proposal-origin-sha256-" + hashlib.sha256(
        CI.canonical_bytes([
            "autotqft-scientific-proposal-origin@v1", body])).hexdigest()
    if document["origin_id"] != expected_id:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "package proposal origin address changed")
    return body["source_mode"]


def _project_impl(resolved_package):
    if type(resolved_package) is not \
            PACKAGE.ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "projection requires the exact resolved six-member package type")
    document = resolved_package.document
    artifacts = {
        artifact_id: resolved_package.artifact_bytes(artifact_id)
        for artifact_id in resolved_package.artifact_ids}
    PACKAGE.validate_package_with_artifacts(document, artifacts)
    expected_ids = {
        reference["artifact_id"]
        for reference in document["body"]["artifact_index"]}
    if set(artifacts) != expected_ids:
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "resolved package bytes differ from its complete artifact index")
    package_reference = PACKAGE.package_reference(document)
    assurances = {}
    for reference in document["body"]["assurances"]:
        raw = artifacts[reference["artifact_id"]]
        _reference_matches_raw(reference, raw, "qualified package assurance")
        assurance = PACKAGE.loads_assurance(raw)
        if PACKAGE.assurance_reference(assurance) != reference:
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "qualified package assurance address changed")
        assurances[reference["artifact_id"]] = assurance

    rows = []
    observed_lanes = set()
    observed_assurances = set()
    for category in document["body"]["category_classes"]:
        level = category["level"]
        identity = category["mathematical_category_identity"]
        RELEASE.validate_mathematical_identity(identity, expected_level=level)
        presentations = []
        for qualified in category["qualified_members"]:
            assurance_reference = qualified["assurance_claim"]
            try:
                assurance = assurances[assurance_reference["artifact_id"]]
            except KeyError as exc:
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "category class references an absent assurance") from exc
            body = assurance["body"]
            membership = _copy_exact(body["membership_claim"])
            if (
                    qualified["membership_claim"] != membership or
                    body["category_level"] != level or
                    not CI.compare_identity_for_write(
                        identity, body["mathematical_category_identity"])):
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "category class changed a qualified presentation")
            physical = body["physical_presentation"]
            modes = set()
            for origin_reference in body["origin_artifacts"]:
                origin = _load_json_artifact(
                    artifacts, origin_reference, "qualified proposal origin")
                modes.add(_validate_origin(
                    origin, artifacts, body["source_lane"]))
            if not modes:
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "qualified presentation has no source-blind origin")
            observed_lanes.add(body["source_lane"])
            observed_assurances.add(assurance_reference["artifact_id"])
            presentations.append({
                "membership_claim": _copy_exact(membership),
                "logical_presentation": _copy_exact(
                    body["logical_presentation"]),
                "physical_presentations": [_copy_exact(physical)],
                "assurance_occurrences": [{
                    "assurance_claim": _copy_exact(assurance_reference),
                    "physical_presentation": _copy_exact(physical),
                    "origin_artifacts": _copy_exact(
                        body["origin_artifacts"]),
                    "source_release_package": _copy_exact(
                        package_reference),
                    "source_lane": body["source_lane"],
                    "source_modes": sorted(modes),
                }],
            })
        presentations.sort(
            key=lambda row: row["membership_claim"]["artifact_id"])
        rows.append({
            "category_level": level,
            "mathematical_category_identity": _copy_exact(identity),
            "qualified_presentations": presentations,
        })
    if (
            len(rows) != 9 or
            sum(len(row["qualified_presentations"]) for row in rows) != 12 or
            observed_assurances != set(assurances) or
            sorted(observed_lanes) != document["body"]["source_lanes"]):
        raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
            "product projection changed package class/support accounting")
    return document, package_reference, rows, artifacts


def _seal_routes():
    local_names = (
        "_copy_exact", "_reference_matches_raw", "_load_json_artifact",
        "_validate_origin", "_project_impl")
    local_functions = {name: globals()[name] for name in local_names}
    local_contracts = {
        name: (
            value.__code__, value.__defaults__,
            None if value.__kwdefaults__ is None else dict(value.__kwdefaults__))
        for name, value in local_functions.items()}
    dependency_owners = {
        "CI": CI, "CONTRACT": CONTRACT, "PACKAGE": PACKAGE,
        "RELEASE": RELEASE, "hashlib": hashlib}
    dependency_callpoints = (
        (CI, "canonical_bytes", CI.canonical_bytes),
        (CI, "loads_exact_json", CI.loads_exact_json),
        (CI, "compare_identity_for_write", CI.compare_identity_for_write),
        (CONTRACT, "_validate_artifact_reference",
         CONTRACT._validate_artifact_reference),
        (CONTRACT, "artifact_reference", CONTRACT.artifact_reference),
        (PACKAGE, "validate_package_with_artifacts",
         PACKAGE.validate_package_with_artifacts),
        (PACKAGE, "loads_assurance", PACKAGE.loads_assurance),
        (PACKAGE, "package_reference", PACKAGE.package_reference),
        (PACKAGE, "assurance_reference", PACKAGE.assurance_reference),
        (RELEASE, "validate_mathematical_identity",
         RELEASE.validate_mathematical_identity),
        (hashlib, "sha256", hashlib.sha256),
    )
    resolved_type = (
        PACKAGE.ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage)
    resolved_type_contract = (
        resolved_type.document,
        resolved_type.artifact_ids,
        resolved_type.artifact_bytes,
    )
    constants = (
        _SOURCE_BLIND_MODES, _LANES, _ORIGIN_SCHEMA,
        PACKAGE.SCHEMA, PACKAGE.ASSURANCE_SCHEMA)
    projection_type = None
    projection_type_contract = None

    def require_callpoints():
        if any(globals().get(name) is not value
               for name, value in dependency_owners.items()):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "product projection dependency owner changed")
        if any(globals().get(name) is not value
               for name, value in local_functions.items()):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "product projection local callpoint changed")
        for name, value in local_functions.items():
            code, defaults, kwdefaults = local_contracts[name]
            if (
                    value.__code__ is not code or
                    value.__defaults__ != defaults or
                    (None if value.__kwdefaults__ is None else
                     dict(value.__kwdefaults__)) != kwdefaults):
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "product projection local function contract changed")
        if any(getattr(owner, name) is not expected
               for owner, name, expected in dependency_callpoints):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "product projection dependency callpoint changed")
        if (
                getattr(
                    PACKAGE,
                    "ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage")
                    is not resolved_type or
                (
                    resolved_type.document,
                    resolved_type.artifact_ids,
                    resolved_type.artifact_bytes,
                ) != resolved_type_contract):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "resolved package interface changed")
        if constants != (
                _SOURCE_BLIND_MODES, _LANES, _ORIGIN_SCHEMA,
                PACKAGE.SCHEMA, PACKAGE.ASSURANCE_SCHEMA):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "product projection protocol constant changed")
        if (
                projection_type is None or
                projection_type_contract is None or
                tuple((name, projection_type.__dict__.get(name))
                      for name, _value in projection_type_contract) !=
                    projection_type_contract):
            raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                "product projection process-local interface changed")
        PACKAGE._require_callpoints()

    canonical_bytes = CI.canonical_bytes
    loads_exact_json = CI.loads_exact_json

    class LaneNeutralFactorizedSiblingsA1ProductProjection:
        """Immutable authority-free view over one exact source package."""

        __slots__ = (
            "_package_document_raw", "_package_reference_raw", "_rows_raw",
            "_artifact_bytes", "_sealed")

        def __new__(cls, *_arguments, **_keywords):
            raise TypeError("product projections are minted by the public route")

        def __setattr__(self, _name, _value):
            raise AttributeError("product projections are immutable")

        def __reduce__(self):
            raise TypeError("product projections are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("product projections are process-local")

        @property
        def source_release_package_document(self):
            return loads_exact_json(
                self._package_document_raw.decode("utf-8"))

        @property
        def source_release_package(self):
            return loads_exact_json(
                self._package_reference_raw.decode("utf-8"))

        @property
        def category_classes(self):
            return loads_exact_json(self._rows_raw.decode("utf-8"))

        @property
        def artifact_ids(self):
            return tuple(sorted(self._artifact_bytes))

        def artifact_bytes(self, artifact_id):
            try:
                return self._artifact_bytes[artifact_id]
            except KeyError as exc:
                raise LaneNeutralFactorizedSiblingsA1ProductProjectionRejected(
                    "artifact is outside the projected package") from exc

        @property
        def scientific_authority(self):
            return False

        @property
        def current_view_authority(self):
            return False

        @property
        def writer_authority(self):
            return False

        @property
        def product_authority(self):
            return False

    projection_type = LaneNeutralFactorizedSiblingsA1ProductProjection
    projection_type_contract = tuple(
        (name, projection_type.__dict__[name]) for name in (
            "__new__", "__setattr__", "__reduce__", "__reduce_ex__",
            "source_release_package_document", "source_release_package",
            "category_classes", "artifact_ids", "artifact_bytes",
            "scientific_authority", "current_view_authority",
            "writer_authority", "product_authority"))
    project_impl = _project_impl

    def project_release_package(resolved_package):
        """Validate and normalize one package without publishing anything."""
        require_callpoints()
        package, package_reference, rows, artifacts = project_impl(
            resolved_package)
        instance = object.__new__(projection_type)
        object.__setattr__(
            instance, "_package_document_raw", canonical_bytes(package))
        object.__setattr__(
            instance, "_package_reference_raw",
            canonical_bytes(package_reference))
        object.__setattr__(instance, "_rows_raw", canonical_bytes(rows))
        object.__setattr__(instance, "_artifact_bytes", dict(artifacts))
        object.__setattr__(instance, "_sealed", True)
        return instance

    return (
        require_callpoints, projection_type, project_release_package)


(
    _require_callpoints,
    LaneNeutralFactorizedSiblingsA1ProductProjection,
    project_release_package,
) = _seal_routes()
del _seal_routes
