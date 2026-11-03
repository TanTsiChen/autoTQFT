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
    if type(braided) is not bool:
        raise TypeError("qualification requires an explicit complete NF/NFR scope")
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise ValueError("qualification seconds must be positive and finite or omitted")
    raw = JSON.source_bytes(spec)
    CONTRACT.validate_complete_spec_v3(JSON.loads_source_json(raw), braided=braided)
    inputs = {"spec.json": raw}
    if metric_check is not None:
        if (type(metric_check) is not dict or metric_check.get("outcome") != "PROVED"
                or type(metric_check.get("data")) is not dict
                or metric_check["data"].get("compatible_unitarity") is not True):
            raise ValueError("reuse requires a proved compatible-metric predicate")
        inputs["metric.json"] = JSON.source_bytes(metric_check)
    deadline = None if seconds is None else time.monotonic() + seconds
    repo = Path(__file__).resolve().parents[3]

    def observe(raw):
        if progress is not None:
            try:
                progress(JSON.loads_source_json(raw, allow_float=True))
            except Exception:
                pass

    def unresolved(reason):
        return {"status": "unresolved", "reason": reason, "interpretations": {},
                "scope": "fixed_NF_and_given_braiding" if braided else "fixed_NF"}

    try:
        environment = scrub_source_blind()
        with julia_process.staged_julia_inputs(inputs, prefix="autotqft-qualification-") as directory:
            command = julia_process.configured_julia_command(environment,
                repo / "prototype/jl/tqft_qualification.jl", Path(directory) / "spec.json",
                "NFR" if braided else "NF",
                *([Path(directory) / "metric.json"] if metric_check is not None else []),
                repo=repo, deadline=deadline)
            completed = julia_process.capture_process(command, repo=repo, environment=environment,
                deadline=deadline, observe_stderr_line=observe, new_session=False)
        if completed.returncode:
            return unresolved(julia_process.process_failure_detail(completed.returncode,
                completed.stderr[-4096:]))
        result = JSON.loads_source_json(completed.stdout)
        if (type(result) is not dict or result.get("status") != "evaluated" or
                result.get("scope") != ("fixed_NF_and_given_braiding" if braided else "fixed_NF") or
                set(result.get("interpretations", {})) != {"state_sum", "bosonic_modular", "fermionic_anyon"}):
            raise ValueError("unusable qualification result")
        return result
    except (OSError, ValueError, RuntimeError, TimeoutError, subprocess.TimeoutExpired) as error:
        return unresolved(str(error))
