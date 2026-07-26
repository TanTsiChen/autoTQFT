"""Cross-lane rung-0 DIFFERENTIAL test: the Python and Julia based-ring checkers are independent
implementations of the same BasedRingProfile@v1 predicate set -- feed both lanes the same
fixtures and assert verdict agreement.  This is the mechanical support behind the E3
independence claim at layer 0 (the encoding-common-mode audit's floor: two people-equivalents,
two languages, one axiom set).

Usage: python3 rung0_differential.py     (env: JULIA_VERIFY_PROJECT, JULIA_DEPOT_PATH)
Exit 1 on any disagreement.
"""
import json
import os
import subprocess
import sys
import tempfile

import verify_based_ring as VBR

_HERE = os.path.dirname(os.path.abspath(__file__))

CASES = {
    "ising_valid": (["1", "p", "s"],
                    [("1","1","1"),("1","p","p"),("1","s","s"),("p","1","p"),("s","1","s"),
                     ("p","p","1"),("p","s","s"),("s","p","s"),("s","s","1"),("s","s","p")],
                    "PROVED"),
    "z3_assoc_broken": (["1", "a", "b"],
                        [("1","1","1"),("1","a","a"),("1","b","b"),("a","1","a"),("b","1","b"),
                         ("a","b","1"),("b","a","1"),("a","a","b")],
                        "DISPROVED"),
    "z2_pairing_broken": (["1", "x"],
                          [("1","1","1"),("1","x","x"),("x","1","x")],
                          "DISPROVED"),
}


def python_verdict(labels, triples):
    dual = {}
    for a in labels:                                       # derive dual as the Julia lane does
        st = [b for b in labels if (a, b, "1") in set(triples)]
        dual[a] = st[0] if len(st) == 1 else a
    spec = {"schema_version": "BasedRingPresentationSpec@v1",
            "convention_version": "autotqft-basedring-conventions@v0-draft",
            "basis_labels": labels, "unit_label": "1", "dual": dual,
            "fusion_coefficients": [{"a": a, "b": b, "c": c, "n": 1} for (a, b, c) in triples]}
    return VBR.check(spec)["outcome"]


def julia_verdicts(cases):
    prog = ['include(joinpath("%s", "jl", "src", "Verify.jl")); using .Verify' % _HERE]
    for name, (labels, triples, _) in cases.items():
        nd = ", ".join('("%s","%s","%s") => 1' % t for t in triples)
        prog.append('r = Verify.verify_based_ring(%s, "1", Dict{Tuple{String,String,String},Int}(%s)); '
                    'println("%s ", r[1])' % (json.dumps(labels), nd, name))
    proj = os.environ.get("JULIA_VERIFY_PROJECT", os.path.join(_HERE, "jl"))
    out = subprocess.run(["julia", "--project=%s" % proj, "-e", "; ".join(prog)],
                         capture_output=True, text=True)
    verdicts = {}
    for line in out.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] in cases:
            verdicts[parts[0]] = parts[1].lstrip(":")
    return verdicts


def main():
    jl = julia_verdicts(CASES)
    bad = 0
    for name, (labels, triples, expect) in CASES.items():
        py = python_verdict(labels, triples)
        j = jl.get(name, "(missing)")
        ok = (py == j == expect)
        print("%-20s python=%-10s julia=%-10s expect=%-10s %s" %
              (name, py, j, expect, "OK" if ok else "DISAGREE"))
        bad += 0 if ok else 1
    print("RUNG-0 DIFFERENTIAL:", "AGREE (%d cases)" % len(CASES) if bad == 0 else "%d DISAGREEMENTS" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
