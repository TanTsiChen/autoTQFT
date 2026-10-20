"""Bounded fusion-tree experiment, not a maintained or trusted verifier route.

Construct rotation matrices from path states, independently of the native
pentagon contraction loop. All arithmetic is in Q[z]/(z^4-z^2+1).
"""

from copy import deepcopy
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys
import tempfile
import time
from unittest import mock

import sympy as sp
from sympy.polys.matrices import DomainMatrix

from autotqft.verification.category_test import field_a4, input_bytes
from autotqft.backends.category_execution import CategoryVerificationSession
from autotqft.evidence import category_record as RECORD
from autotqft.realization.category_input import export_category_input

from associahedron import geometry


class Trees:
    def __init__(self, spec):
        x = sp.Symbol("x")
        self.K = sp.QQ.algebraic_field(sp.CRootOf(x**4-x**2+1, 3))
        self.labels, self.unit = spec["labels"], spec["unit"]
        self.N = {(a, b, c): n for a, b, c, n in spec["N"]}
        self.F = {}
        for key, value in spec["F"].items():
            parts = key.split("|")
            coords = [value["rat"]] if "rat" in value else value["coordinates"]
            self.F[tuple(parts[:6]) + tuple(map(int, parts[6:]))] = sum(
                (self.K.convert(sp.Rational(p, q)) * self.K.unit**i
                 for i, (p, q) in enumerate(coords)), self.K.zero)
        # Per-instance bounded caches; mutations receive a fresh object.
        self.states = cache(self.states)
        self.rotation = cache(self.rotation)

    def n(self, a, b, c):
        return self.N.get((a, b, c), 0)

    def f(self, a, b, c, d, e, f, al, be, ga, de):
        if a == self.unit:
            return self.K.convert(int(e == b and f == d and be == ga))
        if b == self.unit:
            return self.K.convert(int(e == a and f == c and be == de))
        if c == self.unit:
            return self.K.convert(int(e == d and f == b and al == de))
        return self.F[a, b, c, d, e, f, al, be, ga, de]

    def states(self, tree, output):
        # A leaf carries its simple label; a vertex additionally carries its
        # output label, multiplicity copy, and both child path states.
        if isinstance(tree, str):
            return ((output,),) if tree == output else ()
        return tuple((output, i, left, right)
                     for a, b in product(self.labels, repeat=2)
                     for left in self.states(tree[0], a)
                     for right in self.states(tree[1], b)
                     for i in range(1, self.n(a, b, output) + 1))

    def coefficient(self, source, target, row, col):
        if row[0] != col[0]:
            return self.K.zero
        left, right = source
        if isinstance(left, tuple) and target == (left[0], (left[1], right)):
            ab, c = row[2:]
            a, b = ab[2:]
            aa, bc = col[2:]
            bb, cc = bc[2:]
            if (a, b, c) != (aa, bb, cc):
                return self.K.zero
            return self.f(a[0], b[0], c[0], row[0], ab[0], bc[0],
                          ab[1], row[1], bc[1], col[1])
        if right == target[1]:
            if row[1] != col[1] or row[3] != col[3]:
                return self.K.zero
            return self.coefficient(left, target[0], row[2], col[2])
        if left == target[0]:
            if row[1] != col[1] or row[2] != col[2]:
                return self.K.zero
            return self.coefficient(right, target[1], row[3], col[3])
        raise ValueError("not a single forward rotation")

    def rotation(self, source, target, output):
        rows, cols = self.states(source, output), self.states(target, output)
        assert len(rows) == len(cols)
        return DomainMatrix([[self.coefficient(source, target, row, col)
                              for col in cols] for row in rows],
                            (len(rows), len(cols)), self.K).to_sparse()

    def path(self, path, output):
        result = self.rotation(path[0], path[1], output)
        for a, b in zip(path[1:], path[2:]):
            result = result.matmul(self.rotation(a, b, output))
        return result

    def pentagons(self, first_labels):
        counts = {a: 0 for a in first_labels}
        failures = []
        for a, b, c, d, out in product(first_labels, self.labels, self.labels,
                                      self.labels, self.labels):
            source, target = (((a, b), c), d), (a, (b, (c, d)))
            dimension = len(self.states(source, out))
            if not dimension:
                continue
            short = self.path([source, ((a, b), (c, d)), target], out)
            long = self.path([source, ((a, (b, c)), d), (a, ((b, c), d)), target], out)
            counts[a] += dimension**2
            if short != long:
                failures.append([a, b, c, d, out])
        return dict(counts=counts, failed_blocks=failures)

    def invertible_blocks(self):
        count = 0
        for a, b, c, out in product(self.labels, repeat=4):
            if not self.states(((a, b), c), out):
                continue
            if not self.rotation(((a, b), c), (a, (b, c)), out).det():
                return dict(invertible=False, failed_block=[a, b, c, out])
            count += 1
        return dict(invertible=True, blocks=count)

    def generated(self, generators):
        seen = {self.unit}
        while True:
            following = seen | {z for g in generators for x in seen
                                for z in self.labels if self.n(g, x, z)}
            if following == seen:
                return sorted(seen)
            seen = following


def mixed_gauge(spec):
    """Non-diagonal change in the two-dimensional Hom(3 tensor 3, 3)."""
    calc = Trees(spec)
    K = calc.K
    U = DomainMatrix([[K.one, K.one], [K.zero, K.one]], (2, 2), K)

    def u(a, b, c, i, j):
        if (a, b, c) == ("3", "3", "3"):
            return U.to_list()[i-1][j-1]
        return K.convert(int(i == j))

    def basis(tree, out):
        states = calc.states(tree, out)
        def entry(row, col):
            if row[2][0] != col[2][0] or row[3][0] != col[3][0]:
                return K.zero
            value = u(row[2][0], row[3][0], out, row[1], col[1])
            for side in (2, 3):
                r, c = row[side], col[side]
                if len(r) > 1:
                    value *= u(r[2][0], r[3][0], r[0], r[1], c[1])
            return value
        return DomainMatrix([[entry(r, c) for c in states] for r in states],
                            (len(states), len(states)), K)

    changed = deepcopy(spec)
    for a, b, c, out in product(calc.labels, repeat=4):
        if calc.unit in (a, b, c):
            continue
        left, right = ((a, b), c), (a, (b, c))
        rows, cols = calc.states(left, out), calc.states(right, out)
        if not rows:
            continue
        transformed = (basis(left, out).matmul(calc.rotation(left, right, out).to_dense())
                       .matmul(basis(right, out).inv())).to_list()
        for i, row in enumerate(rows):
            for j, col in enumerate(cols):
                key = "|".join(map(str, (a, b, c, out, row[2][0], col[3][0],
                                        row[2][1], row[1], col[3][1], col[1])))
                coefficients = list(reversed(transformed[i][j].to_list()))
                changed["F"][key] = {"coordinates": [[int(q.numerator), int(q.denominator)]
                                                     for q in coefficients] or [[0, 1]]}
    return changed


def bridge_controls(spec):
    """Check naturality squares and every AB-summand copy in five-object faces.

    The altered input is deliberately incoherent. Squares must still commute;
    this check therefore cannot accidentally assume the pentagon conclusion.
    """
    calc = Trees(spec)
    vertices, edges, faces = geometry()
    leaves, output = ("3", "3", "1p", "3", "3"), "3"

    def label(tree):
        return leaves[tree] if isinstance(tree, int) else tuple(map(label, tree))

    matrices = [calc.rotation(label(vertices[a]), label(vertices[b]), output)
                for a, b in edges]
    square_count = 0
    for face in faces.values():
        if len(face) != 4:
            continue
        value = DomainMatrix.eye(matrices[0].shape[0], calc.K)
        for edge in face:
            step = matrices[abs(edge)-1]
            value = value.matmul(step if edge > 0 else step.inv())
        assert value == DomainMatrix.eye(value.shape[0], calc.K)
        square_count += 1

    def collapse(tree, simple):
        if tree == (0, 1):
            return simple
        return leaves[tree] if isinstance(tree, int) else tuple(collapse(t, simple) for t in tree)

    def restrict(tree, state, simple, copy):
        if tree == (0, 1):
            return (simple,) if state[:2] == (simple, copy) else None
        if isinstance(tree, int):
            return state
        left = restrict(tree[0], state[2], simple, copy)
        right = restrict(tree[1], state[3], simple, copy)
        return None if left is None or right is None else (state[0], state[1], left, right)

    # Each target edge preserves all AB simple-summand *copies*, and its
    # restriction is exactly the corresponding four-object rotation matrix.
    summand_checks = 0
    for signed in faces[(0, 1)]:
        a, b = edges[abs(signed)-1]
        source, target = vertices[a], vertices[b]
        rows, cols = calc.states(label(source), output), calc.states(label(target), output)
        full = matrices[abs(signed)-1]
        entries = {}
        for simple in calc.labels:
            for copy in range(1, calc.n("3", "3", simple)+1):
                selected_rows = [(i, restrict(source, state, simple, copy)) for i, state in enumerate(rows)]
                selected_cols = [(i, restrict(target, state, simple, copy)) for i, state in enumerate(cols)]
                selected_rows = [(i, s) for i, s in selected_rows if s is not None]
                selected_cols = [(i, s) for i, s in selected_cols if s is not None]
                collapsed_source, collapsed_target = collapse(source, simple), collapse(target, simple)
                reference_rows = calc.states(collapsed_source, output)
                reference_cols = calc.states(collapsed_target, output)
                reference = calc.rotation(collapsed_source, collapsed_target, output).to_list()
                assert {s for _, s in selected_rows} == set(reference_rows)
                assert {s for _, s in selected_cols} == set(reference_cols)
                for i, row in selected_rows:
                    for j, col in selected_cols:
                        value = reference[reference_rows.index(row)][reference_cols.index(col)]
                        if value:
                            entries.setdefault(i, {})[j] = value
                summand_checks += 1
        reconstructed = DomainMatrix(entries, full.shape, calc.K)
        assert full == reconstructed
    return dict(five_object_labels=leaves, output=output, path_dimension=matrices[0].shape[0],
                naturality_squares=square_count, summand_copy_edge_checks=summand_checks)


def main():
    destination = Path(sys.argv[1])
    destination.mkdir(parents=True, exist_ok=True)
    _, base = field_a4()
    base["R"] = {}
    controls = {"known_A4": base, "mixed_multiplicity_gauge": mixed_gauge(base)}
    original_values = Trees(base).F
    mixed_values = Trees(controls["mixed_multiplicity_gauge"]).F
    gauge_changes = sum(value != mixed_values[key] for key, value in original_values.items())
    assert gauge_changes > 0
    changed = deepcopy(base)
    changed["F"]["1p|1p|1p|1|1pp|1pp|1|1|1|1"] = {"rat": [-1, 1]}
    controls["nongenerator_first_F_changed"] = changed
    changed = deepcopy(controls["mixed_multiplicity_gauge"])
    # Elementary row addition in the 7x7 F(3,3,3;3) block retains invertibility.
    calc = Trees(changed)
    for key in changed["F"]:
        p = key.split("|")
        if p[:5] == ["3"]*5 and p[6:8] == ["1", "1"]:
            other = tuple(p[:6]) + (1, 2, int(p[8]), int(p[9]))
            value = calc.F[tuple(p[:6]) + tuple(map(int, p[6:]))] + calc.F[other]
            changed["F"][key] = {"coordinates": [[int(q.numerator), int(q.denominator)]
                for q in reversed(value.to_list())] or [[0, 1]]}
    controls["invertible_multiplicity_row_corruption"] = changed

    results = []
    for name, spec in controls.items():
        start = time.monotonic()
        calc = Trees(spec)
        selected = calc.pentagons(["3"])
        complete = calc.pentagons(calc.labels)
        invertibility = calc.invertible_blocks()
        assert invertibility["invertible"]
        positive = name in ("known_A4", "mixed_multiplicity_gauge")
        assert (not selected["failed_blocks"]) == positive
        assert (not complete["failed_blocks"]) == positive
        assert calc.generated(["3"]) == sorted(calc.labels)
        assert calc.generated(["1p"]) != sorted(calc.labels)
        row = dict(name=name, selected=selected, complete=complete,
                   invertibility=invertibility, seconds=time.monotonic()-start)
        if name in ("mixed_multiplicity_gauge", "invertible_multiplicity_row_corruption"):
            row["bridge"] = bridge_controls(spec)
        results.append(row)
        print(json.dumps(dict(name=name, selected_failures=len(selected["failed_blocks"]),
                              full_failures=len(complete["failed_blocks"]), seconds=row["seconds"])), flush=True)

    incomplete = deepcopy(base)
    del incomplete["F"][next(iter(incomplete["F"]))]
    singular = deepcopy(base)
    singular["F"]["1p|1p|1p|1|1pp|1pp|1|1|1|1"] = {"rat": [0, 1]}
    bad_unit = deepcopy(base)
    bad_unit["F"]["1|3|3|1|3|1|1|1|1|1"] = {"rat": [2, 1]}
    controls.update(missing_F=incomplete, singular_F=singular, contradictory_unit=bad_unit)
    expected = ["PROVED", "PROVED", "DISPROVED", "DISPROVED",
                "INPUT_INCOMPLETE", "DISPROVED", "INPUT_INVALID"]
    perturbations = []
    for ordinal, key in enumerate(base["F"]):
        changed = deepcopy(base)
        value = changed["F"][key]
        if "rat" in value:
            p, q = value["rat"]
            value["rat"] = [p+q, q]
        else:
            p, q = value["coordinates"][0]
            value["coordinates"][0] = [p+q, q]
        calc = Trees(changed)
        selected, full = calc.pentagons(["3"]), calc.pentagons(calc.labels)
        assert bool(selected["failed_blocks"]) == bool(full["failed_blocks"])
        invertible = calc.invertible_blocks()["invertible"]
        outcome = "DISPROVED" if full["failed_blocks"] or not invertible else "PROVED"
        controls[f"coordinate_plus_one_{ordinal}"] = changed
        expected.append(outcome)
        perturbations.append(dict(F_key=key, selected_failing_blocks=len(selected["failed_blocks"]),
                                  full_failing_blocks=len(full["failed_blocks"]), invertible=invertible))
    print(json.dumps(dict(coordinate_perturbations=len(perturbations), entering="unchanged native batch")), flush=True)
    start = time.monotonic()
    with CategoryVerificationSession() as session:
        records = session.verify_many(map(input_bytes, controls.values()), braided=False)
    public_seconds = time.monotonic()-start
    public = []
    for (name, spec), record, outcome in zip(controls.items(), records, expected):
        assert record.outcome == outcome, (name, record.checks)
        if name.startswith("coordinate_plus_one_"):
            assert "pentagon" in record.checks[-1]["detail"], record.checks
        # These are disposable regression proofs, not new DB/category products.
        with tempfile.TemporaryDirectory(prefix="matrix-control-", dir=destination) as tmp:
            path = Path(tmp) / "CATEGORY.json"
            RECORD.retain(record, path)
            with mock.patch("subprocess.Popen", side_effect=AssertionError("cold read started a process")):
                assert RECORD.reopen(path).input_bytes == input_bytes(spec)
                if record.outcome == "PROVED":
                    view = export_category_input(tmp)
                    assert view["complete_presentation"] == spec
        public.append(dict(name=name, checks=record.checks))
    result = dict(scope="bounded genuine-multiplicity research; no trusted adoption",
                  field="Q[z]/(z^4-z^2+1)", generator="3", generation=["1", "1p", "1pp", "3"],
                  nongenerating="1p", gauge_changed_exact_entries=gauge_changes,
                  controls=results, perturbations=perturbations, public=public,
                  public_batch_seconds=public_seconds,
                  public_complete_path_seconds=time.monotonic()-start, production_changed=False)
    (destination / "matrix-controls.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(dict(public_outcomes=Counter(r.outcome for r in records), seconds=public_seconds)), flush=True)


if __name__ == "__main__":
    main()
