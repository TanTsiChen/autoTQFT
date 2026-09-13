"""Target-aware comparison of frozen numerical results, with no execution tool."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

import jsonschema

from autotqft.realization.lattice_task import binding, json_text, read_task


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
REFS = {"type": "array", "items": TEXT, "minItems": 1, "uniqueItems": True}


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {},
                  "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import AUTHORITY, WorkerRefused
            if not jsonschema.Draft202012Validator(schema).is_valid(params):
                raise WorkerRefused("invalid_request", "Invalid comparison arguments.")
            try:
                return {"authority": AUTHORITY, **function(params, worker.comparison_session)}
            except (ValueError, KeyError) as exc:
                raise WorkerRefused("invalid_request", str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", "Comparison artifact operation failed.") from exc
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


class Session:
    def __init__(self, run_root, task_root):
        if not run_root or not task_root:
            raise ValueError("A fresh comparison session and prepared inputs are required.")
        manifest, inputs, raw_manifest = read_task(task_root, role="target_comparison")
        index = json.loads(inputs["handoff.json"])
        if (index["category_binding"] != binding(inputs["category.json"]) or
                index["model_binding"] != binding(inputs["proposal-model.json"])):
            raise ValueError("Comparison target/model does not match its handoff.")
        for ref in index["numerical_resources"].values():
            if binding(inputs[ref["name"]]) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Comparison numerical resource differs from its handoff.")
        analysis_ref = index["numerical"]["analysis"]
        analysis_name = index["numerical_resources"][analysis_ref["resource"]]["name"]
        if binding(inputs[analysis_name]) != {k: analysis_ref[k] for k in ("sha256", "byte_count")}:
            raise ValueError("Comparison initial analysis binding differs.")
        self.root = Path(run_root) / "comparison"
        self.root.mkdir(exist_ok=False)
        self.resources = {}
        self.kinds = {"inputs/" + e["name"]: e["kind"] for e in manifest["files"]}
        for name, raw in {**inputs, "inputs.json": raw_manifest}.items():
            self.store("inputs/" + name, raw)
        self.index = index
        self.ledger = {"input_binding": binding(raw_manifest), "assessment": None}

    def store(self, key, raw):
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        if any(p.is_symlink() for p in (self.root, path.parent, path)):
            raise ValueError("Comparison artifacts must be private regular files.")
        with path.open("xb") as stream:
            stream.write(raw)
        self.resources[key] = bytes(raw)
        return {"resource": key, **binding(raw)}


@verb()
def describe(params, session):
    """List target, proposal and frozen numerical resources; expose no numerical execution tools."""
    return {"role": "target_aware_comparison", "resources": [
        {"resource": key, "kind": session.kinds.get(key, "comparison_record"), **binding(raw)}
        for key, raw in session.resources.items()],
        "assessment_frozen": session.ledger["assessment"] is not None,
        "attempts": deepcopy(session.index["numerical"]["attempts"]),
        "limits": "Frozen text evidence only; no raw-state estimator, numerical execution, upstream writes or phase admission."}


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": {"type": "integer", "minimum": 1}}, ("resource",))
def read(params, session):
    """Read an explicit catalogue entry in bounded pages; never follow file paths or references."""
    key = params["resource"]
    if key not in session.resources:
        raise ValueError("Unknown resource; use describe.")
    raw = session.resources[key]
    if key.endswith(".pdf"):
        raise ValueError("PDF source bytes are retained; read the accompanying extracted text.")
    text = raw.decode("utf-8")
    start = params.get("offset", 0)
    if start > len(text):
        raise ValueError("Offset exceeds resource length.")
    end = min(len(text), start + min(params.get("characters", 8000), 8000))
    return {"resource": key, **binding(raw), "text": text[start:end], "offset": start,
            "total_characters": len(text), "next_offset": end if end < len(text) else None}


RELATIONS = ["compatible", "tension", "unresolved", "not_measured", "inapplicable"]

# The existing NUMERICAL_EVIDENCE_ASSESSMENT@v1 axes in docs/CORE_MODEL.md.
ASSESSMENT_AXES = {
    "direction": ["SUPPORTS_TARGET", "DISFAVORS_TARGET", "MIXED_EVIDENCE", "NO_DIRECTIONAL_EVIDENCE", "NOT_ASSESSED"],
    "discrimination": ["DISTINGUISHES_TARGET_WITHIN_TESTED_SET", "COMPATIBLE_WITH_MULTIPLE_HYPOTHESES",
                       "TARGET_NOT_COMPATIBLE", "NO_VALID_COMPARISON", "NOT_ASSESSED"],
    "robustness": ["ROBUST_ACROSS_REGISTERED_ANALYSES", "ANALYSIS_SENSITIVE", "CONFLICTING_ANALYSES", "NOT_ASSESSED"],
    "data_adequacy": ["ADEQUATE_FOR_REGISTERED_PROTOCOL", "INSUFFICIENT_DATA", "OUT_OF_DOMAIN",
                      "INVALID_OR_CORRUPT_DATA", "NOT_ASSESSED"],
}

SUMMARY = {"type": "object", "additionalProperties": False,
           "required": ["hypothesis", "scope", "assessment", "evidence_strength", "reasoning", "limitations"],
           "properties": {**{key: TEXT for key in (
               "hypothesis", "scope", "evidence_strength", "reasoning", "limitations")},
               "assessment": {"type": "object", "additionalProperties": False,
                              "required": list(ASSESSMENT_AXES),
                              "properties": {key: {"type": "string", "enum": values}
                                             for key, values in ASSESSMENT_AXES.items()}}},
           "description": "Candidate-level interpretation of all scoped comparisons, including missing evidence. "
                          "Describe evidence strength with its basis; no acceptance score or calibrated probability is implied."}

CLAIM = {"type": "object", "additionalProperties": False,
         "required": ["claim", "assumptions", "relation", "reasoning", "limitations", "target_resources", "evidence_resources"],
         "properties": {"claim": TEXT, "assumptions": TEXT, "reasoning": TEXT, "limitations": TEXT,
                        "relation": {"type": "string", "enum": RELATIONS},
                        "target_resources": REFS, "evidence_resources": REFS}}


@verb({"summary": SUMMARY, "comparisons": {"type": "array", "items": CLAIM, "minItems": 1},
       "alternatives": TEXT, "missing_evidence": TEXT, "feedback": TEXT},
      ("summary", "comparisons", "alternatives", "missing_evidence", "feedback"))
def assess(params, session):
    """Freeze a scoped candidate summary, comparisons and alternatives; no phase or admission verdict.

    The summary must account for every comparison and remaining limitation.
    Compatible observations need not identify a TQFT. Evidence strength describes
    this hypothesis at this scope, never a count of passed checks or model confidence.
    """
    if session.ledger["assessment"] is not None:
        raise ValueError("Comparison is frozen; a later assessment needs a fresh session.")
    comparisons = deepcopy(params["comparisons"])
    for row in comparisons:
        for field, kinds in (("target_resources", {"category", "physical_interpretation", "reference"}),
                             ("evidence_resources", {"blind_feedback", "reference"})):
            refs = []
            for key in row[field]:
                if key not in session.resources or session.kinds.get(key) not in kinds:
                    raise ValueError("Comparison must cite available resources of the declared kind.")
                refs.append({"resource": key, **binding(session.resources[key])})
            row[field] = refs
    record = {"role": "target_aware_comparison", "input_binding": session.ledger["input_binding"],
              "proposal": session.index["proposal"],
              "original_analysis": session.index["numerical"]["analysis"],
              "all_numerical_runs": session.index["numerical"]["runs"],
              "exposure": "Target, proposal and frozen numerical data; no new numerical execution.",
              **params, "comparisons": comparisons,
              "authority": "target_informed_interpretation_not_phase_or_admission_verdict"}
    ref = session.store("assessment.json", json_text(record).encode())
    session.ledger["assessment"] = ref
    return {**ref, "status": "frozen", "comparison_count": len(comparisons)}
