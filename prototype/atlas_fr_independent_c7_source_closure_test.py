"""Mechanical completeness check for the independent-C7 math closure."""

import ast
import json
import os
import subprocess
import sys

import atlas_validator_component_registry as ROOT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WRAPPER = os.path.join(
    HERE, "category_l0_exact_independent_c7_archive_core_candidate.py")

EXPLICIT_ENVIRONMENT = {
    "requirements.txt",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
}
REQUIRED_IMPORT_TIME_DATA = {
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.json",
}
EXPLICIT_NON_PYTHON_AND_IMPORT_DATA = (
    EXPLICIT_ENVIRONMENT | REQUIRED_IMPORT_TIME_DATA | {
        "prototype/identity_domain_registry_proposal.json",
        "prototype/jl/atlas_f_primary_artifact_driver.jl",
        "prototype/jl/atlas_r_primary_artifact_driver.jl",
        "prototype/jl/src/AtlasFIndependent.jl",
        "prototype/jl/src/AtlasRIndependent.jl",
        "prototype/jl/src/CanonicalIdentity.jl",
        "prototype/jl/src/Verify.jl",
        "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
        "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
        "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
        "prototype/schemas/exact_runtime_attestation_v1.schema.json",
        "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
        "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
        "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
        "prototype/schemas/spec_v3.schema.json",
    }
)
PROHIBITED = (
    b'include(joinpath(@__DIR__, "src", "Spine.jl"))',
    b'include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))',
    b'include(joinpath(@__DIR__, "src", "CanonicalGaugeLattice.jl"))',
    b"atlas_fr_receipt_backed_subject_driver.jl",
)


def _observed_import_time_data():
    script = r'''
import builtins
import json
import os

repo = os.path.realpath(os.getcwd())
opened = []
production_open = builtins.open

def traced_open(file, *args, **kwargs):
    try:
        path = os.path.realpath(os.fspath(file))
        if path.startswith(repo + os.sep) and path.endswith(".json"):
            opened.append(os.path.relpath(path, repo))
    except (OSError, TypeError, ValueError):
        pass
    return production_open(file, *args, **kwargs)

builtins.open = traced_open
try:
    import atlas_fr_independent_c7
finally:
    builtins.open = production_open
print(json.dumps(sorted(set(opened)), separators=(",", ":")))
'''
    environment = dict(os.environ)
    environment["PYTHONPATH"] = HERE
    completed = subprocess.run(
        [sys.executable, "-B", "-c", script], cwd=REPO,
        env=environment, check=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    return set(json.loads(completed.stdout))


def _declared_paths():
    tree = ast.parse(open(WRAPPER, encoding="utf-8").read())
    assignment = next(
        node for node in tree.body
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and
            target.id == "_MATH_COMPONENT_FILES"
            for target in node.targets))
    rows = ast.literal_eval(assignment.value)
    assert isinstance(rows, tuple)
    assert rows == tuple(sorted(rows))
    assert len(rows) == len(set(rows))
    return set(rows)


def _static_module_paths():
    pending = ["atlas_fr_independent_c7"]
    modules = {}
    while pending:
        module = pending.pop()
        if module in modules:
            continue
        relative = ROOT._local_module_path(REPO, module)
        assert relative is not None
        raw = open(os.path.join(REPO, relative), "rb").read()
        candidates, dynamic_import, relative_import = (
            ROOT._exact_import_syntax(relative, raw))
        assert not dynamic_import
        assert not relative_import
        imports = {
            candidate for candidate in candidates
            if ROOT._local_module_path(REPO, candidate) is not None
        }
        modules[module] = relative
        pending.extend(
            imported for imported in imports if imported not in modules)
    return set(modules.values())


def _derived_paths():
    return _static_module_paths() | EXPLICIT_NON_PYTHON_AND_IMPORT_DATA


def main():
    declared = _declared_paths()
    derived = _derived_paths()
    assert EXPLICIT_ENVIRONMENT <= EXPLICIT_NON_PYTHON_AND_IMPORT_DATA
    assert REQUIRED_IMPORT_TIME_DATA <= EXPLICIT_NON_PYTHON_AND_IMPORT_DATA
    assert declared == derived
    assert _observed_import_time_data() == {
        "prototype/atlas_subject_artifact_current_candidate.json",
        "prototype/identity_domain_registry_current_candidate.json",
        "prototype/identity_domain_registry_proposal.json",
    }
    for relative in sorted(declared):
        raw = open(os.path.join(REPO, relative), "rb").read()
        assert not any(token in raw for token in PROHIBITED)
    print(
        "atlas_fr_independent_c7_source_closure_test: all %d imported "
        "source/data/environment files are declared exactly and primary C7 "
        "orbit sources are absent" % len(declared))


if __name__ == "__main__":
    main()
