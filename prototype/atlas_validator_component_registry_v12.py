"""ADR 0037 based-ring canonicalization component overlay.

The compatible-unitarity overlay remains immutable. This scoped successor
binds package location/parsing, composite E3 replay, separated proposition
validation, subject resolution, and the exact context-to-F/R relation. It
does not close the global roles, validate an assurance bundle or claim record,
admit a claim, invoke a writer, migrate data, or grant product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry_v11 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v12-candidate"
COMPONENT_BODY_SCHEMA = (
    "atlas-based-ring-canonical-component-body@v1")
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-12-"
    "based-ring-canonical-evidence")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "adc55e11b714fe4ce6a9d8e5a654657804d0a3f149cf196d2d4064fe8f3bbd4e")
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-based-ring-canonical-candidate-v12")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v12_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v12_candidate.schema.json")

_SUPPLEMENTAL_SPECS = MappingProxyType({
    "additional_artifact_relation_validator": MappingProxyType({
        "component_profile": (
            "exact-based-ring-context-to-f-or-fr-validator@candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "validate_additional_artifact_relation",
        "semantic_contract": (
            "matching-canonical-proposition-and-e3-context-to-complete-"
            "pullback-aut-action-required-by-f-or-fr-quotient@v1"),
        "call_signature": (
            "context-and-bound-canonical-evidence-to-validated-f-or-fr-"
            "relation@v1"),
        "supported_scopes": (
            "based_ring_equivalence_context_for_f_or_fr",),
    }),
    "artifact_locator": MappingProxyType({
        "component_profile": (
            "closed-based-ring-canonical-package-locator@candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "locate_package",
        "semantic_contract": (
            "safe-logical-member-no-follow-streamed-size-digest-and-"
            "replacement-validation-without-root-in-identity@v1"),
        "call_signature": (
            "package-manifest-and-operational-root-to-location-receipt@v1"),
        "supported_scopes": (
            "based_ring_canonical_evidence_package",),
    }),
    "artifact_parser": MappingProxyType({
        "component_profile": (
            "exact-based-ring-canonical-certificate-parser@candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "parse_package",
        "semantic_contract": (
            "canonical-certificate-shape-and-complete-statement-member-"
            "binding-without-proof-replay@v1"),
        "call_signature": (
            "located-package-and-root-to-structural-certificate-receipt@v1"),
        "supported_scopes": (
            "based_ring_canonical_evidence_package",),
    }),
    "evidence_replayer": MappingProxyType({
        "component_profile": (
            "based-ring-canonical-composite-e3-replayer@candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "replay_e3_evidence",
        "semantic_contract": (
            "complete-python-independent-julia-and-source-pinned-reference-"
            "replay-with-normalized-result-agreement@v1"),
        "call_signature": (
            "parsed-closed-package-component-and-runtime-to-e3-result@v1"),
        "supported_scopes": (
            "based_ring_canonicalization_e3",),
    }),
    "proposition_validator": MappingProxyType({
        "component_profile": (
            "separated-n-validity-and-canonical-identity-validator@"
            "candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "validate_proposition",
        "semantic_contract": (
            "n-validity-without-subject-or-canonical-premise-and-e3-bound-"
            "unchanged-canonical-payload-validation@v1"),
        "call_signature": (
            "scoped-proposition-and-exact-support-to-replayed-proposition@v1"),
        "supported_scopes": (
            "based_ring_canonical_identity",
            "n_based_ring_validity_v2",
        ),
    }),
    "subject_and_parent_validator": MappingProxyType({
        "component_profile": (
            "exact-based-ring-subject-join-validator@candidate-1"),
        "module": "based_ring_canonical_release_candidate",
        "callable": "validate_subject_and_parent",
        "semantic_contract": (
            "positive-matching-n-validity-plus-canonical-proposition-to-"
            "unchanged-based-ring-subject-without-context-consumption@v1"),
        "call_signature": (
            "subject-resolution-receipt-and-scope-to-validated-subject@v1"),
        "supported_scopes": (
            "based_ring_subject_from_validity_and_canonical",),
    }),
})

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "based_ring_canonical_evidence_package": (
        "prototype/schemas/"
        "based_ring_canonical_evidence_package_v1_candidate.schema.json",
    ),
    "based_ring_canonical_release_candidate": (
        "prototype/schemas/"
        "based_ring_canonicalization_certificate_v2_proposal.schema.json",
        "prototype/toolchains/sat_evidence_toolchain_v1.json",
        "prototype/jl/based_ring_canonical_lrat_replay.jl",
        "prototype/jl/src/CanonicalIdentity.jl",
        "prototype/jl/src/BasedRingCanonicalSAT.jl",
        "prototype/jl/src/BasedRingCanonicalLRAT.jl",
        "prototype/jl/src/BasedRingCanonicalIntegration.jl",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
    ),
    "identity_domain_registry_artifact_v8": (
        "prototype/identity_domain_registry_artifact_v8_candidate.json",
        "prototype/schemas/"
        "identity_domain_registry_artifact_v8_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "assurance_bundle_validator",
    "claim_admission_validator",
    "claim_record_validator",
    "component_bound_rank31_final_replay",
    "fresh_process_component_execution",
    "guarded_writer_integration",
    "human_immutable_rule_release_review",
    "item_accounted_legacy_n_artifact_disposition",
    "released_runtime_environment_attestation",
    "source_firewall_and_genesis_regression",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _root():
    return BASE._root()


def _repo_path(repo, relative):
    return BASE._repo_path(repo, relative)


def _load_schema(repo=REPO):
    with open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH),
            encoding="utf-8") as handle:
        return json.load(handle)


def _base_registry(repo=REPO):
    raw = open(_repo_path(repo, os.path.relpath(
        BASE.DEFAULT_REGISTRY, BASE.REPO)), "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "compatible-unitarity component base is not UTF-8") from exc
    if (
            _sha256(CI.canonical_bytes(document)) != BASE_SEMANTIC_SHA256 or
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError(
            "compatible-unitarity component base differs from binding")
    return document


def _base_binding(repo=REPO):
    document = _base_registry(repo)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _component_paths(repo, spec):
    paths = set(BASE._component_paths(repo, spec))
    modules = _root()._module_closure(repo, spec["module"])
    for module in modules:
        paths.update(_EXTRA_DATA_DEPENDENCIES.get(module, ()))
    for path in paths:
        _repo_path(repo, path)
    return tuple(sorted(paths))


def _dependency_rows(repo, paths):
    return [
        {"path": path, "sha256": _sha256(open(
            _repo_path(repo, path), "rb").read())}
        for path in sorted(paths)
    ]


def _dependency_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _component_row(repo, role, spec):
    paths = _component_paths(repo, spec)
    return {
        "role": role,
        "component_profile": spec["component_profile"],
        "entrypoint": {
            "module": spec["module"],
            "callable": spec["callable"],
        },
        "semantic_contract": spec["semantic_contract"],
        "call_signature": spec["call_signature"],
        "supported_scopes": list(spec["supported_scopes"]),
        "unsupported_scope_semantics": "fail_closed",
        "dependency_paths": list(paths),
        "dependency_sha256": _dependency_digest(
            _dependency_rows(repo, paths)),
        "implementation_status": (
            "based_ring_canonical_component_candidate_not_released"),
    }


def expected_document(*, repo=REPO):
    root = _root()
    required_roles = root.required_roles()
    base_roles = set(root.implemented_roles())
    supplemental_roles = set(_SUPPLEMENTAL_SPECS)
    open_roles = tuple(role for role in required_roles if role not in base_roles)
    if not supplemental_roles < set(open_roles):
        raise ValueError(
            "based-ring canonical components do not refine open base roles")
    components = [
        _component_row(repo, role, spec)
        for role, spec in sorted(_SUPPLEMENTAL_SPECS.items())
    ]
    paths = {
        path for row in components for path in row["dependency_paths"]}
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
            "based-ring-canonical-package-e3-n-canonical-context-and-"
            "subject-join-candidates-no-global-role-closed"),
        "base_registry": _base_binding(repo),
        "required_roles": list(required_roles),
        "partially_implemented_roles": sorted(supplemental_roles),
        "supplemental_components": components,
        "open_roles": list(open_roles),
        "dependency_blobs": _dependency_rows(repo, paths),
        "registry_schema": schema_binding,
        "release_blockers": list(_RELEASE_BLOCKERS),
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "based-ring canonical component overlay has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "based-ring canonical component overlay differs from fixed "
            "implementations")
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
            "based-ring canonical component registry is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "based-ring canonical component registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(registry, role, scope):
    rows = [
        row for row in registry["supplemental_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError(
            "role has no based-ring canonical supplemental component")
    row = rows[0]
    if scope not in row["supported_scopes"]:
        raise ValueError(
            "based-ring canonical component does not support requested scope")
    return row


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError(
            "based-ring canonical component overlay has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    closure = _root()._module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "based-ring canonical dependency loaded from another path")
        loaded_modules[module_name] = loaded
    module = loaded_modules[row["entrypoint"]["module"]]
    function = getattr(module, row["entrypoint"]["callable"], None)
    if (
            not callable(function) or
            function.__module__ != row["entrypoint"]["module"] or
            function.__name__ != row["entrypoint"]["callable"]):
        raise ValueError(
            "registered based-ring canonical entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None, repo=REPO):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    return CI.mint_identity(COMPONENT_DOMAIN, COMPONENT_NAMESPACE, {
        "schema": COMPONENT_BODY_SCHEMA,
        "registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": REGISTRY_SEMANTIC_SHA256,
        },
        "role": role,
        "scope": scope,
        "component": _copy_exact(row),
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
            "based-ring canonical component binding does not replay exactly")
    return identity
