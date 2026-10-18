#!/usr/bin/env python
"""Exact c=16 character IP in a stated orthogonal-group symmetry class.

The symmetry is O^+(2,2) wr S_r on r hyperbolic planes. Every orbit value
is the character of EACH module in the orbit, not an aggregate character.
The proof of the all-order positive basis is in K12_REPORT.tex.
UNSAT in this class is not an unrestricted IP upper bound.
"""
import argparse
import json
import math
import os
from pathlib import Path
import time

import z3

ROOT = Path(__file__).resolve().parents[1]


def orbits(r):
    return [(j, l) for l in range(r + 1) for j in range(r + 1 - l)]


def fourier(r, row, labels):
    j, l = row
    poly = {(0, 0): 1}
    for coefficients, exponent in [((1, 2, 1), r-j-l), ((1, 0, -1), j),
                                    ((1, -2, 1), l)]:
        for _ in range(exponent):
            new = {}
            for (a, b), value in poly.items():
                for key, mult in [((a, b), coefficients[0]),
                                  ((a+1, b), coefficients[1]),
                                  ((a, b+1), coefficients[2])]:
                    new[key] = new.get(key, 0) + value*mult
            poly = new
    return [poly.get(label, 0) for label in labels]


def search(r, timeout):
    start = time.monotonic()
    labels = orbits(r)
    odd = [a for a in labels if a[1] % 2]
    even = [a for a in labels if not a[1] % 2]
    v = 2**r
    solver = z3.Solver()
    solver.set(timeout=timeout*1000)
    m = {a: z3.Int(f"m_{a[0]}_{a[1]}") for a in odd}
    n = {a: z3.Int(f"n_{a[0]}_{a[1]}") for a in even}
    solver.add(*[x >= 0 for x in m.values()])
    solver.add(*[z3.And(x >= 0, x <= 496) for x in n.values()])
    for row in labels:
        f = sum(coeff * m[col] for coeff, col in zip(fourier(r, row, odd), odd))
        if row in m:
            solver.add(2*f == v*m[row])
        else:
            solver.add(16*f == 16*v*int(row == (0, 0))+v*n[row]-512)
    result = solver.check()
    out = {"c": 16, "r": r, "symmetry": "O^+(2,2) wr S_r",
           "scope": "exact orbit-invariant IP; not the unrestricted IP",
           "result": str(result), "elapsed_seconds": time.monotonic()-start,
           "orbit_count": len(labels)}
    if result == z3.sat:
        model = solver.model()
        out["low_multiplicities"] = [{"singular_coordinates": a[0],
                                      "nonsingular_coordinates": a[1],
                                      "value": model.eval((m | n)[a]).as_long()}
                                     for a in labels]
    elif result == z3.unknown:
        out["reason"] = solver.reason_unknown()
    path = ROOT/"results"/f"modular_c16_symmetric_r{r}.json"
    path.write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: val for k, val in out.items() if k != "low_multiplicities"}), flush=True)
    return out


if __name__ == "__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--ranks", type=int, nargs="+", default=[10, 11, 12, 13])
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    for rank in args.ranks:
        search(rank, args.timeout)
