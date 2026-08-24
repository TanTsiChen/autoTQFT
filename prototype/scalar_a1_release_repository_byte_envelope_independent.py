"""Stdlib-only exact-byte replay for the scalar/A1 repository envelope.

This implementation reconstructs the fixed compiler/import/registered-
entrypoint universe, registered dependency rules, and mechanical existing-path
projection without importing the primary derivation.  It then checks the
frozen envelope, every named repository byte sequence, all embedded
partitions, and the content-derived identity.  Its scope stops at repository
bytes; execution completeness and external runtime/package closure remain
false.
"""

import ast
import hashlib
import json
import os
import posixpath
import re


SCHEMA = "scalar-a1-release-repository-byte-envelope@v1-candidate"
VERSION = "autotqft-scalar-a1-release-repository-byte-envelope@candidate-1"
PREFIX = "scalar-a1-release-repository-byte-envelope-sha256-"
AUTHORITY = (
    "conservative_repository_byte_envelope_no_execution_or_release_authority")

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_MODULE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")
_RULE_SOURCE = re.compile(
    r"^atlas_validator_component_registry(?:_v[0-9]+)?[.]py$")
_DATA_MAP_NAMES = frozenset({
    "_MODULE_DATA_DEPENDENCIES", "_EXTRA_DATA_DEPENDENCIES"})
_COMPILER_SEED = (
    "scalar_a1_release_current_direct_profile_registry")
_CURRENT_DYNAMIC_RESOLVER = "atlas_validator_component_current_runtime"
_CURRENT_COMPONENT_REGISTRY = (
    "prototype/atlas_validator_component_current_candidate.json")
_CURRENT_RUNTIME_SELECTION_DOCUMENTS = (
    "prototype/atlas_runtime_contract_current_candidate.json",
    "prototype/atlas_cr1_runtime_contract_current_candidate.json",
)
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "release_authority", "admission_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "external_union_authority", "genesis_authority",
)
_EXECUTION_PARTITIONS = (
    ("selected_fixed_read_paths", "selected_fixed_read_path_count",
     "selected_callback_or_import_fixed_read"),
    ("callback_fixed_path_name_vocabulary",
     "callback_fixed_path_name_vocabulary_count",
     "selected_callback_fixed_path_name_vocabulary"),
    ("callback_path_names_without_fixed_read_evidence",
     "callback_path_names_without_fixed_read_evidence_count",
     "selected_callback_path_name_without_fixed_read_evidence"),
    ("old_projection_path_name_only_omissions",
     "old_projection_path_name_only_omission_count",
     "old_projection_omission_path_name_target_bytes_unestablished"),
    ("separate_script_fixed_read_paths",
     "separate_script_fixed_read_path_count",
     "separate_script_entrypoint_fixed_read_not_selected_import"),
    ("outside_selected_fixed_read_and_path_vocabulary",
     "outside_selected_fixed_read_and_path_vocabulary_count",
     "outside_selected_fixed_read_and_path_vocabulary"),
    ("separate_script_only_residual_paths",
     "separate_script_only_residual_path_count",
     "separate_script_only_residual_read"),
    ("neither_selected_nor_script_fixed_read_paths",
     "neither_selected_nor_script_fixed_read_path_count",
     "neither_selected_nor_script_fixed_read_proved"),
)


class ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(ValueError):
    """The independent envelope replay failed closed."""


def _reject_constant(value):
    raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
        "repository envelope contains a non-finite JSON number: " + value)


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope contains a duplicate JSON key")
        result[key] = value
    return result


def _loads(raw):
    if not isinstance(raw, bytes):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope bytes are required")
    try:
        text = raw.decode("utf-8")
        document = json.loads(
            text, object_pairs_hook=_object, parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope is not strict JSON") from exc
    canonical = json.dumps(
        document, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope is not canonical exact JSON")
    return document, canonical


def _repo_file(repo, relative):
    if not isinstance(relative, str) or not _SAFE_PATH.fullmatch(relative):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope path is not portable")
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope path is absent, symbolic, or escaping")
    return path


def _exact_sorted_strings(value, label):
    if (
            not isinstance(value, list) or
            any(not isinstance(item, str) for item in value) or
            value != sorted(set(value))):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            label + " is not a sorted unique string set")
    return value


def _module_path(repo, module):
    if not isinstance(module, str) or not _SAFE_MODULE.fullmatch(module):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent inventory module name is invalid")
    candidates = (
        "prototype/" + module.replace(".", "/") + ".py",
        "prototype/" + module.replace(".", "/") + "/__init__.py",
    )
    for relative in candidates:
        path = os.path.join(repo, *relative.split("/"))
        if os.path.isfile(path) and not os.path.islink(path):
            return relative
    return None


def _module_tree(repo, module):
    relative = _module_path(repo, module)
    if relative is None:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent inventory names a nonlocal module")
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        tree = ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent inventory source is not valid Python") from exc
    return relative, raw, tree


def _call_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _call_name(node.value)
        if prefix:
            return prefix + "." + node.attr
    return None


def _dynamic_call(node):
    name = _call_name(node.func)
    return name in {"__import__", "importlib.import_module"}


def _project_modules(repo, roots):
    pending = list(sorted(set(roots)))
    projected = {}
    while pending:
        module = pending.pop()
        if module in projected:
            continue
        relative, raw, tree = _module_tree(repo, module)
        imports = set()
        dynamic_sites = []
        for node in ast.walk(tree):
            candidates = []
            if isinstance(node, ast.Import):
                candidates = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and not node.level:
                candidates = [node.module] if node.module else []
            for candidate in candidates:
                if _module_path(repo, candidate) is not None:
                    imports.add(candidate)
            if isinstance(node, ast.Call) and _dynamic_call(node):
                literal = None
                if (
                        node.args and
                        isinstance(node.args[0], ast.Constant) and
                        isinstance(node.args[0].value, str)):
                    literal = node.args[0].value
                    if _module_path(repo, literal) is not None:
                        imports.add(literal)
                dynamic_sites.append((node.lineno, literal))
        projected[module] = {
            "module": module,
            "relative": relative,
            "raw": raw,
            "tree": tree,
            "imports": tuple(sorted(imports)),
            "dynamic_sites": tuple(sorted(dynamic_sites)),
        }
        pending.extend(
            imported for imported in imports if imported not in projected)
    return projected


def _path_expression(node, environment):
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
    arguments = [_path_expression(arg, environment) for arg in node.args]
    if any(argument is None for argument in arguments):
        return None
    name = _call_name(node.func)
    if name in {"os.path.abspath", "pathlib.Path"} and len(arguments) == 1:
        return arguments[0]
    if name == "os.path.dirname" and len(arguments) == 1:
        return posixpath.dirname(arguments[0])
    if name == "os.path.join" and arguments:
        return posixpath.normpath(posixpath.join(*arguments))
    return None


def _path_environment(relative, tree):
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


def _normalized_existing(repo, value):
    if not isinstance(value, str) or not value or len(value) > 1024:
        return None
    value = value.replace(os.sep, "/")
    if posixpath.isabs(value):
        root = os.path.realpath(repo).replace(os.sep, "/")
        resolved = os.path.realpath(value).replace(os.sep, "/")
        if resolved == root or not resolved.startswith(root + "/"):
            return None
        value = resolved[len(root) + 1:]
    normalized = posixpath.normpath(value)
    if normalized != value or normalized in {"", ".", ".."}:
        return None
    try:
        _repo_file(repo, normalized)
    except (OSError, ValueError):
        return None
    return normalized


def _assignments(tree):
    result = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                result[target.id] = node.value
    return result


def _dynamic_registry_rows(repo, initial):
    rows = []
    dynamic_modules = sorted({
        module for module, row in initial.items() if row["dynamic_sites"]})
    for module in dynamic_modules:
        if module == _CURRENT_DYNAMIC_RESOLVER:
            rows.extend((
                (module, "registry_document", _CURRENT_COMPONENT_REGISTRY),
                (module, "registry_validator",
                 "prototype/atlas_validator_component_current_candidate.py"),
                *(
                    (module, "selection_document", path)
                    for path in _CURRENT_RUNTIME_SELECTION_DOCUMENTS),
            ))
            continue
        source = initial[module]
        environment = _path_environment(source["relative"], source["tree"])
        assignments = _assignments(source["tree"])
        if "DEFAULT_REGISTRY" not in assignments:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent dynamic resolver lacks a registry")
        registry = _normalized_existing(
            repo, _path_expression(
                assignments["DEFAULT_REGISTRY"], environment))
        schema_node = assignments.get("SCHEMA_RELATIVE_PATH")
        if schema_node is None:
            schema_node = assignments.get("SCHEMA_PATH")
        schema = _normalized_existing(
            repo, _path_expression(schema_node, environment))
        if registry is None or schema is None:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent dynamic resolver paths are not mechanical")
        rows.append((module, "registry_document", registry))
        rows.append((module, "registry_schema", schema))
    return sorted(rows)


def _strict_json_file(repo, relative):
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        return json.loads(
            raw.decode("utf-8"), object_pairs_hook=_object,
            parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent registry is not strict JSON") from exc


def _current_selected_entrypoint_roots(repo, registry):
    selections = {}
    for path in _CURRENT_RUNTIME_SELECTION_DOCUMENTS:
        raw = open(_repo_file(repo, path), "rb").read()
        document = _strict_json_file(repo, path)
        canonical = json.dumps(
            document, ensure_ascii=True, sort_keys=True,
            separators=(",", ":")).encode("utf-8")
        if raw != canonical + b"\n":
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent current Runtime selection is not canonical")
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
            selected = (
                descriptor["implementation_id"],
                descriptor["component"]["entrypoint"])
            prior = selections.get(key)
            if prior is not None and prior != selected:
                raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                    "independent current Runtime selections disagree")
            selections[key] = selected
    if len(selections) != 10:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent current Runtime selection set changed")

    implementations = {
        row["implementation_id"]: row
        for row in registry["scoped_component_implementations"]}
    scopes = {
        (row["role"], row["scope"]): row["implementation_id"]
        for row in registry["scope_index"]}
    roots = set()
    for key, (implementation_id, selected_entrypoint) in selections.items():
        if scopes.get(key) != implementation_id:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent current scope index differs from Runtime")
        component = implementations[implementation_id]["component"]
        if component["entrypoint"] != selected_entrypoint:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent current entrypoint differs from Runtime")
        module = selected_entrypoint["module"]
        if _module_path(repo, module) is None:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent current entrypoint is not repository-local")
        roots.add(module)
    return roots


def _entrypoint_roots(repo, registry_rows):
    roots = set()
    for _module, role, path in registry_rows:
        if role != "registry_document":
            continue
        document = _strict_json_file(repo, path)
        if path == _CURRENT_COMPONENT_REGISTRY:
            roots.update(_current_selected_entrypoint_roots(repo, document))
            continue

        def walk(value):
            if isinstance(value, dict):
                entrypoint = value.get("entrypoint")
                if isinstance(entrypoint, dict):
                    module = entrypoint.get("module")
                    callable_name = entrypoint.get("callable")
                    if isinstance(module, str) and isinstance(
                            callable_name, str):
                        if _module_path(repo, module) is None:
                            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                                "independent entrypoint is not repository-local")
                        roots.add(module)
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(document)
    if not roots:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent registries declare no entrypoint roots")
    return sorted(roots)


def _dependency_rule_maps(repo):
    rules = []
    prototype = os.path.join(repo, "prototype")
    for name in sorted(os.listdir(prototype)):
        if not _RULE_SOURCE.fullmatch(name):
            continue
        relative = "prototype/" + name
        raw = open(_repo_file(repo, relative), "rb").read()
        try:
            tree = ast.parse(raw, filename=relative)
        except SyntaxError as exc:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "independent dependency-rule source is invalid") from exc
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            targets = {
                target.id for target in node.targets
                if isinstance(target, ast.Name)} & _DATA_MAP_NAMES
            if not targets:
                continue
            if not isinstance(node.value, ast.Call) or not node.value.args:
                raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                    "independent dependency-rule map is not literal")
            try:
                mapping = ast.literal_eval(node.value.args[0])
            except (TypeError, ValueError, SyntaxError) as exc:
                raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                    "independent dependency-rule map cannot be read") from exc
            if not isinstance(mapping, dict):
                raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                    "independent dependency-rule map changed type")
            for map_name in sorted(targets):
                rules.append((relative, map_name, mapping))
    if not rules:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent dependency-rule inventory is empty")
    return rules


def reconstruct_inventory(repo):
    """Independently derive the fixed registered/path-reference universe."""
    initial = _project_modules(repo, (_COMPILER_SEED,))
    registry_rows = _dynamic_registry_rows(repo, initial)
    roots = _entrypoint_roots(repo, registry_rows)
    expanded = _project_modules(repo, (_COMPILER_SEED, *roots))
    modules = set(expanded)

    registered_reasons = {
        "requirements.txt": {"fixed_python_environment_lock"}}
    for module in sorted(expanded):
        relative = expanded[module]["relative"]
        registered_reasons.setdefault(relative, set()).add(
            "static_or_registered_entrypoint_module:" + module)
    for module, role, path in registry_rows:
        registered_reasons.setdefault(path, set()).add(
            "dynamic_resolver_%s:%s" % (role, module))
    for rule_source, map_name, mapping in _dependency_rule_maps(repo):
        for module in sorted(modules):
            paths = mapping.get(module, ())
            if (
                    not isinstance(paths, tuple) or
                    any(not isinstance(path, str) for path in paths)):
                raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                    "independent dependency-rule row changed shape")
            for path in paths:
                _repo_file(repo, path)
                registered_reasons.setdefault(path, set()).add(
                    "registered_data_dependency:%s:%s:%s" % (
                        rule_source, map_name, module))

    reference_reasons = {}
    for module in sorted(expanded):
        source = expanded[module]
        environment = _path_environment(source["relative"], source["tree"])
        for node in ast.walk(source["tree"]):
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
                        ("/" in value or posixpath.splitext(value)[1] in {
                            ".json", ".jl", ".toml", ".txt"})):
                    candidates.append((value, "literal"))
            for value, syntax_kind in candidates:
                path = _normalized_existing(repo, value)
                if path is not None:
                    reference_reasons.setdefault(path, set()).add(
                        "%s:%d:%s" % (
                            module, getattr(node, "lineno", 0), syntax_kind))

    rows = []
    for path in sorted(set(registered_reasons) | set(reference_reasons)):
        raw = open(_repo_file(repo, path), "rb").read()
        rows.append({
            "logical_path": path,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "byte_count": len(raw),
            "registered_dependency_projection": path in registered_reasons,
            "mechanical_source_path_reference": path in reference_reasons,
            "registered_reasons": sorted(registered_reasons.get(path, ())),
            "source_reference_reasons": sorted(
                reference_reasons.get(path, ())),
        })
    return {
        "compiler_seed_module_count": len(initial),
        "dynamic_resolver_module_count": len({
            row[0] for row in registry_rows}),
        "registered_entrypoint_root_count": len(roots),
        "expanded_module_count": len(expanded),
        "rows": rows,
    }


def replay(raw, *, repo):
    document, _canonical = _loads(raw)
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "envelope_version", "envelope_id", "body"} or
            document.get("schema") != SCHEMA or
            document.get("envelope_version") != VERSION or
            not isinstance(document.get("body"), dict)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope top-level contract changed")
    body = document["body"]
    expected_id = PREFIX + hashlib.sha256(json.dumps(
        body, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()
    if document["envelope_id"] != expected_id:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope content identity changed")
    if (
            body.get("authority") != AUTHORITY or
            body.get("every_current_registered_or_mechanical_path_exact_byte_bound")
            is not True or
            body.get("all_old_unclassified_reference_bytes_retained") is not
            True or
            body.get("repository_byte_envelope_is_execution_allowlist") is not
            False or
            body.get("co_present_bytes_grant_authority") is not False or
            body.get("independent_inventory_reconstruction_scope") !=
            "fixed_registered_dependency_plus_mechanical_existing_path_"
            "repository_universe_only" or
            body.get("independent_inventory_reconstruction_complete") is not
            True or
            body.get("exact_source_byte_closure_complete") is not False or
            any(body.get(field) is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope changed its no-authority boundary")

    rows = body.get("files")
    if not isinstance(rows, list) or not rows:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope has no file rows")
    expected_row_keys = {
        "logical_path", "sha256", "byte_count",
        "registered_dependency_projection",
        "mechanical_source_path_reference", "registered_reasons",
        "source_reference_reasons", "execution_evidence",
    }
    paths = []
    total = 0
    evidence_by_path = {}
    registered = set()
    referenced = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != expected_row_keys:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope file row changed shape")
        path = row["logical_path"]
        digest = row["sha256"]
        count = row["byte_count"]
        if (
                not isinstance(digest, str) or not _SHA256.fullmatch(digest) or
                isinstance(count, bool) or not isinstance(count, int) or
                count < 0 or
                not isinstance(
                    row["registered_dependency_projection"], bool) or
                not isinstance(
                    row["mechanical_source_path_reference"], bool) or
                not (
                    row["registered_dependency_projection"] or
                    row["mechanical_source_path_reference"])):
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope file row is invalid")
        _exact_sorted_strings(row["registered_reasons"], "registered reasons")
        _exact_sorted_strings(
            row["source_reference_reasons"], "source-reference reasons")
        if (
                bool(row["registered_reasons"]) !=
                row["registered_dependency_projection"] or
                bool(row["source_reference_reasons"]) !=
                row["mechanical_source_path_reference"]):
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope reasons disagree with projection roles")
        evidence = _exact_sorted_strings(
            row["execution_evidence"], "execution evidence")
        actual = open(_repo_file(repo, path), "rb").read()
        if len(actual) != count or hashlib.sha256(actual).hexdigest() != digest:
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope file bytes changed")
        paths.append(path)
        total += count
        evidence_by_path[path] = set(evidence)
        if row["registered_dependency_projection"]:
            registered.add(path)
        if row["mechanical_source_path_reference"]:
            referenced.add(path)
    if paths != sorted(set(paths)):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope paths are not sorted and unique")
    if body.get("file_count") != len(rows) or body.get(
            "total_byte_count") != total:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope file accounting changed")
    if body.get("file_set_sha256") != hashlib.sha256(json.dumps(
            rows, ensure_ascii=True, sort_keys=True,
            separators=(",", ":")).encode("utf-8")).hexdigest():
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope file-set digest changed")

    partitions = body.get("projection_partitions")
    if not isinstance(partitions, dict):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope projection partitions are absent")
    projection_expected = (
        ("registered_only", "registered_only_count", registered - referenced),
        ("mechanical_reference_only", "mechanical_reference_only_count",
         referenced - registered),
        ("registered_and_mechanical_reference",
         "registered_and_mechanical_reference_count", registered & referenced),
    )
    for list_key, count_key, expected in projection_expected:
        values = _exact_sorted_strings(partitions.get(list_key), list_key)
        if values != sorted(expected) or partitions.get(count_key) != len(values):
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope projection partition changed")

    execution = body.get("execution_evidence_partitions")
    if not isinstance(execution, dict):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "repository envelope execution partitions are absent")
    for list_key, count_key, evidence_name in _EXECUTION_PARTITIONS:
        values = _exact_sorted_strings(execution.get(list_key), list_key)
        if (
                execution.get(count_key) != len(values) or
                not set(values).issubset(evidence_by_path) or
                set(values) != {
                    path for path, evidence in evidence_by_path.items()
                    if evidence_name in evidence}):
            raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
                "repository envelope execution partition changed")

    inventory = reconstruct_inventory(repo)
    # The current callback selector is resolved against the ten exact
    # role/scope bindings carried by the flat base and CR-1 Runtime documents.
    # The full current registry remains byte-bound, but its unrelated matrix
    # descriptors are not promoted to executed roots by mere co-presence.
    if (
            inventory["compiler_seed_module_count"] != 72 or
            inventory["dynamic_resolver_module_count"] != 1 or
            inventory["registered_entrypoint_root_count"] != 3 or
            inventory["expanded_module_count"] != 72):
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent semantic inventory boundary changed")
    projected_rows = [{
        key: row[key] for key in (
            "logical_path", "sha256", "byte_count",
            "registered_dependency_projection",
            "mechanical_source_path_reference", "registered_reasons",
            "source_reference_reasons")
    } for row in rows]
    if inventory["rows"] != projected_rows:
        raise ScalarA1ReleaseRepositoryByteEnvelopeIndependentRejected(
            "independent repository inventory differs from the envelope")
    return {
        "envelope_id": document["envelope_id"],
        "file_count": len(rows),
        "total_byte_count": total,
        "exact_named_bytes_replayed": True,
        "partition_accounting_replayed": True,
        "independent_inventory_reconstruction_complete": True,
        "release_authority": False,
    }
