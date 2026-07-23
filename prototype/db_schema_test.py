"""Regression test for the Python<->Julia data contracts (ADR 0012 D3): spec@v1 / verdicts@v1.

Locks that the canonical schemas load, valid documents pass, and every off-contract mutation is
REJECTED (never silently accepted) -- so a boundary corruption is a clean error, not a mis-read.
The Julia side does a defensive subset check (`jl/verify_batch.jl::spec_errors`); the authoritative
validation is here on the Python side.  Run: python3 db_schema_test.py
"""
import jsonschema

import db_schema as DBS


def _spec():
    return {"schema": "spec@v1", "ring": "FR_x", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["2", "2", "1", 1]], "F": {"1|1|1|1|1|1": {"rat": [-1, -1]}},
            "R": {"1|1|1": {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}},   # minpoly x^2+1, the root i
            "unrecognised": [], "multiplicity_free": True}


def _spec_v2():
    # a genuine multiplicity-2 channel: N(2,2,2) = 2; F/R entries address it with indices
    return {"schema": "spec@v2", "ring": "FR_m", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["1", "2", "2", 1], ["2", "1", "2", 1],
                  ["2", "2", "1", 1], ["2", "2", "2", 2]],
            "F": {"2|2|2|2|1|2|1|1|2|2": {"rat": [1, 2]}},
            "R": {"2|2|2|1|2": {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}},
            "unrecognised": [], "multiplicity_free": False}


def _verdicts():
    return {"schema": "verdicts@v1", "results": {
        "FR_x__cat_1.json": {"verdict": "UMTC", "detail": "rank=2 ...", "time": 0.5,
                             "rank": 2, "twist_h": [0.0, 0.25], "gauss": [0.7, 0.7], "pseudo_unitary": True},
        "FR_y__cat_1.json": {"verdict": "fusion", "detail": "no braiding data", "time": 0.1}}}


def _rejects(doc, validate, why):
    try:
        validate(doc)
    except jsonschema.ValidationError:
        return
    raise AssertionError("off-contract document was ACCEPTED: " + why)


def main():
    DBS.validate_spec(_spec())                                     # positive
    DBS.validate_verdicts(_verdicts())

    spec_negatives = [
        (lambda d: d.pop("F"), "spec missing F"),
        (lambda d: d.__setitem__("schema", "spec@v2"), "spec wrong version"),
        (lambda d: d.__setitem__("N", [["1", "1", "1"]]), "N row is a 3-tuple not [a,b,c,mult]"),
        (lambda d: d.__setitem__("multiplicity_free", "yes"), "multiplicity_free not a bool"),
        (lambda d: d.__setitem__("labels", []), "labels empty"),
        (lambda d: d["F"].__setitem__("k", {"rat": [1]}), "rat not a [p,q] pair"),
        (lambda d: d["F"].__setitem__("k", {"coeffs": [1, 2], "re": 0.0}), "algnum coeffs form missing im"),
        (lambda d: d.__setitem__("extra", 1), "unknown top-level field (v1 is frozen)"),
    ]
    for mut, why in spec_negatives:
        s = _spec(); mut(s); _rejects(s, DBS.validate_spec, why)

    DBS.validate_spec_v2(_spec_v2())                               # v2 positive
    v2 = DBS.spec_to_v2(_spec())                                   # v1 -> v2 embedding
    assert set(v2["F"]) == {"1|1|1|1|1|1|1|1|1|1"} and set(v2["R"]) == {"1|1|1|1|1"}, v2
    assert v2["schema"] == "spec@v2"
    DBS.validate_spec_v2(DBS.spec_to_v2(_spec_v2()))               # v2 passes through

    spec_v2_negatives = [
        (lambda d: d.__setitem__("schema", "spec@v1"), "v2 wrong version const"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2", {"rat": [1, 2]}),
         "v1-shaped 6-part F key in a v2 doc (embedding is the reader's job)"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|1|1|3|2", {"rat": [1, 2]}),
         "gamma index 3 exceeds N(2,2,2)=2"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|0|1|2|2", {"rat": [1, 2]}),
         "multiplicity index 0 (indices are 1-based)"),
        (lambda d: d["F"].__setitem__("2|2|9|2|1|2|1|1|2|2", {"rat": [1, 2]}),
         "unknown label in an F key"),
        (lambda d: d["R"].__setitem__("2|2|2|1|x", {"rat": [1, 2]}),
         "non-integer multiplicity index"),
        (lambda d: d["R"].__setitem__("2|2|1|1|2", {"rat": [1, 2]}),
         "R beta index 2 exceeds N(2,2,1)=1"),
    ]
    for mut, why in spec_v2_negatives:
        s = _spec_v2(); mut(s); _rejects(s, DBS.validate_spec_v2, why)

    verdict_negatives = [
        (lambda d: d.__setitem__("schema", "verdicts@v2"), "verdicts wrong version"),
        (lambda d: d.pop("results"), "verdicts missing results"),
        (lambda d: d["results"]["FR_x__cat_1.json"].pop("verdict"), "record missing verdict"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("twist_h", "0.0,0.25"),
         "twist_h a scraped string not an array"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("gauss", [0.7]), "gauss not a [re,im] pair"),
    ]
    for mut, why in verdict_negatives:
        v = _verdicts(); mut(v); _rejects(v, DBS.validate_verdicts, why)

    n = len(spec_negatives) + len(spec_v2_negatives) + len(verdict_negatives)
    print("db_schema_test: all contract assertions pass (v1+v2+embedding positives valid, "
          "%d off-contract rejected)" % n)


if __name__ == "__main__":
    main()
