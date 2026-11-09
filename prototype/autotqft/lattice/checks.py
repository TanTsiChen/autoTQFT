"""Scoped lattice checks over selected bytes, independent of research sessions.

These operations validate correspondence and preserve declared outcomes. They
neither qualify generated mathematics nor infer a low-energy phase.
"""

import hashlib
import json
import re


def binding(raw):
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def binds_inputs(report, references):
    """Match original input bytes; names and matches grant no scientific scope."""
    subject = report.get('subject') if isinstance(report, dict) else None
    return isinstance(subject, dict) and all(ref in subject.values() for ref in references)


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate check JSON key.")
            result[key] = value
        return result
    result = json.loads(raw, object_pairs_hook=pairs)
    json.dumps(result, allow_nan=False)
    return result


def subject_bindings(files):
    """Read named, byte-bound subjects; names carry no implicit scientific meaning."""
    index = _json(files["subject.json"])
    if not isinstance(index, dict) or not index:
        raise ValueError("Select at least one explicitly named check subject.")
    result = {}
    for name, ref in index.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("A check subject needs an explicit name.")
        if not isinstance(ref, dict) or set(ref) != {"name", "sha256", "byte_count"}:
            raise ValueError("A check subject needs a bound input file.")
        if (not isinstance(ref["name"], str) or type(ref["byte_count"]) is not int
                or not isinstance(ref["sha256"], str)):
            raise ValueError("Invalid check subject binding types.")
        expected = {k: ref[k] for k in ("sha256", "byte_count")}
        if (ref["name"] in {"subject.json", "brief.md", "inputs.json"}
                or ref["name"] not in files or binding(files[ref["name"]]) != expected):
            raise ValueError("Missing or changed check subject.")
        result[name] = expected
    return result


def read_scoped_check(raw, expected, *, require_roles=False):
    """Check a supplied review's structure and exact subject, not its science.

    A trusted check producer must qualify its own implementation and scope.
    These fields neither discover a checker nor authorize supplied code.
    """
    report = _json(raw)
    if (not isinstance(report, dict) or report.get("subject") != expected or
            report.get("phase_assessment") != "not_assessed"):
        label = "this model/source" if set(expected) == {"model_binding", "source_binding"} else "the exact subject"
        raise ValueError("Check must bind " + label + " and carry no phase assessment.")
    checker = report.get("checker")
    if (not isinstance(checker, dict) or not isinstance(checker.get("name"), str) or
            not checker["name"].strip() or not isinstance(checker.get("source_binding"), dict)):
        raise ValueError("A proposal check must identify its producer and source binding.")
    ref = checker["source_binding"]
    if (set(ref) != {"sha256", "byte_count"} or not isinstance(ref["sha256"], str) or
            not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]) or
            type(ref["byte_count"]) is not int or ref["byte_count"] < 1):
        raise ValueError("Invalid checker source binding.")
    checks = report.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError("A proposal check must preserve explicit scoped outcomes.")
    ids = set()
    for check in checks:
        if (not isinstance(check, dict) or any(not isinstance(check.get(k), str) or
                not check[k].strip() for k in ("id", "area", "status", "claim", "scope")) or
                check["id"] in ids or check["area"] not in {
                    "definition", "source_fidelity", "physical_constraint", "mechanism"} or
                check["status"] not in {"passed", "failed", "unsupported", "not_checked",
                                       "unresolved", "implementation_failure"} or
                "findings" not in check):
            raise ValueError("Malformed or unscoped proposal-check outcome.")
        ids.add(check["id"])
        role = check.get("role")
        if role is None and not require_roles:
            # Historical absence stays absent. Never infer a control from prose.
            continue
        if role == "subject_claim":
            if check.get("subject") != expected or "expected_status" in check:
                raise ValueError("A subject claim must bind this report's subject, without a control expectation.")
        elif role in {"control", "diagnostic"}:
            ref = check.get("subject")
            if (not isinstance(ref, dict) or set(ref) != {"resource", "sha256", "byte_count"}
                    or not isinstance(ref["resource"], str) or not ref["resource"].strip()
                    or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"])
                    or type(ref["byte_count"]) is not int or ref["byte_count"] < 1):
                raise ValueError("A control or diagnostic must bind its explicit input or proposition resource.")
            if (role == "control" and check.get("expected_status") not in {"passed", "failed"}
                    or role == "diagnostic" and "expected_status" in check):
                raise ValueError("Only a control specifies expected_status, either passed or failed.")
        else:
            raise ValueError("Every new check row needs role subject_claim, control or diagnostic.")
    return report



def read_check(raw, *, subject, read):
    """Read one report and its declared evidence, without any producer ledger.

    ``read(reference)`` supplies the original bytes in that report's namespace.
    Only selected evidence is followed. Request bindings, when present, retain
    the question and permitted inputs as well as the subject. Historical scoped
    reports remain readable without inventing missing request provenance.
    """
    report = read_scoped_check(raw, subject)
    # Qualification belongs to the receiver. Preserve any producer declaration
    # as context; neither its presence nor its wording qualifies this evidence.
    refs = {}
    def retain(ref):
        value = read(ref)
        if binding(value) != {k: ref[k] for k in ("sha256", "byte_count")}:
            raise ValueError("Missing or changed check evidence: " + ref["resource"])
        if ref["resource"] in refs and refs[ref["resource"]] != ref:
            raise ValueError("Conflicting check evidence bindings.")
        refs[ref["resource"]] = ref
        return value
    for name, ref in report.get("request", {}).items():
        retain({"resource": "inputs/" + name, **ref})
    evidence = report["evidence"]
    for ref in evidence:
        retain(ref)
    for row in report["checks"]:
        if row.get("role") in {"control", "diagnostic"} and row["subject"] not in evidence:
            raise ValueError("A check row's explicit subject is missing from its retained evidence.")
    if not any({k: ref[k] for k in ("sha256", "byte_count")} == report["checker"]["source_binding"]
               for ref in evidence):
        raise ValueError("The report omitted its bound checker source.")
    return {"report": report, "binding": binding(raw), "resources": list(refs.values()),
            "authority": "retention_only; qualification_required_separately"}
