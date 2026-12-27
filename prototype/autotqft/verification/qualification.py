"""Decide supported topological interpretations of an already verified NF/NFR.

No caller-selected profile or proposed Gram/twist is required. The mathematical
operation assumes complete category coherence; the retained-category entry owns
that original proof. It does not decide all braidings on an NF or a microscopic
realization. Each conclusion names its subject and its remaining uncertainty.
"""

import logging
import math
from pathlib import Path
import subprocess
import time

from autotqft.backends import exact_algebraic as EXACT, julia_process
from autotqft.evidence import category_contract as CONTRACT, exact_json as JSON
from autotqft.verification.environment import scrub_source_blind


_DIRECT = {"bosonic_modular": "bosonic_unitary_modular",
           "fermionic_anyon": "fermionic_super_modular"}


def _missing_braiding():
    """A validated NF input limitation, independent of qualification execution."""
    return {"status": "unsupported", "reason": "Direct interpretation requires a supplied braiding."}


def _ribbon_coordinates(checks, labels, unit):
    """Read the native ribbon coordinates needed for a decision about transparency."""
    center = checks["transparent_simple_objects"]
    if (checks["ribbon"]["outcome"] != "PROVED" or type(center) is not list
            or unit not in center or len(set(center)) != len(center) or not set(center) <= set(labels)):
        raise ValueError("Invalid transparent sector")
    coordinates = {"labels": labels, "unit": unit, "transparent_simple_objects": center}
    for name, source in (("twists", checks["ribbon"]), ("quantum_dimensions", checks["spherical"])):
        values = source[name]
        if type(values) is not dict or values.keys() != set(labels):
            raise ValueError(f"Incomplete native {name}")
        coordinates[name] = [EXACT.validate_literal(values[a]) for a in labels]
    return coordinates


def _physical_decision(result, labels, unit):
    """Classify the supplied braiding once, alongside the exact native checks."""
    branches = result["interpretations"]
    checks = result["checks"]
    unitary, spherical = result["unitarizable"], result["spherical"]
    if type(checks) is not dict or type(branches) is not dict or set(branches) != {"state_sum", *_DIRECT}:
        raise ValueError("Incomplete native qualification")
    for decision in (unitary, spherical):
        if (type(decision["value"]) not in (bool, type(None)) or
                not isinstance(decision["reason"], str) or not decision["reason"].strip()):
            raise ValueError("Invalid native existence decision")
    for key, branch in branches.items():
        subject = "given_braiding" if key in _DIRECT else "Drinfeld_center_of_input"
        if (branch["subject"] != subject or branch["status"] not in ("PROVED", "DISPROVED", "UNRESOLVED")
                or not isinstance(branch["reason"], str) or not branch["reason"].strip()):
            raise ValueError("Invalid native qualification branch")

    if result["scope"] == "fixed_NF":
        return _missing_braiding()
    # A proved obstruction still applies if another mathematical check is unfinished.
    if unitary["value"] is False and checks["pseudo_unitary"] is not False:
        raise ValueError("Missing non-pseudounitarity obstruction")
    for decision in (unitary, spherical):
        if decision["value"] is False:
            return {"status": "inapplicable", "reason": decision["reason"]}
    if spherical["value"] is None:
        return {"status": "unresolved", "reason": spherical["reason"]}
    for key in _DIRECT:
        if branches[key]["status"] == "UNRESOLVED":
            return {"status": "unresolved", "reason": branches[key]["reason"]}
    coordinates = _ribbon_coordinates(checks, labels, unit)
    center = coordinates["transparent_simple_objects"]
    if all(branches[key]["status"] == "DISPROVED" for key in _DIRECT):
        if center == [unit]:
            raise ValueError("A trivial transparent sector cannot exclude both interpretations")
        return {"status": "inapplicable",
                "reason": "The transparent sector of the given braiding is neither trivial nor sVec."}
    if unitary["value"] is None:
        return {"status": "unresolved", "reason": unitary["reason"]}

    key, = (name for name in _DIRECT if branches[name]["status"] == "PROVED")
    branch = branches[key]
    data = branch["data"]
    proofs = ("pointed_unitarity", "metric", "identity_metric", "diagonal_metric", "full_metric")
    if (branch["unitary"] is not True or checks["pseudo_unitary"] is not True
            or checks["positive_dimensions"] is not True
            or not any(isinstance(checks.get(p), dict) and checks[p].get("outcome") == "PROVED" for p in proofs)):
        raise ValueError("Missing positive unitarity check")
    # Compare only the classification fields, distinguishing JSON booleans from integers.
    if JSON.canonical_json({k: data[k] for k in coordinates}) != JSON.canonical_json(coordinates):
        raise ValueError("Inconsistent ribbon classification data")
    if key == "fermionic_anyon":
        fermion = data["local_fermion"]
        if len(center) != 2 or fermion == unit or fermion not in center:
            raise ValueError("Invalid local fermion")
    elif center != [unit]:
        raise ValueError("A modular category must have trivial transparent sector")
    return {"status": "interpreted", "type": _DIRECT[key], "branch": key,
            "reason": branch["reason"]}


def check_spin_embedding(parent, extension, embedding):
    """Check a supplied same-fusion-basis embedding of two complete N/F/R inputs.

    Object order, annotations, scalar/matrix one-channel encodings, explicit
    zeros in N, implicit unit entries and exact field encodings are immaterial.
    Nontrivial gauge transport must be supplied in the input coordinates; this
    operation neither searches for nor disproves another possible embedding.
    The native spin operation separately checks the full fermion centralizer.
    """
    if (type(embedding) is not dict or set(embedding) != set(parent["labels"]) or
            any(type(a) is not str for a in embedding.values()) or
            len(set(embedding.values())) != len(embedding) or
            not set(embedding.values()) <= set(extension["labels"]) or
            embedding[parent["unit"]] != extension["unit"]):
        raise ValueError("spin refinement needs an injective unit-preserving map of every parent simple")
    selected = set(embedding.values())
    fusion = CONTRACT.fusion_coefficients
    if {tuple(embedding[a] for a in k):v for k,v in fusion(parent["labels"],parent["N"]).items()} != {
            k:v for k,v in fusion(extension["labels"],extension["N"]).items() if k[0] in selected and k[1] in selected}:
        raise ValueError("supplied spin embedding does not preserve the full fusion products")
    for table,arity,width in (("F",6,4),("R",3,2)):
        views = []
        for spec,transport in ((parent,embedding),(extension,{a:a for a in extension["labels"]})):
            rows = {}
            for key,value in CONTRACT.iter_symbol_coordinates(spec,table):
                parts = key.split("|")
                labels = [transport[a] for a in parts[:arity]]
                if not set(labels) <= selected:
                    continue
                indices = parts[arity:] if spec["indexing"] == "multiplicity@v2" else ["1"]*width
                rows["|".join(labels+indices)] = value
            views.append(dict(spec,unit=extension["unit"],indexing="multiplicity@v2",**{table:rows}))
        if not CONTRACT.same_symbol_coordinates(*views,table):
            raise ValueError("supplied same-basis spin embedding does not preserve " + table)
    return [embedding[a] for a in parent["labels"]]


def qualify(spec, *, braided, metric_check=None, seconds=None, progress=None):
    """Qualify the fixed category by existing exact structural mathematics.

The optional allowance bounds this operation, not category validity. Negative
metric trials never imply non-unitarizability. A state-sum interpretation names
the center as its bulk subject, not a silent substitution for the supplied R.
Like the assumed coherence proof, an optional positive metric_check must already
have been checked on this exact presentation and scope. The public evidence
entry owns that association; this conditional mathematical call does not retain
or authenticate evidence. It does not take a caller's classification summary.
"""
    return _qualify(spec, braided=braided, metric_check=metric_check,
                    seconds=seconds, progress=progress)


def qualify_spin(extension, *, fermion, parent_labels, metric_check=None, seconds=None, progress=None):
    """Torus spin data conditional on a complete extension and parent embedding.

    The selected labels must be the fermion's entire centralizer. The public
    original-proof entry checks their same-basis N/F/R association; this call
    qualifies the extension and computes sectors, never searches for one.
    """
    if type(fermion) is not str or fermion not in extension["labels"]:
        raise ValueError("selected fermion must be an extension simple label")
    if (type(parent_labels) is not list or not parent_labels or
            any(type(a) is not str for a in parent_labels) or
            len(set(parent_labels)) != len(parent_labels) or
            not set(parent_labels) <= set(extension["labels"])):
        raise ValueError("parent embedding needs distinct extension simple labels")
    return _qualify(extension, braided=True, metric_check=metric_check,
                    seconds=seconds, progress=progress,
                    spin_selection={"fermion":fermion,"parent_labels":parent_labels})


def _qualify(spec, *, braided, metric_check, seconds, progress, spin_selection=None):
    if type(braided) is not bool:
        raise TypeError("qualification requires an explicit complete NF/NFR scope")
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise ValueError("qualification seconds must be positive and finite or omitted")
    raw = JSON.source_bytes(spec)
    presentation = JSON.loads_source_json(raw)
    CONTRACT.validate_complete_spec_v3(presentation, braided=braided)
    labels, unit = presentation["labels"], presentation["unit"]
    del presentation
    inputs = {"spec.json": raw}
    options = {}
    if metric_check is not None:
        if (type(metric_check) is not dict or metric_check.get("outcome") != "PROVED"
                or type(metric_check.get("data")) is not dict
                or metric_check["data"].get("compatible_unitarity") is not True):
            raise ValueError("reuse requires a proved compatible-metric predicate")
        options["metric_check"] = metric_check
    if spin_selection is not None:
        options["spin_selection"] = spin_selection
    if options:
        inputs["options.json"] = JSON.source_bytes(options)
    scope = "selected_spin_torus" if spin_selection is not None else (
        "fixed_NF_and_given_braiding" if braided else "fixed_NF")
    deadline = None if seconds is None else time.monotonic() + seconds
    repo = Path(__file__).resolve().parents[3]

    def observe(raw):
        if progress is not None:
            try:
                progress(JSON.loads_source_json(raw, allow_float=True))
            except Exception:
                pass

    def unresolved(reason):
        decision = {"status": "unresolved", "reason": reason}
        return dict(decision, scope=scope, **({"data": None} if spin_selection is not None
                    else {"interpretations": {}, "physical": decision if braided else _missing_braiding()}))

    try:
        environment = scrub_source_blind()
        with julia_process.staged_julia_inputs(inputs, prefix="autotqft-qualification-") as directory:
            command = julia_process.configured_julia_command(environment,
                repo / "prototype/jl/tqft_qualification.jl", Path(directory) / "spec.json",
                "NFR" if braided else "NF",
                *([Path(directory) / "options.json"] if options else []),
                repo=repo, deadline=deadline)
            completed = julia_process.capture_process(command, repo=repo, environment=environment,
                deadline=deadline, observe_stderr_line=observe, new_session=False)
        if completed.returncode:
            logging.getLogger(__name__).debug("Native qualification failed: %r", completed.stderr[-4096:])
            return unresolved("Native qualification failed with " +
                              julia_process.process_failure_detail(completed.returncode))
        result = JSON.loads_source_json(completed.stdout)
        if type(result) is not dict or result.get("scope") != scope:
            raise ValueError("unusable qualification result")
        if spin_selection is not None:
            if (result.get("status") not in {"evaluated","unresolved"} or
                    (result["status"] == "evaluated" and type(result.get("data")) is not dict)):
                raise ValueError("unusable spin qualification result")
        elif result.get("status") != "evaluated":
            raise ValueError("unusable qualification result")
        else:
            try:
                result["physical"] = _physical_decision(result, labels, unit)
            except (KeyError, TypeError, ValueError) as error:
                return unresolved(f"Incomplete native qualification result ({error})")
        return result
    except TimeoutError as error:
        return unresolved(str(error))
    except subprocess.TimeoutExpired:
        return unresolved("Native qualification timed out.")
    except (OSError, ValueError, RuntimeError) as error:
        logging.getLogger(__name__).debug("Native qualification unavailable", exc_info=True)
        return unresolved(f"Native qualification unavailable ({type(error).__name__}).")
