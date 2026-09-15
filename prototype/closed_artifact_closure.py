"""ADR 0040 proposal-only compact-reference closure boundary.

The owner validates and persists one exact artifact graph without invoking
category algebra. Objects precede the immutable manifest root; fresh reads
resolve the complete recorded graph, never current implementation versions.  Its resolved capability has no verdict, equivalence, admission,
writer, database, or product authority.  Hashes locate bytes; exact bytes and
registered profile checks decide whether the closure resolves.
"""

import functools
import hashlib
import os
import re
import stat
import tempfile
from dataclasses import dataclass
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI, files as EVIDENCE_FILES
import solver_verifier_contract as CONTRACT


PROFILE_REGISTRY_SCHEMA = "closed-artifact-profile-registry@v1-candidate"
MANIFEST_SCHEMA = "closed-artifact-closure-manifest@v1-candidate"

PROFILE_REGISTRY_AUTHORITY = (
    "compiled_profile_descriptors_no_verdict_no_release_authority")
MANIFEST_AUTHORITY = (
    "exact_byte_closure_no_verdict_no_identity_no_admission_no_writer")

_REGISTRY_PREFIX = "closed-artifact-profile-registry-sha256-"
_MANIFEST_PREFIX = "closed-artifact-closure-manifest-sha256-"
_REGISTRY_TAG = "autotqft-closed-artifact-profile-registry@v1"
_MANIFEST_TAG = "autotqft-closed-artifact-closure-manifest@v1"

_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_ROLE = re.compile(r"^[a-z][a-z0-9_.:-]*$")
_OCCURRENCE = re.compile(r"^[a-z0-9][a-z0-9_.:-]*$")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATHS = {
    PROFILE_REGISTRY_SCHEMA: os.path.join(
        _HERE, "schemas",
        "closed_artifact_profile_registry_v1_candidate.schema.json"),
    MANIFEST_SCHEMA: os.path.join(
        _HERE, "schemas",
        "closed_artifact_closure_manifest_v1_candidate.schema.json"),
}


class ArtifactClosureRejected(ValueError):
    """A completed CR-1 structural check rejected the proposed closure."""


class ArtifactClosureUnresolved(RuntimeError):
    """Required exact bytes were missing or corrupt; no verdict was emitted."""


class ArtifactProfileUnsupported(ArtifactClosureUnresolved):
    """No registered profile can interpret the exact artifact bytes.

    Unsupported input is a typed capability residual, not a scientific
    rejection of the artifact or of any category it may encode.
    """

    def __init__(self, artifact_schema, media_type):
        super().__init__("artifact uses an unsupported profile")
        self.artifact_schema = artifact_schema
        self.media_type = media_type
        self.publishable_root = False
        self.scientific_verdict = None


class ArtifactIdentityCollision(ArtifactClosureRejected):
    """One artifact address was assigned two unequal exact byte sequences."""

    def __init__(self, artifact_id, first_reference, first_bytes,
                 second_reference, second_bytes):
        super().__init__(
            "artifact identity collision retained unequal exact bytes")
        self.artifact_id = artifact_id
        self.first_reference = _copy_exact(first_reference)
        self.first_bytes = first_bytes
        self.second_reference = _copy_exact(second_reference)
        self.second_bytes = second_bytes
        self.publishable_root = False
        self.scientific_verdict = None


@dataclass(frozen=True)
class DependencyOccurrence:
    """One schema-defined semantic reference occurrence in an artifact."""

    role: str
    occurrence: str
    reference: dict


@dataclass(frozen=True)
class ArtifactProfile:
    """Process-local implementation of one candidate registry descriptor.

    ``validator`` checks exact bytes and internal identity, returning an
    immutable or transaction-local parsed value.  ``dependency_extractor`` is
    then called exactly once on that value and returns DependencyOccurrence
    objects.  A released registry must additionally bind the implementing
    components; this candidate profile grants no such authority.
    """

    artifact_schema: str
    media_type: str
    byte_validation_profile: str
    identity_validation_profile: str
    dependency_extraction_profile: str
    dependency_rules: tuple
    validator: object
    dependency_extractor: object


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({
            key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=None)
def _schema_validator(schema_name):
    with open(_SCHEMA_PATHS[schema_name], encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document, schema_name):
    try:
        CI.canonical_bytes(document)
        _schema_validator(schema_name).validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ArtifactClosureRejected(
            schema_name + " structural contract rejected the document") from exc


def _document_digest(tag, schema_name, body):
    return _sha256(CI.canonical_bytes([tag, schema_name, body]))


def _mint_registry_document(body):
    exact = _copy_exact(body)
    return {
        "schema": PROFILE_REGISTRY_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "registry_id": _REGISTRY_PREFIX + _document_digest(
            _REGISTRY_TAG, PROFILE_REGISTRY_SCHEMA, exact),
        "body": exact,
    }


def _mint_manifest_document(body):
    exact = _copy_exact(body)
    return {
        "schema": MANIFEST_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "manifest_id": _MANIFEST_PREFIX + _document_digest(
            _MANIFEST_TAG, MANIFEST_SCHEMA, exact),
        "body": exact,
    }


def _validate_reference(reference):
    try:
        CONTRACT.validate_artifact_reference(reference)
    except (TypeError, ValueError, KeyError) as exc:
        raise ArtifactClosureRejected(
            "closure contains an invalid compact artifact reference") from exc
    return reference


def _reference_matches_raw(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ArtifactClosureRejected(label + " is not an exact byte sequence")
    if (reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        raise ArtifactClosureUnresolved(
            label + " bytes differ from their compact reference")


def _normalize_profile(profile):
    if not isinstance(profile, ArtifactProfile):
        raise ArtifactClosureRejected(
            "compiled registry contains a non-profile implementation")
    for value, label in (
            (profile.artifact_schema, "artifact schema"),
            (profile.byte_validation_profile, "byte validation profile"),
            (profile.identity_validation_profile, "identity validation profile"),
            (profile.dependency_extraction_profile,
             "dependency extraction profile")):
        if not isinstance(value, str) or not _PROFILE.fullmatch(value):
            raise ArtifactClosureRejected("invalid " + label)
    if (not isinstance(profile.media_type, str) or
            not _MEDIA_TYPE.fullmatch(profile.media_type)):
        raise ArtifactClosureRejected("invalid artifact-profile media type")
    if not callable(profile.validator) or not callable(
            profile.dependency_extractor):
        raise ArtifactClosureRejected(
            "artifact profile lacks a validator or dependency extractor")
    if not isinstance(profile.dependency_rules, tuple):
        raise ArtifactClosureRejected("dependency rules must be a frozen tuple")

    rules = []
    seen_roles = set()
    for rule in profile.dependency_rules:
        if (not isinstance(rule, tuple) or len(rule) != 2 or
                not isinstance(rule[0], str) or
                not _ROLE.fullmatch(rule[0]) or
                not isinstance(rule[1], tuple) or not rule[1]):
            raise ArtifactClosureRejected("invalid artifact dependency rule")
        role, targets = rule
        if role in seen_roles:
            raise ArtifactClosureRejected(
                "artifact profile repeats a dependency role")
        seen_roles.add(role)
        if any(
                not isinstance(target, str) or
                not _PROFILE.fullmatch(target)
                for target in targets):
            raise ArtifactClosureRejected(
                "dependency rule contains an invalid target schema")
        canonical_targets = sorted(set(targets))
        if len(canonical_targets) != len(targets):
            raise ArtifactClosureRejected(
                "dependency rule repeats a target schema")
        rules.append({
            "role": role,
            "target_artifact_schemas": canonical_targets,
        })
    rules.sort(key=lambda row: row["role"])
    return {
        "artifact_schema": profile.artifact_schema,
        "media_type": profile.media_type,
        "byte_validation_profile": profile.byte_validation_profile,
        "identity_validation_profile": profile.identity_validation_profile,
        "dependency_extraction_profile": (
            profile.dependency_extraction_profile),
        "dependency_rules": rules,
    }


class CompiledProfileRegistry:
    """Nonserializable candidate binding of descriptors to local callbacks."""

    __slots__ = (
        "_profiles", "_descriptors", "_raw", "_reference_raw", "_sealed")

    def __init__(self, profiles, descriptors, raw, reference):
        object.__setattr__(self, "_profiles", MappingProxyType(dict(profiles)))
        object.__setattr__(self, "_descriptors", MappingProxyType({
            key: _freeze(value) for key, value in descriptors.items()}))
        object.__setattr__(self, "_raw", raw)
        object.__setattr__(
            self, "_reference_raw", CI.canonical_bytes(reference))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("compiled profile registries are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("compiled profile registries are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("compiled profile registries are process-local")

    def __copy__(self):
        raise TypeError("compiled profile registries cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("compiled profile registries cannot be copied")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def reference(self):
        return CI.loads_exact_json(self._reference_raw.decode("utf-8"))

    @property
    def raw(self):
        return self._raw

    @property
    def scientific_authority(self):
        return False


def compile_candidate_profile_registry(profiles):
    """Compile exact descriptors and callbacks without granting authority."""
    try:
        values = list(profiles)
    except TypeError as exc:
        raise ArtifactClosureRejected(
            "artifact profiles are not an iterable") from exc
    if not values:
        raise ArtifactClosureRejected("artifact profile registry is empty")

    implementations = {}
    descriptors = []
    for profile in values:
        descriptor = _normalize_profile(profile)
        artifact_schema = descriptor["artifact_schema"]
        if artifact_schema in implementations:
            raise ArtifactClosureRejected(
                "artifact profile registry repeats a schema")
        implementations[artifact_schema] = profile
        descriptors.append(descriptor)
    descriptors.sort(key=lambda row: row["artifact_schema"])

    schemas = set(implementations)
    for descriptor in descriptors:
        for rule in descriptor["dependency_rules"]:
            if not set(rule["target_artifact_schemas"]).issubset(schemas):
                raise ArtifactClosureRejected(
                    "dependency rule targets an unregistered artifact schema")

    body = {
        "activation": "proposal-only",
        "authority": PROFILE_REGISTRY_AUTHORITY,
        "profiles": descriptors,
        "caller_selected_validator_authority": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint_registry_document(body)
    validate_profile_registry(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["registry_id"], PROFILE_REGISTRY_SCHEMA, raw)
    descriptor_map = {
        row["artifact_schema"]: _copy_exact(row) for row in descriptors}
    return CompiledProfileRegistry(
        implementations, descriptor_map, raw, reference)


def validate_profile_registry(document):
    _schema_validate(document, PROFILE_REGISTRY_SCHEMA)
    expected = _REGISTRY_PREFIX + _document_digest(
        _REGISTRY_TAG, PROFILE_REGISTRY_SCHEMA, document["body"])
    if document["registry_id"] != expected:
        raise ArtifactClosureRejected(
            "profile registry identity does not bind its complete body")
    profiles = document["body"]["profiles"]
    if profiles != sorted(profiles, key=lambda row: row["artifact_schema"]):
        raise ArtifactClosureRejected(
            "profile registry entries are not in canonical order")
    schemas = [row["artifact_schema"] for row in profiles]
    if len(schemas) != len(set(schemas)):
        raise ArtifactClosureRejected("profile registry repeats a schema")
    schema_set = set(schemas)
    for profile in profiles:
        rules = profile["dependency_rules"]
        if rules != sorted(rules, key=lambda row: row["role"]):
            raise ArtifactClosureRejected(
                "profile dependency rules are not in canonical order")
        roles = [row["role"] for row in rules]
        if len(roles) != len(set(roles)):
            raise ArtifactClosureRejected(
                "profile registry repeats a dependency role")
        for rule in rules:
            targets = rule["target_artifact_schemas"]
            if (targets != sorted(targets) or
                    len(targets) != len(set(targets)) or
                    not set(targets).issubset(schema_set)):
                raise ArtifactClosureRejected(
                    "profile dependency targets are not a canonical closed set")
    return document


def loads_exact_profile_registry(raw):
    if not isinstance(raw, bytes):
        raise ArtifactClosureRejected("profile registry is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ArtifactClosureRejected(
            "profile registry bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ArtifactClosureRejected(
            "profile registry bytes are not canonical")
    return validate_profile_registry(document)


def _index_assignments(assignments):
    try:
        values = list(assignments)
    except TypeError as exc:
        raise ArtifactClosureRejected(
            "artifact assignments are not iterable") from exc
    result = {}
    for assignment in values:
        if (not isinstance(assignment, (list, tuple)) or
                len(assignment) != 2):
            raise ArtifactClosureRejected("invalid artifact assignment")
        reference, raw = assignment
        _validate_reference(reference)
        if not isinstance(raw, bytes):
            raise ArtifactClosureRejected(
                "artifact assignment does not retain exact bytes")
        artifact_id = reference["artifact_id"]
        prior = result.get(artifact_id)
        if prior is not None:
            if prior["raw"] != raw:
                raise ArtifactIdentityCollision(
                    artifact_id, prior["reference"], prior["raw"],
                    reference, raw)
            raise ArtifactClosureRejected(
                "closure repeats an artifact assignment")
        _reference_matches_raw(reference, raw, "artifact assignment")
        result[artifact_id] = {
            "reference": _copy_exact(reference),
            "raw": raw,
        }
    return result


def _registry_profile_rules(registry, artifact_schema):
    descriptor = registry._descriptors[artifact_schema]
    return {
        row["role"]: set(row["target_artifact_schemas"])
        for row in descriptor["dependency_rules"]}


def _extract_dependency_occurrences(index, registry):
    edges = []
    registry_id = registry.reference["artifact_id"]
    for artifact_id in sorted(index):
        if artifact_id == registry_id:
            continue
        assignment = index[artifact_id]
        reference = assignment["reference"]
        profile = registry._profiles.get(reference["artifact_schema"])
        if profile is None:
            raise ArtifactProfileUnsupported(
                reference["artifact_schema"], reference["media_type"])
        if reference["media_type"] != profile.media_type:
            raise ArtifactClosureRejected(
                "artifact media type differs from its registered profile")
        try:
            validated = profile.validator(assignment["raw"])
            occurrences = list(profile.dependency_extractor(validated))
        except ArtifactClosureRejected:
            raise
        except Exception as exc:
            raise ArtifactClosureRejected(
                "registered artifact-profile validation failed") from exc

        rules = _registry_profile_rules(registry, profile.artifact_schema)
        seen_occurrences = set()
        for occurrence in occurrences:
            if not isinstance(occurrence, DependencyOccurrence):
                raise ArtifactClosureRejected(
                    "dependency extractor emitted an untyped occurrence")
            if (not isinstance(occurrence.role, str) or
                    not _ROLE.fullmatch(occurrence.role) or
                    occurrence.role not in rules):
                raise ArtifactClosureRejected(
                    "dependency extractor emitted an unregistered role")
            if (not isinstance(occurrence.occurrence, str) or
                    not _OCCURRENCE.fullmatch(occurrence.occurrence)):
                raise ArtifactClosureRejected(
                    "dependency occurrence key is invalid")
            if occurrence.occurrence in seen_occurrences:
                raise ArtifactClosureRejected(
                    "artifact repeats a dependency occurrence key")
            seen_occurrences.add(occurrence.occurrence)
            dependency = occurrence.reference
            _validate_reference(dependency)
            target = index.get(dependency["artifact_id"])
            if target is None:
                raise ArtifactClosureUnresolved(
                    "dependency occurrence names missing exact bytes")
            if target["reference"] != dependency:
                raise ArtifactClosureUnresolved(
                    "dependency occurrence reference differs from its assignment")
            if dependency["artifact_schema"] not in rules[occurrence.role]:
                raise ArtifactClosureRejected(
                    "dependency occurrence has a mistyped target")
            edges.append({
                "dependent_artifact_id": artifact_id,
                "occurrence": occurrence.occurrence,
                "role": occurrence.role,
                "dependency_artifact_id": dependency["artifact_id"],
            })
    edges.sort(key=_edge_key)
    return edges


def _edge_key(edge):
    return (
        edge["dependent_artifact_id"], edge["occurrence"], edge["role"],
        edge["dependency_artifact_id"])


def _validate_graph(body):
    registry_id = body["profile_registry"]["artifact_id"]
    artifact_ids = {
        reference["artifact_id"] for reference in body["artifact_index"]}
    roots = set(body["roots"])
    if registry_id in roots:
        raise ArtifactClosureRejected(
            "profile registry cannot be a scientific artifact root")

    outgoing = {artifact_id: [] for artifact_id in artifact_ids}
    for edge in body["dependency_occurrences"]:
        dependent = edge["dependent_artifact_id"]
        dependency = edge["dependency_artifact_id"]
        if registry_id in {dependent, dependency}:
            raise ArtifactClosureRejected(
                "profile registry cannot be a record dependency occurrence")
        outgoing[dependent].append(dependency)

    state = {}
    for start in artifact_ids - {registry_id}:
        if state.get(start) == "closed":
            continue
        stack = [(start, False)]
        while stack:
            artifact_id, exiting = stack.pop()
            if exiting:
                state[artifact_id] = "closed"
                continue
            marker = state.get(artifact_id)
            if marker == "closed":
                continue
            if marker == "active":
                raise ArtifactClosureRejected(
                    "artifact dependency graph contains a cycle")
            state[artifact_id] = "active"
            stack.append((artifact_id, True))
            for dependency in reversed(outgoing[artifact_id]):
                dependency_marker = state.get(dependency)
                if dependency_marker == "active":
                    raise ArtifactClosureRejected(
                        "artifact dependency graph contains a cycle")
                if dependency_marker != "closed":
                    stack.append((dependency, False))

    reachable = set()
    stack = list(roots)
    while stack:
        artifact_id = stack.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        stack.extend(outgoing[artifact_id])
    if reachable != artifact_ids - {registry_id}:
        raise ArtifactClosureRejected(
            "artifact index is not exactly the root dependency closure")


def validate_closure_manifest(document):
    _schema_validate(document, MANIFEST_SCHEMA)
    expected = _MANIFEST_PREFIX + _document_digest(
        _MANIFEST_TAG, MANIFEST_SCHEMA, document["body"])
    if document["manifest_id"] != expected:
        raise ArtifactClosureRejected(
            "closure manifest identity does not bind its complete body")

    body = document["body"]
    references = body["artifact_index"]
    for reference in references:
        _validate_reference(reference)
    if references != sorted(
            references, key=lambda row: row["artifact_id"]):
        raise ArtifactClosureRejected(
            "closure artifact index is not in canonical order")
    artifact_ids = [row["artifact_id"] for row in references]
    if len(artifact_ids) != len(set(artifact_ids)):
        raise ArtifactClosureRejected(
            "closure artifact index repeats an identity")
    artifact_map = {row["artifact_id"]: row for row in references}

    registry_reference = body["profile_registry"]
    _validate_reference(registry_reference)
    if (registry_reference["artifact_schema"] != PROFILE_REGISTRY_SCHEMA or
            registry_reference["media_type"] != "application/json" or
            artifact_map.get(registry_reference["artifact_id"]) !=
            registry_reference):
        raise ArtifactClosureRejected(
            "closure profile registry is not an exact indexed artifact")

    roots = body["roots"]
    if (roots != sorted(roots) or len(roots) != len(set(roots)) or
            not set(roots).issubset(artifact_map)):
        raise ArtifactClosureRejected(
            "closure roots are not a canonical indexed set")

    edges = body["dependency_occurrences"]
    if edges != sorted(edges, key=_edge_key):
        raise ArtifactClosureRejected(
            "dependency occurrences are not in canonical order")
    occurrence_keys = [
        (edge["dependent_artifact_id"], edge["occurrence"])
        for edge in edges]
    if len(occurrence_keys) != len(set(occurrence_keys)):
        raise ArtifactClosureRejected(
            "manifest repeats a dependency occurrence key")
    for edge in edges:
        if (edge["dependent_artifact_id"] not in artifact_map or
                edge["dependency_artifact_id"] not in artifact_map):
            raise ArtifactClosureRejected(
                "dependency occurrence has an unindexed endpoint")

    if (body["artifact_count"] != len(references) or
            body["dependency_occurrence_count"] != len(edges)):
        raise ArtifactClosureRejected(
            "closure manifest accounting counts changed")
    _validate_graph(body)
    return document


def loads_exact_closure_manifest(raw):
    if not isinstance(raw, bytes):
        raise ArtifactClosureRejected("closure manifest is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ArtifactClosureRejected(
            "closure manifest bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ArtifactClosureRejected(
            "closure manifest bytes are not canonical")
    return validate_closure_manifest(document)


def _build_closure(root_references, artifact_assignments, registry):
    """Validate and construct one closure inside a single transaction."""
    if not isinstance(registry, CompiledProfileRegistry):
        raise ArtifactClosureRejected(
            "closure builder requires a compiled profile registry")
    supplied = list(artifact_assignments)
    registry_reference = registry.reference
    registry_id = registry_reference["artifact_id"]
    for assignment in supplied:
        if (isinstance(assignment, (tuple, list)) and assignment and
                isinstance(assignment[0], dict) and
                assignment[0].get("artifact_id") == registry_id):
            raise ArtifactClosureRejected(
                "caller cannot replace the compiled profile registry artifact")
    all_assignments = [
        (registry_reference, registry._raw),
    ] + supplied
    index = _index_assignments(all_assignments)

    roots = []
    try:
        root_values = list(root_references)
    except TypeError as exc:
        raise ArtifactClosureRejected("closure roots are not iterable") from exc
    if not root_values:
        raise ArtifactClosureRejected("closure requires at least one root")
    for reference in root_values:
        _validate_reference(reference)
        artifact_id = reference["artifact_id"]
        target = index.get(artifact_id)
        if target is None or target["reference"] != reference:
            raise ArtifactClosureUnresolved(
                "closure root does not resolve to its exact assignment")
        if artifact_id == registry_id:
            raise ArtifactClosureRejected(
                "profile registry cannot be a scientific artifact root")
        roots.append(artifact_id)
    roots.sort()
    if len(roots) != len(set(roots)):
        raise ArtifactClosureRejected("closure repeats a root")

    edges = _extract_dependency_occurrences(index, registry)
    references = [
        _copy_exact(index[artifact_id]["reference"])
        for artifact_id in sorted(index)]
    body = {
        "activation": "proposal-only",
        "authority": MANIFEST_AUTHORITY,
        "reference_schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "profile_registry": registry.reference,
        "roots": roots,
        "artifact_index": references,
        "dependency_occurrences": edges,
        "artifact_count": len(references),
        "dependency_occurrence_count": len(edges),
        "unresolved_behavior": (
            "missing_or_corrupt_bytes_publish_no_root_and_emit_no_scientific_"
            "verdict"),
        "collision_policy": (
            "equal_artifact_id_unequal_exact_bytes_retain_both_quarantine_and_"
            "publish_no_root"),
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    manifest = _mint_manifest_document(body)
    validate_closure_manifest(manifest)
    canonical_assignments = tuple(
        (_copy_exact(index[artifact_id]["reference"]),
         index[artifact_id]["raw"])
        for artifact_id in sorted(index))
    return manifest, canonical_assignments, index


def build_closure_manifest(root_references, artifact_assignments, registry):
    """Build one proposal-only closed manifest and canonical assignments."""
    manifest, canonical_assignments, _index = _build_closure(
        root_references, artifact_assignments, registry)
    return manifest, canonical_assignments


class ResolvedArtifactClosure:
    """Process-local exact bytes proven to match one closed manifest."""

    __slots__ = (
        "_manifest_raw", "_manifest_id", "_references", "_artifact_bytes",
        "_root_ids", "_sealed")

    def __init__(self, manifest_raw, manifest_id, references, artifact_bytes,
                 root_ids):
        object.__setattr__(self, "_manifest_raw", manifest_raw)
        object.__setattr__(self, "_manifest_id", manifest_id)
        object.__setattr__(self, "_references", MappingProxyType({
            artifact_id: CI.canonical_bytes(reference)
            for artifact_id, reference in references.items()}))
        object.__setattr__(
            self, "_artifact_bytes", MappingProxyType(dict(artifact_bytes)))
        object.__setattr__(self, "_root_ids", tuple(root_ids))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("resolved artifact closures are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("resolved artifact closures are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved artifact closures are process-local")

    def __copy__(self):
        raise TypeError("resolved artifact closures cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved artifact closures cannot be copied")

    @property
    def manifest_id(self):
        return self._manifest_id

    @property
    def manifest(self):
        return CI.loads_exact_json(self._manifest_raw.decode("utf-8"))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    @property
    def root_ids(self):
        return self._root_ids

    @property
    def scientific_authority(self):
        return False

    @property
    def independent_evidence(self):
        return False

    def artifact_reference(self, artifact_id):
        try:
            return CI.loads_exact_json(
                self._references[artifact_id].decode("utf-8"))
        except KeyError as exc:
            raise ArtifactClosureUnresolved(
                "artifact is outside the resolved closure") from exc

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ArtifactClosureUnresolved(
                "artifact is outside the resolved closure") from exc


def build_and_resolve_closure(
        root_references, artifact_assignments, registry):
    """Build a closure and reuse that exact validation transaction once.

    The builder has already content-checked, profile-validated, dependency-
    extracted, graph-validated, and canonically indexed every immutable byte
    assignment.  Constructing the process-local capability from that same
    index avoids a scientifically redundant second validation.  Calling
    ``resolve_closure`` later remains a fresh resolver and repeats every check.
    """
    manifest, canonical_assignments, index = _build_closure(
        root_references, artifact_assignments, registry)
    references = {
        artifact_id: _copy_exact(index[artifact_id]["reference"])
        for artifact_id in index}
    artifact_bytes = {
        artifact_id: index[artifact_id]["raw"] for artifact_id in index}
    resolved = ResolvedArtifactClosure(
        CI.canonical_bytes(manifest), manifest["manifest_id"], references,
        artifact_bytes, tuple(manifest["body"]["roots"]))
    return resolved, canonical_assignments


def resolve_closure(manifest_raw, artifact_assignments, registry):
    """Resolve exact bytes once; emit no mathematical or product verdict."""
    if not isinstance(registry, CompiledProfileRegistry):
        raise ArtifactClosureRejected(
            "closure resolver requires a compiled profile registry")
    manifest = loads_exact_closure_manifest(manifest_raw)
    body = manifest["body"]
    registry_reference = registry.reference
    if body["profile_registry"] != registry_reference:
        raise ArtifactClosureRejected(
            "closure manifest names a different profile registry")

    index = _index_assignments(artifact_assignments)
    expected = {
        reference["artifact_id"]: reference
        for reference in body["artifact_index"]}
    missing = set(expected) - set(index)
    extras = set(index) - set(expected)
    if missing:
        raise ArtifactClosureUnresolved(
            "closure is missing required exact artifact bytes")
    if extras:
        raise ArtifactClosureRejected(
            "closure supplies artifacts outside the manifest")
    for artifact_id, reference in expected.items():
        if index[artifact_id]["reference"] != reference:
            raise ArtifactClosureUnresolved(
                "resolved artifact reference differs from the manifest")

    registry_assignment = index[registry_reference["artifact_id"]]
    if registry_assignment["raw"] != registry._raw:
        raise ArtifactClosureUnresolved(
            "profile registry bytes differ from the compiled registry")
    loaded_registry = loads_exact_profile_registry(registry_assignment["raw"])
    if loaded_registry != registry.document:
        raise ArtifactClosureRejected(
            "compiled profile descriptors differ from registry bytes")

    extracted = _extract_dependency_occurrences(index, registry)
    if extracted != body["dependency_occurrences"]:
        raise ArtifactClosureRejected(
            "manifest dependency graph differs from validated artifacts")

    references = {
        artifact_id: _copy_exact(index[artifact_id]["reference"])
        for artifact_id in index}
    artifact_bytes = {
        artifact_id: index[artifact_id]["raw"] for artifact_id in index}
    return ResolvedArtifactClosure(
        manifest_raw, manifest["manifest_id"], references, artifact_bytes,
        tuple(body["roots"]))


def manifest_reference(document):
    """Return a compact reference after full structural manifest validation."""
    validate_closure_manifest(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["manifest_id"], MANIFEST_SCHEMA, raw)


def parse_canonical_exact_json(raw):
    """Reusable profile helper; non-JSON profiles must not call this."""
    if not isinstance(raw, bytes):
        raise ArtifactClosureRejected("exact-JSON artifact is not bytes")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ArtifactClosureRejected(
            "exact-JSON artifact failed parsing") from exc
    if CI.canonical_bytes(value) != raw:
        raise ArtifactClosureRejected(
            "exact-JSON artifact bytes are not canonical")
    return value


# Root-last storage of the same complete closure; no separate archive owner.
RESULT_SCHEMA = "closed-artifact-durable-archive-result@v1-candidate"
QUARANTINE_SCHEMA = "closed-artifact-collision-quarantine@v1-candidate"
_LAYOUT_TAG = "autotqft-closed-artifact-archive-address@v1"
_RESULT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_durable_archive_result_v1_candidate.schema.json")
_QUARANTINE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_collision_quarantine_v1_candidate.schema.json")


_SCHEMA_PATHS.update({RESULT_SCHEMA: _RESULT_SCHEMA_PATH, QUARANTINE_SCHEMA: _QUARANTINE_SCHEMA_PATH})


class DurableArchiveRejected(ValueError):
    """The requested durable closure operation failed closed."""


class DurableArchiveCollision(CI.IdentityCollisionError):
    """Conflicting exact bytes were retained in quarantine."""




def _layout_name(kind, address, suffix):
    digest = _sha256(CI.canonical_bytes([_LAYOUT_TAG, kind, address]))
    return digest + suffix


def _object_path(objects_directory, artifact_id):
    return os.path.join(
        objects_directory, _layout_name("artifact", artifact_id, ".bin"))


def _root_path(roots_directory, manifest_id):
    return os.path.join(
        roots_directory, _layout_name("manifest", manifest_id, ".json"))


def _ensure_directory(path):
    path = os.path.abspath(path)
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isdir(path):
            raise DurableArchiveRejected(
                "durable archive path is not a real directory")
        return path
    parent = os.path.dirname(path)
    if not parent or parent == path:
        raise DurableArchiveRejected(
            "durable archive directory has no safe parent")
    os.makedirs(parent, exist_ok=True)
    try:
        os.mkdir(path)
    except FileExistsError:
        if os.path.islink(path) or not os.path.isdir(path):
            raise DurableArchiveRejected(
                "durable archive path appeared as a non-directory")
    EVIDENCE_FILES.fsync_directory(path)
    EVIDENCE_FILES.fsync_directory(parent)
    return path


def _read_regular(path, label):
    try:
        metadata = os.lstat(path)
    except FileNotFoundError:
        raise
    if not stat.S_ISREG(metadata.st_mode):
        raise DurableArchiveRejected(label + " is not a regular file")
    with open(path, "rb") as handle:
        return handle.read()


def _quarantine_collision(
        quarantine_directory, kind, address, reason, byte_inputs):
    quarantine_directory = _ensure_directory(quarantine_directory)
    collision_directory = tempfile.mkdtemp(
        prefix="closed-artifact-collision-", dir=quarantine_directory)
    inputs = []
    for index, (role, raw) in enumerate(byte_inputs, start=1):
        if not isinstance(raw, bytes):
            raise DurableArchiveRejected(
                "collision quarantine input is not exact bytes")
        name = "input-%d.bin" % index
        EVIDENCE_FILES.write_bytes_new(os.path.join(collision_directory, name), raw)
        inputs.append({
            "role": role,
            "file": name,
            "sha256": _sha256(raw),
            "byte_count": len(raw),
        })
    manifest = {
        "schema": QUARANTINE_SCHEMA,
        "address_kind": kind,
        "address": address,
        "reason": reason,
        "inputs": inputs,
        "scientific_authority": False,
        "admission_authority": False,
        "product_writer_authority": False,
        "product_authority": False,
    }
    _schema_validator(QUARANTINE_SCHEMA).validate(manifest)
    EVIDENCE_FILES.write_bytes_new(
        os.path.join(collision_directory, "manifest.json"),
        CI.canonical_bytes(manifest))
    EVIDENCE_FILES.fsync_directory(collision_directory)
    EVIDENCE_FILES.fsync_directory(quarantine_directory)
    return os.path.basename(collision_directory)


def _raise_collision(
        quarantine_directory, kind, address, reason, byte_inputs):
    retained = _quarantine_collision(
        quarantine_directory, kind, address, reason, byte_inputs)
    raise DurableArchiveCollision(
        reason + "; exact inputs retained as " + retained)


def _publish_exact(path, raw, *, kind, address, quarantine_directory):
    """Atomically create one immutable address or prove exact idempotence."""
    if os.path.lexists(path):
        existing = _read_regular(path, "existing archive address")
        if existing != raw:
            _raise_collision(
                quarantine_directory, kind, address,
                "EXISTING_EQUAL_ADDRESS_HAS_DIFFERENT_BYTES",
                [("existing", existing), ("incoming", raw)])
        return False

    directory = os.path.dirname(path)
    descriptor, staged = tempfile.mkstemp(
        prefix=".closed-artifact-stage-", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(staged, path)
        except FileExistsError:
            existing = _read_regular(
                path, "concurrent archive address")
            if existing != raw:
                _raise_collision(
                    quarantine_directory, kind, address,
                    "CONCURRENT_EQUAL_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing), ("incoming", raw)])
            return False
        return True
    finally:
        try:
            os.unlink(staged)
        except FileNotFoundError:
            pass


def _publish_object(
        path, raw, *, artifact_id, quarantine_directory):
    return _publish_exact(
        path, raw, kind="artifact", address=artifact_id,
        quarantine_directory=quarantine_directory)


def _publish_root(
        path, raw, *, manifest_id, quarantine_directory):
    return _publish_exact(
        path, raw, kind="manifest", address=manifest_id,
        quarantine_directory=quarantine_directory)


def _validate_result(result):
    _schema_validator(RESULT_SCHEMA).validate(result)
    # JSON Schema admits 1.0 as an integer; operational counts retain the
    # existing exact-Python-integer rule and their cross-field accounting.
    if (not all(isinstance(result[field], int) for field in (
                "artifact_count", "root_count", "objects_published",
                "objects_idempotent")) or
            result["objects_published"] + result["objects_idempotent"] !=
            result["artifact_count"]):
        raise DurableArchiveRejected("invalid durable archive result")
    return result


class DurableClosureArchiveSession:
    """Process-local persistence session for one compiled profile registry."""

    __slots__ = ("_registry", "_registry_id", "_sealed")

    def __init__(self, registry):
        if not isinstance(registry, CompiledProfileRegistry):
            raise DurableArchiveRejected(
                "durable archive requires a compiled profile registry")
        object.__setattr__(self, "_registry", registry)
        object.__setattr__(
            self, "_registry_id", registry.document["registry_id"])
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("durable archive sessions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("durable archive sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("durable archive sessions are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def product_writer_authority(self):
        return False

    def _input_closure(self, resolved):
        if not isinstance(resolved, ResolvedArtifactClosure):
            raise DurableArchiveRejected(
                "durable archive input is not a resolved closure")
        manifest_raw = CI.canonical_bytes(resolved.manifest)
        assignments = tuple(
            (resolved.artifact_reference(artifact_id),
             resolved.artifact_bytes(artifact_id))
            for artifact_id in resolved.artifact_ids)
        replayed = resolve_closure(
            manifest_raw, assignments, self._registry)
        if (
                replayed.manifest_id != resolved.manifest_id or
                replayed.root_ids != resolved.root_ids):
            raise DurableArchiveRejected(
                "durable archive input changed under fresh resolution")
        return replayed, manifest_raw, assignments

    def _layout(self, archive_directory, quarantine_directory):
        archive_directory = _ensure_directory(archive_directory)
        objects = _ensure_directory(os.path.join(archive_directory, "objects"))
        roots = _ensure_directory(os.path.join(archive_directory, "roots"))
        if quarantine_directory is None:
            quarantine_directory = os.path.join(
                os.path.dirname(archive_directory),
                os.path.basename(archive_directory) + "-quarantine")
        quarantine_directory = os.path.abspath(quarantine_directory)
        return archive_directory, objects, roots, quarantine_directory

    def _read_assignments(self, manifest, objects_directory, *, known=None):
        assignments = []
        for reference in manifest["body"]["artifact_index"]:
            artifact_id = reference["artifact_id"]
            path = _object_path(objects_directory, artifact_id)
            raw = _read_regular(path, "archived artifact")
            # Inside a single write transaction, exact equality to the fully
            # checked input is stronger than hashing/parsing it again. Fresh
            # public reads have no such input and still resolve every profile.
            if (raw != known._artifact_bytes[artifact_id] if known is not None else
                    reference["byte_count"] != len(raw) or
                    reference["sha256"] != _sha256(raw)):
                raise DurableArchiveRejected(
                    "archived artifact differs from its root reference")
            assignments.append((reference, raw))
        return tuple(assignments)

    def _load_from_layout(
            self, roots_directory, objects_directory, manifest_id, *, known=None):
        root_path = _root_path(roots_directory, manifest_id)
        root_raw = _read_regular(root_path, "archived manifest root")
        if known is not None:
            if root_raw != known._manifest_raw or manifest_id != known.manifest_id:
                raise DurableArchiveRejected("persisted root differs from its checked closure")
            self._read_assignments(known.manifest, objects_directory, known=known)
            return known
        manifest = loads_exact_closure_manifest(root_raw)
        if (
                manifest["manifest_id"] != manifest_id or
                manifest["body"]["profile_registry"]["artifact_id"] !=
                self._registry_id):
            raise DurableArchiveRejected(
                "archived manifest differs from the selected registry/root")
        assignments = self._read_assignments(manifest, objects_directory)
        return resolve_closure(
            root_raw, assignments, self._registry)

    def load(self, archive_directory, manifest_id):
        archive = os.path.abspath(archive_directory)
        objects = os.path.join(archive, "objects")
        roots = os.path.join(archive, "roots")
        for path in (archive, objects, roots):
            if not os.path.isdir(path) or os.path.islink(path):
                raise DurableArchiveRejected(
                    "durable archive layout is unavailable")
        return self._load_from_layout(roots, objects, manifest_id)

    def archive(
            self, resolved, archive_directory, quarantine_directory=None):
        replayed, manifest_raw, assignments = self._input_closure(resolved)
        archive_directory, objects, roots, quarantine = self._layout(
            archive_directory, quarantine_directory)
        manifest_id = replayed.manifest_id
        root_path = _root_path(roots, manifest_id)
        expected_raw = {
            reference["artifact_id"]: raw for reference, raw in assignments}

        # A published root is authoritative only for this physical archive
        # transaction.  It must already flatten to the complete exact closure;
        # a missing/corrupt object cannot be silently repaired under it.
        if os.path.lexists(root_path):
            existing_root = _read_regular(
                root_path, "existing archived manifest root")
            if existing_root != manifest_raw:
                _raise_collision(
                    quarantine, "manifest", manifest_id,
                    "EXISTING_EQUAL_ROOT_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing_root), ("incoming", manifest_raw)])
            for artifact_id in sorted(expected_raw):
                path = _object_path(objects, artifact_id)
                if not os.path.lexists(path):
                    _raise_collision(
                        quarantine, "artifact", artifact_id,
                        "PUBLISHED_ROOT_IS_MISSING_REFERENCED_ARTIFACT",
                        [("published-root", existing_root),
                         ("expected-artifact", expected_raw[artifact_id])])
                existing = _read_regular(
                    path, "published-root archived artifact")
                if existing != expected_raw[artifact_id]:
                    _raise_collision(
                        quarantine, "artifact", artifact_id,
                        "PUBLISHED_ROOT_ARTIFACT_HAS_DIFFERENT_BYTES",
                        [("existing", existing),
                         ("incoming", expected_raw[artifact_id]),
                         ("published-root", existing_root)])
            try:
                loaded = self._load_from_layout(roots, objects, manifest_id, known=replayed)
            except (FileNotFoundError, DurableArchiveRejected, ValueError) as exc:
                _raise_collision(
                    quarantine, "manifest", manifest_id,
                    "PUBLISHED_ROOT_DOES_NOT_RESOLVE_COMPLETE_EXACT_CLOSURE",
                    [("published-root", existing_root),
                     ("incoming-root", manifest_raw),
                     ("diagnostic-code",
                      type(exc).__name__.encode("ascii"))])
            if loaded.root_ids != replayed.root_ids:
                raise DurableArchiveRejected(
                    "idempotent archive replay changed the root set")
            EVIDENCE_FILES.fsync_directory(objects)
            EVIDENCE_FILES.fsync_directory(roots)
            EVIDENCE_FILES.fsync_directory(archive_directory)
            return _validate_result({
                "schema": RESULT_SCHEMA,
                "manifest_id": manifest_id,
                "artifact_count": len(assignments),
                "root_count": len(replayed.root_ids),
                "objects_published": 0,
                "objects_idempotent": len(assignments),
                "root_publication": "IDEMPOTENT",
                "physical_closure_replayed": True,
                "category_algebra_recomputed": False,
                "archive_persistence_authority": True,
                "scientific_authority": False,
                "admission_authority": False,
                "product_writer_authority": False,
                "product_authority": False,
            })

        # Complete every existing-address comparison before the first new
        # object is linked.  This prevents a known collision from leaving a
        # partially advanced transaction.
        missing = []
        idempotent = 0
        for artifact_id in sorted(expected_raw):
            path = _object_path(objects, artifact_id)
            if not os.path.lexists(path):
                missing.append(artifact_id)
                continue
            existing = _read_regular(path, "existing archived artifact")
            if existing != expected_raw[artifact_id]:
                _raise_collision(
                    quarantine, "artifact", artifact_id,
                    "EXISTING_EQUAL_ARTIFACT_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing),
                     ("incoming", expected_raw[artifact_id])])
            idempotent += 1

        published = 0
        for artifact_id in missing:
            path = _object_path(objects, artifact_id)
            created = _publish_object(
                path, expected_raw[artifact_id], artifact_id=artifact_id,
                quarantine_directory=quarantine)
            if created:
                published += 1
            else:
                idempotent += 1
        EVIDENCE_FILES.fsync_directory(objects)

        # Every persisted payload must equal its checked immutable input
        # before the root appears. This establishes the same complete graph
        # without another round of identical profile/dependency evaluation.
        self._read_assignments(replayed.manifest, objects, known=replayed)

        root_created = _publish_root(
            root_path, manifest_raw, manifest_id=manifest_id,
            quarantine_directory=quarantine)
        EVIDENCE_FILES.fsync_directory(roots)
        EVIDENCE_FILES.fsync_directory(archive_directory)
        final = self._load_from_layout(roots, objects, manifest_id, known=replayed)
        if final.root_ids != replayed.root_ids:
            raise DurableArchiveRejected(
                "durable archive changed after root publication")
        return _validate_result({
            "schema": RESULT_SCHEMA,
            "manifest_id": manifest_id,
            "artifact_count": len(assignments),
            "root_count": len(replayed.root_ids),
            "objects_published": published,
            "objects_idempotent": idempotent,
            "root_publication": (
                "PUBLISHED" if root_created else "IDEMPOTENT"),
            "physical_closure_replayed": True,
            "category_algebra_recomputed": False,
            "archive_persistence_authority": True,
            "scientific_authority": False,
            "admission_authority": False,
            "product_writer_authority": False,
            "product_authority": False,
        })


def open_archive_session(registry):
    return DurableClosureArchiveSession(registry)
