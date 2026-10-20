"""Bounded partial-R consumer; output is a compact record, not another DB."""
from copy import deepcopy
from fractions import Fraction
import json
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
from unittest.mock import patch

from autotqft.backends import exact_algebraic as ALGEBRA
from autotqft.completion import hexagon as TOOLS
from autotqft.dshworker import Worker
from autotqft.evidence import category_record as RECORD
from autotqft.realization.category_input import export_category_input
from autotqft.search import candidate as CANDIDATE, execution as EXECUTION
from autotqft.verification import category as VERIFY
from autotqft.verification.category_test import field_a4

from method import solve


def changed_gauge(spec):
    """u_33^3=diag(2,1); transform F and R in the same convention."""
    spec = deepcopy(spec)

    def u(a,b,c,i):
        return 2 if (a,b,c,i) == ("3","3","3","1") else 1

    def scale(value,factor):
        if "rat" in value:
            q = Fraction(*value["rat"])*factor
            return {"rat":[q.numerator,q.denominator]}
        return {"coordinates":[[q.numerator,q.denominator]
            for pair in value["coordinates"] for q in [Fraction(*pair)*factor]]}

    for key,value in spec["F"].items():
        a,b,c,d,e,f,al,be,ga,de = key.split("|")
        spec["F"][key] = scale(value,Fraction(u(a,b,e,al)*u(e,c,d,be),
                                              u(b,c,f,ga)*u(a,f,d,de)))
    for key,value in spec["R"].items():
        a,b,c,al,be = key.split("|")
        spec["R"][key] = scale(value,Fraction(u(a,b,c,al),u(b,a,c,be)))
    return spec


def main(result_path):
    if result_path.exists():
        raise ValueError("use a fresh result destination")
    started = time.monotonic()
    fixture = Path(__file__).resolve().parents[4]/"prototype/fixtures/mult_control_a4.spec.json"
    original_bytes = fixture.read_bytes()
    _,base = field_a4()
    spec = changed_gauge(base)
    partial = deepcopy(spec)
    missing = ["3|3|3|1|1","3|3|3|2|1","3|3|3|2|2"]
    held = {key:partial["R"].pop(key) for key in missing}

    def compute(data, unknowns=missing, **kwargs):
        return solve(data,unknowns,tools=TOOLS,algebra=ALGEBRA,**kwargs)

    positive = compute(partial)
    assert positive["status"] == "unique_linear_solution" and positive["recovered"] == held
    assert positive["checked_orientations"] == [178,178]
    assert positive["recovered"]["3|3|3|2|1"] == {"rat":[1,2]}
    under = compute(partial,inputs=("1","3","3"))
    assert under["status"] == "underdetermined"
    whole_block = deepcopy(partial)
    del whole_block["R"]["3|3|3|1|2"]
    whole = compute(whole_block,missing+["3|3|3|1|2"])
    assert whole["status"] == "underdetermined"  # Nonlinear solving not implemented.
    changed = deepcopy(partial)
    changed.pop("R")
    try:
        compute(changed)
    except KeyError:
        pass
    else:
        raise AssertionError("missing R table did not remain an input error")
    wrong = deepcopy(partial)
    wrong["R"]["3|3|1|1|1"] = {"rat":[2,1]}
    adverse = compute(wrong)
    assert adverse["status"] in ("inconsistent_selected_equations","rejected_after_substitution")

    statement = {
        "subject":"Selected-linear R completion in a known multiplicity-two control",
        "assumptions":["Fixed complete N/F in the declared gauge",
                       "Only the listed R entries are unknown; all other R values fixed"],
        "theorem_dependencies":[],
        "input_domain":{"description":"One masked known Rep(A4) presentation",
                        "parameter_schema":{"type":"object","additionalProperties":False}},
        "output_profile":"complete-exact-nfr-presentation@v1","max_rank":4,
        "intended_benefit":"Qualify optional full-multiplicity equations, not a general solver or novelty",
    }
    source = Path(__file__).with_name("method.py").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="selected-hexagon-") as temporary:
        root = Path(temporary)
        worker,receiver = Worker(root/"method","method-development"),Worker(root/"reuse","method-development")
        try:
            def call(owner,verb,params):
                answer = owner.dispatch("method-development."+verb,params)
                owner.checkpoint()
                return answer
            (worker.run_root/"partial.json").write_text(json.dumps({"spec":partial,"missing":missing}),
                                                       encoding="utf-8")
            call(worker,"propose_method",{"name":"complete-r","statement":statement,
                "python_source":source,"rationale":"Linear subset, then exact substitution in both orientations."})
            run_start = time.monotonic()
            attempt = call(worker,"run_method",{"name":"complete-r","slots":1,"parameters":[{}],
                "input_files":{"partial.json":{"input_path":"partial.json"}}})
            assert len(attempt["candidates"]) == 1, attempt
            completion_seconds = time.monotonic()-run_start
            with patch.object(EXECUTION,"resolve_parameter",side_effect=AssertionError("complete output invoked construction")):
                verified = call(worker,"validate",{
                    "candidate_record_id":attempt["candidates"][0]["candidate_record_id"]})
            assert verified["verification_outcome"] == "PROVED", verified
            assert verified["identity"]["status"] == "not_computed"
            proof = worker.run_root/verified["complete_verification_root"]
            record = RECORD.reopen(proof/RECORD.FILE)
            with patch("subprocess.Popen",side_effect=AssertionError("cold read started computation")):
                exported = export_category_input(proof)
            assert exported["complete_presentation"] == spec
            assert exported["presentation_summary"]["completeness"] == "complete_N_F_R"
            verification_seconds = time.monotonic()-run_start-completion_seconds
            with patch.dict(os.environ,{"AUTOTQFT_METHOD_ROOTS":str(worker.run_root)}):
                reused = call(receiver,"apply_method",{"method_root":"method","name":"complete-r",
                    "version":1,"slots":1,"parameters":[{}],
                    "input_files":{"partial.json":{"method_root":"method","input_path":"partial.json"}}})
            assert len(reused["candidates"]) == 1, reused
            # Read the actual generated candidate, without repeating its proof.
            reused_spec = json.loads(Path(CANDIDATE.resolve_file(
                receiver.run_root,reused["candidates"][0]["artifact"])).read_bytes())
            assert reused_spec == spec
            bad = deepcopy(spec)
            bad["R"]["3|3|3|1|2"] = {"rat":[4,1]}  # Still invertible, but not coherent.
            rejected = VERIFY.verify(json.dumps(bad).encode(),braided=True,deadline=time.monotonic()+120)
            assert rejected.outcome == "DISPROVED", rejected.checks
            assert "hex" in rejected.checks[-1]["detail"].lower(), rejected.checks
        finally:
            worker.close()
            receiver.close()
    assert fixture.read_bytes() == original_bytes
    result = {
        "scope":"Known Rep(A4) partial-R tool qualification; not novelty, UMTC or general completion",
        "rank":4,"max_multiplicity":2,"partial_R_coordinates":missing,
        "positive":positive,"unit_only":under,"whole_block_linear_only":whole,
        "changed_fixed_R":adverse,"missing_table":"input error, not zero",
        "full_checks":record.checks,"adverse_full_checks":rejected.checks,
        "confined_completion_seconds":completion_seconds,"verification_and_cold_read_seconds":verification_seconds,
        "original_fixture_unchanged":True,"cold_consumer":"complete N/F/R in the supplied changed gauge, no subprocess",
        "reuse":"same complete result without another verification",
        "temporary_material":"partial staging, method/reuse histories and duplicate proof disposed",
        "model_invocations":0,"total_seconds":time.monotonic()-started,
        "max_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024)}
    result_path.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
