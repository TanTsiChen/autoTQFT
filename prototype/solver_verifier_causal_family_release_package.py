"""Durable root for one fresh causal-family verifier qualification.

The source solver package is immutable input.  A fresh verifier process loads
that package, computes primary identity, independent C6, independent C7, and
admission once, performs the exact ADR-0042 release-basis join, then calls this
module to publish every resulting artifact object before one qualification
package root.

The package is still pre-activation.  Fresh execution and complete artifact
reachability do not authenticate the implementation bytes, select a current
database transaction, or grant release/writer/product authority.
"""

import hashlib
import os
import re

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_family_release_qualification as QUALIFICATION
import solver_verifier_causal_finite_family_package as SOURCE_PACKAGE
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-family-release-package@v1-candidate"
DRIVER_SCHEMA = (
    "scientific-causal-family-fresh-verifier-driver-source@v1-candidate")
AUTHORITY = (
    "durable_family_verifier_qualification_candidate_"
    "no_fresh_process_authority_no_trust_no_current_view_no_writer")
PACKAGE_PREFIX = "causal-family-release-package-sha256-"
PACKAGE_TAG = "autotqft-causal-family-release-package@v1"
PACKAGE_CONTENT_TAG = (
    "autotqft-causal-family-release-package-content@v1")
ROUTING_DESCRIPTOR_SCHEMA = (
    "scientific-causal-product-routing-descriptor@v1-candidate")
ROUTING_DESCRIPTOR_PREFIX = "causal-product-routing-descriptor-sha256-"
ROUTING_DESCRIPTOR_TAG = "autotqft-causal-product-routing-descriptor@v1"
ROUTING_BINDING_SCHEMA = (
    "scientific-causal-product-routing-binding@v1-candidate")

_ROOT_DIRECTORY = "causal-family-release-qualifications"

_OPAQUE_JSON_SOURCE_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}

_LEVEL_TOKEN = re.compile(r"^[A-Z][A-Z0-9_]*$")
_PROFILE_TOKEN = re.compile(r"^[a-z0-9][a-z0-9._@-]*$")
_LANE_TOKEN = re.compile(r"^[a-z][a-z0-9_]*$")

_TRUE_FIELDS = (
    "source_family_package_exactly_bound",
    "fresh_family_verifier_driver_source_bound",
    "primary_family_identity_result_bound",
    "independent_c6_family_replay_result_bound",
    "independent_c7_family_replay_result_bound",
    "candidate_admission_result_bound",
    "release_basis_join_result_bound",
    "all_qualification_artifacts_indexed",
    "all_indexed_artifacts_reachable_from_declared_roots",
    "objects_first_root_last_publication_required",
)

_FALSE_FIELDS = (
    "solver_invoked_by_fresh_verifier",
    "implementation_trust_established",
    "complete_execution_source_closure_established",
    "independent_package_reader_established",
    "fresh_process_composite_assurance_established",
    "physical_publication_observation_self_authenticated",
    "released_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "scientific_census_authority",
)


class CausalFamilyReleasePackageRejected(ValueError):
    """The fresh verifier package or its physical archive failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _descriptor_id(body):
    return ROUTING_DESCRIPTOR_PREFIX + _sha256(
        CI.canonical_bytes([ROUTING_DESCRIPTOR_TAG, body]))


def _bridge_key(row):
    return (
        row["category_level"], row["categorical_profile"],
        row["mathematical_ruleset"])


def validate_routing_descriptor(document):
    """Validate a path-free package-declared scientific profile domain."""
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "descriptor_id", "body"} or
            exact["schema"] != ROUTING_DESCRIPTOR_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor envelope changed")
    body = exact["body"]
    if (
            set(body) != {
                "activation", "authority", "release_package_schema",
                "source_lane", "contained_membership_bridge_domain",
                "domain_derivation_rule", "category_validity_authority",
                "category_identity_authority", "released_writer_authority",
                "product_authority"} or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] !=
                "package_declared_profile_routing_only_no_scientific_"
                "or_writer_authority" or
            body["release_package_schema"] != SCHEMA or
            not isinstance(body["source_lane"], str) or
            _LANE_TOKEN.fullmatch(body["source_lane"]) is None or
            body["domain_derivation_rule"] !=
                "qualification-category-classes-exact-projection@v1" or
            any(body[field] is not False for field in (
                "category_validity_authority", "category_identity_authority",
                "released_writer_authority", "product_authority"))):
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor crossed its claim boundary")
    domain = body["contained_membership_bridge_domain"]
    if not isinstance(domain, list) or not domain:
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor has an empty profile domain")
    expected_fields = {
        "category_level", "categorical_profile", "mathematical_ruleset"}
    for row in domain:
        if (
                not isinstance(row, dict) or set(row) != expected_fields or
                not isinstance(row["category_level"], str) or
                _LEVEL_TOKEN.fullmatch(row["category_level"]) is None or
                not isinstance(row["categorical_profile"], str) or
                _PROFILE_TOKEN.fullmatch(row["categorical_profile"]) is None or
                not isinstance(row["mathematical_ruleset"], str) or
                _PROFILE_TOKEN.fullmatch(row["mathematical_ruleset"]) is None):
            raise CausalFamilyReleasePackageRejected(
                "product routing descriptor contains a nonlogical token")
    keys = [_bridge_key(row) for row in domain]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor domain is not canonical")
    if exact["descriptor_id"] != _descriptor_id(body):
        raise CausalFamilyReleasePackageRejected(
            "product routing descriptor address changed")
    return exact


def _routing_descriptor(qualification):
    qualification = QUALIFICATION.validate_result(qualification)
    domain = {}
    for category in qualification["body"]["category_classes"]:
        payload = category["mathematical_category_identity"]["payload"]
        row = {
            "category_level": category["level"],
            "categorical_profile": payload["categorical_profile"],
            "mathematical_ruleset": payload["mathematical_ruleset"],
        }
        domain[_bridge_key(row)] = row
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": (
            "package_declared_profile_routing_only_no_scientific_"
            "or_writer_authority"),
        "release_package_schema": SCHEMA,
        "source_lane": qualification["body"]["source_lane"],
        "contained_membership_bridge_domain": [
            domain[key] for key in sorted(domain)],
        "domain_derivation_rule": (
            "qualification-category-classes-exact-projection@v1"),
        "category_validity_authority": False,
        "category_identity_authority": False,
        "released_writer_authority": False,
        "product_authority": False,
    }
    return validate_routing_descriptor({
        "schema": ROUTING_DESCRIPTOR_SCHEMA,
        "descriptor_id": _descriptor_id(body),
        "body": body,
    })


def _package_content_root(core_body):
    return _sha256(CI.canonical_bytes([PACKAGE_CONTENT_TAG, core_body]))


def _package_id_from_binding(routing_descriptor, content_root):
    validate_routing_descriptor(routing_descriptor)
    if (
            not isinstance(content_root, str) or len(content_root) != 64 or
            any(character not in "0123456789abcdef"
                for character in content_root)):
        raise CausalFamilyReleasePackageRejected(
            "release package content root is not SHA-256")
    return PACKAGE_PREFIX + _sha256(CI.canonical_bytes([
        PACKAGE_TAG, routing_descriptor, content_root]))


def _package_id(body):
    return _package_id_from_binding(
        body["product_routing_descriptor"],
        body["package_content_root_sha256"])


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalFamilyReleasePackageRejected(
            label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference["artifact_schema"], label)
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalFamilyReleasePackageRejected(
            label + " bytes differ from their exact reference")
    return raw


def driver_reference(raw):
    if not isinstance(raw, bytes):
        raise CausalFamilyReleasePackageRejected(
            "fresh verifier driver source is not exact bytes")
    return CONTRACT.artifact_reference(
        "causal-family-fresh-verifier-driver-sha256-" + _sha256(raw),
        DRIVER_SCHEMA, raw, media_type="text/plain")


def _artifact_references(value):
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            try:
                CONTRACT._validate_artifact_reference(value)
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalFamilyReleasePackageRejected(
                    "qualification artifact graph has a malformed reference") \
                    from exc
            yield value
            return
        for child in value.values():
            yield from _artifact_references(child)
    elif isinstance(value, list):
        for child in value:
            yield from _artifact_references(child)


def _document_references(raw, artifact_id):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "qualification-derived JSON artifact " + artifact_id +
            " is not exact duplicate-rejecting JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalFamilyReleasePackageRejected(
            "qualification-derived artifact " + artifact_id +
            " contains noncanonical JSON bytes")
    return tuple(_artifact_references(document))


def _source_boundary_ids(artifacts, source_reference):
    try:
        raw = artifacts[source_reference["artifact_id"]]
        _reference_matches_raw(
            source_reference, raw, "release package source boundary")
        document = SOURCE_PACKAGE.validate_package(
            CI.loads_exact_json(raw.decode("utf-8")))
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "release package source boundary is unavailable or invalid") \
            from exc
    if document["package_id"] != source_reference["artifact_id"]:
        raise CausalFamilyReleasePackageRejected(
            "release package source boundary changed identity")
    indexed = {
        reference["artifact_id"]
        for reference in document["body"]["artifact_index"]}
    if not indexed.issubset(artifacts):
        raise CausalFamilyReleasePackageRejected(
            "release package omitted source-boundary objects")
    return indexed


def _reference_inventory(
        artifacts, root_references, *, source_boundary_ids):
    references = {}
    pending = []

    def add(reference):
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyReleasePackageRejected(
                "qualification graph contains a malformed reference") \
                from exc
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                "qualification package has unequal references at one address")
        if prior is None:
            references[artifact_id] = _copy_exact(reference)
            pending.append(artifact_id)

    for reference in root_references:
        add(reference)

    reached = set()
    while pending:
        artifact_id = pending.pop()
        if artifact_id in reached:
            continue
        try:
            raw = artifacts[artifact_id]
        except KeyError as exc:
            raise CausalFamilyReleasePackageRejected(
                "qualification root reaches an absent artifact") from exc
        reference = references[artifact_id]
        _reference_matches_raw(
            reference, raw, "qualification reachable artifact")
        reached.add(artifact_id)

        if artifact_id in source_boundary_ids:
            # The source-package root indexes these exact bytes, and the
            # separately invoked SOURCE_PACKAGE loader owns their complete
            # internal/cross-archive semantics.  They may include exact source
            # or fixture JSON whose formatting is intentionally not the
            # canonical scientific-document encoding.  The outer release
            # package binds their bytes but must not reinterpret them as a
            # second source-package graph.
            continue
        if (
                reference["media_type"] != "application/json" or
                reference["artifact_schema"] in
                    _OPAQUE_JSON_SOURCE_SCHEMAS):
            continue
        for dependency in _document_references(raw, artifact_id):
            add(dependency)

    if reached != set(artifacts) or set(references) != set(artifacts):
        raise CausalFamilyReleasePackageRejected(
            "qualification artifact inventory has an unreferenced or dangling "
            "object")
    return [references[key] for key in sorted(references)]


def validate_package(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "family release package is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "package_id", "body"} or
            exact["schema"] != SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalFamilyReleasePackageRejected(
            "family release package envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "source_lane", "source_package",
        "qualification_result", "fresh_verifier_driver",
        "artifact_index", "artifact_count", "product_routing_descriptor",
        "package_content_root_sha256", *_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalFamilyReleasePackageRejected(
            "family release package crossed its claim boundary")
    descriptor = validate_routing_descriptor(
        body["product_routing_descriptor"])
    if descriptor["body"]["source_lane"] != body["source_lane"]:
        raise CausalFamilyReleasePackageRejected(
            "release package routing descriptor changed source lane")
    core_body = {
        key: value for key, value in body.items()
        if key not in {
            "product_routing_descriptor", "package_content_root_sha256"}
    }
    if body["package_content_root_sha256"] != _package_content_root(core_body):
        raise CausalFamilyReleasePackageRejected(
            "release package content root changed")
    _validate_reference(
        body["source_package"], SOURCE_PACKAGE.SCHEMA,
        "release package source family")
    _validate_reference(
        body["qualification_result"], QUALIFICATION.SCHEMA,
        "release package qualification result")
    _validate_reference(
        body["fresh_verifier_driver"], DRIVER_SCHEMA,
        "release package fresh verifier driver")
    index = body["artifact_index"]
    if (
            not isinstance(index, list) or not index or
            index != sorted(index, key=lambda row: row["artifact_id"])):
        raise CausalFamilyReleasePackageRejected(
            "family release package artifact index is not canonical")
    identities = []
    for reference in index:
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalFamilyReleasePackageRejected(
                "family release package index has an invalid reference") \
                from exc
        identities.append(reference["artifact_id"])
    if (
            len(identities) != len(set(identities)) or
            body["artifact_count"] != len(index) or
            any(body[field]["artifact_id"] not in set(identities)
                for field in (
                    "source_package", "qualification_result",
                    "fresh_verifier_driver"))):
        raise CausalFamilyReleasePackageRejected(
            "family release package artifact accounting changed")
    if exact["package_id"] != _package_id(body):
        raise CausalFamilyReleasePackageRejected(
            "family release package address changed")
    return exact


def build_package(qualification_execution, fresh_driver_raw):
    """Build the root after one caller-observed fresh verifier completes."""
    if not isinstance(
            qualification_execution,
            QUALIFICATION.CausalFamilyReleaseQualificationExecution):
        raise CausalFamilyReleasePackageRejected(
            "release package requires the exact qualification capability")
    qualification = qualification_execution.result
    qualification_ref = QUALIFICATION.result_reference(qualification)
    source_ref = qualification["body"]["source_package"]
    driver_ref = driver_reference(fresh_driver_raw)
    artifacts = {
        artifact_id: qualification_execution.artifact_bytes(artifact_id)
        for artifact_id in qualification_execution.artifact_ids}
    prior = artifacts.get(driver_ref["artifact_id"])
    if prior is not None and prior != fresh_driver_raw:
        raise CI.IdentityCollisionError(
            "fresh verifier driver address has unequal bytes")
    artifacts[driver_ref["artifact_id"]] = fresh_driver_raw
    for reference, label in (
            (source_ref, "source family package"),
            (qualification_ref, "qualification result"),
            (driver_ref, "fresh verifier driver")):
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise CausalFamilyReleasePackageRejected(
                label + " is absent from the qualification execution") \
                from exc
        _reference_matches_raw(reference, raw, label)
    index = _reference_inventory(
        artifacts, (source_ref, qualification_ref, driver_ref),
        source_boundary_ids=_source_boundary_ids(artifacts, source_ref))
    core_body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": qualification["body"]["source_lane"],
        "source_package": _copy_exact(source_ref),
        "qualification_result": _copy_exact(qualification_ref),
        "fresh_verifier_driver": _copy_exact(driver_ref),
        "artifact_index": index,
        "artifact_count": len(index),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    body = {
        **core_body,
        "product_routing_descriptor": _routing_descriptor(qualification),
        "package_content_root_sha256": _package_content_root(core_body),
    }
    package = validate_package({
        "schema": SCHEMA,
        "package_id": _package_id(body),
        "body": body,
    })
    return package, tuple(
        (reference, artifacts[reference["artifact_id"]])
        for reference in index)


def _root_path(archive_directory, package_id):
    return os.path.join(
        archive_directory, _ROOT_DIRECTORY,
        ARCHIVE._layout_name(
            "causal-family-release-package", package_id, ".json"))


def _validated_assignments(document, assignments):
    document = validate_package(document)
    if not isinstance(assignments, (list, tuple)):
        raise CausalFamilyReleasePackageRejected(
            "release package assignments are not an exact sequence")
    expected = {
        row["artifact_id"]: row for row in document["body"]["artifact_index"]}
    resolver = {}
    for assignment in assignments:
        if not isinstance(assignment, (list, tuple)) or len(assignment) != 2:
            raise CausalFamilyReleasePackageRejected(
                "release package assignment changed shape")
        reference, raw = assignment
        artifact_id = reference.get("artifact_id") \
            if isinstance(reference, dict) else None
        if expected.get(artifact_id) != reference or not isinstance(raw, bytes):
            raise CausalFamilyReleasePackageRejected(
                "release package assignment differs from its index")
        _reference_matches_raw(reference, raw, "release package assignment")
        if artifact_id in resolver:
            raise CausalFamilyReleasePackageRejected(
                "release package assignments repeat an artifact")
        resolver[artifact_id] = raw
    if set(resolver) != set(expected):
        raise CausalFamilyReleasePackageRejected(
            "release package assignments are incomplete")
    _reference_inventory(
        resolver, (
            document["body"]["source_package"],
            document["body"]["qualification_result"],
            document["body"]["fresh_verifier_driver"]),
        source_boundary_ids=_source_boundary_ids(
            resolver, document["body"]["source_package"]))
    return document, resolver


class ResolvedCausalFamilyReleasePackage:
    """Immutable fresh physical view of one qualification package."""

    __slots__ = ("_document_raw", "_artifact_bytes", "_sealed")

    def __init__(self, document, artifacts):
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("resolved family release packages are immutable")

    def __reduce__(self):
        raise TypeError("resolved family release packages are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved family release packages are process-local")

    @property
    def document(self):
        return validate_package(CI.loads_exact_json(
            self._document_raw.decode("utf-8")))

    @property
    def qualification(self):
        reference = self.document["body"]["qualification_result"]
        raw = self._artifact_bytes[reference["artifact_id"]]
        return QUALIFICATION.validate_result(
            CI.loads_exact_json(raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalFamilyReleasePackageRejected(
                "artifact is outside this family release package") from exc


def validate_routing_binding(document):
    """Validate the small replayable binding used for capability routing."""
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "release-package routing binding is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "release_package_schema", "release_package_id",
                "package_content_root_sha256", "routing_descriptor"} or
            exact["schema"] != ROUTING_BINDING_SCHEMA or
            exact["release_package_schema"] != SCHEMA):
        raise CausalFamilyReleasePackageRejected(
            "release-package routing binding changed shape")
    descriptor = validate_routing_descriptor(exact["routing_descriptor"])
    expected_id = _package_id_from_binding(
        descriptor, exact["package_content_root_sha256"])
    if exact["release_package_id"] != expected_id:
        raise CausalFamilyReleasePackageRejected(
            "release-package routing binding changed package identity")
    return exact


def routing_binding(document):
    """Project one exact package root to its replayable routing binding."""
    document = validate_package(document)
    return validate_routing_binding({
        "schema": ROUTING_BINDING_SCHEMA,
        "release_package_schema": SCHEMA,
        "release_package_id": document["package_id"],
        "package_content_root_sha256": document["body"][
            "package_content_root_sha256"],
        "routing_descriptor": document["body"][
            "product_routing_descriptor"],
    })


def load_routing_binding(archive_directory, package_id):
    """Read and validate only the content-addressed package root.

    Indexed qualification artifacts are deliberately not loaded here.  A
    supported route subsequently performs the complete physical package replay
    in ``load_package``; an unsupported route remains nonterminal and no-write.
    """
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise CausalFamilyReleasePackageRejected(
            "family release package address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    try:
        raw = ARCHIVE._read_regular(
            _root_path(archive_directory, package_id),
            "family release package routing root")
        document = validate_package(
            CI.loads_exact_json(raw.decode("utf-8")))
    except CausalFamilyReleasePackageRejected:
        raise
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "family release package routing root is unavailable or invalid") \
            from exc
    if CI.canonical_bytes(document) != raw or document["package_id"] != package_id:
        raise CausalFamilyReleasePackageRejected(
            "family release package routing root changed exact bytes")
    return routing_binding(document)


def publish_package(document, assignments, archive_directory,
                    quarantine_directory=None):
    """Publish exact objects first and the qualification root last."""
    document, resolver = _validated_assignments(document, assignments)
    archive_directory = ARCHIVE._ensure_directory(archive_directory)
    object_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, SOURCE_PACKAGE._OBJECT_DIRECTORY))
    root_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, _ROOT_DIRECTORY))
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(archive_directory),
            os.path.basename(archive_directory) + "-quarantine")
    published = 0
    idempotent = 0
    for artifact_id in sorted(resolver):
        created = ARCHIVE._publish_exact(
            SOURCE_PACKAGE._object_path(archive_directory, artifact_id),
            resolver[artifact_id], kind="causal-family-artifact",
            address=artifact_id,
            quarantine_directory=os.path.abspath(quarantine_directory))
        if created:
            published += 1
        else:
            idempotent += 1
    ARCHIVE._fsync_directory(object_directory)
    raw = CI.canonical_bytes(document)
    created = ARCHIVE._publish_exact(
        _root_path(archive_directory, document["package_id"]), raw,
        kind="causal-family-release-package",
        address=document["package_id"],
        quarantine_directory=os.path.abspath(quarantine_directory))
    ARCHIVE._fsync_directory(root_directory)
    ARCHIVE._fsync_directory(archive_directory)
    resolved = load_package(archive_directory, document["package_id"])
    if resolved.document != document:
        raise CausalFamilyReleasePackageRejected(
            "published family release package changed on fresh reload")
    return {
        "package_id": document["package_id"],
        "artifact_count": len(resolver),
        "objects_published": published,
        "objects_idempotent": idempotent,
        "root_publication": "PUBLISHED" if created else "IDEMPOTENT",
        "objects_published_before_root": True,
        "fresh_physical_reload_complete": True,
        "released_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_package(archive_directory, package_id):
    """Freshly reload all indexed bytes and the original causal package."""
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise CausalFamilyReleasePackageRejected(
            "family release package address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    try:
        raw = ARCHIVE._read_regular(
            _root_path(archive_directory, package_id),
            "family release package root")
        document = validate_package(
            CI.loads_exact_json(raw.decode("utf-8")))
    except CausalFamilyReleasePackageRejected:
        raise
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "family release package root is unavailable or invalid") from exc
    if CI.canonical_bytes(document) != raw or document["package_id"] != package_id:
        raise CausalFamilyReleasePackageRejected(
            "family release package root changed exact bytes")
    resolver = {}
    for reference in document["body"]["artifact_index"]:
        try:
            artifact_raw = ARCHIVE._read_regular(
                SOURCE_PACKAGE._object_path(
                    archive_directory, reference["artifact_id"]),
                "family release package object")
        except OSError as exc:
            raise CausalFamilyReleasePackageRejected(
                "family release package object is absent") from exc
        _reference_matches_raw(
            reference, artifact_raw, "family release package object")
        resolver[reference["artifact_id"]] = artifact_raw
    _reference_inventory(
        resolver, (
            document["body"]["source_package"],
            document["body"]["qualification_result"],
            document["body"]["fresh_verifier_driver"]),
        source_boundary_ids=_source_boundary_ids(
            resolver, document["body"]["source_package"]))

    source_ref = document["body"]["source_package"]
    source = SOURCE_PACKAGE.load_package(
        archive_directory, source_ref["artifact_id"])
    if resolver[source_ref["artifact_id"]] != CI.canonical_bytes(
            source.document):
        raise CausalFamilyReleasePackageRejected(
            "release package changed the freshly reopened source package")
    for artifact_id in source.artifact_ids:
        if resolver.get(artifact_id) != source.artifact_bytes(artifact_id):
            raise CausalFamilyReleasePackageRejected(
                "release package changed source family evidence")

    qualification_ref = document["body"]["qualification_result"]
    try:
        qualification = QUALIFICATION.validate_result(
            CI.loads_exact_json(
                resolver[qualification_ref["artifact_id"]].decode("utf-8")))
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyReleasePackageRejected(
            "release qualification result is unavailable or invalid") from exc
    if (
            QUALIFICATION.result_reference(qualification) != qualification_ref or
            qualification["body"]["source_package"] != source_ref):
        raise CausalFamilyReleasePackageRejected(
            "release qualification changed its exact source package")
    if document["body"]["product_routing_descriptor"] != _routing_descriptor(
            qualification):
        raise CausalFamilyReleasePackageRejected(
            "release package routing domain differs from its qualification")
    return ResolvedCausalFamilyReleasePackage(document, resolver)
