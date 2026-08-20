"""Exact descriptor snapshot for the flat-current scalar/A1 profile graph.

The historical 85-profile snapshot remains the immutable descriptor evidence
used by the frozen G5 package.  This separate snapshot records the reviewed
88-profile successor: the historical graph, one additional typed dependency
on the CR-1 Runtime descriptor, the three flat-current provenance profiles
that dependency reaches, and exact retargeting of closure-manifest/release-
route rules to that larger source universe.  It binds no callback and grants
no scientific, admission, writer, product, or release authority.
"""

import hashlib
import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE


SCHEMA = CLOSURE.PROFILE_REGISTRY_SCHEMA
PROFILE_COUNT = 88
REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")
ROOT_ARTIFACT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")
AUTHORITY = (
    "exact_flat_current_descriptor_snapshot_only_no_validator_or_release_"
    "authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SNAPSHOT = os.path.join(
    _HERE, "scalar_a1_release_current_profile_registry_v1_candidate.json")

_FALSE_AUTHORITY_FIELDS = (
    "caller_selected_validator_authority",
    "scientific_authority",
    "admission_authority",
    "writer_authority",
    "product_authority",
)


class ScalarA1ReleaseCurrentProfileSnapshotRejected(ValueError):
    """The fixed flat-current descriptor snapshot failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _profile_rows(document):
    return {
        row["artifact_schema"]: row
        for row in document["body"]["profiles"]
    }


def authority_acceptance_profile_graph(document):
    """Derive the complete type-level dependency graph without authority."""
    validate_registry(document)
    rows = _profile_rows(document)
    pending = [ROOT_ARTIFACT_SCHEMA]
    reachable = set()
    edges = []
    while pending:
        schema = pending.pop()
        if schema in reachable:
            continue
        if schema not in rows:
            raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
                "current profile root reaches an unregistered schema")
        reachable.add(schema)
        for rule in rows[schema]["dependency_rules"]:
            for target in rule["target_artifact_schemas"]:
                edges.append({
                    "dependent_artifact_schema": schema,
                    "role": rule["role"],
                    "dependency_artifact_schema": target,
                })
                pending.append(target)
    if reachable != set(rows):
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile root does not reach all 88 profiles")
    return {
        "root_artifact_schemas": [ROOT_ARTIFACT_SCHEMA],
        "reachable_artifact_schemas": sorted(reachable),
        "typed_dependency_edges": sorted(
            edges,
            key=lambda row: (
                row["dependent_artifact_schema"], row["role"],
                row["dependency_artifact_schema"])),
        "reachable_profile_count": len(reachable),
        "all_registered_profiles_reachable": True,
        "instance_occurrence_closure_established": False,
        "validator_callback_binding_established": False,
        "release_authority": False,
    }


def validate_registry(document, *, require_released=False):
    if require_released:
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot has no released authority")
    try:
        CLOSURE.validate_profile_registry(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot is invalid") from exc
    body = document["body"]
    profiles = body["profiles"]
    schemas = [row["artifact_schema"] for row in profiles]
    if (
            document["registry_id"] != REGISTRY_ID or
            len(profiles) != PROFILE_COUNT or
            len(set(schemas)) != PROFILE_COUNT or
            ROOT_ARTIFACT_SCHEMA not in set(schemas) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot changed its fixed boundary")
    return document


def load_registry(
        path=DEFAULT_SNAPSHOT, *, expected_registry_id=REGISTRY_ID,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot bytes are not canonical")
    validate_registry(document, require_released=require_released)
    if document["registry_id"] != expected_registry_id:
        raise ScalarA1ReleaseCurrentProfileSnapshotRejected(
            "current profile descriptor snapshot differs from its binding")
    authority_acceptance_profile_graph(document)
    return document, raw


def snapshot_sha256(path=DEFAULT_SNAPSHOT):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))
