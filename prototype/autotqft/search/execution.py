"""Resolve structured research parameters to independently verified products.

Direct mathematical callers can use the completion operations or closed_object
without research parameters. This small caller owns neither proof authority nor
a second category archive, candidate ledger, identity or execution state machine.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
import time
from types import MappingProxyType

from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.evidence import exact_json as CI, files as FILES, construction as CONSTRUCTION
from autotqft.evidence import category_contract as CONTRACT
from autotqft.search import presented as PRESENTED
from autotqft.verification import closed_object as CLOSED

from autotqft.completion import ConstructionUnsupported
from autotqft.search.candidate import ParameterRejected
from autotqft.search import braided_ty as BRAIDED_TY
from autotqft.search import quantum_group as QUANTUM_GROUP
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED_BICHARACTER
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.search.representation import DIHEDRAL, S3_DOUBLE, A4_DOUBLE, S3_TWISTED_DOUBLE, A4_TWISTED_DOUBLE, S4, A4_QUOTIENT_GAUGING


BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"


class FiniteSymmetryCompletionUnavailable(RuntimeError):
    """Construction did not finish; this says nothing about the proposal."""


# Research schema dispatch belongs here, above the mathematical operations.
# This table selects proposal adapters; it is not a constructor/plugin API
# for direct mathematical callers or a source of proof authority.
FAMILIES = MappingProxyType({
    constructor.PARAMETER_SCHEMA: MappingProxyType({
        "constructor": constructor, "route": constructor.CONSTRUCTOR_ROUTE,
        "label": label,
    })
    for constructor, label in (
        (POINTED_BICHARACTER, "pointed bicharacter"),
        (BRAIDED_TY.V4, "braided TY V4"), (BRAIDED_TY.E3, "braided TY E3"),
        (POINTED_QUADRATIC.V4, "pointed quadratic-form V4"),
        (POINTED_QUADRATIC.Z2_Z4, "pointed quadratic-form Z2 x Z4"),
        (SUBCATEGORY.FUSION, "full fusion subcategory"),
        (SUBCATEGORY.BRAIDED, "full braided fusion subcategory"),
        (DIHEDRAL, "dihedral representation"),
        (S3_DOUBLE, "untwisted S3 Drinfeld double"),
        (A4_DOUBLE, "untwisted A4 Drinfeld double"),
        (S3_TWISTED_DOUBLE, "cyclic-inflation twisted S3 double"),
        (A4_TWISTED_DOUBLE, "cyclic-inflation twisted A4 double"),
        (S4, "S4-ring tensor construction"),
        (A4_QUOTIENT_GAUGING, "parent-bound selected A4-in-S4 quotient gauging"),
        (POINTED_QUADRATIC.Z3_Z3, "pointed quadratic-form Z3 x Z3"),
        (QUANTUM_GROUP.A1, "A1/WZW"), (QUANTUM_GROUP.SO5, "odd metaplectic SO(5)"),
    )
})

def complete_parameter(parameter):
    """Dispatch one structured research proposal to its mathematical operation.

    File intake belongs to the candidate/evidence boundary. Constructors check
    mathematical inputs; verification owns coherence. No stratum, ruleset,
    source inventory or intermediate content-addressed documents are produced.
    Retained evidence is assembled by the evidence writer, not by completion.
    """
    try:
        family = FAMILIES[parameter["schema"]]
    except (KeyError, TypeError) as exc:
        raise ParameterRejected("unknown structured category parameter") from exc
    constructor = family["constructor"]
    try:
        # The typed mathematical parameter owns NF/NFR scope. Legacy generic
        # envelopes use scalar/braided defaults even for complete matrix NF;
        # those duplicate hints do not override the parameter or exact proof.
        return constructor.construct(parameter)
    except (ParameterRejected, ConstructionUnsupported):
        raise
    except Exception as exc:
        raise FiniteSymmetryCompletionUnavailable("constructor did not finish") from exc


def emit_progress(phase, state, message):
    event = {
        "schema": "scientific-operational-progress-event@v1-candidate",
        "lane": "finite_symmetry_verified_category",
        "context": "ONE_COMPLETE_CATEGORY",
        "phase": phase,
        "unit_kind": "CATEGORY_STAGE",
        "unit_id": "candidate",
        "unit_ordinal": 1,
        "unit_count": 1,
        "state": state,
        "message": message,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    try:
        sys.stderr.write("AUTOTQFT_PROGRESS " + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observed(phase, label, function, /, *args, **kwargs):
    emit_progress(phase, "STARTED", label + " entered")
    started = time.monotonic()
    try:
        result = function(*args, **kwargs)
    except Exception:
        emit_progress(
            phase, "FAILED", "%s failed; elapsed_seconds=%.3f" %
            (label, time.monotonic() - started))
        raise
    emit_progress(
        phase, "RETURNED", "%s returned; elapsed_seconds=%.3f" %
        (label, time.monotonic() - started))
    return result


def resolve_parameter(parameter):
    """Resolve a research parameter to mathematical data, not a result envelope."""
    construction = None
    for presentation in (PRESENTED.FUSION, PRESENTED.BRAIDED):
        if parameter["schema"] == presentation.PARAMETER_SCHEMA:
            spec = presentation.validate_parameter(parameter)["body"]["spec"]
            profile = presentation.PRESENTATION_PROFILE
            break
    else:
        construction = _observed("COMPLETE_PRESENTATION", "structured category construction",
                                 complete_parameter, parameter)
        spec = construction["body"]["spec"]
        constructor = FAMILIES[parameter["schema"]]["constructor"]
        profile = getattr(constructor, "PRESENTATION_PROFILE", BRAIDED_PRESENTATION_PROFILE)
    information = None if construction is None else {
        key: value for key, value in construction["body"].items() if key != "spec"}
    auxiliary = CONTRACT.auxiliary_inputs(parameter["body"])
    if not {"splitting_basis", "near_group_source"}.intersection(auxiliary):
        basis = CONSTRUCTION.splitting_basis(spec, information)
        if basis is not None:
            auxiliary["splitting_basis"] = basis
    spec, auxiliary = CONTRACT.split_input({"spec": spec, **auxiliary})
    return spec, profile, construction, auxiliary


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="resolve one structured parameter and retain its complete verification proof")
    parser.add_argument("parameter", type=Path, help="exact JSON structured research parameter")
    parser.add_argument("output", type=Path, help="fresh complete-proof directory")
    arguments = parser.parse_args(argv)
    # Refuse a bad destination before entering construction or a native verifier.
    direct, _resolved = FILES.resolve_output_path(
        arguments.output, Path(__file__).resolve().parents[3], "complete category output")
    target = Path(direct)
    if os.path.lexists(target) or target.parent.is_symlink() or not target.parent.is_dir():
        raise ValueError("complete category output must be one fresh path")
    parameter = CI.loads_exact_json(FILES.read_regular(
        arguments.parameter, "structured category parameter").decode("utf-8"))
    spec, profile, construction, auxiliary = resolve_parameter(parameter)
    raw = CI.canonical_bytes(spec)
    reference = COMPLETION_CONTRACT.artifact_reference(raw, profile)
    braided = profile == BRAIDED_PRESENTATION_PROFILE
    inputs = {argument: CI.canonical_bytes(auxiliary[key]) for key, argument in (
        ("splitting_basis", "splitting_basis_raw"),
        ("coefficient_coordinates", "coefficient_home_raw"),
        ("near_group_source", "near_group_source_raw")) if key in auxiliary}
    execution = _observed(
        "QUALIFIED_EXACT_VERIFICATION", "closed-presentation verifier",
        CLOSED.execute_closed_presentation, reference, raw,
        "braided_fusion_category" if braided else "fusion_category",
        scalar_only=braided and spec["indexing"] == "scalar@v1", **inputs)
    _observed("RETAIN_COMPLETE_VERIFICATION", "complete verification evidence",
              CLOSED.persist_closed_execution, execution, target)
    outcome = execution.receipt["body"]["outcome"]
    if outcome == "PROVED" and construction is not None:
        CONSTRUCTION.retain(target, execution,
                            {key: value for key, value in construction["body"].items() if key != "spec"})
    print(CI.canonical_json({
        "receipt_id": execution.receipt["receipt_id"], "verification_outcome": outcome,
        "proposition_profile": execution.receipt["body"]["proposition_profile"],
        "category_identity_computed": False, "release_authority": False,
    }))
    return 0 if outcome == "PROVED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
