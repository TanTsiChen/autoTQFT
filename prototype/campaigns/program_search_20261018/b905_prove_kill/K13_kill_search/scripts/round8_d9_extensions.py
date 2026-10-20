"""Prepare and summarize a complete *restricted* D9 extension screen.

The screen retains K19<K20 and the witness's five-dimensional sign image.
It does not cover arbitrary elementary subgroups of the full D9 group.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import os

import sympy as sp

from algebra import bits, echelon, nullspace, pack, rank, span
from round6_bw40_d9 import double_hadamard

ROOT = Path(__file__).resolve().parents[1]


def prepare():
    w = json.loads((ROOT/"results/round8_d9_witness.json").read_text())
    b = sp.Matrix(w["lattice"]["B"])
    frame = sp.diag(*[sp.Matrix([[4, 4], [4, -4]]) for _ in range(20)])
    permutation = sp.zeros(32)
    for x in range(32):
        y = x ^ ((((x >> 0) ^ (x >> 4)) & 1)*17)
        permutation[x, y] = 1
    transform = permutation*double_hadamard(2, 3)
    frame = sp.diag(frame[:32, :32]*transform, frame[32:, 32:])
    frame_in_lattice = frame*b.inv()
    assert all(x.q == 1 for x in frame_in_lattice)
    assert frame*frame.T/8 == 4*sp.eye(40)
    coordinates = b*frame.inv()
    residue = echelon(pack(row) for row in (4*coordinates).tolist())
    signs = nullspace([x & y for x in residue for y in residue], 40)
    assert len(signs) == 24
    toral = sp.Matrix([bits(x, 40) for x in w["toral_basis"]])*coordinates
    twice_toral = 2*toral
    assert all(x.q == 1 for x in twice_toral)
    image = []
    for rec in w["image_generators"]:
        a = frame*sp.diag(*[1-2*((rec["sign_mask"] >> j) & 1) for j in range(40)])*frame.inv()
        assert a == sp.diag(*a.diagonal())
        image.append(sum(int(a[j, j] == -1) << j for j in range(40)))
    assert rank(image) == 5 and rank(signs+image) == 24

    def maps(mask):
        selected = sp.diag(*[(mask >> j) & 1 for j in range(40)])
        delta = twice_toral*selected*frame_in_lattice
        polar = twice_toral*selected*twice_toral.T
        return [pack(row) for row in delta.tolist()], [pack(row) for row in polar.tolist()]

    for mask in image:
        delta, polar = maps(mask)
        assert not any(delta+polar)
    complement = []
    for mask in signs:
        if rank(image+complement+[mask]) > len(image)+len(complement):
            complement.append(mask)
    assert len(complement) == 19
    records = []
    text = ["19"]
    for mask in complement:
        delta, polar = maps(mask)
        records.append({"sign_mask": mask, "delta_rows": delta, "polar_rows": polar})
        text.append(" ".join(map(str, [mask]+delta+polar)))
    packed_maps = [sum(v << (40*i) for i, v in enumerate(rec["delta_rows"])) |
                   sum(v << (800+20*i) for i, v in enumerate(rec["polar_rows"]))
                   for rec in records]
    out = {"scope": "All frame-sign extensions retaining a hyperplane of the displayed toral K20 and its existing rank-five image",
           "frame": [[str(x) for x in row] for row in frame.tolist()],
           "sign_kernel_basis": signs, "witness_image_basis": image,
           "toral_frame_coordinates_doubled": [[int(x) for x in row] for row in twice_toral.tolist()],
           "frame_in_lattice": [[int(x) for x in row] for row in frame_in_lattice.tolist()],
           "quotient_dimension": 19, "joint_map_rank": rank(packed_maps),
           "quotient_generators": records,
           "source_sha256": {"results/round8_d9_witness.json": hashlib.sha256((ROOT/"results/round8_d9_witness.json").read_bytes()).hexdigest()}}
    (ROOT/"results/round8_d9_extension_input.json").write_text(json.dumps(out, indent=2)+"\n")
    (ROOT/"results/round8_d9_extension_input.txt").write_text("\n".join(text)+"\n")
    print("Prepared 2^19 sign cosets; joint map rank", out["joint_map_rank"])


def summarize():
    records = [json.loads(line) for line in (ROOT/"results/round8_d9_extension_survivors.jsonl").read_text().splitlines()]
    stats = json.loads((ROOT/"results/round8_d9_extension_counts.json").read_text())
    groups = defaultdict(list)
    universal = []
    for row in records:
        for hyperplane in row["hyperplanes"]:
            if hyperplane == 0:
                universal.append(row["quotient_word"])
            else:
                groups[hyperplane].append(row["quotient_word"])
    hist = Counter(rank(words+universal) for words in groups.values())
    hist[rank(universal)] += (2**20-1)-len(groups)
    maximum = max(hist)
    out = {"status": "PASS_NECESSARY_CONDITION_SCREEN_ONLY", "branch": "D9",
           "scope": "Retain one hyperplane K19 of the saved K20 and its rank-five image; add only frame signs",
           "counts": stats, "hyperplanes_total": 2**20-1,
           "compatible_quotient_span_rank_histogram": dict(sorted(hist.items())),
           "maximum_compatible_quotient_span_rank": maximum,
           "phase_equations_checked": False, "full_anomaly_checked": False,
           "full_branch_closed": False,
           "candidate_hyperplanes": [{"hyperplane": u, "quotient_words": words,
                                      "span_rank": rank(words+universal)}
                                     for u, words in sorted(groups.items())]}
    if maximum <= 1:
        out["status"] = "PASS_RESTRICTED_RANK_26_EXTENSION_EXCLUSION"
        out["reason"] = "Every K19 admits at most one additional independent sign image, so total rank is at most 19+5+1=25, before imposing any phases"
    (ROOT/"results/round8_d9_extensions.json").write_text(json.dumps(out, indent=2)+"\n")
    print(stats)
    print("Compatible quotient span ranks over all K19:", dict(sorted(hist.items())))
    print(out["status"])


if __name__ == "__main__":
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    parser = argparse.ArgumentParser()
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    summarize() if args.summarize else prepare()
