"""Reconstruct the sharp BW32 witness and a sharp E8 factor."""
from pathlib import Path
import json
import numpy as np
import sympy as sp
from algebra import bits, span, rank
from lattices import bw, construction_a

ROOT = Path(__file__).resolve().parents[1]


def rm_one(m):
    return [(1 << (1 << m)) - 1] + [sum(((j >> i) & 1) << j for j in range(1 << m))
                                   for i in range(m)]


def e8_toral(L):
    G = np.array(L.G.tolist(), dtype=np.int64)
    vectors = np.array([bits(i, 8) for i in range(256)], dtype=np.int64)
    singular = [i for i in range(1, 256) if int(vectors[i] @ G @ vectors[i]) % 4 == 0]
    def rec(basis, cand):
        if len(basis) == 4:
            return basis
        for i, x in enumerate(cand):
            if rank(basis + [x]) < len(basis) + 1:
                continue
            new = [y for y in cand[i+1:] if int(vectors[x] @ G @ vectors[y]) % 2 == 0]
            got = rec(basis + [x], new)
            if got:
                return got
        return None
    return rec([], singular)


def certify(L, toral, sign_basis):
    V = sp.Matrix([bits(x, L.n) for x in toral])
    assert rank(toral) == len(toral)
    assert rank(sign_basis) == len(sign_basis)
    projected = []
    for mask in span(sign_basis):
        S = L.sign(mask)
        assert not any(L.cocycle_rows(S)), "Canonical lift has a correction"
        assert all(x % 2 == 0 for x in V * (S - sp.eye(L.n)))
        P = V * (sp.eye(L.n) + S) / 2
        assert all(x.q == 1 for x in P)
        H = P * L.G * P.T
        assert all(int(x) % 2 == 0 for x in H)
        assert all(int(H[i, i]) % 4 == 0 for i in range(H.rows))
        assert mask.bit_count() % 8 == 0
        projected.append({"mask": mask, "minus_rank": mask.bit_count(),
                          "projected_gram": [[int(x) for x in row] for row in H.tolist()]})
    return {**L.serialize(), "toral_basis": toral, "image_sign_basis": sign_basis,
            "toral_rank": len(toral), "image_rank": len(sign_basis),
            "rank": len(toral) + len(sign_basis), "projection_certificates": projected,
            "method1": "Exact cocycle and polarized projected-Gram identities"}


def write_best():
    record = {"c32": {"r": 20, "gap": 0, "source": "bw32_witness.json",
                       "alternative": "D4D8_c32_d8_witness.json"},
              "c40": {"r": 25, "gap": 0, "source": "D4D8_c40_d10_witness.json",
                       "product_factors": ["bw32_witness.json", "e8_witness.json"],
                       "element_count": 2**25},
              "c128": {"r": 80, "gap": 0, "source": "bw32_witness.json", "tensor_copies": 4,
                        "nonproduct_BW_rank": 68, "nonproduct_BW_gap": 12},
              "c512": {"r": 320, "gap": 0, "source": "bw32_witness.json", "tensor_copies": 16,
                        "nonproduct_BW_rank": 260, "nonproduct_BW_gap": 60},
              "product_reason": "Tensor-product spectra add; actions are faithful on separate factors",
              "scope": "Best constructed here, not asserted global maxima"}
    (ROOT / "results" / "best.json").write_text(json.dumps(record, indent=2) + "\n")


def main():
    dest = ROOT / "results"
    dest.mkdir(exist_ok=True)
    L = bw()
    inds = [0, 4, 5, 6, 8, 9, 10, 12, 16, 17, 18, 20, 24, 28, 29, 30]
    sig = [sum(int(f(j)) << j for j in range(32)) for f in
           [lambda j: 1, lambda j: j & 1, lambda j: (j >> 1) & 1,
            lambda j: (j & 1) & ((j >> 1) & 1)]]
    w = certify(L, [1 << i for i in inds], sig)
    (dest / "bw32_witness.json").write_text(json.dumps(w, indent=2) + "\n")
    E = construction_a("E8_Hamming", rm_one(3), 8)
    v = e8_toral(E)
    w8 = certify(E, v, [255])
    (dest / "e8_witness.json").write_text(json.dumps(w8, indent=2) + "\n")
    write_best()
    print("Certified BW32 rank 20, E8 rank 5, and BW32 x E8 rank 25.", flush=True)


if __name__ == "__main__":
    main()
