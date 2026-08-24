"""Context-sensitive Python import audit for the ADR-0043 scalar/A1 unit.

The older static boundary intentionally over-approximates every lexical import
as module-initialization influence.  That is safe for discovery but is not an
exact execution claim: an import in an unreached function body is different
from an import executed while a selected module initializes.  This audit
classifies every import in the fixed 119-module compiler universe using the
current positive callback-body graph, then derives the selected local import
closure without executing repository code.

Conditional module imports are conservatively included.  Function-local
imports are selected only for positively reached callables; imports in other
functions remain explicit unresolved-dispatch obligations.  Definition-time
calls are included only when Python import semantics execute them.  Calls
under an exact ``if __name__ == "__main__"`` guard are recorded as a separate
script-entrypoint capability and never promoted into import initialization.
Receiver protocols, data-driven dynamic imports, native/non-Python execution,
and package-byte provenance are not inferred.  No authority is granted.
"""

import ast
import hashlib
import json
import os
import sys

import jsonschema

import scalar_a1_release_callback_reachability_audit as CALLBACK_REACH
import scalar_a1_release_dependency_gap_audit as GAP


SCHEMA = "scalar-a1-release-python-import-context-audit@v1-candidate"
AUDIT_VERSION = (
    "autotqft-scalar-a1-release-python-import-context@candidate-1")
AUDIT_PREFIX = "scalar-a1-release-python-import-context-sha256-"
AUTHORITY = (
    "python_import_context_audit_only_no_execution_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_python_import_context_audit_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = GAP._FALSE_AUTHORITY_FIELDS
_CONTROL_NODES = (
    ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With,
    ast.AsyncWith, ast.Match,
)


class ScalarA1ReleasePythonImportContextRejected(ValueError):
    """The context-sensitive Python import audit failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _repo_file(repo, relative):
    try:
        return GAP._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import audit names an invalid repository file") from exc


def _module_tree(repo, module):
    relative = GAP.BOUNDARY._local_module_path(repo, module)
    if relative is None:
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import audit names a nonlocal selected module")
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        tree = ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import audit source is not valid Python") from exc
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    return relative, raw, tree, parents


def _direct_child_under(node, ancestor, parents):
    child = node
    while parents.get(child) is not ancestor:
        child = parents.get(child)
        if child is None:
            raise ScalarA1ReleasePythonImportContextRejected(
                "definition-time call lost its lexical ancestor")
    return child


def _main_guard_truth_during_import(test):
    """Return an exact main-guard truth value for ordinary module import."""
    if (
            not isinstance(test, ast.Compare) or
            len(test.ops) != 1 or len(test.comparators) != 1 or
            not isinstance(test.ops[0], (ast.Eq, ast.NotEq))):
        return None
    left = test.left
    right = test.comparators[0]
    exact_main_comparison = (
        isinstance(left, ast.Name) and left.id == "__name__" and
        isinstance(right, ast.Constant) and right.value == "__main__") or (
        isinstance(right, ast.Name) and right.id == "__name__" and
        isinstance(left, ast.Constant) and left.value == "__main__")
    if not exact_main_comparison:
        return None
    # The selected bootstrap imports registered modules; it does not execute
    # any repository module as the Python script root.
    return isinstance(test.ops[0], ast.NotEq)


def _selected_during_module_import(node, parents):
    parent = parents.get(node)
    while parent is not None:
        if isinstance(parent, ast.If):
            truth = _main_guard_truth_during_import(parent.test)
            if truth is not None:
                branch_child = _direct_child_under(node, parent, parents)
                if branch_child in parent.body and not truth:
                    return False
                if branch_child in parent.orelse and truth:
                    return False
        parent = parents.get(parent)
    return True


def _site_context(module, node, parents, reached_callables):
    callable_line = None
    class_line = None
    conditional = False
    parent = parents.get(node)
    while parent is not None:
        if isinstance(parent, _CONTROL_NODES):
            conditional = True
        if (
                callable_line is None and
                isinstance(parent, (
                    ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))):
            callable_line = parent.lineno
        if class_line is None and isinstance(parent, ast.ClassDef):
            class_line = parent.lineno
        parent = parents.get(parent)
    if not _selected_during_module_import(node, parents):
        return (
            "script_entrypoint_not_selected", callable_line, class_line,
            True, False)
    if callable_line is not None:
        selected = (module, callable_line) in reached_callables
        return (
            "reached_callable_body" if selected else
            "not_positively_reached_callable_body",
            callable_line, class_line, conditional, selected)
    if class_line is not None:
        return (
            "module_initialization_class_body", None, class_line,
            conditional, True)
    return (
        "conditional_module_initialization" if conditional else
        "unconditional_module_initialization",
        None, None, conditional, True)


def _import_targets(node):
    if isinstance(node, ast.Import):
        return tuple(alias.name for alias in node.names), 0
    if isinstance(node, ast.ImportFrom):
        if node.level:
            return (), node.level
        return ((node.module,) if node.module else ()), 0
    return (), 0


def _module_import_sites(repo, module, reached_callables):
    relative, raw, tree, parents = _module_tree(repo, module)
    rows = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        targets, relative_level = _import_targets(node)
        context, callable_line, class_line, conditional, selected = (
            _site_context(module, node, parents, reached_callables))
        if relative_level:
            rows.append({
                "importer_module": module,
                "importer_logical_path": relative,
                "line": node.lineno,
                "column": node.col_offset,
                "target_module": None,
                "relative_import_level": relative_level,
                "repository_local": False,
                "context": context,
                "enclosing_callable_first_line": callable_line,
                "enclosing_class_first_line": class_line,
                "conditional": conditional,
                "selected_by_positive_graph": selected,
            })
            continue
        for target in targets:
            local = GAP.BOUNDARY._local_module_path(repo, target) is not None
            rows.append({
                "importer_module": module,
                "importer_logical_path": relative,
                "line": node.lineno,
                "column": node.col_offset,
                "target_module": target,
                "relative_import_level": 0,
                "repository_local": local,
                "context": context,
                "enclosing_callable_first_line": callable_line,
                "enclosing_class_first_line": class_line,
                "conditional": conditional,
                "selected_by_positive_graph": selected,
            })
    rows.sort(key=lambda row: (
        row["importer_module"], row["line"], row["column"],
        row["target_module"] or "", row["relative_import_level"]))
    return {
        "module": module,
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "sites": rows,
    }


def _selected_local_closure(module_rows, seed_modules):
    pending = list(sorted(seed_modules))
    selected = set()
    edges = set()
    while pending:
        module = pending.pop()
        if module in selected:
            continue
        if module not in module_rows:
            raise ScalarA1ReleasePythonImportContextRejected(
                "selected Python import target escaped the 119-module universe")
        selected.add(module)
        for row in module_rows[module]["sites"]:
            if (
                    not row["selected_by_positive_graph"] or
                    not row["repository_local"]):
                continue
            target = row["target_module"]
            edges.add((
                module, target, row["line"], row["column"], row["context"]))
            if target not in selected:
                pending.append(target)
    return selected, edges


def _module_initialization_call_context(call, syntax):
    parents = syntax["parents"]
    if not _selected_during_module_import(call, parents):
        return "script_entrypoint_not_selected"
    callables = []
    parent = parents.get(call)
    while parent is not None:
        if isinstance(parent, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            callables.append(parent)
        parent = parents.get(parent)
    if not callables:
        return "module_initialization_expression"
    inner = callables[0]
    child = _direct_child_under(call, inner, parents)
    in_body = (
        isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef)) and
        child in inner.body)
    if isinstance(inner, ast.Lambda):
        in_body = child is inner.body
    if not in_body and len(callables) == 1:
        return "module_initialization_callable_definition"
    return None


def _resolve_module_initialization_call(module, function, syntax):
    source = syntax[module]
    if isinstance(function, ast.Name):
        if function.id in source["top_functions"]:
            return ((module, source["top_functions"][function.id].lineno),)
        imported = source["imports"].get(function.id)
        if imported and imported[0] == "symbol":
            target_module, target_name = imported[1:]
            target = syntax.get(target_module)
            if target and target_name in target["top_functions"]:
                return ((
                    target_module,
                    target["top_functions"][target_name].lineno),)
        return ()
    chain = CALLBACK_REACH._name_attribute_chain(function)
    if len(chain) < 2:
        return ()
    imported = source["imports"].get(chain[0])
    if imported is None or imported[0] != "module":
        return ()
    target_module = imported[1]
    for attribute in chain[1:-1]:
        target = syntax.get(target_module)
        if target is None:
            return ()
        forwarded = target["imports"].get(attribute)
        if forwarded is None or forwarded[0] != "module":
            return ()
        target_module = forwarded[1]
    target = syntax.get(target_module)
    if target and chain[-1] in target["top_functions"]:
        return ((target_module, target["top_functions"][chain[-1]].lineno),)
    return ()


def _module_initialization_projection(repo, syntax, selected_modules):
    call_rows = []
    script_rows = []
    seeds = set()
    script_seeds = set()
    direct_site_count = 0
    script_direct_site_count = 0
    for module in sorted(selected_modules):
        for call in (
                node for node in ast.walk(syntax[module]["tree"])
                if isinstance(node, ast.Call)):
            context = _module_initialization_call_context(
                call, syntax[module])
            if context is None:
                continue
            targets = _resolve_module_initialization_call(
                module, call.func, syntax)
            selected = context != "script_entrypoint_not_selected"
            if targets and selected:
                direct_site_count += 1
                seeds.update(targets)
            elif targets:
                script_direct_site_count += 1
                script_seeds.update(targets)
            row = {
                "module": module,
                "line": call.lineno,
                "column": call.col_offset,
                "call_expression": CALLBACK_REACH._call_label(call.func),
                "context": context,
                "repository_direct_targets": [{
                    "module": target[0],
                    "first_line": target[1],
                } for target in sorted(targets)],
                "repository_direct_target_resolved": bool(targets),
                "selected_by_import_initialization": selected,
            }
            (call_rows if selected else script_rows).append(row)
    call_rows.sort(key=lambda row: (
        row["module"], row["line"], row["column"],
        row["call_expression"]))
    script_rows.sort(key=lambda row: (
        row["module"], row["line"], row["column"],
        row["call_expression"]))
    selected_projection = _callable_projection(repo, syntax, seeds)
    script_projection = _callable_projection(repo, syntax, script_seeds)
    return {
        "module_initialization_call_sites": call_rows,
        "module_initialization_call_site_count": len(call_rows),
        "script_entrypoint_not_selected_call_sites": script_rows,
        "script_entrypoint_not_selected_call_site_count": len(script_rows),
        "classified_definition_import_or_script_call_site_count": (
            len(call_rows) + len(script_rows)),
        "selected_module_loading_mode": "python_import_not_script_execution",
        "repository_direct_call_site_count": direct_site_count,
        "repository_direct_callable_seeds": [{
            "module": row[0],
            "first_line": row[1],
        } for row in sorted(seeds)],
        "repository_direct_callable_seed_count": len(seeds),
        **selected_projection,
        "script_entrypoint_execution": {
            "entrypoint_universe": (
                "exact_main_guards_within_selected_local_modules_only"),
            "selected_execution": False,
            "import_initialization_influence": False,
            "separate_capability": True,
            "scientific_authority": False,
            "release_authority": False,
            "repository_direct_call_site_count": script_direct_site_count,
            "repository_direct_callable_seeds": [{
                "module": row[0],
                "first_line": row[1],
            } for row in sorted(script_seeds)],
            "repository_direct_callable_seed_count": len(script_seeds),
            **script_projection,
            "complete_repository_script_entrypoint_census": False,
        },
        "all_definition_time_dispatch_resolved": False,
    }


def _callable_projection(repo, syntax, seeds):
    contextual = CALLBACK_REACH._contextual_callable_reachability(
        syntax, sorted(seeds))
    unresolved_context_sites = sum(
        "unresolved" in outcomes
        for outcomes in contextual["site_outcomes"].values())
    reached = set(contextual["reached"])
    fixed_reads = CALLBACK_REACH._interprocedural_fixed_file_reads(
        repo, syntax, sorted(reached))
    interesting_calls = []
    for module, line in sorted(reached):
        node = syntax[module]["nodes_by_line"][line]
        for child in CALLBACK_REACH._function_children(node):
            if not isinstance(child, ast.Call):
                continue
            label = CALLBACK_REACH._call_label(child.func)
            if label not in CALLBACK_REACH._INTERESTING_CALLS:
                continue
            interesting_calls.append({
                "caller_module": module,
                "caller_first_line": line,
                "call_line": child.lineno,
                "call_column": child.col_offset,
                "call_kind": label,
            })
    interesting_calls.sort(key=lambda row: (
        row["caller_module"], row["caller_first_line"], row["call_line"],
        row["call_column"], row["call_kind"]))
    subprocess_calls = [
        row for row in interesting_calls
        if row["call_kind"] in {"subprocess.run", "subprocess.Popen"}]
    return {
        "reachable_functions": [{
            "module": row[0],
            "first_line": row[1],
        } for row in sorted(reached)],
        "reachable_function_count": len(reached),
        "reachable_source_module_count": len({row[0] for row in reached}),
        "fixed_callable_context_count": len(contextual["contexts"]),
        "resolved_call_edge_count": len(contextual["edge_modes"]),
        "unresolved_context_call_site_count": unresolved_context_sites,
        "interesting_execution_calls": interesting_calls,
        "interesting_execution_call_count": len(interesting_calls),
        "subprocess_calls": subprocess_calls,
        "subprocess_call_count": len(subprocess_calls),
        "fixed_file_reads": fixed_reads["file_reads"],
        "fixed_file_read_path_count": len({
            row["fixed_repository_path"]
            for row in fixed_reads["file_reads"]}),
        "fixed_path_context_count": fixed_reads["path_context_count"],
    }


def _path_use_role(node, parents):
    call_label = None
    callable_node = None
    definition_argument = False
    parent = parents.get(node)
    while parent is not None:
        if call_label is None and isinstance(parent, ast.Call):
            call_label = CALLBACK_REACH._call_label(parent.func)
        if isinstance(parent, ast.arguments):
            definition_argument = True
        if isinstance(parent, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            callable_node = parent
            break
        parent = parents.get(parent)
    if definition_argument:
        role = "callable_default_path_name_binding"
        operation = "none_path_binding_only"
    elif call_label == "open":
        role = "direct_python_file_access_path_argument"
        operation = "direct_file_access_if_callable_executes"
    elif call_label in {
            "subprocess.run", "subprocess.Popen", "_run", "_run_json"}:
        role = "non_python_command_path_argument"
        operation = "non_python_execution_if_callable_executes"
    elif call_label is not None:
        role = "other_call_path_argument"
        operation = "callee_dependent_target_byte_influence_unresolved"
    else:
        role = "path_name_load"
        operation = "target_byte_influence_unresolved"
    return callable_node, call_label, role, operation


def _residual_path_roles(
        repo, syntax, selected_modules, positive_callables,
        script_callables, script_fixed_paths, residual_paths,
        unclassified_rows):
    """Account for every residual fixed path without inferring dormancy.

    A module-level path constant is evaluated while the module initializes,
    but that only constructs a path string.  The target file's bytes influence
    selected execution only when a positively reached consumer reads or
    executes the target.  This census records both facts separately.
    """
    evidence = {
        row["logical_path"]: row for row in unclassified_rows}
    rows = []
    for path in residual_paths:
        declarations = []
        uses = []
        # Residual paths are drawn from the complete registered compiler
        # universe, not only the positive execution subgraph.  A dormant
        # module can still contribute a mechanically observed path literal;
        # retain its declaration/use evidence while the per-use flags below
        # continue to record that it was not selected for execution.
        for module in sorted(syntax):
            source = syntax[module]
            names = {
                name for name, value in source["path_environment"].items()
                if GAP._normalized_existing_path(repo, value) == path}
            if not names:
                continue
            for assignment in source["tree"].body:
                if not isinstance(assignment, ast.Assign):
                    continue
                for target in assignment.targets:
                    if isinstance(target, ast.Name) and target.id in names:
                        declarations.append({
                            "module": module,
                            "logical_path": source["relative"],
                            "constant_name": target.id,
                            "definition_line": assignment.lineno,
                            "module_initialization_constructs_path_name": True,
                            "module_initialization_reads_target_bytes": False,
                        })
            for node in ast.walk(source["tree"]):
                if not (
                        isinstance(node, ast.Name) and
                        isinstance(node.ctx, ast.Load) and
                        node.id in names):
                    continue
                callable_node, call_label, role, operation = _path_use_role(
                    node, source["parents"])
                key = None if callable_node is None else (
                    module, callable_node.lineno)
                selected = key in positive_callables if key else True
                script_selected = (
                    key in script_callables if key else False)
                uses.append({
                    "module": module,
                    "constant_name": node.id,
                    "use_line": node.lineno,
                    "use_column": node.col_offset,
                    "enclosing_callable": (
                        None if callable_node is None else
                        getattr(callable_node, "name", "<lambda>")),
                    "enclosing_callable_first_line": (
                        None if callable_node is None else
                        callable_node.lineno),
                    "call_expression": call_label,
                    "syntactic_role": role,
                    "target_operation": operation,
                    "selected_by_combined_positive_callable_graph": selected,
                    "selected_by_script_entrypoint_callable_graph":
                        script_selected,
                    "absence_from_positive_graph_proves_nonreachability":
                        False,
                })
        if not declarations or not uses or path not in evidence:
            raise ScalarA1ReleasePythonImportContextRejected(
                "residual path lacks exact declaration/use accounting")
        declarations.sort(key=lambda row: (
            row["module"], row["definition_line"], row["constant_name"]))
        uses.sort(key=lambda row: (
            row["module"], row["use_line"], row["use_column"],
            row["constant_name"]))
        selected_nonbinding_uses = [
            row for row in uses
            if (
                row["selected_by_combined_positive_callable_graph"] and
                row["target_operation"] != "none_path_binding_only")]
        script_nonbinding_uses = [
            row for row in uses
            if (
                row["selected_by_script_entrypoint_callable_graph"] and
                row["target_operation"] != "none_path_binding_only")]
        source = evidence[path]
        rows.append({
            "target_logical_path": path,
            "target_sha256": source["sha256"],
            "target_byte_count": source["byte_count"],
            "source_projection_reasons": source["reasons"],
            "path_declarations": declarations,
            "path_uses": uses,
            "path_use_count": len(uses),
            "selected_nonbinding_path_use_count": len(
                selected_nonbinding_uses),
            "target_byte_influence_established_by_positive_graph": False,
            "script_entrypoint_nonbinding_path_use_count": len(
                script_nonbinding_uses),
            "target_byte_influence_established_by_script_entrypoint_graph":
                path in script_fixed_paths,
            "positive_nonreachability_established": False,
            "disposition": (
                "separate_script_entrypoint_target_read_not_selected_"
                "import_execution" if path in script_fixed_paths else
                "target_bytes_not_in_positive_graph_nonreachability_"
                "not_established"),
        })
    return rows


def _unresolved_external_python_call_obligations(
        repo, syntax, callback_graph):
    """Associate unresolved external calls with exact lexical imports only.

    This does not assert that the imported runtime object has the named
    identity.  Import substitution, package/runtime bytes, native dispatch,
    argument protocols, and the call result all remain environment
    obligations.
    """
    sites = []
    summaries = {}
    for row in callback_graph["unresolved_call_sites"]:
        if row["classification"] != (
                "external_python_module_or_symbol_dispatch_unresolved"):
            continue
        module = row["caller_module"]
        caller_line = row["caller_first_line"]
        node = syntax[module]["nodes_by_line"][caller_line]
        calls = [
            child for child in CALLBACK_REACH._function_children(node)
            if (
                isinstance(child, ast.Call) and
                child.lineno == row["call_line"] and
                child.col_offset == row["call_column"] and
                CALLBACK_REACH._call_label(child.func) ==
                    row["call_expression"])]
        if len(calls) != 1:
            raise ScalarA1ReleasePythonImportContextRejected(
                "external Python call lacks one exact source location")
        call = calls[0]
        chain = CALLBACK_REACH._name_attribute_chain(call.func)
        root = CALLBACK_REACH._call_root_name(call.func)
        imports = dict(syntax[module]["imports"])
        imports.update(syntax[module]["local_imports"][caller_line])
        binding = imports.get(root)
        if not chain or chain[0] != root or binding is None:
            raise ScalarA1ReleasePythonImportContextRejected(
                "external Python call lacks its lexical import association")
        binding_kind = binding[0]
        imported_module = binding[1]
        imported_symbol = binding[2] if binding_kind == "symbol" else None
        if (
                binding_kind not in {"module", "symbol"} or
                imported_module in syntax or
                GAP.BOUNDARY._local_module_path(repo, imported_module) is not
                    None):
            raise ScalarA1ReleasePythonImportContextRejected(
                "external Python call maps to a repository-local target")
        top_level_package = imported_module.split(".", 1)[0]
        stdlib = top_level_package in set(
            getattr(sys, "stdlib_module_names", ()))
        accessed_attributes = list(chain[1:])
        site = {
            **row,
            "lexical_import_binding_kind": binding_kind,
            "lexically_imported_module": imported_module,
            "lexically_imported_symbol": imported_symbol,
            "accessed_attribute_path": accessed_attributes,
            "top_level_package": top_level_package,
            "stdlib_in_audit_interpreter": stdlib,
            "repository_local_target_absent_under_current_repo_map": True,
            "runtime_target_identity_established": False,
            "external_environment_bytes_bound": False,
        }
        sites.append(site)
        key = (binding_kind, imported_module, imported_symbol or "")
        summary = summaries.setdefault(key, {
            "lexical_import_binding_kind": binding_kind,
            "lexically_imported_module": imported_module,
            "lexically_imported_symbol": imported_symbol,
            "top_level_package": top_level_package,
            "stdlib_in_audit_interpreter": stdlib,
            "accessed_attribute_paths": set(),
            "call_site_count": 0,
            "runtime_target_identity_established": False,
            "external_environment_bytes_bound": False,
        })
        summary["accessed_attribute_paths"].add(tuple(accessed_attributes))
        summary["call_site_count"] += 1
    sites.sort(key=lambda row: (
        row["caller_module"], row["caller_first_line"], row["call_line"],
        row["call_column"], row["call_expression"]))
    association_rows = []
    for key in sorted(summaries):
        summary = summaries[key]
        association_rows.append({
            **summary,
            "accessed_attribute_paths": [
                list(path) for path in sorted(
                    summary["accessed_attribute_paths"])],
        })
    if (
            len(sites) != sum(
                row["call_site_count"] for row in association_rows) or
            not sites):
        raise ScalarA1ReleasePythonImportContextRejected(
            "external Python call accounting is not exact")
    return {
        "call_sites": sites,
        "call_site_count": len(sites),
        "lexical_import_associations": association_rows,
        "lexical_import_association_count": len(association_rows),
        "stdlib_in_audit_interpreter_call_site_count": sum(
            row["stdlib_in_audit_interpreter"] for row in sites),
        "nonstdlib_in_audit_interpreter_call_site_count": sum(
            not row["stdlib_in_audit_interpreter"] for row in sites),
        "every_site_has_repository_nonlocal_lexical_import_association": True,
        "runtime_target_identity_established": False,
        "external_environment_byte_closure_complete": False,
    }


def expected_document(*, repo=REPO):
    gap = GAP.expected_document(repo=repo)
    callback = CALLBACK_REACH.expected_document(repo=repo)
    callback_graph = callback["body"]["conservative_direct_call_graph"]
    callback_reached_callables = {
        (row["module"], row["first_line"])
        for row in callback_graph["reachable_functions"]}
    registered_modules = {
        row["module"] for row in gap["body"][
            "registered_dynamic_resolution"]["expanded_modules"]}
    syntax = {
        module: CALLBACK_REACH._module_syntax(repo, module)
        for module in sorted(registered_modules)}
    semantic_seeds = {
        row["module"] for row in callback_graph["reachable_functions"]} | {
            GAP.BOUNDARY.PROFILE_COMPILER_SEED}
    positive_callables = set(callback_reached_callables)
    prior_state = None
    while True:
        module_rows = {
            module: _module_import_sites(repo, module, positive_callables)
            for module in sorted(registered_modules)}
        selected_modules, selected_edges = _selected_local_closure(
            module_rows, semantic_seeds)
        initialization = _module_initialization_projection(
            repo, syntax, selected_modules)
        expanded_callables = positive_callables | {
            (row["module"], row["first_line"])
            for row in initialization["reachable_functions"]}
        state = (
            frozenset(selected_modules), frozenset(expanded_callables))
        if state == prior_state:
            break
        prior_state = state
        positive_callables = expanded_callables
    if not selected_modules.issubset(registered_modules):
        raise ScalarA1ReleasePythonImportContextRejected(
            "selected Python import closure left its registered universe")

    sites = [
        row for module in sorted(module_rows)
        for row in module_rows[module]["sites"]]
    context_counts = {}
    for row in sites:
        context_counts[row["context"]] = (
            context_counts.get(row["context"], 0) + 1)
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
    external_call_obligations = _unresolved_external_python_call_obligations(
        repo, syntax, callback_graph)
    unselected_local_sites = [
        row for row in sites
        if row["repository_local"] and not row["selected_by_positive_graph"]]
    relative_sites = [row for row in sites if row["relative_import_level"]]

    selected_source_rows = [{
        key: module_rows[module][key]
        for key in ("module", "logical_path", "sha256", "byte_count")
    } for module in sorted(selected_modules)]
    gap_unclassified_paths = {
        row["logical_path"] for row in gap["body"][
            "mechanical_source_path_projection"]["unclassified_references"]}
    callback_fixed_paths = set(callback["body"][
        "fixed_reachable_file_reads"]["paths"])
    callback_path_vocabulary = set(callback["body"][
        "reachable_fixed_path_name_vocabulary"]["paths"])
    initialization_fixed_paths = {
        row["fixed_repository_path"]
        for row in initialization["fixed_file_reads"]}
    script_execution = initialization["script_entrypoint_execution"]
    script_callables = {
        (row["module"], row["first_line"])
        for row in script_execution["reachable_functions"]}
    script_fixed_paths = {
        row["fixed_repository_path"]
        for row in script_execution["fixed_file_reads"]}
    combined_fixed_paths = callback_fixed_paths | initialization_fixed_paths
    initialization_new_old_omissions = sorted(
        (initialization_fixed_paths - callback_fixed_paths) &
        gap_unclassified_paths)
    residual_paths = sorted(
        gap_unclassified_paths - combined_fixed_paths -
        callback_path_vocabulary)
    script_old_omissions = sorted(
        script_fixed_paths & gap_unclassified_paths)
    script_only_old_omissions = sorted(
        set(residual_paths) & script_fixed_paths)
    residual_without_script_reads = sorted(
        set(residual_paths) - script_fixed_paths)
    residual_path_roles = _residual_path_roles(
        repo, syntax, selected_modules, positive_callables,
        script_callables, script_fixed_paths, residual_paths,
        gap["body"]["mechanical_source_path_projection"][
            "unclassified_references"])
    body = {
        "activation": "preimplementation-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "dependency_gap_audit": {
            "audit_id": gap["audit_id"],
            "registered_module_count": len(registered_modules),
        },
        "callback_reachability_audit": {
            "audit_id": callback["audit_id"],
            "reachable_callable_count": len(callback_reached_callables),
            "reachable_source_module_count": callback_graph[
                "reachable_source_module_count"],
            "unresolved_body_dispatch_count": callback_graph[
                "unresolved_call_site_count"],
        },
        "semantic_seed_modules": sorted(semantic_seeds),
        "all_lexical_import_sites": sites,
        "all_lexical_import_site_count": len(sites),
        "import_context_counts": [{
            "context": context,
            "count": context_counts[context],
        } for context in sorted(context_counts)],
        "selected_local_module_sources": selected_source_rows,
        "selected_local_module_count": len(selected_source_rows),
        "selected_local_import_edges": [{
            "importer": row[0],
            "imported": row[1],
            "line": row[2],
            "column": row[3],
            "context": row[4],
        } for row in sorted(selected_edges)],
        "selected_local_import_edge_count": len(selected_edges),
        "selected_external_imports": external_rows,
        "selected_external_import_count": len(external_rows),
        "unresolved_external_python_call_obligations":
            external_call_obligations,
        "unselected_local_function_import_sites": unselected_local_sites,
        "unselected_local_function_import_site_count": len(
            unselected_local_sites),
        "relative_import_sites": relative_sites,
        "relative_import_site_count": len(relative_sites),
        "module_initialization_execution": initialization,
        "combined_positive_callable_count": len(positive_callables),
        "initialization_only_callable_count": len(
            positive_callables - callback_reached_callables),
        "combined_positive_fixed_file_reads": {
            "paths": sorted(combined_fixed_paths),
            "path_count": len(combined_fixed_paths),
            "old_registered_projection_omissions": sorted(
                combined_fixed_paths & gap_unclassified_paths),
            "old_registered_projection_omission_count": len(
                combined_fixed_paths & gap_unclassified_paths),
            "newly_proved_by_initialization":
                initialization_new_old_omissions,
            "newly_proved_by_initialization_count": len(
                initialization_new_old_omissions),
            "separate_script_entrypoint_fixed_read_paths": sorted(
                script_fixed_paths),
            "separate_script_entrypoint_fixed_read_path_count": len(
                script_fixed_paths),
            "separate_script_entrypoint_old_registered_projection_omissions":
                script_old_omissions,
            "separate_script_entrypoint_old_registered_projection_omission_count":
                len(script_old_omissions),
            "residual_after_fixed_reads_and_reached_path_vocabulary":
                residual_paths,
            "residual_path_count": len(residual_paths),
            "residual_read_only_by_separate_script_entrypoint_graph":
                script_only_old_omissions,
            "residual_read_only_by_separate_script_entrypoint_graph_count":
                len(script_only_old_omissions),
            "residual_without_selected_or_script_fixed_read":
                residual_without_script_reads,
            "residual_without_selected_or_script_fixed_read_count": len(
                residual_without_script_reads),
            "residual_path_roles": residual_path_roles,
            "residual_path_role_count": len(residual_path_roles),
        },
        "conditional_selected_imports_included": True,
        "unreached_function_import_proves_nonreachability": False,
        "definition_time_call_graph_complete": False,
        "data_driven_dynamic_import_closure_complete": False,
        "external_python_environment_byte_closure_complete": False,
        "non_python_execution_dependency_closure_complete": False,
        "python_execution_influence_closure_complete": False,
        "exact_source_byte_closure_established": False,
        "activation_blockers": [
            "resolve_remaining_body_dispatch_and_unreached_function_imports",
            "resolve_remaining_definition_and_module_initialization_dispatch",
            "bind_registered_data_driven_dynamic_import_dispatch",
            "bind_exact_external_python_environment_bytes",
            "derive_native_and_non_python_execution_dependencies",
            "independently_reconstruct_python_execution_influence_set",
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
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import context audit has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import context audit failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleasePythonImportContextRejected(
            "Python import context audit differs from exact source syntax")
    return document


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
