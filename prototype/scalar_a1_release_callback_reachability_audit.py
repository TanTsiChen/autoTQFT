"""Conservative callback call-reachability audit for ADR 0043.

The current direct profile-compiler entrypoint and 176 exact callback slots collapse
to a fixed set of Python function definitions.  Starting from those execution
seeds, this audit resolves direct
same-module calls, direct ``from`` imports, and direct module-attribute calls
without executing the callbacks.  A callable-parameter dispatch is separated
from the unresolved set only when every positively resolved incoming call
uses an exact ``None`` value (including an exact ``None`` default) and an
unrebound, dominating ``if parameter is None: return`` guard proves that site
unexecuted.  The proof remains explicitly conditional on the positive graph;
unknown upstream dispatch never becomes a global non-reachability claim.
Every other unresolved dispatch remains listed, so the result is useful
positive influence evidence but is not a complete execution-influence or
non-reachability proof.

Fixed repository file reads reachable through the resolved graph are compared
with the registered dependency projection.  This can prove that some older
table omissions are real dependencies while never declaring the remaining
literals dormant merely because this deliberately incomplete call resolver did
not reach them.  No scientific or release authority is granted.
"""

import ast
import builtins
import hashlib
import json
import os

import jsonschema

import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_current_profile_callback_binding as CALLBACKS


SCHEMA = "scalar-a1-release-callback-reachability-audit@v1-candidate"
AUDIT_VERSION = (
    "autotqft-scalar-a1-release-callback-reachability@candidate-2")
AUDIT_PREFIX = "scalar-a1-release-callback-reachability-sha256-"
AUTHORITY = (
    "conservative_callback_reachability_audit_no_scientific_or_release_"
    "authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_callback_reachability_audit_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = GAP._FALSE_AUTHORITY_FIELDS
_INTERESTING_CALLS = frozenset({
    "open", "subprocess.run", "subprocess.Popen",
    "importlib.import_module", "__import__",
})
_RESOLVED_RUNTIME_LEAF_CLASSIFICATIONS = frozenset({
    "python_builtin_exception_runtime_leaf",
    "repository_exact_module_object_runtime_leaf",
    "repository_plain_dataclass_generated_constructor_runtime_leaf",
    "repository_plain_value_error_runtime_leaf",
})


class ScalarA1ReleaseCallbackReachabilityRejected(ValueError):
    """The conservative callback reachability audit failed closed."""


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
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability names an invalid repository file") \
            from exc


def _module_path(repo, module):
    relative = GAP.BOUNDARY._local_module_path(repo, module)
    if relative is None:
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability names a nonlocal module")
    return relative


def _module_syntax(repo, module):
    relative = _module_path(repo, module)
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        tree = ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability source is not valid Python") from exc
    imports = {}
    top_functions = {}
    top_classes = {}
    top_assignments = set()
    top_assignment_values = {}
    nodes_by_line = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports[alias.asname or alias.name.split(".")[0]] = (
                    "module", alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                for alias in node.names:
                    imports[alias.asname or alias.name] = (
                        "symbol", node.module, alias.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_functions[node.name] = node
        elif isinstance(node, ast.ClassDef):
            top_classes[node.name] = node
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    top_assignments.add(target.id)
                    top_assignment_values.setdefault(
                        target.id, []).append(node.value)
        elif (
                isinstance(node, ast.AnnAssign) and
                isinstance(node.target, ast.Name)):
            top_assignments.add(node.target.id)
            if node.value is not None:
                top_assignment_values.setdefault(
                    node.target.id, []).append(node.value)
    for node in ast.walk(tree):
        if isinstance(node, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            key = node.lineno
            if key in nodes_by_line:
                raise ScalarA1ReleaseCallbackReachabilityRejected(
                    "two callback-callable nodes share one source line")
            nodes_by_line[key] = node
    local_functions = {}
    for line, node in nodes_by_line.items():
        bindings = {}
        pending = _callable_body_roots(node)
        while pending:
            child = pending.pop()
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                bindings.setdefault(child.name, []).append(child)
                continue
            if isinstance(child, ast.Lambda):
                continue
            if (
                    isinstance(child, ast.Assign) and
                    isinstance(child.value, ast.Lambda)):
                names = [
                    target.id for target in child.targets
                    if isinstance(target, ast.Name)]
                for name in names:
                    bindings.setdefault(name, []).append(child.value)
                continue
            pending.extend(ast.iter_child_nodes(child))
        local_functions[line] = bindings
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    lexical_functions = {}
    enclosing_parameter_names = {}
    for line, node in nodes_by_line.items():
        enclosing = []
        parent = parents.get(node)
        while parent is not None:
            if isinstance(parent, (
                    ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                enclosing.append(parent)
            parent = parents.get(parent)
        visible = {}
        for scope in [*reversed(enclosing), node]:
            visible.update(local_functions[scope.lineno])
        lexical_functions[line] = visible
        enclosing_parameter_names[line] = sorted({
            parameter
            for scope in enclosing
            for parameter in _callable_parameters(scope)})
    local_imports = {}
    local_assignments = {}
    for line, node in nodes_by_line.items():
        callable_imports = {}
        callable_assignments = {}
        for child in _function_children(node):
            if isinstance(child, ast.Import):
                for alias in child.names:
                    callable_imports[
                        alias.asname or alias.name.split(".")[0]] = (
                            "module", alias.name)
            elif isinstance(child, ast.ImportFrom):
                if child.level == 0 and child.module:
                    for alias in child.names:
                        callable_imports[alias.asname or alias.name] = (
                            "symbol", child.module, alias.name)
            elif isinstance(child, ast.Assign):
                for target in child.targets:
                    if isinstance(target, ast.Name):
                        callable_assignments.setdefault(
                            target.id, []).append(child.value)
            elif (
                    isinstance(child, ast.AnnAssign) and
                    isinstance(child.target, ast.Name) and
                    child.value is not None):
                callable_assignments.setdefault(
                    child.target.id, []).append(child.value)
        local_imports[line] = callable_imports
        local_assignments[line] = callable_assignments
    return {
        "relative": relative,
        "raw": raw,
        "tree": tree,
        "imports": imports,
        "top_functions": top_functions,
        "top_classes": top_classes,
        "top_assignments": top_assignments,
        "top_assignment_values": top_assignment_values,
        "nodes_by_line": nodes_by_line,
        "local_functions": local_functions,
        "lexical_functions": lexical_functions,
        "enclosing_parameter_names": enclosing_parameter_names,
        "local_imports": local_imports,
        "local_assignments": local_assignments,
        "parents": parents,
        "path_environment": GAP._module_path_environment(relative, tree),
    }


def _callable_body_roots(node):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return list(node.body)
    if isinstance(node, ast.Lambda):
        return [node.body]
    return []


def _function_children(node):
    """Walk one callable body without entering a nested callable body."""
    pending = _callable_body_roots(node)
    while pending:
        child = pending.pop()
        if isinstance(child, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        yield child
        pending.extend(ast.iter_child_nodes(child))


def _call_label(function):
    if isinstance(function, ast.Name):
        return function.id
    if isinstance(function, ast.Attribute):
        prefix = _call_label(function.value)
        if prefix:
            return prefix + "." + function.attr
    try:
        return ast.unparse(function)
    except (TypeError, ValueError):
        return "<unparseable-callable>"


def _name_attribute_chain(value):
    if isinstance(value, ast.Name):
        return (value.id,)
    if isinstance(value, ast.Attribute):
        prefix = _name_attribute_chain(value.value)
        if prefix:
            return (*prefix, value.attr)
    return ()


def _resolve_call(
        module, caller_line, function, syntax, resolving_aliases=()):
    imports = dict(syntax[module]["imports"])
    imports.update(syntax[module]["local_imports"][caller_line])
    definitions = syntax[module]["top_functions"]
    if isinstance(function, ast.Name):
        local = syntax[module]["lexical_functions"][caller_line].get(
            function.id)
        if local is not None:
            return tuple((module, node.lineno) for node in local)
        if function.id in definitions:
            node = definitions[function.id]
            return ((module, node.lineno),)
        imported = imports.get(function.id)
        if imported and imported[0] == "symbol":
            target_module, target_name = imported[1:]
            target_syntax = syntax.get(target_module)
            if (
                    target_syntax is not None and
                    target_name in target_syntax["top_functions"]):
                return ((
                    target_module,
                    target_syntax["top_functions"][target_name].lineno),)
        if function.id not in resolving_aliases:
            targets = set()
            for value in syntax[module]["local_assignments"][
                    caller_line].get(function.id, ()):
                values = (
                    (value.body, value.orelse)
                    if isinstance(value, ast.IfExp) else (value,))
                for candidate in values:
                    targets.update(_resolve_call(
                        module, caller_line, candidate, syntax,
                        (*resolving_aliases, function.id)))
            if targets:
                return tuple(sorted(targets))
        return ()
    chain = _name_attribute_chain(function)
    if len(chain) >= 2:
        imported = imports.get(chain[0])
        if imported and imported[0] == "module":
            target_module = imported[1]
            for attribute in chain[1:-1]:
                target_syntax = syntax.get(target_module)
                if target_syntax is None:
                    return ()
                forwarded = target_syntax["imports"].get(attribute)
                if forwarded is None or forwarded[0] != "module":
                    return ()
                target_module = forwarded[1]
            target_syntax = syntax.get(target_module)
            target_name = chain[-1]
            if (
                    target_syntax is not None and
                    target_name in target_syntax["top_functions"]):
                return ((
                    target_module,
                    target_syntax["top_functions"][target_name].lineno),)
    return ()


def _call_root_name(function):
    value = function
    while isinstance(value, ast.Attribute):
        value = value.value
    return value.id if isinstance(value, ast.Name) else None


def _plain_value_error_class(node):
    if (
            not isinstance(node, ast.ClassDef) or node.decorator_list or
            node.keywords or len(node.bases) != 1 or
            not isinstance(node.bases[0], ast.Name) or
            node.bases[0].id != "ValueError"):
        return False
    return all(
        isinstance(item, ast.Pass) or (
            isinstance(item, ast.Expr) and
            isinstance(item.value, ast.Constant) and
            isinstance(item.value.value, str))
        for item in node.body)


def _repository_class_target(module, caller_line, function, syntax):
    imports = dict(syntax[module]["imports"])
    imports.update(syntax[module]["local_imports"][caller_line])
    if isinstance(function, ast.Name):
        if function.id in syntax[module]["top_classes"]:
            return module, syntax[module]["top_classes"][function.id]
        imported = imports.get(function.id)
        if imported and imported[0] == "symbol":
            target_module, target_name = imported[1:]
            target_syntax = syntax.get(target_module)
            if target_syntax and target_name in target_syntax["top_classes"]:
                return target_module, target_syntax["top_classes"][target_name]
        return None
    chain = _name_attribute_chain(function)
    if len(chain) < 2:
        return None
    imported = imports.get(chain[0])
    if imported is None or imported[0] != "module":
        return None
    target_module = imported[1]
    for attribute in chain[1:-1]:
        target_syntax = syntax.get(target_module)
        if target_syntax is None:
            return None
        forwarded = target_syntax["imports"].get(attribute)
        if forwarded is None or forwarded[0] != "module":
            return None
        target_module = forwarded[1]
    target_syntax = syntax.get(target_module)
    if target_syntax and chain[-1] in target_syntax["top_classes"]:
        return target_module, target_syntax["top_classes"][chain[-1]]
    return None


def _plain_frozen_dataclass_constructor(node, module_syntax):
    """Prove that class construction invokes only generated runtime code."""
    if (
            not isinstance(node, ast.ClassDef) or node.bases or
            node.keywords or len(node.decorator_list) != 1 or
            module_syntax["imports"].get("dataclass") !=
                ("symbol", "dataclasses", "dataclass") or
            "dataclass" in module_syntax["top_assignments"] or
            "dataclass" in module_syntax["top_functions"] or
            "dataclass" in module_syntax["top_classes"]):
        return False
    decorator = node.decorator_list[0]
    if (
            not isinstance(decorator, ast.Call) or decorator.args or
            not isinstance(decorator.func, ast.Name) or
            decorator.func.id != "dataclass" or
            len(decorator.keywords) != 1 or
            decorator.keywords[0].arg != "frozen" or
            not isinstance(decorator.keywords[0].value, ast.Constant) or
            decorator.keywords[0].value.value is not True):
        return False
    fields = set()
    methods = set()
    for item in node.body:
        if (
                isinstance(item, ast.Expr) and
                isinstance(item.value, ast.Constant) and
                isinstance(item.value.value, str)):
            continue
        if (
                isinstance(item, ast.AnnAssign) and
                isinstance(item.target, ast.Name) and
                item.value is None):
            fields.add(item.target.id)
            continue
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.add(item.name)
            continue
        return False
    return bool(fields) and fields.isdisjoint(methods) and not (
        {"__init__", "__new__", "__post_init__", "__setattr__"} & methods)


def _module_bound_assignment(
        module, caller_line, function, syntax):
    """Resolve one module-bound receiver to its exact assignment ASTs."""
    chain = _name_attribute_chain(function)
    if len(chain) < 2:
        return None
    receiver = chain[:-1]
    method = chain[-1]
    imports = dict(syntax[module]["imports"])
    imports.update(syntax[module]["local_imports"][caller_line])
    if len(receiver) == 1:
        values = syntax[module]["top_assignment_values"].get(receiver[0])
        if values:
            return module, receiver[0], tuple(values), method
        return None
    imported = imports.get(receiver[0])
    if imported is None or imported[0] != "module":
        return None
    target_module = imported[1]
    for index, attribute in enumerate(receiver[1:]):
        target_syntax = syntax.get(target_module)
        if target_syntax is None:
            return None
        if index == len(receiver[1:]) - 1:
            values = target_syntax["top_assignment_values"].get(attribute)
            if values:
                return target_module, attribute, tuple(values), method
        forwarded = target_syntax["imports"].get(attribute)
        if forwarded is None or forwarded[0] != "module":
            return None
        target_module = forwarded[1]
    return None


def _exact_module_runtime_object(module, values, method, syntax):
    """Recognize only fixed built-in receiver types from exact source AST."""
    kinds = set()
    for value in values:
        if isinstance(value, ast.Dict):
            kinds.add("dict")
            continue
        if not isinstance(value, ast.Call):
            return None
        chain = _name_attribute_chain(value.func)
        if chain == ("MappingProxyType",):
            imported = syntax[module]["imports"].get("MappingProxyType")
            if (
                    imported != ("symbol", "types", "MappingProxyType") or
                    len(value.args) != 1 or value.keywords or
                    not isinstance(value.args[0], ast.Dict)):
                return None
            kinds.add("mappingproxy")
            continue
        if chain == ("re", "compile"):
            imported = syntax[module]["imports"].get("re")
            if (
                    imported != ("module", "re") or
                    len(value.args) != 1 or value.keywords or
                    not isinstance(value.args[0], ast.Constant) or
                    not isinstance(value.args[0].value, (str, bytes))):
                return None
            kinds.add("regex-pattern")
            continue
        return None
    if len(kinds) != 1:
        return None
    kind = next(iter(kinds))
    allowed = {
        "dict": {"get", "items", "values"},
        "mappingproxy": {"get", "items", "values"},
        "regex-pattern": {"fullmatch"},
    }
    return kind if method in allowed[kind] else None


def _unresolved_dispatch_classification(
        module, caller_line, call, syntax):
    function = call.func
    root = _call_root_name(function)
    node = syntax[module]["nodes_by_line"][caller_line]
    parameters = set(_callable_parameters(node))
    parent = syntax[module]["parents"].get(call)
    raised_directly = (
        isinstance(parent, ast.Raise) and parent.exc is call)
    if raised_directly and root is not None and root in vars(builtins):
        value = vars(builtins)[root]
        if (
                isinstance(value, type) and
                issubclass(value, BaseException)):
            return "python_builtin_exception_runtime_leaf"
    class_target = _repository_class_target(
        module, caller_line, function, syntax)
    if raised_directly:
        if class_target and _plain_value_error_class(class_target[1]):
            return "repository_plain_value_error_runtime_leaf"
    if (
            class_target and
            _plain_frozen_dataclass_constructor(
                class_target[1], syntax[class_target[0]])):
        return (
            "repository_plain_dataclass_generated_constructor_runtime_leaf")
    module_assignment = _module_bound_assignment(
        module, caller_line, function, syntax)
    if (
            module_assignment is not None and
            _exact_module_runtime_object(
                module_assignment[0], module_assignment[2],
                module_assignment[3], syntax) is not None):
        return "repository_exact_module_object_runtime_leaf"
    imports = dict(syntax[module]["imports"])
    imports.update(syntax[module]["local_imports"][caller_line])
    if root is not None and root in imports:
        imported = imports[root]
        target_module = imported[1]
        if target_module in syntax:
            return (
                "repository_local_imported_symbol_or_module_attribute_"
                "dispatch_unresolved")
        return "external_python_module_or_symbol_dispatch_unresolved"
    if root is not None and root in vars(builtins):
        return "python_builtin_or_runtime_protocol_dispatch_unresolved"
    if root is not None and root in syntax[module]["top_classes"]:
        return "repository_local_class_construction_dispatch_unresolved"
    if root is not None and root in parameters:
        if isinstance(function, ast.Name):
            return "direct_callable_parameter_dispatch_unresolved"
        return "parameter_receiver_method_dispatch_unresolved"
    parent = syntax[module]["parents"].get(node)
    while parent is not None:
        if (
                isinstance(parent, (
                    ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and
                root is not None and
                root in set(_callable_parameters(parent))):
            if isinstance(function, ast.Name):
                return "enclosing_direct_callable_parameter_dispatch_unresolved"
            return "enclosing_parameter_receiver_method_dispatch_unresolved"
        parent = syntax[module]["parents"].get(parent)
    if root is not None and root in syntax[module]["top_assignments"]:
        return "module_bound_object_dispatch_unresolved"
    if isinstance(function, ast.Attribute):
        if root is None:
            return "returned_value_receiver_dispatch_unresolved"
        return "local_value_receiver_dispatch_unresolved"
    return "bare_lexical_or_runtime_name_dispatch_unresolved"


def _node_kind(node):
    if isinstance(node, ast.Lambda):
        return "lambda"
    if isinstance(node, ast.AsyncFunctionDef):
        return "async-function"
    return "function"


def _callable_parameter_defaults(node, environment):
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        return {}
    arguments = node.args
    result = {}
    positional = [*arguments.posonlyargs, *arguments.args]
    if arguments.defaults:
        for parameter, default in zip(
                positional[-len(arguments.defaults):], arguments.defaults):
            value = GAP._path_expression(default, environment)
            if value is not None:
                result[parameter.arg] = value
    for parameter, default in zip(
            arguments.kwonlyargs, arguments.kw_defaults):
        if default is None:
            continue
        value = GAP._path_expression(default, environment)
        if value is not None:
            result[parameter.arg] = value
    return result


def _fixed_path_expression(
        repo, module, node, expression, syntax, parameter_bindings=None,
        seen_local_names=None):
    environment = dict(syntax[module]["path_environment"])
    if parameter_bindings:
        environment.update(parameter_bindings)
    seen_local_names = set(
        () if seen_local_names is None else seen_local_names)
    value = GAP._path_expression(expression, environment)
    if value is None and isinstance(expression, ast.Name):
        assignments = syntax[module]["local_assignments"][
            node.lineno].get(expression.id, ())
        if (
                expression.id not in seen_local_names and
                len(assignments) == 1 and
                assignments[0].lineno < expression.lineno):
            value = _fixed_path_expression(
                repo, module, node, assignments[0], syntax,
                parameter_bindings,
                seen_local_names | {expression.id})
    if value is None and isinstance(expression, ast.Name):
        value = _callable_parameter_defaults(node, environment).get(
            expression.id)
    if (
            value is None and isinstance(expression, ast.Attribute) and
            isinstance(expression.value, ast.Name)):
        imported = syntax[module]["imports"].get(expression.value.id)
        if imported and imported[0] == "module" and imported[1] in syntax:
            value = syntax[imported[1]]["path_environment"].get(
                expression.attr)
    if (
            value is None and isinstance(expression, ast.Call) and
            _call_label(expression.func).endswith(
                ("_repo_file", "_repo_path")) and
            expression.args):
        value = _fixed_path_expression(
            repo, module, node, expression.args[-1], syntax,
            parameter_bindings, seen_local_names)
    return GAP._normalized_existing_path(repo, value)


def _callable_parameters(node):
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        return ()
    return tuple(
        parameter.arg for parameter in (
            *node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs))


_MISSING_DEFAULT = object()


def _parameter_default_expression(node, parameter):
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return _MISSING_DEFAULT
    positional = [*node.args.posonlyargs, *node.args.args]
    defaults = {
        item.arg: default
        for item, default in zip(
            positional[-len(node.args.defaults):], node.args.defaults)
    } if node.args.defaults else {}
    defaults.update({
        item.arg: default
        for item, default in zip(
            node.args.kwonlyargs, node.args.kw_defaults)
        if default is not None
    })
    return defaults.get(parameter, _MISSING_DEFAULT)


def _exact_none_expression(node):
    return isinstance(node, ast.Constant) and node.value is None


def _call_parameter_exact_none_mode(call, target_node, parameter):
    """Return how one direct call fixes a parameter to ``None``, or None."""
    if (
            not isinstance(call, ast.Call) or
            any(isinstance(argument, ast.Starred) for argument in call.args) or
            any(keyword.arg is None for keyword in call.keywords)):
        return None
    positional = [*target_node.args.posonlyargs, *target_node.args.args]
    positional_names = [item.arg for item in positional]
    keyword_values = [
        keyword.value for keyword in call.keywords
        if keyword.arg == parameter]
    if len(keyword_values) > 1:
        return None
    explicit = _MISSING_DEFAULT
    if parameter in positional_names:
        index = positional_names.index(parameter)
        if index < len(call.args):
            if keyword_values:
                return None
            explicit = call.args[index]
        elif keyword_values:
            if parameter in {
                    item.arg for item in target_node.args.posonlyargs}:
                return None
            explicit = keyword_values[0]
    elif parameter in {item.arg for item in target_node.args.kwonlyargs}:
        if keyword_values:
            explicit = keyword_values[0]
    else:
        return None
    if explicit is not _MISSING_DEFAULT:
        return "explicit_none" if _exact_none_expression(explicit) else None
    default = _parameter_default_expression(target_node, parameter)
    return "default_none" if _exact_none_expression(default) else None


def _scope_nodes_without_nested_callables(root):
    pending = [root]
    while pending:
        node = pending.pop()
        yield node
        if node is not root and isinstance(node, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
                ast.ClassDef)):
            continue
        pending.extend(ast.iter_child_nodes(node))


def _statement_rebinds_parameter(statement, parameter):
    for node in _scope_nodes_without_nested_callables(statement):
        if (
                isinstance(node, ast.Name) and node.id == parameter and
                isinstance(node.ctx, (ast.Store, ast.Del))):
            return True
        if isinstance(node, ast.alias):
            bound = node.asname or node.name.split(".", 1)[0]
            if bound == parameter:
                return True
        if isinstance(node, ast.ExceptHandler) and node.name == parameter:
            return True
        if isinstance(node, (ast.Global, ast.Nonlocal)) and (
                parameter in node.names):
            return True
        if isinstance(node, (ast.MatchAs, ast.MatchStar)) and (
                node.name == parameter):
            return True
        if isinstance(node, ast.MatchMapping) and node.rest == parameter:
            return True
    return False


def _none_return_guard_line(function, parameter, call, parents):
    """Prove a direct top-level exact-None return guard dominates ``call``."""
    cursor = call
    while parents.get(cursor) is not function:
        cursor = parents.get(cursor)
        if cursor is None or isinstance(cursor, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
                ast.ClassDef)):
            return None
    try:
        owner_index = function.body.index(cursor)
    except ValueError:
        return None
    guard_index = None
    guard = None
    for index, statement in enumerate(function.body[:owner_index]):
        if not isinstance(statement, ast.If) or statement.orelse:
            continue
        test = statement.test
        if (
                not isinstance(test, ast.Compare) or
                len(test.ops) != 1 or not isinstance(test.ops[0], ast.Is) or
                len(test.comparators) != 1 or
                len(statement.body) != 1 or
                not isinstance(statement.body[0], ast.Return)):
            continue
        left, right = test.left, test.comparators[0]
        if (
                isinstance(left, ast.Name) and left.id == parameter and
                _exact_none_expression(right)) or (
                _exact_none_expression(left) and
                isinstance(right, ast.Name) and right.id == parameter):
            guard_index = index
            guard = statement
    if guard is None:
        return None
    if any(
            _statement_rebinds_parameter(statement, parameter)
            for statement in function.body[:owner_index + 1]):
        return None
    if guard_index is None or guard_index >= owner_index:
        return None
    return guard.lineno


def _positive_incoming_calls(target, reached, syntax):
    rows = []
    for caller_module, caller_line in sorted(reached):
        caller = syntax[caller_module]["nodes_by_line"][caller_line]
        for child in _function_children(caller):
            if (
                    isinstance(child, ast.Call) and
                    target in _resolve_call(
                        caller_module, caller_line, child.func, syntax)):
                rows.append((caller_module, caller_line, child))
    return rows


def _context_guarded_parameter_nonexecution(
        module, caller_line, call, syntax, reached, seed_keys, edge_modes):
    function = syntax[module]["nodes_by_line"][caller_line]
    parameter = _call_root_name(call.func)
    target = (module, caller_line)
    if (
            not isinstance(call.func, ast.Name) or parameter is None or
            parameter not in set(_callable_parameters(function)) or
            target in set(seed_keys) or
            not _exact_none_expression(
                _parameter_default_expression(function, parameter))):
        return None
    guard_line = _none_return_guard_line(
        function, parameter, call, syntax[module]["parents"])
    if guard_line is None:
        return None
    target_edge_modes = [
        modes for edge, modes in edge_modes.items()
        if edge[2] == module and edge[3] == caller_line]
    if (
            not target_edge_modes or
            any(modes != {"fixed_source_dispatch"}
                for modes in target_edge_modes)):
        return None
    incoming = _positive_incoming_calls(target, reached, syntax)
    if not incoming:
        return None
    incoming_rows = []
    for source_module, source_line, source_call in incoming:
        mode = _call_parameter_exact_none_mode(
            source_call, function, parameter)
        if mode is None:
            return None
        incoming_rows.append({
            "caller_module": source_module,
            "caller_first_line": source_line,
            "call_line": source_call.lineno,
            "call_column": source_call.col_offset,
            "parameter_binding": mode,
        })
    incoming_rows.sort(key=lambda row: (
        row["caller_module"], row["caller_first_line"], row["call_line"],
        row["call_column"], row["parameter_binding"]))
    return {
        "caller_module": module,
        "caller_first_line": caller_line,
        "call_line": call.lineno,
        "call_column": call.col_offset,
        "call_expression": _call_label(call.func),
        "callable_parameter": parameter,
        "none_return_guard_line": guard_line,
        "positive_incoming_calls": incoming_rows,
        "positive_incoming_call_count": len(incoming_rows),
        "classification": (
            "exact_none_guarded_parameter_dispatch_unexecuted_in_positive_"
            "resolved_contexts"),
        "positive_resolved_context_nonexecution_established": True,
        "global_nonreachability_established": False,
        "upstream_unresolved_dispatch_may_invalidate_global_claim": True,
    }


def _callee_path_bindings(
        repo, caller_module, caller_node, call, target, syntax,
        caller_bindings):
    target_module, target_line = target
    target_node = syntax[target_module]["nodes_by_line"][target_line]
    parameters = _callable_parameters(target_node)
    values = {}
    for parameter, argument in zip(parameters, call.args):
        value = _fixed_path_expression(
            repo, caller_module, caller_node, argument, syntax,
            caller_bindings)
        if value is not None:
            values[parameter] = value
    allowed = set(parameters)
    for keyword in call.keywords:
        if keyword.arg is None or keyword.arg not in allowed:
            continue
        value = _fixed_path_expression(
            repo, caller_module, caller_node, keyword.value, syntax,
            caller_bindings)
        if value is not None:
            values[keyword.arg] = value
    return tuple(sorted(values.items()))


def _interprocedural_fixed_file_reads(repo, syntax, seed_keys):
    """Propagate only fixed existing repository paths through direct calls.

    This deliberately small abstract domain contains no arbitrary strings,
    objects, containers, branches, or runtime values.  It is sufficient to
    prove chains such as ``_blob(FIXED_PATH) -> open(_repo_path(relative))``
    without executing repository code.  Losing a value leaves the access
    unresolved; it never creates a negative reachability claim.
    """
    pending = [((module, line), ()) for module, line in seed_keys]
    contexts = set()
    reads = set()
    while pending:
        key, frozen_bindings = pending.pop()
        context_key = (key, frozen_bindings)
        if context_key in contexts:
            continue
        contexts.add(context_key)
        module, line = key
        node = syntax[module]["nodes_by_line"][line]
        bindings = dict(frozen_bindings)
        for child in _function_children(node):
            if not isinstance(child, ast.Call):
                continue
            label = _call_label(child.func)
            if label in _INTERESTING_CALLS and child.args:
                path = _fixed_path_expression(
                    repo, module, node, child.args[0], syntax, bindings)
                if path is not None:
                    reads.add((
                        module, line, child.lineno, label,
                        ast.unparse(child.args[0]), path))
            for target in _resolve_call(module, line, child.func, syntax):
                target_bindings = _callee_path_bindings(
                    repo, module, node, child, target, syntax, bindings)
                pending.append((target, target_bindings))
    return {
        "path_context_count": len(contexts),
        "file_reads": [{
            "caller_module": row[0],
            "caller_first_line": row[1],
            "call_line": row[2],
            "call_kind": row[3],
            "argument_expression": row[4],
            "fixed_repository_path": row[5],
            "resolution": (
                "fixed_existing_repository_path_direct_call_argument_"
                "propagation"),
        } for row in sorted(reads)],
    }


def _reachable_fixed_path_collections(repo, syntax, reached):
    """Record fixed path-name collections loaded by reached callables.

    A load proves that the path *string* participates in reachable callback
    semantics.  It does not prove that the file named by the string is read,
    imported, or executed.  That target-byte question remains explicit in the
    returned classification.
    """
    rows = []
    for module in sorted(syntax):
        collections = {}
        for assignment in syntax[module]["tree"].body:
            if not isinstance(assignment, ast.Assign):
                continue
            try:
                value = ast.literal_eval(assignment.value)
            except (TypeError, ValueError, SyntaxError):
                continue
            if (
                    not isinstance(value, (list, tuple, set)) or not value or
                    any(not isinstance(item, str) for item in value)):
                continue
            paths = tuple(
                GAP._normalized_existing_path(repo, item) for item in value)
            if any(path is None for path in paths):
                continue
            for target in assignment.targets:
                if isinstance(target, ast.Name):
                    collections[target.id] = {
                        "definition_line": assignment.lineno,
                        "paths": tuple(sorted(set(paths))),
                    }
        if not collections:
            continue
        usages = {name: set() for name in collections}
        for reached_module, line in sorted(reached):
            if reached_module != module:
                continue
            node = syntax[module]["nodes_by_line"][line]
            for child in _function_children(node):
                if (
                        isinstance(child, ast.Name) and
                        isinstance(child.ctx, ast.Load) and
                        child.id in collections):
                    usages[child.id].add((
                        line, child.lineno, child.col_offset))
        for name in sorted(collections):
            if not usages[name]:
                continue
            paths = collections[name]["paths"]
            rows.append({
                "module": module,
                "collection_name": name,
                "definition_line": collections[name]["definition_line"],
                "paths": list(paths),
                "path_count": len(paths),
                "reached_usages": [{
                    "caller_first_line": usage[0],
                    "use_line": usage[1],
                    "use_column": usage[2],
                } for usage in sorted(usages[name])],
                "classification": (
                    "reachable_fixed_path_name_collection_target_byte_"
                    "influence_not_inferred"),
                "target_file_byte_influence_established": False,
            })
    return rows


def _callable_value_targets(
        module, caller_line, value, syntax, callable_bindings):
    if isinstance(value, ast.IfExp):
        targets = set()
        modes = set()
        for branch in (value.body, value.orelse):
            branch_targets, branch_modes = _callable_value_targets(
                module, caller_line, branch, syntax, callable_bindings)
            targets.update(branch_targets)
            modes.update(branch_modes)
        return tuple(sorted(targets)), tuple(sorted(modes))
    direct = _resolve_call(module, caller_line, value, syntax)
    if direct:
        return tuple(sorted(direct)), ("fixed_source_dispatch",)
    if isinstance(value, ast.Name) and value.id in callable_bindings:
        return (
            tuple(sorted(callable_bindings[value.id])),
            ("context_bound_callable_parameter",))
    if isinstance(value, ast.Lambda):
        return ((module, value.lineno),), ("inline_lambda",)
    return (), ()


def _positional_parameter_names(node):
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        return ()
    return tuple(
        parameter.arg for parameter in (
            *node.args.posonlyargs, *node.args.args))


def _target_callable_bindings(
        caller_module, caller_line, call, target, syntax,
        callable_bindings):
    target_module, target_line = target
    target_node = syntax[target_module]["nodes_by_line"][target_line]
    result = {
        name: tuple(sorted(callable_bindings[name]))
        for name in syntax[target_module]["enclosing_parameter_names"][
            target_line]
        if name in callable_bindings
    }
    positional = _positional_parameter_names(target_node)
    all_parameters = set(_callable_parameters(target_node))
    for parameter, argument in zip(positional, call.args):
        targets, _modes = _callable_value_targets(
            caller_module, caller_line, argument, syntax,
            callable_bindings)
        if targets:
            result[parameter] = targets
    for keyword in call.keywords:
        if keyword.arg is None or keyword.arg not in all_parameters:
            continue
        targets, _modes = _callable_value_targets(
            caller_module, caller_line, keyword.value, syntax,
            callable_bindings)
        if targets:
            result[keyword.arg] = targets
    return tuple(sorted(result.items()))


def _contextual_callable_reachability(syntax, seed_keys):
    """Propagate fixed callable values through direct Python call arguments.

    The abstract domain contains only exact repository callable definition
    keys.  Unknown values and mixed resolved/unresolved contexts remain open;
    no receiver type, branch condition, or runtime callable is guessed.
    """
    pending = [((module, line), ()) for module, line in seed_keys]
    contexts = set()
    reached = set()
    edge_modes = {}
    site_outcomes = {}
    while pending:
        key, frozen_bindings = pending.pop()
        context_key = (key, frozen_bindings)
        if context_key in contexts:
            continue
        contexts.add(context_key)
        module, line = key
        reached.add(key)
        bindings = {
            name: tuple(targets) for name, targets in frozen_bindings}
        node = syntax[module]["nodes_by_line"][line]
        for child in _function_children(node):
            if not isinstance(child, ast.Call):
                continue
            label = _call_label(child.func)
            site = (module, line, child.lineno, child.col_offset, label)
            targets, modes = _callable_value_targets(
                module, line, child.func, syntax, bindings)
            outcomes = site_outcomes.setdefault(site, set())
            outcomes.add("resolved" if targets else "unresolved")
            for target in targets:
                edge = (module, line, target[0], target[1], label)
                edge_modes.setdefault(edge, set()).update(modes)
                target_bindings = _target_callable_bindings(
                    module, line, child, target, syntax, bindings)
                pending.append((target, target_bindings))
    return {
        "contexts": contexts,
        "reached": reached,
        "edge_modes": edge_modes,
        "site_outcomes": site_outcomes,
    }


def _call_graph(
        repo, modules, callback_document, additional_execution_seeds=()):
    syntax = {
        module: _module_syntax(repo, module) for module in sorted(modules)}
    callback_rows = callback_document["body"]["callbacks"]
    callback_seed_keys = sorted({
        (row["module"], row["first_line"]) for row in callback_rows})
    seed_descriptions = {}
    for row in callback_rows:
        key = (row["module"], row["first_line"])
        seed_descriptions.setdefault(key, set()).add(
            row["artifact_schema"] + ":" + row["callback_role"])
    direct_seed_keys = []
    for module, callable_name, description in additional_execution_seeds:
        module_syntax = syntax.get(module)
        node = (
            None if module_syntax is None else
            module_syntax["top_functions"].get(callable_name))
        if node is None:
            raise ScalarA1ReleaseCallbackReachabilityRejected(
                "additional execution seed is absent from exact source")
        key = (module, node.lineno)
        direct_seed_keys.append(key)
        seed_descriptions.setdefault(key, set()).add(description)
    direct_seed_keys = sorted(set(direct_seed_keys))
    if set(direct_seed_keys) & set(callback_seed_keys):
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "direct compiler seed aliases a callback definition")
    seed_keys = sorted(set(callback_seed_keys) | set(direct_seed_keys))
    for module, line in seed_keys:
        if (
                module not in syntax or
                line not in syntax[module]["nodes_by_line"]):
            raise ScalarA1ReleaseCallbackReachabilityRejected(
                "callback binding seed is absent from exact source")

    contextual = _contextual_callable_reachability(syntax, seed_keys)
    reached = set(contextual["reached"])
    edge_modes = contextual["edge_modes"]
    unresolved = set()
    runtime_leaves = set()
    context_guarded = {}
    interesting = set()
    for module, line in sorted(reached):
        node = syntax[module]["nodes_by_line"][line]
        for child in _function_children(node):
            if not isinstance(child, ast.Call):
                continue
            label = _call_label(child.func)
            targets = _resolve_call(module, line, child.func, syntax)
            site = (module, line, child.lineno, child.col_offset, label)
            outcomes = contextual["site_outcomes"].get(
                site, {"unresolved"})
            if not targets and outcomes != {"resolved"}:
                classification = _unresolved_dispatch_classification(
                    module, line, child, syntax)
                row = (
                    module, line, child.lineno, child.col_offset, label,
                    classification)
                if classification in _RESOLVED_RUNTIME_LEAF_CLASSIFICATIONS:
                    runtime_leaves.add(row)
                else:
                    proof = None
                    if classification == (
                            "direct_callable_parameter_dispatch_unresolved"):
                        proof = _context_guarded_parameter_nonexecution(
                            module, line, child, syntax, reached, seed_keys,
                            edge_modes)
                    if proof is None:
                        unresolved.add(row)
                    else:
                        context_guarded[site] = proof
            if label in _INTERESTING_CALLS:
                expression = (
                    ast.unparse(child.args[0]) if child.args else "")
                path = None
                if child.args:
                    path = _fixed_path_expression(
                        repo, module, node, child.args[0], syntax)
                interesting.add((
                    module, line, child.lineno, label, expression, path))

    source_rows = []
    for module in sorted({module for module, _line in reached}):
        item = syntax[module]
        source_rows.append({
            "module": module,
            "logical_path": item["relative"],
            "sha256": _sha256(item["raw"]),
            "byte_count": len(item["raw"]),
        })
    function_rows = []
    for module, line in sorted(reached):
        node = syntax[module]["nodes_by_line"][line]
        function_rows.append({
            "module": module,
            "first_line": line,
            "node_kind": _node_kind(node),
            "callback_seed": (module, line) in set(callback_seed_keys),
            "direct_profile_compiler_seed": (
                (module, line) in set(direct_seed_keys)),
            "seed_slots": sorted(seed_descriptions.get((module, line), ())),
        })
    edge_rows = [{
        "caller_module": row[0],
        "caller_first_line": row[1],
        "callee_module": row[2],
        "callee_first_line": row[3],
        "call_expression": row[4],
        "resolution_modes": sorted(edge_modes[row]),
    } for row in sorted(edge_modes)]
    unresolved_rows = [{
        "caller_module": row[0],
        "caller_first_line": row[1],
        "call_line": row[2],
        "call_column": row[3],
        "call_expression": row[4],
        "classification": row[5],
    } for row in sorted(unresolved)]
    runtime_leaf_rows = [{
        "caller_module": row[0],
        "caller_first_line": row[1],
        "call_line": row[2],
        "call_column": row[3],
        "call_expression": row[4],
        "classification": row[5],
        "repository_callable_target": False,
        "python_runtime_environment_required": True,
    } for row in sorted(runtime_leaves)]
    context_guarded_rows = [
        context_guarded[key] for key in sorted(context_guarded)]
    unresolved_class_counts = {}
    for row in unresolved_rows:
        classification = row["classification"]
        unresolved_class_counts[classification] = (
            unresolved_class_counts.get(classification, 0) + 1)
    access_rows = [{
        "caller_module": row[0],
        "caller_first_line": row[1],
        "call_line": row[2],
        "call_kind": row[3],
        "argument_expression": row[4],
        "fixed_repository_path": row[5],
    } for row in sorted(
        interesting,
        key=lambda row: (
            row[0], row[1], row[2], row[3], row[4], row[5] or ""))]
    interprocedural_reads = _interprocedural_fixed_file_reads(
        repo, syntax, sorted(reached))
    path_collections = _reachable_fixed_path_collections(
        repo, syntax, reached)
    return {
        "callback_seed_functions": [{
            "module": module,
            "first_line": line,
            "seed_slots": sorted(seed_descriptions[(module, line)]),
        } for module, line in callback_seed_keys],
        "direct_profile_compiler_seed_functions": [{
            "module": module,
            "first_line": line,
            "seed_slots": sorted(seed_descriptions[(module, line)]),
        } for module, line in direct_seed_keys],
        "reachable_functions": function_rows,
        "resolved_call_edges": edge_rows,
        "unresolved_call_sites": unresolved_rows,
        "resolved_runtime_leaf_calls": runtime_leaf_rows,
        "context_guarded_parameter_dispatches": context_guarded_rows,
        "unresolved_dispatch_class_counts": [{
            "classification": classification,
            "count": unresolved_class_counts[classification],
        } for classification in sorted(unresolved_class_counts)],
        "reachable_source_modules": source_rows,
        "interesting_execution_calls": access_rows,
        "interprocedural_fixed_file_reads": interprocedural_reads[
            "file_reads"],
        "reachable_fixed_path_collections": path_collections,
        "fixed_path_context_count": interprocedural_reads[
            "path_context_count"],
        "fixed_callable_context_count": len(contextual["contexts"]),
        "context_bound_callable_edge_count": sum(
            "context_bound_callable_parameter" in modes
            for modes in edge_modes.values()),
        "inline_lambda_edge_count": sum(
            "inline_lambda" in modes for modes in edge_modes.values()),
        "interprocedural_fixed_file_read_count": len(
            interprocedural_reads["file_reads"]),
        "reachable_fixed_path_collection_count": len(path_collections),
        "callback_seed_function_count": len(callback_seed_keys),
        "direct_profile_compiler_seed_function_count": len(direct_seed_keys),
        "total_execution_seed_function_count": len(seed_keys),
        "reachable_function_count": len(function_rows),
        "resolved_call_edge_count": len(edge_rows),
        "unresolved_call_site_count": len(unresolved_rows),
        "resolved_runtime_leaf_call_count": len(runtime_leaf_rows),
        "context_guarded_parameter_dispatch_count": len(
            context_guarded_rows),
        "reachable_source_module_count": len(source_rows),
        "interesting_execution_call_count": len(access_rows),
        "direct_static_call_resolution_complete": False,
        "unresolved_dispatch_proves_nonreachability": False,
        "context_guard_nonexecution_proves_global_nonreachability": False,
        "function_body_calls_only": True,
        "unresolved_dispatch_syntactic_classification_complete": True,
        "definition_time_initialization_graph_complete": False,
    }


def expected_document(*, repo=REPO):
    callback_document, callback_raw = CALLBACKS.load_binding()
    gap_document = GAP.expected_document(repo=repo)
    gap_body = gap_document["body"]
    modules = {
        row["module"] for row in gap_body[
            "registered_dynamic_resolution"]["expanded_modules"]}
    graph = _call_graph(
        repo, modules, callback_document, ((
            GAP.BOUNDARY.PROFILE_COMPILER_SEED,
            GAP.BOUNDARY.PROFILE_COMPILER_CALLABLE,
            "direct-profile-compiler-entrypoint",
        ),))
    registered_paths = {
        row["logical_path"] for row in gap_body[
            "registered_dependency_projection"]["files"]}
    unclassified_paths = {
        row["logical_path"] for row in gap_body[
            "mechanical_source_path_projection"]["unclassified_references"]}
    fixed_paths = sorted({
        row["fixed_repository_path"]
        for key in (
            "interesting_execution_calls", "interprocedural_fixed_file_reads")
        for row in graph[key]
        if row["fixed_repository_path"] is not None})
    fixed_unclassified = sorted(set(fixed_paths) & unclassified_paths)
    fixed_path_names = sorted({
        path
        for row in graph["reachable_fixed_path_collections"]
        for path in row["paths"]})
    path_name_only = sorted(set(fixed_path_names) - set(fixed_paths))
    path_name_unclassified = sorted(
        set(path_name_only) & unclassified_paths)
    still_unclassified = sorted(
        unclassified_paths - set(fixed_paths) - set(fixed_path_names))
    forbidden_modules = sorted(
        {row["module"] for row in graph["reachable_source_modules"]} &
        GAP.BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES)
    if forbidden_modules:
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability crossed the broad bootstrap boundary")

    body = {
        "activation": "preimplementation-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "callback_binding": {
            "binding_id": callback_document["binding_id"],
            "semantic_sha256": _sha256(_canonical_bytes(callback_document)),
            "exact_file_sha256": _sha256(callback_raw),
            "callback_slot_count": CALLBACKS.CALLBACK_COUNT,
        },
        "dependency_gap_audit": {
            "audit_id": gap_document["audit_id"],
            "registered_file_count": len(registered_paths),
            "unclassified_reference_count": len(unclassified_paths),
        },
        "conservative_direct_call_graph": graph,
        "fixed_reachable_file_reads": {
            "paths": fixed_paths,
            "path_count": len(fixed_paths),
            "already_registered_paths": sorted(
                set(fixed_paths) & registered_paths),
            "previously_unclassified_paths": fixed_unclassified,
            "previously_unclassified_path_count": len(fixed_unclassified),
        },
        "reachable_fixed_path_name_vocabulary": {
            "paths": fixed_path_names,
            "path_count": len(fixed_path_names),
            "paths_without_fixed_file_read_evidence": path_name_only,
            "previously_unclassified_paths_without_fixed_file_read_evidence":
                path_name_unclassified,
            "previously_unclassified_path_count": len(
                path_name_unclassified),
            "target_file_byte_influence_established": False,
        },
        "remaining_unclassified_source_references": still_unclassified,
        "remaining_unclassified_source_reference_count": len(
            still_unclassified),
        "forbidden_broad_bootstrap_modules_reached": forbidden_modules,
        "callback_execution_influence_closure_complete": False,
        "dynamic_dispatch_classification_complete": False,
        "non_python_execution_dependency_closure_complete": False,
        "exact_source_byte_closure_established": False,
        "artifact_typed_occurrence_closure_established": False,
        "activation_blockers": [
            "resolve_or_fail_closed_every_local_dynamic_dispatch_site",
            "close_upstream_dispatch_before_promoting_context_guard_nonexecution",
            "derive_definition_and_import_time_initialization_graph",
            "classify_module_state_and_data_dependent_file_reads",
            "bind_independent_python_and_non_python_execution_reconstruction",
            "derive_instance_artifact_and_typed_occurrence_closure",
            "direct_runtime_adapters_portable_package_and_external_trust",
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
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability audit has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability audit failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseCallbackReachabilityRejected(
            "callback reachability audit differs from exact current bytes")
    return document


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
