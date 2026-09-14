"""Actual Julia confinement and complete constant-baseline correspondence."""

from copy import deepcopy
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

import sympy as sp

from autotqft.backends import julia_process, symbolic
from autotqft.backends.operator_algebra import evaluate as baseline
from autotqft.realization.symbolic_input import prepare_symbolic_input
from autotqft.realization.symbolic_input_test import dimer, toric


class InterchangeTest(unittest.TestCase):
    def test_algebraic_energies_have_unambiguous_exact_real_roots(self):
        def node(polynomial, root_index):
            return {"real_algebraic": {"polynomial": polynomial, "root_index": root_index}}
        for index, sign in ((0, -1), (1, 1)):
            value = symbolic.read_scalar(node(["-2", "0", "1"], index))
            self.assertEqual(sp.polys.numberfields.to_number_field(value**2).as_expr(), 2)
            self.assertTrue(sign*value > 0)
        for value in (node([-2, 0, 1], True), node([-2, 0, 1], -1), node([-2, 0, 1], 2),
                      node([1, 0, 1], 0), node([0, 0, 1], 0), node([-4, 0, 2], 0),
                      node([-2, 0, 1, 0], 0), node([-2, 0, "__import__('os')"], 0),
                      node([-2, 0, True], 0), node([-2, 0, 1.0], 0),
                      {"real_algebraic": {"polynomial": [-2, 0, 1], "root_index": 0, "formula": "sqrt(2)"}}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                symbolic.read_scalar(value)

    def test_exact_field_membership_is_independent_of_constant_spelling(self):
        g = sp.Symbol("g", real=True)
        for n in range(-9, 10):
            value = sp.exp(sp.I*sp.pi*sp.Rational(n, 4))
            for original in (value, g*value):
                restored = symbolic.read_scalar(symbolic.scalar_expression(original), {"g": g})
                self.assertEqual(sp.expand_complex(restored-original).expand(), 0)
        for value in (sp.sqrt(3), sp.exp(sp.I*sp.pi/3), sp.pi, sp.Float("0.5")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                symbolic.scalar_expression(value)

    def test_exact_roundtrip_and_closed_grammar(self):
        for value in (0, 1, sp.Rational(2, 7), sp.I, sp.sqrt(2), 1+sp.I*sp.sqrt(2)):
            self.assertEqual(symbolic.read_scalar(symbolic.scalar_expression(value)), value)
        for value in ("1/2", {"rational": [True, 1]}, {"rational": [1, 0]}, {"symbol": "missing"},
                      {"algebraic": [1, 0, 0, {"constant": "i"}]}, {"pow": [1, 0.5]}):
            with self.assertRaises(ValueError):
                symbolic.read_scalar(value)
        for value in ("unparsed_formula", True, 0.5, sp.Float("0.5")):
            with self.assertRaises(ValueError):
                symbolic.read_scalar({"symbol": "g"}, {"g": value})

    def test_unavailable_confinement_never_launches(self):
        with patch.object(julia_process.sys, "platform", "unsupported"), patch.object(julia_process.subprocess, "Popen") as launch:
            result, _ = julia_process.isolated_julia(b'error("must not run")', {}, [])
        self.assertEqual(result["status"], "unavailable")
        launch.assert_not_called()


@unittest.skipUnless(sys.platform == "darwin" and os.environ.get("JULIA_BIN"), "Configured macOS Julia required.")
class ConfinedJuliaTest(unittest.TestCase):
    def test_observer_failures_leave_actual_output_bytes_unchanged(self):
        code = b'''using JSON
JSON.print(stderr,Dict("phase"=>"controlled_progress","completed"=>1,"total"=>1)); println(stderr)
write(joinpath(ENV["RESEARCH_OUTPUT"],"result.json"),"{\\"exact\\":[1,3]}")
'''
        expected = None
        for failed in (None, "julia_start", "julia_observation", "julia_return"):
            events = []
            def observe(event):
                events.append(event["phase"])
                if event["phase"] == failed:
                    raise RuntimeError("Injected observer failure")
            result, files = julia_process.isolated_julia(code, {}, ["result.json"],
                observer=observe if failed else None)
            self.assertEqual(result["status"], "completed", files.get("stderr.txt"))
            if expected is None:
                expected = files["output-result.json"]
            self.assertEqual(files["output-result.json"], expected)
            if failed:
                self.assertIn(failed, events)
        events = []
        result, _ = symbolic.pauli_reference({"qubits": 1, "max_sectors": "2", "paulis": [["4", "0"]]},
                                             observer=events.append)
        self.assertEqual(result["status"], "execution_failed")
        self.assertTrue(any(e.get("event", {}).get("phase") == "pauli_reference_failure" for e in events))
        self.assertEqual(events[-1]["phase"], "julia_return")

    def test_complete_toric_stabilizers_cross_the_confined_boundary(self):
        prepared = prepare_symbolic_input(toric(), {"Jv": "real", "Jp": "real"})
        events = []
        result, files = symbolic.evaluate({"operation": "stabilizers", "domain": prepared["domain"],
                                          "problem": prepared["problem"]}, observer=events.append)
        self.assertEqual(result["status"], "complete_stabilizer_spectrum", files.get("stderr.txt"))
        self.assertEqual((result["rank"], result["total_characters"], result["character_multiplicity"]), (6, "64", "4"))
        self.assertEqual(len(result["minimization"]["branches"]), 9)
        self.assertTrue(any(e.get("event", {}).get("phase") == "stabilizer_characters" and
                            e["event"]["completed"] == e["event"]["total"] == 64 for e in events))
        from autotqft.realization.pauli_count import interval_counts
        for je, jm in ((1, 1), (1, 2), (0, 1), (1, 0), (0, 0)):
            physical = toric()
            physical["instance"]["parameters"] = {"Jv": je, "Jp": jm}
            counted = interval_counts(physical, memory_bytes=512*1024**2, max_sectors=64, requested_count=256)
            self.assertEqual(counted["status"], "counted_reference")
            values = {"Jv": sp.Integer(je), "Jp": sp.Integer(jm)}
            actual = {}
            for row in result["spectrum"]:
                energy = symbolic.read_scalar(row["energy"], values)
                actual[energy] = actual.get(energy, 0) + int(row["multiplicity"])
            expected = {symbolic.read_scalar(row["energy"]): row["multiplicity"] for row in counted["reference_low_bands"]}
            self.assertEqual(actual, expected)

    def test_actual_packages_and_forbidden_operations(self):
        with tempfile.TemporaryDirectory(prefix="symbolic-sentinel-") as temporary, socket.socket() as server:
            server.bind(("127.0.0.1", 0))
            server.listen()
            sentinel = Path(temporary) / "sentinel.txt"
            sentinel.write_text("synthetic-private-marker")
            forbidden = Path(temporary) / "child.txt"
            code = '''using Nemo, JSON, Sockets
function denied(f)
    try; f(); false; catch; true; end
end
input=JSON.parsefile("input.json")
out=Dict("exact"=>string(QQ(2,3)),
 "read_denied"=>denied(()->read(input["sentinel"],String)),
 "write_denied"=>denied(()->write(input["sentinel"],"changed")),
 "network_denied"=>denied(()->connect(ip"127.0.0.1",input["port"])),
 "child_denied"=>denied(()->run(Cmd(["/usr/bin/touch",input["child"]]))),
 "input_write_denied"=>denied(()->write("input.json","changed")),
 "cache_write_denied"=>denied(()->write(joinpath(ENV["HOME"],"cache"),"changed")))
open(joinpath(ENV["RESEARCH_OUTPUT"],"out.json"),"w") do io; JSON.print(io,out); end
'''.encode()
            result, files = julia_process.isolated_julia(code, {"input.json": json.dumps({"sentinel": str(sentinel), "child": str(forbidden), "port": server.getsockname()[1]}).encode()},
                                                        ["out.json"], seconds=90)
            self.assertEqual(result["status"], "completed", files.get("stderr.txt"))
            output = json.loads(files["output-out.json"])
            self.assertEqual(output.pop("exact"), "2//3")
            self.assertTrue(all(output.values()), output)
            self.assertEqual(sentinel.read_text(), "synthetic-private-marker")
            self.assertFalse(forbidden.exists())
            self.assertNotIn(b"synthetic-private-marker", b"".join(files.values()))

    def test_bound_julia_solver_matches_entire_baseline_space(self):
        prepared = prepare_symbolic_input(dimer(), {"g": "real"})
        problem = prepared["problem"]
        problem["unknown"] = {"name": "Q", "basis": [{"local": [j, "local_"+p]} for p in ("X", "Y", "Z") for j in (0, 1)],
                              "coefficient_domain": "real"}
        problem["relations"] = [{"left": {"commutator": ["H", "Q"]}, "right": 0}]
        events = []
        result, files = symbolic.evaluate({"operation": "solve", "domain": prepared["domain"],
                                           "problem": problem, "branches": "univariate"}, observer=events.append)
        self.assertEqual(result["status"], "parameter_branches", files.get("stderr.txt"))
        self.assertEqual(result["coverage"], "complete_in_input_domain")
        rows = [(2, result["generic"])] + [(int(symbolic.read_scalar(b["specialization"]["g"])), b["result"]) for b in result["branches"]]
        for coupling, native in rows:
            with self.subTest(coupling=coupling):
                p = deepcopy(problem)
                p["unknown"].pop("coefficient_domain")
                expected = baseline(p, lambda x: symbolic.read_scalar(x, {"g": sp.Integer(coupling)}), "solve")
                self.assertEqual(native["operator_freedom_dimension"], expected["operator_freedom_dimension"])
                self.assertEqual(native["coefficient_nullity"], expected["coefficient_nullity"])
                left = sp.Matrix([[symbolic.read_scalar(x, {"g": sp.Integer(coupling)}) for x in v]
                                  for v in native["coefficient_directions"]]).T
                right = sp.Matrix([[sp.Rational(x) for x in v] for v in expected["coefficient_directions"]]).T
                self.assertEqual(left.rank(), left.row_join(right).rank())
                self.assertEqual(left.rank(), right.rank())
        self.assertIn("Manifest.toml", files)
        self.assertEqual(events[0]["phase"], "julia_start")
        self.assertEqual(events[-1]["phase"], "julia_return")
        self.assertTrue(any(e["phase"] == "julia_observation" and e["event"].get("phase") == "linear_pivot" for e in events))

    def test_syntax_exception_time_and_memory_outcomes(self):
        for code, seconds, memory, expected in [
            (b"function broken(", 10, 2*1024**3, "execution_failed"),
            (b'error("controlled failure")', 10, 2*1024**3, "execution_failed"),
            (b"sleep(10)", 1, 2*1024**3, "resource_limit"),
            (b"x=ones(UInt8,1024^3); sleep(10)", 15, 256*1024**2, "resource_limit")]:
            with self.subTest(code=code):
                result, files = julia_process.isolated_julia(code, {}, [], seconds=seconds, memory_bytes=memory)
                self.assertEqual(result["status"], expected, files.get("stderr.txt"))
                self.assertEqual(files["main.jl"], code)


if __name__ == "__main__":
    unittest.main()
