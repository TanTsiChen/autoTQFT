"""Bounded actual method/verification/consumer control, with no model call.

Run with the configured native environment and a fresh external output root.
Keep the original run and proof; the core and constructor catalogue stay unchanged.
"""
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

from autotqft.backends import exact_algebraic as ALGEBRAIC
from autotqft.dshworker import Worker
from autotqft.evidence import category as CATEGORY
from autotqft.evidence import category_record as RECORD
from autotqft.realization.category_input import export_category_input
from autotqft.verification import category as VERIFY


if __name__ == "__main__":
    root = Path(sys.argv[1])
    worker = Worker(root / "run", "method-development")
    started = time.monotonic()
    statement = {
        "subject": "Known representation category of the order-27 Heisenberg group",
        "assumptions": ["Explicit finite group multiplication and representation actions",
                        "All action laws, character orthogonality and complete tensor decompositions are checked exactly"],
        "theorem_dependencies": ["Finite group representation decomposition in characteristic zero"],
        "input_domain": {"description": "Only this bounded known order-27 control",
                         "parameter_schema": {"type": "object", "properties": {"order": {"const": 27}},
                                              "required": ["order"], "additionalProperties": False}},
        "output_profile": "complete-exact-nf-presentation@v1", "max_rank": 11,
        "intended_benefit": "Test missing-F construction outside registered families at multiplicity three using existing tools",
    }
    worker.dispatch("method-development.propose_method", {
        "name": "heisenberg-control", "statement": statement,
        "python_source": Path(__file__).with_name("method.py").read_text(encoding="utf-8"),
        "rationale": "A finite capability control, not a new category or general completion algorithm. No trusted constructor is added.",
    })
    worker.checkpoint()
    run = worker.dispatch("method-development.run_method", {
        "name": "heisenberg-control", "slots": 1, "parameters": [{"order": 27}], "seconds": 120,
    })
    worker.checkpoint()
    print(json.dumps({"stage": "constructed", "result": run}), flush=True)
    assert len(run["candidates"]) == 1, run
    candidate = run["candidates"][0]["candidate_record_id"]
    construction_seconds = time.monotonic()-started
    checked = worker.dispatch("method-development.validate", {"candidate_record_id": candidate})
    worker.checkpoint()
    print(json.dumps({"stage": "verified", "result": checked}), flush=True)
    verification_seconds = time.monotonic()-started-construction_seconds
    proof = root / "run" / checked["complete_verification_root"]
    record = RECORD.reopen(proof / RECORD.FILE)
    assert record.outcome == "PROVED" and record.scope == "NF", record.outcome
    original = {p.relative_to(proof): p.read_bytes() for p in proof.rglob("*") if p.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("cold read attempted a scientific launch")):
        inspected = CATEGORY.read(proof)
        consumed = export_category_input(proof)
    spec = json.loads(inspected["complete_spec_raw"])
    assert len(spec["labels"]) == 11 and max(row[3] for row in spec["N"]) == 3
    assert len(spec["F"]) == 2408 and not spec["R"]
    assert consumed["complete_presentation"] == spec
    assert consumed["presentation_summary"]["completeness"] == "complete_N_F"
    assert original == {p.relative_to(proof): p.read_bytes() for p in proof.rglob("*") if p.is_file()}
    # Preserve invertibility: rescale one complete nonunit F block by two.
    # Full independent coherence must reject it, not accept by the known family name.
    changed = 0
    for key,value in list(spec["F"].items()):
        if key.split("|")[:4] == ["X1","X1","X1","L00"]:
            spec["F"][key] = ALGEBRAIC.serialize(2*ALGEBRAIC.decode(value))
            changed += 1
    assert changed == 9
    negative = VERIFY.verify(json.dumps(spec).encode(), braided=False, deadline=time.monotonic()+120)
    assert negative.outcome == "DISPROVED", negative.checks
    assert "pentagon" in negative.checks[-1]["detail"], negative.checks
    result = {
        "scope": "known Rep(H27) complete NF, not new/UMTC or a general completion theorem",
        "rank": 11, "max_multiplicity": 3, "N_rows": len(spec["N"]), "F_entries": len(spec["F"]),
        "construction_seconds": construction_seconds, "verification_seconds": verification_seconds,
        "total_seconds": time.monotonic()-started,
        "verification": checked, "negative_checks": negative.checks,
        "cold_consumer": "complete_N_F; no subprocess; original proof bytes unchanged",
        "negative_control": "invertible nonunit F block doubled; independent full pentagons reject",
        "new_core_constructor": False, "model_invocations": 0,
    }
    (root / "result.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result), flush=True)
