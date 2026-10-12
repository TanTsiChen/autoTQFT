"""Physical-action and information-flow checks for the numerical consumer view."""

from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import unittest

import sympy as sp

from autotqft.lattice import interpretation_test as source_oracles
from autotqft.lattice.expressions import DefinitionError, load
from autotqft.lattice.model import FORMAT, interpret
from autotqft.lattice.render import render
from autotqft.lattice.numerical_input import prepare_numerical_input, prepare_numerical_study
from autotqft.lattice.physical_conditions import resolve_charges


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"


def labelled(document, marker):
    """Relabel already neutral input, including identifiers in structured keys."""
    def rename(node):
        if isinstance(node, dict):
            return {rename(key): rename(value) for key, value in node.items()}
        if isinstance(node, list):
            return [rename(x) for x in node]
        if isinstance(node, str) and re.fullmatch(r"[bhpdfocsrvtq]\d+", node):
            return marker + node
        return node

    result = rename(document)
    result["id"] = marker + "model"
    result["source_map"] = {"target": marker, "path": marker + "/category.json", "instructions": marker}
    result["units"] = {"energy": marker + "energy", "length": marker + "length"}
    for space in result["local_spaces"].values():
        if "states" in space["basis"]:
            space["basis"]["states"] = [marker + str(i) for i, _ in enumerate(space["basis"]["states"])]
    return result


class NumericalInputChecks(unittest.TestCase):
    def test_retained_benchmarks_use_joint_physical_input(self):
        root = ROOT / 'harness/benchmarks/numerical'
        sets = load(root / 'sets.json')
        self.assertEqual(len({entry['set'] for entry in sets}), len(sets))
        inputs = {}
        for entry in sets:
            manifest = root / entry['cases']
            cases = load(manifest)
            self.assertEqual(len({case['case'] for case in cases}), len(cases))
            for case in cases:
                if case['model'] is None:
                    self.assertIsNone(case['physical_conditions'])
                    continue
                self.assertIsNotNone(case['physical_conditions'])
                paths = tuple((manifest.parent / case[key]).resolve()
                              for key in ('model', 'physical_conditions'))
                inputs.setdefault(paths, []).append(f"{entry['set']}/{case['case']}")
        # Shared models are received once; null entries are unprepared, not
        # qualified scientific cases. Missing non-null files still fail below.
        self.assertTrue(inputs)
        for (model_path, conditions_path), cases in inputs.items():
            with self.subTest(cases=cases):
                model = load(model_path)
                conditions = load(conditions_path)
                prepared = prepare_numerical_study(model, conditions)
                self.assertEqual(prepare_numerical_study(
                    prepared['model'], prepared['physical_conditions']), prepared)
                before, after = interpret(model), interpret(prepared['model'])
                self.assertEqual(before.dimension, after.dimension)
                self.assertEqual(
                    [before.geometry.position(*factor) for factor in before.geometry.factors],
                    [after.geometry.position(*factor) for factor in after.geometry.factors])
                rng = random.Random(122)
                # Receive selected exact columns, not another eigensolver test
                # or a complete qualification of each benchmark's physics.
                for _ in range(8):
                    ket = tuple(rng.randrange(before.spaces[name].dimension)
                                for name in before.assignment)
                    self.assertEqual(before.column(ket), after.column(ket))
                for extent_multiplier in (1, 2):
                    original = deepcopy(model)
                    transported = deepcopy(prepared['model'])
                    original['instance']['shape'][0] *= extent_multiplier
                    transported['instance']['shape'][0] *= extent_multiplier
                    self.assertEqual(
                        resolve_charges(interpret(original), conditions),
                        resolve_charges(interpret(transported), prepared['physical_conditions']))

    def test_double_digit_names_survive_sorted_json_with_identical_exact_action(self):
        source = load(EXAMPLES / "binary-cell.json")
        domain = source['domains']['cells']
        source['domains'] = {f'bond_{i}': deepcopy(domain) for i in range(12)}
        source['local_spaces']['Q']['operators'] = {
            f'number_{i}': {'matrix': [[0, 0], [0, i+1]]} for i in range(12)}
        source['instance']['parameters'] = {f'coupling_{i}': i+1 for i in range(12)}
        source['terms'] = [{'id': f'term_{i}', 'domain': f'bond_{i}',
            'coefficient': {'parameter': f'coupling_{i}'},
            'operators': [['Q', f'number_{i}', 'a' if i % 2 else 'b']]}
            for i in range(12)]
        view = prepare_numerical_input(source)
        restored = json.loads(json.dumps(view, sort_keys=True))
        self.assertEqual(prepare_numerical_input(restored), view)
        original, reopened = interpret(source), interpret(restored)
        for ket in original.full_basis():
            self.assertEqual(original.column(ket), reopened.column(ket))

    def assert_actions(self, source, states=None):
        before = interpret(source)
        view = prepare_numerical_input(source)
        after = interpret(view)
        self.assertEqual(before.dimension, after.dimension)
        self.assertEqual(before.geometry.vectors, after.geometry.vectors)
        self.assertEqual(before.geometry.origin, after.geometry.origin)
        self.assertEqual([before.geometry.position(*f) for f in before.geometry.factors],
                         [after.geometry.position(*f) for f in after.geometry.factors])
        self.assertEqual(len(before.terms), len(after.terms))
        for left, right in zip(before.terms, after.terms):
            self.assertEqual(left.coefficient, right.coefficient)
            self.assertEqual([(p.factor, p.winding, p.adjoint) for p in left.operators],
                             [(p.factor, p.winding, p.adjoint) for p in right.operators])
        for state in before.full_basis() if states is None else states:
            self.assertEqual(before.column(state), after.column(state), state)
        return after

    def test_five_released_inputs_do_not_change_or_export_names(self):
        for path in sorted(EXAMPLES.glob("*.json")):
            with self.subTest(example=path.name):
                original = load(path)
                saved = deepcopy(original)
                view = prepare_numerical_input(original)
                self.assertEqual(original, saved)
                self.assertEqual(view, prepare_numerical_input(view))
                self.assertNotIn("source_map", view)
                self.assertNotIn("id", view)
                for marker in ("private_target_alpha_", "private_target_beta_"):
                    source = labelled(view, marker)
                    exported = prepare_numerical_input(source)
                    self.assertEqual(exported, view)
                    self.assertNotIn(marker, json.dumps(exported))
                    self.assertNotIn(marker, render(interpret(exported), resolved=True))

    def test_square_complete_source_action_and_twisted_boundary(self):
        for twist in (False, True):
            source = load(EXAMPLES / "square-fermion.json")
            if twist:
                source["boundary"] = {"F": [{"unitary": [[1, 0], [0, {"complex": [0, 1]}]]},
                                                {"unitary": [[1, 0], [0, 1]]}]}
            model = self.assert_actions(source)
            for ket in model.full_basis():
                self.assertEqual(model.column(ket), source_oracles.square_source(ket, twist))

    def test_edge_qubits_against_independent_bit_action(self):
        source = load(EXAMPLES / "edge-qubits.json")
        model = self.assert_actions(source)
        # Independent x/y/edge indexing and X/Z action, without domain records.
        parameters = source["instance"]["parameters"]
        self.assertEqual(parameters, {"Jv": 1, "Jp": 1, "hx": 0, "hz": 0})
        def index(x, y, edge):
            return 2*((x % 2) + 2*(y % 2)) + edge
        for ket in model.full_basis():
            expected = defaultdict(lambda: sp.Integer(0))
            for x, y in product(range(2), repeat=2):
                star = [index(x, y, 0), index(x-1, y, 0), index(x, y, 1), index(x, y-1, 1)]
                face = [index(x, y, 0), index(x+1, y, 1), index(x, y+1, 0), index(x, y, 1)]
                flipped = list(ket)
                for factor in star:
                    flipped[factor] ^= 1
                expected[tuple(flipped)] -= 1
                expected[ket] -= (-1)**sum(ket[f] for f in face)
            self.assertEqual(model.column(ket), source_oracles.cleaned(expected))

    def test_honeycomb_one_particle_action(self):
        source = load(EXAMPLES / "honeycomb-fermion.json")
        states = [tuple(int(i == j) for i in range(18)) for j in range(18)]
        model = self.assert_actions(source, states)
        for ket in states:
            self.assertEqual(model.column(ket), source_oracles.honeycomb_source(ket))

    def test_boson_two_particle_source_action_and_unbounded_space(self):
        source = load(EXAMPLES / "ordinary-boson.json")
        states = [tuple((n,) for n in q) for q in source_oracles.finite_occupations(9, 2)]
        for interaction in (1, -2):
            source["instance"]["parameters"]["U"] = interaction
            model = self.assert_actions(source, states)
            self.assertIsNone(model.dimension)
            for ket in states:
                self.assertEqual(model.column(ket), source_oracles.boson_source(ket, interaction))

    def test_mixed_tensor_product_assignment_order_and_graded_sign(self):
        source = source_oracles.Composition().mixed_model()
        source["format"] = FORMAT
        source["assignment"] = [{"factor": [[0], name], "space": space} for name, space in source["assignment"].items()]
        original = self.assert_actions(source)
        source["reference_order"] = {"axes": [0], "basis": ["right", "middle", "left"]}
        reordered = self.assert_actions(source)
        basis = list(original.full_basis())
        signed, unsigned = sp.zeros(12), sp.zeros(12)
        for j, (left, middle, right) in enumerate(basis):
            i = basis.index((right, middle, left))
            signed[i, j], unsigned[i, j] = (-1)**(left*right), 1
        old, new = original.matrix(basis), reordered.matrix(basis)
        self.assertEqual(new, signed*old*signed.H)
        self.assertNotEqual(new, unsigned*old*unsigned.H)

    def test_record_values_field_keys_and_coordinate_expressions(self):
        source = load(EXAMPLES / "square-fermion.json")
        source["domains"]["hops"]["patterns"][0]["values"] = {"weight": 2}
        source["domains"]["hops"]["patterns"][1]["values"] = {"weight": 3}
        source["fields"]["direction"] = {"kind": "pattern", "domain": "hops"}
        source["instance"]["fields"]["direction"] = [{"key": "x", "value": 5}, {"key": "y", "value": 7}]
        source["fields"]["special"] = {"kind": "occurrence", "domain": "extra"}
        source["instance"]["fields"]["special"] = [{"key": "p0", "value": 11}]
        source["terms"][0]["coefficient"] = {"add": [{"field": ["direction"]}, {"value": "weight"},
            {"anchor": 0}, {"extent": 1}, {"position": ["to", 0, "raw"]}, {"position": ["to", 1, "representative"]}]}
        source["terms"][2]["coefficient"] = {"field": ["special"]}
        source["conditions"] = [{"not": {"gt": [0, {"extent": 0}]}}, {"ge": [{"parameter": "g"}, 0]}]
        self.assert_actions(source)
        neutral = prepare_numerical_input(source)
        self.assertEqual(prepare_numerical_input(labelled(neutral, "private_target_")), neutral)
        # Conditions remain operative after transport, rather than disappearing.
        neutral["instance"]["parameters"]["p2"] = -1
        with self.assertRaises(DefinitionError):
            interpret(neutral)

    def test_multiple_boson_components_and_winding_phases(self):
        source = load(EXAMPLES / "ordinary-boson.json")
        source["local_spaces"]["B"]["basis"]["occupations"].append(7)
        # The added integer-labelled component has its own nonzero shift.
        source["local_spaces"]["B"]["operators"]["create_second"] = {"basis_action": {
            "argument": "n", "result": {"transitions": [{"state": {"shift": {
                "state": {"variable": "n"}, "component": 7, "by": 1}},
                "amplitude": {"sqrt": {"add": [{"occupation": [{"variable": "n"}, 7]}, 1]}}}]}}}
        source["boundary"] = {"B": [{"occupation_phases_pi": [{"rational": [1, 2]}, 1]},
                                       {"occupation_phases_pi": [0, 0]}]}
        view = prepare_numerical_input(source)
        old, new = interpret(source).spaces["B"], interpret(view).spaces["h0"]
        for original_name, new_name in zip(old.definitions, new.definitions):
            for state, winding, adjoint in product([(0, 0), (2, 1), (1, 3)], [(0, 0), (-2, 1), (3, 0)], [False, True]):
                self.assertEqual(old.action(original_name, state, winding, adjoint), new.action(new_name, state, winding, adjoint))

    def test_decimal_bytes_and_source_output_independence(self):
        source = load(EXAMPLES / "binary-cell.json")
        source["instance"]["parameters"]["alpha"] = Decimal("0.12345678901234567890123456789")
        view = prepare_numerical_input(source)
        restored = json.loads(json.dumps(view))
        self.assert_actions(source)
        self.assertEqual(view, restored)
        self.assertEqual(interpret(restored).terms[0].coefficient, sp.Rational(str(source["instance"]["parameters"]["alpha"])))
        source["lattice"]["basis"][0]["position"][0] = 100
        self.assertNotEqual(source["lattice"]["basis"][0]["position"], view["lattice"]["basis"][0]["position"])

    def test_bad_physical_references_and_unknown_fields_are_rejected(self):
        original = load(EXAMPLES / "square-fermion.json")
        mutations = [lambda d: d.update(target_category="hidden"),
                     lambda d: d["local_spaces"]["F"].update(description="hidden"),
                     lambda d: d["terms"][0]["operators"][0].__setitem__(1, "undefined"),
                     lambda d: d["instance"]["fields"]["xi"].pop()]
        for change in mutations:
            document = deepcopy(original)
            change(document)
            with self.assertRaises(DefinitionError):
                prepare_numerical_input(document)

    def test_cli_fresh_files_render_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "model.json"
            def run(*args):
                return subprocess.run([sys.executable, "-B", "-m", "autotqft.lattice.numerical_input", *map(str, args)],
                                      capture_output=True, text=True, check=False)
            result = run(EXAMPLES / "edge-qubits.json", "--output", target)
            self.assertEqual(result.returncode, 0, result.stderr)
            before = target.read_bytes()
            self.assertEqual(run(EXAMPLES / "edge-qubits.json", "--output", target).returncode, 2)
            self.assertEqual(target.read_bytes(), before)
            review = run(EXAMPLES / "edge-qubits.json", "--render")
            self.assertEqual(review.returncode, 0, review.stderr)
            self.assertNotIn("toric", review.stdout)
            self.assertEqual(review.stdout, render(interpret(load(target)), resolved=True))
            bad = Path(directory) / "bad.json"
            for value in ('{"format":1,"format":2}', '{"bad":NaN}'):
                bad.write_text(value)
                failed = run(bad)
                self.assertEqual(failed.returncode, 2)
                self.assertEqual(failed.stdout, "")
                self.assertNotIn("Traceback", failed.stderr)


if __name__ == "__main__":
    unittest.main()
