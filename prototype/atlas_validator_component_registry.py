"""Content-bound release-candidate validators for the Stage-I Atlas.

This module closes one narrow part of the proposal-to-release boundary.  A
runtime caller may select a registered validation role, but it may not supply
the Python module, callable, dependency set, or implementation bytes for that
role.  Each implemented component binds:

* one fixed role-to-entrypoint mapping;
* the complete recursively discovered repository-local Python import closure;
* every registered non-Python data/schema dependency of that closure; and
* the exact pinned Python requirements file.

The current registry is a release candidate, not a released rule.  It covers
only the four deterministic registry validators that already exist.  Every
other claim-validation-suite role remains explicitly open, and requesting
released authority always fails.  This module issues no scientific verdict,
admits no claim, and writes no product data.
"""

import ast
import hashlib
import importlib
import os
import re
from functools import lru_cache
from types import MappingProxyType

import jsonschema

import canonical_identity as CI


SCHEMA = "atlas-validator-component-registry@v1"
COMPONENT_BODY_SCHEMA = "atlas-validator-component-body@v1"
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
ACTIVATION = "release-candidate"
REGISTRY_VERSION = "autotqft-atlas-validator-components@candidate-1"
SUITE = "scientific-claim-validation-suite@v1"
COMPONENT_DOMAIN = "autotqft.validator-component@atlas-candidate-v1"
COMPONENT_NAMESPACE = "VC"
REGISTRY_SEMANTIC_SHA256 = (
    "21e27e6550d8582bce59f6368691ed64c7bb5adf08b5080ab50a7472e1ad6e02")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v1_candidate.schema.json")
REQUIREMENTS_PATH = "requirements.txt"
PYTHON_CONTRACT = "CPython 3.12.x with exact requirements.txt pins"

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)(?!.*[\x00-\x1f\x7f]).+$")

_REQUIRED_ROLES = (
    "additional_artifact_relation_validator",
    "artifact_locator",
    "artifact_parser",
    "atlas_profile_registry_validator",
    "assurance_bundle_validator",
    "claim_admission_validator",
    "claim_contract_registry_validator",
    "claim_record_validator",
    "evidence_replayer",
    "identity_domain_registry_validator",
    "primary_artifact_validator",
    "proposition_validator",
    "subject_artifact_registry_validator",
    "subject_and_parent_validator",
)

_IMPLEMENTED_COMPONENT_SPECS = MappingProxyType({
    "atlas_profile_registry_validator": MappingProxyType({
        "component_profile":
            "exact-atlas-profile-registry-validator@candidate-1",
        "module": "atlas_profile_registry",
        "callable": "validate_registry",
        "semantic_contract":
            "exact_candidate_registry_structure_and_mc1_mc3_semantics",
    }),
    "claim_contract_registry_validator": MappingProxyType({
        "component_profile":
            "exact-claim-contract-registry-validator@candidate-1",
        "module": "atlas_claim_contract_registry",
        "callable": "validate_registry",
        "semantic_contract":
            "exact_candidate_mc4_record_and_gate_contract_semantics",
    }),
    "identity_domain_registry_validator": MappingProxyType({
        "component_profile":
            "exact-successor-identity-registry-validator@candidate-1",
        "module": "identity_domain_registry_successor",
        "callable": "validate_registry",
        "semantic_contract":
            "exact_candidate_base_plus_successor_identity_profile_union",
    }),
    "subject_artifact_registry_validator": MappingProxyType({
        "component_profile":
            "exact-subject-artifact-registry-validator@candidate-1",
        "module": "atlas_subject_artifact_registry",
        "callable": "validate_registry",
        "semantic_contract":
            "exact_candidate_subject_artifact_role_and_endpoint_semantics",
    }),
})

_MODULE_DATA_DEPENDENCIES = MappingProxyType({
    "atlas_claim_contract_registry": (
        "prototype/atlas_claim_contract_registry_proposal.json",
        "prototype/schemas/atlas_claim_contract_registry_v1_proposal.schema.json",
    ),
    "atlas_profile_registry": (
        "prototype/atlas_profile_registry_proposal.json",
        "prototype/schemas/atlas_profile_registry_v1_proposal.schema.json",
    ),
    "atlas_subject_artifact_registry": (
        "prototype/atlas_subject_artifact_registry_proposal.json",
        "prototype/schemas/atlas_subject_artifact_registry_v1_proposal.schema.json",
    ),
    "identity_domain_registry": (
        "prototype/identity_domain_registry_proposal.json",
    ),
    "identity_domain_registry_successor": (
        "prototype/identity_domain_registry_successor_proposal.json",
        "prototype/schemas/identity_domain_registry_successor_v1_proposal.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "fresh_process_component_execution",
    "human_rule_evolution_review",
    "independent_component_registry_replay",
    "released_runtime_environment_attestation",
    "remaining_validation_suite_components",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _safe_relative_path(value, label):
    if not isinstance(value, str) or not _SAFE_PATH.fullmatch(value):
        raise ValueError("%s is not a portable repository-relative path" % label)
    normalized = os.path.normpath(value).replace(os.sep, "/")
    if normalized != value or value in (".", ".."):
        raise ValueError("%s is not canonically normalized" % label)
    return value


def _repo_path(repo, relative):
    relative = _safe_relative_path(relative, "component dependency")
    root = os.path.realpath(repo)
    path = os.path.join(root, *relative.split("/"))
    resolved = os.path.realpath(path)
    if os.path.commonpath((root, resolved)) != root:
        raise ValueError("component dependency escapes the repository")
    if os.path.islink(path) or not os.path.isfile(path):
        raise ValueError("component dependency is absent or symbolic")
    return path


def _local_module_path(repo, module):
    if not isinstance(module, str) or not module:
        raise ValueError("component module is invalid")
    relative = "prototype/" + module.replace(".", "/") + ".py"
    path = os.path.join(repo, *relative.split("/"))
    if os.path.isfile(path):
        return relative
    package = "prototype/" + module.replace(".", "/") + "/__init__.py"
    path = os.path.join(repo, *package.split("/"))
    if os.path.isfile(path):
        return package
    return None


@lru_cache(maxsize=None)
def _exact_import_syntax(relative, raw):
    """Project exact Python bytes to imports and forbidden syntax flags."""
    try:
        tree = ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ValueError("component dependency is not valid Python") from exc
    candidates = set()
    dynamic_import = False
    relative_import = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            dynamic = (
                isinstance(node.func, ast.Name) and
                node.func.id == "__import__")
            dynamic = dynamic or (
                isinstance(node.func, ast.Attribute) and
                isinstance(node.func.value, ast.Name) and
                node.func.value.id == "importlib" and
                node.func.attr == "import_module")
            if dynamic:
                dynamic_import = True
        node_candidates = []
        if isinstance(node, ast.Import):
            node_candidates = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                relative_import = True
            if node.module:
                node_candidates = [node.module]
        candidates.update(node_candidates)
    return tuple(sorted(candidates)), dynamic_import, relative_import


def _local_imports(repo, relative):
    raw = open(_repo_path(repo, relative), "rb").read()
    candidates, dynamic_import, relative_import = _exact_import_syntax(
        relative, raw)
    if dynamic_import:
        raise ValueError(
            "component closure contains an unregistered dynamic import")
    if relative_import:
        raise ValueError(
            "release-candidate component uses a relative import")
    imports = {
        candidate for candidate in candidates
        if _local_module_path(repo, candidate) is not None}
    return tuple(sorted(imports))


def _module_closure(repo, root_module):
    pending = [root_module]
    modules = {}
    while pending:
        module = pending.pop()
        if module in modules:
            continue
        relative = _local_module_path(repo, module)
        if relative is None:
            raise ValueError("registered component root is not repository-local")
        modules[module] = relative
        pending.extend(
            imported for imported in _local_imports(
                repo, relative)
            if imported not in modules)
    return modules


def _component_paths(repo, component_spec):
    modules = _module_closure(repo, component_spec["module"])
    paths = {REQUIREMENTS_PATH}
    paths.update(modules.values())
    for module in modules:
        paths.update(_MODULE_DATA_DEPENDENCIES.get(module, ()))
    for path in paths:
        _repo_path(repo, path)
    return tuple(sorted(paths))


def _dependency_rows(repo, paths):
    return [
        {
            "path": path,
            "sha256": _sha256(open(_repo_path(repo, path), "rb").read()),
        }
        for path in sorted(paths)
    ]


def _dependency_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _load_schema(repo=REPO):
    with open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH),
            encoding="utf-8") as handle:
        return CI.loads_exact_json(handle.read())


def _component_index(document):
    result = {}
    for row in document["implemented_components"]:
        role = row["role"]
        if role in result:
            raise ValueError("validator component role is duplicated")
        result[role] = row
    if list(result) != sorted(result):
        raise ValueError("validator component roles are not ordered")
    return result


def validate_registry(document, *, repo=REPO, require_released=False):
    """Validate exact component selection and every bound dependency byte."""
    jsonschema.Draft202012Validator(_load_schema(repo)).validate(document)
    if (
            document["schema"] != SCHEMA or
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != ACTIVATION or
            document["authority"] != AUTHORITY or
            document["suite"] != SUITE or
            document["product_authority"] is not False):
        raise ValueError("unsupported Atlas validator component registry")
    if require_released:
        raise ValueError(
            "release-candidate components have no released authority")
    if tuple(document["required_roles"]) != _REQUIRED_ROLES:
        raise ValueError("claim-validation-suite role universe changed")
    implemented = _component_index(document)
    if set(implemented) != set(_IMPLEMENTED_COMPONENT_SPECS):
        raise ValueError("implemented validator component set changed")
    open_roles = tuple(document["open_roles"])
    expected_open = tuple(
        role for role in _REQUIRED_ROLES if role not in implemented)
    if open_roles != expected_open:
        raise ValueError("open validator component roles are incomplete")
    if set(implemented) | set(open_roles) != set(_REQUIRED_ROLES):
        raise ValueError("validator component accounting is not exact")
    if tuple(document["release_blockers"]) != _RELEASE_BLOCKERS:
        raise ValueError("validator component release blockers changed")
    expected_schema_binding = {
        "path": SCHEMA_RELATIVE_PATH,
        "sha256": _sha256(open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH), "rb").read()),
    }
    if document["registry_schema"] != expected_schema_binding:
        raise ValueError("validator component registry schema bytes changed")

    expected_blob_paths = set()
    for role, row in implemented.items():
        spec = _IMPLEMENTED_COMPONENT_SPECS[role]
        expected_paths = _component_paths(repo, spec)
        expected = {
            "role": role,
            "component_profile": spec["component_profile"],
            "entrypoint": {
                "module": spec["module"],
                "callable": spec["callable"],
            },
            "semantic_contract": spec["semantic_contract"],
            "dependency_paths": list(expected_paths),
            "dependency_sha256": _dependency_digest(
                _dependency_rows(repo, expected_paths)),
            "implementation_status": "release_candidate_not_released",
        }
        if row != expected:
            raise ValueError(
                "validator component differs from its fixed implementation")
        expected_blob_paths.update(expected_paths)

    expected_blobs = _dependency_rows(repo, expected_blob_paths)
    if document["dependency_blobs"] != expected_blobs:
        raise ValueError("validator component dependency bytes changed")
    requirements = next(
        row for row in expected_blobs
        if row["path"] == REQUIREMENTS_PATH)
    if document["environment"] != {
            "python_contract": PYTHON_CONTRACT,
            "requirements_path": REQUIREMENTS_PATH,
            "requirements_sha256": requirements["sha256"],
            }:
        raise ValueError("validator component environment binding changed")
    CI.canonical_bytes(document)
    return document


def registry_semantic_sha256(document):
    validate_registry(document)
    return _sha256(CI.canonical_bytes(document))


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("validator component registry is not UTF-8") from exc
    validate_registry(
        document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "validator component registry differs from its bound digest")
    return document, raw


def component_binding(role, *, registry=None, repo=REPO):
    """Return one content-derived candidate component identity."""
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256,
            repo=repo)
    else:
        validate_registry(registry, repo=repo)
    rows = [
        row for row in registry["implemented_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError("validator role has no release-candidate component")
    body = {
        "schema": COMPONENT_BODY_SCHEMA,
        "registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": _sha256(CI.canonical_bytes(registry)),
        },
        "component": _copy_exact(rows[0]),
        "released_authority": False,
        "product_authority": False,
    }
    return CI.mint_identity(
        COMPONENT_DOMAIN, COMPONENT_NAMESPACE, body)


def validate_component_binding(identity, role, *, registry=None, repo=REPO):
    """Recompute and byte-compare one candidate component identity."""
    CI.validate_identity(
        identity,
        expected_domain=COMPONENT_DOMAIN,
        expected_namespace=COMPONENT_NAMESPACE)
    expected = component_binding(role, registry=registry, repo=repo)
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError(
            "validator component identity differs from its registered bytes")
    return identity


def resolve_component(
        role, *, registry=None, repo=REPO, require_released=False):
    """Resolve only the fixed registered callable for one implemented role."""
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256,
            repo=repo, require_released=require_released)
    else:
        validate_registry(
            registry, repo=repo, require_released=require_released)
    rows = [
        row for row in registry["implemented_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError("validator role has no release-candidate component")
    row = rows[0]
    closure = _module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        actual_path = os.path.realpath(getattr(loaded, "__file__", ""))
        expected_path = os.path.realpath(_repo_path(repo, relative))
        if actual_path != expected_path:
            raise ValueError(
                "registered validator dependency loaded from another path")
        loaded_modules[module_name] = loaded
    module = loaded_modules[row["entrypoint"]["module"]]
    function = getattr(module, row["entrypoint"]["callable"], None)
    if (
            not callable(function) or
            function.__module__ != row["entrypoint"]["module"] or
            function.__name__ != row["entrypoint"]["callable"]):
        raise ValueError("registered validator entrypoint is unavailable")
    return function


def required_roles():
    return tuple(_REQUIRED_ROLES)


def implemented_roles():
    return tuple(sorted(_IMPLEMENTED_COMPONENT_SPECS))
