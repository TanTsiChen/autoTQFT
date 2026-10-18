"""Complete six-generator signed-module head audit over T/4T.

Numba accelerates integer bitset operations only. The independent verifier
uses a different dual-functional characterization of deletion.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from numba import njit
from lattice_exact import all_subspaces, binary_basis, binary_span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round13"


@njit
def rank_words(words):
    pivots = np.zeros(6, dtype=np.int64)
    rank = 0
    for v in range(1, 64):
        if not (words >> np.uint64(v)) & np.uint64(1):
            continue
        x = v
        for j in range(5, -1, -1):
            if (x >> j) & 1:
                if pivots[j]:
                    x ^= pivots[j]
                else:
                    pivots[j] = x
                    rank += 1
                    break
        if rank == 6:
            return 6, 0
    for w in range(1, 64):
        good = True
        for j in range(6):
            v = w & pivots[j]
            parity = 0
            while v:
                parity ^= v & 1
                v >>= 1
            if parity:
                good = False
                break
        if good:
            return rank, w
    return rank, 0


@njit
def audit(labels, characters, nchars, relations):
    allowed = np.zeros((len(relations), 64), dtype=np.uint64)
    for r in range(len(relations)):
        for m in range(64):
            for v in range(64):
                if (relations[r] >> np.uint64(v & m)) & np.uint64(1):
                    allowed[r, m] |= np.uint64(1) << np.uint64(v)
    codes = np.zeros((len(labels), len(relations)), dtype=np.int64)
    for p in range(len(labels)):
        masks = np.zeros((nchars[p], 6), dtype=np.int64)
        for c in range(nchars[p]):
            for bit in range(6):
                for j in range(6):
                    if ((labels[p, j] ^ characters[p, c]) >> bit) & 1:
                        masks[c, bit] |= 1 << j
        for r in range(len(relations)):
            heads = np.zeros(nchars[p], dtype=np.uint64)
            for c in range(nchars[p]):
                head = np.uint64(0xffffffffffffffff)
                for bit in range(6):
                    head &= allowed[r, masks[c, bit]]
                heads[c] = head
            for target in range(6):
                others = np.uint64(0)
                for c in range(nchars[p]):
                    if characters[p, c] != labels[p, target]:
                        others |= heads[c]
                rank, witness = rank_words(others)
                if rank < 6:
                    codes[p, r] = 64*target+witness
                    break
    return codes


def reduce_word(v, rows):
    for row in rows:
        if v >> (row.bit_length()-1) & 1:
            v ^= row
    return v


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    patterns = list(all_subspaces(5))
    rels = [r for r in all_subspaces(6) if len(r) < 6]
    labs = [[0]+[reduce_word(1 << j, p) for j in range(5)] for p in patterns]
    chars = [binary_span(binary_basis(v))+[32] for v in labs]
    pad = np.zeros((len(patterns), 33), dtype=np.int64)
    for j, row in enumerate(chars):
        pad[j, :len(row)] = row
    words = [sum(1 << v for v in binary_span(r)) for r in rels]
    codes = audit(np.array(labs), pad, np.array(list(map(len, chars))), np.array(words, dtype=np.uint64))
    survivors, histogram = [], Counter()
    for p in range(len(patterns)):
        for r in range(len(rels)):
            e = 6-len(rels[r])
            histogram[e, int(codes[p, r] == 0)] += 1
            if codes[p, r]:
                continue
            R = set(binary_span(rels[r]))
            heads = {chi: binary_basis(v for v in range(64)
                if all(sum((v >> j & 1) << j for j in range(6)
                           if (labs[p][j] ^ chi) >> bit & 1) in R for bit in range(6)))
                     for chi in chars[p]}
            active = [chi for chi, basis in heads.items() if any(v not in R for v in basis)]
            survivors.append({"pattern": p, "relations": r, "double_rank": e,
                "common_order_two_head_basis": list(heads[32]),
                "active_characters": active, "heads": {str(k): list(v) for k, v in heads.items()}})
    shapes = Counter((r["double_rank"], len(r["common_order_two_head_basis"]), len(r["active_characters"])) for r in survivors)
    data = {"scope": "all six-generated signed modules satisfying coordinate deletion, necessary head audit on T/4T",
        "patterns": [list(p) for p in patterns], "double_relations": [list(r) for r in rels],
        "labels": labs, "failure_encoding": "0 is survivor; 64*generator_index+nonzero_annihilating_functional is a deletion contradiction",
        "failure_codes": codes.tolist(), "survivors": survivors,
        "cases": len(patterns)*len(rels), "survivor_count": len(survivors),
        "histogram": [[*k, v] for k, v in sorted(histogram.items())],
        "surviving_shapes": [[*k, v] for k, v in sorted(shapes.items())],
        "max_double_rank": max(r["double_rank"] for r in survivors),
        "all_non_elementary_d6_excluded": False, "KILL": False}
    (OUT / "non_elementary_d6_heads.json").write_text(json.dumps(data, separators=(",", ":"))+"\n")
    print(json.dumps({k: data[k] for k in ("cases", "survivor_count", "max_double_rank", "surviving_shapes")}), flush=True)


if __name__ == "__main__":
    main()
