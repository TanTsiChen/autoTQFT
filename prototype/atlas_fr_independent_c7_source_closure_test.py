"""Mechanical completeness check for the independent-C7 math closure."""

import ast
import importlib
import json
import os
import subprocess
import sys

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v17 as SCANNER


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WRAPPER = os.path.join(HERE, "solver_verifier_cr1_independent_c7.py")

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


def _derived_paths():
    modules = SCANNER._registered_module_closure(
        REPO, "atlas_fr_independent_c7", set())
    paths = set(modules.values())
    extra_maps = [ROOT._MODULE_DATA_DEPENDENCIES]
    for version in range(2, 23):
        try:
            module = importlib.import_module(
                "atlas_validator_component_registry_v%d" % version)
        except ModuleNotFoundError:
            continue
        extra_maps.append(getattr(module, "_EXTRA_DATA_DEPENDENCIES", {}))
    for module_name in modules:
        for mapping in extra_maps:
            paths.update(mapping.get(module_name, ()))
    paths.update(EXPLICIT_ENVIRONMENT)
    paths.update(REQUIRED_IMPORT_TIME_DATA)
    return paths


def main():
    declared = _declared_paths()
    derived = _derived_paths()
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
