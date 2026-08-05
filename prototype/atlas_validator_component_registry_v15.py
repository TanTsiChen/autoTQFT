"""Receipt-backed scalar F/R C7 component overlay.

The v14 CR-1 profile compiler and every predecessor component remain
immutable.  This overlay adds one subject-and-parent component with separate
receipt-backed F and R scopes.  Its callback consumes a validated CR-1
presentation-evidence record and admitted based-ring context, computes only
C7, and grants no independent-assurance, admission, writer, release, or
product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v13 as CONTEXT_BASE
import atlas_validator_component_registry_v14 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v15-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-15-receipt-backed-c7")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "8ee4800013bfe88625b6fb7a283e7314cd292d4833818825ba9cc81b0b0739e2")
COMPONENT_BODY_SCHEMA = "atlas-receipt-backed-c7-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-receipt-backed-c7-candidate-v15")
COMPONENT_NAMESPACE = "VC"

ROLE = "subject_and_parent_validator"
F_SCOPE = "fusion_category_scalar_from_cr1_receipt_with_based_ring_context"
R_SCOPE = (
    "braided_fusion_category_scalar_from_cr1_receipt_with_based_ring_context")
SCOPES = (F_SCOPE, R_SCOPE)

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v15_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v15_candidate.schema.json")

_COMPONENT_SPEC = MappingProxyType({
    "component_profile": (
        "exact-receipt-backed-context-bound-scalar-f-or-joint-fr-"
        "subject-validator@candidate-1"),
    "module": "atlas_fr_receipt_backed_subject",
    "callable": "resolve_subject_from_receipt",
    "semantic_contract": (
        "positive-cr1-receipt-adapter-plus-admitted-based-ring-context-to-"
        "one-exact-scalar-aut-n-gauge-orbit-without-c4-c5-replay-or-global-"
        "exhaustion@v1"),
    "call_signature": (
        "freshly-closure-replayed-adapter-record-scope-component-and-"
        "admitted-context-closure-to-receipt-backed-result-identity@v1"),
    "supported_scopes": SCOPES,
})

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "atlas_fr_receipt_backed_subject": (
        "prototype/jl/atlas_fr_receipt_backed_subject_driver.jl",
        "prototype/schemas/"
        "scientific_verification_receipt_adapter_record_v1_candidate."
        "schema.json",
        "prototype/schemas/"
        "identity_domain_registry_artifact_v15_candidate.schema.json",
        "prototype/identity_domain_registry_artifact_v15_candidate.json",
    ),
    "identity_domain_registry_artifact_v14": (
        "prototype/schemas/"
        "identity_domain_registry_artifact_v14_candidate.schema.json",
        "prototype/identity_domain_registry_artifact_v14_candidate.json",
    ),
    "identity_domain_registry_artifact_v15": (
        "prototype/schemas/"
        "identity_domain_registry_artifact_v15_candidate.schema.json",
        "prototype/identity_domain_registry_artifact_v15_candidate.json",
    ),
    "solver_verifier_cr1_successor_adapter": (
        "prototype/schemas/"
        "scientific_verification_receipt_adapter_record_v1_candidate."
        "schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "human_immutable_rule_release_review",
    "independent_receipt_backed_c6_mathematical_executor",
    "released_receipt_backed_claim_assurance_and_admission",
    "runtime_environment_attestation_for_receipt_backed_c7",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(repo, relative):
    return ROOT._repo_path(repo, relative)


def _load_schema(repo=REPO):
    with open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH),
            encoding="utf-8") as handle:
        return json.load(handle)


def _base_registry(repo=REPO):
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256, repo=repo)
    return document


def _base_binding(repo=REPO):
    document = _base_registry(repo)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _context_dependency_paths(repo):
    document, _raw = CONTEXT_BASE.load_registry(
        expected_semantic_sha256=CONTEXT_BASE.REGISTRY_SEMANTIC_SHA256,
        repo=repo)
    rows = [
        row for row in document["supplemental_components"]
        if row["role"] == ROLE and
        set(row["supported_scopes"]) == {
            "fusion_category_scalar_with_based_ring_context",
            "braided_fusion_category_scalar_with_based_ring_context",
        }]
    if len(rows) != 1:
        raise ValueError(
            "receipt-backed C7 predecessor context component changed")
    return tuple(rows[0]["dependency_paths"])


def _component_paths(repo, spec):
    modules = ROOT._module_closure(repo, spec["module"])
    paths = {
        ROOT.REQUIREMENTS_PATH,
        *modules.values(),
        *_context_dependency_paths(repo),
    }
    for module in modules:
        paths.update(BASE._EXTRA_DATA_DEPENDENCIES.get(module, ()))
        paths.update(_EXTRA_DATA_DEPENDENCIES.get(module, ()))
    for relative in paths:
        _repo_path(repo, relative)
    return tuple(sorted(paths))


def _dependency_rows(repo, paths):
    return [
        {
            "path": relative,
            "sha256": _sha256(open(
                _repo_path(repo, relative), "rb").read()),
        }
        for relative in sorted(paths)
    ]


def _dependency_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _component_row(repo=REPO):
    paths = _component_paths(repo, _COMPONENT_SPEC)
    return {
        "role": ROLE,
        "component_profile": _COMPONENT_SPEC["component_profile"],
        "entrypoint": {
            "module": _COMPONENT_SPEC["module"],
            "callable": _COMPONENT_SPEC["callable"],
        },
        "semantic_contract": _COMPONENT_SPEC["semantic_contract"],
        "call_signature": _COMPONENT_SPEC["call_signature"],
        "supported_scopes": list(_COMPONENT_SPEC["supported_scopes"]),
        "unsupported_scope_semantics": "fail_closed",
        "dependency_paths": list(paths),
        "dependency_sha256": _dependency_digest(
            _dependency_rows(repo, paths)),
        "implementation_status": (
            "receipt_backed_scalar_fr_c7_candidate_not_released"),
    }


def expected_document(*, repo=REPO):
    base = _base_registry(repo)
    component = _component_row(repo)
    paths = set(component["dependency_paths"])
    schema_binding = {
        "path": SCHEMA_RELATIVE_PATH,
        "sha256": _sha256(open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH), "rb").read()),
    }
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "suite": SUITE,
        "product_authority": False,
        "scope_completion": (
            "receipt-backed-single-scalar-f-and-joint-fr-c7-only-no-matrix-"
            "no-independent-assurance-no-global-exhaustion"),
        "base_registry": {
            "schema": base["schema"],
            "registry_version": base["registry_version"],
            "semantic_sha256": BASE_SEMANTIC_SHA256,
        },
        "required_roles": list(ROOT.required_roles()),
        "partially_implemented_roles": [ROLE],
        "supplemental_components": [component],
        "open_roles": list(base["open_roles"]),
        "dependency_blobs": _dependency_rows(repo, paths),
        "registry_schema": schema_binding,
        "release_blockers": list(_RELEASE_BLOCKERS),
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("receipt-backed C7 component has no authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "receipt-backed C7 component differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "receipt-backed C7 component registry is not UTF-8") from exc
    validate_registry(
        document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "receipt-backed C7 component registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError("receipt-backed C7 component has no authority")
    if role != ROLE or scope not in SCOPES:
        raise ValueError(
            "receipt-backed C7 component does not support this scope")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = registry["supplemental_components"][0]
    closure = ROOT._module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "receipt-backed C7 component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = row["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError(
            "registered receipt-backed C7 entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None, repo=REPO):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    if role != ROLE or scope not in SCOPES:
        raise ValueError("receipt-backed C7 component scope is unsupported")
    return CI.mint_identity(COMPONENT_DOMAIN, COMPONENT_NAMESPACE, {
        "schema": COMPONENT_BODY_SCHEMA,
        "source_registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": REGISTRY_SEMANTIC_SHA256,
        },
        "role": role,
        "scope": scope,
        "component": _copy_exact(registry["supplemental_components"][0]),
        "released_authority": False,
        "product_authority": False,
    })


def validate_component_binding(
        identity, role, *, scope, registry=None, repo=REPO):
    CI.validate_identity(
        identity, expected_domain=COMPONENT_DOMAIN,
        expected_namespace=COMPONENT_NAMESPACE)
    expected = component_binding(
        role, scope=scope, registry=registry, repo=repo)
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError(
            "receipt-backed C7 component binding does not replay exactly")
    return identity
