"""Stdlib-only independent replay of the direct-chain mechanical boundary.

This reader does not import the primary direct-chain inventory, dependency-gap,
call-graph, or import-context implementations.  It reuses only the older
stdlib-only syntax/path primitives and independently seeds them from the
reviewed semantic-seed bytes.  It reconstructs the static import graph,
registered dynamic entrypoints, registered repository dependencies,
mechanical path references, and the 389-file safety union.

The positive function-call and initialization projections remain diagnostic
and are not independently reconstructed here.  Consequently this reader does
not establish a complete execution-influence or exact source-byte closure.
"""

import ast
import hashlib
import json
import os

import scalar_a1_release_repository_byte_envelope_independent as BASE


SCHEMA = "scalar-a1-release-direct-chain-execution-inventory@v1-candidate"
VERSION = "autotqft-scalar-a1-release-direct-chain-execution@candidate-1"
PREFIX = "scalar-a1-release-direct-chain-execution-sha256-"
TAG = "autotqft-scalar-a1-release-direct-chain-execution@v1"
AUTHORITY = (
    "selected_direct_chain_mechanical_inventory_only_"
    "no_execution_closure_or_release_authority")
RECEIPT_SCHEMA = (
    "scalar-a1-release-direct-chain-execution-independent-replay@v1-candidate")
RECEIPT_VERSION = (
    "autotqft-scalar-a1-release-direct-chain-execution-independent-replay@"
    "candidate-1")
RECEIPT_PREFIX = (
    "scalar-a1-release-direct-chain-execution-independent-replay-sha256-")
RECEIPT_TAG = (
    "autotqft-scalar-a1-release-direct-chain-execution-independent-replay@v1")

_SEED_PATH = "prototype/scalar_a1_release_semantic_seed_manifest_v1_candidate.json"
_SEED_PREFIX = "scalar-a1-release-semantic-seed-sha256-"
_SEED_TAG = "autotqft-scalar-a1-release-semantic-seed@v1"
_ENVELOPE_PATH = "prototype/scalar_a1_release_repository_byte_envelope_v1_candidate.json"
_ENVELOPE_ID = (
    "scalar-a1-release-repository-byte-envelope-sha256-"
    "3d489025ca73f5da83acee44a48047698594cf382e2ce5543defb53e9c9fbc42")
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "release_authority", "admission_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)


class ScalarA1ReleaseDirectChainExecutionIndependentRejected(ValueError):
    """The independent direct-chain replay failed closed."""


def _reject(message):
    raise ScalarA1ReleaseDirectChainExecutionIndependentRejected(message)


def _canonical(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _digest(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def _row_set_commitment(rows):
    encoded = [_canonical(row) for row in rows]
    if len(encoded) != len(set(encoded)):
        _reject("independent direct-chain row set contains a duplicate")
    ordered = [json.loads(raw.decode("utf-8")) for raw in sorted(encoded)]
    canonical = _canonical(ordered)
    return {
        "encoding": "canonical-json-sorted-unique-row-set@v1",
        "row_count": len(ordered),
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "canonical_byte_count": len(canonical),
    }


def _strict_file(repo, relative, label):
    raw = open(BASE._repo_file(repo, relative), "rb").read()
    try:
        document, canonical = BASE._loads(raw)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectChainExecutionIndependentRejected(
            label + " is not canonical strict JSON") from exc
    return document, raw, canonical


def _semantic_entrypoints(repo):
    document, _raw, _canonical_seed = _strict_file(
        repo, _SEED_PATH, "semantic seed")
    body = document.get("body")
    if (
            not isinstance(body, dict) or
            document.get("manifest_id") != _SEED_PREFIX + hashlib.sha256(
                _canonical([_SEED_TAG, body])).hexdigest() or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        _reject("semantic seed identity or no-authority boundary changed")
    selected = body.get("accepted_adapter_chain")
    if not isinstance(selected, list) or len(selected) != 3:
        _reject("semantic seed does not contain exactly three adapters")
    rows = []
    for row in selected:
        if (
                not isinstance(row, dict) or
                set(row) != {"stage", "module", "callable"} or
                BASE._module_path(repo, row["module"]) is None):
            _reject("semantic seed adapter entrypoint is invalid")
        rows.append({
            **row,
            "seed_description": "accepted-" + row["stage"] + "-entrypoint",
        })
    return document, rows


def _projected_rows(repo, projected):
    modules = []
    edges = []
    dynamic = []
    relative = []
    for module in sorted(projected):
        row = projected[module]
        modules.append({
            "module": module,
            "logical_path": row["relative"],
            "sha256": hashlib.sha256(row["raw"]).hexdigest(),
            "byte_count": len(row["raw"]),
            "module_initialization_included": True,
        })
        edges.extend({
            "importer": module,
            "imported": imported,
        } for imported in row["imports"])
        for line, literal in row["dynamic_sites"]:
            dynamic.append({
                "module": module,
                "line": line,
                "literal_target": literal,
                "resolved_statically": (
                    literal is not None and
                    BASE._module_path(repo, literal) is not None),
            })
        for node in ast.walk(row["tree"]):
            if isinstance(node, ast.ImportFrom) and node.level:
                relative.append({"module": module, "line": node.lineno})
    return {
        "modules": modules,
        "import_edges": edges,
        "dynamic_import_sites": dynamic,
        "relative_import_sites": relative,
    }


def _registry_files(repo, initial):
    rows = []
    for module, role, relative in BASE._dynamic_registry_rows(repo, initial):
        raw = open(BASE._repo_file(repo, relative), "rb").read()
        rows.append({
            "resolver_module": module,
            "role": role,
            "logical_path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "byte_count": len(raw),
        })
    rows.sort(key=lambda row: (
        row["resolver_module"], row["role"], row["logical_path"]))
    return rows


def _entrypoint_declarations(repo, registry_files):
    rows = []
    for source in registry_files:
        if source["role"] != "registry_document":
            continue
        document = BASE._strict_json_file(repo, source["logical_path"])

        def walk(value, pointer):
            if isinstance(value, dict):
                entrypoint = value.get("entrypoint")
                if isinstance(entrypoint, dict):
                    module = entrypoint.get("module")
                    callable_name = entrypoint.get("callable")
                    if isinstance(module, str) and isinstance(
                            callable_name, str):
                        if BASE._module_path(repo, module) is None:
                            _reject("registered entrypoint is not local")
                        rows.append({
                            "registry_document": source["logical_path"],
                            "json_pointer": pointer + "/entrypoint",
                            "module": module,
                            "callable": callable_name,
                        })
                for key in sorted(value):
                    escaped = key.replace("~", "~0").replace("/", "~1")
                    walk(value[key], pointer + "/" + escaped)
            elif isinstance(value, list):
                for index, item in enumerate(value):
                    walk(item, pointer + "/" + str(index))

        walk(document, "")
    rows.sort(key=lambda row: (
        row["registry_document"], row["json_pointer"],
        row["module"], row["callable"]))
    if not rows:
        _reject("registered entrypoint inventory is empty")
    return rows


def _registered_files(repo, expanded, registry_files):
    reasons = {"requirements.txt": {"fixed_python_environment_lock"}}
    for module in sorted(expanded):
        relative = expanded[module]["relative"]
        reasons.setdefault(relative, set()).add(
            "static_or_registered_entrypoint_module:" + module)
    for row in registry_files:
        reasons.setdefault(row["logical_path"], set()).add(
            "dynamic_resolver_%s:%s" % (
                row["role"], row["resolver_module"]))
    rules = BASE._dependency_rule_maps(repo)
    for rule_source, map_name, mapping in rules:
        for module in sorted(expanded):
            paths = mapping.get(module, ())
            if (
                    not isinstance(paths, tuple) or
                    any(not isinstance(path, str) for path in paths)):
                _reject("registered dependency-rule row changed shape")
            for relative in paths:
                BASE._repo_file(repo, relative)
                reasons.setdefault(relative, set()).add(
                    "registered_data_dependency:%s:%s:%s" % (
                        rule_source, map_name, module))
    rows = []
    for relative in sorted(reasons):
        raw = open(BASE._repo_file(repo, relative), "rb").read()
        rows.append({
            "logical_path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "byte_count": len(raw),
            "reasons": sorted(reasons[relative]),
        })
    return rows


def _mechanical_references(repo, expanded):
    references = {}
    for module in sorted(expanded):
        source = expanded[module]
        environment = BASE._path_environment(
            source["relative"], source["tree"])
        for node in ast.walk(source["tree"]):
            candidates = []
            if (
                    isinstance(node, ast.Call) and
                    BASE._call_name(node.func) == "os.path.join"):
                candidates.append((
                    BASE._path_expression(node, environment), "path_join"))
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if (
                        len(value) <= 1024 and
                        ("/" in value or os.path.splitext(value)[1] in {
                            ".json", ".jl", ".toml", ".txt"})):
                    candidates.append((value, "literal"))
            for value, syntax in candidates:
                relative = BASE._normalized_existing(repo, value)
                if relative is not None:
                    references.setdefault(relative, set()).add(
                        "%s:%d:%s" % (
                            module, getattr(node, "lineno", 0), syntax))
    return references


def _frozen_envelope_paths(repo):
    document, _raw, _canonical_envelope = _strict_file(
        repo, _ENVELOPE_PATH, "prior repository envelope")
    body = document.get("body")
    if (
            not isinstance(body, dict) or
            document.get("envelope_id") != _ENVELOPE_ID or
            document.get("envelope_id") !=
                "scalar-a1-release-repository-byte-envelope-sha256-" +
                hashlib.sha256(_canonical(body)).hexdigest()):
        _reject("prior repository envelope identity changed")
    rows = body.get("files")
    if not isinstance(rows, list) or len(rows) != body.get("file_count"):
        _reject("prior repository envelope file inventory changed")
    result = {}
    for row in rows:
        relative = row.get("logical_path")
        raw = open(BASE._repo_file(repo, relative), "rb").read()
        if (
                relative in result or
                row.get("sha256") != hashlib.sha256(raw).hexdigest() or
                row.get("byte_count") != len(raw)):
            _reject("prior repository envelope file bytes changed")
        result[relative] = {
            "logical_path": relative,
            "sha256": row["sha256"],
            "byte_count": row["byte_count"],
        }
    return result


def _repository_union(repo, registered_files, references, envelope):
    registered = {row["logical_path"] for row in registered_files}
    referenced = set(references)
    rows = []
    for relative in sorted(registered | referenced):
        raw = open(BASE._repo_file(repo, relative), "rb").read()
        kinds = []
        if relative in registered:
            kinds.append("registered-dependency-projection")
        if relative in referenced:
            kinds.append("mechanical-existing-path-reference")
        rows.append({
            "logical_path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "byte_count": len(raw),
            "selection_kinds": sorted(kinds),
        })
    by_path = {row["logical_path"]: row for row in rows}
    if not set(envelope).issubset(by_path):
        _reject("prior compiler envelope is not a direct-chain subset")
    for relative, old in envelope.items():
        new = by_path[relative]
        if (
                new["sha256"] != old["sha256"] or
                new["byte_count"] != old["byte_count"]):
            _reject("prior envelope and direct-chain source bytes disagree")
    supplemental = [
        row for row in rows if row["logical_path"] not in envelope]
    return rows, supplemental


def replay(raw, *, repo):
    try:
        document, canonical = BASE._loads(raw)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDirectChainExecutionIndependentRejected(
            "direct-chain inventory is not canonical strict JSON") from exc
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "inventory_version", "inventory_id", "body"} or
            document.get("schema") != SCHEMA or
            document.get("inventory_version") != VERSION or
            not isinstance(document.get("body"), dict)):
        _reject("direct-chain inventory top-level contract changed")
    body = document["body"]
    if document["inventory_id"] != PREFIX + hashlib.sha256(
            _canonical([TAG, body])).hexdigest():
        _reject("direct-chain inventory content identity changed")
    if (
            body.get("authority") != AUTHORITY or
            body.get("selected_three_stage_entrypoint_scope_complete") is not
                True or
            body.get("independent_static_registered_repository_"
                     "reconstruction_complete") is not False or
            body.get("independent_positive_call_diagnostic_reconstruction_"
                     "complete") is not False or
            body.get("execution_influence_graph_complete") is not False or
            body.get("exact_source_byte_closure_complete") is not False or
            body.get("artifact_typed_occurrence_closure_complete") is not
                False or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        _reject("direct-chain inventory changed its no-closure boundary")

    seed, entrypoints = _semantic_entrypoints(repo)
    if (
            body.get("semantic_seed", {}).get("manifest_id") !=
                seed["manifest_id"] or
            body.get("selected_entrypoints") != entrypoints or
            body.get("selected_entrypoint_count") != len(entrypoints)):
        _reject("direct-chain inventory differs from the semantic seed")
    roots = tuple(row["module"] for row in entrypoints)
    static = BASE._project_modules(repo, roots)
    static_rows = _projected_rows(repo, static)
    static_record = body.get("static_import_projection", {})
    comparisons = (
        ("module_set", static_rows["modules"]),
        ("import_edge_set", static_rows["import_edges"]),
        ("dynamic_import_site_set", static_rows["dynamic_import_sites"]),
        ("relative_import_site_set", static_rows["relative_import_sites"]),
    )
    for key, rows in comparisons:
        if static_record.get(key) != _row_set_commitment(rows):
            _reject("independent static projection differs: " + key)

    registry_files = _registry_files(repo, static)
    declarations = _entrypoint_declarations(repo, registry_files)
    declared_roots = sorted({row["module"] for row in declarations})
    expanded = BASE._project_modules(repo, (*roots, *declared_roots))
    expanded_rows = _projected_rows(repo, expanded)["modules"]
    registered_files = _registered_files(repo, expanded, registry_files)
    references = _mechanical_references(repo, expanded)
    dynamic_record = body.get("registered_dynamic_projection", {})
    dynamic_comparisons = (
        ("registry_file_set", registry_files),
        ("entrypoint_declaration_set", declarations),
        ("expanded_module_set", expanded_rows),
        ("registered_repository_file_set", registered_files),
        ("mechanical_existing_path_set", sorted(references)),
    )
    for key, rows in dynamic_comparisons:
        if dynamic_record.get(key) != _row_set_commitment(rows):
            _reject("independent registered projection differs: " + key)

    envelope = _frozen_envelope_paths(repo)
    repository_rows, supplemental = _repository_union(
        repo, registered_files, references, envelope)
    repository_record = body.get("repository_mechanical_union", {})
    if (
            repository_record.get("prior_compiler_envelope_id") !=
                _ENVELOPE_ID or
            repository_record.get("prior_compiler_envelope_file_count") !=
                len(envelope) or
            repository_record.get("direct_chain_file_set") !=
                _row_set_commitment(repository_rows) or
            repository_record.get("supplemental_file_set") !=
                _row_set_commitment(supplemental) or
            repository_record.get("supplemental_files") != supplemental):
        _reject("independent repository safety union differs")

    return {
        "inventory_id": document["inventory_id"],
        "semantic_seed_id": seed["manifest_id"],
        "selected_entrypoint_count": len(entrypoints),
        "static_module_count": len(static),
        "expanded_module_count": len(expanded),
        "registered_repository_file_count": len(registered_files),
        "mechanical_existing_path_count": len(references),
        "repository_mechanical_union_file_count": len(repository_rows),
        "supplemental_file_count": len(supplemental),
        "static_registered_repository_set_equality_established": True,
        "positive_call_diagnostic_independently_reconstructed": False,
        "execution_influence_graph_complete": False,
        "exact_source_byte_closure_complete": False,
        "release_authority": False,
    }


def build_receipt(raw, *, repo):
    """Build a no-authority receipt for the independently matched subsets."""
    result = replay(raw, repo=repo)
    body = {
        "activation": (
            "independent-static-registered-repository-replay-candidate"),
        "authority": (
            "independent_mechanical_subset_replay_only_"
            "no_execution_closure_or_release_authority"),
        "candidate_inventory_id": result["inventory_id"],
        "candidate_exact_file_sha256": hashlib.sha256(raw).hexdigest(),
        "candidate_exact_file_byte_count": len(raw),
        "semantic_seed_id": result["semantic_seed_id"],
        "selected_entrypoint_count": result["selected_entrypoint_count"],
        "static_module_count": result["static_module_count"],
        "expanded_module_count": result["expanded_module_count"],
        "registered_repository_file_count": result[
            "registered_repository_file_count"],
        "mechanical_existing_path_count": result[
            "mechanical_existing_path_count"],
        "repository_mechanical_union_file_count": result[
            "repository_mechanical_union_file_count"],
        "supplemental_file_count": result["supplemental_file_count"],
        "input_candidate_exact_bytes_checked": True,
        "independent_implementation": True,
        "static_registered_repository_set_equality_established": True,
        "positive_call_diagnostic_independently_reconstructed": False,
        "complete_execution_inventory_independently_reconstructed": False,
        "authority_acceptance_graph_complete": False,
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
        "receipt_id": RECEIPT_PREFIX + hashlib.sha256(_canonical([
            RECEIPT_TAG, body])).hexdigest(),
        "body": body,
    }
