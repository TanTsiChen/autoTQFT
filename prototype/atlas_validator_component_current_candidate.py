"""Self-contained flat validator-component descriptor candidate.

The flat artifact retains the complete effective-v25 role/scope projection.
The loader validates and selects descriptors but deliberately does not import
or execute their callbacks. Minting or validating one component binding also
checks that selected descriptor's complete source closure against current
repository bytes. Some unselected descriptors are intentionally stale and
therefore fail closed at that boundary.
"""

import functools
import hashlib
import os
import types

import atlas_subject_artifact_current_candidate as SUBJECTS
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES


SCHEMA = "atlas-validator-component-current-registry@v1-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@current-candidate-1")
AUTHORITY = "flat_complete_effective_v25_contract_no_verdict_no_writer"
REGISTRY_SHA256 = (
    "bbdb69f03096081ffa18376202b6a0de30b391ac3114c5506dfd4ef0b926139f")
ARTIFACT_ID_PREFIX = "atlas-validator-component-current-sha256-"
COMPONENT_BINDING_DOMAIN = (
    "autotqft.validator-component@atlas-current-candidate-v1")
COMPONENT_BINDING_NAMESPACE = "VC"
COMPONENT_BINDING_BODY_SCHEMA = (
    "atlas-current-validator-component-binding-body@v1")
REQUIRED_ROLE_COUNT = 14
OPEN_ROLE_COUNT = 3
UNSCOPED_COMPONENT_COUNT = 4
SCOPED_IMPLEMENTATION_COUNT = 43
SCOPE_COUNT = 57
ACTIVATION_BLOCKER_COUNT = 4
DEFERRED_REQUIREMENT_COUNT = 2
OPEN_REQUIREMENT_COUNT = 29
EXPECTED_OPEN_ROLES = (
    "assurance_bundle_validator", "claim_admission_validator",
    "claim_record_validator",
)
DEFAULT_REGISTRY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "atlas_validator_component_current_candidate.json")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_FIELDS = {
    "schema", "registry_version", "activation", "authority",
    "identity_domain_registry", "subject_artifact_registry",
    "required_roles", "unscoped_registry_components",
    "scoped_component_implementations", "scope_index",
    "scoped_implementation_count", "scope_count", "open_roles",
    "global_role_completion_claimed", "activation_blockers",
    "deferred_requirements", "open_requirements",
    "component_projection_semantics",
    "historical_source_chain_required_at_runtime", "callbacks_activated",
    "scientific_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "migration_authority",
    "compatibility_authority",
}
_SCOPED_COMPONENT_FIELDS = {
    "call_signature", "component_profile", "dependency_paths",
    "dependency_sha256", "entrypoint", "implementation_status", "role",
    "semantic_contract", "supported_scopes", "unsupported_scope_semantics",
}
_UNSCOPED_COMPONENT_FIELDS = {
    "component_profile", "dependency_paths", "dependency_sha256",
    "entrypoint", "implementation_status", "role", "semantic_contract",
}


class CurrentValidatorComponentRegistryRejected(ValueError):
    """The flat current validator-component registry failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_file(relative):
    if not isinstance(relative, str) or not relative:
        raise CurrentValidatorComponentRegistryRejected(
            "current component dependency path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise CurrentValidatorComponentRegistryRejected(
            "current component dependency is not one repository file")
    return path


def _dependency_digest(paths):
    rows = []
    for relative in paths:
        with open(_repo_file(relative), "rb") as handle:
            raw = handle.read()
        rows.append({
            "path": relative,
            "sha256": _sha256(raw),
        })
    return _sha256(CI.canonical_bytes(rows))


def _require_string_list(value, count, label):
    if (
            not isinstance(value, list) or len(value) != count or
            len(set(value)) != len(value) or
            any(not isinstance(row, str) or not row for row in value)):
        raise CurrentValidatorComponentRegistryRejected(
            "current component " + label + " changed")
    return tuple(value)


def _validate_component(component, *, scoped):
    expected = _SCOPED_COMPONENT_FIELDS if scoped else _UNSCOPED_COMPONENT_FIELDS
    if not isinstance(component, dict) or set(component) != expected:
        raise CurrentValidatorComponentRegistryRejected(
            "current component descriptor shape changed")
    for field in (
            "component_profile", "dependency_sha256",
            "implementation_status", "role", "semantic_contract"):
        if not isinstance(component[field], str) or not component[field]:
            raise CurrentValidatorComponentRegistryRejected(
                "current component descriptor has an invalid " + field)
    paths = component["dependency_paths"]
    if (
            not isinstance(paths, list) or not paths or
            len(paths) != len(set(paths)) or
            any(not isinstance(value, str) or not value for value in paths)):
        raise CurrentValidatorComponentRegistryRejected(
            "current component dependency inventory changed")
    entrypoint = component["entrypoint"]
    if (
            not isinstance(entrypoint, dict) or
            set(entrypoint) != {"module", "callable"} or
            any(not isinstance(entrypoint[field], str) or not entrypoint[field]
                for field in entrypoint)):
        raise CurrentValidatorComponentRegistryRejected(
            "current component entrypoint changed")
    if scoped:
        scopes = component["supported_scopes"]
        if (
                not isinstance(scopes, list) or not scopes or
                len(scopes) != len(set(scopes)) or
                any(not isinstance(value, str) or not value
                    for value in scopes) or
                component["unsupported_scope_semantics"] != "fail_closed" or
                not isinstance(component["call_signature"], str) or
                not component["call_signature"]):
            raise CurrentValidatorComponentRegistryRejected(
                "current scoped component contract changed")
    return component


def _validate_projection(document):
    required_roles = _require_string_list(
        document["required_roles"], REQUIRED_ROLE_COUNT, "required roles")
    open_roles = _require_string_list(
        document["open_roles"], OPEN_ROLE_COUNT, "open roles")
    if open_roles != EXPECTED_OPEN_ROLES or not set(open_roles) <= set(
            required_roles):
        raise CurrentValidatorComponentRegistryRejected(
            "current component open-role universe changed")

    implementations = document["scoped_component_implementations"]
    if (
            not isinstance(implementations, list) or
            len(implementations) != SCOPED_IMPLEMENTATION_COUNT or
            document["scoped_implementation_count"] !=
                SCOPED_IMPLEMENTATION_COUNT):
        raise CurrentValidatorComponentRegistryRejected(
            "current scoped implementation count changed")
    implementation_index = {}
    expected_scopes = {}
    for row in implementations:
        if (
                not isinstance(row, dict) or
                set(row) != {"implementation_id", "source_registry", "component"}):
            raise CurrentValidatorComponentRegistryRejected(
                "current scoped implementation shape changed")
        component = _validate_component(row["component"], scoped=True)
        implementation_id = row["implementation_id"]
        expected_id = _sha256(CI.canonical_bytes({
            "source_registry": row["source_registry"],
            "component": component,
        }))
        if implementation_id != expected_id or implementation_id in (
                implementation_index):
            raise CurrentValidatorComponentRegistryRejected(
                "current scoped implementation identity changed")
        implementation_index[implementation_id] = row
        if component["role"] not in required_roles:
            raise CurrentValidatorComponentRegistryRejected(
                "current scoped implementation has an unknown role")
        for scope in component["supported_scopes"]:
            key = component["role"], scope
            if key in expected_scopes:
                raise CurrentValidatorComponentRegistryRejected(
                    "current role/scope implementation is ambiguous")
            expected_scopes[key] = implementation_id
    if tuple(implementation_index) != tuple(sorted(implementation_index)):
        raise CurrentValidatorComponentRegistryRejected(
            "current scoped implementations are not canonically ordered")

    scope_rows = document["scope_index"]
    if (
            not isinstance(scope_rows, list) or len(scope_rows) != SCOPE_COUNT or
            document["scope_count"] != SCOPE_COUNT):
        raise CurrentValidatorComponentRegistryRejected(
            "current component scope count changed")
    scope_index = {}
    for row in scope_rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"role", "scope", "implementation_id"}):
            raise CurrentValidatorComponentRegistryRejected(
                "current component scope row changed")
        key = row["role"], row["scope"]
        if key in scope_index or row["implementation_id"] not in (
                implementation_index):
            raise CurrentValidatorComponentRegistryRejected(
                "current component scope is ambiguous or unresolved")
        scope_index[key] = row["implementation_id"]
    if (
            tuple(scope_index) != tuple(sorted(scope_index)) or
            scope_index != expected_scopes):
        raise CurrentValidatorComponentRegistryRejected(
            "current component scope projection is incomplete")

    unscoped_rows = document["unscoped_registry_components"]
    if not isinstance(unscoped_rows, list) or len(unscoped_rows) != (
            UNSCOPED_COMPONENT_COUNT):
        raise CurrentValidatorComponentRegistryRejected(
            "current unscoped component count changed")
    unscoped = {}
    for row in unscoped_rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"role", "source_registry", "component"}):
            raise CurrentValidatorComponentRegistryRejected(
                "current unscoped component shape changed")
        component = _validate_component(row["component"], scoped=False)
        role = row["role"]
        if (
                role != component["role"] or role not in required_roles or
                role in unscoped):
            raise CurrentValidatorComponentRegistryRejected(
                "current unscoped component role changed")
        unscoped[role] = row
    if set(open_roles) & (set(unscoped) | {role for role, _scope in scope_index}):
        raise CurrentValidatorComponentRegistryRejected(
            "an open component role acquired an implementation")

    blockers = _require_string_list(
        document["activation_blockers"], ACTIVATION_BLOCKER_COUNT,
        "activation blockers")
    deferred = _require_string_list(
        document["deferred_requirements"], DEFERRED_REQUIREMENT_COUNT,
        "deferred requirements")
    requirements = _require_string_list(
        document["open_requirements"], OPEN_REQUIREMENT_COUNT,
        "open requirements")
    if not set(blockers + deferred) <= set(requirements):
        raise CurrentValidatorComponentRegistryRejected(
            "current component blockers escaped the open-requirement set")
    return implementation_index, scope_index, unscoped


def loads_current_validator_component_registry(raw):
    if not isinstance(raw, bytes):
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry bytes are invalid") from exc
    if (
            raw != CI.canonical_bytes(document) + b"\n" or
            _sha256(raw) != REGISTRY_SHA256 or
            not isinstance(document, dict) or set(document) != _FIELDS or
            document["schema"] != SCHEMA or
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["component_projection_semantics"] !=
                "complete_effective_v25_semantics_rebound_to_current_exact_"
                "source_bytes_without_runtime_predecessor_execution" or
            document["historical_source_chain_required_at_runtime"] is not
                False or
            document["callbacks_activated"] is not False or
            document["global_role_completion_claimed"] is not False or
            any(document[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "release_authority", "writer_authority", "product_authority",
                "migration_authority", "compatibility_authority"))):
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry differs from its reviewed binding")
    _validate_projection(document)
    identities = IDENTITIES.open_default_current_identity_registry()
    subjects = SUBJECTS.open_default_current_subject_artifact_registry()
    if (
            document["identity_domain_registry"] !=
                identities.artifact_reference or
            document["subject_artifact_registry"] !=
                subjects.artifact_reference):
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry names another semantic interface")
    return document


def _load_exact(path):
    if (
            not isinstance(path, str) or not path or os.path.islink(path) or
            not os.path.isfile(path)):
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry path is not one real file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CurrentValidatorComponentRegistryRejected(
            "current component registry bytes are unavailable") from exc
    return loads_current_validator_component_registry(raw), raw


_FACTORY_TOKEN = object()


class ValidatedCurrentValidatorComponentRegistry:
    """Immutable descriptor selector over one complete flat artifact."""

    __slots__ = ("_raw", "_implementations", "_scopes", "_unscoped", "_sealed")

    def __init__(self, document, raw, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CurrentValidatorComponentRegistryRejected(
                "current component capability lacks its loader")
        implementations, scopes, unscoped = _validate_projection(document)
        object.__setattr__(self, "_raw", bytes(raw))
        object.__setattr__(self, "_implementations", types.MappingProxyType({
            key: CI.canonical_bytes(value)
            for key, value in implementations.items()}))
        object.__setattr__(self, "_scopes", types.MappingProxyType(dict(scopes)))
        object.__setattr__(self, "_unscoped", types.MappingProxyType({
            key: CI.canonical_bytes(value) for key, value in unscoped.items()}))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("current component capabilities are immutable")

    def __reduce__(self):
        raise TypeError("current component capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("current component capabilities are process-local")

    def __copy__(self):
        raise TypeError("current component capabilities cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("current component capabilities cannot be copied")

    @property
    def raw(self):
        return self._raw

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def registry_sha256(self):
        return _sha256(self._raw)

    @property
    def artifact_reference(self):
        import solver_verifier_contract as CONTRACT

        return CONTRACT.artifact_reference(
            ARTIFACT_ID_PREFIX + self.registry_sha256, SCHEMA, self._raw,
            media_type="application/json")

    @property
    def scope_keys(self):
        return tuple(self._scopes)

    @property
    def open_roles(self):
        return tuple(self.document["open_roles"])

    @property
    def callbacks_activated(self):
        return False

    @property
    def scientific_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

    @property
    def migration_authority(self):
        return False

    @property
    def compatibility_authority(self):
        return False

    def resolve_scoped_implementation(self, role, *, scope):
        if (
                not isinstance(role, str) or not role or
                not isinstance(scope, str) or not scope):
            raise CurrentValidatorComponentRegistryRejected(
                "current component role/scope selector is invalid")
        try:
            implementation_id = self._scopes[(role, scope)]
            raw = self._implementations[implementation_id]
        except KeyError as exc:
            raise CurrentValidatorComponentRegistryRejected(
                "current component role/scope does not resolve exactly once") \
                from exc
        return CI.loads_exact_json(raw.decode("utf-8"))

    def resolve_component_descriptor(self, role, *, scope):
        return self.resolve_scoped_implementation(role, scope=scope)[
            "component"]

    def validate_component_source(self, role, *, scope):
        implementation = self.resolve_scoped_implementation(
            role, scope=scope)
        component = implementation["component"]
        if _dependency_digest(component["dependency_paths"]) != component[
                "dependency_sha256"]:
            raise CurrentValidatorComponentRegistryRejected(
                "current component dependency closure changed")
        return implementation

    def resolve_unscoped_component(self, role):
        if not isinstance(role, str) or not role:
            raise CurrentValidatorComponentRegistryRejected(
                "current unscoped component role is invalid")
        try:
            return CI.loads_exact_json(self._unscoped[role].decode("utf-8"))
        except KeyError as exc:
            raise CurrentValidatorComponentRegistryRejected(
                "current unscoped component role does not resolve exactly once") \
                from exc

    def component_binding(self, role, *, scope):
        implementation = self.validate_component_source(role, scope=scope)
        body = {
            "schema": COMPONENT_BINDING_BODY_SCHEMA,
            "current_registry": self.artifact_reference,
            "source_registry": _copy_exact(implementation["source_registry"]),
            "role": role,
            "scope": scope,
            "implementation_id": implementation["implementation_id"],
            "component": _copy_exact(implementation["component"]),
            "callbacks_activated": False,
            "released_authority": False,
            "product_authority": False,
        }
        return CI.mint_identity(
            COMPONENT_BINDING_DOMAIN, COMPONENT_BINDING_NAMESPACE, body)

    def validate_component_binding(self, identity, role, *, scope):
        try:
            CI.validate_identity(
                identity, expected_domain=COMPONENT_BINDING_DOMAIN,
                expected_namespace=COMPONENT_BINDING_NAMESPACE)
            expected = self.component_binding(role, scope=scope)
            if (
                    identity["id"] != expected["id"] or
                    not CI.compare_identity_for_write(identity, expected)):
                raise ValueError("current component identity changed")
        except (KeyError, TypeError, ValueError) as exc:
            raise CurrentValidatorComponentRegistryRejected(
                "current component binding changed") from exc
        return identity


def open_current_validator_component_registry(path=DEFAULT_REGISTRY):
    document, raw = _load_exact(path)
    return ValidatedCurrentValidatorComponentRegistry(
        document, raw, _factory_token=_FACTORY_TOKEN)


@functools.lru_cache(maxsize=1)
def open_default_current_validator_component_registry():
    return open_current_validator_component_registry(DEFAULT_REGISTRY)
