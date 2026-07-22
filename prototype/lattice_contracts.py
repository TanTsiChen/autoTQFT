"""lattice_contracts: the code validator for the realization-side contracts (v1 skeleton).

lattice-model@v1 is the R-search lane's emission contract: an LLM proposer's free-form
reasoning NECKS DOWN here, and nothing downstream reads a proposal that did not validate.
This validator is AUTHORITATIVE (harness/contracts/*.schema.json documents the same shape
for any vendor's proposer); checks are structural -- types, required fields, enums,
cross-references (every term's coupling is declared; selectors nonempty).  The operator
grammar, numerics-plan@v1, extraction@v1 and correspondence@v1 are the next iterations
(docs/design/agent-harness.md).

Usage: python3 lattice_contracts.py validate <file.json> [...]    exit 0 iff all valid
"""
import json
import sys


def _fail(msg):
    raise ValueError(msg)


def validate_lattice_model(doc):
    """Raise ValueError with a precise message on the first violation; return None if valid."""
    if not isinstance(doc, dict):
        _fail("document must be an object")
    if doc.get("schema") != "lattice-model@v1":
        _fail("schema must be 'lattice-model@v1'")
    for key in ("model", "dimension", "lattice", "hilbert", "terms",
                "couplings", "boundary", "provenance"):
        if key not in doc:
            _fail("missing required field %r" % key)
    if not (isinstance(doc["model"], str) and doc["model"]):
        _fail("model must be a nonempty string")
    dim = doc["dimension"]
    if not isinstance(dim, dict) or "spatial" not in dim:
        _fail("dimension.spatial required")
    if dim["spatial"] != 2:                                # 3 is RESERVED, not silently taken
        _fail("dimension.spatial=%r UNSUPPORTED in v1 (2+1 only; 3+1 is a reserved slot)"
              % dim["spatial"])
    lat = doc["lattice"]
    if not isinstance(lat, dict):
        _fail("lattice must be an object")
    if not (isinstance(lat.get("type"), str) and lat["type"]):
        _fail("lattice.type must be a nonempty string")
    cs = lat.get("cell_sites")
    if not (isinstance(cs, list) and cs and all(isinstance(s, str) and s for s in cs)):
        _fail("lattice.cell_sites must be a nonempty list of site labels")
    vec = lat.get("vectors")
    if not (isinstance(vec, list) and len(vec) == 2
            and all(isinstance(v, list) and len(v) == 2
                    and all(isinstance(x, (int, float)) for x in v) for v in vec)):
        _fail("lattice.vectors must be two 2-component numeric vectors (spatial=2)")
    hil = doc["hilbert"]
    if not (isinstance(hil, dict) and isinstance(hil.get("site_dim"), int)
            and hil["site_dim"] >= 2 and isinstance(hil.get("dof"), str)):
        _fail("hilbert must carry integer site_dim >= 2 and a dof label")
    coup = doc["couplings"]
    if not (isinstance(coup, dict) and coup
            and all(isinstance(v, (int, float, str)) for v in coup.values())):
        _fail("couplings must be a nonempty name -> number|string-rational map")
    terms = doc["terms"]
    if not (isinstance(terms, list) and terms):
        _fail("terms must be a nonempty list")
    for i, t in enumerate(terms):
        where = "terms[%d]" % i
        if not isinstance(t, dict):
            _fail(where + " must be an object")
        for key in ("name", "support", "operator", "coupling"):
            if key not in t:
                _fail("%s missing %r" % (where, key))
        sup = t["support"]
        if not (isinstance(sup, dict)
                and sup.get("kind") in ("site", "bond", "plaquette", "star", "custom")
                and isinstance(sup.get("selector"), str) and sup["selector"]):
            _fail(where + ".support needs kind in {site,bond,plaquette,star,custom}"
                          " and a nonempty selector")
        if not (isinstance(t["operator"], str) and t["operator"]):
            _fail(where + ".operator must be a nonempty expression string (opaque in v1)")
        if t["coupling"] not in coup:
            _fail("%s.coupling %r not declared in couplings" % (where, t["coupling"]))
    sym = doc.get("symmetries_nominated", [])
    if not (isinstance(sym, list) and all(isinstance(s, str) and s for s in sym)):
        _fail("symmetries_nominated must be a list of labels (NOMINATIONS ONLY)")
    bnd = doc["boundary"]
    if not (isinstance(bnd, dict) and bnd.get("type") in ("periodic", "open")):
        _fail("boundary.type must be 'periodic' or 'open'")
    prov = doc["provenance"]
    if not (isinstance(prov, dict) and isinstance(prov.get("proposer"), str)
            and isinstance(prov.get("trail"), str) and prov["trail"]):
        _fail("provenance needs proposer and a recorded search trail")


def main(argv):
    if len(argv) < 3 or argv[1] != "validate":
        print("usage: lattice_contracts.py validate <file.json> [...]")
        return 2
    bad = 0
    for path in argv[2:]:
        try:
            validate_lattice_model(json.load(open(path)))
            print("VALID   ", path)
        except (ValueError, json.JSONDecodeError, OSError) as exc:
            print("INVALID ", path, "--", exc)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
