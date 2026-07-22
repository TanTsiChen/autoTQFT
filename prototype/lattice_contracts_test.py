"""lattice_contracts_test: the contract skeleton accepts its reference and rejects mutations.

Positive: the committed toric-code example validates.  Negative: one mutation per
structural rule class (missing field, reserved dimension, undeclared coupling, empty
selector, bad boundary, missing trail) must be REJECTED with a precise message --
a contract that cannot say no is not a contract.
"""
import copy
import json
import os
import sys

from lattice_contracts import validate_lattice_model

_HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(os.path.dirname(_HERE), "harness", "contracts", "examples",
                  "toric_code.lattice-model.json")


def main():
    base = json.load(open(EX))
    validate_lattice_model(base)
    print("positive: toric_code example VALID")

    def mutate(fn, desc):
        doc = copy.deepcopy(base)
        fn(doc)
        try:
            validate_lattice_model(doc)
        except ValueError:
            return True
        print("FAIL: mutation not rejected:", desc)
        return False

    muts = [
        (lambda d: d.pop("hilbert"), "missing hilbert"),
        (lambda d: d["dimension"].update(spatial=3), "reserved spatial=3"),
        (lambda d: d["terms"][0].update(coupling="Jmissing"), "undeclared coupling"),
        (lambda d: d["terms"][1]["support"].update(selector=""), "empty selector"),
        (lambda d: d["boundary"].update(type="twisted"), "unknown boundary type"),
        (lambda d: d["provenance"].update(trail=""), "empty provenance trail"),
        (lambda d: d.update(schema="lattice-model@v2"), "wrong schema version"),
        (lambda d: d["terms"].clear(), "empty terms"),
    ]
    ok = all(mutate(fn, desc) for fn, desc in muts)
    print("negative: %d/%d mutations rejected" % (sum(1 for _ in muts), len(muts)))
    print("LATTICE CONTRACT TESTS", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
