"""Independent read-back of the complete round-seven existence certificates.

No producer imports or producer row reduction. Local discriminants are also
checked by exact Gauss sums, and saturation by independent puncturing ranks.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rank(vectors):
    # Eliminate by least significant pivot; the producer uses highest pivots.
    pivots = {}
    for value in vectors:
        while value:
            pivot = value & -value
            if pivot not in pivots:
                pivots[pivot] = value
                break
            value ^= pivots[pivot]
    return len(pivots)


def words(basis):
    answer = [0]
    for row in basis:
        answer = answer + [x ^ row for x in answer]
    return answer


def matrix(rows):
    return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])


def integer(M):
    return all(x.q == 1 for x in M)


def part_count(n, h, largest=None):
    # Independent ordinary generating function by part size and part count.
    dp = [[0]*(h+1) for _ in range(n+1)]
    dp[0][0] = 1
    for x in range(1, (largest or n)+1):
        for total in range(x, n+1):
            for count in range(1, h+1):
                dp[total][count] += dp[total-x][count-1]
    return dp[n][h]


def verify_shared():
    data = json.loads((OUT / "shared_lattice.json").read_text())
    G = matrix(data["gram"])
    T = matrix(data["basis_in_root_coordinates"])
    C = data["code_basis"]
    assert G == 2*T.T*T and G.det() == 1 and integer(G)
    assert all(G[i, i] % 2 == 0 for i in range(32))
    assert T.det() != 0  # Its Euclidean Gram is therefore positive definite.
    assert rank(C) == 16
    assert all(x.bit_count() % 4 == 0 for x in words(C))
    inverse = T.inv()
    assert integer(inverse)
    for word in C:
        column = sp.Matrix([(word >> j) & 1 for j in range(32)])/2
        assert integer(inverse*column)
    # Both constructions have covolume 2^-16, so containment is equality.
    assert abs(T.det()) == sp.Rational(1, 2**16)
    R = sp.zeros(32)
    for i in range(16):
        R[2*i, 2*i] = R[2*i+1, 2*i] = R[2*i, 2*i+1] = 1
        R[2*i+1, 2*i+1] = -1
    physical = R*T
    # Direct membership in the standard Euclidean D32+ model, without HNF.
    for column in physical.columnspace():
        assert all((x-column[0]).q == 1 for x in column)
        assert (2*column[0]).q == 1
        assert sum(column) % 2 == 0
    assert abs(physical.det()) == 1
    for j, rows in enumerate(data["individual_root_reflections"]):
        S = matrix(rows)
        D = sp.eye(32)
        D[j, j] = -1
        assert integer(S) and T*S == D*T
        assert S*S == sp.eye(32) and S.T*G*S == G
    # The standard simple roots form a connected, spanning D32 diagram.
    simple = []
    for j in range(31):
        v = sp.zeros(32, 1)
        v[j], v[j+1] = 1, -1
        simple.append(v)
    v = sp.zeros(32, 1)
    v[30] = v[31] = 1
    simple.append(v)
    P = sp.Matrix.hstack(*simple)
    assert P.det() != 0 and integer(physical.inv()*P)
    graph = P.T*P
    assert all(graph[i, i] == 2 for i in range(32))
    visited = {0}
    while True:
        expanded = visited | {j for i in visited for j in range(32) if i != j and graph[i, j] != 0}
        if expanded == visited:
            break
        visited = expanded
    assert len(visited) == 32
    return data


def verify_templates():
    templates = json.loads((OUT / "component_templates.json").read_text())
    gauss_elements = 0
    for key, record in templates.items():
        n, parity = map(int, key.split(":"))
        G = matrix(record["gram"])
        T = matrix(record["basis_in_root_coordinates"])
        C = record["local_code_basis"]
        Q = record["disc_basis_representatives"]
        a = record["disc_dimension"]
        assert n == record["rank"] and parity == record["start_parity"]
        assert G.shape == (n, n) and G == 2*T.T*T and T.det() != 0
        assert integer(G) and all(G[i, i] % 2 == 0 for i in range(n))
        assert G.det() == record["determinant"] == 2**a > 1
        diagonal = smith_normal_form(G, domain=sp.ZZ)
        assert [abs(int(diagonal[i, i])) for i in range(n)] == record["smith_diagonal"]
        assert record["smith_diagonal"] == [1]*(n-a)+[2]*a
        assert integer(2*G.inv())
        assert rank(C) == len(C) and n-2*len(C) == a
        assert rank(C+Q) == len(C)+len(Q) == n-len(C)
        assert all((x & y).bit_count() % 2 == 0 for x in C for y in C+Q)
        assert all(x.bit_count() % 4 == 0 for x in words(C))
        Ti = T.inv()
        assert integer(Ti)
        for x in C:
            assert integer(Ti*sp.Matrix([(x >> j) & 1 for j in range(n)])/2)
        assert abs(T.det()) == sp.Rational(1, 2**len(C))
        assert record["disc_q_numerators_mod4"] == [x.bit_count() % 4 for x in Q]
        assert record["disc_b_numerators_mod2"] == [[(x & y).bit_count() % 2 for y in Q] for x in Q]
        assert rank([sum(((x & y).bit_count() % 2) << j for j, y in enumerate(Q)) for x in Q]) == a
        counts = Counter(x.bit_count() % 4 for x in words(Q))
        real, imag = counts[0]-counts[2], counts[1]-counts[3]
        expected_real, expected_imag = 1, 0
        for _ in range(n):
            expected_real, expected_imag = expected_real-expected_imag, expected_real+expected_imag
        assert (n-a) % 2 == 0
        scale = 2**((n-a)//2)
        assert (real*scale, imag*scale) == (expected_real, expected_imag)
        assert real**2 + imag**2 == 2**a
        gauss_elements += 2**a
    return templates, gauss_elements


def verify_patterns(shared, templates):
    records = json.loads((OUT / "patterns.json").read_text())
    inherited = json.loads((ROOT / "results/round6_patterns.json").read_text())["rank_multisets"]
    assert len(records) == len(inherited) == 7518
    assert len({tuple(x) for x in inherited}) == 7518
    counts = Counter(map(len, inherited))
    assert all(counts[h] == part_count(32, h) for h in range(6, 33))
    C = shared["code_basis"]
    total_block_checks = 0
    histogram = Counter()
    for index, record in enumerate(records):
        ranks = record["ranks"]
        assert record["pattern_id"] == index and ranks == inherited[index]
        assert sum(ranks) == 32 and ranks == sorted(ranks) and min(ranks) > 0
        blocks = []
        start = offset = local_dimension = 0
        for n, key in zip(ranks, record["component_templates"]):
            local = templates[key]
            assert key == str(n)+":"+str(start % 2)
            coordinate_mask = ((1 << n)-1) << start
            code = [x << start for x in local["local_code_basis"]]
            assert rank(C+code) == 16
            # Independent saturation: dim(C supported on block) is this nullity.
            assert 16-rank(x & ~coordinate_mask for x in C) == len(code)
            assert len(code) == rank(code)
            blocks.append((start, offset, n, local))
            start += n
            offset += local["disc_dimension"]
            local_dimension += len(code)
            total_block_checks += 1
        assert start == 32
        d = record["glue_generator_rank"]
        assert d == record["glue_log_order"] == 16-local_dimension >= 4
        assert offset == record["disc_dimension"] == 2*d
        H = record["glue_basis_in_disc"]
        images = record["global_code_images_in_disc"]
        assert len(H) == rank(H) == rank(images) == rank(H+images) == d
        assert all(0 <= x < 2**offset for x in H+images)
        representatives = []
        for vector in H:
            full = 0
            for start, shift, n, local in blocks:
                x = 0
                for j, word in enumerate(local["disc_basis_representatives"]):
                    if vector >> (shift+j) & 1:
                        x ^= word
                full |= x << start
            representatives.append(full)
        assert all(x.bit_count() % 4 == 0 for x in representatives)
        assert all((x & y).bit_count() % 2 == 0 for x in representatives for y in representatives)
        for word, image in zip(C, images):
            for start, shift, n, local in blocks:
                x = (word >> start) & ((1 << n)-1)
                for j, v in enumerate(local["disc_basis_representatives"]):
                    if image >> (shift+j) & 1:
                        x ^= v
                assert rank(local["local_code_basis"]+[x]) == len(local["local_code_basis"])
        for _, shift, _, local in blocks:
            a = local["disc_dimension"]
            mask = ((1 << a)-1) << shift
            assert rank(x & mask for x in H) == a
            assert rank(x & ~mask for x in H) == d
        assert record["image_ranks_certified"] == list(range(6, min(len(ranks), 21)+1))
        assert record["other_lattice_realizations"] == "UNRESOLVED"
        histogram[d] += 1
    return records, histogram, total_block_checks


def verify_small_glue():
    data = json.loads((ROOT / "results/round7_small_glue.json").read_text())
    spaces = {frozenset([0])}
    frontier = set(spaces)
    while frontier:
        next_frontier = set()
        for space in frontier:
            for x in range(1, 16):
                if x not in space:
                    extension = space | frozenset(v ^ x for v in space)
                    if extension not in spaces:
                        next_frontier.add(extension)
        spaces.update(next_frontier)
        frontier = next_frontier
    assert len(spaces) == 67
    proper = {space for space in spaces if len(space) < 16}
    seen = set()
    survivors = 0
    for record in data["records"]:
        labels = tuple(record["generator_characters_after_twist"])
        assert labels in [(0, 0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 4)]
        relation_space = frozenset(words(record["relation_basis"]))
        assert relation_space in proper
        assert (labels, relation_space) not in seen
        seen.add((labels, relation_space))
        e = 4-(len(relation_space).bit_length()-1)
        assert record["double_rank"] == e
        a = max(labels).bit_length()
        eigenspaces = {}
        for chi in range(2**a+1):
            values = []
            for v in range(16):
                tests = [sum(1 << j for j in range(4)
                             if v >> j & 1 and (labels[j]^chi) >> bit & 1)
                         for bit in range(a+1)]
                if all(x in relation_space for x in tests):
                    values.append(v)
            eigenspaces[chi] = values
        assert {int(k): v for k, v in record["full_eigensubgroup_heads"].items()} == eigenspaces
        failed = {chi for chi in set(labels)
                  if rank(v for other, values in eigenspaces.items() if other != chi for v in values) < 4}
        assert failed == {row["deleted_character"] for row in record["failures"]}
        for row in record["failures"]:
            target = row["deleted_character"]
            functional = row["annihilating_functional"]
            assert 0 < functional < 16
            remaining = [v for other, values in eigenspaces.items() if other != target for v in values]
            assert rank(remaining) == row["remaining_head_rank"]
            assert all((functional & v).bit_count() % 2 == 0 for v in remaining)
        assert record["deletion_condition_passes"] == (not failed)
        if not failed:
            assert e == 1
            survivors += 1
    assert len(seen) == data["cases"] == 3*len(proper) == 198
    assert survivors == data["deletion_survivors"] == 13
    assert data["rank32_elementary_d4_excluded"] is False
    return len(seen), survivors


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = json.loads((ROOT / "results/round7_glue.json").read_text())
    for name, digest in (result["input_sha256"] | result["certificate_sha256"]).items():
        assert sha(ROOT / name) == digest, name
    shared = verify_shared()
    templates, gauss_count = verify_templates()
    records, histogram, block_checks = verify_patterns(shared, templates)
    small_cases, small_survivors = verify_small_glue()
    total = 0
    by_b = {}
    for b in range(21, 5, -1):
        batch = json.loads((OUT / ("batch_b"+str(b)+".json")).read_text())
        expected = {i for i, x in enumerate(records) if len(x["ranks"]) >= b}
        assert {x["pattern_id"] for x in batch["records"]} == expected
        assert len(batch["records"]) == len(expected) == batch["pattern_count"]
        assert batch["b"] == b and batch["target_k"] == 21-b
        for entry in batch["records"]:
            characters = entry["character_labels"]
            h = len(records[entry["pattern_id"]]["ranks"])
            assert len(characters) == len(set(characters)) == h
            assert all(0 < x < 2**b for x in characters) and rank(characters) == b
            # Sign action is trivial on each 2-elementary discriminant factor.
            # Shared certificate checks every individual root reflection.
        by_b[b] = len(expected)
        total += len(expected)
        print("independently verified b", b, "pairs", len(expected), flush=True)
    assert total == result["pattern_image_rank_pairs"] == 43230
    assert {int(k): v for k, v in result["glue_rank_histogram"].items()} == histogram
    semispin = json.loads((OUT / "semispin_exclusion.json").read_text())
    assert len(semispin["center_omitting_cases"]) == 13
    assert semispin["center_containing_rank_upper"] == 5*64//16 == 20
    for row in semispin["center_omitting_cases"]:
        s, epsilon = row["s"], row["epsilon"]
        d = 2**(s+epsilon)
        n = 64//d
        dim = {1: 5*n//16, 2: n//2, 4: n-1}.get(d, n)
        assert d == row["irreducible_dimension"] and 64 % d == 0
        assert n == row["code_length"] and dim == row["code_dimension_upper"]
        assert 2*s+epsilon+dim-1 == row["rank_upper"] <= 20
    assert result["rank32_settled"] is False and result["all_realizations_classified"] is False
    output = {"status": "passed", "python": sys.executable,
              "rank_multisets_with_verified_lattice_witnesses": len(records),
              "pattern_image_rank_pairs_verified": total, "component_templates_verified": len(templates),
              "local_discriminant_gauss_sum_elements": gauss_count,
              "small_glue_cases_independently_enumerated": small_cases,
              "small_glue_deletion_survivors": small_survivors,
              "non_elementary_d4_excluded_at_c32": True,
              "elementary_d4_excluded_at_c32": False,
              "primitive_component_checks": block_checks, "batch_counts": by_b,
              "glue_generator_rank_histogram": dict(sorted(histogram.items())),
              "all_realizations_classified": False, "rank32_settled": False,
              "semispin_full_action_exclusion": "inherited theorem; all 13 numerical cases independently checked",
              "result_sha256": {name: sha(ROOT / "results" / name)
                                for name in ["round7_glue.json", "round7_small_glue.json"]},
              "certificate_sha256": result["certificate_sha256"]}
    (ROOT / "results/round7_verification.json").write_text(json.dumps(output, indent=2)+"\n")
    print(json.dumps({k: v for k, v in output.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
