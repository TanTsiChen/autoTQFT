"""Exact lattice-existence certificates for every round-six rank multiset.

These are existential witnesses on D32+, NOT a classification of all lattices
having those ranks. All witnesses are excluded at the action stage by the
inherited full semispin theorem. Other realizations remain unresolved.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
                           bits, dplus_basis, integral, matrix_json)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"
ALL = (1 << 32) - 1


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def tracked_basis(vectors):
    pivots = {}
    for index, word in enumerate(vectors):
        track = 1 << index
        while word:
            pivot = word.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (word, track)
                break
            row, coefficients = pivots[pivot]
            word ^= row
            track ^= coefficients
        else:
            raise AssertionError("basis is dependent")
    return pivots


def coordinates(word, pivots):
    answer = 0
    while word:
        pivot = word.bit_length() - 1
        row, track = pivots[pivot]
        word ^= row
        answer ^= track
    return answer


def code_basis():
    # Even unions of 16 root-pairs, together with one root from every pair.
    return [3 ^ (3 << (2*j)) for j in range(1, 16)] + [sum(1 << (2*j) for j in range(16))]


@lru_cache(None)
def component(n, parity):
    full_pairs = [3 << j for j in range(n-1) if (j+parity) % 2 == 0]
    local_code = [full_pairs[0] ^ word for word in full_pairs[1:]] if full_pairs else []
    local_code = list(binary_basis(local_code))
    f = len(full_pairs)
    s = n - 2*f
    a = s + (2 if f else 0)
    assert a > 0 and len(local_code) == max(f-1, 0)
    orthogonal = binary_kernel(local_code, n)
    extension = list(local_code)
    quotient = []
    for word in orthogonal:
        if len(binary_basis(extension + [word])) > len(extension):
            extension.append(word)
            quotient.append(word)
    assert len(quotient) == a
    reduction = tracked_basis(extension)
    T = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(n), *(bits(x, n) for x in local_code))) / 2
    G = 2*T.T*T
    assert integral(G) and all(G[j, j] % 2 == 0 for j in range(n))
    assert G.det() == 2**a and integral(2*G.inv())
    _, diagonal = G.LDLdecomposition(hermitian=False)
    assert all(diagonal[j, j] > 0 for j in range(n))
    smith = smith_normal_form(G, domain=sp.ZZ)
    assert [abs(int(smith[j, j])) for j in range(n)] == [1]*(n-a) + [2]*a
    record = {"rank": n, "start_parity": parity, "full_pairs": f, "single_roots": s,
              "local_code_basis": local_code, "disc_dimension": a,
              "disc_basis_representatives": quotient,
              "disc_q_numerators_mod4": [x.bit_count() % 4 for x in quotient],
              "disc_b_numerators_mod2": [[(x & y).bit_count() % 2 for y in quotient] for x in quotient],
              "basis_in_root_coordinates": matrix_json(T), "gram": matrix_json(G),
              "determinant": 2**a, "smith_diagonal": [1]*(n-a) + [2]*a,
              "isometry_type": ("D_"+str(2*f) if f else "0") + "+A1^"+str(s)}
    return record, reduction


def pattern_certificate(index, ranks):
    start = 0
    blocks = []
    offset = 0
    local_dimensions = 0
    for n in ranks:
        record, reduction = component(n, start % 2)
        blocks.append((start, n, record, reduction, offset))
        # No block meets all 16 root-pairs, so no spinor codeword is local.
        assert len({j//2 for j in range(start, start+n)}) < 16
        start += n
        offset += record["disc_dimension"]
        local_dimensions += len(record["local_code_basis"])
    assert start == 32
    images = []
    for word in code_basis():
        image = 0
        for start, n, record, reduction, shift in blocks:
            local = (word >> start) & ((1 << n)-1)
            assert all((local & c).bit_count() % 2 == 0 for c in record["local_code_basis"])
            image |= (coordinates(local, reduction) >> len(record["local_code_basis"])) << shift
        images.append(image)
    glue = list(binary_basis(images))
    d = 16 - local_dimensions
    assert len(glue) == d and offset == 2*d and d >= 4
    # q values are wt/4 in Q/Z; b values are intersections/2 in Q/Z.
    def representative(word, block):
        _, _, record, _, shift = block
        value = 0
        for j, vector in enumerate(record["disc_basis_representatives"]):
            if word >> (shift+j) & 1:
                value ^= vector
        return value
    for u in glue:
        assert sum(representative(u, block).bit_count() for block in blocks) % 4 == 0
        for v in glue:
            assert sum((representative(u, block) & representative(v, block)).bit_count() for block in blocks) % 2 == 0
    for _, _, record, _, shift in blocks:
        coordinate = ((1 << record["disc_dimension"])-1) << shift
        assert len(binary_basis(word & ~coordinate for word in glue)) == d
        assert len(binary_basis((word & coordinate) >> shift for word in glue)) == record["disc_dimension"]
    return {"pattern_id": index, "ranks": ranks, "characters": len(ranks),
            "component_templates": [str(n)+":"+str(start % 2) for start, n, _, _, _ in blocks],
            "disc_dimension": offset, "glue_generator_rank": d,
            "glue_log_order": d, "glue_basis_in_disc": glue,
            "global_code_images_in_disc": images,
            "image_ranks_certified": list(range(6, min(len(ranks), 21)+1)),
            "lattice_existence": "CERTIFIED on D32+",
            "complete_action_on_witness": "EXCLUDED by inherited full semispin theorem",
            "other_lattice_realizations": "UNRESOLVED"}


def shared_lattice():
    C = code_basis()
    assert len(binary_basis(C)) == 16
    assert all(x.bit_count() % 4 == 0 for x in C)
    assert all((x & y).bit_count() % 2 == 0 for x in C for y in C)
    T = hermite_normal_form(sp.Matrix.hstack(2*sp.eye(32), *(bits(x, 32) for x in C))) / 2
    G = 2*T.T*T
    assert_even_unimodular(G)
    roots = sp.diag(*([sp.Matrix([[1, 1], [1, -1]])]*16))
    standard = dplus_basis(32)
    transition = standard.inv()*roots*T
    assert integral(transition) and abs(transition.det()) == 1
    reflection_matrices = []
    inverse = T.inv()
    for j in range(32):
        S = sp.eye(32) - 2*inverse[:, j]*T[j, :]
        assert integral(S) and S*S == sp.eye(32) and S.T*G*S == G
        reflection_matrices.append(matrix_json(S))
    return {"c": 32, "model": "D32+", "code_basis": C,
            "basis_in_root_coordinates": matrix_json(T), "gram": matrix_json(G),
            "transition_to_standard_D32plus_basis": matrix_json(transition),
            "individual_root_reflections": reflection_matrices,
            "all_coordinate_signs_preserve_lattice": True,
            "no_proper_unimodular_summands_proof": "connected full-rank D32 root system"}


def labels(h, b):
    answer = [1 << j for j in range(b)]
    next_word = 1
    while len(answer) < h:
        if next_word not in answer:
            answer.append(next_word)
        next_word += 1
    assert len(set(answer)) == h and len(binary_basis(answer)) == b
    return answer


def semispin_bound():
    records = []
    N = 64
    for epsilon in [0, 1]:
        for s in range(7-epsilon):
            d = 2**(s+epsilon)
            length = N//d
            if d == 1:
                dimension = 5*length//16
                reason = "triply even: 16 dim(C) <= 5 length (inherited Liu bound)"
            elif d == 2:
                dimension = length//2
                reason = "doubly even self-orthogonal"
            elif d == 4:
                dimension = length-1
                reason = "even-weight code"
            else:
                dimension = length
                reason = "ambient dimension"
            upper = 2*s + epsilon + dimension - 1
            assert upper <= 20
            records.append({"s": s, "epsilon": epsilon, "irreducible_dimension": d,
                            "code_length": length, "code_dimension_upper": dimension,
                            "code_bound": reason, "rank_upper": upper})
    return {"theorem_dependency": "inputs/K10_REPORT.tex: full HSpin theorem and Statement S",
            "center_containing_rank_upper": 20, "center_omitting_cases": records,
            "rank_21_possible_on_D32plus": False,
            "scope": "all full actions on this witness lattice, NOT all realizations of a rank pattern"}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    source = ROOT / "results/round6_patterns.json"
    patterns = json.loads(source.read_text())["rank_multisets"]
    assert len(patterns) == 7518
    write(OUT / "shared_lattice.json", shared_lattice())
    write(OUT / "semispin_exclusion.json", semispin_bound())
    certificates = {}
    batch_records = []
    for b in range(21, 5, -1):
        batch = []
        for index, ranks in enumerate(patterns):
            if len(ranks) < b:
                continue
            if index not in certificates:
                certificates[index] = pattern_certificate(index, ranks)
            batch.append({"pattern_id": index, "character_labels": labels(len(ranks), b)})
        record = {"b": b, "target_r": 21, "target_k": 21-b,
                  "pattern_count": len(batch), "lattice_witnesses": len(batch),
                  "witness_actions_excluded_by_semispin": len(batch),
                  "all_realizations_decided": 0, "records": batch}
        path = OUT / ("batch_b"+str(b)+".json")
        write(path, record)
        batch_records.append({key: value for key, value in record.items() if key != "records"} |
                             {"file": str(path.relative_to(ROOT)), "sha256": sha(path)})
        write(OUT / "progress.json", {"last_completed_b": b,
              "distinct_patterns_with_witnesses": len(certificates),
              "pattern_image_rank_pairs_processed": sum(x["pattern_count"] for x in batch_records),
              "batches": batch_records, "rank32_settled": False})
        print("b", b, "patterns", len(batch), "distinct certified", len(certificates), flush=True)
    ordered = [certificates[i] for i in range(len(patterns))]
    write(OUT / "patterns.json", ordered)
    keys = sorted({key for record in ordered for key in record["component_templates"]})
    templates = {key: component(*map(int, key.split(":")))[0] for key in keys}
    write(OUT / "component_templates.json", templates)
    result = {"status": "all rank multisets have certified lattice/glue witnesses; full action classification OPEN",
              "python": sys.executable, "rank_multisets": len(ordered),
              "pattern_image_rank_pairs": sum(x["pattern_count"] for x in batch_records),
              "component_templates": len(templates),
              "glue_rank_histogram": dict(sorted(Counter(x["glue_generator_rank"] for x in ordered).items())),
              "batches": batch_records, "lattice_existence_decided": len(ordered),
              "rank_multisets_excluded_by_lattice_nonexistence": 0,
              "complete_rank21_actions_constructed": 0, "all_realizations_classified": False,
              "rank32_settled": False, "first_open_lattice_rank": 32,
              "input_sha256": {str(source.relative_to(ROOT)): sha(source),
                               "inputs/K10_REPORT.tex": sha(ROOT / "inputs/K10_REPORT.tex")},
              "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))}}
    write(ROOT / "results/round7_glue.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ["certificate_sha256", "batches"]}, indent=2))


if __name__ == "__main__":
    main()
