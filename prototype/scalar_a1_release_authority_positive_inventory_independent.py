"""Independent replay of the positive scalar/A1 authority inventory.

This reader imports neither authority-acceptance implementation.  It starts
from the persisted semantic seed, both Runtime records, the independent
profile and callback readers, the three adapter sources, and the terminal
occurrence manifest.  It independently reconstructs the exact positive
inventory represented in the v2 authority candidate.

The replay deliberately excludes negative-boundary sufficiency.  Matching
the positive Runtime/profile/callback/adapter/instance sets does not prove
that monkeypatching, package substitution, hostile process behavior, or any
other open denial class is impossible.  It therefore grants no authority and
does not establish the complete authority-acceptance graph.
"""

import ast
import hashlib
import json
import os
import re

import scalar_a1_release_profile_callback_binding_independent as CALLBACK
import scalar_a1_release_profile_registry_snapshot_independent as PROFILE


AUDIT_SCHEMA = "scalar-a1-release-authority-acceptance-audit@v2-candidate"
AUDIT_VERSION = (
    "autotqft-scalar-a1-release-authority-acceptance@candidate-2")
AUDIT_PREFIX = "scalar-a1-release-authority-acceptance-v2-sha256-"
AUDIT_TAG = "autotqft-scalar-a1-release-authority-acceptance@v2"
AUDIT_AUTHORITY = (
    "direct_runtime_adapter_and_observed_instance_inventory_only_"
    "no_scientific_or_release_authority")

RECEIPT_SCHEMA = (
    "scalar-a1-release-authority-positive-independent-replay@v1-candidate")
RECEIPT_VERSION = (
    "autotqft-scalar-a1-release-authority-positive-independent-replay@"
    "candidate-1")
RECEIPT_PREFIX = (
    "scalar-a1-release-authority-positive-independent-replay-sha256-")
RECEIPT_TAG = (
    "autotqft-scalar-a1-release-authority-positive-independent-replay@v1")

SEED_PATH = (
    "prototype/scalar_a1_release_semantic_seed_manifest_v1_candidate.json")
ROUTE_RUNTIME_PATH = (
    "prototype/scalar_a1_release_runtime_contract_v1_candidate.json")
DOWNSTREAM_RUNTIME_PATH = (
    "prototype/solver_verifier_category_v2_release_qualification_direct_"
    "runtime_candidate.json")
PROFILE_PATH = "prototype/scalar_a1_release_profile_registry_v1_candidate.json"
CALLBACK_PATH = (
    "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json")
OBSERVATION_PATH = (
    "prototype/scalar_a1_release_direct_downstream_occurrence_observation_"
    "v1_candidate.json")
ENVELOPE_PATH = (
    "prototype/scalar_a1_release_repository_byte_envelope_v1_candidate.json")
COMPONENT_PATH = (
    "prototype/scalar_a1_release_profile_component_projection_v1_candidate."
    "json")
EFFECTIVE_PATH = (
    "prototype/scalar_a1_release_profile_effective_projection_v1_candidate."
    "json")
IDENTITY_PATH = (
    "prototype/identity_domain_registry_artifact_v19_candidate.json")

SEED_SCHEMA = "scalar-a1-release-semantic-seed-manifest@v1-candidate"
SEED_VERSION = "autotqft-scalar-a1-release-semantic-seed@candidate-1"
SEED_PREFIX = "scalar-a1-release-semantic-seed-sha256-"
SEED_TAG = "autotqft-scalar-a1-release-semantic-seed@v1"
ROUTE_RUNTIME_SCHEMA = "scalar-a1-release-runtime-contract@v1-candidate"
ROUTE_RUNTIME_VERSION = "autotqft-scalar-a1-release-runtime@candidate-1"
ROUTE_RUNTIME_PREFIX = "scalar-a1-release-runtime-sha256-"
DOWNSTREAM_RUNTIME_SCHEMA = (
    "atlas-category-release-qualification-runtime@v1-candidate")
DOWNSTREAM_RUNTIME_PREFIX = (
    "atlas-category-release-qualification-runtime-sha256-")
DOWNSTREAM_RUNTIME_TAG = (
    "autotqft-atlas-category-release-qualification-runtime@v1")
MANIFEST_SCHEMA = "closed-artifact-closure-manifest@v1-candidate"
MANIFEST_PREFIX = "closed-artifact-closure-manifest-sha256-"
MANIFEST_TAG = "autotqft-closed-artifact-closure-manifest@v1"
PROFILE_REGISTRY_TAG = "autotqft-closed-artifact-profile-registry@v1"
PROFILE_REGISTRY_PREFIX = "closed-artifact-profile-registry-sha256-"
REFERENCE_SCHEMA = "scientific-artifact-reference@v1"

ROUTE_SCHEMA = "scientific-category-release-route-manifest@v1-candidate"
ASSURANCE_SCHEMA = "scientific-category-release-assurance@v1-candidate"
MEMBERSHIP_SCHEMA = "scientific-category-release-membership@v2-candidate"
PAIR_SCHEMA = "scientific-category-release-pair-disposition@v2-candidate"
SCOPE_SCHEMA = "scientific-category-release-selected-scope@v2-candidate"
PARTITION_SCHEMA = "scientific-category-release-scope-partition@v2-candidate"
PAIR_QUALIFICATION_SCHEMA = (
    "scientific-category-release-pair-assurance-qualification@v1-candidate")
PARTITION_QUALIFICATION_SCHEMA = (
    "scientific-category-release-partition-assurance-qualification@"
    "v1-candidate")
ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-membership-proposal-origin-support@"
    "v1-candidate")
PARTITION_ORIGIN_SUPPORT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "release_authority", "admission_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)
_HEX = re.compile(r"^[0-9a-f]{64}$")

_ACCEPTANCE_SCHEMA_STAGE = {
    ROUTE_SCHEMA: "route-membership-and-assurance",
    ASSURANCE_SCHEMA: "route-membership-and-assurance",
    MEMBERSHIP_SCHEMA: "route-membership-and-assurance",
    PAIR_SCHEMA: "pair-and-partition-assurance-qualification",
    SCOPE_SCHEMA: "pair-and-partition-assurance-qualification",
    PARTITION_SCHEMA: "pair-and-partition-assurance-qualification",
    PAIR_QUALIFICATION_SCHEMA:
        "pair-and-partition-assurance-qualification",
    PARTITION_QUALIFICATION_SCHEMA:
        "pair-and-partition-assurance-qualification",
    ORIGIN_SUPPORT_SCHEMA: "selected-proposal-origin-support",
    PARTITION_ORIGIN_SUPPORT_SCHEMA: "selected-proposal-origin-support",
}

_STAGE_SPECS = {
    "route-membership-and-assurance": {
        "module": "solver_verifier_category_v2_release_scalar_a1_direct_adapter",
        "callable": "adapt_membership_chain",
        "runtime_import_alias": "RELEASE_RUNTIME",
        "runtime_module": "scalar_a1_release_runtime_contract",
        "runtime_guard": "_root_assignments",
        "runtime_guard_call": "RELEASE_RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "CANDIDATE_ADAPTER._require_registry",
            "RELEASE.build_assurance_candidate",
            "RELEASE.build_membership_candidate",
            "RELEASE.build_route_manifest",
            "_root_assignments",
        ),
        "session_factory": None,
        "profile_compiler_call": None,
        "runtime_surface": "direct-route-runtime",
    },
    "pair-and-partition-assurance-qualification": {
        "module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "adapter"),
        "callable": "qualify_partition_candidate",
        "runtime_import_alias": "RUNTIME",
        "runtime_module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "runtime"),
        "runtime_guard": "_runtime_roots",
        "runtime_guard_call": "RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "PROFILES.compile_direct_qualification_profile_registry_"
            "candidate",
            "QUAL.build_pair_qualification_candidate",
            "QUAL.build_partition_qualification_candidate",
            "RUNTIME.artifact_assignments",
            "RUNTIME.load_registry",
            "_require_session",
        ),
        "session_factory": "open_qualification_session",
        "profile_compiler_call": (
            "PROFILES.compile_direct_qualification_profile_registry_"
            "candidate"),
        "runtime_surface": "direct-downstream-runtime",
    },
    "selected-proposal-origin-support": {
        "module": (
            "solver_verifier_category_v2_release_origin_support_direct_"
            "adapter"),
        "callable": "assemble_partition_origin_support_candidate",
        "runtime_import_alias": "RUNTIME",
        "runtime_module": (
            "solver_verifier_category_v2_release_qualification_direct_"
            "runtime"),
        "runtime_guard": "_runtime_roots",
        "runtime_guard_call": "RUNTIME.root_role_assignments",
        "stage_required_calls": (
            "PROFILES.compile_direct_origin_support_profile_registry_"
            "candidate",
            "RUNTIME.load_registry",
            "SUPPORT.build_partition_origin_support_candidate",
            "_require_session",
        ),
        "session_factory": "open_origin_support_session",
        "profile_compiler_call": (
            "PROFILES.compile_direct_origin_support_profile_registry_"
            "candidate"),
        "runtime_surface": "direct-downstream-runtime",
    },
}

_FORBIDDEN_ADAPTER_IMPORTS = {
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "solver_verifier_category_v2_matrix_pair_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_qualification_profile_registry",
}


class ScalarA1AuthorityPositiveIndependentRejected(ValueError):
    """The independent positive-authority replay failed closed."""


def _reject(message):
    raise ScalarA1AuthorityPositiveIndependentRejected(message)


def _canonical(value):
    return PROFILE._canonical(value).encode("utf-8")


def _copy(value):
    return json.loads(_canonical(value).decode("utf-8"))


def _loads(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    canonical = raw[:-1] if raw.endswith(b"\n") else raw
    if canonical.endswith(b"\n"):
        _reject(label + " has multiple transport newlines")
    try:
        document = json.loads(
            canonical.decode("utf-8"),
            object_pairs_hook=PROFILE._no_duplicate_object,
            parse_float=lambda _value: (_ for _ in ()).throw(
                ScalarA1AuthorityPositiveIndependentRejected(
                    label + " contains a floating-point value")))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScalarA1AuthorityPositiveIndependentRejected(
            label + " is not strict UTF-8 JSON") from exc
    if _canonical(document) != canonical:
        _reject(label + " is not canonically spelled")
    return document, canonical


def _repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or "//" in relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        _reject("repository path is not portable: " + repr(relative))
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        _reject("repository path is absent, symbolic, or escaping: " + relative)
    return path


def _file(repo, relative, label):
    raw = open(_repo_file(repo, relative), "rb").read()
    document, canonical = _loads(raw, label)
    return document, raw, canonical


def _reference(artifact_id, artifact_schema, raw, media_type="application/json"):
    return {
        "schema": REFERENCE_SCHEMA,
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "byte_count": len(raw),
        "media_type": media_type,
    }


def _source_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _source_reference(relative, raw):
    schema, media_type = _source_profile(relative)
    digest = hashlib.sha256(raw).hexdigest()
    return _reference(
        "scalar-a1-release-repository-source/" + relative +
        "@sha256-" + digest,
        schema, raw, media_type)


def _validate_reference(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {
                "schema", "artifact_id", "artifact_schema", "sha256",
                "byte_count", "media_type"} or
            reference.get("schema") != REFERENCE_SCHEMA or
            not isinstance(reference.get("artifact_id"), str) or
            not reference["artifact_id"] or
            not isinstance(reference.get("artifact_schema"), str) or
            not reference["artifact_schema"] or
            not isinstance(reference.get("sha256"), str) or
            not _HEX.fullmatch(reference["sha256"]) or
            isinstance(reference.get("byte_count"), bool) or
            not isinstance(reference.get("byte_count"), int) or
            reference["byte_count"] < 0 or
            not isinstance(reference.get("media_type"), str) or
            "/" not in reference["media_type"]):
        _reject(label + " is not an exact artifact reference")
    return reference


def _match_reference(reference, raw, label):
    _validate_reference(reference, label)
    if (
            reference["sha256"] != hashlib.sha256(raw).hexdigest() or
            reference["byte_count"] != len(raw)):
        _reject(label + " differs from its named exact bytes")
    return reference


def _no_authority(body, label):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        _reject(label + " crossed a no-authority boundary")


def _all_named_authorities_false(body, label):
    fields = [key for key in body if key.endswith("_authority")]
    if not fields or any(body[field] is not False for field in fields):
        _reject(label + " crossed a named no-authority boundary")


def _semantic_seed(repo):
    document, raw, canonical = _file(repo, SEED_PATH, "semantic seed")
    if (
            set(document) != {
                "schema", "manifest_version", "manifest_id", "body"} or
            document["schema"] != SEED_SCHEMA or
            document["manifest_version"] != SEED_VERSION or
            document["manifest_id"] != SEED_PREFIX + hashlib.sha256(
                _canonical([SEED_TAG, document["body"]])).hexdigest()):
        _reject("semantic seed envelope or content identity changed")
    body = document["body"]
    _no_authority(body, "semantic seed")
    if (
            body.get("activation") != "release-candidate" or
            body.get("authority") !=
                "reviewed_semantic_seed_only_no_scientific_or_release_"
                "authority" or
            body.get("accepted_profile_root") !=
                PARTITION_ORIGIN_SUPPORT_SCHEMA or
            body.get("direct_runtime_contract_schema") !=
                ROUTE_RUNTIME_SCHEMA or
            body.get("selected_component") != {
                "role": "atlas_profile_registry_validator",
                "scope": (
                    "closed_artifact_scalar_a1_release_origin_support_"
                    "projection"),
            } or
            body.get("accepted_adapter_chain") != [
                {"stage": stage, "module": spec["module"],
                 "callable": spec["callable"]}
                for stage, spec in _STAGE_SPECS.items()] or
            body.get("route_manifest_root_roles") != [
                "component_registry_root", "identity_registry_root",
                "runtime_contract_root"] or
            set(body.get("direct_runtime_root_roles", ())) != {
                "callback_binding_root", "component_registry_root",
                "component_root", "effective_component_root",
                "identity_registry_root", "profile_registry_root",
                "repository_byte_envelope_root", "runtime_contract_root",
                "runtime_contract_semantic_root",
                "semantic_seed_manifest_root"}):
        _reject("semantic seed changed the reviewed positive surface")
    return document, raw, canonical


def _document_input(repo, relative, id_field, label):
    document, raw, canonical = _file(repo, relative, label)
    if (
            not isinstance(document, dict) or
            not isinstance(document.get("schema"), str) or
            not isinstance(document.get(id_field), str)):
        _reject(label + " lacks a content-addressed document envelope")
    return document, raw, canonical, _reference(
        document[id_field], document["schema"], raw)


def _route_runtime(repo, seed, seed_raw, profile_document, profile_raw,
                   callback_document, callback_raw):
    document, file_raw, canonical = _file(
        repo, ROUTE_RUNTIME_PATH, "route Runtime")
    if (
            set(document) != {"schema", "runtime_version", "runtime_id", "body"} or
            document["schema"] != ROUTE_RUNTIME_SCHEMA or
            document["runtime_version"] != ROUTE_RUNTIME_VERSION or
            document["runtime_id"] != ROUTE_RUNTIME_PREFIX + hashlib.sha256(
                _canonical(document["body"])).hexdigest()):
        _reject("route Runtime envelope or content identity changed")
    body = document["body"]
    _no_authority(body, "route Runtime")
    if (
            body.get("authority") !=
                "direct_scalar_a1_bootstrap_candidate_no_scientific_or_"
                "release_authority" or
            body.get("authority_acceptance_graph_complete") is not False or
            body.get("execution_influence_closure_complete") is not False or
            body.get("exact_source_byte_closure_complete") is not False or
            body.get("artifact_typed_occurrence_closure_complete") is not
                False):
        _reject("route Runtime changed its candidate boundary")

    identity_raw = open(_repo_file(repo, IDENTITY_PATH), "rb").read()
    envelope, envelope_raw, _envelope_canonical, envelope_ref = _document_input(
        repo, ENVELOPE_PATH, "envelope_id", "repository envelope")
    component, component_raw, _component_canonical, component_ref = (
        _document_input(repo, COMPONENT_PATH, "component_id", "component"))
    effective, effective_raw, _effective_canonical, effective_ref = (
        _document_input(repo, EFFECTIVE_PATH, "effective_id", "effective"))
    expected = {
        "component_registry_root": _source_reference(
            EFFECTIVE_PATH, effective_raw),
        "identity_registry_root": _source_reference(
            IDENTITY_PATH, identity_raw),
        "semantic_seed_manifest_root": _reference(
            seed["manifest_id"], seed["schema"], seed_raw),
        "profile_registry_root": _reference(
            profile_document["registry_id"], profile_document["schema"],
            profile_raw),
        "callback_binding_root": _reference(
            callback_document["binding_id"], callback_document["schema"],
            callback_raw),
        "repository_byte_envelope_root": envelope_ref,
        "component_root": component_ref,
        "effective_component_root": effective_ref,
        "runtime_contract_semantic_root": _reference(
            document["runtime_id"], document["schema"], canonical),
        "runtime_contract_root": _source_reference(
            ROUTE_RUNTIME_PATH, canonical),
    }
    body_fields = {
        "component_registry_root": "route_component_registry_root",
        "identity_registry_root": "identity_registry_root",
        "semantic_seed_manifest_root": "semantic_seed_manifest_root",
        "profile_registry_root": "profile_registry_root",
        "callback_binding_root": "callback_binding_root",
        "repository_byte_envelope_root": "repository_byte_envelope_root",
        "component_root": "component_root",
        "effective_component_root": "effective_component_root",
    }
    for role, field in body_fields.items():
        if body.get(field) != expected[role]:
            _reject("route Runtime root differs from exact input: " + role)
    if set(expected) != set(seed["body"]["direct_runtime_root_roles"]):
        _reject("route Runtime role universe differs from semantic seed")
    return {
        "document": document,
        "file_raw": file_raw,
        "canonical": canonical,
        "reference": expected["runtime_contract_semantic_root"],
        "roots": expected,
        "envelope": envelope,
        "component": component,
        "effective": effective,
    }


def _downstream_runtime(repo, profile_document, profile_raw):
    document, file_raw, canonical = _file(
        repo, DOWNSTREAM_RUNTIME_PATH, "downstream Runtime")
    if (
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "runtime_id",
                "body"} or
            document["schema"] != DOWNSTREAM_RUNTIME_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["runtime_id"] != DOWNSTREAM_RUNTIME_PREFIX +
                hashlib.sha256(_canonical([
                    DOWNSTREAM_RUNTIME_TAG, document["body"]])).hexdigest()):
        _reject("downstream Runtime envelope or content identity changed")
    body = document["body"]
    _all_named_authorities_false(body, "downstream Runtime")
    if (
            body.get("authority") !=
                "direct_scalar_a1_typed_join_runtime_candidate_no_"
                "scientific_or_release_authority" or
            body.get("released_roots_established") is not False or
            body.get("fresh_release_assurance_established") is not False):
        _reject("downstream Runtime changed its candidate boundary")

    profile_canonical = _canonical(profile_document)
    components = body.get("components")
    if not isinstance(components, list) or not components:
        _reject("downstream Runtime component inventory is empty")
    names = []
    by_name = {}
    for row in components:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            _reject("downstream Runtime component row changed shape")
        relative = row["logical_name"]
        if relative == (
                "generated/category-v2-release-qualification-profile-"
                "registry.json"):
            raw = profile_canonical
        else:
            raw = open(_repo_file(repo, relative), "rb").read()
        expected = _source_reference(relative, raw)
        if row["artifact"] != expected:
            _reject("downstream Runtime component bytes changed: " + relative)
        names.append(relative)
        by_name[relative] = row["artifact"]
    if names != sorted(names) or len(names) != len(set(names)):
        _reject("downstream Runtime component names are not canonical")

    profile_reference = _reference(
        profile_document["registry_id"], profile_document["schema"],
        profile_canonical)
    if body.get("profile_registry") != profile_reference:
        _reject("downstream Runtime profile binding changed")
    fixed = {
        "base_category_release_runtime": ROUTE_RUNTIME_PATH,
        "effective_component_registry": EFFECTIVE_PATH,
        "qualification_identity_registry": IDENTITY_PATH,
    }
    for field, relative in fixed.items():
        if body.get(field) != by_name.get(relative):
            _reject("downstream Runtime fixed component changed: " + field)

    runtime_reference = _reference(
        document["runtime_id"], document["schema"], canonical)
    occurrences = [
        ("base_runtime_source", "base-runtime-source",
         body["base_category_release_runtime"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
        ("qualification_identity_registry", "identity-registry",
         body["qualification_identity_registry"]),
    ]
    occurrences.extend(
        ("runtime_source_artifact", "source-%08d" % index, row["artifact"])
        for index, row in enumerate(components))
    occurrence_rows = [{
        "dependent_artifact": _copy(runtime_reference),
        "role": role,
        "occurrence": occurrence,
        "dependency_artifact": _copy(reference),
    } for role, occurrence, reference in occurrences]
    occurrence_rows.sort(key=lambda row: (
        row["role"], row["occurrence"],
        row["dependency_artifact"]["artifact_id"]))
    roots = {
        "component_registry_root": by_name[EFFECTIVE_PATH],
        "identity_registry_root": by_name[IDENTITY_PATH],
        "runtime_contract_root": runtime_reference,
    }
    return {
        "document": document,
        "file_raw": file_raw,
        "canonical": canonical,
        "reference": runtime_reference,
        "roots": roots,
        "occurrences": occurrence_rows,
        "profile_reference": profile_reference,
    }


def _profile_projection(profile_document, profile_raw):
    replay = PROFILE.replay(profile_raw)
    edges = [{
        "dependent_artifact_schema": dependent,
        "role": role,
        "dependency_artifact_schema": dependency,
    } for dependent, role, dependency in replay["typed_dependency_edges"]]
    graph = {
        "root_artifact_schemas": [replay["root_artifact_schema"]],
        "reachable_artifact_schemas": replay[
            "reachable_artifact_schemas"],
        "typed_dependency_edges": edges,
        "reachable_profile_count": replay["profile_count"],
        "all_registered_profiles_reachable": True,
        "validator_callback_binding_established": False,
        "instance_occurrence_closure_established": False,
        "release_authority": False,
    }
    rows = {
        row["artifact_schema"]: row
        for row in profile_document["body"]["profiles"]}
    return replay, graph, rows


def _qualification_profile_reference(profile_document):
    body = _copy(profile_document["body"])
    body["profiles"] = [
        row for row in body["profiles"]
        if row["artifact_schema"] not in {
            ORIGIN_SUPPORT_SCHEMA, PARTITION_ORIGIN_SUPPORT_SCHEMA}]
    document = {
        "schema": PROFILE.PROFILE_REGISTRY_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "registry_id": PROFILE_REGISTRY_PREFIX + hashlib.sha256(
            _canonical([
                PROFILE_REGISTRY_TAG, PROFILE.PROFILE_REGISTRY_SCHEMA,
                body])).hexdigest(),
        "body": body,
    }
    raw = _canonical(document)
    if len(body["profiles"]) != 83:
        _reject("qualification profile projection is not the exact 83 slice")
    return _reference(document["registry_id"], document["schema"], raw)


def _callback_rows(repo, callback_document, callback_raw, profile_raw,
                   profile_schemas):
    replay = CALLBACK.replay(callback_raw, profile_raw, repo=repo)
    rows = [{
        key: callback[key] for key in (
            "artifact_schema", "callback_role", "module", "qualname",
            "callable_kind", "source_logical_path", "source_sha256",
            "first_line")
    } for callback in callback_document["body"]["callbacks"]]
    rows.sort(key=lambda row: (
        row["artifact_schema"], row["callback_role"], row["module"],
        row["qualname"], row["first_line"]))
    slots = {(row["artifact_schema"], row["callback_role"]) for row in rows}
    expected = {
        (schema, role) for schema in profile_schemas
        for role in ("dependency_extractor", "validator")}
    if slots != expected or len(rows) != len(slots):
        _reject("independent callback slots do not cover every profile twice")
    return replay, rows


def _dotted_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _dotted_name(node.value)
        return (parent + "." if parent else "") + node.attr
    return ""


def _function_calls(function):
    return {
        _dotted_name(node.func) for node in ast.walk(function)
        if isinstance(node, ast.Call) and _dotted_name(node.func)}


def _adapter_rows(repo, seed):
    rows = []
    selected = seed["body"]["accepted_adapter_chain"]
    for selected_row, (stage, spec) in zip(selected, _STAGE_SPECS.items()):
        if selected_row != {
                "stage": stage, "module": spec["module"],
                "callable": spec["callable"]}:
            _reject("adapter chain differs from reviewed stage policy")
        relative = "prototype/" + spec["module"].replace(".", "/") + ".py"
        raw = open(_repo_file(repo, relative), "rb").read()
        try:
            tree = ast.parse(raw, filename=relative)
        except SyntaxError as exc:
            raise ScalarA1AuthorityPositiveIndependentRejected(
                "selected adapter is not valid Python: " + relative) from exc
        imports = {}
        imported_modules = set()
        functions = {}
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports[alias.asname or alias.name] = alias.name
                    imported_modules.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_modules.add(node.module)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions[node.name] = node
        if (
                imports.get(spec["runtime_import_alias"]) !=
                    spec["runtime_module"] or
                set(imports) & {"Runtime", "runtime"} or
                _FORBIDDEN_ADAPTER_IMPORTS & imported_modules):
            _reject("adapter imports changed reviewed Runtime boundary")
        try:
            stage_calls = _function_calls(functions[spec["callable"]])
            guard_calls = _function_calls(functions[spec["runtime_guard"]])
        except KeyError as exc:
            raise ScalarA1AuthorityPositiveIndependentRejected(
                "adapter callable or Runtime guard is absent") from exc
        if (
                not set(spec["stage_required_calls"]).issubset(stage_calls) or
                spec["runtime_guard_call"] not in guard_calls or
                (spec["session_factory"] is not None and
                 spec["session_factory"] not in functions)):
            _reject("adapter acceptance call boundary changed")
        rows.append({
            **_copy(selected_row),
            "source": {
                "logical_path": relative,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "byte_count": len(raw),
            },
            "fixed_runtime_module": spec["runtime_module"],
            "fixed_runtime_import_alias": spec["runtime_import_alias"],
            "runtime_root_guard": spec["runtime_guard"],
            "runtime_root_guard_call": spec["runtime_guard_call"],
            "required_stage_calls": list(spec["stage_required_calls"]),
            "session_factory": spec["session_factory"],
            "fixed_profile_compiler_call": spec["profile_compiler_call"],
            "runtime_surface": spec["runtime_surface"],
            "forbidden_imports_present": [],
            "static_source_and_acceptance_call_binding_complete": True,
        })
    return rows


def _profile_rules(profile_rows):
    result = {}
    for schema, row in profile_rows.items():
        result[schema] = {
            rule["role"]: set(rule["target_artifact_schemas"])
            for rule in row["dependency_rules"]}
    return result


def _validate_manifest_graph(body, references, profile_rows):
    edges = body["dependency_occurrences"]
    if edges != sorted(edges, key=lambda row: (
            row["dependent_artifact_id"], row["occurrence"], row["role"],
            row["dependency_artifact_id"])):
        _reject("terminal occurrence edges are not canonical")
    occurrence_keys = []
    rules = _profile_rules(profile_rows)
    outgoing = {artifact_id: [] for artifact_id in references}
    registry_id = body["profile_registry"]["artifact_id"]
    for edge in edges:
        if (
                not isinstance(edge, dict) or
                set(edge) != {
                    "dependent_artifact_id", "occurrence", "role",
                    "dependency_artifact_id"}):
            _reject("terminal occurrence edge changed shape")
        dependent = edge["dependent_artifact_id"]
        dependency = edge["dependency_artifact_id"]
        if dependent not in references or dependency not in references:
            _reject("terminal occurrence edge has an unindexed endpoint")
        if registry_id in {dependent, dependency}:
            _reject("profile registry appears as a record occurrence")
        occurrence_keys.append((dependent, edge["occurrence"]))
        dependent_schema = references[dependent]["artifact_schema"]
        dependency_schema = references[dependency]["artifact_schema"]
        if dependency_schema not in rules.get(
                dependent_schema, {}).get(edge["role"], set()):
            _reject("terminal occurrence edge violates profile typing")
        outgoing[dependent].append(dependency)
    if len(occurrence_keys) != len(set(occurrence_keys)):
        _reject("terminal manifest repeats an occurrence key")

    colors = {}
    for start in set(references) - {registry_id}:
        if colors.get(start) == 2:
            continue
        colors[start] = 1
        stack = [(start, iter(outgoing[start]))]
        while stack:
            node, children = stack[-1]
            try:
                child = next(children)
            except StopIteration:
                colors[node] = 2
                stack.pop()
                continue
            color = colors.get(child, 0)
            if color == 1:
                _reject("terminal occurrence graph contains a cycle")
            if color == 0:
                colors[child] = 1
                stack.append((child, iter(outgoing[child])))
    reachable = set()
    pending = list(body["roots"])
    while pending:
        artifact_id = pending.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        pending.extend(outgoing[artifact_id])
    if reachable != set(references) - {registry_id}:
        _reject("terminal artifact index is not the exact root closure")


def _terminal_inventory(repo, seed, profile_document, profile_rows,
                        downstream):
    document, raw, canonical = _file(
        repo, OBSERVATION_PATH, "terminal observation")
    if (
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "manifest_id",
                "body"} or
            document["schema"] != MANIFEST_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            document["manifest_id"] != MANIFEST_PREFIX + hashlib.sha256(
                _canonical([
                    MANIFEST_TAG, MANIFEST_SCHEMA,
                    document["body"]])).hexdigest()):
        _reject("terminal observation envelope or identity changed")
    body = document["body"]
    required_body = {
        "activation", "authority", "profile_registry", "roots",
        "artifact_index", "dependency_occurrences", "artifact_count",
        "dependency_occurrence_count", "reference_schema",
        "collision_policy", "unresolved_behavior", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (
            set(body) != required_body or
            body["activation"] != "proposal-only" or
            body["authority"] !=
                "exact_byte_closure_no_verdict_no_identity_no_admission_no_"
                "writer" or
            any(body[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority",
                "product_authority"))):
        _reject("terminal observation crossed its no-authority boundary")
    references_list = body["artifact_index"]
    for reference in references_list:
        _validate_reference(reference, "terminal indexed artifact")
    if references_list != sorted(
            references_list, key=lambda row: row["artifact_id"]):
        _reject("terminal artifact index is not canonical")
    references = {row["artifact_id"]: row for row in references_list}
    if len(references) != len(references_list):
        _reject("terminal artifact index repeats an identity")
    profile_canonical = _canonical(profile_document)
    profile_reference = _reference(
        profile_document["registry_id"], profile_document["schema"],
        profile_canonical)
    if (
            body["profile_registry"] != profile_reference or
            references.get(profile_reference["artifact_id"]) !=
                profile_reference or
            body["artifact_count"] != len(references_list) or
            body["dependency_occurrence_count"] !=
                len(body["dependency_occurrences"]) or
            body["roots"] != sorted(body["roots"]) or
            len(body["roots"]) != 1):
        _reject("terminal observation accounting or profile root changed")
    terminal = references.get(body["roots"][0])
    if terminal is None or terminal["artifact_schema"] != (
            seed["body"]["accepted_profile_root"]):
        _reject("terminal observation changed the accepted sole root")
    _validate_manifest_graph(body, references, profile_rows)

    runtime_reference = downstream["reference"]
    runtime_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == DOWNSTREAM_RUNTIME_SCHEMA}
    if (
            runtime_ids != {runtime_reference["artifact_id"]} or
            references.get(runtime_reference["artifact_id"]) !=
                runtime_reference):
        _reject("terminal observation contains another downstream Runtime")
    actual_runtime = {
        (edge["role"], edge["occurrence"], edge["dependency_artifact_id"])
        for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == runtime_reference["artifact_id"]}
    expected_runtime = {
        (row["role"], row["occurrence"],
         row["dependency_artifact"]["artifact_id"])
        for row in downstream["occurrences"]}
    if actual_runtime != expected_runtime:
        _reject("terminal downstream Runtime occurrences changed")

    route_ids = {
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] == ROUTE_SCHEMA}
    profile_ids = {
        edge["dependency_artifact_id"]
        for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] in route_ids and
        edge["role"] == "source_profile_registry"}
    if len(route_ids) != 4 or len(profile_ids) != 1:
        _reject("terminal route-profile surface changed")
    route_profile = _copy(references[next(iter(profile_ids))])

    grouped = {artifact_id: [] for artifact_id in route_ids}
    for edge in body["dependency_occurrences"]:
        if (
                edge["dependent_artifact_id"] in route_ids and
                edge["role"] == "route_role_artifact"):
            parts = edge["occurrence"].split("-", 2)
            if len(parts) != 3:
                _reject("route-role occurrence is malformed")
            grouped[edge["dependent_artifact_id"]].append(parts[2])
    expected_roles = {
        row["category_level"]: tuple(
            role["role"] for role in row["roles"])
        for row in seed["body"]["release_role_requirements"]}
    observed_roles = [
        tuple(rows) for _artifact_id, rows in sorted(grouped.items())]
    if (
            observed_roles.count(expected_roles["F"]) != 2 or
            observed_roles.count(expected_roles["R"]) != 2 or
            len(observed_roles) != 4):
        _reject("route-role inventories differ from semantic seed")

    acceptance_edges = []
    for edge in body["dependency_occurrences"]:
        dependent = references[edge["dependent_artifact_id"]]
        stage = _ACCEPTANCE_SCHEMA_STAGE.get(dependent["artifact_schema"])
        if stage is None:
            continue
        if (
                dependent["artifact_schema"] == ROUTE_SCHEMA and
                edge["role"] != "route_role_artifact"):
            continue
        acceptance_edges.append({
            "stage": stage,
            "dependent_artifact": _copy(dependent),
            "role": edge["role"],
            "occurrence": edge["occurrence"],
            "dependency_artifact": _copy(
                references[edge["dependency_artifact_id"]]),
        })
    acceptance_edges.sort(key=lambda row: (
        row["stage"], row["dependent_artifact"]["artifact_id"], row["role"],
        row["occurrence"], row["dependency_artifact"]["artifact_id"]))
    if not acceptance_edges:
        _reject("terminal positive acceptance inventory is empty")
    stage_counts = {
        stage: sum(row["stage"] == stage for row in acceptance_edges)
        for stage in _STAGE_SPECS}
    terminal_inventory = {
        "manifest": _reference(
            document["manifest_id"], document["schema"], canonical),
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "transport_byte_count": len(raw),
        "terminal_root": _copy(terminal),
        "artifact_count": body["artifact_count"],
        "typed_occurrence_count": body["dependency_occurrence_count"],
        "selected_acceptance_edges": acceptance_edges,
        "selected_acceptance_edge_count": len(acceptance_edges),
        "selected_acceptance_dependent_artifact_count": len({
            row["dependent_artifact"]["artifact_id"]
            for row in acceptance_edges}),
        "selected_acceptance_dependency_artifact_count": len({
            row["dependency_artifact"]["artifact_id"]
            for row in acceptance_edges}),
        "selected_acceptance_edge_count_by_stage": stage_counts,
        "route_input_profile_registry": route_profile,
        "route_manifest_count": len(observed_roles),
        "f_role_inventory_occurrence_count": observed_roles.count(
            expected_roles["F"]),
        "r_role_inventory_occurrence_count": observed_roles.count(
            expected_roles["R"]),
        "route_role_artifact_occurrence_count": sum(
            map(len, observed_roles)),
        "route_labels_rederived_from_persisted_artifact_bytes": False,
        "integrated_direct_downstream_differential_complete": True,
        "persisted_artifact_payload_bytes_complete": False,
    }
    return document, raw, terminal_inventory


def _root_rows(roots):
    return [{"role": role, "artifact": _copy(reference)}
            for role, reference in sorted(roots.items())]


def _selection_rule():
    return {
        "selected_consumer_schemas": [{
            "artifact_schema": schema,
            "stage": stage,
            "accepted_roles": (
                ["route_role_artifact"] if schema == ROUTE_SCHEMA else ["*"]),
        } for schema, stage in sorted(_ACCEPTANCE_SCHEMA_STAGE.items())],
        "route_manifest_source_closure_occurrences_excluded": True,
        "exclusion_reason": (
            "source-closure and transport occurrences remain in the complete "
            "terminal manifest and belong to the distinct artifact/source "
            "closures; only declared route roles are authority-acceptance "
            "edges"),
    }


def replay(raw, *, repo):
    """Replay and exactly compare every named positive inventory section."""
    document, _canonical_audit = _loads(raw, "authority candidate")
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "audit_version", "audit_id", "body"} or
            document["schema"] != AUDIT_SCHEMA or
            document["audit_version"] != AUDIT_VERSION or
            document["audit_id"] != AUDIT_PREFIX + hashlib.sha256(
                _canonical([AUDIT_TAG, document["body"]])).hexdigest()):
        _reject("authority candidate envelope or content identity changed")
    body = document["body"]
    _no_authority(body, "authority candidate")
    if (
            body.get("activation") !=
                "direct-runtime-and-instance-evidence-candidate" or
            body.get("authority") != AUDIT_AUTHORITY or
            body.get("accepted_architecture") !=
                "adr-0043-exact-authority-projection-four-closure" or
            any(body.get(field) is not False for field in (
                "profile_type_edges_are_instance_edges",
                "terminal_occurrence_manifest_is_authority_graph",
                "source_presence_proves_runtime_acceptance",
                "negative_authority_boundary_replay_complete",
                "authority_acceptance_graph_established",
                "independent_authority_graph_reconstruction_complete")) or
            any(body.get(field) is not True for field in (
                "semantic_seed_exactly_bound",
                "route_runtime_root_surface_exactly_bound",
                "downstream_runtime_root_surface_exactly_bound",
                "profile_descriptor_and_callback_inventory_complete",
                "static_adapter_acceptance_edges_exactly_bound",
                "observed_terminal_acceptance_edge_inventory_complete"))):
        _reject("authority candidate changed its explicit proof boundary")

    seed, seed_raw, _seed_canonical = _semantic_seed(repo)
    profile_document, profile_raw, _profile_canonical = _file(
        repo, PROFILE_PATH, "profile registry")
    callback_document, callback_raw, _callback_canonical = _file(
        repo, CALLBACK_PATH, "callback binding")
    profile_replay, profile_graph, profile_rows = _profile_projection(
        profile_document, profile_raw)
    callback_replay, callback_rows = _callback_rows(
        repo, callback_document, callback_raw, profile_raw,
        profile_graph["reachable_artifact_schemas"])
    route = _route_runtime(
        repo, seed, seed_raw, profile_document, profile_raw,
        callback_document, callback_raw)
    downstream = _downstream_runtime(repo, profile_document, profile_raw)
    adapters = _adapter_rows(repo, seed)
    observation, _observation_raw, terminal = _terminal_inventory(
        repo, seed, profile_document, profile_rows, downstream)

    qualification_reference = _qualification_profile_reference(
        profile_document)
    origin_reference = _reference(
        profile_document["registry_id"], profile_document["schema"],
        _canonical(profile_document))
    shared = []
    for route_role, route_reference in sorted(route["roots"].items()):
        for downstream_role, downstream_reference in sorted(
                downstream["roots"].items()):
            if route_reference == downstream_reference:
                shared.append({
                    "route_runtime_role": route_role,
                    "downstream_runtime_role": downstream_role,
                    "artifact": _copy(route_reference),
                })

    expected_sections = {
        "semantic_seed": {
            "artifact": _copy(route["roots"]["semantic_seed_manifest_root"]),
            "manifest_id": seed["manifest_id"],
            "accepted_proposition": seed["body"]["accepted_proposition"],
            "accepted_routes": _copy(seed["body"]["accepted_routes"]),
            "accepted_identity_profiles": _copy(
                seed["body"]["accepted_identity_profiles"]),
            "complete_n_eligibility": _copy(
                seed["body"]["complete_n_eligibility"]),
        },
        "route_runtime_acceptance": {
            "runtime": _copy(route["reference"]),
            "capability_root_occurrences": _root_rows(route["roots"]),
            "capability_root_occurrence_count": len(route["roots"]),
            "projected_route_root_roles": list(
                seed["body"]["route_manifest_root_roles"]),
            "projected_route_roots": [{
                "role": role,
                "artifact": _copy(route["roots"][role]),
            } for role in seed["body"]["route_manifest_root_roles"]],
        },
        "downstream_runtime_acceptance": {
            "runtime": _copy(downstream["reference"]),
            "capability_root_occurrences": _root_rows(downstream["roots"]),
            "capability_root_occurrence_count": len(downstream["roots"]),
            "runtime_component_occurrences": downstream["occurrences"],
            "runtime_component_occurrence_count": len(
                downstream["occurrences"]),
            "qualification_profile_registry": qualification_reference,
            "qualification_profile_count": 83,
            "origin_support_profile_registry": origin_reference,
            "origin_support_profile_count": profile_replay["profile_count"],
        },
        "shared_runtime_roots": shared,
        "selected_component": _copy(seed["body"]["selected_component"]),
        "type_acceptance_profile_graph": profile_graph,
        "profile_callback_bindings": callback_rows,
        "adapter_acceptance_stages": adapters,
        "terminal_instance_observation": terminal,
        "acceptance_instance_edge_selection_rule": _selection_rule(),
    }
    for key, expected in expected_sections.items():
        if body.get(key) != expected:
            _reject("positive authority inventory differs: " + key)
    expected_counts = {
        "shared_runtime_root_count": len(shared),
        "type_acceptance_profile_count": profile_replay["profile_count"],
        "type_acceptance_edge_count": len(
            profile_graph["typed_dependency_edges"]),
        "profile_callback_binding_count": len(callback_rows),
        "adapter_acceptance_stage_count": len(adapters),
    }
    for key, expected in expected_counts.items():
        if body.get(key) != expected:
            _reject("positive authority count differs: " + key)

    return {
        "audit_id": document["audit_id"],
        "semantic_seed_id": seed["manifest_id"],
        "route_runtime_id": route["document"]["runtime_id"],
        "route_runtime_root_count": len(route["roots"]),
        "downstream_runtime_id": downstream["document"]["runtime_id"],
        "downstream_runtime_root_count": len(downstream["roots"]),
        "downstream_runtime_component_occurrence_count": len(
            downstream["occurrences"]),
        "shared_runtime_root_count": len(shared),
        "profile_registry_id": profile_replay["registry_id"],
        "profile_count": profile_replay["profile_count"],
        "profile_type_edge_count": len(profile_graph["typed_dependency_edges"]),
        "callback_binding_id": callback_replay["binding_id"],
        "callback_count": len(callback_rows),
        "adapter_stage_count": len(adapters),
        "terminal_manifest_id": observation["manifest_id"],
        "terminal_artifact_count": terminal["artifact_count"],
        "terminal_typed_occurrence_count": terminal["typed_occurrence_count"],
        "selected_acceptance_edge_count": terminal[
            "selected_acceptance_edge_count"],
        "selected_acceptance_dependent_artifact_count": terminal[
            "selected_acceptance_dependent_artifact_count"],
        "selected_acceptance_dependency_artifact_count": terminal[
            "selected_acceptance_dependency_artifact_count"],
        "selected_acceptance_edge_count_by_stage": terminal[
            "selected_acceptance_edge_count_by_stage"],
        "route_manifest_count": terminal["route_manifest_count"],
        "route_role_artifact_occurrence_count": terminal[
            "route_role_artifact_occurrence_count"],
        "positive_authority_inventory_set_equality_established": True,
        "negative_boundary_inventory_independently_reconstructed": False,
        "negative_boundary_replay_complete": False,
        "complete_authority_acceptance_graph": False,
        "release_authority": False,
    }


def build_receipt(raw, *, repo):
    result = replay(raw, repo=repo)
    body = {
        "activation": "independent-positive-authority-inventory-replay-candidate",
        "authority": (
            "independent_positive_inventory_only_no_negative_boundary_or_"
            "release_authority"),
        "candidate_audit_id": result["audit_id"],
        "candidate_exact_file_sha256": hashlib.sha256(raw).hexdigest(),
        "candidate_exact_file_byte_count": len(raw),
        **{key: result[key] for key in (
            "semantic_seed_id", "route_runtime_id",
            "route_runtime_root_count", "downstream_runtime_id",
            "downstream_runtime_root_count",
            "downstream_runtime_component_occurrence_count",
            "shared_runtime_root_count", "profile_registry_id",
            "profile_count", "profile_type_edge_count", "callback_binding_id",
            "callback_count", "adapter_stage_count", "terminal_manifest_id",
            "terminal_artifact_count", "terminal_typed_occurrence_count",
            "selected_acceptance_edge_count",
            "selected_acceptance_dependent_artifact_count",
            "selected_acceptance_dependency_artifact_count",
            "selected_acceptance_edge_count_by_stage", "route_manifest_count",
            "route_role_artifact_occurrence_count")},
        "input_candidate_exact_bytes_checked": True,
        "independent_implementation": True,
        "semantic_seed_independently_reconstructed": True,
        "runtime_root_and_component_inventories_independently_reconstructed":
            True,
        "profile_callback_and_adapter_inventories_independently_reconstructed":
            True,
        "terminal_structure_typing_and_selected_edges_independently_"
        "reconstructed": True,
        "positive_authority_inventory_set_equality_established": True,
        "terminal_artifact_payload_bytes_complete": False,
        "negative_boundary_inventory_independently_reconstructed": False,
        "negative_boundary_replay_complete": False,
        "complete_authority_acceptance_graph": False,
        "execution_influence_graph_complete": False,
        "exact_source_byte_closure_complete": False,
        "artifact_typed_occurrence_closure_complete": False,
        "portable_package_complete": False,
        "out_of_package_trust_selected": False,
        "fresh_release_replay_complete": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": RECEIPT_SCHEMA,
        "receipt_version": RECEIPT_VERSION,
        "receipt_id": RECEIPT_PREFIX + hashlib.sha256(
            _canonical([RECEIPT_TAG, body])).hexdigest(),
        "body": body,
    }
