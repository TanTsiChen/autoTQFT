"""Finite selected-pentagon qualification on an original retained Rep(H27).

Usage: run.py ORIGINAL_PROOF_DIRECTORY FRESH_RESULT_JSON
All method staging/new duplicate proof files are temporary and cleaned on exit.
Keep the original proof, this source and the compact result, not another DB.
"""
from copy import deepcopy
import json
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
from unittest.mock import patch

from autotqft.backends import exact_algebraic as ALGEBRA
from autotqft.completion import pentagon as TOOLS
from autotqft.dshworker import Worker
from autotqft.evidence import category as CATEGORY, category_record as RECORD
from autotqft.realization.category_input import export_category_input
from autotqft.search import execution as EXECUTION
from autotqft.verification import category as VERIFY

from method import solve


def main(original_root, result_path):
    if result_path.exists():
        raise ValueError("use a fresh result path")
    started = time.monotonic()
    originals = {p.relative_to(original_root):p.read_bytes()
                 for p in original_root.rglob("*") if p.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("original read launched computation")):
        original = RECORD.reopen(original_root/RECORD.FILE)
        spec = json.loads(CATEGORY.read(original_root)["complete_spec_raw"])
    assert original.outcome == "PROVED" and original.scope == "NF"
    assert len(spec["labels"]) == 11 and max(row[3] for row in spec["N"]) == 3
    block = ("X1","X1","X2","X1")
    partial = deepcopy(spec)
    held = {k:partial["F"].pop(k) for k in list(partial["F"]) if tuple(k.split("|")[:4]) == block}
    assert len(held) == 81

    def run_solve(data, inputs=block, output="X2"):
        return solve(data, block, inputs, output, tools=TOOLS, algebra=ALGEBRA)

    positive = run_solve(partial)
    assert positive["status"] == "unique_selected_solution" and positive["rank"] == 81
    assert positive["equations"] == positive["substituted_equations"] == 729
    assert positive["recovered"] == held  # Held-out comparison only after solving.
    under = run_solve(partial, ("L00","X1","X1","X2"), "X1")
    assert under["status"] == "underdetermined" and under["rank"] == 0
    changed = deepcopy(partial)
    bad_key = "X2|X2|X1|X2|X1|L00|1|1|1|1"
    changed["F"][bad_key] = ALGEBRA.serialize(2*ALGEBRA.decode(changed["F"][bad_key]))
    negative = run_solve(changed)
    assert negative["status"] == "inconsistent_selected_equations" and negative["rank"] == 82
    missing = deepcopy(partial)
    del missing["F"][bad_key]
    try:
        run_solve(missing)
    except KeyError:
        pass
    else:
        raise AssertionError("another missing value was treated as zero")
    pointed = {"labels":["0","1"], "unit":"0", "F":{},
               "N":[[a,b,str((int(a)+int(b))%2),1] for a in ("0","1") for b in ("0","1")]}
    nonlinear = solve(pointed, ("1",)*4, ("1",)*4, "0", tools=TOOLS, algebra=ALGEBRA)
    assert nonlinear["status"] == "nonlinear_not_solved"

    statement = {
        "subject":"Whole-block local completion of a known multiplicity-three presentation",
        "assumptions":["Strict-unit source-row matrix F conventions", "Other supplied F entries held fixed"],
        "theorem_dependencies":[],
        "input_domain":{"description":"One masked Rep(H27) control",
                        "parameter_schema":{"type":"object","additionalProperties":False}},
        "output_profile":"complete-exact-nf-presentation@v1", "max_rank":11,
        "intended_benefit":"Qualify optional selected equations, not a general solver or discovery",
    }
    # A separate input-preparation method masks the retained data. Only its
    # report reaches the solver; never embed category data in executable source.
    source = Path(__file__).with_name("method.py").read_text(encoding="utf-8")
    report_statement = dict(statement, output_profile="untrusted-research-report")
    report_statement.pop("max_rank")
    with tempfile.TemporaryDirectory(prefix="selected-pentagon-") as temporary:
        worker = Worker(Path(temporary)/"method", "method-development")
        try:
            def call(verb, params):
                result = worker.dispatch("method-development."+verb, params)
                worker.checkpoint()
                return result

            masking_source = '''import json
def construct(p):
    with open("parent.json", encoding="utf-8") as f: s = json.load(f)["spec"]
    s["F"] = {k:v for k,v in s["F"].items()
              if k.split("|")[:4] != ["X1","X1","X2","X1"]}
    return s
'''
            call("propose_method", {"name":"masked-input", "statement":report_statement,
                 "python_source":masking_source,
                 "rationale":"Stage the explicitly masked input only; no hidden answer."})
            with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS":str(original_root.parent)}):
                staged = call("run_method", {"name":"masked-input", "slots":1, "parameters":[{}],
                    "input_files":{"parent.json":RECORD.reference(original)["artifact_id"]}})
            row, = staged["experiments"]
            assert row["classification"] == "research_report", row
            assert json.loads((worker.run_root/row["path"]/"report.json").read_text()) == partial
            call("propose_method", {"name":"complete-block", "statement":statement,
                 "python_source":source, "rationale":"Use selected exact equations and linear elimination."})
            attempt_start = time.monotonic()
            attempt = call("run_method", {"name":"complete-block", "slots":1, "parameters":[{}],
                           "input_files":{"partial.json":row["path"]}})
            assert len(attempt["candidates"]) == 1, attempt
            completion_seconds = time.monotonic()-attempt_start
            with patch.object(EXECUTION, "resolve_parameter",
                              side_effect=AssertionError("complete data invoked a constructor")):
                verified = call("validate", {
                    "candidate_record_id":attempt["candidates"][0]["candidate_record_id"]})
            assert verified["verification_outcome"] == "PROVED", verified
            assert verified["identity"]["status"] == "not_computed"
            proof = worker.run_root/verified["complete_verification_root"]
            proof_record = RECORD.reopen(proof/RECORD.FILE)
            with patch("subprocess.Popen", side_effect=AssertionError("cold export ran computation")):
                exported = export_category_input(proof)
            assert exported["complete_presentation"] == spec
            assert exported["presentation_summary"]["completeness"] == "complete_N_F"
            verification_seconds = time.monotonic()-attempt_start-completion_seconds
            proof_checks = proof_record.checks
            # Wrong invertible F data must not become valid just because the
            # optional local equations/helper have been qualified.
            bad = deepcopy(spec)
            bad["F"][bad_key] = changed["F"][bad_key]
            rejection = VERIFY.verify(json.dumps(bad).encode(), braided=False,
                                      deadline=time.monotonic()+120)
            assert rejection.outcome == "DISPROVED", rejection.checks
            assert "pentagon" in rejection.checks[-1]["detail"], rejection.checks
        finally:
            worker.close()
    assert originals == {p.relative_to(original_root):p.read_bytes()
                         for p in original_root.rglob("*") if p.is_file()}
    result = {
        "scope":"Known Rep(H27) local block completion and tool qualification; not novelty, UMTC or general completion",
        "original_record":RECORD.reference(original)["artifact_id"],
        "rank":11, "max_multiplicity":3, "withheld_block":list(block),
        "positive":positive, "underdetermined_control":under, "inconsistent_control":negative,
        "nonlinear_control":nonlinear, "other_missing_coordinate":"KeyError, not zero",
        "confined_completion_seconds":completion_seconds, "full_verification_seconds":verification_seconds,
        "full_checks":proof_checks, "adverse_full_checks":rejection.checks,
        "cold_consumer":"exact original N/F, original gauge; no subprocess",
        "original_files_unchanged":len(originals),
        "temporary_material":"masked input, experiments and duplicate proof disposed",
        "total_seconds":time.monotonic()-started,
        "max_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform=="darwin" else 1024),
        "model_invocations":0,
    }
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="positive"}), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
