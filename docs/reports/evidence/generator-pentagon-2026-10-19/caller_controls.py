"""Use unchanged complete-category caller; no reduced acceptance is installed."""
from itertools import product
from pathlib import Path
import json
import sys
import time

from autotqft.identity.complete_scalar_test import pointed_spec, rat
from autotqft.verification import category


if __name__ == "__main__":
    start = time.monotonic()
    unit = Path(sys.argv[1])
    negative = json.loads((unit / "premises-and-counts.json").read_text())["nongenerating_counterexample"]
    minus = set(map(tuple, negative["negative_F_triples"]))

    def sign(a, b, c):
        return -1 if (a, b, c) in minus else 1

    def pentagon(a, b, c, d):
        return (sign(b, c, d) * sign(a, (b+c) % 4, d) * sign(a, b, c) ==
                sign((a+b) % 4, c, d) * sign(a, b, (c+d) % 4))

    assert all(pentagon(2, b, c, d) for b, c, d in product(range(4), repeat=3))
    assert not pentagon(*negative["failed_pentagon"])
    witness = pointed_spec(4, lambda a, b, c: rat(sign(a, b, c)))
    controls = []
    for name, spec in (("known_C4", pointed_spec(4, lambda *_: rat(1))),
                       ("nongenerating_false_acceptance_witness", witness)):
        for mode in ("scalar@v1", "multiplicity@v2"):
            supplied = dict(spec, indexing=mode)
            if mode == "multiplicity@v2":
                supplied["F"] = {k + "|1|1|1|1": v for k, v in spec["F"].items()}
            checked = category.verify(json.dumps(supplied).encode(), braided=False)
            expected = "PROVED" if name == "known_C4" else "DISPROVED"
            assert checked.outcome == expected, checked.checks
            if expected == "DISPROVED":
                detail = checked.checks[-1]["detail"]
                assert "pentagon" in detail or "residue=" in detail, checked.checks
            controls.append({"name": name, "indexing": mode, "checks": checked.checks})
    result = {"controls": controls, "first2_pentagons_checked": 64,
              "trusted_verifier_modified": False, "seconds": time.monotonic() - start}
    (unit / "caller-controls.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
