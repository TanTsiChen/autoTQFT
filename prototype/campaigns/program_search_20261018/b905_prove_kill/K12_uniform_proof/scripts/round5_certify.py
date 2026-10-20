#!/usr/bin/env python
"""Certificates for round five's scoped, uniform alternating-branch result."""
import hashlib
import itertools
import json
import os
from collections import Counter
from pathlib import Path

import sympy as sp

from round4_explore import span
from round4_weighted_search import d_plus

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round5"
LEAN = ROOT.parent.parent / "b905-lean/rf15"


def phase_polynomial(x, ell):
    # Truth table on F_2^4. Any four linear forms factor through this cube.
    return sum((((x & b).bit_count() % 2) == 0 and (ell & b).bit_count() % 2)
               << b for b in range(16))


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "d4_screen.json").read_text())
    graphs = json.loads((OUT / "graph_classification.json").read_text())
    by_rep = {g["representative"]: g for g in graphs["orbits"]}
    stages = Counter()
    records = []
    for model in data["models"]:
        rep = model["graph_representative"]
        graph = by_rep[rep]["adjacency"]
        H = span([sum(graph[i][j] << (2*j) for j in range(8)) | (1 << (2*i+1))
                  for i in range(8)])
        Hset = set(H)
        for trial in model["trials"]:
            masks = [sum(3 << (2*i) for i in range(8) if x >> i & 1)
                     for x in trial["image_basis"]]
            HB = [h for h in H if all((h & x) in Hset for x in masks)]
            tau = len(HB).bit_length()-1
            assert len(HB) == 1 << tau
            assert trial["toral_screen"]["F_dimension"] == 24 + tau
            if tau <= 1:
                stage = "mixed_phase_compression"
            elif rep == 0:
                stage = "D32_plus"
            else:
                assert rep == 7 and trial["checks"] == [255, 15] and tau == 2
                stage = "two_D16_plus_partial_signs"
            stages[stage] += 1
            records.append({"graph_representative": rep, "b": trial["b"],
                            "checks": trial["checks"], "fixed_glue": HB,
                            "tau": tau, "exclusion": stage, "r_upper_bound": 20})
    # Exact integral identifications for the two exceptional diagram types.
    H4 = sp.Matrix([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]])/2
    splits = []
    for rep, centers, parts in [(0, {7}, [32]), (7, {0,7}, [16,16])]:
        model = next(m for m in data["models"] if m["graph_representative"] == rep)
        E = sp.Matrix(model["euclidean_basis"])
        T = sp.diag(*[sp.eye(4) if i in centers else H4 for i in range(8)])
        target = sp.diag(*[d_plus(n) for n in parts])
        A = E*T*target.inv()
        assert T*T.T == sp.eye(32)
        assert all(x.q == 1 for x in A) and abs(A.det()) == 1
        splits.append({"graph_representative": rep, "factor_ranks": parts,
                       "orthogonal_triality": [[str(x) for x in row] for row in T.tolist()],
                       "integral_basis_change": [[int(x) for x in row] for row in A.tolist()]})
    # Unique label of a nonzero (1+x)*ell polynomial, including x=0.
    owners = {}
    for x in range(16):
        for ell in range(16):
            f = phase_polynomial(x, ell)
            if f:
                owners.setdefault(f, set()).add(x)
    assert all(len(v) == 1 for v in owners.values())
    declarations = [
        ("B905L_R13_E8L.lean", "B905.LatticeL.R13.LHoldsAt_eight", "Statement L at c=8; no extra block hypothesis"),
        ("B905L_R12_E8Unique.lean", "B905.LatticeL.R12.gramData8_equiv_E8_unimodular", "positive even unimodular rank-eight Gram matrices"),
        ("B905L_R10_Blocks.lean", "B905.LatticeL.R10.isometry_permutes_blocks", "isometries of an orthogonal sum of rank-eight unimodular blocks"),
        ("B905L_R14_Product.lean", "B905.LatticeL.R14.rank_le_of_locallyTypeZero", "block-preserving actions; every block projection has type zero"),
        ("B905L_R14_Additive.lean", "B905.LatticeL.R14.typeZero_iff_blocks", "additivity of the exact type quantity for block-preserving elements"),
        ("B905L_R11_Quarter.lean", "B905.LatticeL.R11.typeZero_quantity_mod_four", "every order-two lift; the shifted type quantity, not the negative rank, is divisible by four"),
    ]
    lean_records = []
    for file, declaration, hypothesis in declarations:
        p = LEAN / file
        source = p.read_text()
        assert "theorem " + declaration.rsplit('.',1)[-1] in source
        lean_records.append({"source_path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                             "declaration": declaration, "scope": hypothesis})
    lean = {"facts_machine_checked_as_supplied_by_user": True,
            "source_declarations_inspected_here": True, "Lean_build_rerun_here": False,
            "declarations": lean_records,
            "block_anomaly_cancellation": {"root_norm": 2, "local_shift_norm": "1/2",
                                            "local_type_quantity": 4, "two_block_type_quantity": 8}}
    (OUT / "lean_inputs.json").write_text(json.dumps(lean, indent=2) + "\n")
    # Root reflections act transitively on the 135 nonzero singular residues.
    # With uniqueness of E8 this identifies the rank-8, length-2 alternating
    # lattice as D8, by its index-two embedding in E8.
    E8 = d_plus(8)
    E8i, G8 = E8.inv(), E8*E8.T
    euclidean_roots = []
    for i, j in itertools.combinations(range(8), 2):
        for a, b in itertools.product((-1, 1), repeat=2):
            euclidean_roots.append(sp.Matrix(1, 8, [a if l == i else b if l == j else 0 for l in range(8)]))
    for signs in itertools.product((-1, 1), repeat=8):
        if sum(s == -1 for s in signs) % 2 == 0:
            euclidean_roots.append(sp.Matrix(1, 8, [sp.Rational(s, 2) for s in signs]))
    roots = [r*E8i for r in euclidean_roots]
    assert len(roots) == 240 and all(x.q == 1 for r in roots for x in r)
    masks = [sum((int(x) % 2) << i for i, x in enumerate(r)) for r in roots]
    pairs = [sum((int(x) % 2) << i for i, x in enumerate(r*G8)) for r in roots]
    seed_v = sp.Matrix([[2] + [0]*7])*E8i
    seed = sum((int(x) % 2) << i for i, x in enumerate(seed_v))
    reached = {seed: None}
    queue = [seed]
    for v in queue:
        for i, (mask, pair) in enumerate(zip(masks, pairs)):
            w = v ^ (mask if (v & pair).bit_count() % 2 else 0)
            if w not in reached:
                reached[w] = [v, i]
                queue.append(w)
    assert len(reached) == 135
    e8_certificate = {"basis": [[str(x) for x in row] for row in E8.tolist()],
                      "roots": [[int(x) for x in r] for r in roots], "seed": seed,
                      "reflection_tree": reached, "singular_residues": queue,
                      "classification_uses_E8_uniqueness": True}
    (OUT / "e8_singular_orbit.json").write_text(json.dumps(e8_certificate, indent=2) + "\n")
    result = {"scope": "all D4^8 overlattices and distinct triply-even block sign images of rank >=6",
              "diagram_classes": 21, "image_instances": len(records), "stages": dict(stages),
              "models": records, "exceptional_splittings": splits,
              "phase_gap_four_variable_check": {"nonzero_functions": len(owners), "unique_character_label": True},
              "all_selected_instances_excluded": True,
              "all_fifteen_unrestricted_weighted_tuples_excluded": False, "c32_closed": False, "KILL": False}
    (OUT / "alternating_exclusion.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("models", "exceptional_splittings")}))


if __name__ == "__main__":
    main()
