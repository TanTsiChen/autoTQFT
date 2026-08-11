"""Mechanical authority-acceptance gap graph for ADR 0043.

The graph starts from the reviewed scalar/A1 semantic seed and the validated
direct Runtime capability.  It records the exact Runtime roots, selected
component, complete type-level profile graph, callback definitions, route
roles, and named adapter stages.  Profile dependency target unions are kept
as type-acceptance edges only: they are not instance occurrences and do not
grant scientific authority.

The selected adapter source surface is now present, but source presence alone
does not close its Runtime acceptance edges, negative authority boundaries,
execution/source graphs, instance occurrences, or independent reconstruction.
This candidate grants no authority and is not a replacement for any of those
closures.
"""

import ast
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_runtime_contract as RUNTIME
import scalar_a1_release_semantic_seed_manifest as SEED


SCHEMA = "scalar-a1-release-authority-acceptance-audit@v1-candidate"
AUDIT_VERSION = (
    "autotqft-scalar-a1-release-authority-acceptance@candidate-1")
AUDIT_PREFIX = "scalar-a1-release-authority-acceptance-sha256-"
AUDIT_TAG = "autotqft-scalar-a1-release-authority-acceptance@v1"
AUTHORITY = (
    "authority_acceptance_gap_graph_only_no_scientific_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_AUDIT = os.path.join(
    _HERE,
    "scalar_a1_release_authority_acceptance_audit_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_authority_acceptance_audit_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = SEED._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseAuthorityAcceptanceRejected(ValueError):
    """The scalar/A1 authority-acceptance audit failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _audit_id(body):
    return AUDIT_PREFIX + _sha256(CI.canonical_bytes([AUDIT_TAG, body]))


def _repo_file(repo, relative, *, required=True):
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath((root, path)) != root:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority graph source escapes the repository")
    present = os.path.isfile(path) and not os.path.islink(path)
    if required and not present:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority graph source is absent or symbolic")
    return path if present else None


def _exact_root_document(roots, role):
    try:
        reference, raw = roots[role]
        if reference != RUNTIME.CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]):
            raise ScalarA1ReleaseAuthorityAcceptanceRejected(
                "authority graph Runtime root bytes changed")
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except CI.IdentityCollisionError:
        raise
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority graph Runtime root is not exact JSON") from exc
    return document, raw


def _adapter_rows(seed, *, repo=REPO):
    rows = []
    for selected in seed["body"]["accepted_adapter_chain"]:
        relative = "prototype/" + selected["module"].replace(".", "/") + ".py"
        path = _repo_file(repo, relative, required=False)
        function_present = False
        source = None
        if path is not None:
            raw = open(path, "rb").read()
            try:
                tree = ast.parse(raw, filename=relative)
            except SyntaxError as exc:
                raise ScalarA1ReleaseAuthorityAcceptanceRejected(
                    "selected adapter source is not valid Python") from exc
            matches = [
                node for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name == selected["callable"]]
            function_present = len(matches) == 1
            source = {
                "logical_path": relative,
                "sha256": _sha256(raw),
                "byte_count": len(raw),
            }
        rows.append({
            **_copy_exact(selected),
            "source_present": path is not None,
            "selected_top_level_callable_present_exactly_once":
                function_present,
            "source": source,
        })
    return rows


def _callback_rows(callback_binding, profile_schemas):
    rows = [{
        key: callback[key] for key in (
            "artifact_schema", "callback_role", "module", "qualname",
            "callable_kind", "source_logical_path", "source_sha256",
            "first_line")
    } for callback in callback_binding["body"]["callbacks"]]
    rows.sort(key=lambda row: (
        row["artifact_schema"], row["callback_role"], row["module"],
        row["qualname"], row["first_line"]))
    slots = {(row["artifact_schema"], row["callback_role"]) for row in rows}
    expected = {
        (schema, role)
        for schema in profile_schemas
        for role in ("dependency_extractor", "validator")}
    if slots != expected or len(rows) != len(slots):
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority graph callback slots are incomplete or repeated")
    return rows


def expected_document(*, repo=REPO):
    capability = RUNTIME.open_runtime()
    runtime_document = RUNTIME._capability_document(capability)
    roots = RUNTIME.root_role_assignments(capability)
    seed, seed_raw = _exact_root_document(roots, "semantic_seed_manifest_root")
    snapshot, snapshot_raw = _exact_root_document(
        roots, "profile_registry_root")
    callbacks, callback_raw = _exact_root_document(
        roots, "callback_binding_root")
    SEED.validate_document(seed, repo=repo)
    SNAPSHOT.validate_registry(snapshot)
    if (
            roots["semantic_seed_manifest_root"][1] != seed_raw or
            roots["profile_registry_root"][1] != snapshot_raw or
            roots["callback_binding_root"][1] != callback_raw or
            set(roots) != set(seed["body"]["direct_runtime_root_roles"])):
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority graph Runtime roots differ from the semantic seed")

    profile_graph = SNAPSHOT.authority_acceptance_profile_graph(snapshot)
    profile_schemas = profile_graph["reachable_artifact_schemas"]
    callback_rows = _callback_rows(callbacks, profile_schemas)
    adapter_rows = _adapter_rows(seed, repo=repo)
    missing_adapters = [
        row["stage"] for row in adapter_rows
        if not (
            row["source_present"] and
            row["selected_top_level_callable_present_exactly_once"])]
    runtime_roots = [{
        "role": role,
        "artifact": _copy_exact(roots[role][0]),
    } for role in sorted(roots)]
    body = {
        "activation": "preimplementation-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "semantic_seed": {
            "manifest_id": seed["manifest_id"],
            "artifact": _copy_exact(
                roots["semantic_seed_manifest_root"][0]),
            "accepted_proposition": seed["body"]["accepted_proposition"],
            "accepted_routes": _copy_exact(seed["body"]["accepted_routes"]),
            "accepted_identity_profiles": _copy_exact(
                seed["body"]["accepted_identity_profiles"]),
            "complete_n_eligibility": _copy_exact(
                seed["body"]["complete_n_eligibility"]),
        },
        "runtime_acceptance_roots": runtime_roots,
        "runtime_root_count": len(runtime_roots),
        "selected_component": _copy_exact(
            seed["body"]["selected_component"]),
        "selected_profile_root": seed["body"]["accepted_profile_root"],
        "type_acceptance_profile_graph": profile_graph,
        "type_acceptance_profile_count": len(profile_schemas),
        "type_acceptance_edge_count": len(
            profile_graph["typed_dependency_edges"]),
        "profile_callback_bindings": callback_rows,
        "profile_callback_binding_count": len(callback_rows),
        "adapter_acceptance_stages": adapter_rows,
        "missing_or_incomplete_adapter_stages": missing_adapters,
        "route_manifest_root_roles": _copy_exact(
            seed["body"]["route_manifest_root_roles"]),
        "release_role_requirements": _copy_exact(
            seed["body"]["release_role_requirements"]),
        "deferred_authority_sinks": [{
            "claim_class": claim_class,
            "accepted_by_selected_surface": False,
        } for claim_class in seed["body"]["deferred_claim_classes"]],
        "profile_target_union_is_instance_occurrence_closure": False,
        "profile_dependency_is_scientific_authority": False,
        "semantic_seed_exactly_bound": True,
        "runtime_root_surface_exactly_bound": True,
        "profile_descriptor_graph_complete": True,
        "profile_callback_definition_slots_complete": True,
        "selected_adapter_surface_complete": not missing_adapters,
        "negative_authority_boundary_replay_complete": False,
        "instance_acceptance_edge_closure_complete": False,
        "authority_acceptance_graph_established": False,
        "independent_authority_graph_reconstruction_complete": False,
        "activation_blockers": [
            "bind_direct_qualification_runtime_and_adapter_acceptance_edges",
            "derive_exact_instance_acceptance_edges_from_both_real_routes",
            "replay_all_unselected_authority_boundary_denials",
            "independently_reconstruct_authority_graph_and_prove_set_equality",
            "bind_portable_package_trust_and_fresh_release_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "audit_version": AUDIT_VERSION,
        "audit_id": _audit_id(body),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit differs from exact current inputs")
    return document


def load_audit(
        path=DEFAULT_AUDIT, *, expected_audit_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_audit_id is not None and
            document["audit_id"] != expected_audit_id):
        raise ScalarA1ReleaseAuthorityAcceptanceRejected(
            "authority audit differs from its binding")
    return document, raw
