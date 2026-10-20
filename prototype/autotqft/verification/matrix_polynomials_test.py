"""Complete independent matrix polynomials, original-data and mutation controls."""

import copy
from collections import Counter
from itertools import permutations, product, zip_longest
from pathlib import Path

from autotqft.completion import pentagon as PENTAGON
from autotqft.evidence import exact_json as CI
from autotqft.verification import matrix_polynomials as MFA


def rejects(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid matrix polynomial problem accepted: " + label)


def retained_mathematics():
    """Extract mathematical expectations from the unchanged historical fixture.

    This is a test vector, not a current reader for the retired artifact
    protocol. Its declarations, IDs and registry digest carry no authority.
    """
    path = Path(__file__).resolve().parents[2] / "fixtures" / (
        "matrix_fusion_scheme_a4.artifact.proposal.json")
    original = CI.loads_canonical_document(path.read_bytes().rstrip(b"\n"))
    source = copy.deepcopy(original["source_scheme"])
    for key in ("schema", "rules", "coordinate_list_sha256"):
        source.pop(key)
    for family in source["equation_families"]:
        family.pop("polynomial_list_sha256")
        family.pop("descriptor_list_sha256")
    gauge = {key: copy.deepcopy(original["gauge_action"][key]) for key in (
        "full_product_gl_factors", "strict_unit_variable_factors",
        "strict_unit_fixed_identity_factors", "associator_action_blocks")}
    return {"based_ring": original["based_ring"]["canonical_identity"]["payload"],
            "source_scheme": source, "gauge_action": gauge}


def _strict_unit_identities(ring):
    """Every unit-containing A4 predicate is zero with all other F entries free."""
    labels, unit = ring["labels"], ring["unit"]
    fusion = {tuple(row[:3]): row[3] for row in ring["N"]}
    coordinates = MFA._coordinate_data(
        labels, unit, fusion, MFA._associator_blocks(labels, unit, fusion))
    f_value = MFA._f_accessor(labels, unit, fusion, {
        key: MFA._var(index) for index, key in enumerate(coordinates["fkeys"], 1)})
    counts = Counter()
    for a, b, c, d, e, f in product(labels, repeat=6):
        mask = sum(1 << i for i, label in enumerate((a, b, c, d)) if label == unit)
        if not mask:
            continue
        for g, k, ell in product(labels, repeat=3):
            ranges = [range(1, fusion.get(edge, 0) + 1) for edge in (
                (a, b, f), (f, c, g), (g, d, e),
                (c, d, ell), (b, ell, k), (a, k, e))]
            for indices in product(*ranges):
                coordinate = (a, b, c, d, e, f, g, k, ell, *indices)
                assert not MFA._pentagon_residual(labels, fusion, f_value, coordinate), coordinate
                counts[mask] += 1
    assert set(counts) == set(range(1, 16))
    assert max(fusion.values()) == 2
    return counts


def _cartesian_coordinates(labels, fusion):
    """Independent full-coordinate oracle; no production support/path joins."""
    for a, b, c, d, e, f in product(labels, repeat=6):
        if not fusion.get((a, b, f), 0):
            continue
        for g, k, ell in product(labels, repeat=3):
            sizes = [fusion.get(edge, 0) for edge in (
                (a, b, f), (f, c, g), (g, d, e),
                (c, d, ell), (b, ell, k), (a, k, e))]
            if all(sizes):
                for indices in product(*(range(1, n + 1) for n in sizes)):
                    yield (a, b, c, d, e, f, g, k, ell, *indices)


def _path_join_controls(ring):
    controls = [(ring["labels"], {tuple(row[:3]): row[3] for row in ring["N"]})]
    for order in (1, 2, 5):
        group = list(range(order))
        fusion = {(a, b, (a + b) % order): 1 for a, b in product(group, repeat=2)}
        controls.append((group, fusion))
    # A rank-five, multiplicity-three near-group tensor exercises every index.
    group, x = list(range(4)), "x"
    fusion = {(a, b, (a + b) % 4): 1 for a, b in product(group, repeat=2)}
    fusion.update({(a, x, x): 1 for a in group})
    fusion.update({(x, a, x): 1 for a in group})
    fusion.update({(x, x, a): 1 for a in group})
    fusion[x, x, x] = 3
    controls.append(([x, *reversed(group)], fusion))
    # Pointed S3 prevents an accidental commutative-fusion assumption.
    group = list(permutations(range(3)))
    controls.append((group, {(a, b, tuple(a[b[i]] for i in range(3))): 1
                              for a, b in product(group, repeat=2)}))
    total = 0
    for labels, fusion in controls:
        count = 0
        for expected, actual in zip_longest(_cartesian_coordinates(labels, fusion),
                                           PENTAGON.pentagon_coordinates(labels, fusion)):
            assert actual == expected, (labels, expected, actual)
            count += 1
        assert count > 0
        total += count
    print("MATRIX PATH JOIN PASS:", len(controls), "complete ordered tensors;", total,
          "predicates, including units, noncommutative fusion and multiplicity three", flush=True)


def main():
    check_fusion_encoding()
    expected = retained_mathematics()
    ring = expected["based_ring"]
    rebuilt = MFA.reconstruct(ring["labels"], ring["unit"], ring["N"])
    assert CI.canonical_bytes(rebuilt) == CI.canonical_bytes(expected)
    assert MFA.check_reconstruction(rebuilt) == rebuilt
    source, gauge = rebuilt["source_scheme"], rebuilt["gauge_action"]
    assert len(source["coordinates"]) == 249
    assert source["complete_equation_count"] == 1461
    assert [family["count"] for family in source["equation_families"]] == [1250, 208, 3, 0]
    assert len(gauge["full_product_gl_factors"]) == 19
    assert len(gauge["strict_unit_variable_factors"]) == 12
    assert len(gauge["strict_unit_fixed_identity_factors"]) == 7
    assert len(source["associator_blocks"]) == 48
    _path_join_controls(ring)
    unit_counts = _strict_unit_identities(ring)

    rename = {"1": "vacuum", "2": "x", "3": "y", "4": "z"}
    rows = [[rename[a], rename[b], rename[c], n] for a,b,c,n in reversed(ring["N"])]
    relabeled = MFA.reconstruct(["z", "vacuum", "y", "x"], "vacuum", rows)
    assert CI.canonical_bytes(relabeled) == CI.canonical_bytes(expected)
    assert _strict_unit_identities(dict(
        labels=["z", "vacuum", "y", "x"], unit="vacuum", N=rows)) == unit_counts
    print("independent matrix strict-unit polynomials: PASS", sum(unit_counts.values()),
          "complete predicates; all 15 unit-position masks; arbitrary nonunit F", flush=True)

    vec = MFA.reconstruct(["u"], "u", [["u", "u", "u", 1]])
    assert vec["source_scheme"]["complete_equation_count"] == 1
    assert vec["source_scheme"]["coordinates"] == [{"kind": "zero_coordinate_anchor"}]
    assert MFA.check_reconstruction(vec) == vec
    for labels, unit, fusion in (([], "u", []), (["u"], "u", [["u","u","u", True]]),
                                (["u"], "u", [["u","u","u", 2]])):
        rejects(lambda: MFA.reconstruct(labels, unit, fusion), "invalid based ring")

    # Reconstruct from N, so rebinding metadata cannot excuse a changed equation,
    # coordinate, inverse, bubble, path, group factor or original ring.
    mutations = []
    for key in ("coordinates", "associator_blocks"):
        value = copy.deepcopy(expected)
        value["source_scheme"][key].pop()
        mutations.append((key, value))
    for i in range(3):
        value = copy.deepcopy(expected)
        value["source_scheme"]["equation_families"][i]["polynomials"].pop()
        mutations.append(("incomplete equation family " + str(i), value))
    value = copy.deepcopy(expected)
    value["source_scheme"]["equation_families"][0]["polynomials"][0]["terms"][0]["coefficient"][0] += 1
    mutations.append(("changed coefficient", value))
    for key in gauge:
        value = copy.deepcopy(expected)
        value["gauge_action"][key].pop()
        mutations.append(("incomplete " + key, value))
    value = copy.deepcopy(expected)
    value["gauge_action"]["full_product_gl_factors"][0:2] = reversed(
        value["gauge_action"]["full_product_gl_factors"][0:2])
    mutations.append(("reordered factors", value))
    for key, item in (("product_authority", True), ("orbit_count", 2)):
        value = copy.deepcopy(expected)
        value[key] = item
        mutations.append(("additional nonmathematical claim", value))
    value = copy.deepcopy(expected)
    value["based_ring"]["rank"] = 5
    mutations.append(("changed ring metadata", value))
    value = copy.deepcopy(expected)
    value["source_scheme"]["complete_equation_count"] = True
    mutations.append(("Boolean count", value))
    for label, value in mutations:
        rejects(lambda: MFA.check_reconstruction(value), label)
    for value in (None, {}, {"based_ring": {}}, []):
        rejects(lambda: MFA.check_reconstruction(value), "malformed problem")
    print("MATRIX POLYNOMIAL TEST PASS: independent full polynomial/action reconstruction;",
          len(mutations), "complete mathematical/claim mutations", flush=True)


def check_fusion_encoding():
    labels, unit = ["1", "x"], "1"
    rows = [["1", "1", "1", 1], ["1", "x", "x", 1],
            ["x", "1", "x", 1], ["x", "x", "1", 1]]
    expected = MFA.reconstruct(labels, unit, rows)
    dense = list(reversed(rows)) + [["1", "1", "x", 0]]
    assert MFA.reconstruct(labels, unit, dense) == expected
    for bad in (dense + [dense[-1]], rows + [["unknown", "1", "x", 0]],
                rows + [["1", "1", "x", -1]], rows + [["1", "1", "x", False]]):
        rejects(lambda: MFA.reconstruct(labels, unit, bad), "invalid zero-N coordinate")
    print("MATRIX_POLYNOMIAL_N_ENCODING_PASS", flush=True)


if __name__ == "__main__":
    main()
