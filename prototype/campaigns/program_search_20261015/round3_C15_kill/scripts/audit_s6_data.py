"""Audit saved S6 finite data against every BRing/CondData field.

This audit reads the certificate; it does not repeat the search.
Run with python in <local-python-env>.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def ring(data):
    r = data["rank"]
    n = np.zeros((r,) * 3, dtype=np.int64)
    seen = set()
    for i, j, k, v in data["fusion"]:
        assert (i, j, k) not in seen and v > 0
        seen.add((i, j, k))
        n[i, j, k] = v
    dual = np.array(data["dual"], dtype=np.int64)
    dims = np.array(data["dimensions"], dtype=np.int64)
    assert np.array_equal(n[0], np.eye(r, dtype=np.int64))
    assert np.array_equal(n[:, 0], np.eye(r, dtype=np.int64))
    assert np.array_equal(dual[dual], np.arange(r))
    assert np.array_equal(n, n.transpose(2, 1, 0)[:, dual, :])
    assert np.array_equal(n, n.transpose(0, 2, 1)[dual, :, :])
    for i in range(r):
        left = np.einsum("jm,mkl->jkl", n[i], n, optimize=True)
        right = np.einsum("jkm,ml->jkl", n, n[i], optimize=True)
        assert np.array_equal(left, right)
    assert np.array_equal(n @ dims, dims[:, None] * dims[None, :])
    assert int(n.max()) == data["max_multiplicity"]
    checks = {name: True for name in ["unit_left", "unit_right", "assoc", "dual_invol",
                                     "frob_right", "frob_left", "nonnegative", "dimension_identity"]}
    return n, dual, dims, checks


def main():
    bulk = json.loads((OUT / "S6_bulk.json").read_text())
    wall = json.loads((OUT / "S6_point_stabilizer.json").read_text())
    n, dc, xc, cc = ring(bulk["bulk"])
    q, dw, xw, cw = ring(wall["wall"])
    f = np.array(wall["F"], dtype=np.int64)
    a = np.array(wall["a"], dtype=np.int64)
    assert n.shape == (92, 92, 92) and q.shape == (74, 74, 74) and f.shape == (92, 74)
    assert np.all(f >= 0) and np.all(a >= 0)
    assert a[0] == 1 and np.array_equal(a[dc], a)
    assert np.array_equal(f[0], np.eye(74, dtype=np.int64)[0])
    assert np.array_equal(f[:, 0], a)
    assert np.all(f.sum(axis=0) > 0)
    assert np.array_equal(f @ f.T, np.einsum("k,jki->ij", a, n))
    assert np.array_equal(np.einsum("ia,jb,abr->ijr", f, f, q, optimize=True),
                          np.einsum("ijk,kr->ijr", n, f, optimize=True))
    assert np.array_equal(np.einsum("iv,vmr,kr->imk", f, q, f, optimize=True),
                          np.einsum("jm,ijk->imk", f, n, optimize=True))
    assert np.array_equal(f @ xw, xc)
    assert int(a.sum()) == 2 and int(a @ xc) == 6
    assert int(n.max()) == 13 and int(q.max()) == 40 and q[73, 73, 72] == 40
    assert n[54, 54, 54] == 13
    assert list(np.flatnonzero(a)) == [0, 3]
    assert [int(n[86, 86, i]) for i in range(54, 59)] == [8] * 5
    assert f[86, 73] == 1 and int(f[86].sum()) == 1
    assert [int(f[i, 72]) for i in range(54, 59)] == [1] * 5
    independent = json.loads((OUT / "S6_independent_certificate.json").read_text())
    integer = json.loads((OUT / "S6_integer_kill.json").read_text())
    assert independent["bulk"]["max_upper_bound"] == integer["M_bulk"] == int(n.max())
    assert independent["wall"]["max_upper_bound"] == integer["wall_coefficient"] == int(q.max())
    identities = {name: True for name in ["a_unit", "a_dual", "F_unit", "F_mult", "F_hom",
                                          "F_module", "F_dominant", "unit_column"]}
    paths = [OUT / x for x in ["S6_bulk.json", "S6_point_stabilizer.json",
             "S6_independent_certificate.json", "S6_integer_kill.json"]]
    result = {"BRing_bulk": cc, "BRing_wall": cw, "CondData": identities,
              "bulk_rank": 92, "wall_rank": 74, "algebra_length": 2, "algebra_dimension": 6,
              "M_bulk": 13, "M_wall": 40, "wall_witness": [73, 73, 72, 40],
              "bulk_witness": [54, 54, 54, 13], "strict_violation": True,
              "bulk_global_dimension": int(xc @ xc), "wall_global_dimension": int(xw @ xw),
              "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
              "formal_Lean_verification": False}
    (OUT / "S6_lean_data_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print("All BRing and CondData fields passed; exact maxima 13 and 40; length 2.")


if __name__ == "__main__":
    main()
