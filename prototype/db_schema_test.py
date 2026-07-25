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


def _ring_result_empty():
    replay = {"replayed": True, "checks": {
        "binding_gens_sha256": True, "binding_n_gens": True,
        "binding_bub": True, "cofactor_identity_bub_s": True}}
    w = {"file": "nocat/slice_empty.json", "kind": "empty", "sha256": "a" * 64}
    return {
        "schema": "ring_result@v2", "ring": "R4_999",
        "object": {"rank": 4, "labels": ["1", "a", "b", "c"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "EMPTY",
        "pentagon": {
            "status": "PROVED_EMPTY", "n_solutions": 0, "seconds": 1.0,
            "proof": {
                "scope": "all_categorifications", "route": "gauge_slice_plus_strata",
                "replayed": True, "candidate": {"engine": "Singular", "dim": -1},
                "slice": {"witness": w, "replay": replay},
                "strata": {
                    "certified": True, "pivots": 1, "m1_pivots": 1,
                    "strata_pivots": 0, "m1": ["a|a|a|a|a|a"], "strata": []
                }
            }
        },
        "f_classes": [], "braidings": [], "timings": {"total_seconds": 1.0}
    }


def _ring_result_solved():
    return {
        "schema": "ring_result@v2", "ring": "R2_999",
        "object": {"rank": 2, "labels": ["1", "x"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "OK",
        "pentagon": {
            "status": "SOLVED", "n_solutions": 1, "n_certified": 1,
            "seconds": 1.0, "solver_evidence": {"engine": "Singular"}
        },
        "f_classes": [{"k": 1, "spec": "solved.json", "verdict": "PROVED"}],
        "braidings": [], "timings": {"total_seconds": 1.0}
    }


def _nocat_grade():
    w = {"file": "nocat/slice_empty.json", "kind": "empty",
         "sha256": "a" * 64, "replayed": True}
    return {
        "scope": "all_categorifications", "route": "gauge_slice_plus_strata",
        "replayed": True, "pivots": 1, "m1_pivots": 1, "strata_pivots": 0,
        "m1": ["a|a|a|a|a|a"], "strata": [],
        "slice_witness": w, "strata_witnesses": [],
    }


def _rejects(doc, validate, why):
    try:
        validate(doc)
    except jsonschema.ValidationError:
        return
    raise AssertionError("off-contract document was ACCEPTED: " + why)


def main():
    DBS.validate_spec(_spec())                                     # positive
    DBS.validate_verdicts(_verdicts())
    DBS.validate_ring_result(_ring_result_empty())
    DBS.validate_ring_result(_ring_result_solved())
    DBS.validate_nocat_grade(_nocat_grade())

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

    ring_result_negatives = [
        (lambda d: d["pentagon"].pop("proof"),
         "EMPTY without a proof-admitted no-categorification certificate"),
        (lambda d: d["pentagon"].__setitem__("status", "EMPTY_CANDIDATE"),
         "engine empty candidate promoted to pipeline EMPTY"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"].__setitem__("replayed", False),
         "EMPTY whose independent replay failed"),
        (lambda d: d["pentagon"]["proof"]["strata"].__setitem__("pivots", 2),
         "non-exhaustive pivot partition"),
        (lambda d: d["pentagon"]["proof"]["strata"].__setitem__("m1", []),
         "M1 pivot count disagrees with its manifest"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "binding_gens_sha256", False),
         "replay=true artifact carries a failed essential check"),
        (lambda d: d["pentagon"]["proof"]["slice"]["witness"].__setitem__(
            "file", "../outside.json"),
         "witness path escapes the run artifact"),
    ]
    for mut, why in ring_result_negatives:
        r = _ring_result_empty(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    grade_negatives = [
        (lambda d: d.__setitem__("m1", []), "KB NOCAT grade loses its M1 manifest"),
        (lambda d: d["slice_witness"].__setitem__("replayed", False),
         "KB NOCAT grade carries an unreplayed witness"),
        (lambda d: d["slice_witness"].__setitem__("file", "../outside.json"),
         "KB NOCAT grade witness escapes its artifact"),
    ]
    for mut, why in grade_negatives:
        g = _nocat_grade(); mut(g); _rejects(g, DBS.validate_nocat_grade, why)

    solved_negatives = [
        (lambda d: d["pentagon"].__setitem__("n_certified", 0),
         "OK with zero checker-certified F-tables"),
        (lambda d: d["f_classes"][0].__setitem__("verdict", "DISPROVED"),
         "n_certified disagrees with checker verdict manifest"),
    ]
    for mut, why in solved_negatives:
        r = _ring_result_solved(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    full = _ring_result_solved()
    full["pentagon"] = {"status": "FULL_DATA", "seconds": 0.0}
    full["f_classes"] = []
    full["braidings"] = [{"f_k": 1, "verdict": "INPUT_INCOMPLETE"}]
    _rejects(full, DBS.validate_ring_result, "FULL_DATA INPUT_INCOMPLETE collapsed to OK")

    n = (len(spec_negatives) + len(spec_v2_negatives) + len(verdict_negatives) +
         len(ring_result_negatives) + len(grade_negatives) + len(solved_negatives) + 1)
    print("db_schema_test: all contract assertions pass (v1+v2+embedding positives valid, "
          "%d off-contract rejected)" % n)


if __name__ == "__main__":
    main()
