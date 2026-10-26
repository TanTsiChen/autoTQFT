"""Bounded v2 release checks: authoring, compatibility and public consumption.

No eigensolver is run. Equivalent and deliberately incorrect transcriptions
are compared against the existing independent six-mode coordinate formula.
These trials are not a measurement of an autonomous LLM converter's accuracy.
"""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator
import sympy as sp

from . import DefinitionError, FORMAT, LocalSpace, interpret, load
from .interpretation_test import square_source
from .render import render


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
SCHEMA = ROOT / "harness/contracts/lattice-model.v2.schema.json"


def explicit_square(source):
    """Transcribe the coordinate supports, without using resolved records."""
    document = deepcopy(source)
    records, ids = [], {}
    for y in range(2):
        for x in range(3):
            for axis, displacement in [("x", (1, 0)), ("y", (0, 1))]:
                name = f"bond_{axis}_{x}_{y}"
                ids[(axis, (x, y))] = name
                records.append({"id": name, "members": {
                    "from": {"basis": "A", "cell": [x, y]},
                    "to": {"basis": "A", "cell": [x+displacement[0], y+displacement[1]]}}})
    document["domains"]["hops"] = {"members": ["from", "to"], "records": records}
    for item in document["instance"]["fields"]["tau"]:
        axis, anchor = item["key"]
        item["key"] = ids[(axis, tuple(anchor))]
    return document


class LatticeRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.square = load(EXAMPLES / "square-fermion.json")
        cls.basis = list(interpret(cls.square).full_basis())
        cls.expected = [square_source(ket) for ket in cls.basis]
        cls.schema = json.loads(SCHEMA.read_text())
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def check_formula(self, document):
        model = interpret(document)
        self.assertEqual([model.column(ket) for ket in self.basis], self.expected)

    def test_finite_successors_preserve_source_definitions_and_identity(self):
        paths = sorted(p for p in EXAMPLES.glob("*.json") if p.name != "ordinary-boson.json")
        self.assertEqual(len(paths), 4)
        for path in paths:
            with self.subTest(model=path.name):
                # Standard JSON types for the structural validator; exact
                # decimal parsing is exercised by the authoritative reader.
                self.validator.validate(json.loads(path.read_text()))
                document = load(path)
                source = ROOT / document["source_map"]["input"]["path"]
                self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), document["source_map"]["input"]["sha256"])
                predecessor = load(source)
                physical = lambda d: {k: v for k, v in d.items() if k not in ("format", "source_map")}
                self.assertEqual(physical(document), physical(predecessor))
                before, after = interpret(predecessor), interpret(document)
                self.assertEqual(before.terms, after.terms)
                self.assertEqual(before.geometry.factors, after.geometry.factors)
                self.assertEqual(after.summary()["format"], FORMAT)
                self.assertEqual(before.summary()["format"], "lattice-model-candidate-1")

    def test_unbounded_boson_is_a_rejection_control_not_a_supported_example(self):
        document = load(EXAMPLES / "ordinary-boson.json")
        self.assertFalse(self.validator.is_valid(document))
        for marker in (FORMAT, "lattice-model-candidate-1"):
            document["format"] = marker
            before = deepcopy(document)
            with self.subTest(marker=marker), self.assertRaisesRegex(
                    DefinitionError, "General-boson occupation spaces are unsupported"):
                interpret(document)
            self.assertEqual(document, before)

    def test_compact_explicit_and_expanded_hc_match_coordinate_formula(self):
        self.check_formula(self.square)
        self.check_formula(explicit_square(self.square))
        document = deepcopy(self.square)
        hop = document["terms"][0]
        hop["hc"] = False
        returned = deepcopy(hop)
        returned.update(id="return_hop", coefficient={"conjugate": hop["coefficient"]},
                        operators=[["F", "c_dag", "to"], ["F", "c", "from"]])
        document["terms"].append(returned)
        self.check_formula(document)

    def test_plausible_wrong_transcriptions_are_detected_by_source_action(self):
        for mistake in ("reverse_without_conjugation", "onsite_sign", "disorder_binding",
                        "hc_on_self_adjoint", "translate_exception", "deduplicate_endpoints"):
            document = deepcopy(self.square)
            if mistake == "reverse_without_conjugation":
                document["terms"][0]["operators"] = [["F", "c_dag", "to"], ["F", "c", "from"]]
            elif mistake == "onsite_sign":
                term = document["terms"][1]
                term["coefficient"] = {"multiply": [-1, term["coefficient"]]}
            elif mistake == "disorder_binding":
                entries = document["instance"]["fields"]["xi"]
                entries[0]["value"], entries[1]["value"] = entries[1]["value"], entries[0]["value"]
            elif mistake == "hc_on_self_adjoint":
                document["terms"][1]["hc"] = True
            elif mistake == "translate_exception":
                domain = document["domains"]["extra"]
                domain["patterns"] = domain.pop("records")
                for member in domain["patterns"][0]["members"].values():
                    member["offset"] = member.pop("cell")
            else:
                document = explicit_square(document)
                removed = {f"bond_y_{x}_1" for x in range(3)}
                document["domains"]["hops"]["records"] = [r for r in document["domains"]["hops"]["records"] if r["id"] not in removed]
                document["instance"]["fields"]["tau"] = [r for r in document["instance"]["fields"]["tau"] if r["key"] not in removed]
            with self.subTest(mistake=mistake):
                self.validator.validate(document)
                model = interpret(document)
                self.assertNotEqual([model.column(ket) for ket in self.basis], self.expected)

    def test_circumference_two_keeps_both_vertical_channels(self):
        model = interpret(self.square)
        channels = [r for r in model.domains["hops"]["records"] if r["pattern"] == "y" and r["anchor"][0] == 0]
        self.assertEqual([r["key"] for r in channels], [("y", (0, 0)), ("y", (0, 1))])
        self.assertEqual([r["members"]["to"]["cell"] for r in channels], [(0, 1), (0, 2)])
        self.assertEqual([r["members"]["to"]["winding"] for r in channels], [(0, 0), (0, 1)])
        self.assertEqual(len(model.terms), 31)
        a, b = (1, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0)
        # Both directed terms plus their whole adjoints contribute to this entry.
        self.assertEqual(model.column(b)[a], -sp.Rational(69, 17)+sp.I/19)

    def test_schema_success_is_not_semantic_success(self):
        document = deepcopy(self.square)
        document["terms"][0]["operators"][0][1] = "undeclared"
        document["terms"][0]["coefficient"] = 0
        self.validator.validate(document)
        with self.assertRaisesRegex(DefinitionError, "undefined local operator"):
            interpret(document)
        document = deepcopy(self.square)
        document["instance"]["fields"]["xi"].pop()
        self.validator.validate(document)
        with self.assertRaisesRegex(DefinitionError, "keys do not cover"):
            interpret(document)

    def test_basis_strings_are_not_implicitly_split(self):
        for basis in ({"states": "01"}, {"occupations": "ab"}):
            with self.subTest(basis=basis), self.assertRaisesRegex(DefinitionError, "must be a list"):
                LocalSpace({"basis": basis, "operators": {}})

    def test_malformed_bindings_fail_at_the_public_definition_boundary(self):
        changes = [
            lambda d: d.update(local_spaces=[]),
            lambda d: d.update(assignment={"A": []}),
            lambda d: d["terms"][0].update(domain=[]),
            lambda d: d["terms"][0].update(operators=[[[], "c", "from"]]),
            lambda d: d["lattice"]["basis"][0].update(position="00"),
            lambda d: d.update(reference_order={"axes": [1, 0], "basis": "A"}),
            lambda d: d["fields"]["tau"].update(domain=[]),
            lambda d: d["instance"]["parameters"].update({"": 1}),
            lambda d: d["terms"][0].update(coefficient={"parameter": []}),
            lambda d: d["terms"][0].update(coefficient={"field": [[]]}),
            lambda d: d["terms"][0].update(coefficient={"value": []}),
            lambda d: d["local_spaces"]["F"]["operators"].update(bad={"expression": {"operator": []}}),
        ]
        for index, change in enumerate(changes):
            document = deepcopy(self.square)
            change(document)
            with self.subTest(case=index):
                self.assertFalse(self.validator.is_valid(document))
                with self.assertRaises(DefinitionError):
                    interpret(document)

    def test_input_mutation_cannot_change_interpreted_action_or_view(self):
        document = deepcopy(self.square)
        model = interpret(document)
        before = render(model)
        document["terms"][0]["coefficient"] = 0
        document["local_spaces"]["F"]["operators"]["c"]["matrix"][0][1] = 7
        self.assertEqual(render(model), before)
        self.assertEqual([model.column(ket) for ket in self.basis], self.expected)

    def test_review_view_exposes_field_keys_lifts_and_hc(self):
        model = interpret(self.square)
        view = render(model, resolved=True)
        self.assertNotIn("declared key", view)
        for text in ("tau[hops: (pattern ID, anchor)]", "xi[representative_factor(site)]",
                     "offset [0, 1]", "cell [2, 1]", "12 + 12 adjoints",
                     "(0, 2)", "(0, 1)", "Generated adjoint"):
            self.assertIn(text, view)
        self.assertEqual(view.split("## Resolved operator contributions", 1)[1].count("| ` ('"), 31)
        document = explicit_square(self.square)
        self.assertIn("tau[hops: record ID]", render(interpret(document)))

    def test_arbitrary_labels_remain_literal_in_the_review(self):
        document = deepcopy(self.square)
        document["id"] = "sample`|\n## injected heading"
        document["terms"][0]["id"] = "bond|`label"
        view = render(interpret(document))
        self.assertNotIn("\n## injected heading", view)
        self.assertIn("\\|", view.splitlines()[0])
        self.assertIn("\\n", view.splitlines()[0])
        self.assertIn("bond\\|`label", view)

    def test_public_cli_validates_and_rejects_unsupported_or_missing_inputs(self):
        command = [sys.executable, "-B", "-m", "autotqft.lattice"]
        def run(*args):
            return subprocess.run(command+list(args), cwd=ROOT, text=True, capture_output=True)
        result = run("validate", str(EXAMPLES / "square-fermion.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["format"], FORMAT)
        self.assertEqual(run("--version").stdout.strip(), FORMAT)
        for operation in ("validate", "model", "local", "couplings"):
            rejected = run(operation, str(EXAMPLES / "ordinary-boson.json"))
            self.assertEqual(rejected.returncode, 2, rejected.stdout)
            self.assertIn("General-boson occupation spaces are unsupported", rejected.stderr)
        old = run("validate", str(ROOT / "harness/contracts/examples/toric_code.lattice-model.json"))
        self.assertEqual(old.returncode, 2)
        with tempfile.TemporaryDirectory() as directory:
            missing = run("validate", str(Path(directory) / "missing.json"))
            self.assertEqual(missing.returncode, 2)
            self.assertNotIn("Traceback", missing.stderr)
        self.assertEqual(run("couplings", str(EXAMPLES / "square-fermion.json"), "--resolved").returncode, 2)


if __name__ == "__main__":
    unittest.main()
