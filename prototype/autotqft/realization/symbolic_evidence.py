"""Read completed symbolic research without retaining its retired producer.

Original requests, implementations, results and context remain immutable.
Integrity checks do not requalify historical mathematical pass labels. Current
research uses lattice_program and the independent proposal-check role.
"""

import json
from pathlib import Path
import re

from autotqft.realization.construction_research import resolve
from autotqft.realization.lattice_task import binding, json_text, read_scoped_check, read_task, reference_name
from autotqft.realization.study_handoff import read_file

ROLE = "symbolic_research"
MODES = {"physical-only", "target-aware"}


def encoded(value):
    return json_text(value).encode()


def check_spec(spec, kinds):
    if (not isinstance(spec, dict) or set(spec) != {"context_mode", "parameters", "model_binding", "subject_binding", "kernels", "tools", "seconds", "memory_bytes"}
            or spec["context_mode"] not in MODES):
        raise ValueError("Invalid prepared symbolic specification.")
    if spec["context_mode"] == "physical-only" and "target_context" in kinds.values():
        raise ValueError("Target context cannot enter a physical-only task.")
    if spec["context_mode"] == "target-aware" and "target_context" not in kinds.values():
        raise ValueError("Target-aware mode requires explicitly selected context.")
    if type(spec["seconds"]) is not int or not 1 <= spec["seconds"] <= 120 or type(spec["memory_bytes"]) is not int or spec["memory_bytes"] < 1:
        raise ValueError("The prepared short-call budget needs 1..120 seconds and positive memory.")
    if not isinstance(spec["kernels"], dict) or not spec["kernels"] or any(
            not re.fullmatch(r"src/[A-Za-z][A-Za-z0-9_]*\.jl", name) for name in spec["kernels"]):
        raise ValueError("Prepared kernel libraries must have explicit relative Julia source names.")
    ordinary = {"model.json", "spec.json", "subject.json", "brief.md"}
    ordinary.update(ref["resource"].removeprefix("inputs/") for ref in spec["kernels"].values())
    if spec["context_mode"] == "target-aware":
        ordinary.add("target-context.md")
    if any(name not in ordinary and kind != "tool_history" for name, kind in kinds.items()):
        raise ValueError("Extra research inputs lack selected context provenance.")


def reopen_run(root):
    """Reopen the original research ledger and all bound payloads without execution."""
    root = Path(root)
    manifest, inputs, raw_manifest = read_task(root / "symbolic" / "inputs", role=ROLE)
    spec = json.loads(inputs["spec.json"])
    check_spec(spec, {e["name"]: e["kind"] for e in manifest["files"]})
    if spec["model_binding"] != binding(inputs["model.json"]) or spec["subject_binding"] != binding(inputs["subject.json"]):
        raise ValueError("The prepared symbolic subject changed.")
    ledger = json.loads(read_file(root, "worker/ledger.json"))["symbolic_study"]
    if ledger["input_binding"] != binding(raw_manifest) or ledger["context_mode"] != spec["context_mode"]:
        raise ValueError("Research ledger and prepared symbolic context disagree.")
    resources = {"inputs/" + name: raw for name, raw in inputs.items()}
    resources["inputs/inputs.json"] = raw_manifest
    for ordinal, ref in enumerate(ledger["research"], 1):
        key = "research/%04d/record.json" % ordinal
        if ref["resource"] != key:
            raise ValueError("Research ledger lost its complete record order.")
        raw = read_file(root / "symbolic", key, ref)
        record = json.loads(raw)
        if record["context_mode"] != spec["context_mode"]:
            raise ValueError("Research context mode differs from its prepared session.")
        resources[key] = raw
        for item in record["files"]:
            resources[item["resource"]] = read_file(root / "symbolic", item["resource"], item)
    checked = {}
    for ref in ledger["research"]:
        record = json.loads(resources[ref["resource"]])
        for source in record.get("sources", []):
            resolve(source, resources)
        if record["operation"] == "symbolic_check":
            checked[ref["resource"]] = read_check(record, resources, spec["subject_binding"])
        elif record["operation"] == "symbolic_findings":
            reports = []
            for source in record["sources"]:
                key = source["resource"]
                if key not in checked or source != {"resource": key, **binding(resources[key])}:
                    raise ValueError("Findings must cite an earlier host-retained symbolic check.")
                reports.append(checked[key])
            if (record["subject_binding"] != spec["subject_binding"] or
                    record["checked_propositions"] != reports or
                    record["narrative_authority"] != "unverified_research_notes"):
                raise ValueError("Findings differ from their original separately checked propositions.")
    return ledger, resources


def lattice_research_resources(run_root, *, proposal_run, revision, category_root):
    """Return optional references for the existing lattice feedback handoff.

    Preserve every recorded attempt and its context. This associates the exact
    physical subject with a retained candidate; it neither verifies its source
    formula nor converts symbolic reports into model/source or phase verdicts.
    It reads a recorded snapshot without waiting for or running a research role.
    """
    from autotqft.realization.study_handoff import reopen_proposal

    proposal = reopen_proposal(proposal_run, revision, category_root)
    ledger, materials = reopen_run(run_root)
    if encoded(proposal["physical"]) != materials["inputs/model.json"]:
        raise ValueError("The symbolic study belongs to a different physical candidate.")
    materials = {**materials, "research-ledger.json": encoded(ledger),
                 **{"proposal/"+name: raw for name, raw in proposal["files"].items()}}
    files, references = {}, {}
    for name, raw in materials.items():
        dest = reference_name(name, raw, prefix="symbolic")
        if not dest.endswith((".pdf", ".bin")):
            dest = dest.rsplit(".", 1)[0] + ".txt"
        files[dest] = raw
        references[name] = {"resource": "inputs/"+dest, **binding(raw)}
    spec = json.loads(materials["inputs/spec.json"])
    association = {"receiving_role": "lattice_proposer", "proposal": proposal["origin"],
        "subject": {key: proposal["record"][key] for key in ("model_binding", "source_binding")},
        "context_mode": spec["context_mode"], "physical_model_binding": spec["model_binding"],
        "symbolic_subject_binding": spec["subject_binding"], "resources": references,
        "checks": [references[ref["resource"]] for ref in ledger["research"]
                   if json.loads(materials[ref["resource"]])["operation"] == "symbolic_check"],
        "receiving_assessment": [audit_check(json.loads(materials[ref["resource"]]), materials)
            for ref in ledger["research"]
            if json.loads(materials[ref["resource"]])["operation"] == "symbolic_check"],
        "scope": "Original historical research with byte-integrity checks only. Original pass labels are not current complete-request qualification. No source-fidelity, independent proposal-check, phase or numerical-admission authority."}
    raw = encoded(association)
    files["symbolic-"+binding(raw)["sha256"]+".json"] = raw
    return list(files.items())


def read_check(record, resources, subject_binding):
    """Check payload joins after host-record selection; never establish origin or rerun mathematics."""
    if record.get("operation") != "symbolic_check" or record["subject_binding"] != subject_binding:
        raise ValueError("The check belongs to a different physical subject.")
    prefix = next(ref["resource"][:-len("check.json")] for ref in record["files"] if ref["resource"].endswith("/check.json"))
    payloads = {ref["resource"][len(prefix):]: resources[resolve(ref, resources)] for ref in record["files"]}
    expected = {"subject_binding": subject_binding, "request_binding": binding(payloads["request.json"])}
    report = read_scoped_check(payloads["check.json"], expected)
    result = json.loads(payloads["result.json"])
    if report["checks"][0]["findings"] != result or record["request_binding"] != expected["request_binding"]:
        raise ValueError("Check output or exact request binding changed.")
    if (report["checker"]["source_binding"] != binding(payloads["checker-sources.json"]) or
            json.loads(payloads["request.json"]) != json.loads(payloads["backend/request.json"])):
        raise ValueError("Checker source or submitted request differs from the retained calculation.")
    source_bindings = {name.removeprefix("backend/"): binding(raw) for name, raw in payloads.items() if name.startswith("backend/") and name.endswith(".jl")}
    if json.loads(payloads["checker-sources.json"]) != source_bindings:
        raise ValueError("Checker source bytes differ from their recorded bindings.")
    backend_files = {name.removeprefix("backend/"): raw for name, raw in payloads.items() if name.startswith("backend/")}
    if _read_result(result["execution"], backend_files) != result:
        raise ValueError("The report changed the original Julia mathematical output.")
    return report


def _read_result(execution, files):
    """Interpret retained process output without running or qualifying mathematics."""
    if execution["status"] != "completed":
        return {"status": execution["status"], "coverage": "not_established", "execution": execution}
    try:
        result = json.loads(files["output-result.json"])
        if not isinstance(result, dict) or not isinstance(result.get("status"), str):
            raise ValueError("Missing kernel result status.")
    except (ValueError, UnicodeError, KeyError):
        return {"status": "implementation_failure", "coverage": "not_established", "execution": execution,
                "reason": "Malformed output from the selected symbolic kernel."}
    return {**result, "execution": execution}


def audit_check(record, resources):
    """Expose known request-scope defects without changing original evidence.

    This is an audit of the retired operation contracts, not a new verifier or
    proof that every old implementation consumed everything it advertised.
    """
    ref = next(r for r in record["files"]
               if r["resource"].endswith("/request.json") and "/backend/" not in r["resource"])
    request = json.loads(resources[resolve(ref, resources)])
    operation = request["operation"]
    fields = {"check": {"branches"}, "solve": {"branches"},
              "transform": {"transformation"}, "stabilizers": {"ordering"},
              "quadratic": {"quadratic"}, "decompose": {"decomposition"},
              "projected_paths": {"paths"}}
    defects = []
    if operation not in fields:
        defects.append("Unknown historical operation; request coverage cannot be assessed.")
    else:
        unconsumed = set(request) - {"operation", "problem", "domain", "budgets"} - fields[operation]
        if unconsumed:
            defects.append("Unconsumed request fields: " + ", ".join(sorted(unconsumed)))
        if operation not in {"check", "solve"}:
            ignored = set(request.get("problem", {})) & {"relations", "unknown"}
            if ignored:
                defects.append("Unconsumed problem fields: " + ", ".join(sorted(ignored)))
    limits = ["Integrity checked; historical mathematics has not been requalified."]
    if operation == "projected_paths":
        limits.append("Selected projected path sums are not a complete effective Hamiltonian or an approximation error bound.")
    return {"request": ref, "operation": operation,
            "status": "scope_defect" if defects else "not_requalified",
            "defects": defects, "limitations": limits}

