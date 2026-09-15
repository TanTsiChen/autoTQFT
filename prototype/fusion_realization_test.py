"""Regression tests for constructive fusion-category realization evidence."""
import copy
import json
import os
import tempfile

import fusion_realization as FR


def _multiplicities(fusion, left, right):
    return {
        simple: fusion[(left, right, simple)]
        for simple in FR._SIMPLES
        if fusion[(left, right, simple)]
    }


def _dihedral_complete_controls():
    import solver_verifier_causal_product_modular_projection_independent as P
    for n in (3, 4, 5, 6, 7, 8, 9, 11):
        events = []
        spec = FR.REP.dihedral(n, stage_observer=lambda *row: events.append(row))
        assert len(spec["labels"]) == ((n+3)//2 if n % 2 else n//2+3)
        n_events = []
        dense = FR.REP.dihedral_fusion(n, stage_observer=lambda *row: n_events.append(row))
        sparse = {(a,b,c): m for a,b,c,m in spec["N"]}
        assert all(sparse.get(key, 0) == value for key, value in dense.items())
        assert n_events[0] == ("CHARACTER_PRODUCTS", 0, len(spec["labels"])**2)
        assert n_events[-1] == ("CHARACTER_PRODUCTS", len(spec["labels"])**2, len(spec["labels"])**2)
        assert {phase for phase, _, _ in events} == {"INTERTWINERS", "ASSOCIATOR_ROWS", "BRAIDING_PAIRS"}
        for phase in {row[0] for row in events}:
            rows = [row for row in events if row[0] == phase]
            assert rows[0][1] == 0 and rows[-1][1] == rows[-1][2]
        try:
            P.project(spec)
        except P.IndependentProductModularProjectionInapplicable as exc:
            assert str(exc) == "valid braided category has nontrivial Müger centre"
        else:
            raise AssertionError("symmetric Rep(D_n) was called modular")
        for table in ("F", "R"):
            bad = copy.deepcopy(spec)
            key = next(key for key,value in bad[table].items() if value["rat"][0])
            bad[table][key] = {"rat": [0, 1]}
            try:
                P.project(bad)
            except P.IndependentProductModularProjectionRejected:
                pass
            else:
                raise AssertionError("bad dihedral " + table + " was accepted")
    def broken_observer(*_row):
        raise RuntimeError("injected observation failure")
    assert FR.REP.dihedral(3, stage_observer=broken_observer) == FR.REP.dihedral(3)
    for n in (True, False, None, 2, 1, 0, -3, 3.0, "3"):
        try:
            FR.REP.dihedral(n)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid dihedral order was accepted")


def _double_complete_controls():
    import solver_verifier_causal_product_modular_projection_independent as P
    n_events = []
    dense = FR.REP.double_s3_fusion(stage_observer=lambda *row: n_events.append(row))
    assert n_events[0] == ("CHARACTER_PRODUCTS", 0, 64) and n_events[-1] == ("CHARACTER_PRODUCTS", 64, 64)
    for labels in (("A", "B", "C"), ("A", "B", "C", "F", "G", "H"), tuple("ABCDEFGH")):
        events = []
        spec = FR.REP.double_s3(labels, stage_observer=lambda *row: events.append(row))
        sparse = {(a,b,c): m for a,b,c,m in spec["N"]}
        assert all(sparse.get((a,b,c), 0) == dense[a,b,c] for a in labels for b in labels for c in labels)
        for phase in ("INTERTWINERS", "ASSOCIATOR_ROWS", "BRAIDING_PAIRS"):
            rows = [row for row in events if row[0] == phase]
            assert rows[0][1] == 0 and rows[-1][1] == rows[-1][2]
        try:
            P.project(spec)
        except P.IndependentProductModularProjectionInapplicable as exc:
            assert len(labels) < 8 and str(exc) == "valid braided category has nontrivial Müger centre"
        else:
            assert len(labels) == 8
        for table in ("F", "R"):
            bad = copy.deepcopy(spec)
            key = next(k for k, v in bad[table].items() if v != {"rat": [0, 1]})
            bad[table][key] = {"rat": [0, 1]}
            try:
                P.project(bad)
            except P.IndependentProductModularProjectionRejected:
                pass
            else:
                raise AssertionError("bad double S3 " + table + " was accepted")
    def broken_observer(*_row):
        raise RuntimeError("injected observation failure")
    labels = ("A", "B", "C")
    assert FR.REP.double_s3_fusion(stage_observer=broken_observer) == dense
    assert FR.REP.double_s3(labels, stage_observer=broken_observer) == FR.REP.double_s3(labels)
    for labels in (True, "ABC", [], ["B", "A"], ["A", "AB"], ["A", "C"], ["A", "B", "B"]):
        try:
            FR.REP.double_s3(labels)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid or nonclosed double S3 subset was accepted")


def main():
    _dihedral_complete_controls()
    _double_complete_controls()
    fusion = FR.REP.double_s3_fusion()
    # Full published D(S3) fusion table (Cui--Hong--Wang, Quantum
    # Information Processing 14 (2015), Table 2).  The implementation does
    # not consume this table; matching all 64 products is an independent
    # regression for the character construction and tensor decomposition.
    published_rows = [
        ["A", "B", "C", "D", "E", "F", "G", "H"],
        ["B", "A", "C", "E", "D", "F", "G", "H"],
        ["C", "C", "A+B+C", "D+E", "D+E", "G+H", "F+H", "F+G"],
        ["D", "E", "D+E", "A+C+F+G+H", "B+C+F+G+H",
         "D+E", "D+E", "D+E"],
        ["E", "D", "D+E", "B+C+F+G+H", "A+C+F+G+H",
         "D+E", "D+E", "D+E"],
        ["F", "F", "G+H", "D+E", "D+E", "A+B+F", "C+H", "C+G"],
        ["G", "G", "F+H", "D+E", "D+E", "C+H", "A+B+G", "C+F"],
        ["H", "H", "F+G", "D+E", "D+E", "C+G", "C+F", "A+B+H"],
    ]
    for left, row in zip(FR._SIMPLES, published_rows):
        for right, product in zip(FR._SIMPLES, row):
            expected = {simple: 1 for simple in product.split("+")}
            assert _multiplicities(fusion, left, right) == expected

    path = os.path.join(
        os.path.dirname(__file__),
        "fixtures",
        "fusion_category",
        "r6_015_ds3_subcategory.json",
    )
    doc = json.load(open(path))
    result = FR.verify_realization(doc)
    assert result["outcome"] == "PROVED"
    assert all(result["checks"].values())

    kb_object = os.path.join(
        os.path.dirname(__file__), "..", "kb", "objects",
        "NOCAT__R6_015.json")
    with tempfile.TemporaryDirectory() as td:
        generated = os.path.join(td, "r6_015.json")
        FR.write_r6_015_fixture(kb_object, generated)
        assert open(generated, "rb").read() == open(path, "rb").read()

    tampered = copy.deepcopy(doc)
    tampered["N"] = tampered["N"][:-1]
    try:
        FR.verify_realization(tampered)
    except ValueError as exc:
        assert "differs" in str(exc)
    else:
        raise AssertionError("tampered realization fusion tensor was accepted")

    nonclosed = copy.deepcopy(doc)
    nonclosed["construction"]["simple_map"]["6"] = "D"
    try:
        FR.verify_realization(nonclosed)
    except ValueError as exc:
        assert "tensor closed" in str(exc) or "differs" in str(exc)
    else:
        raise AssertionError("non-closed Drinfeld-double subset was accepted")

    d11 = FR.REP.dihedral_fusion(11)
    d11_simples = FR._D11_SIMPLES

    def normalized(k):
        k %= 11
        return min(k, 11 - k)

    def expected_d11(left, right):
        if left == "A":
            return {right: 1}
        if right == "A":
            return {left: 1}
        if left == "B" and right == "B":
            return {"A": 1}
        if left == "B":
            return {right: 1}
        if right == "B":
            return {left: 1}
        i, j = int(left[1:]), int(right[1:])
        if i == j:
            return {
                "A": 1,
                "B": 1,
                "V%d" % normalized(2 * i): 1,
            }
        return {
            "V%d" % normalized(i + j): 1,
            "V%d" % normalized(i - j): 1,
        }

    for left in d11_simples:
        for right in d11_simples:
            actual = {
                simple: d11[(left, right, simple)]
                for simple in d11_simples
                if d11[(left, right, simple)]
            }
            assert actual == expected_d11(left, right)

    d11_path = os.path.join(
        os.path.dirname(__file__),
        "fixtures",
        "fusion_category",
        "r7_016_d11_rep.json",
    )
    d11_doc = json.load(open(d11_path))
    d11_result = FR.verify_realization(d11_doc)
    assert d11_result["outcome"] == "PROVED"
    assert all(d11_result["checks"].values())
    r7_kb_object = os.path.join(
        os.path.dirname(__file__), "..", "kb", "objects",
        "NOCAT__R7_016.json")
    assert FR.r7_016_document(r7_kb_object) == d11_doc

    d11_tampered = copy.deepcopy(d11_doc)
    d11_tampered["construction"]["simple_map"]["7"] = "V5"
    try:
        FR.verify_realization(d11_tampered)
    except ValueError as exc:
        assert "injective" in str(exc) or "differs" in str(exc)
    else:
        raise AssertionError("tampered D_11 realization was accepted")
    print("fusion_realization_test: exact D(S3)/D_11 constructions and negatives pass")


if __name__ == "__main__":
    main()
