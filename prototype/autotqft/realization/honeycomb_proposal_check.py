"""Independent formula/action controls for the first retained honeycomb proposal.

This is a claim-scoped source review, not a general formula parser, numerical
consumer, or phase verifier. Run it against the retained source/model files.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path

import sympy as sp

from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization.lattice_task import binding, json_text, read_proposal_check


SOURCE_SHA256 = "3dabe04c963ab4e0365c5ec2b5aab0e2b55f743e8dfd51c0595437d806aa9a8d"
MODEL_SHA256 = "71c0e964415e746cd7d68f139e2d3abd38d6c2724fdd98b33b08cfb5fe86340a"


class SourceMismatch(ValueError):
    """One exact action counterexample to the selected source proposition."""

    def __init__(self, counterexample):
        super().__init__("A full Hamiltonian column differs from the source.")
        self.counterexample = counterexample


def source_terms(shape, periodic, parameters):
    """Transcribe the displayed sums directly, without interpreter domains."""
    terms = []
    for y in range(shape[1]):
        for x in range(shape[0]):
            a, b = ((x, y), "A"), ((x, y), "B")
            terms.append((-parameters["Jz"], ((a, "Z"), (b, "Z"))))
            for offset, axis, name in ((1, "X", "Jx"), (0, "Y", "Jy")):
                raw = (x - offset, y - (1 - offset))
                if any(not periodic[k] and not 0 <= raw[k] < shape[k] for k in range(2)):
                    continue
                other = ((raw[0] % shape[0], raw[1] % shape[1]), "B")
                terms.append((-parameters[name], ((a, axis), (other, axis))))
            terms.extend((-parameters["hz"], ((factor, "Z"),)) for factor in (a, b))
    return terms


def source_column(state, factors, terms):
    """Independent bit action, including Y|b> = i*(-1)^b |1-b>."""
    indices = {factor: i for i, factor in enumerate(factors)}
    result = {}
    for coefficient, operators in terms:
        out = list(state)
        value = sp.Rational(coefficient)
        for factor, axis in reversed(operators):
            i = indices[factor]
            if axis == "Z":
                value *= (-1) ** out[i]
            else:
                if axis == "Y":
                    value *= sp.I * (-1) ** out[i]
                out[i] ^= 1
        ket = tuple(out)
        result[ket] = result.get(ket, 0) + value
    return {ket: value for ket, value in result.items() if value != 0}


def check_action(document, parameters):
    """Compare every product-basis column for the selected finite source rule."""
    model = interpret(document)
    if document.get("units") != {"energy": "E0", "length": "a"}:
        raise ValueError("Declared units differ from the source conventions.")
    shape = tuple(document["instance"]["shape"])
    periodic = document["instance"]["periodic"]
    factors = [((x, y), b) for y in range(shape[1]) for x in range(shape[0]) for b in ("A", "B")]
    if set(model.geometry.factors) != set(factors):
        raise ValueError("Physical factors differ from the source.")
    if model.dimension != 2 ** len(factors):
        raise ValueError("Local dimensions differ from the source.")
    vectors = ((sp.sqrt(3)/2, sp.Rational(3, 2)), (-sp.sqrt(3)/2, sp.Rational(3, 2)))
    if (tuple(model.geometry.vectors) != vectors or model.geometry.origin != (0, 0) or
            model.geometry.positions != {"A": (0, 0), "B": (0, 1)} or
            tuple(model.geometry.factors) != tuple(factors)):
        raise ValueError("Geometry or reference order differs from the source.")
    for space in model.spaces.values():
        for bit in (0, 1):
            expected = {"X": {1-bit: 1}, "Y": {1-bit: sp.I * (-1)**bit}, "Z": {bit: (-1)**bit}}
            if space.parity(bit) != 1:
                raise ValueError("Physical parity differs from the source.")
            for name, action in expected.items():
                if space.action(name, bit, (0, 0), False) != action:
                    raise ValueError("A declared local operator differs from the source.")
    terms = source_terms(shape, periodic, parameters)
    columns = {}
    for state in model.full_basis():
        expected = source_column(state, model.geometry.factors, terms)
        actual = model.column(state)
        for ket in sorted(actual.keys() | expected.keys()):
            if sp.simplify(actual.get(ket, 0) - expected.get(ket, 0)) != 0:
                raise SourceMismatch({"input_state": list(state), "output_state": list(ket),
                                      "expected_coefficient": str(expected.get(ket, 0)),
                                      "actual_coefficient": str(actual.get(ket, 0)),
                                      "coefficient_convention": "Exact symbolic display; replay uses the bound source and model."})
        columns[state] = actual
    for state, column in columns.items():
        for ket, value in column.items():
            if value != sp.conjugate(columns[ket].get(state, 0)):
                raise ValueError("Exact Hermiticity failed.")
    return {"shape": list(shape), "periodic": periodic, "dimension": model.dimension,
            "columns_compared": len(columns), "source_contributions": len(terms),
            "operator_equality": "exact_all_columns", "hermiticity": "exact",
            "geometry_local_actions_and_reference_order": "checked"}


def perturbative_checks():
    """Exact local path sums; no eigensolve or finite-size phase inference."""
    # Four z dimers surround one bulk plaquette. Four different weak bonds
    # visit them cyclically. Sum all 24 orderings on all 16 aligned-dimer kets.
    # The chosen physical labels reproduce n, n-u, n-u-v, n-v in the source.
    from itertools import permutations
    factors = [((i, 0), b) for i in range(4) for b in ("A", "B")]
    edges = [(-1, ((((0, 0), "A"), "X"), (((1, 0), "B"), "X"))),
             (-1, ((((1, 0), "A"), "Y"), (((2, 0), "B"), "Y"))),
             (-1, ((((3, 0), "A"), "X"), (((2, 0), "B"), "X"))),
             (-1, ((((0, 0), "A"), "Y"), (((3, 0), "B"), "Y")))]
    denominators = Counter()
    for tau in product((0, 1), repeat=4):
        initial = tuple(bit for t in tau for bit in (t, t))
        total = {}
        for order in permutations(edges):
            state, amplitude = initial, sp.Integer(1)
            for step, edge in enumerate(order):
                action = source_column(state, factors, [edge])
                state, value = next(iter(action.items()))
                amplitude *= value
                if step != 3:
                    broken = sum(state[2*i] != state[2*i+1] for i in range(4))
                    if broken == 0:
                        raise ValueError("A path returned to P before its final step.")
                    amplitude /= -2 * broken
            total[state] = total.get(state, 0) + amplitude
            if tau == (0, 0, 0, 0):
                denominators[str(amplitude)] += 1
        # Q = Z_0 Y_1 Z_2 Y_3 in the effective basis; H4 = -Q/16.
        expected_tau = (tau[0], 1-tau[1], tau[2], 1-tau[3])
        final = tuple(bit for t in expected_tau for bit in (t, t))
        expected = sp.Rational(1, 16) * (-1) ** sum(tau)
        if total != {final: expected}:
            raise ValueError("Bulk fourth-order loop coefficient or sign differs.")
    # Direct dimer projection is an exact identity, distinct from virtual paths.
    x, y, z = sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)
    identity = sp.eye(2)
    w = sp.Matrix([[1, 0], [0, 0], [0, 0], [0, 1]])
    for first, second, expected in ((z, identity, z), (identity, z, z),
                                    (x, y, y), (y, x, y), (z, z, identity)):
        if w.T * sp.kronecker_product(first, second) * w != expected:
            raise ValueError("Dimer projection identity failed.")
    # Exceptional two-bond winding process at Lx=2, at zero field.
    for tau in product((0, 1), repeat=2):
        state = tuple(bit for t in tau for bit in (t, t))
        local_factors = factors[:4]
        pair = [(-1, ((local_factors[0], "X"), (local_factors[3], "X"))),
                (-1, ((local_factors[2], "X"), (local_factors[1], "X")))]
        total = {}
        for order in permutations(pair):
            intermediate, value = next(iter(source_column(state, local_factors, [order[0]]).items()))
            final, value2 = next(iter(source_column(intermediate, local_factors, [order[1]]).items()))
            total[final] = total.get(final, 0) - value * value2 / 4
        flipped = tuple(1-b for b in state)
        if total != {flipped: sp.Rational(-1, 2)}:
            raise ValueError("Short winding coefficient differs.")
    return {"direct_dimer_projection": "five exact local identities checked; projected field is -2*hz*tau_z",
            "bulk_loop": {"aligned_states": 16, "orderings_per_state": 24,
                           "coefficient": "-Jx^2*Jy^2/(16*Jz^3)",
                           "zero_ket_path_amplitudes_at_unit_couplings": dict(denominators)},
            "two_bond_winding": {"coefficient_per_unordered_pair": "-Jx^2/(2*Jz)",
                                 "effective_operator": "tau_x(0)*tau_x(1)"},
            "scope": "local zero-field virtual paths only; no remainder bound, full finite effective Hamiltonian or phase verdict"}


def run(model_path, source_path):
    raw = Path(model_path).read_bytes()
    source = Path(source_path).read_bytes()
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256 or hashlib.sha256(raw).hexdigest() != MODEL_SHA256:
        raise ValueError("This review is bound to the first retained formula/model bytes.")
    document = load(model_path)
    parameters = {"Jz": Fraction(1), "Jx": Fraction(1, 4), "Jy": Fraction(1, 4), "hz": Fraction(1, 262144)}
    results = []
    for shape in ([2, 2], [3, 2], [2, 3]):
        for periodic in ([True, True], [False, True], [True, False], [False, False]):
            instance = deepcopy(document)
            instance["instance"].update(shape=shape, periodic=periodic)
            results.append(check_action(instance, parameters))
    mutations = []
    for name in ("xx_sign", "spin_normalization", "extra_hc", "y_as_x", "missing_field", "wrong_neighbor", "basis_position"):
        changed = deepcopy(document)
        if name == "xx_sign":
            changed["terms"][1]["coefficient"]["multiply"][0] = 1
        elif name == "spin_normalization":
            changed["terms"][0]["coefficient"]["multiply"][0] = {"rational": [-1, 4]}
        elif name == "extra_hc":
            changed["terms"][1]["hc"] = True
        elif name == "y_as_x":
            changed["local_spaces"]["Q"]["operators"]["Y"] = changed["local_spaces"]["Q"]["operators"]["X"]
        elif name == "missing_field":
            changed["terms"].pop()
        elif name == "wrong_neighbor":
            changed["domains"]["d_x"]["patterns"][0]["members"]["q"]["offset"] = [0, 0]
        else:
            changed["lattice"]["basis"][1]["position"] = [0, 2]
        interpret(changed)  # Every mutation still has mechanical meaning.
        try:
            check_action(changed, parameters)
        except ValueError:
            mutations.append(name)
        else:
            raise ValueError("A source mutation was not detected: " + name)
    return {"source_sha256": SOURCE_SHA256, "model_sha256": MODEL_SHA256,
            "finite_conformance": results, "detected_mutations": mutations,
            "mechanism_subclaims": perturbative_checks(),
            "phase_assessment": "not_assessed"}


def review_candidate(model_path, source_path, *, instances=None):
    """Check a transcription of the already reviewed source; retain nonresults.

    Unlike run's historical qualification pair, model bytes may change here.
    The source formula stays explicitly bound. This is not source discovery,
    automatic formula parsing or a general honeycomb-model verifier.
    """
    raw, source = Path(model_path).read_bytes(), Path(source_path).read_bytes()
    subject = {"model_binding": binding(raw), "source_binding": binding(source)}
    report = {"subject": subject,
              "checker": {"name": "retained-honeycomb-source-review",
                          "source_binding": binding(Path(__file__).read_bytes())},
              "checks": [], "phase_assessment": "not_assessed"}

    def record(name, area, status, claim, scope, findings):
        report["checks"].append({"id": name, "area": area, "status": status,
                                 "claim": claim, "scope": scope, "findings": findings})

    if subject["source_binding"]["sha256"] != SOURCE_SHA256:
        record("source_applicability", "source_fidelity", "unsupported",
               "The independent transcription applies to this source.",
               "Only the previously reviewed source bytes are supported.",
               {"supported_source_sha256": SOURCE_SHA256,
                "reason": "A changed or different formula needs its own source review; no physical refutation follows."})
        return report
    try:
        document = load(model_path)
        interpret(document)
    except ValueError as exc:
        record("definition", "definition", "failed", "The input has a mechanical lattice definition.",
               "Supplied finite instance only.", {"reason": str(exc)})
        return report
    except Exception as exc:
        status = "unresolved" if isinstance(exc, (MemoryError, TimeoutError)) else "implementation_failure"
        record("definition", "definition", status, "The input has a mechanical lattice definition.",
               "Supplied finite instance only.", {"reason": type(exc).__name__})
        return report
    record("definition", "definition", "passed", "The input has a mechanical lattice definition.",
           "Supplied finite instance only; not independent source conformance.", {})
    selected = instances if instances is not None else [
        {"shape": list(shape), "periodic": list(periodic)}
        for shape in ((2, 2), (3, 2), (2, 3)) for periodic in product((True, False), repeat=2)]
    if not isinstance(selected, list) or not selected or any(
            not isinstance(case, dict) or set(case) != {"shape", "periodic"} or
            not isinstance(case["shape"], list) or len(case["shape"]) != 2 or
            any(type(n) is not int or n < 2 for n in case["shape"]) or
            not isinstance(case["periodic"], list) or len(case["periodic"]) != 2 or
            any(type(p) is not bool for p in case["periodic"]) for case in selected):
        raise ValueError("Select explicit two-dimensional shape/boundary cases with extents at least two.")
    parameters = {"Jz": Fraction(1), "Jx": Fraction(1, 4), "Jy": Fraction(1, 4), "hz": Fraction(1, 262144)}
    outcomes = []
    for case in selected:
        instance = deepcopy(document)
        instance["instance"].update(case)
        try:
            checked = check_action(instance, parameters)
        except ValueError as exc:
            outcomes.append({**case, "status": "failed", "reason": str(exc),
                             "counterexample": getattr(exc, "counterexample", None)})
        except (MemoryError, TimeoutError) as exc:
            outcomes.append({**case, "status": "unresolved", "reason": type(exc).__name__})
        except Exception as exc:
            outcomes.append({**case, "status": "implementation_failure", "reason": type(exc).__name__})
        else:
            outcomes.append({**checked, "status": "passed"})
    status = ("failed" if any(r["status"] == "failed" for r in outcomes) else
              "implementation_failure" if any(r["status"] == "implementation_failure" for r in outcomes) else
              "unresolved" if any(r["status"] == "unresolved" for r in outcomes) else "passed")
    record("finite_source_action", "source_fidelity", status,
           "The physical model expresses the independent source transcription.",
           "Every basis column on each listed finite instance at the source's fixed coupling point; no all-size or parameter-family proof.",
           {"instances": outcomes})
    record("finite_hermiticity", "physical_constraint", "passed" if status == "passed" else "not_checked",
           "The selected finite Hamiltonians are Hermitian.",
           "Exact matrix-element conjugacy on all listed instances after source conformance succeeds.",
           {"reason": "Source-action checks and Hermiticity passed." if status == "passed" else
                      "A preceding conformance failure or nonresult prevents a complete Hermiticity report."})
    if status == "passed":
        try:
            mechanism = perturbative_checks()
        except Exception as exc:
            failure = "unresolved" if isinstance(exc, (MemoryError, TimeoutError)) else "implementation_failure"
            record("local_mechanism", "mechanism", failure, "Selected local perturbative identities hold.",
                   "Independent zero-field path sums and dimer projections.", {"reason": type(exc).__name__})
        else:
            record("local_mechanism", "mechanism", "passed", "Selected local perturbative identities hold.",
                   "The bound source formula; zero-field virtual paths and direct projections, not the full nonzero-field effective model.", mechanism)
    else:
        record("local_mechanism", "mechanism", "not_checked", "Selected local perturbative identities hold.",
               "The source formula must first match the supplied model in the selected finite tests.", {})
    record("finite_effective_model", "mechanism", "not_checked", "A complete controlled finite effective Hamiltonian is available.",
           "The actual nonzero-field finite candidate, including winding processes, higher orders and error control.",
           {"reason": "The existing checker supplies selected local subclaims only; it supplies no complete effective Hamiltonian or remainder bound.",
            "follow_up": "Retain the two-bond winding process on extent-two tori when assessing any bulk-plaquette-only argument."})
    read_proposal_check(json_text(report), subject)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--review-candidate", action="store_true",
                        help="Retain scoped check outcomes for a possibly revised model against the fixed reviewed source.")
    args = parser.parse_args()
    result = review_candidate(args.model, args.source) if args.review_candidate else run(args.model, args.source)
    with Path(args.output).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
