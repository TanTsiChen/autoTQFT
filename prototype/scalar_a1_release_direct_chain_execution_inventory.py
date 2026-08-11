"""Compact exact inventory of the selected scalar/A1 direct execution chain.

The earlier ADR-0043 dependency and callback audits deliberately start from
the direct 85-profile compiler.  That is a useful verifier-component audit,
but it is not the complete selected execution entrypoint set: the accepted
semantic seed names three direct adapters.  This successor derives the static,
registered-dynamic, positive-call, import-initialization, external-call, and
repository-file safety inventories from all three adapter entrypoints.

Large mechanically reconstructible row sets are committed as sorted canonical
JSON sets instead of being copied into another multi-megabyte record.  The
commitments are evidence about exact current bytes; unresolved dispatch,
external runtime bytes, non-Python dependencies, independent reconstruction,
and all four ADR-0043 closures remain explicitly false.
"""

import hashlib
import json
import os
import sys

import jsonschema

import canonical_identity as CI
import scalar_a1_release_callback_reachability_audit as CALLS
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_profile_callback_binding_independent as CALLBACKS_I
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_python_import_context_audit as IMPORTS
import scalar_a1_release_semantic_seed_manifest as SEED


SCHEMA = "scalar-a1-release-direct-chain-execution-inventory@v1-candidate"
INVENTORY_VERSION = (
    "autotqft-scalar-a1-release-direct-chain-execution@candidate-1")
INVENTORY_PREFIX = "scalar-a1-release-direct-chain-execution-sha256-"
INVENTORY_TAG = "autotqft-scalar-a1-release-direct-chain-execution@v1"
AUTHORITY = (
    "selected_direct_chain_mechanical_inventory_only_"
    "no_execution_closure_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_INVENTORY = os.path.join(
    _HERE,
    "scalar_a1_release_direct_chain_execution_inventory_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_direct_chain_execution_inventory_v1_candidate."
    "schema.json")

_PROFILE_REGISTRY = os.path.join(
    _HERE, "scalar_a1_release_profile_registry_v1_candidate.json")
_CALLBACK_BINDING = os.path.join(
    _HERE, "scalar_a1_release_profile_callback_binding_v1_candidate.json")
_AUTHORITY_AUDIT = os.path.join(
    _HERE, "scalar_a1_release_authority_acceptance_audit_v2_candidate.json")
_REPOSITORY_ENVELOPE = os.path.join(
    _HERE, "scalar_a1_release_repository_byte_envelope_v1_candidate.json")

_AUTHORITY_AUDIT_ID = (
    "scalar-a1-release-authority-acceptance-v2-sha256-"
    "a1d752b9ec97c244447f6d3357364d2e09ef934974640f678f6dd9f937de373b")
_AUTHORITY_AUDIT_TAG = "autotqft-scalar-a1-release-authority-acceptance@v2"
_AUTHORITY_AUDIT_PREFIX = "scalar-a1-release-authority-acceptance-v2-sha256-"
_REPOSITORY_ENVELOPE_ID = (
    "scalar-a1-release-repository-byte-envelope-sha256-"
    "3d489025ca73f5da83acee44a48047698594cf382e2ce5543defb53e9c9fbc42")
_REPOSITORY_ENVELOPE_PREFIX = (
    "scalar-a1-release-repository-byte-envelope-sha256-")
_FALSE_AUTHORITY_FIELDS = SEED._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseDirectChainExecutionInventoryRejected(ValueError):
    """The selected direct-chain inventory failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _inventory_id(body):
    return INVENTORY_PREFIX + _sha256(CI.canonical_bytes([
        INVENTORY_TAG, body]))


def _repo_file(repo, relative):
    try:
        return BOUNDARY._repo_file(repo, relative)
    except (OSError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected execution inventory names an invalid repository file") \
            from exc


def _load_exact(path, label):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            label + " is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _row_set_commitment(rows):
    encoded = [CI.canonical_bytes(row) for row in rows]
    if len(encoded) != len(set(encoded)):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "an exact inventory row set contains a duplicate")
    ordered = [
        CI.loads_exact_json(raw.decode("utf-8"))
        for raw in sorted(encoded)]
    canonical = CI.canonical_bytes(ordered)
    return {
        "encoding": "canonical-json-sorted-unique-row-set@v1",
        "row_count": len(ordered),
        "sha256": _sha256(canonical),
        "canonical_byte_count": len(canonical),
    }


def _object_commitment(value):
    canonical = CI.canonical_bytes(value)
    return {
        "encoding": "canonical-json-object@v1",
        "sha256": _sha256(canonical),
        "canonical_byte_count": len(canonical),
    }


def _source_row(repo, relative, selection_kinds):
    raw = open(_repo_file(repo, relative), "rb").read()
    return {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "selection_kinds": sorted(selection_kinds),
    }


def _load_frozen_authority_audit(seed, *, repo):
    document, raw = _load_exact(
        _AUTHORITY_AUDIT, "frozen authority-acceptance audit")
    body = document.get("body")
    if (
            not isinstance(body, dict) or
            document.get("audit_id") != _AUTHORITY_AUDIT_ID or
            document.get("audit_id") != _AUTHORITY_AUDIT_PREFIX + _sha256(
                CI.canonical_bytes([_AUTHORITY_AUDIT_TAG, body])) or
            body.get("semantic_seed", {}).get("manifest_id") !=
                seed["manifest_id"] or
            body.get("authority_acceptance_graph_established") is not False or
            body.get("independent_authority_graph_reconstruction_complete")
                is not False or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "frozen authority-acceptance dependency changed identity or scope")
    selected = seed["body"]["accepted_adapter_chain"]
    stages = body.get("adapter_acceptance_stages")
    if not isinstance(stages, list) or [
            {key: row[key] for key in ("stage", "module", "callable")}
            for row in stages] != selected:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "authority audit and semantic seed select different adapters")
    for row in stages:
        source = row["source"]
        raw_source = open(_repo_file(repo, source["logical_path"]), "rb").read()
        if (
                len(raw_source) != source["byte_count"] or
                _sha256(raw_source) != source["sha256"]):
            raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
                "selected adapter source differs from its authority binding")
    return document, raw


def _load_frozen_repository_envelope(*, repo):
    document, raw = _load_exact(
        _REPOSITORY_ENVELOPE, "frozen repository-byte envelope")
    body = document.get("body")
    if (
            not isinstance(body, dict) or
            document.get("envelope_id") != _REPOSITORY_ENVELOPE_ID or
            document.get("envelope_id") !=
                _REPOSITORY_ENVELOPE_PREFIX + _sha256(
                    CI.canonical_bytes(body)) or
            body.get("exact_source_byte_closure_complete") is not False or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "frozen repository-byte envelope changed identity or scope")
    rows = body.get("files")
    if not isinstance(rows, list) or len(rows) != body.get("file_count"):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "frozen repository-byte envelope changed its file inventory")
    basics = {}
    for row in rows:
        relative = row["logical_path"]
        raw_source = open(_repo_file(repo, relative), "rb").read()
        basic = {
            "logical_path": relative,
            "sha256": _sha256(raw_source),
            "byte_count": len(raw_source),
        }
        if (
                relative in basics or
                basic["sha256"] != row["sha256"] or
                basic["byte_count"] != row["byte_count"]):
            raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
                "frozen repository-byte envelope no longer matches a file")
        basics[relative] = basic
    return document, raw, basics


def _selected_entrypoints(seed):
    rows = []
    for selected in seed["body"]["accepted_adapter_chain"]:
        rows.append({
            "stage": selected["stage"],
            "module": selected["module"],
            "callable": selected["callable"],
            "seed_description": "accepted-" + selected["stage"] +
                "-entrypoint",
        })
    if len(rows) != 3 or len({row["module"] for row in rows}) != 3:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "reviewed direct adapter entrypoint set changed")
    return rows


def _direct_graphs(entrypoints, *, repo):
    roots = tuple(row["module"] for row in entrypoints)
    static = BOUNDARY.derive_execution_influence_graph(roots, repo=repo)
    registry_files = GAP._dynamic_registry_files(repo, static)
    declarations = GAP._entrypoint_declarations(repo, registry_files)
    declared_roots = sorted({row["module"] for row in declarations})
    expanded = BOUNDARY.derive_execution_influence_graph(
        (*roots, *declared_roots), repo=repo)
    registered = GAP._registered_projection(
        repo, expanded, registry_files)
    references = GAP._source_path_references(repo, expanded)
    forbidden = sorted(
        set(BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES) & {
            row["module"] for row in expanded["modules"]})
    if forbidden:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected direct chain reached a forbidden broad bootstrap")
    return static, registry_files, declarations, expanded, registered, references


def _callback_document():
    profile_raw = open(_PROFILE_REGISTRY, "rb").read()
    callback_raw = open(_CALLBACK_BINDING, "rb").read()
    replay = CALLBACKS_I.replay(callback_raw, profile_raw)
    callback_document = CI.loads_exact_json(callback_raw.decode("utf-8"))
    if (
            replay["profile_count"] != 85 or
            replay["callback_count"] != 170 or
            replay["callback_execution_independently_replayed"] is not False):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "independent callback-definition replay changed scope")
    return callback_document, callback_raw, replay


def _call_projection(entrypoints, expanded, *, repo):
    callback_document, callback_raw, replay = _callback_document()
    modules = {row["module"] for row in expanded["modules"]}
    seeds = tuple((
        row["module"], row["callable"], row["seed_description"])
        for row in entrypoints)
    graph = CALLS._call_graph(
        repo, modules, callback_document, seeds)
    return graph, callback_raw, replay


def _import_projection(entrypoints, expanded, call_graph, *, repo):
    modules = {row["module"] for row in expanded["modules"]}
    reached = {
        (row["module"], row["first_line"])
        for row in call_graph["reachable_functions"]}
    syntax = {
        module: CALLS._module_syntax(repo, module)
        for module in sorted(modules)}
    semantic_modules = {
        row["module"] for row in call_graph["reachable_functions"]} | {
        row["module"] for row in entrypoints}
    positive = set(reached)
    prior_state = None
    while True:
        module_rows = {
            module: IMPORTS._module_import_sites(
                repo, module, positive)
            for module in sorted(modules)}
        selected_modules, selected_edges = IMPORTS._selected_local_closure(
            module_rows, semantic_modules)
        initialization = IMPORTS._module_initialization_projection(
            repo, syntax, selected_modules)
        expanded_positive = positive | {
            (row["module"], row["first_line"])
            for row in initialization["reachable_functions"]}
        state = (frozenset(selected_modules), frozenset(expanded_positive))
        if state == prior_state:
            break
        prior_state = state
        positive = expanded_positive
    if not selected_modules.issubset(modules):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected import projection left the registered module universe")

    sites = [
        row for module in sorted(module_rows)
        for row in module_rows[module]["sites"]]
    edge_rows = [{
        "importer": row[0],
        "imported": row[1],
        "line": row[2],
        "column": row[3],
        "context": row[4],
    } for row in sorted(selected_edges)]
    selected_sources = [{
        key: module_rows[module][key]
        for key in ("module", "logical_path", "sha256", "byte_count")
    } for module in sorted(selected_modules)]
    selected_external = sorted({
        row["target_module"]
        for row in sites
        if (
            row["importer_module"] in selected_modules and
            row["selected_by_positive_graph"] and
            not row["repository_local"] and
            row["target_module"] is not None)})
    stdlib_roots = set(getattr(sys, "stdlib_module_names", ()))
    external_rows = [{
        "module": module,
        "top_level_package": module.split(".", 1)[0],
        "stdlib_in_audit_interpreter": (
            module.split(".", 1)[0] in stdlib_roots),
    } for module in selected_external]
    external_calls = IMPORTS._unresolved_external_python_call_obligations(
        repo, syntax, call_graph)
    unselected_local_sites = [
        row for row in sites
        if row["repository_local"] and not row["selected_by_positive_graph"]]
    relative_sites = [row for row in sites if row["relative_import_level"]]
    return {
        "sites": sites,
        "selected_sources": selected_sources,
        "selected_edges": edge_rows,
        "selected_external": external_rows,
        "external_calls": external_calls,
        "unselected_local_sites": unselected_local_sites,
        "relative_sites": relative_sites,
        "initialization": initialization,
        "positive_callable_count": len(positive),
        "initialization_only_callable_count": len(positive - reached),
    }


def _repository_union(registered, references, envelope_basics, *, repo):
    registered_paths = {
        row["logical_path"] for row in registered["files"]}
    referenced_paths = set(references)
    paths = sorted(registered_paths | referenced_paths)
    rows = []
    for relative in paths:
        selection_kinds = set()
        if relative in registered_paths:
            selection_kinds.add("registered-dependency-projection")
        if relative in referenced_paths:
            selection_kinds.add("mechanical-existing-path-reference")
        rows.append(_source_row(repo, relative, selection_kinds))
    by_path = {row["logical_path"]: row for row in rows}
    envelope_paths = set(envelope_basics)
    if not envelope_paths.issubset(by_path):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "frozen compiler envelope is not a subset of the direct chain")
    for relative in envelope_paths:
        row = by_path[relative]
        frozen = envelope_basics[relative]
        if (
                row["sha256"] != frozen["sha256"] or
                row["byte_count"] != frozen["byte_count"]):
            raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
                "direct-chain and frozen-envelope bytes disagree")
    supplemental = [
        row for row in rows if row["logical_path"] not in envelope_paths]
    if not supplemental:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "direct chain unexpectedly adds no source beyond compiler envelope")
    return rows, supplemental


def expected_document(*, repo=REPO):
    seed, _seed_raw = SEED.load_manifest(repo=repo)
    authority, authority_raw = _load_frozen_authority_audit(seed, repo=repo)
    envelope, envelope_raw, envelope_basics = (
        _load_frozen_repository_envelope(repo=repo))
    entrypoints = _selected_entrypoints(seed)
    (static, registry_files, declarations, expanded,
     registered, references) = _direct_graphs(entrypoints, repo=repo)
    call_graph, callback_raw, callback_replay = _call_projection(
        entrypoints, expanded, repo=repo)
    imports = _import_projection(
        entrypoints, expanded, call_graph, repo=repo)
    repository_rows, supplemental_rows = _repository_union(
        registered, references, envelope_basics, repo=repo)

    normalized_reachable_functions = []
    for row in call_graph["reachable_functions"]:
        normalized = dict(row)
        normalized["additional_direct_entrypoint_seed"] = normalized.pop(
            "direct_profile_compiler_seed")
        normalized_reachable_functions.append(normalized)
    call_sets = {
        "callback_seed_functions": _row_set_commitment(
            call_graph["callback_seed_functions"]),
        "additional_direct_entrypoint_seed_functions": _row_set_commitment(
            call_graph["direct_profile_compiler_seed_functions"]),
        "reachable_functions": _row_set_commitment(
            normalized_reachable_functions),
        **{
            key: _row_set_commitment(call_graph[key])
            for key in (
                "resolved_call_edges",
                "unresolved_call_sites",
                "resolved_runtime_leaf_calls",
                "context_guarded_parameter_dispatches",
                "reachable_source_modules",
                "interesting_execution_calls",
                "interprocedural_fixed_file_reads",
                "reachable_fixed_path_collections",
            )},
    }
    import_sets = {
        "all_lexical_import_sites": _row_set_commitment(imports["sites"]),
        "selected_local_module_sources": _row_set_commitment(
            imports["selected_sources"]),
        "selected_local_import_edges": _row_set_commitment(
            imports["selected_edges"]),
        "selected_external_imports": _row_set_commitment(
            imports["selected_external"]),
        "unselected_local_function_import_sites": _row_set_commitment(
            imports["unselected_local_sites"]),
        "relative_import_sites": _row_set_commitment(
            imports["relative_sites"]),
    }

    body = {
        "activation": "selected-direct-chain-execution-inventory-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "semantic_seed": {
            "manifest_id": seed["manifest_id"],
            "accepted_proposition": seed["body"]["accepted_proposition"],
        },
        "authority_acceptance_dependency": {
            "audit_id": authority["audit_id"],
            "exact_file_sha256": _sha256(authority_raw),
            "negative_boundary_replay_complete": authority["body"][
                "negative_authority_boundary_replay_complete"],
            "independent_graph_reconstruction_complete": authority["body"][
                "independent_authority_graph_reconstruction_complete"],
        },
        "selected_entrypoints": entrypoints,
        "selected_entrypoint_count": len(entrypoints),
        "static_import_projection": {
            "module_set": _row_set_commitment(static["modules"]),
            "import_edge_set": _row_set_commitment(static["import_edges"]),
            "dynamic_import_site_set": _row_set_commitment(
                static["dynamic_import_sites"]),
            "relative_import_site_set": _row_set_commitment(
                static["relative_import_sites"]),
            "static_import_closure_complete": True,
            "data_driven_dynamic_import_closure_complete": False,
        },
        "registered_dynamic_projection": {
            "registry_file_set": _row_set_commitment(registry_files),
            "entrypoint_declaration_set": _row_set_commitment(declarations),
            "expanded_module_set": _row_set_commitment(expanded["modules"]),
            "registered_repository_file_set": _row_set_commitment(
                registered["files"]),
            "mechanical_existing_path_set": _row_set_commitment(
                sorted(references)),
            "every_dynamic_site_has_registry_and_schema": True,
            "every_declared_entrypoint_is_repository_local": True,
            "dynamic_call_reachability_classified": False,
        },
        "repository_mechanical_union": {
            "prior_compiler_envelope_id": envelope["envelope_id"],
            "prior_compiler_envelope_exact_file_sha256": _sha256(
                envelope_raw),
            "prior_compiler_envelope_file_count": len(envelope_basics),
            "direct_chain_file_set": _row_set_commitment(repository_rows),
            "supplemental_file_set": _row_set_commitment(supplemental_rows),
            "supplemental_files": supplemental_rows,
            "prior_envelope_is_exact_strict_subset": True,
            "all_direct_mechanical_union_bytes_bound": True,
            "mechanical_union_is_exact_source_byte_closure": False,
        },
        "positive_call_projection": {
            "callback_binding_id": callback_replay["binding_id"],
            "callback_binding_exact_file_sha256": _sha256(callback_raw),
            "callback_count": callback_replay["callback_count"],
            "sets": call_sets,
            "unresolved_dispatch_class_counts": call_graph[
                "unresolved_dispatch_class_counts"],
            "fixed_callable_context_count": call_graph[
                "fixed_callable_context_count"],
            "direct_static_call_resolution_complete": False,
            "definition_time_initialization_graph_complete": False,
            "unresolved_dispatch_proves_nonreachability": False,
        },
        "import_and_initialization_projection": {
            "sets": import_sets,
            "module_initialization_projection": _object_commitment(
                imports["initialization"]),
            "module_initialization_reachable_function_count":
                imports["initialization"]["reachable_function_count"],
            "module_initialization_unresolved_context_call_site_count":
                imports["initialization"][
                    "unresolved_context_call_site_count"],
            "combined_positive_callable_count": imports[
                "positive_callable_count"],
            "initialization_only_callable_count": imports[
                "initialization_only_callable_count"],
            "unresolved_external_call_projection": _object_commitment(
                imports["external_calls"]),
            "unresolved_external_call_site_count": imports[
                "external_calls"]["call_site_count"],
            "external_lexical_import_association_count": imports[
                "external_calls"]["lexical_import_association_count"],
            "runtime_target_identity_established": False,
            "external_environment_byte_closure_complete": False,
        },
        "forbidden_broad_bootstrap_modules_reached": [],
        "selected_three_stage_entrypoint_scope_complete": True,
        "independent_static_registered_repository_reconstruction_complete":
            False,
        "independent_positive_call_diagnostic_reconstruction_complete": False,
        "independent_inventory_reconstruction_complete": False,
        "authority_acceptance_graph_complete": False,
        "execution_influence_graph_complete": False,
        "exact_source_byte_closure_complete": False,
        "artifact_typed_occurrence_closure_complete": False,
        "portable_package_complete": False,
        "out_of_package_trust_selected": False,
        "fresh_release_replay_complete": False,
        "activation_blockers": [
            "independently_reconstruct_the_selected_direct_chain_inventories",
            "bind_unresolved_dispatch_suppliers_at_a_conservative_module_and_"
            "runtime_boundary",
            "enforce_the_exact_import_file_native_and_subprocess_access_policy",
            "bind_external_python_julia_native_and_system_runtime_bytes",
            "derive_exact_source_and_artifact_occurrence_closures",
            "build_relocate_and_replay_the_portable_package",
            "select_out_of_package_trust_and_complete_fresh_release_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "inventory_version": INVENTORY_VERSION,
        "inventory_id": _inventory_id(body),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected direct-chain inventory has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected direct-chain inventory failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected direct-chain inventory differs from exact current bytes")
    return document


def load_inventory(
        path=DEFAULT_INVENTORY, *, expected_inventory_id=None, repo=REPO,
        require_released=False):
    document, raw = _load_exact(path, "selected direct-chain inventory")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_inventory_id is not None and
            document["inventory_id"] != expected_inventory_id):
        raise ScalarA1ReleaseDirectChainExecutionInventoryRejected(
            "selected direct-chain inventory differs from its binding")
    return document, raw


if __name__ == "__main__":
    print(CI.canonical_json(expected_document()))
