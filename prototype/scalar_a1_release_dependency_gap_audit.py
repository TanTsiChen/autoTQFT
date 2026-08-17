"""Fail-closed dependency-gap audit for the ADR-0043 scalar/A1 projection.

This audit starts from the fixed current 88-profile compiler seed.  It closes
ordinary repository-local imports, resolves the component-registry
``entrypoint`` declarations used by its selected data-driven import site, and
applies every registered per-module data-dependency rule.  Independently, it
projects every repository file path that can be evaluated mechanically from
the selected Python source syntax.

The two projections are deliberately *not* conflated.  A source literal can
name dormant research code and is not thereby execution-influential; equally,
an unclassified path can expose a real omission in an older dependency table.
Every difference therefore remains an explicit call-reachability and source-
classification blocker.  This module grants no scientific or release
authority and does not claim a complete execution or source-byte closure.
"""

import ast
import hashlib
import json
import os
import posixpath
import re

import jsonschema

import scalar_a1_release_projection_boundary_audit as BOUNDARY


SCHEMA = "scalar-a1-release-dependency-gap-audit@v1-candidate"
AUDIT_VERSION = "autotqft-scalar-a1-release-dependency-gap@candidate-2"
AUTHORITY = "dependency_gap_audit_only_no_scientific_or_release_authority"
AUDIT_PREFIX = "scalar-a1-release-dependency-gap-sha256-"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_dependency_gap_audit_v1_candidate.schema.json")

_RULE_SOURCE = re.compile(
    r"^atlas_validator_component_registry(?:_v[0-9]+)?[.]py$")
_DATA_MAP_NAMES = frozenset({
    "_MODULE_DATA_DEPENDENCIES", "_EXTRA_DATA_DEPENDENCIES"})
_FALSE_AUTHORITY_FIELDS = BOUNDARY._FALSE_AUTHORITY_FIELDS
_DYNAMIC_RESOLVER_OVERRIDES = {
    # The flat callback selector deliberately delegates artifact loading and
    # exact validation to the current component module.  It therefore has a
    # registry document plus a Python validator, not a separate JSON Schema.
    "atlas_validator_component_current_runtime": (
        ("registry_document",
         "prototype/atlas_validator_component_current_candidate.json"),
        ("registry_validator",
         "prototype/atlas_validator_component_current_candidate.py"),
        ("selection_document",
         "prototype/atlas_runtime_contract_current_candidate.json"),
        ("selection_document",
         "prototype/atlas_cr1_runtime_contract_current_candidate.json"),
    ),
}
_CURRENT_COMPONENT_REGISTRY = (
    "prototype/atlas_validator_component_current_candidate.json")
_CURRENT_RUNTIME_SELECTION_DOCUMENTS = (
    "prototype/atlas_runtime_contract_current_candidate.json",
    "prototype/atlas_cr1_runtime_contract_current_candidate.json",
)


class ScalarA1ReleaseDependencyGapRejected(ValueError):
    """The dependency-gap audit failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _repo_file(repo, relative):
    try:
        return BOUNDARY._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency projection names an invalid repository file") from exc


def _module_tree(repo, module):
    relative = BOUNDARY._local_module_path(repo, module)
    if relative is None:
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency projection names a nonlocal module")
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        return relative, raw, ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency projection source is not valid Python") from exc


def _call_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _call_name(node.value)
        if prefix:
            return prefix + "." + node.attr
    return None


def _path_expression(node, environment):
    """Evaluate only fixed string/path syntax; execute no repository code."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return environment.get(node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _path_expression(node.left, environment)
        right = _path_expression(node.right, environment)
        if isinstance(left, str) and isinstance(right, str):
            return left + right
        return None
    if not isinstance(node, ast.Call):
        return None
    name = _call_name(node.func)
    arguments = [_path_expression(arg, environment) for arg in node.args]
    if any(argument is None for argument in arguments):
        return None
    if name in {"os.path.abspath", "pathlib.Path"} and len(arguments) == 1:
        return arguments[0]
    if name == "os.path.dirname" and len(arguments) == 1:
        return posixpath.dirname(arguments[0])
    if name == "os.path.join" and arguments:
        return posixpath.normpath(posixpath.join(*arguments))
    return None


def _module_path_environment(relative, tree):
    environment = {"__file__": relative}
    changed = True
    while changed:
        changed = False
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            value = _path_expression(node.value, environment)
            if value is None:
                continue
            for target in node.targets:
                if (
                        isinstance(target, ast.Name) and
                        environment.get(target.id) != value):
                    environment[target.id] = value
                    changed = True
    return environment


def _normalized_existing_path(repo, value):
    if not isinstance(value, str) or not value or len(value) > 1024:
        return None
    value = value.replace(os.sep, "/")
    if posixpath.isabs(value):
        root = os.path.realpath(repo).replace(os.sep, "/")
        resolved = os.path.realpath(value).replace(os.sep, "/")
        if resolved == root:
            return None
        if not resolved.startswith(root + "/"):
            return None
        value = resolved[len(root) + 1:]
    normalized = posixpath.normpath(value)
    if normalized != value or normalized in {"", ".", ".."}:
        return None
    try:
        _repo_file(repo, normalized)
    except (OSError, ScalarA1ReleaseDependencyGapRejected):
        return None
    return normalized


def _assignment_index(tree):
    assignments = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                assignments[target.id] = node.value
    return assignments


def _dynamic_registry_files(repo, graph):
    dynamic_modules = sorted({
        row["module"] for row in graph["dynamic_import_sites"]})
    rows = []
    for module in dynamic_modules:
        override = _DYNAMIC_RESOLVER_OVERRIDES.get(module)
        if override is not None:
            for role, path in override:
                raw = open(_repo_file(repo, path), "rb").read()
                rows.append({
                    "resolver_module": module,
                    "role": role,
                    "logical_path": path,
                    "sha256": _sha256(raw),
                    "byte_count": len(raw),
                })
            continue
        relative, _raw, tree = _module_tree(repo, module)
        environment = _module_path_environment(relative, tree)
        assignments = _assignment_index(tree)
        if "DEFAULT_REGISTRY" not in assignments:
            raise ScalarA1ReleaseDependencyGapRejected(
                "dynamic resolver lacks an exact registry document")
        registry = _normalized_existing_path(
            repo, _path_expression(
                assignments["DEFAULT_REGISTRY"], environment))
        schema_node = assignments.get("SCHEMA_RELATIVE_PATH")
        if schema_node is None:
            schema_node = assignments.get("SCHEMA_PATH")
        schema = _normalized_existing_path(
            repo, _path_expression(schema_node, environment))
        if registry is None or schema is None:
            raise ScalarA1ReleaseDependencyGapRejected(
                "dynamic resolver registry/schema path is not mechanical")
        for role, path in (("registry_document", registry),
                           ("registry_schema", schema)):
            raw = open(_repo_file(repo, path), "rb").read()
            rows.append({
                "resolver_module": module,
                "role": role,
                "logical_path": path,
                "sha256": _sha256(raw),
                "byte_count": len(raw),
            })
    rows.sort(key=lambda row: (
        row["resolver_module"], row["role"], row["logical_path"]))
    return rows


def _current_selected_entrypoints(repo, registry_document):
    """Resolve only role/scope bindings named by the two current Runtimes."""
    selections = {}
    for path in _CURRENT_RUNTIME_SELECTION_DOCUMENTS:
        raw = open(_repo_file(repo, path), "rb").read()
        try:
            document = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ScalarA1ReleaseDependencyGapRejected(
                "current Runtime selection document is not JSON") from exc
        if raw != _canonical_bytes(document) + b"\n":
            raise ScalarA1ReleaseDependencyGapRejected(
                "current Runtime selection document is not canonical")
        if path.endswith("atlas_runtime_contract_current_candidate.json"):
            bindings = [
                row["component"] for row in
                document["required_component_scopes"]]
        else:
            bindings = [document["body"]["profile_component_binding"]]
        for binding in bindings:
            payload = binding["payload"]
            if payload.get("schema") == (
                    "atlas-current-validator-callback-binding-body@v1"):
                descriptor = payload["descriptor_binding"]["payload"]
            else:
                descriptor = payload
            key = descriptor["role"], descriptor["scope"]
            row = {
                "implementation_id": descriptor["implementation_id"],
                "entrypoint": descriptor["component"]["entrypoint"],
                "selection_document": path,
            }
            prior = selections.get(key)
            if prior is not None and prior != row:
                raise ScalarA1ReleaseDependencyGapRejected(
                    "current Runtime selections disagree on one role/scope")
            selections[key] = row
    if len(selections) != 10:
        raise ScalarA1ReleaseDependencyGapRejected(
            "current Runtime role/scope selection set changed")

    implementations = {
        row["implementation_id"]: (index, row)
        for index, row in enumerate(
            registry_document["scoped_component_implementations"])}
    scope_index = {
        (row["role"], row["scope"]): row["implementation_id"]
        for row in registry_document["scope_index"]}
    result = []
    for key in sorted(selections):
        selected = selections[key]
        implementation_id = scope_index.get(key)
        if implementation_id != selected["implementation_id"]:
            raise ScalarA1ReleaseDependencyGapRejected(
                "current Runtime selection differs from its component index")
        index, implementation = implementations[implementation_id]
        entrypoint = implementation["component"]["entrypoint"]
        if entrypoint != selected["entrypoint"]:
            raise ScalarA1ReleaseDependencyGapRejected(
                "current Runtime selection changed its entrypoint")
        result.append({
            "registry_document": _CURRENT_COMPONENT_REGISTRY,
            "json_pointer": (
                "/scoped_component_implementations/%d/component/entrypoint" %
                index),
            "module": entrypoint["module"],
            "callable": entrypoint["callable"],
            "selection_document": selected["selection_document"],
            "role": key[0],
            "scope": key[1],
        })
    return result


def _entrypoint_declarations(repo, registry_rows):
    rows = []
    for source in registry_rows:
        if source["role"] != "registry_document":
            continue
        path = source["logical_path"]
        try:
            document = json.loads(open(
                _repo_file(repo, path), encoding="utf-8").read())
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ScalarA1ReleaseDependencyGapRejected(
                "dynamic registry document is not JSON") from exc
        if path == _CURRENT_COMPONENT_REGISTRY:
            rows.extend(_current_selected_entrypoints(repo, document))
            continue

        def walk(value, pointer):
            if isinstance(value, dict):
                entrypoint = value.get("entrypoint")
                if isinstance(entrypoint, dict):
                    module = entrypoint.get("module")
                    callable_name = entrypoint.get("callable")
                    if isinstance(module, str) and isinstance(
                            callable_name, str):
                        if BOUNDARY._local_module_path(repo, module) is None:
                            raise ScalarA1ReleaseDependencyGapRejected(
                                "registered entrypoint is not repository-local")
                        rows.append({
                            "registry_document": path,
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
        raise ScalarA1ReleaseDependencyGapRejected(
            "dynamic registries declare no entrypoints")
    return rows


def _dependency_rule_maps(repo):
    names = sorted(
        name for name in os.listdir(os.path.join(repo, "prototype"))
        if _RULE_SOURCE.fullmatch(name))
    rules = []
    sources = []
    for name in names:
        relative = "prototype/" + name
        raw = open(_repo_file(repo, relative), "rb").read()
        try:
            tree = ast.parse(raw, filename=relative)
        except SyntaxError as exc:
            raise ScalarA1ReleaseDependencyGapRejected(
                "dependency-rule source is not valid Python") from exc
        found = False
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            targets = {
                target.id for target in node.targets
                if isinstance(target, ast.Name)}
            selected = targets & _DATA_MAP_NAMES
            if not selected:
                continue
            if (
                    not isinstance(node.value, ast.Call) or
                    not node.value.args):
                raise ScalarA1ReleaseDependencyGapRejected(
                    "dependency-rule map is not a fixed literal")
            try:
                mapping = ast.literal_eval(node.value.args[0])
            except (TypeError, ValueError, SyntaxError) as exc:
                raise ScalarA1ReleaseDependencyGapRejected(
                    "dependency-rule map is not independently readable") \
                    from exc
            if not isinstance(mapping, dict):
                raise ScalarA1ReleaseDependencyGapRejected(
                    "dependency-rule mapping changed type")
            for module, paths in mapping.items():
                if (
                        not isinstance(module, str) or
                        not isinstance(paths, tuple) or
                        any(not isinstance(path, str) for path in paths)):
                    raise ScalarA1ReleaseDependencyGapRejected(
                        "dependency-rule row changed shape")
            for map_name in sorted(selected):
                rules.append((relative, map_name, mapping))
            found = True
        if found:
            sources.append({
                "logical_path": relative,
                "sha256": _sha256(raw),
                "byte_count": len(raw),
            })
    if not rules:
        raise ScalarA1ReleaseDependencyGapRejected(
            "no registered dependency rules were found")
    return tuple(rules), sources


def _file_row(repo, relative, reasons):
    raw = open(_repo_file(repo, relative), "rb").read()
    return {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "reasons": sorted(reasons),
    }


def _registered_projection(repo, expanded_graph, registry_rows):
    rules, rule_sources = _dependency_rule_maps(repo)
    reasons = {"requirements.txt": {"fixed_python_environment_lock"}}
    for row in expanded_graph["modules"]:
        reasons.setdefault(row["logical_path"], set()).add(
            "static_or_registered_entrypoint_module:" + row["module"])
    for row in registry_rows:
        reasons.setdefault(row["logical_path"], set()).add(
            "dynamic_resolver_%s:%s" % (
                row["role"], row["resolver_module"]))
    modules = {row["module"] for row in expanded_graph["modules"]}
    for rule_source, map_name, mapping in rules:
        for module in sorted(modules):
            for path in mapping.get(module, ()):
                _repo_file(repo, path)
                reasons.setdefault(path, set()).add(
                    "registered_data_dependency:%s:%s:%s" % (
                        rule_source, map_name, module))
    files = [
        _file_row(repo, path, reasons[path]) for path in sorted(reasons)]
    return {
        "files": files,
        "file_count": len(files),
        "total_byte_count": sum(row["byte_count"] for row in files),
        "projection_sha256": _sha256(_canonical_bytes(files)),
        "dependency_rule_sources": rule_sources,
        "registered_projection_complete_as_release_source_closure": False,
    }


def _source_path_references(repo, expanded_graph):
    references = {}
    for module_row in expanded_graph["modules"]:
        module = module_row["module"]
        relative, _raw, tree = _module_tree(repo, module)
        environment = _module_path_environment(relative, tree)
        for node in ast.walk(tree):
            candidates = []
            if (
                    isinstance(node, ast.Call) and
                    _call_name(node.func) == "os.path.join"):
                candidates.append((
                    _path_expression(node, environment), "path_join"))
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if (
                        len(value) <= 1024 and
                        ("/" in value or
                         posixpath.splitext(value)[1] in {
                             ".json", ".jl", ".toml", ".txt"})):
                    candidates.append((value, "literal"))
            for value, syntax in candidates:
                path = _normalized_existing_path(repo, value)
                if path is None:
                    continue
                references.setdefault(path, set()).add(
                    "%s:%d:%s" % (
                        module, getattr(node, "lineno", 0), syntax))
    return references


def expected_document(*, repo=REPO):
    compiler_graph = BOUNDARY.derive_execution_influence_graph(
        (BOUNDARY.PROFILE_COMPILER_SEED,), repo=repo)
    registry_rows = _dynamic_registry_files(repo, compiler_graph)
    declarations = _entrypoint_declarations(repo, registry_rows)
    declared_roots = sorted({row["module"] for row in declarations})
    expanded_graph = BOUNDARY.derive_execution_influence_graph(
        (BOUNDARY.PROFILE_COMPILER_SEED, *declared_roots), repo=repo)
    registered = _registered_projection(repo, expanded_graph, registry_rows)
    registered_paths = {
        row["logical_path"] for row in registered["files"]}
    referenced = _source_path_references(repo, expanded_graph)
    reference_rows = [
        _file_row(repo, path, referenced[path]) for path in sorted(referenced)]
    unclassified_paths = sorted(set(referenced) - registered_paths)
    unclassified = [
        _file_row(repo, path, referenced[path])
        for path in unclassified_paths]
    forbidden_modules = sorted(
        set(BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES) & {
            row["module"] for row in expanded_graph["modules"]})
    forbidden_paths = sorted(
        path for path in registered_paths
        if (
            "solver_verifier_category_v2_matrix_pair_adapter" in path or
            re.search(r"atlas_runtime_contract_v(?:10|11|12)(?:[_.])", path)))
    if forbidden_modules or forbidden_paths:
        raise ScalarA1ReleaseDependencyGapRejected(
            "profile-compiler projection crossed the reviewed broad boundary")

    body = {
        "activation": "implementation-boundary-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "semantic_seed": {
            "profile_compiler_module": BOUNDARY.PROFILE_COMPILER_SEED,
            "profile_registry_id": (
                "closed-artifact-profile-registry-sha256-"
                "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6"),
        },
        "static_seed_projection": {
            "module_count": compiler_graph["module_count"],
            "dynamic_import_site_count": (
                compiler_graph["dynamic_import_site_count"]),
            "dynamic_resolver_modules": sorted({
                row["module"]
                for row in compiler_graph["dynamic_import_sites"]}),
        },
        "registered_dynamic_resolution": {
            "registry_files": registry_rows,
            "entrypoint_declarations": declarations,
            "declared_entrypoint_roots": declared_roots,
            "expanded_module_count": expanded_graph["module_count"],
            "expanded_modules": expanded_graph["modules"],
            "every_dynamic_site_has_registry_and_validator": True,
            "every_declared_entrypoint_is_repository_local": True,
            "dynamic_call_reachability_classified": False,
        },
        "registered_dependency_projection": registered,
        "mechanical_source_path_projection": {
            "existing_file_references": reference_rows,
            "existing_file_reference_count": len(reference_rows),
            "unclassified_references": unclassified,
            "unclassified_reference_count": len(unclassified),
            "all_references_classified_execution_influential_or_dormant": False,
        },
        "forbidden_broad_bootstrap_modules_reached": forbidden_modules,
        "forbidden_broad_bootstrap_paths_reached": forbidden_paths,
        "registered_projection_is_exact_execution_influence_closure": False,
        "registered_projection_is_exact_release_source_byte_closure": False,
        "direct_common_engine_bootstrap_established": True,
        "authority_acceptance_graph_established": False,
        "execution_influence_graph_established": False,
        "exact_source_byte_closure_established": False,
        "artifact_typed_occurrence_closure_established": False,
        "activation_blockers": [
            "classify_every_unregistered_source_path_reference_by_exact_call_reachability",
            "independently_reconstruct_registered_dynamic_entrypoints_and_data_rules",
            "bind_every_execution_influential_python_and_non_python_byte_sequence",
            "complete_authority_execution_source_and_occurrence_closures",
            "portable_package_trust_and_fresh_released_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "audit_version": AUDIT_VERSION,
        "audit_id": AUDIT_PREFIX + _sha256(_canonical_bytes(body)),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency-gap audit has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency-gap audit failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseDependencyGapRejected(
            "dependency-gap audit differs from exact current bytes")
    return document


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
