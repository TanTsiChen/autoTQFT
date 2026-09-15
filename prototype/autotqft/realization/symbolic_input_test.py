"""Complete finite action controls for the physical-to-symbolic boundary."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import unittest

import sympy as sp

from autotqft.backends.operator_algebra import Algebra, local_basis
from autotqft.backends.symbolic import read_scalar
from autotqft.lattice import interpret
from autotqft.lattice.expressions import load
from autotqft.realization.symbolic_input import physical_parameter_scope, prepare_symbolic_input


def dimer():
    return {
        "format": "lattice-model@v2", "units": {"energy": "J", "length": "a"},
        "lattice": {"vectors": [[1]], "basis": [{"id": "s", "position": [0]}]},
        "local_spaces": {"q": {"basis": {"states": [0, 1]}, "operators": {
            "X": {"matrix": [[0, 1], [1, 0]]},
            "Y": {"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]},
            "Z": {"matrix": [[1, 0], [0, -1]]}}}},
        "assignment": {"s": "q"},
        "domains": {"bond": {"members": ["a", "b"], "patterns": [{"id": "neighbor", "members": {
            "a": {"basis": "s", "offset": [0]}, "b": {"basis": "s", "offset": [1]}}}]}},
        "terms": [{"id": p, "domain": "bond", "coefficient": 1 if p == "Z" else {"parameter": "g"},
                   "operators": [["q", p, "a"], ["q", p, "b"]]} for p in ("X", "Y", "Z")],
        "instance": {"shape": [2], "periodic": [False], "parameters": {"g": 2}}}


def toric():
    document = load(Path(__file__).resolve().parents[3] / "harness/contracts/examples/lattice-v2/edge-qubits.json")
    document["terms"] = document["terms"][:2]
    document["instance"]["parameters"] = {"Jv": 1, "Jp": 1}
    return document


def xxz_chain(n=4, *, broken=False):
    """Nonuniform finite open chain for conserved-charge transfer qualification."""
    document = dimer()
    document["instance"]["shape"] = [n]
    document["domains"], document["terms"] = {}, []
    for j in range(n-1):
        domain = "bond%d" % j
        document["domains"][domain] = {"members": ["a", "b"], "records": [{"id": "r", "members": {
            "a": {"basis": "s", "cell": [j]}, "b": {"basis": "s", "cell": [j+1]}}}]}
        for p in ("X", "Y", "Z"):
            document["terms"].append({"id": domain+p, "domain": domain,
                "coefficient": 2*j+1 if p == "Z" else {"multiply": [j+1, {"parameter": "g"}]},
                "operators": [["q", p, "a"], ["q", p, "b"]]})
    if broken:
        document["terms"].append({"id": "transverse", "domain": "bond0", "coefficient": 1,
                                  "operators": [["q", "X", "a"]]})
    return document


def ising_ring(n=4):
    document = dimer()
    document["instance"] = {"shape": [n], "periodic": [True], "parameters": {"J": 1, "h": 2}}
    document["domains"]["onsite"] = {"members": ["a"], "patterns": [{"id": "site", "members": {
        "a": {"basis": "s", "offset": [0]}}}]}
    document["terms"] = [
        {"id": "ising", "domain": "bond", "coefficient": {"multiply": [-1, {"parameter": "J"}]},
         "operators": [["q", "X", "a"], ["q", "X", "b"]]},
        {"id": "field", "domain": "onsite", "coefficient": {"multiply": [-1, {"parameter": "h"}]},
         "operators": [["q", "Z", "a"]]}]
    return document


def compiled_matrix(prepared, values):
    algebra = Algebra(prepared["problem"], lambda x: read_scalar(x, values))
    result = sp.zeros(prepared["dimension"])
    for word, coefficient in algebra.expression("H").items():
        result += coefficient*sp.kronecker_product(*(local_basis(site[0])[k] for site, k in zip(algebra.sites, word)))
    return result


class SymbolicInputTest(unittest.TestCase):
    def test_physical_parameter_conditions_do_not_change_the_formal_operator(self):
        physical = dimer()
        physical["conditions"] = [{"ge": [{"extent": 0}, 2]}, {"ge": [{"parameter": "g"}, 0]}]
        original = deepcopy(physical)
        prepared = prepare_symbolic_input(physical, {"g": "real"})
        self.assertEqual(physical, original)
        self.assertEqual(prepared["physical_parameter_scope"]["physical_conditions"], physical["conditions"][1:])
        self.assertEqual(prepared["physical_parameter_scope"]["specialization_status"], "not_resolved")
        self.assertIn("formal algebraic extension", prepared["scope"])
        baseline = prepare_symbolic_input(dimer(), {"g": "real"})
        for value in (-1, 0, 2):
            self.assertEqual(compiled_matrix(prepared, {"g": sp.Integer(value)}),
                             compiled_matrix(baseline, {"g": sp.Integer(value)}))
            scope = physical_parameter_scope(physical, {"g": "real"}, {"g": value})
            self.assertEqual(scope["specialization_status"],
                             "violates_model_conditions" if value < 0 else "satisfies_model_conditions")
            point = deepcopy(physical)
            point["instance"]["parameters"]["g"] = value
            if value < 0:
                with self.assertRaisesRegex(ValueError, "declared family condition"):
                    prepare_symbolic_input(point, {"g": "real"})
            else:
                self.assertEqual(compiled_matrix(prepared, {"g": sp.Integer(value)}),
                                 interpret(point).matrix(interpret(point).full_basis()))

    def test_parameter_scope_does_not_fill_missing_values_with_the_anchor(self):
        physical = dimer()
        physical["instance"]["parameters"]["offset"] = 1
        physical["conditions"] = [{"gt": [{"parameter": "g"}, {"parameter": "offset"}]}]
        selected = {"g": "real", "offset": "real"}
        partial = physical_parameter_scope(physical, selected, {"g": 0})
        self.assertEqual(partial["specialization_status"], "not_resolved")
        full = physical_parameter_scope(physical, selected,
                                        {"g": 0, "offset": -1})
        self.assertEqual(full["specialization_status"], "satisfies_model_conditions")
        physical["conditions"] = [{"equal": [{"parameter": "g"}, 2]}]
        self.assertEqual(physical_parameter_scope(physical, selected, {"g": 1})
                         ["specialization_status"], "violates_model_conditions")

    def test_phase_coefficients_local_matrices_and_boundary_preserve_full_action(self):
        phase = {"phase_pi": {"rational": [1, 4]}}
        physical = dimer()
        physical["terms"] = [{**physical["terms"][0],
            "coefficient": {"multiply": [{"parameter": "g"}, phase]}, "hc": True}]
        for location in ("coefficient", "local", "boundary"):
            document = deepcopy(physical)
            if location == "local":
                document["local_spaces"]["q"]["operators"]["X"]["matrix"][0][1] = phase
            elif location == "boundary":
                document["instance"]["periodic"] = [True]
                document["boundary"] = {"q": [{"unitary": [[1, 0], [0, phase]]}]}
            prepared = prepare_symbolic_input(document, {"g": "real"})
            model = interpret(document)
            expected = model.matrix(model.full_basis())
            actual = compiled_matrix(prepared, {"g": sp.Integer(2)})
            with self.subTest(location=location):
                self.assertEqual((actual-expected).applyfunc(lambda x: sp.expand_complex(x).expand()), sp.zeros(4))
                self.assertEqual(actual, actual.H)

    def test_translated_and_explicit_incidence_have_the_same_full_operator(self):
        translated = toric()
        explicit = deepcopy(translated)
        shape = translated["instance"]["shape"]
        for name, domain in translated["domains"].items():
            records = []
            for cell in product(*(range(n) for n in shape)):
                for pattern in domain["patterns"]:
                    members = {member: {"basis": site["basis"],
                        "cell": [(x+offset) % n for x, offset, n in zip(cell, site["offset"], shape)]}
                        for member, site in pattern["members"].items()}
                    records.append({"id": "r%d" % len(records), "members": members})
            explicit["domains"][name] = {"members": domain["members"], "records": records}
        parameters = {"Jv": "real", "Jp": "real"}
        values = {name: sp.Symbol(name, real=True) for name in parameters}
        def full_operator(document):
            prepared = prepare_symbolic_input(document, parameters)
            algebra = Algebra(prepared["problem"], lambda x: read_scalar(x, values))
            return algebra.expression("H")
        expected = full_operator(translated)
        self.assertEqual(full_operator(explicit), expected)
        # An extra incidence is a second Hamiltonian contribution, even when
        # its support coincides with another occurrence on the small torus.
        duplicate = deepcopy(explicit["domains"]["stars"]["records"][0])
        duplicate["id"] = "duplicate"
        explicit["domains"]["stars"]["records"].append(duplicate)
        self.assertNotEqual(full_operator(explicit), expected)

    def test_all_toric_actions_preserve_distinct_periodic_edges(self):
        document = toric()
        model = interpret(document)
        prepared = prepare_symbolic_input(document, {"Jv": "real", "Jp": "real"})
        self.assertEqual(len(prepared["occurrences"]), 8)
        self.assertEqual(model.dimension, 256)
        Je, Jm = sp.symbols("Je Jm", real=True)
        actual = compiled_matrix(prepared, {"Jv": Je, "Jp": Jm})
        edge = lambda x, y, direction: 2*((x % 2)+2*(y % 2))+direction
        stars = [[edge(x,y,0), edge(x-1,y,0), edge(x,y,1), edge(x,y-1,1)] for y in range(2) for x in range(2)]
        faces = [[edge(x,y,0), edge(x+1,y,1), edge(x,y+1,0), edge(x,y,1)] for y in range(2) for x in range(2)]
        expected = sp.zeros(256)
        for state in range(256):
            for support in stars:
                expected[state ^ sum(1 << (7-j) for j in support), state] -= Je
            expected[state, state] -= Jm*sum((-1)**sum((state >> (7-j)) & 1 for j in support) for support in faces)
        self.assertEqual(actual, expected)
        for Je_value, Jm_value in ((1,1), (0,1), (1,0), (0,0)):
            point = deepcopy(document)
            point["instance"]["parameters"] = {"Jv": Je_value, "Jp": Jm_value}
            concrete = interpret(point)
            self.assertEqual(concrete.matrix(concrete.full_basis()), expected.subs({Je: Je_value, Jm: Jm_value}))

    def test_all_dimer_actions_and_isospectral_wrong_anchor(self):
        document = dimer()
        prepared = prepare_symbolic_input(document, {"g": "real"})
        self.assertEqual(len(prepared["occurrences"]), 3)
        self.assertEqual(read_scalar(prepared["anchor"]["g"]), 2)
        for coupling in (2, 0, 1, -1):
            physical = deepcopy(document)
            physical["instance"]["parameters"]["g"] = coupling
            model = interpret(physical)
            actual = compiled_matrix(prepared, {"g": sp.Integer(coupling)})
            expected = sp.Matrix([[1, 0, 0, 0], [0, -1, 2*coupling, 0], [0, 2*coupling, -1, 0], [0, 0, 0, 1]])
            self.assertEqual(actual, expected)
            self.assertEqual(actual, model.matrix(model.full_basis()))
        positive = compiled_matrix(prepared, {"g": sp.Integer(2)})
        negative = compiled_matrix(prepared, {"g": sp.Integer(-2)})
        self.assertEqual(positive.eigenvals(), negative.eigenvals())
        self.assertNotEqual(positive, negative)

    def test_periodic_multiplicity_order_and_winding_survive(self):
        physical = dimer()
        physical["instance"]["periodic"] = [True]
        periodic = prepare_symbolic_input(physical, {"g": "real"})
        self.assertEqual(len(periodic["occurrences"]), 6)
        self.assertEqual(compiled_matrix(periodic, {"g": sp.Integer(2)}),
                         2*compiled_matrix(prepare_symbolic_input(dimer(), {"g": "real"}), {"g": sp.Integer(2)}))
        physical["boundary"] = {"q": [{"unitary": [[1, 0], [0, -1]]}]}
        twisted = prepare_symbolic_input(physical, {"g": "real"})
        model = interpret(physical)
        self.assertEqual(compiled_matrix(twisted, {"g": sp.Integer(2)}), model.matrix(model.full_basis()))
        self.assertNotEqual(compiled_matrix(periodic, {"g": sp.Integer(2)}), compiled_matrix(twisted, {"g": sp.Integer(2)}))
        self.assertTrue(any(p["winding"] != [0] for r in twisted["occurrences"] for p in r["placements"]))

    def test_generated_fermion_adjoint_and_complex_pairing(self):
        physical = dimer()
        physical["local_spaces"]["q"] = {"basis": {"states": [0, 1]}, "parity": [1, -1],
            "operators": {"c": {"matrix": [[0, 1], [0, 0]]}, "cd": {"expression": {"adjoint": {"operator": "c"}}}}}
        physical["instance"]["parameters"] = {"t": 1, "u": 1, "v": 1}
        physical["terms"] = [
            {"id": "hop", "domain": "bond", "coefficient": {"parameter": "t"},
             "operators": [["q", "cd", "a"], ["q", "c", "b"]], "hc": True},
            {"id": "pair", "domain": "bond", "coefficient": {"complex": [{"parameter": "u"}, {"parameter": "v"}]},
             "operators": [["q", "cd", "a"], ["q", "cd", "b"]], "hc": True}]
        prepared = prepare_symbolic_input(physical, {p: "real" for p in ("t", "u", "v")})
        self.assertEqual(sum(r["generated_adjoint"] for r in prepared["occurrences"]), 2)
        for t, u, v in ((1, 0, 0), (1, 1, 1)):
            values = dict(zip(("t", "u", "v"), map(sp.Integer, (t, u, v))))
            actual = compiled_matrix(prepared, values)
            expected = sp.Matrix([[0, 0, 0, u-sp.I*v], [0, 0, t, 0], [0, t, 0, 0], [u+sp.I*v, 0, 0, 0]])
            self.assertEqual(actual, expected)

    def test_selected_couplings_cannot_change_local_spaces(self):
        physical = dimer()
        physical["local_spaces"]["q"]["operators"]["X"]["matrix"][0][1] = {"parameter": "g"}
        with self.assertRaisesRegex(ValueError, "physical structure"):
            prepare_symbolic_input(physical, {"g": "real"})


if __name__ == "__main__":
    unittest.main()
