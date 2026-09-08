"""Export one concrete target/proposal/request example through public readers.

This claim-scoped exporter supports the two previously reviewed strict V4
sign-bicharacter records. It is not a general TQFT interpreter, category
verifier, database writer, numerical solver or admission mechanism.
"""

from collections import defaultdict
from copy import deepcopy
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess

import sympy as sp

from autotqft.evidence.finite_symmetry import reopen, inspect_retained_result
from autotqft.verification.scalar_spec import validate_complete
from .expressions import constant, load
from .model import interpret
from .render import expression, render


REPO = Path(__file__).resolve().parents[3]
EXAMPLES = REPO / "docs/design/examples"
SOURCES = (
    ("toric_code", "deterministic-01", "0edd22b8952794a172476841f42efae92da5d2d086b87180df2f42c248228689"),
    ("three_fermion", "llm-guided-04", "de4bff9450a4d66a9981641b03b860570bad9d0cd5fc3c5a3037828184e66587"),
)
LITERATURE = {
    "pointed_trace": "https://arxiv.org/abs/2005.05243v1",
    "ribbon_and_gauss_sum": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
    "quantum_double_and_edge_qubits": "https://arxiv.org/abs/quant-ph/9707021v1",
    "topological_entanglement_entropy": "https://arxiv.org/abs/hep-th/0510092v2",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value):
    value = sp.Rational(value)
    return int(value) if value.q == 1 else {"rational": [int(value.p), int(value.q)]}


def derive_pointed_data(spec, parameter):
    """A checked positive ribbon interpretation of this strict pointed profile.

    The retained receipt establishes complete braided N/F/R. Positivity,
    rigidity and the selected pivotal/ribbon convention here use orthonormal
    one-dimensional fusion spaces, F=1, evaluation/coevaluation=1, d=1 and
    theta_a=R(a,a). These are explicit additional structure, not receipt fields.
    """
    validate_complete(spec)
    labels = spec["labels"]
    require(len(labels) == 4 and labels[0] == spec["unit"], "Unsupported pointed interpretation profile.")
    require(all(value == {"rat": [1, 1]} for value in spec["F"].values()), "This example requires F=1.")
    expected_n = {(labels[a], labels[b], labels[a ^ b], 1) for a, b in product(range(4), repeat=2)}
    require(set(map(tuple, spec["N"])) == expected_n, "Fusion does not match the declared V4 coordinates.")
    matrix = parameter["body"]["matrix"]
    require(len(matrix) == 2 and all(len(row) == 2 and all(type(x) is int and x in (0, 1) for x in row)
                                   for row in matrix), "Invalid sign-bicharacter matrix.")
    r = []
    for a in range(4):
        row = []
        for b in range(4):
            key = f"{labels[a]}|{labels[b]}|{labels[a ^ b]}"
            value = sp.Integer(1) if a == 0 or b == 0 else sp.Rational(*spec["R"][key]["rat"])
            exponent = sum(((a >> i) & 1)*matrix[i][j]*((b >> j) & 1) for i, j in product(range(2), repeat=2))
            require(value == (-1)**exponent, "Stored R disagrees with the archived construction coordinates.")
            row.append(value)
        r.append(row)
    dimensions = [sp.Integer(1)]*4
    total_dimension = sp.sqrt(sum(d*d for d in dimensions))
    twists = [r[a][a] for a in range(4)]
    s = sp.Matrix(4, 4, lambda a, b: r[a][b]*r[b][a]/total_dimension)
    require(s*s.H == sp.eye(4), "The selected braided category is not nondegenerate in this convention.")
    for a, b in product(range(4), repeat=2):
        require(twists[a ^ b] == r[a][b]*r[b][a]*twists[a]*twists[b], "Ribbon balancing failed.")
    xi = sum(d*d*theta for d, theta in zip(dimensions, twists))/total_dimension
    require(xi in (1, -1), "Unsupported central-charge phase.")
    require((s*sp.diag(*twists))**3 == xi*s**2, "Projective modular relation failed.")
    lagrangians = [[labels[0], labels[a]] for a in range(1, 4) if twists[a] == 1]
    double_r = [[(-1)**(((a >> 1) & 1)*(b & 1)) for b in range(4)] for a in range(4)]
    return {
        "labels": labels,
        "group_coordinates": [[a & 1, (a >> 1) & 1] for a in range(4)],
        "fusion_table": [[labels[a ^ b] for b in range(4)] for a in range(4)],
        "duals": labels,
        "quantum_dimensions": list(map(exact, dimensions)),
        "total_quantum_dimension": exact(total_dimension),
        "topological_entanglement_entropy": {
            "status": "theory_prediction_not_a_lattice_measurement",
            "gamma_nats": {"log_base": "e", "argument": exact(total_dimension)},
            "definition": "gamma = ln(D), D = sqrt(sum_a d_a^2), using the anyons of the interpreted output TQFT",
            "entropy_convention": "von Neumann; S(A) = alpha*boundary_length - gamma + corrections",
            "applicability": ["2+1D unitary modular gapped phase", "ground state, contractible disk in the vacuum sector",
                              "region and complement scales large compared with the correlation length; controlled boundary and finite-size corrections"],
            "inference_scope": "Total quantum dimension only; equal gamma does not identify equal categories.",
            "source": LITERATURE["topological_entanglement_entropy"],
        },
        "R_table": [[exact(x) for x in row] for row in r],
        "normalized_S": [[exact(s[a, b]) for b in range(4)] for a in range(4)],
        "twists": list(map(exact, twists)),
        "multiplicative_central_charge": exact(xi),
        "chiral_central_charge_mod_8": 0 if xi == 1 else 4,
        "transparent_simple_objects": [labels[a] for a in range(4) if all(2*s[a, b] == 1 for b in range(4))],
        "lagrangian_subgroups_in_this_pointed_profile": lagrangians,
        "z_vec_z2_matches_complete_nfr_in_declared_gauge": r == double_r,
        "checks": {"fusion_products": 16, "stored_nonunit_F_coordinates": len(spec["F"]),
                   "stored_nonunit_R_coordinates": len(spec["R"]), "full_R_entries": 16,
                   "balancing_equations": 16, "normalized_S_unitarity": True, "projective_modular_relation": True},
    }


def target_view(name, member, expected_hash, root):
    reopened = reopen(root / member)
    inspected = inspect_retained_result(root / member, reopened)
    require(sha(inspected["complete_spec_raw"]) == expected_hash, "This example received a different category record.")
    spec = json.loads(inspected["complete_spec_raw"])
    parameter = json.loads(inspected["source_parameter_raw"])
    candidate = json.loads(inspected["source_candidate_raw"])
    data = derive_pointed_data(spec, parameter)
    artifacts = inspected["result"]["body"]["artifacts"]
    return {
        "id": name,
        "source_evidence": {
            "result": inspected["result_reference"],
            "complete_presentation": inspected["complete_presentation_reference"],
            "verification_receipt": artifacts["verification_receipt"],
            "identity_kernel": artifacts["identity_kernel"],
            "braided_identity": reopened["braided_category_identity_id"],
            "source_parameter": inspected["parameter_reference"],
            "source_candidate": inspected["candidate_reference"],
            "origin": candidate["body"]["origin"],
            "collection_source_revision": "e3e5edf3e3d8f729afdf3f3d852be1a058556463",
            "public_reopen": "PASS",
        },
        "complete_presentation": spec,
        "presentation_conventions": {
            "format": "spec@v3 scalar@v1",
            "N_row": "[a,b,c,multiplicity]; omitted triples have zero multiplicity",
            "F_key": "a|b|c|d|e|f: channels (a*b->e, e*c->d) and (b*c->f, a*f->d)",
            "R_key": "a|b|c: braiding a,b in output channel c",
            "unit_normalization": "Unit F/R are 1 and omitted; all nonunit admissible F/R coordinates are present.",
            "scalar": "rat=[numerator,denominator] in the source presentation; rational=[numerator,denominator] in the derived lattice-facing values",
            "entropy_prediction": "gamma_nats={log_base:e, argument:x} denotes the exact natural logarithm ln(x). This target value is not part of the Hamiltonian scalar grammar.",
            "embedding": "Exact rational numbers in the standard real embedding into C",
        },
        "construction_coordinates": {"family": parameter["body"]["family"], "sign_bicharacter_matrix": parameter["body"]["matrix"],
                                     "meaning": "Coordinates used to construct this category; not a microscopic lattice symmetry or automatically the gauge group of a quantum-double model."},
        "TQFTPresentation": {
            "kind": "positive_pointed_modular_category_RT_interpretation",
            "interpretation_status": "exact_checks_in_this_bounded_example; not_a_registered_TQFT_construction_or_admission_record",
            "additional_structure": {"fusion_space_metric": "orthonormal", "evaluation_and_coevaluation": 1,
                                     "pivotal_dimensions": "all_positive_one", "twist_convention": "theta_a=R(a,a)"},
            "derived_data": data,
            "scope": "Anyon/ribbon data and projective modular relations. A framed T matrix including an absolute central-charge lift is not supplied.",
        },
        "RealizationTargetSpec": {
            "spatial_dimension": 2, "spacetime_dimension": 3,
            "microscopic_class": "bosonic_local_tensor_product_Hermitian_equilibrium",
            "transparent_sector": "vacuum_only", "spin_structure": "not_required_for_this_bosonic_target",
            "orientation": "fixed", "mirror_equivalence": "not_quotiented", "imposed_microscopic_symmetry": [],
            "invertible_stacking": "not_quotiented; absolute_invertible_response_remains_unresolved",
            "requested_scope": "initial_anyon_ribbon_discrimination; full_physical_TQFT_identification_remains_open",
            "proposal_constraints": "Strictly two-dimensional finite-range local candidates for this study; commuting-projector form is optional.",
            "gap_and_region": "A candidate point may be proposed. A thermodynamic gap or stable parameter region needs separate evidence.",
            "anomaly_scope": "No symmetry anomaly is asserted or classified. Nonzero c mod 8 is not treated as an obstruction to a general strictly two-dimensional Hamiltonian.",
        },
        "proposal_guidance": {
            "available_inputs": ["complete N/F/R", "construction coordinates and origin", "positive ribbon convention", "exact derived discriminators", "total quantum dimension and conditional TEE prediction", "candidate Lagrangian subgroups"],
            "quantum_double_route": {
                "constructor_input": {"fusion_category": "Vec(Z2)", "group_order": 2, "fusion_table": [[0, 1], [1, 0]], "associator": "1 on all triples"},
                "actual_output": "Z(Vec(Z2))", "output_rank": 4,
                "target_relation": "complete N/F/R match in stated gauge" if data["z_vec_z2_matches_complete_nfr_in_declared_gauge"] else "does not produce this target",
                "matching_coordinates": "label coordinates (charge,flux); R(a,b)=(-1)^(flux_a*charge_b)",
                "projector_convention": "Pv=(I+star_X)/2; Pp=(I+face_Z)/2",
                "energy_normalization": "At zero fields, -Jv*sum(star_X)-Jp*sum(face_Z) = -2*Jv*sum(Pv)-2*Jp*sum(Pp)+(Nv*Jv+Np*Jp)*I.",
                "source": LITERATURE["quantum_double_and_edge_qubits"],
                "guarantee_scope": "Literature reference construction at zero fields and positive star/face coefficients; perturbed candidates require assessment.",
            },
            "center_of_entire_underlying_fusion_category": {"input": "Vec((Z2)^2)", "output_rank": len(spec["labels"])**2,
                                                         "target_relation": "rank mismatch; not the intended rank-four target"},
            "other_routes": "General noncommuting lattice proposals and complementary wire/continuum/action routes remain open; no additional construction is selected here.",
        },
        "requested_but_missing": [
            {"datum": "absolute_chiral_central_charge_and_invertible_response", "status": "REQUEST_NOT_RUN", "impact": "No complete physical-TQFT or invertible-stacking identification."},
            {"datum": "registered_target_interpretation_and_admission", "status": "REQUEST_NOT_RUN", "impact": "This is an exploratory interface example, not production admission."},
            {"datum": "numerical_topological_observations", "status": "REQUEST_NOT_RUN", "impact": "Predictions and construction guidance supply no measured lattice evidence."},
        ],
    }


def bit_action(state, shape, parameters, factors):
    """Independent coordinate/Pauli formula; no resolved terms or local matrices."""
    index = {factor: i for i, factor in enumerate(factors)}
    result = defaultdict(lambda: sp.Integer(0))
    def edge(x, y, direction):
        return index[((x % shape[0], y % shape[1]), direction)]
    for x, y in product(range(shape[0]), range(shape[1])):
        flipped = list(state)
        for i in (edge(x, y, "h"), edge(x-1, y, "h"), edge(x, y, "v"), edge(x, y-1, "v")):
            flipped[i] ^= 1
        result[tuple(flipped)] -= parameters["Jv"]
        result[state] -= parameters["Jp"]*(-1)**sum(state[i] for i in (
            edge(x, y, "h"), edge(x+1, y, "v"), edge(x, y+1, "h"), edge(x, y, "v")))
    for i in range(len(state)):
        flipped = state[:i]+(1-state[i],)+state[i+1:]
        result[flipped] -= parameters["hx"]
        result[state] -= parameters["hz"]*(-1)**state[i]
    return {state: sp.expand(value) for state, value in result.items() if value != 0}


def region_binding(model, region):
    """Resolve one finite-factor region for the study request; no state extraction."""
    require(isinstance(region, list), "Region factors must be an explicit list.")
    members = []
    for item in region:
        require(isinstance(item, list) and len(item) == 2 and isinstance(item[0], list)
                and len(item[0]) == model.geometry.dimension
                and all(type(x) is int for x in item[0]) and isinstance(item[1], str),
                "Malformed region factor key.")
        factor = (tuple(item[0]), item[1])
        require(factor in model.geometry.index, "Unknown region factor; use representative keys.")
        members.append(model.geometry.index[factor])
    require(len(members) == len(set(members)), "Duplicate region factor.")
    region_indices = sorted(members)
    complement_indices = [i for i in range(len(model.assignment)) if i not in members]
    dimensions = [model.spaces[name].dimension for name in model.assignment]
    require(all(d is not None for d in dimensions), "This state-output example requires finite local dimensions.")
    return {"reference_factor_order": model.geometry.factors, "local_dimensions": dimensions,
            "region_reference_indices": region_indices, "complement_reference_indices": complement_indices,
            "coefficient_matrix_shape": [int(sp.prod(dimensions[i] for i in indices))
                                         for indices in (region_indices, complement_indices)],
            "product_dimension": model.dimension}


def check_model_and_request(model_document, request):
    require(request["numerical_input_policy"]["target_data_available_to_solver"] == [], "Target predictions entered numerical input.")
    require(request["numerical_input_policy"]["implementation"] is None, "This design example must not claim a selected solver.")
    output = request["numerical_input_policy"]["state_output"]
    require(output["kind"] == "pure_state_columns" and output["basis"] == "model_reference_product_basis"
            and output["axes"] == ["basis_row", "state"], "Wrong state-output convention for this example.")
    counts = []
    for point, parameters in request["parameter_points"].items():
        document = deepcopy(model_document)
        document["instance"]["parameters"] = parameters
        model = interpret(document)
        for ket in model.full_basis():
            expected = bit_action(ket, model.geometry.shape, {k: constant(v) for k, v in parameters.items()}, model.geometry.factors)
            require(model.column(ket) == expected, f"Source action mismatch at {point}.")
        counts.append({"point": point, "complete_columns_checked": model.dimension, "shape": model.geometry.shape})
    stages = set()
    stage_specs = {}
    instances = []
    regions = []
    for stage in request["stages"]:
        require(set(stage["depends_on"]) <= stages and stage["id"] not in stages, "Invalid stage dependency.")
        stages.add(stage["id"])
        for instance in stage.get("instances", []):
            document = deepcopy(model_document)
            document["instance"]["shape"] = instance["shape"]
            document["instance"]["parameters"] = request["parameter_points"][instance["point"]]
            model = interpret(document)  # Count only; no larger basis/matrix construction.
            instances.append({"stage": stage["id"], **instance, "dimension": model.dimension})
        if stage["kind"] == "ordinary_region_entropy_conformance":
            require(stage["source_stage"] in stage["depends_on"] and stage["source_stage"] in stage_specs,
                    "Region request lacks its source-stage dependency.")
            require(stage["states"] == "all_returned_individually" and stage["complement"] == "all_other_model_factors",
                    "Wrong state or complement convention for this example.")
            require(stage["entropy_definition"] == {"type": "von_Neumann", "log_base": "e", "unit": "nat",
                                                    "normalization": "total_subsystem_entropy"},
                    "Wrong ordinary entropy definition for this example.")
            for instance in stage_specs[stage["source_stage"]]["instances"]:
                document = deepcopy(model_document)
                document["instance"]["shape"] = instance["shape"]
                document["instance"]["parameters"] = request["parameter_points"][instance["point"]]
                binding = region_binding(interpret(document), stage["region_factors"])
                regions.append({"stage": stage["id"], "source_stage": stage["source_stage"], **instance, **binding})
        stage_specs[stage["id"]] = stage
    return {"action_comparisons": counts, "planned_instances": instances, "region_bindings": regions,
            "eigensolves": 0, "entropies_measured": 0}


def readable(document):
    lines = ["# Verified targets, a lattice candidate and a staged request", "",
             "Generated development example. The logical sections reuse the existing target and realization contracts; they are not released schemas or admission records.", "",
             "This study view presents three separate inputs together: category/TQFT targets and predictions, a physical lattice model, and numerical requests. The model file remains usable without either target or measurement data; the combined study is not a lattice contract.", "",
             "## Category inputs", "",
             "The complete N/F/R, source parameters, origins and exact evidence references are retained in `pointed-target-proposal-input.json`. Unit coordinates follow the explicitly stated source convention.", "",
             "| Target | Origin | Twists | c mod 8 | Lagrangian subgroups | Z(Vec(Z2)) relation |", "|---|---|---|---|---|---|"]
    for target in document["targets"]:
        data = target["TQFTPresentation"]["derived_data"]
        lines.append(f"| {target['id']} | {target['source_evidence']['origin']['producer_kind']} | `{data['twists']}` | {data['chiral_central_charge_mod_8']} | `{data['lagrangian_subgroups_in_this_pointed_profile']}` | {target['proposal_guidance']['quantum_double_route']['target_relation']} |")
    for target in document["targets"]:
        data = target["TQFTPresentation"]["derived_data"]
        lines += ["", f"### {target['id']}", "", f"Labels: `{data['labels']}`; coordinates: `{data['group_coordinates']}`.",
                  f"Fusion table: `{data['fusion_table']}`.", f"All admissible F values are 1. Complete R table: `{data['R_table']}`.",
                  "", "Normalized S in that label order:", "",
                  "| Row / column | "+" | ".join(data["labels"])+" |", "|---|"+"---|"*4]
        lines += ["| "+label+" | "+" | ".join(expression(x) for x in row)+" |"
                  for label, row in zip(data["labels"], data["normalized_S"])]
        lines += [
                  "", "The retained verifier receipt covers braided N/F/R. This example additionally checks the stated positive pointed ribbon convention, balancing, nondegeneracy and projective modular relations.",
                  "", "Requested but missing:", ""]
        lines += [f"- `{item['datum']}`: {item['status']}. {item['impact']}" for item in target["requested_but_missing"]]
    lines += ["", "## Topological entanglement entropy prediction", "",
              "For the stated unitary modular interpretation, D = sqrt(sum_a d_a^2) and gamma = ln(D). The exact `gamma_nats` record encodes the logarithm by its base and argument, independently of the Hamiltonian scalar grammar.", ""]
    for target in document["targets"]:
        data = target["TQFTPresentation"]["derived_data"]
        gamma = data["topological_entanglement_entropy"]["gamma_nats"]
        lines += [f"- `{target['id']}`: D = {data['total_quantum_dimension']}; gamma = ln({gamma['argument']}) nats."]
    lines += ["", "The positive gamma enters disk entropy as S(A) = alpha*boundary_length - gamma + corrections. Its use requires an appropriate ground state, a vacuum contractible region and adequate scale separation. See [Kitaev and Preskill]("+LITERATURE["topological_entanglement_entropy"]+").", "",
              "Both targets have the same TEE prediction: it checks total-dimension consistency but cannot discriminate this pair. For the quantum-double route, use dimensions of its output Z(Vec(Z2)), not those of its Vec(Z2) constructor input. A fitted finite-size constant is not automatically gamma.", "",
              "## Construction and candidate", "",
              "The target fusion group `(Z2)^2` differs from the `Z2` input to the selected quantum-double construction. Centering the entire underlying `Vec((Z2)^2)` instead produces rank 16. The three-fermion target is not produced by this quantum-double seed; this does not exclude general two-dimensional lattice constructions.", "",
              "The physical candidate is [the explicit edge-qubit family](toric-code-lattice-model.md). At zero fields it implements the reference star/plaquette formula. Nonzero fields define a candidate requiring assessment; the source theorem is not a verdict about that parameter point.", "",
              "## Numerical request", "",
              "The separate [request](pointed-target-study-request.json) supplies no target S, twists, TEE value or expected ground-space dimension to the numerical consumer. Parameter points and initial allocations are explicit design choices. The numerical implementation is not selected.", "",
              "| Stage | Instances / requested work | Required return |", "|---|---|---|"]
    for stage in document["numerical_request"]["stages"]:
        lines.append(f"| {stage['id']} | `{stage.get('instances', [])}`; {stage['kind']} | {'; '.join(stage.get('return', stage.get('missing_inputs', [])))} |")
    lines += ["", "The definition checks compare all 256 columns at each of two parameter points. Larger planned instances are only interpreted for their dimensions. No spectrum, eigenvector, entanglement or modular matrix was numerically computed by this export.", "",
              "The requested state output is a D by K complex array of pure-state columns in the model's reference product basis (last local index varying fastest). State IDs, energies and residuals follow column order; the consumer retains its native-to-reference conversion. A square array is still a collection of states, not a density matrix.", "",
              "The ordinary region request uses the literal physical factors `[[[0,0],\"h\"],[[0,0],\"v\"]]` and their complete complement. It requests total von Neumann entropy in nats for each retained screen state individually. The exporter resolves these bindings without computing entropy:", "",
              "| Source point / shape | Region indices | Complement indices | Regrouped coefficient shape |", "|---|---|---|---|"]
    for binding in document["executed_checks"]["region_bindings"]:
        lines.append(f"| {binding['point']} / `{binding['shape']}` | `{binding['region_reference_indices']}` | `{binding['complement_reference_indices']}` | `{binding['coefficient_matrix_shape']}` |")
    lines += ["", "The [worked handoff](../lattice-contract-consumer-requirements.md#worked-pure-state-and-region-handoff) defines row indexing, partial trace, quality checks and the physical meaning of every selector. This is an interface test, not an area-law fit or TEE estimate. Different bases of a degenerate subspace need not have the same individual entropies.", "",
              "TEE and modular/anyon discrimination are separate conditional follow-ups. An unavailable S/T method does not block an otherwise applicable entropy study. TEE still needs explicit regions and unions, state/sector choice, an estimator and size/correlation-length checks; the ordinary test region does not establish these requirements.", "",
              "## Discrimination and review points", "",
              "The two exact targets share fusion rules, dimensions, TEE and labelled S. Agreement with these predictions would leave both in consideration; twists distinguish this pair. Their predictions are not lattice observations, and the pair is not an exhaustive list of physical phases.", "",
              "The initial study asks about anyon/ribbon data. Absolute chiral response and invertible stacking remain unresolved; a full physical TQFT is not silently selected. The S/T follow-up remains incomplete until a method, microscopic state actions or paths, phase conventions and applicability evidence are supplied.", "",
              "The concrete choices for review are the target's inference scope, the reference/perturbed model points, and the staged requests and quality tolerances. No universal contract fields or phase-acceptance thresholds are introduced by these examples.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--members-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Fresh directory outside the checkout")
    args = parser.parse_args()
    output = args.output.resolve()
    require(not output.exists() and not output.is_relative_to(REPO), "Output must be fresh and outside the checkout.")
    targets = [target_view(name, member, expected, args.members_root) for name, member, expected in SOURCES]
    print("Two complete category records reopened; pointed ribbon interpretation checks passed.", flush=True)
    data = [target["TQFTPresentation"]["derived_data"] for target in targets]
    require(data[0]["normalized_S"] == data[1]["normalized_S"] and data[0]["twists"] != data[1]["twists"],
            "The intended discrimination control was lost.")
    require(data[0]["z_vec_z2_matches_complete_nfr_in_declared_gauge"] and
            not data[1]["z_vec_z2_matches_complete_nfr_in_declared_gauge"], "Wrong construction-to-target mapping.")
    require([len(d["lagrangian_subgroups_in_this_pointed_profile"]) for d in data] == [2, 0], "Wrong isotropic subgroup account.")
    model = load(EXAMPLES / "toric-code-lattice-model.json")
    request_bytes = (EXAMPLES / "pointed-target-study-request.json").read_bytes()
    request = json.loads(request_bytes)
    checks = check_model_and_request(model, request)
    print("Both 256-column model comparisons passed; larger request instances counted only; no eigensolve.", flush=True)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    document = {
        "status": "generated_development_example_not_a_database_or_admission_record",
        "logical_contracts": ["TQFTPresentation", "RealizationTargetSpec", "TopologicalDataRequest", "TopologicalDataManifest", "LatticeBackendContract"],
        "reader": {"source_revision": revision, "public_functions": ["autotqft.evidence.finite_symmetry.reopen", "autotqft.evidence.finite_symmetry.inspect_retained_result"],
                   "source_sha256": sha((REPO / "prototype/autotqft/evidence/finite_symmetry.py").read_bytes())},
        "exporter_sha256": sha(Path(__file__).read_bytes()), "scientific_sources": LITERATURE,
        "targets": targets,
        "HypothesisSetSnapshot": {"intended": "toric_code", "paired_alternative": "three_fermion", "coverage": "paired_control_only; other_phases_remain_open"},
        "HamiltonianProposal": {"model_file": "toric-code-lattice-model.json", "model_sha256": sha((EXAMPLES / "toric-code-lattice-model.json").read_bytes()),
                                "method": "explicit_literature_reference_and_unassessed_perturbation", "constructor_input": "Vec(Z2)", "constructor_output": "Z(Vec(Z2))",
                                "exact_reference_point": "hx=hz=0, Jv>0, Jp>0", "perturbed_correspondence": "hypothesis_requiring_evidence",
                                "mapping": "edge states |g> for g in Z2 -> |0>,|1>; addition of the nontrivial group element -> Pauli X; character (-1)^g -> Pauli Z; vertex/face terms -> explicit star/face supports"},
        "request_file": "pointed-target-study-request.json", "request_sha256": sha(request_bytes), "numerical_request": request,
        "executed_checks": checks,
    }
    output.mkdir(parents=True)
    (output / "pointed-target-proposal-input.json").write_text(json.dumps(document, indent=2, allow_nan=False)+"\n")
    (output / "pointed-target-study.md").write_text(readable(document))
    (output / "toric-code-lattice-model.md").write_text(render(interpret(model)))
    for name in ("toric-code-lattice-model.json", "pointed-target-study-request.json"):
        (output / name).write_bytes((EXAMPLES / name).read_bytes())
    (output / "target_handoff_example.py").write_bytes(Path(__file__).read_bytes())
    print("PASS: target input, candidate and staged request exported; numerical stages remain unrun.", flush=True)


if __name__ == "__main__":
    main()
