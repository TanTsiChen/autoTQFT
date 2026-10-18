"""Exact higher-glue feasibility certificates, NOT complete actions of L.

For each elementary d=5,...,16 a real lattice E8^4, saturated character
sum, faithful image, and radical phase assignment pass the round-eight
necessary system at target r=21. Explicit integer parity slacks certify
feasibility without relying on a floating-point or SMT solver. A separate
theorem in the report excludes full actions on E8 tensor powers.
"""
from functools import reduce
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (all_subspaces, assert_even_unimodular, binary_basis,
    binary_kernel, binary_span, bits, integral, matrix_json, rm13_basis,
    solve_binary, cocycle, compose, f_coeff, f_eval, integer_kernel, mask)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"
PARTITIONS = {1: [1, 7], 2: [4, 4], 3: [2, 2, 4], 4: [2, 2, 2, 2]}


def write(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def combination(word, rows):
    return reduce(int.__xor__, (v for i, v in enumerate(rows) if word >> i & 1), 0)


def coordinate_map(rows):
    return {combination(word, rows): word for word in range(1 << len(rows))}


def phase_equations(B, Z, masks, parity, width):
    """All basis/pair tests for any elementary glue width=2d.

    Rows encode (coefficient bitmask, RHS). A variable t[j,l] has index
    width*j+l. No full-lattice lift or type equation is silently assumed.
    """
    dual = binary_kernel(Z, width)
    negative = [sum(mask for i, mask in enumerate(masks) if b >> i & 1) for b in B]
    rows = []
    for j, mask in enumerate(negative):
        rows += [((v & ~mask) << (width*j), (v & mask & parity).bit_count() % 2) for v in dual]
    for j, mask in enumerate(negative):
        for k in range(j):
            rows += [(((v & negative[k]) << (width*j)) ^ ((v & mask) << (width*k)), 0)
                     for v in dual]
    return rows


def xor_contradiction(rows):
    pivots = {}
    for i, (coefficients, rhs) in enumerate(rows):
        row, dependency = (coefficients << 1) | rhs, 1 << i
        while row > 1:
            p = row.bit_length()-1
            if p not in pivots:
                pivots[p] = row, dependency
                break
            other, track = pivots[p]
            row ^= other
            dependency ^= track
        if row == 1:
            assert reduce(int.__xor__, ((a << 1) | b for j, (a, b) in enumerate(rows)
                                       if dependency >> j & 1), 0) == 1
            return hex(dependency)
    raise AssertionError("No contradiction: this is not an exclusion certificate")


def phase_span(B, phases, masks, parity):
    negative = [sum(mask for i, mask in enumerate(masks) if v >> i & 1) for v in B]
    return binary_basis([parity,
        *((t & ~m) ^ (parity & m) for t, m in zip(phases, negative)),
        *((negative[i] & phases[j]) ^ (negative[j] & phases[i])
          for i in range(len(B)) for j in range(i))])


def lift_extension(data, T, G):
    """Extend the saved radical restrictions to actual elementary lifts.

    These particular lifts need NOT have type zero. The file records their
    exact failures, rather than treating an elementary section as an action
    satisfying Statement L. Normalizing negation changes t_j by X_j*t_theta.
    """
    n, b = 8, data["b"]
    C = cocycle(G)
    generators = [sp.Matrix(rows) for rows in data["image_generators"]]
    fs = [f_coeff(C, S) for S in generators]
    equations = []
    for j, S in enumerate(generators):
        for l in range(n):
            equations.append((mask((sp.eye(n)+S)[:, l]) << (n*j), f_eval(fs[j], S[:, l])))
        for k in range(j):
            for l in range(n):
                coefficients = ((mask((generators[k]-sp.eye(n))[:, l]) << (n*j)) ^
                                (mask((sp.eye(n)-S)[:, l]) << (n*k)))
                rhs = f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], generators[k][:, l])
                equations.append((coefficients, rhs))
    # The product of all block signs is canonical negation (phase zero).
    coefficients, constants, previous = [0]*n, [0]*n, sp.eye(n)
    for j, S in enumerate(generators):
        correction = f_coeff(C, previous)
        new_rows = [1 << (n*j+l) for l in range(n)]
        new_rhs = [f_eval(correction, S[:, l]) for l in range(n)]
        for l in range(n):
            for h in range(n):
                if int(S[h, l]) % 2:
                    new_rows[l] ^= coefficients[h]
                    new_rhs[l] ^= constants[h]
        coefficients, constants, previous = new_rows, new_rhs, previous*S
    assert previous == -sp.eye(n)
    equations += list(zip(coefficients, constants))
    theta = reduce(int.__xor__, data["phase_restrictions"], 0)
    normalized = [t ^ (m & theta) for t, m in zip(data["phase_restrictions"], data["block_masks"])]
    for j in range(b):
        for block in data["blocks"]:
            for l, word in enumerate(block["disc_representatives_in_roots"]):
                x = T.inv()*bits(word << block["root_start"], n)
                rhs = ((normalized[j] >> (block["disc_start"]+l)) & 1) ^ f_eval(fs[j], x)
                equations.append((mask(x) << (n*j), rhs))
    solution = solve_binary(equations, n*b)
    phases = [(solution >> (n*j)) & 255 for j in range(b)]
    elements = [(sp.eye(n), 0)]
    for S, phase in zip(generators, phases):
        elements += [compose(C, old, (S, phase)) for old in list(elements)]
    assert elements[-1] == (-sp.eye(n), 0)
    records, histogram = [], {0: 0, 1: 0}
    for index, (S, phase) in enumerate(elements):
        for other, element in enumerate(elements):
            assert compose(C, (S, phase), element) == elements[index ^ other]
        U = integer_kernel(S-sp.eye(n))
        fc = f_coeff(C, S)
        char = sp.Matrix([f_eval(fc, U[:, j]) ^ ((phase & mask(U[:, j])).bit_count() % 2)
                          for j in range(U.cols)])
        value = sp.Integer(8-U.cols)
        if U.cols:
            value += 2*(char.T*(U.T*G*U).inv()*char)[0]
        assert value.q == 1 and value % 4 == 0
        anomaly = int(value / 4) % 2
        histogram[anomaly] += 1
        records.append({"matrix": matrix_json(S), "phase_mask": phase,
            "fixed_basis": matrix_json(U), "fixed_rank": U.cols,
            "fixed_character": list(map(int, char)), "type_numerator": int(value), "anomaly": anomaly})
    return {"status": "actual elementary section; type-zero status checked separately",
        "generator_phase_masks": phases, "canonical_negation_phase": 0,
        "normalized_radical_restrictions": normalized,
        "equations": len(equations), "assignment": hex(solution),
        "affine_solution_dimension": n*b-len(binary_basis(row for row, _ in equations)),
        "anomaly_histogram": histogram, "images": records}


def template(d, C, T, G):
    ranks = PARTITIONS[d]
    code_words = binary_span(C)
    start, offset = 0, 0
    blocks, masks, parity, all_columns = [], [], 0, []
    for n in ranks:
        mask = (1 << n)-1
        local = binary_basis((v >> start) & mask for v in code_words if v & ~(mask << start) == 0)
        extension, quotient = list(local), []
        for v in binary_kernel(local, n):
            if len(binary_basis([*extension, v])) > len(extension):
                extension.append(v)
                quotient.append(v)
        a = len(quotient)
        assert a == n-2*len(local) and a > 0
        local_basis = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(n), *(bits(v, n) for v in local))) / 2
        embedding = sp.zeros(8, n)
        embedding[start:start+n, :] = local_basis
        U = T.inv()*embedding
        gram = U.T*G*U
        assert integral(U) and gram.det() == 2**a and integral(2*gram.inv())
        assert all(gram[i, i] % 2 == 0 for i in range(n))
        discriminant_b = [[(v & w).bit_count() % 2 for w in quotient] for v in quotient]
        for j, v in enumerate(quotient):
            parity |= (v.bit_count() % 2) << (offset+j)
        blocks.append({"rank": n, "root_start": start, "disc_start": offset,
            "a": a, "epsilon": int(any(v.bit_count() % 2 for v in quotient)),
            "local_code": list(local), "disc_representatives_in_roots": quotient,
            "disc_coordinate_basis": extension, "disc_b_mod2": discriminant_b,
            "disc_q_numerators_mod4": [v.bit_count() % 4 for v in binary_span(quotient)],
            "basis_in_E8": matrix_json(U), "gram": matrix_json(gram)})
        all_columns.append(U)
        masks.append(((1 << a)-1) << offset)
        start += n
        offset += a
    assert start == 8 and offset == 2*d
    H = binary_basis(sum((coordinate_map(block["disc_coordinate_basis"])[
        (v >> block["root_start"]) & ((1 << block["rank"])-1)] >> len(block["local_code"]))
        << block["disc_start"] for block in blocks) for v in C)
    assert len(H) == d
    J = sp.Matrix.hstack(*all_columns)
    smith = smith_normal_form(J, domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(8)) == [1]*(8-d)+[2]*d
    B = [1 << j for j in range(len(blocks))]
    ann = binary_kernel(H, 2*d)
    candidates = sorted((binary_basis(combination(v, ann) for v in U) for U in all_subspaces(d)),
                        key=lambda Z: (len(Z), Z))
    failures = []
    for Z in candidates:
        if parity not in binary_span(Z):
            continue
        equations = phase_equations(B, Z, masks, parity, 2*d)
        try:
            assignment = solve_binary(equations, 2*d*len(B))
        except ValueError:
            failures.append({"Z_basis": list(Z), "xor_contradiction": xor_contradiction(equations)})
            continue
        phases = [(assignment >> (2*d*j)) & ((1 << (2*d))-1) for j in range(len(B))]
        actual_Z = phase_span(B, phases, masks, parity)
        assert len(actual_Z) == len(Z)
        break
    else:
        raise AssertionError("Template has no radical phase assignment")
    # Only retain failures strictly below the attained minimum, not tied trials.
    failures = [f for f in failures if len(f["Z_basis"]) < len(Z)]
    signs = []
    for j, block in enumerate(blocks):
        diagonal = sp.diag(*[-1 if block["root_start"] <= i < block["root_start"]+block["rank"] else 1
                            for i in range(8)])
        S = T.inv()*diagonal*T
        assert integral(S) and S.T*G*S == G and S*S == sp.eye(8)
        signs.append(matrix_json(S))
    result = {"d": d, "c": 8, "b": len(B), "ranks": ranks, "blocks": blocks,
        "H_basis": list(H), "block_masks": masks, "parity": parity,
        "B_basis": B, "phase_restrictions": phases, "Z_basis": list(actual_Z),
        "minimum_Z_dimension": len(Z), "lower_dimension_contradictions": failures,
        "character_sum_basis": matrix_json(J), "image_generators": signs,
        "radical_upper_rank": len(B)+4-len(Z), "complete_action_asserted": False}
    result["lift_extension"] = lift_extension(result, T, G)
    return result


def per_rank(d, templates):
    types = [1]*4
    for j in range(d-4):
        types[j % 4] += 1
    assert sum(types) == d and all(1 <= x <= 4 for x in types)
    offset = 0
    H, masks, phases, Z = [], [], [], []
    p, ranks, triples, origins = 0, [], [], []
    for factor, kind in enumerate(types):
        data = templates[str(kind)]
        H += [v << offset for v in data["H_basis"]]
        masks += [v << offset for v in data["block_masks"]]
        phases += [v << offset for v in data["phase_restrictions"]]
        Z += [v << offset for v in data["Z_basis"]]
        p |= data["parity"] << offset
        ranks += data["ranks"]
        triples += [[block["rank"], block["a"], block["epsilon"]] for block in data["blocks"]]
        origins += [[factor, j] for j in range(data["b"])]
        offset += 2*kind
    H, Z = binary_basis(H), binary_basis(Z)
    b, width = len(masks), 2*d
    B = [1 << j for j in range(b)]
    assert phase_span(B, phases, masks, p) == Z
    equations = phase_equations(B, Z, masks, p, width)
    assignment = sum(v << (width*j) for j, v in enumerate(phases))
    slacks = []
    for row, rhs in equations:
        value = (row & assignment).bit_count()-rhs
        assert value % 2 == 0
        slacks.append(value // 2)
    words = set(binary_span(H))
    assert [v for v in words if all((v & mask) in words for mask in masks)] == [0]
    target_k = 21-b
    upper = b+16-len(Z)
    assert 0 <= target_k <= 15 and target_k <= 16-len(Z) and upper >= 21
    # Every proper orthogonal unimodular summand of E8^4 is a sum of E8
    # factors, since its full-rank root system has four irreducible components.
    peeling = []
    for subset in range(1, 15):
        number = subset.bit_count()
        image_rank = sum(templates[str(types[j])]["b"] for j in range(4) if subset >> j & 1)
        assert image_rank >= number+1
        peeling.append({"factor_subset": subset, "rank": 8*number,
                        "image_rank": image_rank, "strict_descent_at_r21": False})
    anomaly_counts = [1, 0]
    for kind in types:
        local = templates[str(kind)]["lift_extension"]["anomaly_histogram"]
        anomaly_counts = [anomaly_counts[0]*local[0]+anomaly_counts[1]*local[1],
                          anomaly_counts[0]*local[1]+anomaly_counts[1]*local[0]]
    assert sum(anomaly_counts) == 2**b and anomaly_counts[1] > 0
    # Exact dual/primal certificate for the coarser count LP. Variables are
    # (u,a,b,z,k): numbers of nonalternating/alternating nonunimodular blocks,
    # image rank, radical phase rank, and toral dimension. H_B=0 is assumed.
    count_lp = {"scope": "count relaxation with no unimodular blocks and H_B=0",
        "variable_order": ["u", "a", "b", "z", "k"],
        "rows": [[-1, -1, 1, 0, 0], [0, -1, 1, -2, 0], [1, 2, 0, 0, 0],
                 [0, 0, 0, 1, 1], [1, 4, 0, 0, 0], [0, 0, 0, 0, 1]],
        "rhs": [0, 0, 2*d, 16, 32, 15],
        "objective": [0, 0, 1, 0, 1],
        "dual_multipliers": ["1/2", "1/2", "1/2", "1", "0", "0"],
        "attaining_integer_point": [2*d, 0, 2*d, d, 16-d],
        "exact_LP_and_ILP_optimum": 16+d,
        "attaining_point_is_full_phase_data": False}
    return {"status": "FEASIBLE necessary radical phase system; not a full action",
        "scope": "one actual E8^4 lattice/image per d; no universal exclusion",
        "d": d, "c": 32, "r_target": 21, "k_target": target_k,
        "delta_target": 16-target_k, "b": b, "factor_templates": types,
        "character_ranks": ranks, "character_triples": triples,
        "generator_origins": origins, "B_basis": B,
        "H_basis": list(H), "block_masks": masks, "parity": p,
        "phase_restrictions": phases, "Z_basis": list(Z), "fixed_glue_basis": [],
        "radical_upper_rank": upper, "variables": width*b,
        "equations": len(equations), "coefficient_rank": len(binary_basis(row for row, _ in equations)),
        "assignment": hex(assignment), "integer_parity_slacks": slacks,
        "peeling_tests": peeling, "count_LP_certificate": count_lp,
        "actual_elementary_lift_section_anomaly_counts": anomaly_counts,
        "actual_toral_subspace_of_target_dimension_supplied": False,
        "full_actions_on_this_lattice": "EXCLUDED for r>=21 by the E8 tensor-power theorem",
        "all_lattices_at_this_d_excluded": False, "KILL": False}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    C = binary_basis(rm13_basis())
    T = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(8), *(bits(v, 8) for v in C))) / 2
    G = 2*T.T*T
    assert_even_unimodular(G)
    templates = {str(d): template(d, C, T, G) for d in range(1, 5)}
    assert [templates[str(d)]["minimum_Z_dimension"] for d in range(1, 5)] == [1, 0, 1, 2]
    common = {"lattice": "Construction A of H8, isometric to E8",
        "root_code_basis": list(C), "basis_in_roots": matrix_json(T), "gram": matrix_json(G),
        "templates": templates}
    write(OUT / "templates.json", common)
    records = []
    for d in range(5, 17):
        record = per_rank(d, templates)
        write(OUT / f"d{d:02}.json", record)
        row = {k: record[k] for k in ["d", "b", "k_target", "delta_target", "factor_templates",
                                     "radical_upper_rank", "variables", "equations", "coefficient_rank"]}
        row["Z_dimension"] = len(record["Z_basis"])
        row["count_LP_and_ILP_optimum"] = record["count_LP_certificate"]["exact_LP_and_ILP_optimum"]
        records.append(row)
        print(json.dumps(row), flush=True)
    orbit = json.loads((ROOT / "results/round4_toral_orbit.json").read_text())
    family = next(f for f in orbit["families"] if f["t"] == 4)
    histogram = {d: sum(len(v["glue_invariant_factors"]) == d for v in family["vertices"])
                 for d in range(28, 32)}
    assert histogram == {28: 128, 29: 112, 30: 28, 31: 2}
    tensor = {"scope": "all elementary actions on E8^t, including factor permutations",
        "proof": "E8 anomaly dichotomy + hyperbolic absorption + Liu triply-even code bound",
        "inherited_E8_classification_rerun": False,
        "factor_preserving_rank32_cases": [
            {"function_model_factors": a, "remaining_factors": 4-a,
             "codimension_cost": a, "hyperbolic_cost": 4*a,
             "remaining_rank_bound": 5*(4-a), "rank_bound": 20}
            for a in range(1, 5)],
        "all_translation_case": {"code_length": 64, "inequality": "16*r <= 5*64", "rank_bound": 20},
        "permutation_orbits": [
            {"sizes": [1, 1, 1, 1], "fixed_factors": 4, "even_orbits": 0, "permutation_rank_bound": 0, "rank_bound": 20},
            {"sizes": [1, 1, 2], "fixed_factors": 2, "even_orbits": 1, "permutation_rank_bound": 1, "rank_bound": 20},
            {"sizes": [2, 2], "fixed_factors": 0, "even_orbits": 2, "permutation_rank_bound": 2, "rank_bound": 20},
            {"sizes": [4], "fixed_factors": 0, "even_orbits": 1, "permutation_rank_bound": 2, "rank_bound": 11}]}
    write(OUT / "tensor_bound.json", tensor)
    source_names = ["sources/round5_inputs/K1_REPORT.tex", "inputs/COMBINATORIAL_CORE.md"]
    manifest = {"status": "exact feasible certificates produced", "python": sys.executable,
        "elementary_ranks_with_feasible_relaxation": list(range(5, 17)),
        "non_elementary_cutoff_counterexample_histogram": histogram,
        "general_glue_rank_bound": "d <= c - max_i(rank L_i) <= c-1",
        "elementary_glue_rank_bound": "d <= c/2",
        "rank32_status_by_d": [{"d": d,
            "elementary": "FEASIBLE relaxation; universal case OPEN" if d <= 16 else "IMPOSSIBLE: 2d<=32",
            "non_elementary": "OPEN", "full_rank32_case_closed": False} for d in range(5, 32)],
        "records": records, "KILL": False, "rank32_settled": False,
        "source_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in source_names},
        "certificate_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted(OUT.glob("*.json")) if p.name != "manifest.json"}}
    write(OUT / "manifest.json", manifest)


if __name__ == "__main__":
    main()
