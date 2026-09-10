"""Claim-scoped review of the retained diagonal mediator-shielding research.

The source is one reviewed research note, not a general formula parser. Compare
complete finite Pauli expansions without allocating their Hilbert matrices;
derive the local spectral interaction from conserved sectors, independently of
the proposer's resolvent and virtual-path implementations. No phase verdict.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.realization.lattice_task import binding, json_text, read_proposal_check


SOURCE_SHA256 = "172afa78e630a60c8936cbfc09ae92f747c22643afe4f903df8cd0539760c740"
PAULI = dict(zip("IXYZ", (sp.eye(2), sp.Matrix([[0, 1], [1, 0]]),
                            sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1))))


def collect(result, word, value):
    value = sp.expand(result.get(word, 0) + value)
    if value == 0:
        result.pop(word, None)
    else:
        result[word] = value


def interpreted_pauli(model):
    """Complete tensor Pauli coefficients using the public local-action API."""
    if any(space.dimension != 2 or any(space.parity(b) != 1 for b in (0, 1))
           for space in model.spaces.values()):
        raise ValueError("This source requires ordinary even-parity qubits.")
    result = {}
    for term in model.terms:
        local = {}
        for operand in term.operators:
            space = model.spaces[operand.space]
            matrix = sp.zeros(2)
            for column in (0, 1):
                for row, value in space.action(operand.operator, column, operand.winding,
                                               operand.adjoint).items():
                    matrix[row, column] = value
            local[operand.factor] = local.get(operand.factor, sp.eye(2)) * matrix
        words = {"I" * len(model.geometry.factors): term.coefficient}
        for factor, matrix in local.items():
            expanded = {}
            for axis, p in PAULI.items():
                coefficient = sp.simplify(sp.trace(p * matrix) / 2)
                if coefficient:
                    for word, value in words.items():
                        collect(expanded, word[:factor] + axis + word[factor + 1:],
                                value * coefficient)
            words = expanded
        for word, value in words.items():
            collect(result, word, value)
    return result


def formula_pauli(shape, parameters):
    """Transcribe M1 directly in coordinates, without contract domains/actions."""
    lx, ly = shape
    factors = [((x, y), b) for y in range(ly) for x in range(lx) for b in "hvuw"]
    indices = {factor: i for i, factor in enumerate(factors)}
    result = {}

    def add(coefficient, placements):
        word = ["I"] * len(factors)
        for x, y, basis, axis in placements:
            i = indices[((x % lx, y % ly), basis)]
            if word[i] != "I":
                raise ValueError("Source transcription unexpectedly repeats a factor.")
            word[i] = axis
        collect(result, "".join(word), coefficient)

    delta, g, eta = parameters
    for y in range(ly):
        for x in range(lx):
            for b in "uw":
                add(delta / 2, [])
                add(-delta / 2, [(x, y, b, "Z")])
            add(-g, [(x, y, "u", "X"), (x, y, "h", "X"), (x - 1, y, "h", "X")])
            add(-g, [(x, y, "u", "X"), (x, y, "v", "X"), (x, y - 1, "v", "X")])
            add(-g, [(x, y, "w", "X"), (x, y, "h", "Z"), (x, y + 1, "h", "Z")])
            add(-g, [(x, y, "w", "X"), (x, y, "v", "Z"), (x + 1, y, "v", "Z")])
            for dx, dy in product((0, 1), repeat=2):
                u, w = (x + dx, y + dy, "u", "Z"), (x, y, "w", "Z")
                for sign, placements in ((1, []), (-1, [u]), (-1, [w]), (1, [u, w])):
                    add(sign * eta * delta / 4, placements)
    return tuple(factors), result


def check_formula(document, parameters):
    model = interpret(document)
    shape = tuple(document["instance"]["shape"])
    factors, expected = formula_pauli(shape, parameters)
    half = sp.Rational(1, 2)
    if (document["units"] != {"energy": "E0", "length": "a0"} or
            tuple(model.geometry.factors) != factors or
            model.geometry.vectors != ((1, 0), (0, 1)) or
            model.geometry.origin != (0, 0) or
            model.geometry.positions != {"h": (half, 0), "v": (0, half),
                                         "u": (0, 0), "w": (half, half)} or
            document["instance"]["periodic"] != [True, True]):
        raise ValueError("Source geometry, units, boundary or reference order differs.")
    actual = interpreted_pauli(model)
    if actual != expected:
        word = next(w for w in sorted(actual.keys() | expected.keys())
                    if actual.get(w, 0) != expected.get(w, 0))
        raise ValueError("Pauli coefficient differs: " + word + ": " +
                         str(actual.get(word, 0)) + " != " + str(expected.get(word, 0)))
    if any(value != sp.conjugate(value) for value in actual.values()):
        raise ValueError("Hermiticity failed in the Hermitian Pauli basis.")
    return {"shape": list(shape), "parameters": [str(x) for x in parameters],
            "dimension": model.dimension, "resolved_contributions": len(model.terms),
            "nonzero_pauli_words": len(actual), "operator_equality": "exact_complete_pauli_expansion",
            "hermiticity": "exact", "hilbert_matrix_allocated": False}


def sector_spectra():
    """Build M3 directly, block by AZ_b and BZ_a, then expand characteristic roots.

    Delta=1 fixes energy units; homogeneity restores g^2/Delta and g^4/Delta^3.
    Each sector has 16 vacuum vectors. All their connected blocks are checked,
    without using a Schrieffer-Wolff formula or the proposer's calculation code.
    """
    eta, g, energy = sp.symbols("eta g E", real=True)
    c2, c4 = sp.symbols("c2 c4")
    states = tuple(product((0, 1), repeat=8))

    def flip(state, indices):
        return tuple(b ^ (i in indices) for i, b in enumerate(state))

    def action(state):
        diagonal = state[6] + state[7] + eta * state[6] * state[7]
        return {state: diagonal, flip(state, (0, 1, 6)): -g,
                flip(state, (2, 3, 6)): -g,
                flip(state, (7,)): -g * ((-1) ** (state[0] + state[4]) +
                                        (-1) ** (state[2] + state[5]))}

    outcomes, coefficients = {}, {}
    for a, b in product((1, -1), repeat=2):
        vectors, lookup = [], {}
        for state in states:
            partner = flip(state, (0, 1, 2, 3))
            if state >= partner or (-1) ** (state[0] + state[2] + state[4] + state[5] + state[6]) != b:
                continue
            vector = {state: 1, partner: a * (-1) ** state[7]}
            for ket, weight in vector.items():
                lookup[ket] = len(vectors), weight
            vectors.append(vector)
        if len(vectors) != 64:
            raise ValueError("Wrong conserved-sector rank.")
        matrix = sp.zeros(64)
        for column, vector in enumerate(vectors):
            outgoing = {}
            for ket, weight in vector.items():
                for final, amplitude in action(ket).items():
                    collect(outgoing, final, weight * amplitude)
            projected = {}
            for ket, amplitude in outgoing.items():
                if ket not in lookup:
                    raise ValueError("Hamiltonian does not preserve the declared sector.")
                row, weight = lookup[ket]
                matrix[row, column] += amplitude * weight / 2
            # Projection alone would hide leakage into the opposite A sector.
            for row, target in enumerate(vectors):
                for ket, weight in target.items():
                    collect(projected, ket, matrix[row, column] * weight)
            if outgoing != projected:
                raise ValueError("Conserved-sector projection lost an amplitude.")
        if matrix != matrix.T:
            raise ValueError("Sector Hamiltonian is not real Hermitian.")
        vacuum = {i for i, vector in enumerate(vectors) if next(iter(vector))[6:] == (0, 0)}
        pending, polynomials, sizes, covered = set(range(64)), set(), [], 0
        while pending:
            component, frontier = set(), {min(pending)}
            while frontier:
                i = frontier.pop()
                component.add(i)
                frontier.update(j for j in pending - component if j != i and matrix[j, i] != 0)
            pending -= component
            if component & vacuum:
                if len(component & vacuum) != 1:
                    raise ValueError("A connected block mixes bare vacuum labels.")
                covered += 1
                indices = sorted(component)
                polynomials.add(sp.expand(matrix.extract(indices, indices).charpoly(energy).as_expr()))
                sizes.append(len(indices))
        if covered != 16 or len(polynomials) != 1:
            raise ValueError("Vacuum branches do not share the claimed spectral block.")
        polynomial = polynomials.pop()
        # charpoly creates its own symbol without the input's real assumption.
        symbol = next(s for s in polynomial.free_symbols if s.name == "E")
        series = sp.Poly(sp.expand(polynomial.subs(symbol, c2 * g**2 + c4 * g**4)), g)
        second = sp.solve(series.coeff_monomial(g**2), c2)[0]
        fourth = sp.factor(sp.solve(series.coeff_monomial(g**4).subs(c2, second), c4)[0])
        coefficients[a, b] = fourth
        outcomes[str((a, b))] = {"sector_dimension": 64, "vacuum_branches": covered,
            "connected_block_sizes": sorted(set(sizes)), "characteristic_polynomial": str(polynomial),
            "second_order": str(second), "fourth_order": str(fourth)}
    interaction = sp.factor(sum(a * b * value for (a, b), value in coefficients.items()) / 4)
    if sp.factor(interaction - 8 * (eta + 3) / (eta + 2)) != 0:
        raise ValueError("The retained local spectral interaction was not reproduced.")
    return {"sectors": outcomes, "AB_coefficient_in_g4_over_Delta3": str(interaction),
            "cancellation_eta": [str(x) for x in sp.solve(interaction, eta)],
            "singular_denominator_eta": "-2",
            "scope": "Local M3 branches from the bare auxiliary vacuum near g=0; no finite-lattice gap or global remainder."}


def vacuum_control():
    """Exact degree-four bound plus all 256 auxiliary configurations on a 2x2 torus."""
    values = []
    for state in product((0, 1), repeat=8):
        u, w = state[:4], state[4:]
        pairs = sum(w[2*y+x] * u[2*((y+dy) % 2)+(x+dx) % 2]
                    for x, y, dx, dy in product(range(2), repeat=4))
        occupied = sum(state)
        if pairs > 2 * occupied:
            raise ValueError("Degree-four incidence bound failed.")
        values.append((occupied, pairs))
    controls = []
    for eta in (sp.Integer(-3), -sp.Rational(1, 2), -sp.Rational(49, 100), sp.Integer(0), sp.Integer(1)):
        energies = [n + eta * k for n, k in values]
        minimum = min(energies)
        controls.append({"eta": str(eta), "minimum_H0_over_Delta": str(minimum),
                         "minimizers": energies.count(minimum)})
    if controls[0]["minimum_H0_over_Delta"] != "-40" or controls[1]["minimizers"] != 2:
        raise ValueError("Bare-vacuum counterexample differs from the source.")
    return {"configurations": 256, "controls": controls,
            "general_bound": "K <= 2*N; eta < 0 implies H0/Delta >= (1+2*eta)*N",
            "general_filled_energy": "2*Lx*Ly*Delta*(1+2*eta)",
            "unique_empty_auxiliary_ground_sector": "eta > -1/2 for Delta > 0 on the stated periodic incidence graph",
            "physical_H_at_eta_minus3": "well_defined; selected empty-vacuum mechanism inapplicable",
            "phase_assessment": "not_assessed"}


def review(model_path, source_path):
    model_raw, source_raw = Path(model_path).read_bytes(), Path(source_path).read_bytes()
    subject = {"model_binding": binding(model_raw), "source_binding": binding(source_raw)}
    report = {"subject": subject, "checker": {"name": "retained-subdivision-shielding-review",
              "source_binding": binding(Path(__file__).read_bytes())}, "checks": [], "phase_assessment": "not_assessed"}

    def record(name, area, status, claim, scope, findings):
        report["checks"].append(dict(id=name, area=area, status=status, claim=claim, scope=scope, findings=findings))

    if subject["source_binding"]["sha256"] != SOURCE_SHA256:
        record("source_applicability", "source_fidelity", "unsupported", "This transcription applies to the source.",
               "Only the reviewed research note; no arbitrary formula interpretation.", {"supported_source_sha256": SOURCE_SHA256})
        return report
    document = json.loads(model_raw)
    rows = []
    for shape in ((2, 2), (3, 2), (2, 3)):
        for parameters in ((1, sp.Rational(1, 10), 1), (2, sp.Rational(3, 7), sp.Rational(5, 4)),
                           (1, sp.Rational(1, 10), -3)):
            values = tuple(map(sp.Rational, parameters))
            case = deepcopy(document)
            case["instance"]["shape"] = list(shape)
            case["instance"]["parameters"] = {k: {"rational": [int(v.p), int(v.q)]}
                                                for k, v in zip(("Delta", "g", "eta"), values)}
            rows.append(check_formula(case, values))
    record("finite_formula_and_hermiticity", "source_fidelity", "passed", "The finite definitions equal M1 and are Hermitian.",
           "Complete Pauli expansions at the nine listed instances; no all-size or parameter-family proof.", {"instances": rows})
    mutations = []
    for name in ("coupling_sign", "missing_incidence", "onsite_normalization", "extra_hc", "basis_position"):
        case = deepcopy(document)
        if name == "coupling_sign":
            case["terms"][1]["coefficient"]["multiply"][0] = 1
        elif name == "missing_incidence":
            case["domains"]["d3"]["patterns"].pop()
        elif name == "onsite_normalization":
            case["local_spaces"]["Q"]["operators"]["n"]["matrix"][1][1] = 2
        elif name == "extra_hc":
            case["terms"][1]["hc"] = True
        else:
            case["lattice"]["basis"][0]["position"] = [0, 0]
        interpret(case)
        try:
            check_formula(case, (sp.Integer(1), sp.Rational(1, 10), sp.Integer(1)))
        except ValueError:
            mutations.append(name)
        else:
            raise ValueError("A deliberate transcription mutation escaped: " + name)
    record("transcription_controls", "source_fidelity", "passed", "Selected definition-valid transcription errors are detected.",
           "Five mutations, each separately applied to the retained trial definition.", {"detected": mutations})
    record("local_spectral_interaction", "mechanism", "passed", "M3 has the stated fourth-order spectral AB coefficient.",
           "Independent conserved-sector characteristic-polynomial derivation, separate from proposer perturbation code.", sector_spectra())
    record("cancellation_in_empty_vacuum", "mechanism", "failed", "A diagonal occupation shield cancels this AB term within the selected ground-sector mechanism.",
           "Only M1/M3 with uniform eta, opposite-half splitting and the empty-auxiliary expansion; eta=-3 is outside its ground-sector domain.", vacuum_control())
    record("global_phase_and_remainder", "mechanism", "not_checked", "The finite lattice or thermodynamic phase is established.",
           "No full finite effective Hamiltonian, controlled global remainder, gap scaling, phase or novelty verdict.", {})
    read_proposal_check(json_text(report), subject)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("model", "source", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    result = review(args.model, args.source)
    with Path(args.output).open("x", encoding="utf-8") as stream:
        stream.write(json_text(result))
    print(json.dumps({"checks": [{"id": c["id"], "status": c["status"]} for c in result["checks"]],
                      "phase_assessment": result["phase_assessment"]}))


if __name__ == "__main__":
    main()
