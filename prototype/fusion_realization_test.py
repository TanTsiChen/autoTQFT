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


def main():
    fusion = FR.drinfeld_double_s3_fusion()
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

    d11 = FR.dihedral_11_fusion()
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
