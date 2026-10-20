"""All-phase anomaly check of the 49 restricted D9 extension images.

Mixed anomalies with K19 give affine equations on the 25 phase parameters.
Only if these equations survive is a search over the remaining phases needed.
"""
from itertools import combinations
from math import lcm
from pathlib import Path
import argparse
import hashlib
import json
import os

import numpy as np
import sympy as sp

from algebra import affine_solve, bits, nullspace, pack, span
from lattices import Lattice

ROOT = Path(__file__).resolve().parents[1]


class Engine:
    def __init__(self, lattice, frame):
        self.lattice = lattice
        self.left = lattice.B*frame.inv()
        self.right = frame*lattice.Binv
        self.matrices = {}
        self.models = {}

    def matrix(self, mask):
        if mask not in self.matrices:
            self.matrices[mask] = self.left*sp.diag(*[1-2*((mask >> j) & 1) for j in range(40)])*self.right
        return self.matrices[mask]

    def model(self, mask):
        if mask not in self.models:
            matrix = self.matrix(mask)
            fixed = self.lattice.fixed_rows(matrix)
            if fixed.rows:
                inverse = (fixed*self.lattice.G*fixed.T).inv()
                den = lcm(*[int(x.q) for x in inverse])
                scaled = np.array((den*inverse).tolist(), dtype=np.int64)
            else:
                den, scaled = 1, np.zeros((0, 0), dtype=np.int64)
            correction = np.array([self.lattice.F(matrix, fixed[i, :]) for i in range(fixed.rows)], dtype=np.int64)
            rows = np.array(fixed.tolist(), dtype=np.int64).reshape((fixed.rows, 40)) % 2
            self.models[mask] = (fixed, rows, correction, den, scaled)
        return self.models[mask]

    def anomalies(self, mask, phases):
        fixed, rows, correction, den, scaled = self.model(mask)
        t = np.array([bits(x, 40) for x in phases], dtype=np.int64)
        b = (t@rows.T+correction) % 2
        # Bound every intermediate, so int64 arithmetic remains exact.
        assert fixed.rows**2*max(1, int(np.max(np.abs(scaled), initial=0))) < 2**60
        numerator = (40-fixed.rows)*den+2*np.sum((b@scaled)*b, axis=1)
        assert np.all(numerator % (4*den) == 0), (mask, den, numerator.tolist())
        return ((numerator//(4*den)) % 2).tolist()

    def word_lifts(self, record):
        masks = record["image_sign_generators"]
        particular = int(record["phase_particular"])
        kernel = [int(x) for x in record["phase_kernel_mod_K19"]]
        dimension = len(kernel)
        gen_phases = [0]+[(particular >> (40*i)) & ((1 << 40)-1) for i in range(6)]
        gen_changes = [[0]*dimension]+[[(row >> (40*i)) & ((1 << 40)-1) for row in kernel] for i in range(6)]
        words = {0: (0, 0, [0]*dimension)}
        for i, (mask, phase, changes) in enumerate(zip(masks, gen_phases, gen_changes)):
            s = self.matrix(mask)
            additions = {}
            for old_word, (old_mask, old_phase, old_changes) in words.items():
                if old_word.bit_count() >= 2:
                    continue
                old_s = self.matrix(old_mask)
                rows = [pack(old_s[i, :]) for i in range(40)]
                def act(t):
                    return sum(((row & t).bit_count() % 2) << i for i, row in enumerate(rows))
                correction = sum(self.lattice.F(s, old_s[i, :]) << i for i in range(40))
                additions[old_word | (1 << i)] = (old_mask ^ mask, old_phase ^ act(phase) ^ correction,
                                                [a ^ act(b) for a, b in zip(old_changes, changes)])
            words.update(additions)
        return words


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", type=int, help="Only this zero-based image; omit for all images")
    args = parser.parse_args()
    witness = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    source = json.loads((ROOT/"results/round8_d9_extension_phases.json").read_text())
    inputs = json.loads((ROOT/"results/round8_d9_extension_input.json").read_text())
    lattice = Lattice("D9_round8", sp.Matrix(witness["lattice"]["B"]), sp.Rational(1, 8))
    engine = Engine(lattice, sp.Matrix(inputs["frame"]))
    toral20 = sp.Matrix([bits(x, 40) for x in witness["toral_basis"]])
    result = []
    indices = range(len(source["records"])) if args.index is None else [args.index]
    for index in indices:
        record = source["records"][index]
        dimension = record["phase_kernel_mod_K19_dimension"]
        assert dimension == 25 and record["consistent"]
        toral19 = sp.Matrix([bits(x, 20) for x in nullspace([record["hyperplane"]], 20)])*toral20
        toral_chars = [pack(row) for row in (toral19*lattice.G).tolist()]
        words = engine.word_lifts(record)
        equations, origins = [], []
        for word in range(1, 128):
            if word.bit_count() > 2:
                continue
            mask, phase, changes = words[word]
            samples = [phase]+[phase ^ change for change in changes]
            values = engine.anomalies(mask, samples)
            for k, character in enumerate(toral_chars):
                shifted = engine.anomalies(mask, [t ^ character for t in samples])
                derivative = [a ^ b for a, b in zip(values, shifted)]
                coefficient = sum((derivative[i+1] ^ derivative[0]) << i for i in range(dimension))
                equations.append((coefficient, derivative[0]))
                origins.append([word, k])
        sol = affine_solve(equations, dimension, certificate=True)
        out = {"image_index": index, "hyperplane": record["hyperplane"],
               "quotient_plane": record["quotient_plane"], "phase_variables": dimension,
               "mixed_equations": len(equations), "mixed_consistent": sol["consistent"]}
        if not sol["consistent"]:
            indices_used = sol["contradiction_rows"]
            out.update({"status": "EXCLUDED_BY_MIXED_ANOMALY",
                        "contradiction": [{"origin_image_word_toral_index": origins[i],
                                           "coefficient": equations[i][0], "rhs": equations[i][1]}
                                          for i in indices_used]})
        else:
            out["remaining_phase_dimension"] = sol["dimension"]
            out["remaining_phase_particular"] = sol["particular"]
            out["remaining_phase_basis"] = sol["kernel"]
            out["status"] = "MIXED_SURVIVOR_REQUIRES_PURE_ANOMALY"
        result.append(out)
        print(index+1, out["status"], out.get("remaining_phase_dimension", ""), flush=True)
        path = ROOT/"results"/(f"round8_d9_extension_anomaly_{args.index}.json" if args.index is not None else "round8_d9_extension_anomaly.json")
        output = {"status": "IN_PROGRESS" if len(result) < len(indices) else "PASS_RESTRICTED_MIXED_ANOMALY_CHECK",
                  "scope": source["scope"], "images_checked": len(result),
                  "excluded_images": sum(x["status"] == "EXCLUDED_BY_MIXED_ANOMALY" for x in result),
                  "full_branch_closed": False, "records": result,
                  "linearity_justification": "On a fixed image involution its commuting toral phase changes form an elementary group; the cyclic anomaly on its toral coset is quadratic, so its derivative along a fixed toral character is affine linear",
                  "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                     for name in ["results/round8_d9_extension_phases.json", "results/round8_d9_extension_input.json", "results/round8_d9_witness.json"]}}
        path.write_text(json.dumps(output, indent=2)+"\n")


if __name__ == "__main__":
    main()
