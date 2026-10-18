"""One fully checked maximal-toral action on each of the 24 Niemeier lattices.

Catalogue labels are attributed to Nebe--Sloane. Gram integrality, evenness,
positive definiteness and determinant one are independently checked. This is
not an enumeration of elementary subgroups of any Niemeier automorphism group.
Use --fetch once to archive the public catalogue pages; later runs are offline.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import sys
import urllib.request
import sympy as sp
from lattice_exact import (assert_even_unimodular, binary_basis, bits, mask,
    matrix_json)
from check_certificates import type_congruences, projected_norms, projectors_and_bridge

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/"
SOURCES = ROOT / "sources/niemeier"
NAMES = ["D24", "D16_E8", "3E8", "A24", "2D12", "A17_E7", "D10_2E7",
         "A15_D9", "3D8", "2A12", "A11_D7_E6", "4E6", "2A9_D6", "4D6",
         "3A8", "2A7_2D5", "4A6", "4A5_D4", "6D4", "6A4", "8A3", "12A2", "24A1"]
FILES = ["NIEM_" + x + ".html" for x in NAMES] + ["Leech.html"]


def fetch(name):
    path = SOURCES / name
    if not path.exists():
        data = urllib.request.urlopen(BASE + name, timeout=30).read()
        path.write_bytes(data)
    return name


def read_gram(path):
    text = path.read_text()
    start = re.search(r'<a\s+NAME="GRAM"[^>]*>', text, flags=re.I)
    assert start is not None, path
    block = re.split(r'<a\s+NAME=', text[start.end():], maxsplit=1, flags=re.I)[0]
    clean = html.unescape(re.sub(r"<[^>]*>", " ", block))
    nums = [int(x) for x in re.findall(r"(?<![.\w])-?\d+(?![.\w])", clean)]
    n, flag, *entries = nums
    assert n == 24
    if flag == 0:
        assert len(entries) == n * (n + 1) // 2, (path, len(entries))
        G = sp.zeros(n)
        t = 0
        for i in range(n):
            for j in range(i + 1):
                G[i, j] = G[j, i] = entries[t]
                t += 1
    else:
        assert flag == n and len(entries) == n * n, (path, flag, len(entries))
        G = sp.Matrix(n, n, entries)
    assert_even_unimodular(G)
    return G


def maximal_singular(G):
    n = G.rows
    rows = [mask(G.row(i)) for i in range(n)]
    pair = lambda x, y: sum(((x >> i) & 1) * ((rows[i] & y).bit_count() & 1)
                             for i in range(n)) & 1
    q = lambda x: int((bits(x, n).T * G * bits(x, n))[0] / 2) & 1
    vecs, chosen, anisotropic = [1 << i for i in range(n)], [], []
    while vecs:
        x = vecs[0]
        j = next(i for i in range(1, len(vecs)) if pair(x, vecs[i]))
        y = vecs[j]
        if q(x) == 0:
            chosen.append(x)
        elif q(y) == 0:
            chosen.append(y)
        else:
            anisotropic.append((x, y))
        vecs = [z ^ (x if pair(z, y) else 0) ^ (y if pair(z, x) else 0)
                for i, z in enumerate(vecs) if i not in [0, j]]
    assert len(anisotropic) % 2 == 0
    for i in range(0, len(anisotropic), 2):
        (x, y), (z, w) = anisotropic[i:i + 2]
        chosen.extend([x ^ z, y ^ w])
    chosen = binary_basis(chosen)
    assert len(chosen) == n // 2
    assert all(q(x) == 0 for x in chosen)
    assert all(pair(x, y) == 0 for x in chosen for y in chosen)
    return chosen


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    SOURCES.mkdir(parents=True, exist_ok=True)
    if args.fetch:
        with ThreadPoolExecutor(max_workers=6) as pool:
            for name in pool.map(fetch, FILES):
                print("Archived", name, flush=True)
    records = []
    for name in FILES:
        path = SOURCES / name
        assert path.exists(), "Run with --fetch to archive " + name
        G = read_gram(path)
        basis = maximal_singular(G)
        K = sp.Matrix.hstack(*(bits(x, 24) for x in basis))
        types = [type_congruences(G, S, 0, U, K)
                 for S, U in [(sp.eye(24), sp.eye(24)), (-sp.eye(24), sp.zeros(24, 0))]]
        record = {"catalogue_file": name, "source_url": BASE + name,
                  "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "gram": matrix_json(G), "k": 12, "b": 1, "r": 13,
                  "toral_basis_masks": list(basis), "type_checks": types,
                  "group_elements_covered": sum(t["checks"] * t["fiber_size"] for t in types),
                  "norm_enumeration": projected_norms(G, [sp.eye(24), -sp.eye(24)], K),
                  "bridge": projectors_and_bridge(G, [-sp.eye(24)], K, [1] * 24)}
        assert record["group_elements_covered"] == 8192
        records.append(record)
        print(name, "exact rank-13 action and refined bridge passed", flush=True)
    result = {"python": sys.executable,
              "scope": "one toral-plus-negation group on each of 24 catalogue Niemeier lattices; every element checked",
              "catalogue_classification_not_reproved": True,
              "lattices_checked": len(records), "group_elements_covered": sum(r["group_elements_covered"] for r in records),
              "records": records}
    (ROOT / "results/niemeier.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
