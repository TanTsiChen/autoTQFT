"""Exact rank-32 witnesses, selected Kneser neighbours and catalogue images.

The 15 Koch--Venkov entries are a specified family, not all extremal lattices.
Seeded elementary subgroups on them are samples, not complete classifications.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import html
import json
import random
import re
import sys
import urllib.request

import numpy as np
import sympy as sp

from lattice_exact import (assert_even_unimodular, binary_basis, binary_span, bits,
    cocycle, compose, dplus_basis, e8_basis, f_coeff, f_eval, integral,
    integer_kernel, mask, matrix_json)
from glue_neighbors import character_glue, two_neighbor
from search_expanded import fixed_space, root_frame, screen
from verify_results import action

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/"sources/rank32"
BASE = "https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/"
NAMES = ["RM", "QR", "G", "F", "U", "C1", "C2", "C3", "C4", "C5",
         "G1", "G2", "G3", "G4", "S3"]
SEED = 905110618


def section(text, name):
    start = re.search(r'<a\s+NAME="'+name+r'"[^>]*>', text, re.I)
    assert start is not None, name
    block = re.split(r'<a\s+NAME=', text[start.end():], maxsplit=1, flags=re.I)[0]
    return html.unescape(re.sub(r'<[^>]*>', ' ', block))


def integers(text):
    return [int(x) for x in re.findall(r'(?<![.\w])-?\d+(?![.\w])', text)]


def read_model(path):
    text = path.read_text()
    n, flag, *entries = integers(section(text, "GRAM"))
    assert n == 32 and flag == 0 and len(entries) == 528
    G = sp.zeros(n)
    position = 0
    for i in range(n):
        for j in range(i+1):
            G[i, j] = G[j, i] = entries[position]
            position += 1
    assert_even_unimodular(G)
    entries = integers(section(text, "GROUP_GENERATORS"))
    count, position = entries[0], 1
    generators = []
    for _ in range(count):
        assert entries[position:position+2] == [32, 32]
        position += 2
        S = sp.Matrix(32, 32, entries[position:position+1024]).T
        position += 1024
        assert S.T*G*S == G and abs(S.det()) == 1
        generators.append(S)
    assert position == len(entries)
    factors = re.findall(r'(\d+)(?:\^(\d+))?', section(text, "GROUP_ORDER"))
    order = sp.prod(int(a)**(int(b) if b else 1) for a, b in factors)
    assert order > 0
    return G, generators, int(order)


def multiply(A, B):
    assert 32*int(np.max(np.abs(A)))*int(np.max(np.abs(B))) < 2**62
    return A @ B


def power(A, exponent):
    result = np.eye(32, dtype=np.int64)
    while exponent:
        if exponent & 1:
            result = multiply(result, A)
        exponent >>= 1
        if exponent:
            A = multiply(A, A)
    return result


def sampled_groups(source_generators, source_order, rng):
    I = np.eye(32, dtype=np.int64)
    gens = [np.array(S.tolist(), dtype=np.int64) for S in source_generators]
    odd, exponent = source_order, 0
    while odd % 2 == 0:
        odd //= 2
        exponent += 1
    pool = {(-I).tobytes(): -I}
    current = I.copy()
    for trial in range(384):
        if trial < len(gens):
            word = gens[trial]
        else:
            for _ in range(1+rng.randrange(5)):
                current = multiply(current, rng.choice(gens))
            word = current
        value = power(word, odd)
        for _ in range(exponent+1):
            square = multiply(value, value)
            if np.array_equal(square, I):
                if not np.array_equal(value, I):
                    pool[value.tobytes()] = value
                break
            value = square
        else:
            raise AssertionError("catalogue order does not annihilate sampled word")
    values = list(pool.values())
    records = []
    seen = set()
    for _ in range(12):
        rng.shuffle(values)
        chosen = [-I]
        group = [I, -I]
        group_set = {M.tobytes() for M in group}
        for S in values:
            if S.tobytes() in group_set or any(not np.array_equal(multiply(S, T), multiply(T, S)) for T in chosen):
                continue
            chosen.append(S)
            group += [multiply(S, T) for T in group]
            group_set = {M.tobytes() for M in group}
            assert len(group_set) == 1 << len(chosen)
            if len(chosen) == 10:
                break
        digest = hashlib.sha256(b''.join(sorted(group_set))).hexdigest()
        if digest not in seen:
            seen.add(digest)
            records.append([sp.Matrix(S.tolist()) for S in chosen])
    return len(pool), records


def root_subset_screen(G, generators):
    """The root theorem bounds K even when the image has more generators."""
    assert -sp.eye(32) in generators
    roots = []
    for S in generators:
        if sp.trace(S) == 30:
            U = integer_kernel(S+sp.eye(32))
            if U.cols == 1 and (U.T*G*U)[0] == 2:
                roots.append(U)
    assert all((U.T*G*V)[0] == 0 for i, U in enumerate(roots) for V in roots[:i])
    root_rank = len(binary_basis(mask(U) for U in roots))
    upper = len(generators)+16-len(roots)
    if roots and (root_rank != len(roots) or upper <= 20):
        return {"reason": "contained negation and individual orthogonal-root reflections",
                "root_columns": [matrix_json(U) for U in roots], "root_residue_rank": root_rank,
                "b": len(generators), "upper_rank": upper if root_rank == len(roots) else None}
    return screen(G, generators)


def tensor_example():
    source = json.loads((ROOT/"results/e8_exhaustive.json").read_text())
    witness = source["reflection"]["sharp_nonmaximal_toral_witness"]
    J = sp.Matrix(witness["gram"])
    K = sp.Matrix.hstack(*(bits(v, 8) for v in witness["toral_basis_masks"]))
    assert action(J, K, witness["images"], 5) == 32
    G = sp.diag(*([J]*4))
    generators = []
    lifted = []
    toral = []
    for block in range(4):
        for local in [1, 2]:
            record = witness["images"][local]
            S = sp.eye(32)
            S[8*block:8*block+8, 8*block:8*block+8] = sp.Matrix(record["matrix"])
            generators.append(S)
            lifted.append((S, record["phase_mask"] << (8*block)))
        for v in witness["toral_basis_masks"]:
            full = bits(v << (8*block), 32)
            toral.append(v << (8*block))
            lifted.append((sp.eye(32), mask(G*full)))
    C = cocycle(G)
    for i, g in enumerate(lifted):
        assert compose(C, g, g) == (sp.eye(32), 0)
        for h in lifted[:i]:
            assert compose(C, g, h) == compose(C, h, g)
    glue = character_glue(G, generators)
    assert glue["invariant_factors"] == [2]*4
    assert sorted(c["rank"] for c in glue["components"]) == [1]*4+[7]*4
    assert all(c["determinant"] == 2 for c in glue["components"])
    S, phase = lifted[0]
    U = integer_kernel(S-sp.eye(32))
    fc = f_coeff(C, S)
    shift = sp.Matrix([f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() % 2) for j in range(U.cols)])
    term = 2*(shift.T*(U.T*G*U).inv()*shift)[0]
    assert (1+term) % 8 == 0
    return {"c": 32, "b": 8, "k": 12, "r": 20, "d": 4,
        "gram": matrix_json(G), "image_generators": [matrix_json(S) for S in generators],
        "lift_generators": [{"matrix": matrix_json(S), "phase_mask": p} for S, p in lifted],
        "toral_basis_masks": toral, "character_glue": glue,
        "factor_elements_directly_verified": 32, "tensor_elements_certified_by_factorization": 2**20,
        "type_zero_proof": "block diagonal cocycle, primitive fixed lattices and anomaly additivity on four factors",
        "weight_one_shift": {"fixed_basis": matrix_json(U), "shift_bits": list(map(int, shift)),
                             "negative_rank": 1, "shift_term": str(term), "total_congruence": str(1+term)},
        "is_KILL": False}


def neighbours(rng):
    E = e8_basis()
    D = dplus_basis(16)
    seeds = [("E8^4", sp.diag(*([E.T*E]*4)), 8),
             ("D16plus^2", sp.diag(D.T*D, D.T*D), 16)]
    records = []
    for name, G, block_size in seeds:
        generators = [-sp.eye(32)]
        for block in range(32//block_size-1):
            S = sp.eye(32)
            S[block_size*block:block_size*(block+1), block_size*block:block_size*(block+1)] = -sp.eye(block_size)
            generators.append(S)
        local_gram = G[:block_size, :block_size]
        local_roots = root_frame(local_gram, cap=1 if block_size == 8 else 4)
        for block in range(32//block_size):
            for root in local_roots:
                v = sp.zeros(32, 1)
                v[block_size*block:block_size*(block+1), 0] = root
                generators.append(sp.eye(32)-v*v.T*G)
        F = fixed_space(generators, 32)
        masks = set()
        while len(masks) < 8:
            word = 0
            for f in F:
                if rng.getrandbits(1):
                    word ^= f
            if not word or word in masks:
                continue
            v = bits(word, 32)
            if (v.T*G*v)[0] % 4:
                continue
            masks.add(word)
            T, H, common, lift = two_neighbor(G, v)
            transformed = [T.inv()*S*T for S in generators]
            assert all(integral(S) and S.T*H*S == H for S in transformed)
            result = root_subset_screen(H, transformed)
            records.append({"seed": name, "seed_gram": matrix_json(G), "toral_mask": word,
                "neighbour_basis": matrix_json(T), "common_index_two_basis": matrix_json(common),
                "adjusted_lift": matrix_json(lift), "gram": matrix_json(H),
                "image_generators": [matrix_json(S) for S in transformed], **result})
    return records


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    SOURCE.mkdir(exist_ok=True)
    if args.fetch:
        def fetch(name):
            path = SOURCE/("KV32"+name+".html")
            if not path.exists():
                path.write_bytes(urllib.request.urlopen(BASE+path.name, timeout=30).read())
        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(fetch, NAMES))
    rng = random.Random(SEED)
    tensor = tensor_example()
    neighbour_records = neighbours(rng)
    catalogue = []
    for name in NAMES:
        path = SOURCE/("KV32"+name+".html")
        G, generators, order = read_model(path)
        pool_size, groups = sampled_groups(generators, order, rng)
        trials = []
        for group in groups:
            for S in group:
                assert S.T*G*S == G and S*S == sp.eye(32)
            result = screen(G, group)
            trials.append({"image_generators": [matrix_json(S) for S in group], **result})
        catalogue.append({"name": "KV32"+name, "source_url": BASE+path.name,
            "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "gram": matrix_json(G), "source_generators_checked": len(generators),
            "source_group_order": order, "source_group_order_independently_proved": False,
            "minimum_norm_four": "catalogue attribution; minimum not re-enumerated",
            "involutions_in_seeded_pool": pool_size, "sampled_images": trials})
        print(name, "sample images", len(trials), "ranks", dict(Counter(t["b"] for t in trials)),
              "bounds", dict(Counter(str(t["upper_rank"]) for t in trials)), flush=True)
    survivors = [{"lattice": rec["name"], "trial": i, "upper_rank": trial["upper_rank"]}
                 for rec in catalogue for i, trial in enumerate(rec["sampled_images"])
                 if trial["upper_rank"] is not None and trial["upper_rank"] > 20]
    result = {"status": "exact specified-model checks; not a rank-32 classification",
        "python": sys.executable, "random_seed": SEED, "nontriply_even_equality_action": tensor,
        "neighbour_records": neighbour_records, "neighbour_trials": len(neighbour_records),
        "catalogue_records": catalogue, "catalogue_lattices": len(catalogue),
        "catalogue_sampled_images": sum(len(r["sampled_images"]) for r in catalogue),
        "catalogue_samples_not_excluded": survivors, "universal_L": "OPEN; no KILL; c=32 not excluded"}
    (ROOT/"results/round6_lattices.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in {
        "nontriply_even_equality_action", "neighbour_records", "catalogue_records"}}, indent=2))


if __name__ == "__main__":
    main()
