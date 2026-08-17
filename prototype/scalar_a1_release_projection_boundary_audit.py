"""Static implementation-boundary audit for the ADR-0043 projection.

This module deliberately grants no scientific or release authority.  It
derives a conservative repository-local Python import/initialization graph
from fixed semantic entrypoint seeds without importing those entrypoints.  The
result identifies code that can influence the current scalar/A1 candidate
through module initialization, including the broad Runtime predecessor and
matrix candidate path that ADR 0043 forbids as the release bootstrap.

The graph is one input to the future execution-influence closure.  It is not a
complete authority-acceptance graph and does not resolve data-driven dynamic
imports or artifact occurrences.  Those omissions remain explicit blockers.
"""

import ast
import hashlib
import json
import os
import re

import jsonschema


SCHEMA = "scalar-a1-release-projection-boundary-audit@v1-candidate"
AUDIT_VERSION = "autotqft-scalar-a1-release-projection-boundary@candidate-2"
AUTHORITY = "static_boundary_audit_only_no_scientific_or_release_authority"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_projection_boundary_audit_v1_candidate.schema.json")

CURRENT_ADAPTER_ROOTS = (
    "solver_verifier_category_v2_release_scalar_a1_adapter",
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
)
PROFILE_COMPILER_SEED = (
    "scalar_a1_release_current_direct_profile_registry")
PROFILE_COMPILER_CALLABLE = (
    "compile_scalar_a1_release_current_profile_registry_direct_candidate")

FORBIDDEN_BROAD_BOOTSTRAP_MODULES = frozenset({
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "solver_verifier_category_v2_matrix_pair_adapter",
})

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)

_SAFE_MODULE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")


class ScalarA1ReleaseProjectionBoundaryRejected(ValueError):
    """The static ADR-0043 boundary audit failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _repo_file(repo, relative):
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath((root, path)) != root:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "projection source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "projection source is absent or symbolic")
    return path


def _local_module_path(repo, module):
    if not isinstance(module, str) or not _SAFE_MODULE.fullmatch(module):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "projection module name is invalid")
    module_path = "prototype/" + module.replace(".", "/") + ".py"
    if os.path.isfile(os.path.join(repo, *module_path.split("/"))):
        return module_path
    package_path = (
        "prototype/" + module.replace(".", "/") + "/__init__.py")
    if os.path.isfile(os.path.join(repo, *package_path.split("/"))):
        return package_path
    return None


def _dynamic_call(node):
    function = node.func
    if isinstance(function, ast.Name) and function.id == "__import__":
        return True
    return (
        isinstance(function, ast.Attribute) and
        isinstance(function.value, ast.Name) and
        function.value.id == "importlib" and
        function.attr == "import_module")


def _project_module(repo, module):
    relative = _local_module_path(repo, module)
    if relative is None:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "projection root or dependency is not repository-local")
    raw = open(_repo_file(repo, relative), "rb").read()
    try:
        tree = ast.parse(raw, filename=relative)
    except SyntaxError as exc:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "projection dependency is not valid Python") from exc

    imports = set()
    dynamic_sites = []
    relative_import_lines = []
    for node in ast.walk(tree):
        candidates = []
        if isinstance(node, ast.Import):
            candidates = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                relative_import_lines.append(node.lineno)
            elif node.module:
                candidates = [node.module]
        for candidate in candidates:
            if _local_module_path(repo, candidate) is not None:
                imports.add(candidate)
        if isinstance(node, ast.Call) and _dynamic_call(node):
            literal = None
            if (
                    node.args and isinstance(node.args[0], ast.Constant) and
                    isinstance(node.args[0].value, str)):
                literal = node.args[0].value
                if _local_module_path(repo, literal) is not None:
                    imports.add(literal)
            dynamic_sites.append({
                "line": node.lineno,
                "literal_target": literal,
                "resolved_statically": (
                    literal is not None and
                    _local_module_path(repo, literal) is not None),
            })
    return {
        "module": module,
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "module_initialization_included": True,
        "imports": tuple(sorted(imports)),
        "dynamic_sites": tuple(sorted(
            dynamic_sites,
            key=lambda row: (
                row["line"], row["literal_target"] or ""))),
        "relative_import_lines": tuple(sorted(relative_import_lines)),
    }


def derive_execution_influence_graph(root_modules, *, repo=REPO):
    """Derive a conservative static local import/initialization closure."""
    roots = tuple(sorted(set(root_modules)))
    if not roots or any(not isinstance(root, str) for root in roots):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "execution-influence roots are empty or invalid")
    pending = list(roots)
    projected = {}
    while pending:
        module = pending.pop()
        if module in projected:
            continue
        row = _project_module(repo, module)
        projected[module] = row
        pending.extend(
            imported for imported in row["imports"]
            if imported not in projected)

    modules = []
    import_edges = []
    dynamic_sites = []
    relative_imports = []
    for module in sorted(projected):
        row = projected[module]
        modules.append({
            key: row[key] for key in (
                "module", "logical_path", "sha256", "byte_count",
                "module_initialization_included")
        })
        import_edges.extend({
            "importer": module,
            "imported": imported,
        } for imported in row["imports"])
        dynamic_sites.extend({
            "module": module,
            **site,
        } for site in row["dynamic_sites"])
        relative_imports.extend({
            "module": module,
            "line": line,
        } for line in row["relative_import_lines"])

    return {
        "root_modules": list(roots),
        "modules": modules,
        "import_edges": sorted(
            import_edges,
            key=lambda row: (row["importer"], row["imported"])),
        "dynamic_import_sites": sorted(
            dynamic_sites,
            key=lambda row: (row["module"], row["line"])),
        "relative_import_sites": sorted(
            relative_imports,
            key=lambda row: (row["module"], row["line"])),
        "module_count": len(modules),
        "import_edge_count": len(import_edges),
        "dynamic_import_site_count": len(dynamic_sites),
        "relative_import_site_count": len(relative_imports),
        "static_import_closure_complete": True,
        "data_driven_dynamic_import_closure_complete": all(
            row["resolved_statically"] for row in dynamic_sites),
    }


def _source_closure(graph):
    rows = [{
        "logical_path": row["logical_path"],
        "sha256": row["sha256"],
        "byte_count": row["byte_count"],
    } for row in graph["modules"]]
    rows.sort(key=lambda row: row["logical_path"])
    return {
        "files": rows,
        "file_count": len(rows),
        "total_byte_count": sum(row["byte_count"] for row in rows),
        "closure_sha256": _sha256(_canonical_bytes(rows)),
        "python_static_import_sources_complete": True,
        "registered_dynamic_data_complete": False,
        "non_python_execution_dependencies_complete": False,
    }


def expected_document(*, repo=REPO):
    current = derive_execution_influence_graph(
        CURRENT_ADAPTER_ROOTS, repo=repo)
    compiler = derive_execution_influence_graph(
        (PROFILE_COMPILER_SEED,), repo=repo)
    current_modules = {row["module"] for row in current["modules"]}
    compiler_modules = {row["module"] for row in compiler["modules"]}
    broad = sorted(current_modules & FORBIDDEN_BROAD_BOOTSTRAP_MODULES)
    if set(FORBIDDEN_BROAD_BOOTSTRAP_MODULES) - set(broad):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "current candidate no longer exhibits the reviewed broad boundary")
    if "solver_verifier_category_v2_matrix_pair_adapter" in compiler_modules:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "85-profile compiler unexpectedly imports the matrix pair adapter")
    if (
            "solver_verifier_category_v2_release_origin_support_"
            "profile_registry" in compiler_modules):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "direct compiler re-entered the historical compiler chain")

    body = {
        "activation": "implementation-boundary-audit-candidate",
        "authority": AUTHORITY,
        "accepted_architecture": (
            "adr-0043-exact-authority-projection-four-closure"),
        "semantic_seeds": {
            "current_adapter_roots": list(CURRENT_ADAPTER_ROOTS),
            "profile_compiler_seed": PROFILE_COMPILER_SEED,
        },
        "current_candidate_execution_influence": current,
        "current_candidate_source_closure": _source_closure(current),
        "profile_compiler_execution_influence": compiler,
        "profile_compiler_source_closure": _source_closure(compiler),
        "forbidden_broad_bootstrap_modules_reached": broad,
        "current_candidate_is_adr0043_release_bootstrap": False,
        "direct_common_engine_bootstrap_established": True,
        "authority_acceptance_graph_established": False,
        "execution_influence_graph_established": False,
        "exact_source_byte_closure_established": False,
        "artifact_typed_occurrence_closure_established": False,
        "activation_blockers": [
            "registered_data_driven_dynamic_import_resolution",
            "complete_non_python_execution_dependency_closure",
            "exact_authority_acceptance_graph_and_negative_boundary_replay",
            "complete_instance_artifact_and_typed_occurrence_closure",
            "independent_four_closure_reconstruction_and_set_equality",
            "portable_package_and_out_of_package_trust_record",
            "fresh_released_scalar_a1_replay_and_human_activation",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "audit_version": AUDIT_VERSION,
        "audit_id": "scalar-a1-release-projection-boundary-sha256-" +
            _sha256(_canonical_bytes(body)),
        "body": body,
    }


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    path = _repo_file(repo, relative)
    return json.loads(open(path, encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "boundary audit has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "boundary audit failed its fixed schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseProjectionBoundaryRejected(
            "boundary audit differs from current exact source projection")
    return document


if __name__ == "__main__":
    print(_canonical_bytes(expected_document()).decode("utf-8"))
