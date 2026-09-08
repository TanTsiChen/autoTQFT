"""Executable known-category control for the existing realization handoffs.

This bounded study qualifies connections, not category discovery, a general
proposer, a production ED worker, or a thermodynamic TQFT identification.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np
import sympy as sp

from autotqft.evidence import exact_json, finite_symmetry
from autotqft.lattice.expressions import constant, load
from autotqft.lattice.model import interpret
from autotqft.lattice.target_handoff_example import bit_action, derive_pointed_data, LITERATURE
from autotqft.realization.category_input import export_category_input
from autotqft.realization.dense_reference import solve, local_projection
from autotqft.realization.proposal import file_binding, prepare_proposal
from autotqft.search import candidate, pointed_bicharacter


ROOT = Path(__file__).resolve().parents[3]
HU_COMMIT = "7c6329ed45817c318da4cd6b2d04760374198028"
HU_PATH = "lattice_numerics/harness/src/campaign/SpectrumMetrics.jl"
HU_SHA256 = "406cbb854eb91bce98529637b97792e922377614ae364da848e39de8e2019ce6"
MODEL_PATH = "harness/contracts/examples/lattice-v2/edge-qubits.json"
SEED_PATH = "docs/design/examples/pointed-target-proposal-input.json"
POINTS = {
    "reference": {"Jv": 1, "Jp": 1, "hx": 0, "hz": 0},
    "perturbed": {"Jv": 1, "Jp": 1, "hx": {"rational": [1, 13]}, "hz": {"rational": [1, 17]}},
    "product_control": {"Jv": 0, "Jp": 0, "hx": 1, "hz": 0},
}
SOURCE = """# Known construction and control family

On a square periodic cell complex put a qubit on each horizontal and vertical
edge. X, Y, Z are the usual Pauli matrices in the declared basis |0>, |1>.
Let A_v multiply X on the four edges incident on v; let B_p multiply Z on
the four boundary edges of p. Each vertex, face and edge is counted once.

H = -Jv sum_v A_v - Jp sum_p B_p - hx sum_e X_e - hz sum_e Z_e.

The attached physical instance fixes the sizes, periodic identifications,
factor ordering and coefficients. The reference point has positive Jv,Jp
and zero fields. The other points are a perturbation candidate and a product
control; the reference construction's conclusion is not extended to them.
Y is declared for local probes and does not occur in H.

The quantum-double construction takes Vec(Z2) as input and produces Z(Vec(Z2)).
The group of four anyon labels is not the microscopic gauge group.
Source: https://arxiv.org/abs/quant-ph/9707021v1
"""
JULIA_BRIDGE = """import JSON
include(ARGS[1])
using .SpectrumMetrics
input = JSON.parsefile(ARGS[2])
output = Dict{String, Any}()
for (name, data) in pairs(input)
    energies = Float64.(data["energies"])
    residuals = Float64.(data["quality"]["residuals"])
    radius = Float64(data["quality"]["ordered_energy_error_estimate"])
    n = length(energies)
    output[String(name)] = [(
        raw = analyze_spectrum(energies, residuals; q,
            enumerated_sectors=["full"], expected_sectors=["full"],
            requested_state_count=n, converged_state_count=n),
        ordered_bounds = conservative_bounds(energies, fill(radius, n), q),
    ) for q in 1:n]
end
write(ARGS[3], JSON.json((julia_version=string(VERSION), spectra=output)))
"""


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def known_categories(root, retained_controls=None):
    """Write known seeds, or reopen completed controls through the public reader."""
    source = root / "category-proposals"
    source.mkdir()
    seeds = json.loads((ROOT / SEED_PATH).read_text())
    targets, category_roots = [], {}
    for seed in seeds["targets"]:
        name = seed["id"]
        if name not in ("toric_code", "three_fermion"):
            raise ValueError("The selected known control collection changed.")
        parameter = pointed_bicharacter.build_parameter(seed["construction_coordinates"]["sign_bicharacter_matrix"])
        parameter_name = name + "-parameter.json"
        (source / parameter_name).write_bytes(exact_json.canonical_bytes(parameter))
        proposed = candidate.build_parameter_candidate(
            os.fspath(source), parameter_name, pointed_bicharacter.PARAMETER_SCHEMA,
            "symmetry_coordinate", "deterministic_constructor", "known-pointed-realization-control@v1")
        candidate_name = name + "-candidate.json"
        (source / candidate_name).write_bytes(exact_json.canonical_bytes(proposed))
        retained = (root if retained_controls is None else retained_controls) / ("category-" + name)
        if retained_controls is None:
            print("Verifying and retaining known input: " + name, flush=True)
            finite_symmetry.run_real(candidate_name, source_root=source, output_directory=retained)
        else:
            print("Reopening completed known input: " + name, flush=True)
        exported = export_category_input(retained)
        if exported["source_parameter"] != parameter:
            raise ValueError("The retained category is not the selected known control parameter.")
        category_roots[name] = retained
        data = derive_pointed_data(exported["complete_presentation"], exported["source_parameter"])
        targets.append({
            "id": name, "category_input": exported,
            "input_selection": {"method": "known_literature_control_not_source_blind_search",
                                "category_execution": "fresh_public_writer" if retained_controls is None else "read_only_completed_input",
                                "seed_binding": file_binding(ROOT / SEED_PATH)},
            "interpretation": {
                "profile": "checked_strict_V4_positive_pointed_example",
                "additional_structure": {"fusion_space_metric": "orthonormal",
                                         "evaluation_and_coevaluation": 1,
                                         "pivotal_dimensions": "all_positive_one", "twist": "theta_a=R(a,a)"},
                "data": data,
                "scope": "anyon/ribbon data; no absolute central-charge lift or registered TQFT admission",
            },
        })
    write_json(root / "targets.json", targets)
    return targets, category_roots


def construction_choice(target):
    """One reviewed rule; failure to match is not a realization obstruction."""
    matches = target["interpretation"]["data"]["z_vec_z2_matches_complete_nfr_in_declared_gauge"]
    return {
        "target": target["id"], "constructor_input": "Vec(Z2)", "actual_output": "Z(Vec(Z2))",
        "status": "reference_family_available" if matches else "no_matching_construction_in_this_rule",
        "scope": "complete N/F/R comparison in the declared gauge; no general gauge-equivalence search",
        "reference_scope": "positive Jv,Jp and zero fields; perturbations require separate evidence",
        "source": LITERATURE["quantum_double_and_edge_qubits"],
        "fallback": None if matches else "retain target for another construction/proposer; this is not nonrealizability",
    }


def source_conformance(document, expected_parameters):
    """Exhaustive independent formula action for this particular finite control."""
    model = interpret(document)
    if (model.geometry.shape != (2, 2) or model.dimension != 256 or
            document["instance"]["periodic"] != [True, True]):
        raise ValueError("This formula control requires the declared 2 by 2 periodic instance.")
    parameters = {key: constant(value) for key, value in expected_parameters.items()}
    for state in model.full_basis():
        expected = bit_action(state, model.geometry.shape, parameters, model.geometry.factors)
        actual = model.column(state)
        if any(sp.simplify(actual.get(ket, 0)-expected.get(ket, 0)) != 0 for ket in actual.keys() | expected.keys()):
            raise ValueError("Structured model disagrees with the independent source formula.")
    return {"status": "all_columns_match", "column_count": model.dimension,
            "scope": "this finite instance only; independent coordinate/Pauli action, not an independent eigensolver"}


def selected_prefixes(records, policy):
    """Rank-free numerical screening; all raw prefix records remain retained."""
    selected = []
    for record in records:
        raw, bounds = record["raw"], record["ordered_bounds"]
        q, gap, ratio = raw["q"], bounds["gap_lower"], bounds["ratio_upper"]
        if not raw["coverage"]["complete"] or gap is None or gap <= policy["energy_resolution"]:
            continue
        if q == 1 or (ratio is not None and ratio <= policy["multiplet_ratio_max"]):
            selected.append({"q": q, **bounds})
    return selected


def compare_target(target, selected):
    """Finite spectral compatibility only; no probability or phase acceptance."""
    q = len(target["interpretation"]["data"]["labels"])
    found = any(row["q"] == q for row in selected)
    return {
        "target": target["id"], "conditional_torus_dimension": q,
        "spectral_status": "compatible_prefix_present" if found else "no_compatible_prefix_under_selected_policy",
        "scope": "one finite periodic instance under a frozen spectral screen; no thermodynamic confirmation or refutation",
        "target_discrimination": "unresolved; equal torus dimension does not identify a category",
        "missing": ["finite-size scaling and stability", "other geometries/genus where supported",
                    "larger-support local indistinguishability", "anyon-sensitive measurements with readiness checks",
                    "TEE extraction with controlled regions and scale separation", "invertible response information"],
        "feedback": "retain for size and discriminator follow-up" if found else "record finite spectral tension; review candidate and size regime",
    }


def check_output(root, retained_controls=None):
    root = Path(root).resolve()
    if root == ROOT or ROOT in root.parents or root.exists():
        raise ValueError("Output must be a fresh directory outside the checkout.")
    if retained_controls is not None:
        for name in ("toric_code", "three_fermion"):
            retained = (Path(retained_controls) / ("category-" + name)).resolve()
            if root == retained or retained in root.parents:
                raise ValueError("Output cannot be inside a retained category, including through aliases.")


def run(root, *, hu_repository, julia, project, max_dimension, retained_controls=None):
    check_output(root, retained_controls)
    root.mkdir(parents=True, exist_ok=False)
    source = subprocess.run(["git", "-C", os.fspath(hu_repository), "show", HU_COMMIT+":"+HU_PATH],
                            check=True, capture_output=True).stdout
    if hashlib.sha256(source).hexdigest() != HU_SHA256:
        raise ValueError("Pinned hu SpectrumMetrics source changed.")
    (root / "SpectrumMetrics.jl").write_bytes(source)
    (root / "spectrum_bridge.jl").write_text(JULIA_BRIDGE, encoding="utf-8")
    policy = {"energy_resolution": 1e-8, "multiplet_ratio_max": 0.1,
              "scope": "selected control-study screen; not a universal phase criterion"}
    request = {
        "method": "complete dense reference; no sector restriction", "shape": [2, 2],
        "points": POINTS, "quality_tolerance": 1e-9, "max_dimension": max_dimension,
        "prefixes": "all q=1,...,D, including the uncovered final prefix", "screen": policy,
        "local_probes": "X,Y,Z at every factor for every numerically selected prefix; absolute projected deviation",
        "target_predictions_consumed_by_numerics": [],
    }
    write_json(root / "study-request.json", request)
    targets, category_roots = known_categories(root, retained_controls)
    choices = [construction_choice(target) for target in targets]
    write_json(root / "construction-choices.json", choices)
    eligible = [choice for choice in choices if choice["status"] == "reference_family_available"]
    if len(eligible) != 1:
        raise ValueError("The chosen two-target control needs exactly one matching reference construction.")
    (root / "proposal-source.md").write_text(SOURCE, encoding="utf-8")
    numerics, results = {}, {}
    for name, parameters in POINTS.items():
        folder = root / name
        folder.mkdir()
        document = json.loads((ROOT / MODEL_PATH).read_text())
        document["instance"]["parameters"] = deepcopy(parameters)
        document["local_spaces"]["Q"]["operators"]["Y"] = {"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]}
        document["source_map"] = {"input": {"path": MODEL_PATH, **file_binding(ROOT / MODEL_PATH)},
                                  "changes": ["Bind the declared study point; add onsite Y for probes without changing H."]}
        model_file = folder / "model.json"
        write_json(model_file, document)
        proposal = prepare_proposal(
            model_file, root / "proposal-source.md", method="reviewed_construction_with_declared_control_points",
            assembly_notes=["Reuse the existing v2 edge-qubit definition and mechanical domains.",
                            "Instantiate this study point; source fidelity is checked separately on every basis column."],
            category_root=category_roots[eligible[0]["target"]],
            construction_relation={"reference": eligible[0], "point_role": name,
                                   "point_realization_status": "not_inferred_from_reference_construction"})
        write_json(folder / "proposal.json", proposal)
        conformance = source_conformance(load(model_file), parameters)
        write_json(folder / "conformance.json", conformance)
        print("Solving complete finite reference: " + name, flush=True)
        result = solve(load(model_file), max_dimension=max_dimension, tolerance=request["quality_tolerance"])
        np.savez(folder / "states.npz", hamiltonian=result.matrix, energies=result.energies, states=result.states)
        results[name] = result
        numerics[name] = result.summary()
        numerics[name]["model_binding"] = file_binding(model_file)
        numerics[name]["arrays"] = {"path": name + "/states.npz", **file_binding(folder / "states.npz")}
        write_json(folder / "numerics.json", numerics[name])
    write_json(root / "spectrum-input.json", numerics)
    command = [julia, "--startup-file=no", "--history-file=no", "--project="+os.fspath(project),
               os.fspath(root / "spectrum_bridge.jl"), os.fspath(root / "SpectrumMetrics.jl"),
               os.fspath(root / "spectrum-input.json"), os.fspath(root / "spectrum-output.json")]
    print("Analyzing all spectrum prefixes with pinned hu SpectrumMetrics", flush=True)
    with (root / "spectrum-process.log").open("w") as log:
        subprocess.run(command, check=True, stdout=log, stderr=subprocess.STDOUT,
                       env=dict(os.environ, JULIA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"))
    spectra = json.loads((root / "spectrum-output.json").read_text())
    cases = {}
    for name, result in results.items():
        selected = selected_prefixes(spectra["spectra"][name], policy)
        probes = []
        for prefix in selected:
            for factor in result.model.geometry.factors:
                for operator in ("X", "Y", "Z"):
                    matrix, deviation = local_projection(result, factor, operator, q=prefix["q"])
                    probes.append({"q": prefix["q"], "factor": factor, "operator": operator,
                                   "projected_matrix": {"real": matrix.real.tolist(), "imaginary": matrix.imag.tolist()},
                                   "absolute_scalar_deviation_norm": deviation})
        write_json(root / name / "local-probes.json", probes)
        cases[name] = {
            "numerical_ground_multiplicity_at_resolution": int(np.count_nonzero(result.energies-result.energies[0] <= policy["energy_resolution"])),
            "selected_prefixes": selected,
            "local_probe_maxima": [{"q": row["q"], "max_absolute_scalar_deviation_norm":
                                     max(p["absolute_scalar_deviation_norm"] for p in probes if p["q"] == row["q"])} for row in selected],
            "local_scope": "single-site Pauli basis only; q=1 is scalar automatically; no general local indistinguishability claim",
            "comparisons": [compare_target(target, selected) for target in targets],
        }
    report = {
        "status": "completed_known_category_finite_reference_control",
        "scope": "development evidence for handoff connections; not a DB release or a thermodynamic phase result",
        "hu": {"revision": HU_COMMIT, "path": HU_PATH, "sha256": HU_SHA256,
               "julia_version": spectra["julia_version"], "role": "actual unchanged spectrum diagnostics; production ED worker not invoked"},
        "energy_error_scope": "full-basis floating-point error estimate supplied to hu interval arithmetic; no rigorous interval certificate",
        "request_binding": file_binding(root / "study-request.json"), "cases": cases,
        "source_files": {path: file_binding(ROOT / path) for path in (
            "prototype/autotqft/realization/reference_study.py",
            "prototype/autotqft/realization/dense_reference.py",
            "prototype/autotqft/realization/proposal.py",
            "prototype/autotqft/realization/category_input.py",
            "prototype/autotqft/lattice/target_handoff_example.py",
            "prototype/autotqft/lattice/model.py",
            "prototype/autotqft/lattice/operators.py",
            "prototype/autotqft/lattice/couplings.py",
            "prototype/autotqft/lattice/geometry.py",
            "prototype/autotqft/lattice/expressions.py", MODEL_PATH, SEED_PATH)},
        "unexecuted": ["size scaling", "DMRG", "TEE", "modular S/T", "dynamics", "experimental protocols"],
    }
    write_json(root / "report.json", report)
    lines = ["# Known-category finite reference study", "", report["scope"], "",
             "| Point | q | Splitting | Isolation gap | Maximum single-site scalar deviation |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for name, case in cases.items():
        for prefix, local in zip(case["selected_prefixes"], case["local_probe_maxima"]):
            lines.append(f"| {name} | {prefix['q']} | {prefix['splitting']:.8g} | {prefix['gap']:.8g} | {local['max_absolute_scalar_deviation_norm']:.8g} |")
    lines += ["", "All numerically screened prefixes are shown; no target rank selected their measurement.",
              "The complete spectra, state columns, quality diagnostics and all prefix analyses are retained.", "",
              "The two supplied targets both conditionally predict torus dimension four. These spectral data do not distinguish their different twists.",
              "Construction matching is separate: only the checked Z(Vec(Z2)) match supplies this reference family.", "",
              "Single-site Pauli probes do not establish general local indistinguishability. Every q=1 projection is scalar automatically.",
              "One geometry and size cannot establish a thermodynamic gap, stability, or the full low-energy TQFT.",
              "TEE, modular S/T, dynamics and experimental protocols were not measured. See report.json for scoped comparisons and feedback."]
    (root / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Fresh external run directory")
    parser.add_argument("--hu-git-repo", type=Path, required=True, help="Git repository containing the pinned hu source object")
    parser.add_argument("--julia", default=os.environ.get("JULIA_BIN"))
    parser.add_argument("--project", default=os.environ.get("JULIA_VERIFY_PROJECT"))
    parser.add_argument("--max-dimension", type=int, required=True, help="Explicit budget for this dense reference run only")
    parser.add_argument("--retained-controls", type=Path, help="Read-only parent of completed category-toric_code and category-three_fermion roots; otherwise verify fresh seeds")
    args = parser.parse_args(argv)
    if not args.julia or not args.project or args.max_dimension < 256:
        parser.error("Supply Julia/project and a reference budget covering this dimension-256 control.")
    root = args.output.resolve()
    try:
        check_output(root, args.retained_controls)
    except ValueError as exc:
        parser.error(str(exc))
    try:
        run(root, hu_repository=args.hu_git_repo.resolve(), julia=args.julia,
            project=args.project, max_dimension=args.max_dimension,
            retained_controls=None if args.retained_controls is None else args.retained_controls.resolve())
    except Exception as exc:
        if root.is_dir():
            write_json(root / "incomplete.json", {"status": "incomplete_run_not_physical_refutation", "failure_type": type(exc).__name__})
        raise
    print("Completed bounded reference control; see report.json", flush=True)


if __name__ == "__main__":
    main()
