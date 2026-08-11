"""Declared-graph scaffold for a possible ADR 0031 D9 closure artifact.

This proposal-only module freezes exact bytes in a finite graph supplied by a
caller.  It can detect structural differences inside that declared graph.  It
does not discover the real route inventory, compile transitive imports,
attest backend or environment adequacy, execute qualification, establish role
semantics, or grant replay exemption or any scientific/product authority.

Occurrence keys and locators make a manifest inspectable; they are not
semantic identity.  A dependency identity is its declared role, registered
candidate artifact profile, media type, and exact bytes.  A route identity is
its declared route profile, registry entry, entrypoint, and capabilities.
Aliases of either semantic identity are rejected rather than counted twice.

All dependency locators are interpreted relative to a caller-supplied root.
The machine path is never persisted.  Instead, the manifest freezes one
content-derived locator-base artifact and binds its identity into every route
closure.  This is containment and byte binding only; a future registered
compiler/validator must establish that the anchor and labels have the claimed
real-world meaning.
"""

import functools
import hashlib
import os
import posixpath
import re

import jsonschema

import canonical_identity as CI


SCHEMA = "t-ext-qual-dependency-closure@v1-candidate"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
AUTHORITY = (
    "proposal_only_declared_graph_scaffold_no_d9_closure_no_qualification_"
    "no_replay_exemption_no_ingest_no_admission_no_mapping_no_external_"
    "error_no_writer_no_product")

DEPENDENCY_ROLES = (
    "ruleset_registry",
    "native_claim_registry",
    "categorical_profile_registry",
    "identity_registry",
    "equivalence_registry",
    "construction_registry",
    "relation_registry",
    "mapping_registry",
    "route_registry",
    "source_manifest",
    "source_adapter",
    "field_interpretation",
    "solver_code",
    "completion_code",
    "recognition_code",
    "verifier_code",
    "replay_code",
    "comparison_code",
    "backend_identity",
    "environment_identity",
)

REGISTRY_ROLES = frozenset(DEPENDENCY_ROLES[:9])
COMMON_ROUTE_ROLES = REGISTRY_ROLES | {
    "backend_identity",
    "environment_identity",
}
SOURCE_INPUT_ROLES = {
    "source_manifest",
    "source_adapter",
    "field_interpretation",
}
SOURCE_SHAPED_ROUTE_ROLES = SOURCE_INPUT_ROLES | {
    "verifier_code",
    "replay_code",
    "comparison_code",
}

REGISTRY_ARTIFACT_PROFILE = (
    "t-ext-qual-registry-exact-bytes@v1-candidate")
SOURCE_MANIFEST_ARTIFACT_PROFILE = (
    "t-ext-qual-source-manifest-exact-bytes@v1-candidate")
SOURCE_ADAPTER_ARTIFACT_PROFILE = (
    "t-ext-qual-source-adapter-exact-bytes@v1-candidate")
FIELD_INTERPRETATION_ARTIFACT_PROFILE = (
    "t-ext-qual-field-interpretation-exact-bytes@v1-candidate")
EXECUTABLE_ARTIFACT_PROFILE = (
    "t-ext-qual-executable-exact-bytes@v1-candidate")
BACKEND_IDENTITY_ARTIFACT_PROFILE = (
    "t-ext-qual-backend-identity-exact-bytes@v1-candidate")
ENVIRONMENT_IDENTITY_ARTIFACT_PROFILE = (
    "t-ext-qual-environment-identity-exact-bytes@v1-candidate")

DEPENDENCY_PROFILE_RULES = {
    REGISTRY_ARTIFACT_PROFILE: {
        "roles": REGISTRY_ROLES,
        "media_type": "application/octet-stream",
    },
    SOURCE_MANIFEST_ARTIFACT_PROFILE: {
        "roles": frozenset({"source_manifest"}),
        "media_type": "application/octet-stream",
    },
    SOURCE_ADAPTER_ARTIFACT_PROFILE: {
        "roles": frozenset({"source_adapter"}),
        "media_type": "application/octet-stream",
    },
    FIELD_INTERPRETATION_ARTIFACT_PROFILE: {
        "roles": frozenset({"field_interpretation"}),
        "media_type": "application/octet-stream",
    },
    EXECUTABLE_ARTIFACT_PROFILE: {
        "roles": frozenset({
            "solver_code",
            "completion_code",
            "recognition_code",
            "verifier_code",
            "replay_code",
            "comparison_code",
        }),
        "media_type": "application/octet-stream",
    },
    BACKEND_IDENTITY_ARTIFACT_PROFILE: {
        "roles": frozenset({"backend_identity"}),
        "media_type": "application/octet-stream",
    },
    ENVIRONMENT_IDENTITY_ARTIFACT_PROFILE: {
        "roles": frozenset({"environment_identity"}),
        "media_type": "application/octet-stream",
    },
}

DEPENDENCY_PROFILE_BY_ROLE = {}
for _artifact_profile, _artifact_rule in DEPENDENCY_PROFILE_RULES.items():
    for _dependency_role in _artifact_rule["roles"]:
        DEPENDENCY_PROFILE_BY_ROLE[_dependency_role] = _artifact_profile
ARTIFACT_PROFILE_MEDIA_TYPE = {
    profile: rule["media_type"]
    for profile, rule in DEPENDENCY_PROFILE_RULES.items()
}

LOCATOR_BASE_PROFILE = (
    "t-ext-qual-portable-locator-base-exact-bytes@v1-candidate")
LOCATOR_BASE_MEDIA_TYPE = "application/octet-stream"

ROUTE_PROFILE_BY_KIND = {
    "source_shaped": (
        "t-ext-qual-source-shaped-declared-route@v1-candidate"),
    "synthetic_isolation_control": (
        "t-ext-qual-synthetic-isolation-declared-route@v1-candidate"),
}
CAPABILITY_ROLE = {
    "solver": "solver_code",
    "completion": "completion_code",
    "recognition": "recognition_code",
    "verifier": "verifier_code",
    "replay": "replay_code",
    "comparison": "comparison_code",
}

PENDING_REGISTERED_CLOSURE = {
    "dependency_role_profile_registry_compiler": "PENDING",
    "route_inventory_capability_validator": "PENDING",
    "transitive_import_closure_compiler": "PENDING",
    "source_manifest_adapter_replay": "PENDING",
    "backend_environment_attestation": "PENDING",
    "actual_route_qualification": "PENDING",
}

_SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "schemas",
    "t_ext_qual_dependency_closure_v1_candidate.schema.json",
)
_KEY = re.compile(r"^[a-z0-9][a-z0-9._:-]*$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/:-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")

_LOCATOR_BASE_TAG = "autotqft-t-ext-qual-locator-base@v1"
_DEPENDENCY_TAG = "autotqft-t-ext-qual-dependency@v1"
_ROUTE_IDENTITY_TAG = "autotqft-t-ext-qual-route-identity@v1"
_ROUTE_CLOSURE_TAG = "autotqft-t-ext-qual-route-declared-closure@v1"
_MANIFEST_TAG = "autotqft-t-ext-qual-declared-graph-manifest@v1"


class QualificationClosureRejected(ValueError):
    """The proposal-only declared-graph contract was rejected."""


class QualificationClosureStale(RuntimeError):
    """A recorded exact-byte artifact differs under the supplied root."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _digest(tag, body):
    return _sha256(CI.canonical_bytes([tag, body]))


def _locator_base_id(row):
    identity = {
        "profile": row["profile"],
        "media_type": row["media_type"],
        "byte_count": row["byte_count"],
        "sha256": row["sha256"],
    }
    return "t-ext-qual-locator-base-sha256-" + _digest(
        _LOCATOR_BASE_TAG, identity)


def _dependency_id(row):
    identity = {
        "role": row["role"],
        "artifact_profile": row["artifact_profile"],
        "media_type": row["media_type"],
        "byte_count": row["byte_count"],
        "sha256": row["sha256"],
    }
    return "t-ext-qual-dependency-sha256-" + _digest(
        _DEPENDENCY_TAG, identity)


def _route_identity_id(route):
    identity = {
        "route_kind": route["route_kind"],
        "route_profile": route["route_profile"],
        "route_registry_entry": route["route_registry_entry"],
        "entrypoint": route["entrypoint"],
        "declared_capabilities": route["declared_capabilities"],
    }
    return "t-ext-qual-route-sha256-" + _digest(
        _ROUTE_IDENTITY_TAG, identity)


def _route_closure_id(locator_base_id, route_identity_id, dependency_ids):
    return "t-ext-qual-route-closure-sha256-" + _digest(
        _ROUTE_CLOSURE_TAG,
        {
            "locator_base_id": locator_base_id,
            "route_identity_id": route_identity_id,
            "dependency_ids": dependency_ids,
        },
    )


def _manifest_id(body):
    return "t-ext-qual-manifest-sha256-" + _digest(_MANIFEST_TAG, body)


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise QualificationClosureRejected(
            "T-EXT-QUAL candidate schema rejected the document") from exc


def _canonical_locator(locator):
    if not isinstance(locator, str) or not locator or "\\" in locator:
        raise QualificationClosureRejected(
            "locator must be a nonempty root-relative POSIX path")
    normalized = posixpath.normpath(locator)
    if (normalized != locator or normalized in (".", "..") or
            normalized.startswith("../") or locator.startswith("/")):
        raise QualificationClosureRejected(
            "locator escapes or is not canonical root-relative POSIX")
    return locator


def _read_locator(root, locator):
    locator = _canonical_locator(locator)
    root_real = os.path.realpath(os.path.abspath(root))
    path = os.path.join(root_real, *locator.split("/"))
    path_real = os.path.realpath(path)
    try:
        contained = os.path.commonpath([root_real, path_real]) == root_real
    except ValueError as exc:
        raise QualificationClosureRejected(
            "locator is outside the supplied root") from exc
    if not contained or not os.path.isfile(path_real):
        raise QualificationClosureRejected(
            "locator is missing or outside the supplied root")
    with open(path_real, "rb") as handle:
        return handle.read()


def _require_key(value, label):
    if not isinstance(value, str) or not _KEY.fullmatch(value):
        raise QualificationClosureRejected("invalid " + label)
    return value


def _require_profile(value, label):
    if not isinstance(value, str) or not _PROFILE.fullmatch(value):
        raise QualificationClosureRejected("invalid " + label)
    return value


def _require_dependency_contract(role, artifact_profile, media_type):
    if role not in DEPENDENCY_ROLES:
        raise QualificationClosureRejected(
            "dependency uses an unregistered candidate role label")
    rule = DEPENDENCY_PROFILE_RULES.get(artifact_profile)
    if rule is None or role not in rule["roles"]:
        raise QualificationClosureRejected(
            "dependency role and candidate artifact profile mismatch")
    if (not isinstance(media_type, str) or
            not _MEDIA_TYPE.fullmatch(media_type) or
            media_type != rule["media_type"]):
        raise QualificationClosureRejected(
            "dependency media type and candidate artifact profile mismatch")


def _normalize_locator_base(root, source):
    if not isinstance(source, dict) or set(source) != {
            "profile", "identity_locator", "media_type"}:
        raise QualificationClosureRejected(
            "locator-base plan item has the wrong fields")
    if source["profile"] != LOCATOR_BASE_PROFILE:
        raise QualificationClosureRejected(
            "locator-base profile is not the registered candidate profile")
    if source["media_type"] != LOCATOR_BASE_MEDIA_TYPE:
        raise QualificationClosureRejected(
            "locator-base media type does not match its candidate profile")
    locator = _canonical_locator(source["identity_locator"])
    raw = _read_locator(root, locator)
    row = {
        "profile": source["profile"],
        "identity_locator": locator,
        "media_type": source["media_type"],
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }
    row["locator_base_id"] = _locator_base_id(row)
    return row


def _normalize_dependencies(root, rows):
    if not isinstance(rows, list) or not rows:
        raise QualificationClosureRejected(
            "dependency plan must contain a nonempty list")
    dependencies = []
    seen_keys = set()
    seen_identities = set()
    for source in rows:
        if not isinstance(source, dict) or set(source) != {
                "dependency_key", "role", "artifact_profile", "locator",
                "media_type"}:
            raise QualificationClosureRejected(
                "dependency plan item has the wrong fields")
        dependency_key = _require_key(
            source["dependency_key"], "dependency key")
        if dependency_key in seen_keys:
            raise QualificationClosureRejected(
                "dependency plan repeats an occurrence key")
        seen_keys.add(dependency_key)
        role = source["role"]
        artifact_profile = source["artifact_profile"]
        media_type = source["media_type"]
        _require_dependency_contract(role, artifact_profile, media_type)
        locator = _canonical_locator(source["locator"])
        raw = _read_locator(root, locator)
        row = {
            "dependency_key": dependency_key,
            "role": role,
            "artifact_profile": artifact_profile,
            "locator": locator,
            "media_type": media_type,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        }
        row["dependency_id"] = _dependency_id(row)
        if row["dependency_id"] in seen_identities:
            raise QualificationClosureRejected(
                "dependency plan aliases one semantic dependency identity")
        seen_identities.add(row["dependency_id"])
        dependencies.append(row)
    dependencies.sort(key=lambda row: row["dependency_key"])
    roles = {row["role"] for row in dependencies}
    missing = sorted(set(DEPENDENCY_ROLES) - roles)
    if missing:
        raise QualificationClosureRejected(
            "declared graph omits mandatory candidate role labels: " +
            ", ".join(missing))
    return dependencies


def _role_counts(dependencies):
    counts = {}
    for row in dependencies:
        counts[row["role"]] = counts.get(row["role"], 0) + 1
    return [
        {"role": role, "count": counts[role]}
        for role in sorted(counts)
    ]


def _normalize_capabilities(values):
    if (not isinstance(values, list) or not values or
            any(value not in CAPABILITY_ROLE for value in values) or
            len(values) != len(set(values))):
        raise QualificationClosureRejected(
            "declared capabilities must be a nonempty unique registered list")
    return sorted(values)


def _require_capability_role_coherence(capabilities, roles):
    declared_roles = {CAPABILITY_ROLE[item] for item in capabilities}
    bound_capability_roles = set(CAPABILITY_ROLE.values()) & roles
    if declared_roles != bound_capability_roles:
        raise QualificationClosureRejected(
            "declared route capabilities and bound code roles disagree")


def _normalize_routes(rows, dependency_by_key, locator_base_id):
    if not isinstance(rows, list) or not rows:
        raise QualificationClosureRejected(
            "route plan must contain a nonempty list")
    routes = []
    seen_keys = set()
    seen_identities = set()
    for source in rows:
        if not isinstance(source, dict) or set(source) != {
                "route_key", "route_kind", "route_profile",
                "route_registry_entry", "entrypoint",
                "declared_capabilities", "dependency_keys",
                "source_manifest_keys"}:
            raise QualificationClosureRejected(
                "route plan item has the wrong fields")
        route_key = _require_key(source["route_key"], "route key")
        if route_key in seen_keys:
            raise QualificationClosureRejected(
                "route plan repeats an occurrence key")
        seen_keys.add(route_key)
        route_kind = source["route_kind"]
        expected_profile = ROUTE_PROFILE_BY_KIND.get(route_kind)
        if expected_profile is None:
            raise QualificationClosureRejected("route kind is not registered")
        route_profile = source["route_profile"]
        if route_profile != expected_profile:
            raise QualificationClosureRejected(
                "route kind and declared route profile mismatch")
        route_registry_entry = _require_profile(
            source["route_registry_entry"], "route registry entry")
        entrypoint = source["entrypoint"]
        if (not isinstance(entrypoint, dict) or
                set(entrypoint) != {"component", "operation"}):
            raise QualificationClosureRejected(
                "route entrypoint must name component and operation")
        entrypoint = {
            "component": _require_profile(
                entrypoint["component"], "entrypoint component"),
            "operation": _require_profile(
                entrypoint["operation"], "entrypoint operation"),
        }
        capabilities = _normalize_capabilities(
            source["declared_capabilities"])

        keys = source["dependency_keys"]
        if (not isinstance(keys, list) or not keys or
                any(not isinstance(key, str) for key in keys) or
                len(keys) != len(set(keys))):
            raise QualificationClosureRejected(
                "route dependency keys must be a nonempty unique list")
        unknown = sorted(set(keys) - set(dependency_by_key))
        if unknown:
            raise QualificationClosureRejected(
                "route names unknown dependency occurrences: " +
                ", ".join(unknown))
        keys = sorted(keys)
        dependencies = [dependency_by_key[key] for key in keys]
        roles = {row["role"] for row in dependencies}
        missing_common = sorted(COMMON_ROUTE_ROLES - roles)
        if missing_common:
            raise QualificationClosureRejected(
                "route omits common declared role labels: " +
                ", ".join(missing_common))
        _require_capability_role_coherence(capabilities, roles)

        source_keys = source["source_manifest_keys"]
        if (not isinstance(source_keys, list) or
                any(not isinstance(key, str) for key in source_keys) or
                len(source_keys) != len(set(source_keys))):
            raise QualificationClosureRejected(
                "source manifest keys must be a unique list")
        source_keys = sorted(source_keys)
        if any(key not in keys for key in source_keys):
            raise QualificationClosureRejected(
                "source manifest occurrence is not bound by its route")
        if any(dependency_by_key[key]["role"] != "source_manifest"
               for key in source_keys):
            raise QualificationClosureRejected(
                "source manifest occurrence names another declared role")
        actual_source_keys = sorted(
            row["dependency_key"] for row in dependencies
            if row["role"] == "source_manifest")
        if source_keys != actual_source_keys:
            raise QualificationClosureRejected(
                "source manifest occurrence list is not exact")
        if route_kind == "source_shaped":
            missing_source = sorted(SOURCE_SHAPED_ROUTE_ROLES - roles)
            if missing_source:
                raise QualificationClosureRejected(
                    "source-shaped route omits declared role labels: " +
                    ", ".join(missing_source))
            if not source_keys:
                raise QualificationClosureRejected(
                    "source-shaped route lacks a source manifest occurrence")
        elif roles & SOURCE_INPUT_ROLES:
            raise QualificationClosureRejected(
                "synthetic isolation route binds source-input role labels")

        dependency_ids = sorted(row["dependency_id"] for row in dependencies)
        route = {
            "route_key": route_key,
            "route_kind": route_kind,
            "route_profile": route_profile,
            "route_registry_entry": route_registry_entry,
            "entrypoint": entrypoint,
            "declared_capabilities": capabilities,
            "locator_base_id": locator_base_id,
            "source_manifest_dependency_ids": sorted(
                dependency_by_key[key]["dependency_id"]
                for key in source_keys),
            "dependency_ids": dependency_ids,
            "dependency_role_counts": _role_counts(dependencies),
            "dependency_count": len(dependency_ids),
        }
        route["route_identity_id"] = _route_identity_id(route)
        if route["route_identity_id"] in seen_identities:
            raise QualificationClosureRejected(
                "route plan aliases one semantic route identity")
        seen_identities.add(route["route_identity_id"])
        route["dependency_closure_id"] = _route_closure_id(
            locator_base_id, route["route_identity_id"], dependency_ids)
        routes.append(route)
    routes.sort(key=lambda row: row["route_key"])
    return routes


def _dependency_usage(dependencies, routes):
    usage = {row["dependency_id"]: [] for row in dependencies}
    for route in routes:
        for dependency_id in route["dependency_ids"]:
            usage[dependency_id].append(route["route_identity_id"])
    unused = sorted(
        row["dependency_key"] for row in dependencies
        if not usage[row["dependency_id"]])
    if unused:
        raise QualificationClosureRejected(
            "declared graph contains unbound dependency occurrences: " +
            ", ".join(unused))
    return [
        {
            "dependency_id": dependency_id,
            "route_identity_ids": sorted(usage[dependency_id]),
        }
        for dependency_id in sorted(usage)
    ]


def _accounting(dependencies, routes, usage):
    return {
        "dependency_count": len(dependencies),
        "route_count": len(routes),
        "dependency_edge_count": sum(
            route["dependency_count"] for route in routes),
        "source_manifest_count": sum(
            row["role"] == "source_manifest" for row in dependencies),
        "mandatory_role_count": len(DEPENDENCY_ROLES),
        "role_counts": _role_counts(dependencies),
        "dependency_ids": sorted(
            row["dependency_id"] for row in dependencies),
        "route_identity_ids": sorted(
            row["route_identity_id"] for row in routes),
        "route_dependency_closure_ids": sorted(
            row["dependency_closure_id"] for row in routes),
        "dependency_usage_count": len(usage),
    }


def build_candidate(root, plan):
    """Build a non-authoritative declared-graph candidate.

    ``root`` is a read/containment boundary and is never persisted.  The
    locator-base artifact and every dependency locator are resolved under the
    same supplied root.  This does not attest that the graph is real or
    complete; those compiler, validator, replay, and attestation steps remain
    explicitly pending.
    """
    if not isinstance(plan, dict) or set(plan) != {
            "locator_base", "dependencies", "routes"}:
        raise QualificationClosureRejected(
            "plan must contain locator_base, dependencies, and routes")
    locator_base = _normalize_locator_base(root, plan["locator_base"])
    dependencies = _normalize_dependencies(root, plan["dependencies"])
    dependency_by_key = {
        row["dependency_key"]: row for row in dependencies}
    routes = _normalize_routes(
        plan["routes"], dependency_by_key,
        locator_base["locator_base_id"])
    usage = _dependency_usage(dependencies, routes)
    body = {
        "activation": "proposal-only",
        "status": (
            "declared_graph_scaffold_not_compiled_not_attested_not_qualified"),
        "campaign": "T-EXT-QUAL",
        "decision_scope": "adr0031_d9_declared_graph_scaffold_only",
        "authority": AUTHORITY,
        "locator_base": locator_base,
        "dependencies": dependencies,
        "routes": routes,
        "dependency_usage": usage,
        "accounting": _accounting(dependencies, routes, usage),
        "declared_occurrence_accounting_self_consistent": True,
        "role_semantics_authority": False,
        "complete_legitimate_route_inventory_authority": False,
        "transitive_import_closure_authority": False,
        "backend_environment_adequacy_authority": False,
        "registered_dependency_compiler_applied": False,
        "registered_route_validator_applied": False,
        "transitive_import_closure_compiler_applied": False,
        "backend_environment_attestation_applied": False,
        "source_manifest_adapter_replay_applied": False,
        "qualification_executed": False,
        "replay_exemption_authority": False,
        "released": False,
        "scientific_verdict_authority": False,
        "route_qualification_authority": False,
        "ingest_authority": False,
        "admission_authority": False,
        "mapping_authority": False,
        "blind_product_coverage_authority": False,
        "external_error_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "release_authority": False,
        "pending_registered_closure": _copy_exact(
            PENDING_REGISTERED_CLOSURE),
        "structural_delta_scope": (
            "caller_declared_graph_only_no_replay_exemption"),
        "same_declared_closure_meaning": (
            "no_structural_change_detected_within_this_caller_declared_graph_only"),
    }
    exact_body = _copy_exact(body)
    document = {
        "schema": SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "manifest_id": _manifest_id(exact_body),
        "body": exact_body,
    }
    validate_candidate(document)
    return document


def _recompute_locator_base(locator_base, root):
    _canonical_locator(locator_base["identity_locator"])
    if locator_base["profile"] != LOCATOR_BASE_PROFILE:
        raise QualificationClosureRejected("locator-base profile is stale")
    if locator_base["media_type"] != LOCATOR_BASE_MEDIA_TYPE:
        raise QualificationClosureRejected("locator-base media type is stale")
    if locator_base["locator_base_id"] != _locator_base_id(locator_base):
        raise QualificationClosureRejected("locator-base identity is stale")
    if root is not None:
        raw = _read_locator(root, locator_base["identity_locator"])
        if (len(raw) != locator_base["byte_count"] or
                _sha256(raw) != locator_base["sha256"]):
            raise QualificationClosureStale(
                "frozen locator-base artifact changed under supplied root")


def _recompute_route(route, dependency_by_id, locator_base_id):
    dependency_ids = route["dependency_ids"]
    if dependency_ids != sorted(dependency_ids) or len(
            dependency_ids) != len(set(dependency_ids)):
        raise QualificationClosureRejected(
            "route dependency IDs are not canonical and unique")
    if any(dependency_id not in dependency_by_id
           for dependency_id in dependency_ids):
        raise QualificationClosureRejected(
            "route declared closure names an unknown dependency identity")
    if route["locator_base_id"] != locator_base_id:
        raise QualificationClosureRejected(
            "route declared closure uses another locator-base identity")
    expected_profile = ROUTE_PROFILE_BY_KIND.get(route["route_kind"])
    if route["route_profile"] != expected_profile:
        raise QualificationClosureRejected(
            "route kind and declared route profile mismatch")
    capabilities = route["declared_capabilities"]
    if capabilities != sorted(capabilities) or len(
            capabilities) != len(set(capabilities)) or any(
                item not in CAPABILITY_ROLE for item in capabilities):
        raise QualificationClosureRejected(
            "route declared capabilities are not canonical")
    dependencies = [dependency_by_id[item] for item in dependency_ids]
    roles = {row["role"] for row in dependencies}
    if not COMMON_ROUTE_ROLES.issubset(roles):
        raise QualificationClosureRejected(
            "route declared closure lost a common role label")
    _require_capability_role_coherence(capabilities, roles)
    source_ids = sorted(
        row["dependency_id"] for row in dependencies
        if row["role"] == "source_manifest")
    if route["source_manifest_dependency_ids"] != source_ids:
        raise QualificationClosureRejected(
            "route source-manifest occurrence accounting is stale")
    if route["route_kind"] == "source_shaped":
        if (not source_ids or
                not SOURCE_SHAPED_ROUTE_ROLES.issubset(roles)):
            raise QualificationClosureRejected(
                "source-shaped route declared closure is incomplete")
    elif roles & SOURCE_INPUT_ROLES:
        raise QualificationClosureRejected(
            "synthetic route declared closure acquired source-input labels")
    if route["dependency_count"] != len(dependency_ids):
        raise QualificationClosureRejected(
            "route dependency occurrence count is stale")
    if route["dependency_role_counts"] != _role_counts(dependencies):
        raise QualificationClosureRejected(
            "route declared-role accounting is stale")
    expected_identity = _route_identity_id(route)
    if route["route_identity_id"] != expected_identity:
        raise QualificationClosureRejected("semantic route identity is stale")
    expected_closure = _route_closure_id(
        locator_base_id, expected_identity, dependency_ids)
    if route["dependency_closure_id"] != expected_closure:
        raise QualificationClosureRejected(
            "route declared-closure identity is stale")


def validate_candidate(document, *, root=None):
    """Validate declared structure, identities, and optional live bytes.

    With ``root``, the locator-base artifact is checked first, then every
    dependency is reread relative to that same root.  Passing this function is
    not route qualification, role attestation, import compilation, or a
    scientific verdict.
    """
    _schema_validate(document)
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise QualificationClosureRejected("candidate authority is stale")
    if document["manifest_id"] != _manifest_id(body):
        raise QualificationClosureRejected("candidate manifest identity is stale")

    locator_base = body["locator_base"]
    _recompute_locator_base(locator_base, root)
    locator_base_id = locator_base["locator_base_id"]

    dependencies = body["dependencies"]
    if [row["dependency_key"] for row in dependencies] != sorted(
            row["dependency_key"] for row in dependencies):
        raise QualificationClosureRejected(
            "dependency occurrence index is not canonically ordered")
    if len({row["dependency_key"] for row in dependencies}) != len(
            dependencies):
        raise QualificationClosureRejected(
            "dependency occurrence index repeats a key")
    dependency_by_id = {}
    for row in dependencies:
        _canonical_locator(row["locator"])
        _require_dependency_contract(
            row["role"], row["artifact_profile"], row["media_type"])
        if row["dependency_id"] != _dependency_id(row):
            raise QualificationClosureRejected(
                "dependency semantic content identity is stale")
        if row["dependency_id"] in dependency_by_id:
            raise QualificationClosureRejected(
                "dependency occurrence index aliases a semantic identity")
        dependency_by_id[row["dependency_id"]] = row
        if root is not None:
            raw = _read_locator(root, row["locator"])
            if len(raw) != row["byte_count"] or _sha256(raw) != row["sha256"]:
                raise QualificationClosureStale(
                    "bound dependency bytes changed: " + row["dependency_key"])
    roles = {row["role"] for row in dependencies}
    if roles != set(DEPENDENCY_ROLES):
        raise QualificationClosureRejected(
            "candidate does not cover every mandatory candidate role label")

    routes = body["routes"]
    if [row["route_key"] for row in routes] != sorted(
            row["route_key"] for row in routes):
        raise QualificationClosureRejected(
            "route occurrence index is not canonical")
    if len({row["route_key"] for row in routes}) != len(routes):
        raise QualificationClosureRejected(
            "route occurrence index repeats a key")
    if len({row["route_identity_id"] for row in routes}) != len(routes):
        raise QualificationClosureRejected(
            "route occurrence index aliases a semantic route identity")
    for route in routes:
        _recompute_route(route, dependency_by_id, locator_base_id)

    expected_usage = _dependency_usage(dependencies, routes)
    if body["dependency_usage"] != expected_usage:
        raise QualificationClosureRejected(
            "dependency-to-route declared usage graph is stale")
    expected_accounting = _accounting(dependencies, routes, expected_usage)
    if body["accounting"] != expected_accounting:
        raise QualificationClosureRejected(
            "declared-graph exact occurrence accounting is stale")
    return document


def declared_closure_structural_delta(
        left_declared_candidate, right_declared_candidate):
    """Compare two caller-declared route closures without granting authority.

    Equal closure IDs mean only that the exact semantic route identity,
    locator-base identity, and explicitly bound dependency identities are the
    same in these two caller-declared graphs.  No result exempts a route from
    replay, qualification, validation, attestation, or scientific review.
    """
    validate_candidate(left_declared_candidate)
    validate_candidate(right_declared_candidate)
    left = {
        row["route_key"]: row
        for row in left_declared_candidate["body"]["routes"]
    }
    right = {
        row["route_key"]: row
        for row in right_declared_candidate["body"]["routes"]
    }
    same = []
    changed = []
    for route_key in sorted(set(left) & set(right)):
        if (left[route_key]["dependency_closure_id"] ==
                right[route_key]["dependency_closure_id"]):
            same.append(route_key)
        else:
            changed.append(route_key)
    return {
        "authority": (
            "caller_declared_graph_structural_delta_only_no_replay_exemption"),
        "same_declared_closure_meaning": (
            "no_structural_change_detected_within_these_caller_declared_graphs_only"),
        "replay_exemption_authority": False,
        "route_qualification_authority": False,
        "scientific_verdict_authority": False,
        "release_authority": False,
        "same_declared_route_closure_keys": same,
        "changed_declared_route_closure_keys": changed,
        "left_only_declared_route_keys": sorted(set(left) - set(right)),
        "right_only_declared_route_keys": sorted(set(right) - set(left)),
    }
