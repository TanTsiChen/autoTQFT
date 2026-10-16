"""Independent arithmetic, group-enumeration, and artifact audit for A13.

All tests must be run in <local-python-env>. The two-factor group is enumerated
directly, independently of the homomorphism fiber-product identity.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import re
import sys

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def direct_fiber_square():
    """Compute Z1 and Z2 of the actual group G_2, of order 800.

    Enumerate conjugacy classes. In each centralizer J, count every
    commutator, with histogram c. Then c(1)/|J| is its class number,
    and sum_x c(x)c(x^-1)/|J| is its genus-two contribution.
    No irreducible character degrees or fiber-power formulas are used.
    """
    elements = [(a, b, c, d) for a, b, c, d in product(range(20), range(2), range(20), range(2))
                if a % 2 == c % 2]
    index = {x: i for i, x in enumerate(elements)}
    assert len(elements) == 800
    identity = index[(0, 0, 0, 0)]
    table = [[index[((a+(-1)**b*e) % 20, (b+f) % 2,
                     (c+(-1)**d*g) % 20, (d+h) % 2)]
              for e, f, g, h in elements] for a, b, c, d in elements]
    inverses = [index[((-(-1)**b*a) % 20, b, (-(-1)**d*c) % 20, d)]
                for a, b, c, d in elements]
    remaining = set(range(800))
    classes = []
    while remaining:
        z = min(remaining)
        conjugacy_class = {table[table[x][z]][inverses[x]] for x in range(800)}
        assert conjugacy_class <= remaining
        remaining -= conjugacy_class
        classes.append((z, conjugacy_class))
    rank = Fraction(0)
    z2 = Fraction(0)
    rows = []
    cache = {}
    for z, conjugacy_class in classes:
        centralizer = tuple(x for x in range(800) if table[x][z] == table[z][x])
        assert len(centralizer)*len(conjugacy_class) == 800
        if centralizer not in cache:
            commutators = Counter()
            for x in centralizer:
                tx = table[x]
                ix = inverses[x]
                for y in centralizer:
                    commutators[table[table[tx[y]][ix]][inverses[y]]] += 1
            assert sum(commutators.values()) == len(centralizer)**2
            k_j = Fraction(commutators[identity], len(centralizer))
            z2_j = Fraction(sum(c*commutators[inverses[x]] for x, c in commutators.items()),
                            len(centralizer))
            assert k_j.denominator == z2_j.denominator == 1
            cache[centralizer] = (int(k_j), int(z2_j), commutators)
        k_j, z2_j, commutators = cache[centralizer]
        rank += k_j
        z2 += z2_j
        rows.append({"representative": list(elements[z]), "class_size": len(conjugacy_class),
                     "centralizer_order": len(centralizer), "centralizer_class_number": k_j,
                     "Z2_contribution": z2_j,
                     "commutator_histogram": [{"element": list(elements[x]), "count": c}
                                               for x, c in sorted(commutators.items())]})
    expected_rank = (64**2+7*52**2)//2
    expected_z2 = (8128**2+15*6400**2+16*5008**2)//2
    assert rank == expected_rank and z2 == expected_z2
    return {"group_order": 800, "method": "Direct conjugacy classes and centralizer commutator counts",
            "group_class_number": len(classes), "distinct_centralizers": len(cache),
            "rank_double": int(rank), "Z2_double": int(z2), "classes": rows}


def document_checks():
    tex = (ROOT/"A13_PROOF_OR_KILL.tex").read_text()
    stack = []
    for kind, name in re.findall(r"\\(begin|end)\{([^}]+)\}", tex):
        if kind == "begin":
            stack.append(name)
        else:
            assert stack and stack.pop() == name, (kind, name)
    assert not stack
    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    refs = re.findall(r"\\(?:eqref|ref)\{([^}]+)\}", tex)
    assert len(labels) == len(set(labels))
    assert set(refs) <= set(labels)
    depth = 0
    for token in re.finditer(r"(?<!\\)[{}]", tex):
        depth += 1 if token.group() == "{" else -1
        assert depth >= 0
    assert depth == 0
    assert "15\\cdot1600^{25}" in tex
    assert "16\\cdot1252^{25}" in tex
    assert "7\\cdot1651^{25}" in tex
    response = (ROOT/"FINAL_RESPONSE.txt").read_text()
    assert len(response) < 3500
    return {"balanced_environments": True, "balanced_braces": True,
            "references_resolve": True, "response_characters": len(response),
            "pdf_compilation": "not claimed", "lean_verification": "not claimed"}


def main():
    certificate = json.loads((ROOT/"results/fiber_double_certificate.json").read_text())
    expected_counts = {
        1: {"zero": 2*160+8*100+10*16,
            "surface_nonzero_z_zero": 2*120+8*100,
            "z_one": 10*100+10*4},
        2: {"zero": 2*(160**2+4*60**2)+8*10**4+10*4**4,
            "surface_nonzero_z_zero": 2*(160*120+4*60*20)+8*10**4,
            "z_one": 10*10**4+10*2**4},
    }
    assert 120**2+4*20**2+5*40**2 == 160*120+4*60*20 == 24000
    for genus in (1, 2):
        records = certificate["seed_counts"][str(genus)]["records"]
        assert len(records) == 2**(2*genus+1)
        assert len({tuple(row["quotient_bits"]) for row in records}) == len(records)
        for row in records:
            bits = row["quotient_bits"]
            key = "z_one" if bits[-1] else ("surface_nonzero_z_zero" if any(bits[:-1]) else "zero")
            assert row["hom_count"] == expected_counts[genus][key]
            assert row["hom_count"] == 20*row["hom_count_divided_by_H_order"]
    for row in certificate["family_prefix"]:
        k = row["k"]
        values = ((64**k+7*52**k)//2, (8128**k+15*6400**k+16*5008**k)//2, 64**k, 8128**k)
        assert values == tuple(row[key] for key in ("rank_C", "Z2_C", "rank_D", "Z2_D"))
        delta = values[1]*values[2]-values[0]*values[3]
        margin = 7*1651**k-15*1600**k-16*1252**k
        assert delta == row["cross_0"] == -2**(8*k-1)*margin
        assert margin == row["normalized_negative_margin"]
        assert (delta < 0) == (k == 25)
    assert certificate["counterexample"] == certificate["family_prefix"][-1]
    margin = certificate["counterexample"]["normalized_negative_margin"]
    assert str(margin) in (ROOT/"A13_PROOF_OR_KILL.tex").read_text()
    u = sp.symbols("u")
    m, f = (u+28)/2, (u+4)/2
    q, fixed, defect = (u**2+60*u+256)/2, (u**2+28*u)/2, (u**2+16)/2
    assert sp.expand(f*q-m*fixed-2*(u-4)*(u-32)) == 0
    assert sp.expand(f*q-m*defect-(9*u**2+120*u+144)) == 0
    # Recheck the prior controls independently to keep their distinct status clear.
    bookkeeping = (2*252+31*63+14*28)*63-47*63**2
    fusion = (2*540+67*135+2*60+7*15)*135-78*135**2
    assert bookkeeping == -7056 and fusion == -24300
    square = direct_fiber_square()
    (ROOT/"results/fiber_square_check.json").write_text(json.dumps(square, indent=2)+"\n")
    manifest = {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
                for path in sorted((ROOT/"inputs").rglob("*")) if path.is_file()}
    manifest_path = ROOT/"results/input_manifest.json"
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text()) == manifest
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n")
    audit = {"status": "PASS", "python": sys.version.split()[0],
             "executable": sys.executable, "exact_seed_sector_records": 40,
             "prefix_records": 25, "symbolic_infinite_family_identities": True,
             "direct_fiber_square": {key: value for key, value in square.items() if key != "classes"},
             "prior_controls": {"bookkeeping_cross_0": bookkeeping, "fusion_cross_0": fusion},
             "input_files_hashed": len(manifest), "document": document_checks()}
    assert "<local-python-env>" in sys.executable
    (ROOT/"results/audit.json").write_text(json.dumps(audit, indent=2)+"\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
