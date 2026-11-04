"""Decide supported topological interpretations of an already verified NF/NFR.

No caller-selected profile or proposed Gram/twist is required. The mathematical
operation assumes complete category coherence; the retained-category entry owns
that original proof. It does not decide all braidings on an NF or a microscopic
realization. Each conclusion names its subject and its remaining uncertainty.
"""

import math
from pathlib import Path
import subprocess
import time

from autotqft.backends import julia_process
from autotqft.evidence import category_contract as CONTRACT, exact_json as JSON
from autotqft.verification.environment import scrub_source_blind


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
    CONTRACT.validate_complete_spec_v3(JSON.loads_source_json(raw), braided=braided)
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
        return {"status": "unresolved", "reason": reason, "scope": scope,
                **({"data":None} if spin_selection is not None else {"interpretations":{}})}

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
            return unresolved(julia_process.process_failure_detail(completed.returncode,
                completed.stderr[-4096:]))
        result = JSON.loads_source_json(completed.stdout)
        if type(result) is not dict or result.get("scope") != scope:
            raise ValueError("unusable qualification result")
        if spin_selection is not None:
            if (result.get("status") not in {"evaluated","unresolved"} or
                    (result["status"] == "evaluated" and type(result.get("data")) is not dict)):
                raise ValueError("unusable spin qualification result")
        elif (result.get("status") != "evaluated" or
                set(result.get("interpretations", {})) != {"state_sum", "bosonic_modular", "fermionic_anyon"}):
            raise ValueError("unusable qualification result")
        return result
    except (OSError, ValueError, RuntimeError, TimeoutError, subprocess.TimeoutExpired) as error:
        return unresolved(str(error))
