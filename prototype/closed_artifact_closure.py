"""ADR 0040 proposal-only compact-reference closure boundary.

The module validates one exact artifact graph without invoking category
algebra.  Its resolved capability has no verdict, equivalence, admission,
writer, database, or product authority.  Hashes locate bytes; exact bytes and
registered profile checks decide whether the closure resolves.
"""

import functools
import hashlib
import os
import re
from dataclasses import dataclass
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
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
        CONTRACT._validate_artifact_reference(reference)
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
                    "dependency occurrence names missing exact bytes: "
                    "dependent=%s role=%s occurrence=%s target=%s" % (
                        artifact_id, occurrence.role,
                        occurrence.occurrence, dependency["artifact_id"]))
            if target["reference"] != dependency:
                raise ArtifactClosureUnresolved(
                    "dependency occurrence reference differs from its "
                    "assignment: dependent=%s role=%s occurrence=%s "
                    "target=%s" % (
                        artifact_id, occurrence.role,
                        occurrence.occurrence, dependency["artifact_id"]))
            if dependency["artifact_schema"] not in rules[occurrence.role]:
                raise ArtifactClosureRejected(
                    "dependency occurrence has a mistyped target: "
                    "dependent=%s role=%s occurrence=%s target=%s "
                    "target_schema=%s" % (
                        artifact_id, occurrence.role,
                        occurrence.occurrence, dependency["artifact_id"],
                        dependency["artifact_schema"]))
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
