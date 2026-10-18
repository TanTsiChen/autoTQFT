"""Independent verification of round-nine witnesses and their exact scope.

Imports neither the producer nor its binary/lattice helpers. Reconstructs
the discriminants directly from the root code, checks integer matrices
and Smith forms, checks every image element's radical equation, and
checks integer parity witnesses. This is NOT a verification of r=21
actions: no such action is supplied or asserted.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def combinations(rows):
    result = [0]
    for row in rows:
        result += [row ^ v for v in result]
    return result


def inner(x, y):
    return (x & y).bit_count() % 2


def least_pivot_basis(rows):
    basis = {}
    for original in rows:
        x = original
        while x:
            pivot = (x & -x).bit_length()-1
            if pivot not in basis:
                basis[pivot] = x
                break
            x ^= basis[pivot]
    return [basis[p] for p in sorted(basis)]


def matrix(data):
    return sp.Matrix([[sp.Rational(v) for v in row] for row in data])


def integral(M):
    return all(x.q == 1 for x in M)


def smith(M):
    assert integral(M)
    D = smith_normal_form(M, domain=sp.ZZ)
    return sorted(abs(int(D[i, i])) for i in range(min(D.shape)))


def small_subspaces(space, dimension):
    level = {frozenset([0])}
    for _ in range(dimension):
        following = set()
        for W in level:
            for v in space-W:
                following.add(frozenset(W | {v ^ w for w in W}))
        level = following
    return level


def equation_rows(B, Z, masks, parity, width):
    # Check the saved highest-pivot reduced basis and explicitly construct
    # the unique dual vector with each free-coordinate pattern.
    pivots = [row.bit_length()-1 for row in Z]
    assert len(set(pivots)) == len(pivots)
    for i, row in enumerate(Z):
        assert all((row >> p & 1) == int(i == j) for j, p in enumerate(pivots))
    dual = []
    for j in range(width):
        if j in pivots:
            continue
        v = 1 << j
        for row, p in zip(Z, pivots):
            v |= ((row >> j) & 1) << p
        assert all(inner(v, row) == 0 for row in Z)
        dual.append(v)
    assert len(least_pivot_basis(dual)) == width-len(Z)
    sign_vectors = []
    for word in B:
        sign_vectors.append(sum(mask for i, mask in enumerate(masks) if word >> i & 1))
    rows = []
    for j, sign in enumerate(sign_vectors):
        for dual_vector in dual:
            coefficients, rhs = 0, 0
            for coordinate in range(width):
                if dual_vector >> coordinate & 1:
                    if sign >> coordinate & 1:
                        rhs ^= parity >> coordinate & 1
                    else:
                        coefficients |= 1 << (width*j+coordinate)
            rows.append((coefficients, rhs))
    for j in range(len(B)):
        for k in range(j):
            for dual_vector in dual:
                coefficients = 0
                for coordinate in range(width):
                    if dual_vector >> coordinate & 1:
                        if sign_vectors[k] >> coordinate & 1:
                            coefficients ^= 1 << (width*j+coordinate)
                        if sign_vectors[j] >> coordinate & 1:
                            coefficients ^= 1 << (width*k+coordinate)
                rows.append((coefficients, 0))
    return rows


def verify_lifts(data, T, G):
    """Directly evaluate the original cocycle/group/type formula on every lift."""
    n = 8
    C = sp.Matrix(n, n, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    lifts = data["lift_extension"]
    images = lifts["images"]
    decoded = [(matrix(rec["matrix"]), rec["phase_mask"]) for rec in images]
    fs = []
    for S, _ in decoded:
        discrepancy = C-S.T*C*S
        fs.append([(i, j) for i in range(n) for j in range(i+1, n) if discrepancy[i, j] % 2])
    def evaluate(pairs, vector):
        return sum(int(vector[i])*int(vector[j]) for i, j in pairs) % 2
    def phase_on(phase, vector):
        return sum((phase >> i & 1)*int(vector[i]) for i in range(n)) % 2
    assert len(decoded) == 2**data["b"] and decoded[0] == (sp.eye(n), 0)
    assert decoded[-1] == (-sp.eye(n), 0)
    for x, (S, p) in enumerate(decoded):
        assert integral(S) and S.T*G*S == G
        for y, (R, q) in enumerate(decoded):
            expected = decoded[x ^ y]
            assert S*R == expected[0]
            for j in range(n):
                actual = ((q >> j) & 1) ^ phase_on(p, R[:, j]) ^ evaluate(fs[x], R[:, j])
                assert actual == (expected[1] >> j & 1)
    hist = Counter()
    for x, (S, p) in enumerate(decoded):
        rec = images[x]
        rank = rec["fixed_rank"]
        U = matrix(rec["fixed_basis"]) if rank else sp.zeros(n, 0)
        assert U.rows == n and U.cols == rank
        assert (S-sp.eye(n))*U == sp.zeros(n, rank)
        assert rank == n-(S-sp.eye(n)).rank() and smith(U) == [1]*rank
        chars = [phase_on(p, U[:, j]) ^ evaluate(fs[x], U[:, j]) for j in range(rank)]
        assert chars == rec["fixed_character"]
        value = sp.Integer(n-rank)
        if rank:
            H = U.T*G*U
            v = sp.Matrix(chars)
            # Solve a rational system, independently of the producer's inverse.
            value += 2*(v.T*H.LUsolve(v))[0]
        assert value == rec["type_numerator"] and value % 4 == 0
        assert int(value/4) % 2 == rec["anomaly"]
        hist[rec["anomaly"]] += 1
    assert dict(hist) == {int(k): v for k, v in lifts["anomaly_histogram"].items() if v}
    theta = 0
    for t in data["phase_restrictions"]:
        theta ^= t
    for j, (t, block_mask) in enumerate(zip(data["phase_restrictions"], data["block_masks"])):
        normalized = t ^ (block_mask & theta)
        assert lifts["normalized_radical_restrictions"][j] == normalized
        S, phase = decoded[1 << j]
        assert S == matrix(data["image_generators"][j])
        assert phase == lifts["generator_phase_masks"][j]
        for block in data["blocks"]:
            for h, representative in enumerate(block["disc_representatives_in_roots"]):
                root_vector = sp.zeros(n, 1)
                for coordinate in range(block["rank"]):
                    root_vector[block["root_start"]+coordinate] = representative >> coordinate & 1
                vector = T.inv()*root_vector
                assert integral(vector)
                actual = phase_on(phase, vector) ^ evaluate(fs[1 << j], vector)
                assert actual == (normalized >> (block["disc_start"]+h) & 1)
    return len(decoded), len(decoded)**2*n


def verify_templates(common):
    C = common["root_code_basis"]
    code = set(combinations(C))
    assert len(code) == 16 and all(v.bit_count() % 4 == 0 for v in code)
    assert all(inner(v, w) == 0 for v in code for w in code)
    T, G = matrix(common["basis_in_roots"]), matrix(common["gram"])
    assert G == 2*T.T*T and G.det() == 1 and integral(G)
    assert all(G[j, j] % 2 == 0 and G[:j+1, :j+1].det() > 0 for j in range(8))
    assert integral(2*T) and integral(T.inv())
    assert integral(T.inv()*sp.Matrix(8, 4, lambda i, j: ((C[j] >> i) & 1)/sp.Integer(2)))
    # The above inclusion and determinant prove this is precisely Construction A.
    assert abs(T.det()) == sp.Rational(1, 16)
    # Count and check the root-system realization directly as an additional audit.
    roots = [sp.eye(8)[:, j]*s for j in range(8) for s in [-1, 1]]
    for word in code:
        if word.bit_count() == 4:
            support = [j for j in range(8) if word >> j & 1]
            for signs in product([-1, 1], repeat=4):
                root = sp.zeros(8, 1)
                for j, s in zip(support, signs):
                    root[j] = sp.Rational(s, 2)
                roots.append(root)
    assert len(roots) == 240
    assert all(integral(T.inv()*v) and (2*v.T*v)[0] == 2 for v in roots)
    totals = Counter()
    for key, data in common["templates"].items():
        d = int(key)
        H, p = data["H_basis"], data["parity"]
        positions, disc_positions, recovered_H = 0, 0, []
        coordinate_maps = []
        columns, masks, recovered_p = [], [], 0
        for block in data["blocks"]:
            n, a = block["rank"], block["a"]
            assert (block["root_start"], block["disc_start"]) == (positions, disc_positions)
            mask = ((1 << n)-1) << positions
            local_code = {(v & mask) >> positions for v in code if v & ~mask == 0}
            assert local_code == set(combinations(block["local_code"]))
            assert len(local_code) == 2**((n-a)//2)
            local_dual = {v for v in range(1 << n) if all(inner(v, w) == 0 for w in local_code)}
            reps = block["disc_representatives_in_roots"]
            extension = block["disc_coordinate_basis"]
            assert extension == block["local_code"]+reps
            extension_words = combinations(extension)
            assert len(set(extension_words)) == len(extension_words)
            assert set(extension_words) == local_dual
            coordinate_maps.append({v: i >> len(block["local_code"]) for i, v in enumerate(extension_words)})
            disc_words = combinations(reps)
            assert block["disc_q_numerators_mod4"] == [v.bit_count() % 4 for v in disc_words]
            assert block["disc_b_mod2"] == [[inner(v, w) for w in reps] for v in reps]
            gram_rows = [sum(inner(v, w) << j for j, w in enumerate(reps)) for v in reps]
            assert len(least_pivot_basis(gram_rows)) == a
            for j, v in enumerate(reps):
                recovered_p |= (v.bit_count() % 2) << (disc_positions+j)
            assert block["epsilon"] == int(any(v.bit_count() % 2 for v in reps))
            U = matrix(block["basis_in_E8"])
            component_gram = U.T*G*U
            assert component_gram == matrix(block["gram"])
            assert component_gram.det() == 2**a
            assert smith(component_gram) == [1]*(n-a)+[2]*a
            assert smith(U) == [1]*n  # primitive/saturated in E8
            embedded = T*U
            assert all(embedded[i, j] == 0 for i in range(8) if not positions <= i < positions+n
                       for j in range(n))
            local = embedded[positions:positions+n, :]
            assert abs(local.det()) == sp.Rational(1, len(local_code))
            columns.append(U)
            masks.append(((1 << a)-1) << disc_positions)
            positions += n
            disc_positions += a
            totals["primitive_components"] += 1
        assert (positions, disc_positions) == (8, 2*d)
        assert masks == data["block_masks"] and p == recovered_p
        for v in C:
            recovered_H.append(sum(coordinate_maps[i][(v >> block["root_start"]) & ((1 << block["rank"])-1)]
                << block["disc_start"] for i, block in enumerate(data["blocks"])))
        assert set(combinations(H)) == set(combinations(recovered_H))
        J = sp.Matrix.hstack(*columns)
        assert J == matrix(data["character_sum_basis"])
        assert smith(J) == [1]*(8-d)+[2]*d
        for j, rows in enumerate(data["image_generators"]):
            S = matrix(rows)
            assert integral(S) and S*S == sp.eye(8) and S.T*G*S == G
            for i, U in enumerate(columns):
                assert S*U == (-1 if i == j else 1)*U
            totals["exact_image_generators"] += 1
        assert data["B_basis"] == [1 << j for j in range(len(columns))]
        assert data["b"] == len(columns)
        Z, phases = data["Z_basis"], data["phase_restrictions"]
        ann = {v for v in range(1 << (2*d)) if all(inner(v, h) == 0 for h in H)}
        assert len(ann) == 2**d and p in combinations(Z)
        assert set(combinations(Z)) <= ann
        all_q = []
        for sign, phase in zip(combinations(masks), combinations(phases)):
            q = (phase & ~sign) ^ (sign & p)
            assert q in ann
            all_q.append(q)
        assert set(combinations(Z)) == set(combinations(least_pivot_basis([p, *all_q])))
        minimum = data["minimum_Z_dimension"]
        lower = {space for z in range(minimum) for space in small_subspaces(ann, z) if p in space}
        supplied = data["lower_dimension_contradictions"]
        assert lower == {frozenset(combinations(f["Z_basis"])) for f in supplied}
        assert len(supplied) == len(lower)
        for failure in supplied:
            equations = equation_rows(data["B_basis"], failure["Z_basis"], masks, p, 2*d)
            dep = int(failure["xor_contradiction"], 16)
            assert 0 < dep < 1 << len(equations)
            coeff, rhs = 0, 0
            for i, (a, b) in enumerate(equations):
                if dep >> i & 1:
                    coeff ^= a
                    rhs ^= b
            assert (coeff, rhs) == (0, 1)
            totals["local_minimum_XOR_contradictions"] += 1
        assert minimum == len(Z)
        elements, laws = verify_lifts(data, T, G)
        totals["actual_local_lift_elements_checked"] += elements
        totals["actual_local_lift_coordinate_group_laws"] += laws
        totals["actual_local_type_congruences_checked"] += elements
    assert [common["templates"][str(d)]["minimum_Z_dimension"] for d in range(1, 5)] == [1, 0, 1, 2]
    totals["E8_roots_checked"] = len(roots)
    return G, totals


def verify_per_rank(data, common, G):
    d, b, width = data["d"], data["b"], 2*data["d"]
    types = data["factor_templates"]
    templates = [common["templates"][str(i)] for i in types]
    assert sum(types) == d and len(types) == 4
    global_G = sp.diag(G, G, G, G)
    global_J = sp.diag(*(matrix(t["character_sum_basis"]) for t in templates))
    assert global_G.det() == 1 and smith(global_J) == [1]*(32-d)+[2]*d
    assert data["character_ranks"] == [n for t in templates for n in t["ranks"]]
    assert data["character_triples"] == [[block["rank"], block["a"], block["epsilon"]]
                                        for t in templates for block in t["blocks"]]
    assert data["generator_origins"] == [[i, j] for i, t in enumerate(templates) for j in range(t["b"])]
    assert b == sum(t["b"] for t in templates)
    H, masks, phases, p = [], [], [], 0
    blocks = []
    offset = 0
    for t in templates:
        H += [v << offset for v in t["H_basis"]]
        masks += [v << offset for v in t["block_masks"]]
        phases += [v << offset for v in t["phase_restrictions"]]
        p |= t["parity"] << offset
        for block in t["blocks"]:
            blocks.append((offset+block["disc_start"], block["a"], block["disc_q_numerators_mod4"]))
        offset += 2*t["d"]
    H_words = set(combinations(data["H_basis"]))
    assert H_words == set(combinations(H)) and len(H_words) == 2**d
    assert (masks, phases, p) == (data["block_masks"], data["phase_restrictions"], data["parity"])
    assert all(sum(table[(v >> start) & ((1 << a)-1)] for start, a, table in blocks) % 4 == 0
               for v in H_words)
    for mask in masks:
        assert all(v == 0 or v & ~mask for v in H_words)
        assert len({v & mask for v in H_words}) == 2**mask.bit_count()
    fixed = {v for v in H_words if all((v & mask) in H_words for mask in masks)}
    assert fixed == {0} and data["fixed_glue_basis"] == []
    B = data["B_basis"]
    assert B == [1 << i for i in range(b)]  # independent, distinct nontrivial characters
    Z = data["Z_basis"]
    assert len(least_pivot_basis(Z)) == len(Z)
    assert p in combinations(Z)
    assert all(inner(z, h) == 0 for z in Z for h in data["H_basis"])
    # Exhaust every image element, not merely the producer's basis/pair tests.
    q_values = []
    Z_words = set(combinations(Z))
    for sign, phase in zip(combinations(masks), combinations(phases)):
        q = (phase & (((1 << width)-1) ^ sign)) ^ (p & sign)
        assert q in Z_words and all(inner(q, h) == 0 for h in data["H_basis"])
        q_values.append(q)
    assert set(combinations(least_pivot_basis([p, *q_values]))) == Z_words
    equations = equation_rows(B, Z, masks, p, width)
    assert len(equations) == data["equations"]
    assert width*b == data["variables"]
    assert len(least_pivot_basis(a for a, _ in equations)) == data["coefficient_rank"]
    assignment = int(data["assignment"], 16)
    assert assignment == sum(v << (width*j) for j, v in enumerate(phases))
    assert 0 <= assignment < 1 << data["variables"]
    assert len(data["integer_parity_slacks"]) == len(equations)
    for (row, rhs), slack in zip(equations, data["integer_parity_slacks"]):
        assert (row & assignment).bit_count()-2*slack == rhs
    assert data["k_target"] == 21-b <= min(15, 16-len(Z))
    assert data["delta_target"] == 16-data["k_target"] >= 1
    assert data["radical_upper_rank"] == b+16-len(Z) >= 21
    assert {entry["factor_subset"] for entry in data["peeling_tests"]} == set(range(1, 15))
    for entry in data["peeling_tests"]:
        subset = entry["factor_subset"]
        assert entry["rank"] == 8*subset.bit_count()
        image_rank = sum(t["b"] for j, t in enumerate(templates) if subset >> j & 1)
        assert entry["image_rank"] == image_rank >= 1+entry["rank"]//8
        assert entry["strict_descent_at_r21"] is False
    assert data["all_lattices_at_this_d_excluded"] is False and data["KILL"] is False
    assert data["actual_toral_subspace_of_target_dimension_supplied"] is False
    hist = [1, 0]
    for t in templates:
        local = [t["lift_extension"]["anomaly_histogram"][str(i)] for i in range(2)]
        hist = [hist[0]*local[0]+hist[1]*local[1], hist[0]*local[1]+hist[1]*local[0]]
    assert hist == data["actual_elementary_lift_section_anomaly_counts"]
    assert sum(hist) == 2**b and hist[1] > 0
    lp = data["count_LP_certificate"]
    A, rhs = sp.Matrix(lp["rows"]), sp.Matrix(lp["rhs"])
    x = sp.Matrix(lp["attaining_integer_point"])
    y = sp.Matrix([sp.Rational(v) for v in lp["dual_multipliers"]])
    objective = sp.Matrix(lp["objective"])
    assert lp["variable_order"] == ["u", "a", "b", "z", "k"]
    assert A == sp.Matrix([[-1, -1, 1, 0, 0], [0, -1, 1, -2, 0], [1, 2, 0, 0, 0],
                          [0, 0, 0, 1, 1], [1, 4, 0, 0, 0], [0, 0, 0, 0, 1]])
    assert list(rhs) == [0, 0, 2*d, 16, 32, 15]
    assert list(objective) == [0, 0, 1, 0, 1]
    assert all(v >= 0 and v.q == 1 for v in x)
    assert all(v >= 0 for v in y) and all(v >= 0 for v in rhs-A*x)
    assert A.T*y == objective
    assert (objective.T*x)[0] == (rhs.T*y)[0] == lp["exact_LP_and_ILP_optimum"] == 16+d
    assert lp["attaining_point_is_full_phase_data"] is False
    return {"d": d, "image_elements_checked": 2**b, "glue_elements_checked": len(H_words),
            "integer_linear_equations_checked": len(equations), "radical_upper_rank": data["radical_upper_rank"]}


def tensor_arithmetic(data):
    assert data["inherited_E8_classification_rerun"] is False
    assert {r["function_model_factors"] for r in data["factor_preserving_rank32_cases"]} == {1, 2, 3, 4}
    for row in data["factor_preserving_rank32_cases"]:
        a = row["function_model_factors"]
        assert row["remaining_factors"] == 4-a
        assert row["codimension_cost"] == a and row["hyperbolic_cost"] == 4*a
        assert row["remaining_rank_bound"] == 5*(4-a)
        assert a+4*a+5*(4-a) == row["rank_bound"] == 20
    assert data["all_translation_case"]["code_length"] == 64
    assert sp.Rational(5*64, 16) == data["all_translation_case"]["rank_bound"] == 20
    # Independently enumerate all powers-of-two orbit partitions of four.
    partitions = set()
    for f in range(5):
        for pairs in range(3):
            for fours in range(2):
                if f+2*pairs+4*fours == 4:
                    partitions.add(tuple([1]*f+[2]*pairs+[4]*fours))
    assert {tuple(r["sizes"]) for r in data["permutation_orbits"]} == partitions
    for row in data["permutation_orbits"]:
        sizes = row["sizes"]
        fixed, even = sizes.count(1), sum(x > 1 for x in sizes)
        cost = sum(x.bit_length()-1 for x in sizes)
        assert (fixed, even, cost) == (row["fixed_factors"], row["even_orbits"], row["permutation_rank_bound"])
        assert 5*fixed+9*even+cost == row["rank_bound"] <= 20
    return len(partitions)


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    manifest = json.loads((OUT / "manifest.json").read_text())
    for name, digest in manifest["certificate_sha256"].items():
        assert sha(OUT / name) == digest
    for name, digest in manifest["source_sha256"].items():
        assert sha(ROOT / name) == digest
    common = json.loads((OUT / "templates.json").read_text())
    G, totals = verify_templates(common)
    records = []
    for d in range(5, 17):
        data = json.loads((OUT / f"d{d:02}.json").read_text())
        assert data["d"] == d
        records.append(verify_per_rank(data, common, G))
        print(json.dumps(records[-1]), flush=True)
    tensor_cases = tensor_arithmetic(json.loads((OUT / "tensor_bound.json").read_text()))
    orbit = json.loads((ROOT / "results/round4_toral_orbit.json").read_text())
    family = next(f for f in orbit["families"] if f["t"] == 4)
    histogram = Counter(len(v["glue_invariant_factors"]) for v in family["vertices"])
    for v in family["vertices"]:
        factors = v["glue_invariant_factors"]
        assert set(factors) <= {2, 4} and 4 in factors
        assert sum(x.bit_length()-1 for x in factors) == 32
    assert dict(histogram) == {28: 128, 29: 112, 30: 28, 31: 2}
    assert manifest["non_elementary_cutoff_counterexample_histogram"] == {str(k): v for k, v in histogram.items()}
    assert manifest["elementary_ranks_with_feasible_relaxation"] == list(range(5, 17))
    assert [row["d"] for row in manifest["rank32_status_by_d"]] == list(range(5, 32))
    assert all(row["non_elementary"] == "OPEN" and row["full_rank32_case_closed"] is False
               for row in manifest["rank32_status_by_d"])
    result = {"status": "passed", "python": sys.executable,
        "method": "independent root-code sets, rational matrices and Smith forms, exhaustive image elements, integer parity witnesses",
        "elementary_d_verified": list(range(5, 17)), "per_d_feasibility_certificates": len(records),
        "image_elements_checked": sum(r["image_elements_checked"] for r in records),
        "glue_elements_checked": sum(r["glue_elements_checked"] for r in records),
        "integer_linear_equations_checked": sum(r["integer_linear_equations_checked"] for r in records),
        "exact_rational_LP_dual_and_integer_primal_pairs_checked": len(records),
        **totals, "tensor_rank32_permutation_cases_checked": tensor_cases,
        "new_full_lattice_family_bound": "r <= 5t for E8^t, retaining the inherited E8 anomaly dichotomy and Liu code bound",
        "inherited_classification_independently_rerun": False,
        "non_elementary_cutoff_counterexample_histogram": dict(histogram),
        "all_r21_candidates_are_only_relaxation_data": True,
        "no_rank32_lattice_case_closed_by_d_alone": True,
        "rank32_settled": False, "KILL": False, "first_open_lattice_rank": 32,
        "records": records,
        "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))},
        "result_sha256": {"round4_toral_orbit.json": sha(ROOT / "results/round4_toral_orbit.json")},
        "source_sha256": manifest["source_sha256"]}
    (ROOT / "results/round9_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256") and k != "records"}, indent=2))


if __name__ == "__main__":
    main()
