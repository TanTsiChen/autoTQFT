"""Regression test for the Python<->Julia data contracts (ADR 0012 D3): spec@v1 / verdicts@v1.

Locks that the canonical schemas load, valid documents pass, and every off-contract mutation is
REJECTED (never silently accepted) -- so a boundary corruption is a clean error, not a mis-read.
The Julia side does a defensive subset check (`jl/verify_batch.jl::spec_errors`); the authoritative
validation is here on the Python side.  Run: python3 db_schema_test.py
"""
import json
import os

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


def _toric_replay():
    return {"replayed": True, "checks": {
        "binding_schema": True,
        "binding_claim_kind": True,
        "binding_system": True,
        "binding_localization_scope": True,
        "binding_determinant_scope": True,
        "binding_toric_policy": True,
        "binding_gauge_scope": True,
        "binding_original_nvars": True,
        "binding_trace_sha256": True,
        "binding_trace_encoding": True,
        "binding_trace_shape": True,
        "binding_kept_indices": True,
        "binding_m1_units": True,
        "binding_trace_denominators": True,
        "trace_exact": True,
        "binding_m1_conditions": True,
        "determinant_trace_exact": True,
        "determinant_count": 1,
        "binding_analysis": True,
        "branch_partition_exhaustive": True,
        "all_branches_closed": True,
    }}


def _ring_result_toric_empty():
    out = _ring_result_empty()
    out["pentagon"]["proof"]["candidate"] = {
        "engine": "exact_toric_proposer",
        "method": "full_associator_determinant_branch_cover",
        "determinant_blocks": 1,
        "branches_closed": 1,
    }
    out["pentagon"]["proof"]["slice"]["replay"] = _toric_replay()
    return out


def _vdim_replay(n=1):
    return {"replayed": True, "checks": {
        "binding_gens_hash_encoding": True,
        "binding_gens_sha256": True,
        "binding_n_gens": True,
        "cofactor_identities": True,
        "membership_reductions": True,
        "buchberger": True,
        "claim_vdim": True,
        "standard_monomials": n,
    }}


def _ring_result_solved(coverage_complete=False, quotient_complete=False):
    coverage_complete = coverage_complete or quotient_complete
    out = {
        "schema": "ring_result@v2", "ring": "R2_999",
        "object": {"rank": 2, "labels": ["1", "x"], "unit": "1", "N": []},
        "gate": {"outcome": "PROVED", "detail": "based ring"},
        "pipeline_status": "OK",
        "pentagon": {
            "status": "SOLVED", "n_solutions": 1, "n_certified": 1,
            "seconds": 1.0, "solver_evidence": {"engine": "Singular"}
        },
        "f_classes": [{"k": 1, "spec": "solved.json", "verdict": "PROVED"}],
        "r4": {
            "scope": "main_gauge_slice", "dim": 0, "vdim": 1, "extracted": 1,
            "certified": True, "method": "vdim == extracted", "trust": "engine",
            "seconds": 0.5,
        },
        "f_completeness": {
            "scope": "all_catalogue_entries_under_equivalence_v1", "certified": False,
            "reason": "global gauge-orbit coverage is incomplete",
            "coverage": {
                "scope": "all_nondegenerate_gauge_orbits", "certified": False,
                "route": "main_slice_only",
                "reason": "pivot-zero strata have not been certified or enumerated",
            },
            "quotient": {
                "scope": "catalogue_entries",
                "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
                "certified": False, "route": "pending",
                "reason": "the exact equivalence quotient is not attached",
            },
            "terminal_verifier": {"total": 1, "proved": 1, "disproved": 0, "unresolved": 0},
        },
        "braidings": [], "timings": {"total_seconds": 1.0}
    }
    if coverage_complete:
        witness = {"file": "f_completeness/slice_vdim.json", "kind": "vdim",
                   "sha256": "b" * 64}
        replay = _vdim_replay()
        out["r4"].update({"trust": "witnessed", "witness": witness, "replay": replay})
        out["f_completeness"] = {
            "scope": "all_catalogue_entries_under_equivalence_v1", "certified": False,
            "reason": "gauge-orbit coverage is complete but quotient completeness is pending",
            "coverage": {
                "scope": "all_nondegenerate_gauge_orbits", "certified": True,
                "route": "main_slice_plus_empty_pivot_strata",
                "reason": "the witnessed main slice covers every nondegenerate gauge orbit",
                "slice": {
                    "scope": "main_gauge_slice", "extracted": 1,
                    "witness": witness, "replay": replay,
                },
                "strata": {
                    "certified": True, "pivots": 1, "m1_pivots": 1,
                    "strata_pivots": 0, "m1": ["x|x|x|x|x|x"], "strata": [],
                },
            },
            "quotient": {
                "scope": "catalogue_entries",
                "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
                "certified": False, "route": "pending",
                "reason": "the exact equivalence quotient is not attached",
            },
            "terminal_verifier": {"total": 1, "proved": 1, "disproved": 0, "unresolved": 0},
        }
    if quotient_complete:
        out["f_completeness"]["certified"] = True
        out["f_completeness"]["reason"] = (
            "global coverage and the equivalence@v1 quotient are certified")
        out["f_completeness"]["quotient"] = {
            "scope": "catalogue_entries",
            "equivalence": "equivalence@v1:Aut(N)_semidirect_Gauge",
            "certified": True, "route": "exact_aut_gauge_orbits",
            "reason": "exact gauge signatures and exhaustive Aut(N) partition all tables",
            "trust": "exact_checker", "n_gauge_classes": 1, "n_orbits": 1,
            "gauge_classes": [[1]], "orbits": [[1]],
            "automorphisms": [["1", "x"]],
        }
    return out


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
    counterexample = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_013_toric_counterexample.json")
    exact_positive = DBS.validate_spec(json.load(open(counterexample)))
    assert exact_positive["ring"] == "R6_013"
    assert len(exact_positive["F"]) == 501
    constructive_path = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_015_ds3_subcategory.json")
    constructive = DBS.validate_fusion_realization(
        json.load(open(constructive_path)))
    assert constructive["ring"] == "R6_015"
    assert len(constructive["N"]) == 56
    DBS.validate_verdicts(_verdicts())
    DBS.validate_ring_result(_ring_result_empty())
    DBS.validate_ring_result(_ring_result_toric_empty())
    DBS.validate_ring_result(_ring_result_solved())
    DBS.validate_ring_result(_ring_result_solved(coverage_complete=True))
    DBS.validate_ring_result(_ring_result_solved(quotient_complete=True))
    localized = _ring_result_solved()
    localized["r4"]["localization"] = {
        "scope": "all_m1_1x1_nonzero",
        "model": "rabinowitsch_factors@v1",
        "original_nvars": 5,
        "reduced_nvars": 2,
        "factor_count": 1,
        "zero_dimensional_anchor": False,
        "presolve_finished": True,
    }
    DBS.validate_ring_result(localized)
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

    toric_result_negatives = [
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].pop(
            "binding_determinant_scope"),
         "toric EMPTY omits the full associator-determinant scope binding"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].__setitem__(
            "all_branches_closed", False),
         "toric EMPTY retains a surviving exact branch"),
        (lambda d: d["pentagon"]["proof"]["slice"]["replay"]["checks"].update({
            "binding_gens_sha256": True,
            "binding_n_gens": True,
            "binding_bub": True,
            "cofactor_identity_bub_s": True,
        }),
         "toric EMPTY ambiguously matches two replay contracts"),
    ]
    for mut, why in toric_result_negatives:
        r = _ring_result_toric_empty(); mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    solved_negatives = [
        (lambda d: d["r4"].__setitem__("scope", "all_categorifications"),
         "main-slice R4 relabelled as a global certificate"),
        (lambda d: d["r4"].__setitem__("extracted", 2),
         "R4 slice count disagrees with the extracted manifest"),
        (lambda d: d["f_completeness"].__setitem__("certified", True),
         "overall F completeness asserted without coverage and quotient evidence"),
        (lambda d: d["f_completeness"]["terminal_verifier"].__setitem__("proved", 0),
         "global F verifier accounting disagrees with exact checker rows"),
        (lambda d: d["f_completeness"]["coverage"].__setitem__("route", "chart_cover"),
         "unimplemented chart-cover artifact route"),
    ]
    for mut, why in solved_negatives:
        r = _ring_result_solved(); mut(r); _rejects(r, DBS.validate_ring_result, why)

    localized_negatives = [
        (lambda d: d["r4"]["localization"].__setitem__("scope", "some_units_nonzero"),
         "localized R4 weakens the mathematical all-M1-unit scope"),
        (lambda d: d["r4"]["localization"].__setitem__("reduced_nvars", 6),
         "localized R4 claims more variables after presolve"),
        (lambda d: d["r4"]["localization"].__setitem__("zero_dimensional_anchor", True),
         "localized R4 adds an unjustified zero-dimensional anchor"),
    ]
    for mut, why in localized_negatives:
        r = _ring_result_solved()
        r["r4"]["localization"] = {
            "scope": "all_m1_1x1_nonzero",
            "model": "rabinowitsch_factors@v1",
            "original_nvars": 5,
            "reduced_nvars": 2,
            "factor_count": 1,
            "zero_dimensional_anchor": False,
            "presolve_finished": True,
        }
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    global_negatives = [
        (lambda d: d["r4"].__setitem__("trust", "engine"),
         "global F coverage rests on an unreplayed slice count"),
        (lambda d: d["f_completeness"]["coverage"]["slice"]["replay"]["checks"].__setitem__(
            "standard_monomials", 2),
         "global F coverage replay count disagrees with extraction"),
        (lambda d: d["f_completeness"]["coverage"]["strata"].__setitem__("pivots", 2),
         "global F coverage gauge-stratum partition is not exhaustive"),
        (lambda d: d["f_completeness"]["quotient"].update(
            {"certified": True, "route": "trivial"}),
         "nontrivial equivalence quotient mislabeled as trivial"),
    ]
    for mut, why in global_negatives:
        r = _ring_result_solved(coverage_complete=True)
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

    quotient_negatives = [
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "gauge_classes", [[1], [1]]),
         "equivalence quotient repeats one certified table"),
        (lambda d: d["f_completeness"]["quotient"].__setitem__(
            "automorphisms", [["x", "1"]]),
         "equivalence quotient carries a non-unit-fixing permutation"),
        (lambda d: d["f_completeness"].__setitem__("certified", False),
         "coverage and quotient are certified but overall completeness is false"),
    ]
    for mut, why in quotient_negatives:
        r = _ring_result_solved(quotient_complete=True)
        mut(r)
        _rejects(r, DBS.validate_ring_result, why)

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
         len(ring_result_negatives) + len(toric_result_negatives) +
         len(grade_negatives) + len(solved_negatives) + 1)
    print("db_schema_test: all contract assertions pass (v1+v2+embedding positives valid, "
          "%d off-contract rejected)" % n)


if __name__ == "__main__":
    main()
