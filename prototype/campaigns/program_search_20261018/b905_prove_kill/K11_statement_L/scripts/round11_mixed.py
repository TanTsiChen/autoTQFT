"""Attempt the new mixed d=6 count optimum and exclude all its phases."""
from functools import reduce
from pathlib import Path
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (all_subspaces, binary_basis, binary_kernel, binary_span,
    bits, cocycle, compose, f_coeff, f_eval, integral, integer_kernel, mask,
    matrix_json, rm13_basis, solve_binary)
from round9_phase import phase_equations, xor_contradiction
from round10_realize import local_equations, quadratic_hyperplane

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round11"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    old = json.loads((ROOT / "results/round9/templates.json").read_text())
    T = sp.Matrix([[sp.Rational(x) for x in row] for row in old["basis_in_roots"]])
    G, C = 2*T.T*T, cocycle(2*T.T*T)
    D = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(4), sp.ones(4, 1)))/2
    J = T.inv()*sp.diag(sp.eye(4), D)
    assert integral(J) and abs(J.det()) == 8
    block = old["templates"]["2"]["blocks"][0]
    local = block["local_code"]
    reps = block["disc_representatives_in_roots"]
    coordinates = {}
    for word, value in enumerate(binary_span([*local, *reps])):
        coordinates[value] = word >> len(local)
    H = binary_basis((w & 15) | (coordinates[w >> 4] << 4) for w in rm13_basis())
    B, masks, parity = [3, 5, 9, 31], [1, 2, 4, 8, 48], 15
    ann = binary_kernel(H, 6)
    Z, phases, failures = None, None, []
    for small in all_subspaces(3):
        if len(small) != 2:
            continue
        candidate = binary_basis(reduce(int.__xor__,
            (ann[j] for j in range(3) if row >> j & 1), 0) for row in small)
        if parity not in binary_span(candidate):
            continue
        eq = phase_equations(B, candidate, masks, parity, 6)
        try:
            solution = solve_binary(eq, 24)
        except ValueError:
            failures.append({"Z_basis": candidate, "annihilator_basis": binary_kernel(candidate, 6),
                             "xor_contradiction": xor_contradiction(eq)})
            continue
        Z, phases = candidate, [(solution >> (6*j)) & 63 for j in range(4)]
        break
    assert Z is None and len(failures) == 3
    Z = ann
    radical_eq = phase_equations(B, Z, masks, parity, 6)
    radical_solution = solve_binary(radical_eq, 24)
    phases = [(radical_solution >> (6*j)) & 63 for j in range(4)]
    global_H = [3 << (2*j) for j in range(3)]+[h << 6 for h in H]
    global_B = [1 << j for j in range(6)]+[b << 6 for b in B]
    global_masks = [1 << j for j in range(10)]+[3 << 10]
    global_ann = binary_kernel(global_H, 12)
    global_words = set(binary_span(global_H))
    negative = [sum(m for i, m in enumerate(global_masks) if b >> i & 1) for b in global_B]
    assert [h for h in global_words if all(h & m in global_words for m in negative)] == [0]
    global_failures = []
    for small in all_subspaces(6):
        if len(small) != 5:
            continue
        candidate = binary_basis(reduce(int.__xor__,
            (global_ann[j] for j in range(6) if row >> j & 1), 0) for row in small)
        if 1023 not in binary_span(candidate):
            continue
        global_eq = phase_equations(global_B, candidate, global_masks, 1023, 12)
        global_failures.append({"Z_basis": candidate, "annihilator_basis": binary_kernel(candidate, 12),
                                "xor_contradiction": xor_contradiction(global_eq)})
    assert len(global_failures) == 31
    global_assignment = solve_binary(phase_equations(global_B, global_ann, global_masks, 1023, 12), 120)
    signs = [T.inv()*sp.diag(*[-1 if w >> i & 1 else 1 for i in range(8)])*T
             for w in (3, 5, 9, 255)]
    eq = local_equations(signs[:-1], C)
    solution = solve_binary(eq, 24)
    F = binary_kernel([mask((S-sp.eye(8))[i, :]) for S in signs for i in range(8)], 8)
    toral = [mask(G*bits(v, 8)) for v in F]
    translations = [t << (8*j) for j in range(3) for t in toral]
    assert len(F) == 5 and len(binary_basis(row for row, rhs in eq)) == 9
    assert len(binary_basis(translations)) == 15
    assert all(all((row & t).bit_count() % 2 == 0 for row, rhs in eq) for t in translations)
    generators = [(signs[j], (solution >> (8*j)) & 255) for j in range(3)]
    generators += [(-sp.eye(8), 0)] + [(sp.eye(8), t) for t in toral]
    for j, g in enumerate(generators):
        assert compose(C, g, g) == (sp.eye(8), 0)
        assert all(compose(C, g, h) == compose(C, h, g) for h in generators[:j])
    images = [(sp.eye(8), 0)]
    for g in generators[:4]:
        images += [compose(C, h, g) for h in list(images)]
    fixed, inverses, fs = [], [], []
    for S, p in images:
        U = integer_kernel(S-sp.eye(8))
        fixed.append(U)
        inverses.append((U.T*G*U).inv() if U.cols else None)
        fs.append(f_coeff(C, S))
    elements = [(0, 0)]
    for index in range(9):
        if index < 4:
            S, p = generators[index]
            previous = list(elements)
            for image, phase in previous:
                value = compose(C, (images[image][0], phase), (S, p))
                elements.append((image ^ (1 << index), value[1]))
        else:
            t = generators[index][1]
            elements += [(image, phase ^ t) for image, phase in list(elements)]
    assert len(set(elements)) == 512
    records, table = [], []
    for image, phase in elements:
        U = fixed[image]
        char = sp.Matrix([f_eval(fs[image], U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() % 2)
                          for j in range(U.cols)])
        value = sp.Integer(8-U.cols)
        if U.cols:
            value += 2*(char.T*inverses[image]*char)[0]
        assert value.q == 1 and value % 4 == 0
        records.append([image, phase, int(value)])
        table.append(int(value/4) % 2)
    hyperplane = quadratic_hyperplane(table, 9)
    assert hyperplane["rank_cost_bound"] == 5 and hyperplane["polar_rank"] == 8
    assert hyperplane["gauss_sum"] == 16
    P1 = sp.Matrix(old["templates"]["1"]["character_sum_basis"])
    global_J = sp.diag(P1, P1, P1, J)
    smith = smith_normal_form(global_J, domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*26+[2]*6
    data = {"scope": "new lattice attempt for the mixed count optimum at elementary d=6; all phases on this image",
        "c": 32, "d": 6, "b": 10, "target_k": 11, "target_r": 21,
        "count_primal": [10, 1, 10, 5, 11], "lattice": "E8^4",
        "global_character_sum_basis": matrix_json(global_J),
        "global_character_ranks": [1, 7]*3+[1, 1, 1, 1, 4],
        "factor_images": ["P1", "P1", "P1", "even signs on four A1 blocks and an independent D4 sign"],
        "local_gram": matrix_json(G), "local_character_sum_basis": matrix_json(J),
        "radical_data": {"H_basis": list(H), "B_basis": B, "block_masks": masks,
            "parity": parity, "Z_basis": list(Z), "phase_restrictions": phases,
            "target_local_z": 2, "minimum_local_z": 3, "excluded_Z_spaces": failures},
        "target_count_point_realized": False,
        "target_radical_status": "INFEASIBLE at global z=5; this lattice/image requires z>=6",
        "global_radical_data": {"H_basis": global_H, "B_basis": global_B, "block_masks": global_masks,
            "parity": 1023, "Z_basis": global_ann,
            "phase_restrictions": [(global_assignment >> (12*j)) & 4095 for j in range(10)],
            "target_z": 5, "minimum_z": 6, "H_B_dimension": 0, "excluded_Z_spaces": global_failures},
        "image_generators": [matrix_json(S) for S in signs],
        "section_equations": eq, "section_assignment": hex(solution),
        "fixed_residue_basis": F, "toral_phase_basis": toral,
        "section_translation_basis": translations, "homogeneous_dimension": 15,
        "maximal_elementary_groups": 1,
        "generators": [[(1 << j) if j < 4 else 0, p] for j, (S, p) in enumerate(generators)],
        "images": [{"matrix": matrix_json(S), "fixed_basis": matrix_json(U), "fixed_rank": U.cols}
                   for (S, p), U in zip(images, fixed)],
        "elements_and_type_numerators": records, "quadratic_hyperplane": hyperplane,
        "rank_bound": 20,
        "proof": "one hyperplane per factor has a hyperbolic anomaly form of dimension eight; intersecting four hyperplanes costs at most four dimensions, leaving a singular subspace of a 32-dimensional hyperbolic space",
        "all_phases_on_this_image_excluded": True, "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_mixed_realization.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"mixed_d6": "lattice exists, target radical rank fails; every full phase and toral completion excluded",
                      "local_elements": 512, "rank_bound": 20}), flush=True)


if __name__ == "__main__":
    main()
