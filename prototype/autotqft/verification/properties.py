"""Optional mathematical properties of an already verified complete NF/NFR.

No coherence replay, construction, missing-structure solve or physical profile.
The caller supplies the positive parent proof; this operation is conditional on
that premise. A failed metric is not a non-unitarizability theorem. Ribbon and
compatible-ribbon properties refer to the supplied twists in this exact basis.
"""

from __future__ import annotations

import math
from pathlib import Path
import subprocess
import time

from autotqft.evidence import exact_json as JSON
from autotqft.evidence.category_contract import category_property_summary


def _native_structures(spec, *, braided, witnesses, deadline, progress):
    from autotqft.backends import julia_process
    from autotqft.verification.environment import scrub_source_blind

    repo = Path(__file__).resolve().parents[3]
    environment = scrub_source_blind()

    def observe(raw):
        if progress is not None:
            progress(JSON.loads_source_json(raw, allow_float=True))

    with julia_process.staged_julia_inputs({
            "spec.json": JSON.source_bytes(spec), "witnesses.json": JSON.source_bytes(witnesses),
            }, prefix="autotqft-properties-") as directory:
        command = julia_process.configured_julia_command(environment,
            repo / "prototype/jl/category_properties.jl", Path(directory) / "spec.json",
            Path(directory) / "witnesses.json", "NFR" if braided else "NF", repo=repo, deadline=deadline)
        completed = julia_process.capture_process(command, repo=repo, environment=environment,
            deadline=deadline, observe_stderr_line=observe, new_session=False)
    if completed.returncode:
        return {"structure_execution": {"outcome": "UNRESOLVED",
            "reason": "native property process failed", "exit_code": completed.returncode,
            "stderr_tail": completed.stderr[-4096:].decode("utf-8", errors="replace")}}
    result = JSON.loads_source_json(completed.stdout, allow_float=True)
    if (type(result) is not dict or set(result) - {"metric", "ribbon", "unitary_ribbon", "transparency"}
            or any(type(row) is not dict or set(row) != {"outcome", "reason", "data"}
                   or row["outcome"] not in {"PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
                                              "UNSUPPORTED", "UNRESOLVED"}
                   or type(row["reason"]) is not str for row in result.values())):
        raise ValueError("unusable native property result")
    for name, row in result.items():
        if row["outcome"] != "PROVED":
            continue
        data = row["data"]
        if (type(data) is not dict or
                (name == "metric" and data.get("compatible_unitarity") is not True) or
                (name == "unitary_ribbon" and data.get("unitary_ribbon_compatibility") is not True) or
                (name == "ribbon" and (type(data.get("ribbon")) is not bool or data.get("balanced") is not True)) or
                (name == "transparency" and (type(data.get("transparent_simple_objects")) is not list or
                    any(a not in spec["labels"] for a in data["transparent_simple_objects"]) or
                    spec["unit"] not in data["transparent_simple_objects"]))):
            raise ValueError("native property result lacks its mathematical check data")
    return result


def assess(spec, *, braided, gram=None, twists=None, seconds=None, progress=None):
    """Assess selected extra structure, conditional on this complete parent.

    Transparency uses the existing exact local N/R operation; an unsupported
    coefficient field stays unknown. Supplied Gram/twist witnesses use the
    existing native predicates once. No witness is synthesized. The optional
    wall allowance bounds that native operation, not category validity. Ordinary
    category verification and cold readers never invoke this operation.
    """
    if type(braided) is not bool:
        raise TypeError("property checks require an explicit braided scope")
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0):
        raise ValueError("native property seconds must be positive and finite or omitted")
    checks = {}

    witnesses = {name: value for name, value in (("gram", gram), ("twists", twists)) if value is not None}
    selected = {name: value for name, value in witnesses.items() if name != "twists" or braided}
    if selected:
        try:
            selected = JSON.loads_source_json(JSON.source_bytes(selected), allow_float=True)
            deadline = None if seconds is None else time.monotonic() + seconds
            checks.update(_native_structures(spec, braided=braided, witnesses=selected,
                                             deadline=deadline, progress=progress))
        except (OSError, ValueError, TypeError, RuntimeError, TimeoutError, subprocess.TimeoutExpired) as error:
            checks["structure_execution"] = {"outcome": "UNRESOLVED", "reason": str(error),
                                              "error_type": type(error).__name__}

    if braided:
        from autotqft.identity.spine import braiding_transparency
        from autotqft.backends import algebraic_products as PRODUCTS
        try:
            if checks.get("transparency", {}).get("outcome") == "PROVED":
                center = checks["transparency"]["data"]
            else:
                center = braiding_transparency(spec, allow_native=False)
        except (ValueError, PRODUCTS.ExactProductRequiresNative) as error:
            checks["transparency"] = {"outcome": "UNRESOLVED", "reason": str(error)}
        else:
            checks["transparency"] = {"outcome": "PROVED", "data": center}
            labels = center["transparent_simple_objects"]
            if len(labels) == 2 and spec["unit"] in labels:
                f = next(a for a in labels if a != spec["unit"])
                square = [(c, n) for a, b, c, n in spec["N"] if a == b == f and n]
                if square == [(spec["unit"], 1)]:
                    key = "|".join((f, f, spec["unit"]))
                    if spec["indexing"] == "multiplicity@v2":
                        key += "|1|1"
                    try:
                        exchange = PRODUCTS.multiply([[spec["R"][key], {"rat": [1,1]}]], allow_native=False,
                            coefficient_fields=(spec.get("coefficient_field"), None))[0]
                    except (ValueError, PRODUCTS.ExactProductRequiresNative) as error:
                        checks["central_exchange"] = {"outcome": "UNRESOLVED", "reason": str(error)}
                    else:
                        checks["central_exchange"] = {"outcome": "PROVED", "object": f, "exchange": exchange}
    return {"properties": category_property_summary(spec, braided=braided, witnesses=witnesses, checks=checks),
            "checks": checks}
