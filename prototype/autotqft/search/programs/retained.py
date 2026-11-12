"""Read-only inventory of autoTQFT's own retained verified roots.

Sources: the colon-separated directories in ``AUTOTQFT_RETAINED_ROOTS`` (each
holding retained roots as immediate subdirectories) and the current run
root's ``validations`` and ``verification``. Complete proof-only N/F and
N/F/R inputs have product references and no asserted category identity. Exposes
only recorded scientific scope, never external status or novelty. Retention
does not establish source-blindness: an allowed root can contain literature
inputs. The launch owner selects roots under the study's information boundary.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import category as CATEGORY
from autotqft.evidence import files as FILES, construction as CONSTRUCTION, category_record as RECORD
from autotqft.evidence.exact_json import loads_source_json
from autotqft.identity import spine as FUSION
from autotqft.search.programs import AUTHORITY, parameters

def _roots(worker):
    candidates = []
    for entry in os.environ.get("AUTOTQFT_RETAINED_ROOTS", "").split(":"):
        if entry:
            candidates.append(Path(entry))
    if worker.run_root is not None:
        candidates.extend((worker.run_root / "validations", worker.run_root / "verification"))
    for base in candidates:
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if CATEGORY.marker(child) is not None:
                yield child


def _selected_roots(worker, pending):
    """Try current-record address hints first, without making them authority."""
    deferred = []
    for ordinal, directory in enumerate(_roots(worker), 1):
        if pending is not None:
            if not pending:
                return
            if CATEGORY.marker(directory) == RECORD.FILE:
                try:
                    hint = FILES.read_regular(directory / (RECORD.FILE + ".id")).decode("ascii")
                except (OSError, ValueError):
                    hint = None
                if hint is not None and hint not in pending:
                    deferred.append((ordinal, directory))
                    continue
        yield ordinal, directory
    # Hints can be absent/stale or the selected original can be damaged. Resolve
    # remaining IDs from originals; a hint never permanently hides a repaired
    # or relocated product, and no cached verdict survives between observations.
    for ordinal, directory in deferred:
        if not pending:
            return
        yield ordinal, directory


def retained_roots(worker, *, result_ids=None, unavailable=None, include_representation=False,
                   include_mathematical_inputs=False, include_proof=False):
    """Yield checked roots individually; only consumers retain their selected data.

    A raw header is only a routing hint. Every selected result still crosses
    the complete evidence boundary, and its checked ID must match the request.
    No path/version cache can hide damage or a repaired result on a later call.
    Optional operational failures contain scan ordinals and exception types,
    never paths, raw exception text or negative category conclusions.
    Scan order is not scientific ordering; public inventories and deterministic
    proposal allocation use order_key after projecting/selecting their inputs.
    Mathematical inputs include recorded construction splittings even when an
    older proof used generic pentagons. This never changes that proof's inputs
    or certifies the supplied basis; fresh outputs check all their premises.
    Selected roots can also return the evidence owner's checked view for
    comparison. A result summary alone does not supply missing proof.
    """
    pending = None if result_ids is None else set(result_ids)
    for ordinal, directory in _selected_roots(worker, pending):
        # Each observation crosses the public evidence boundary. A path's old
        # verdict cannot authorize new bytes or permanently hide a repaired root.
        try:
            marker = CATEGORY.marker(directory)
            if result_ids is not None and marker != RECORD.FILE:
                if marker is None:
                    raise ValueError("retained category marker disappeared")
                identifier_key = "receipt_id" if marker == "RECEIPT.json" else "result_id"
                header = json.loads(FILES.read_regular(directory / marker))
                if not isinstance(header, dict) or header.get(identifier_key) not in result_ids:
                    continue
            inspected = CATEGORY.read(directory, include_construction=(
                include_representation or include_mathematical_inputs))
            result = inspected["result"]
            profile = inspected["proposition_profile"]
            proof_only = "provenance" not in inspected
            if result_ids is not None and inspected["result_reference"]["artifact_id"] not in result_ids:
                continue
            representation, mathematical_inputs = None, {}
            if include_mathematical_inputs:
                mathematical_inputs = CATEGORY.mathematical_inputs(inspected)
                spec = mathematical_inputs.pop("spec")
            else:
                spec = loads_source_json(inspected["complete_spec_raw"])
            information = inspected.get("construction")
            if include_representation and information is not None:
                representation = information.get("representation_data")
            if include_mathematical_inputs and not {"splitting_basis", "near_group_source"} & mathematical_inputs.keys():
                basis = CONSTRUCTION.splitting_basis(spec, information)
                if isinstance(basis, dict):
                    mathematical_inputs["splitting_basis"] = basis
            proof = inspected if include_proof else None
            result_id = inspected["result_reference"]["artifact_id"]
            del inspected
        except (OSError, ValueError) as exc:
            if unavailable is not None:
                unavailable.append({"input_ordinal": ordinal, "error_type": type(exc).__name__})
            # Expected unreadable evidence is not a category verdict. Programming
            # and resource failures propagate instead of becoming an empty pool.
            continue
        body = result.get("body", {})
        identity = body.get("braided_category_identity") or {}
        row = {
            "result_id": result_id,
            "reopened_by_evidence_owner": True,
            "directory": os.fspath(directory),
            "constructor_route": body.get("constructor_route"),
            "parameter_schema": body.get("parameter_schema"),
            "rank": len(spec.get("labels", [])),
            "identity_id": identity.get("id"),
            "identity_domain": identity.get("domain"),
            "categorical_profile": profile,
            "indexing": spec["indexing"],
            "complete_proof_only": proof_only,
            "rational_only": all(set(v) == {"rat"} for table in (spec.get("F", {}), spec.get("R", {})) for v in table.values()),
            "spec": spec,
        }
        if representation is not None:
            row["representation_data"] = representation
        if include_mathematical_inputs:
            row["mathematical_inputs"] = mathematical_inputs
        if include_proof:
            row["proof"] = proof
        if pending is not None:
            pending.discard(row["result_id"])
        yield row
        del row, spec


def order_key(row):
    return row.get("identity_id") or "", row.get("result_id") or ""


def public_view(row):
    return {k: row[k] for k in ("result_id", "constructor_route", "parameter_schema", "rank", "identity_id", "identity_domain", "rational_only", "reopened_by_evidence_owner", "categorical_profile", "indexing", "complete_proof_only") if k in row}


@parameters({"type": "object", "properties": {
    "include_structure": {"type": "boolean", "description": "Include labels, unit, full N, invertible group, adjoint/universal grading, stored self-braiding, transparency and centralizers; not full F/R or a physical symmetry certificate. Scalar products may use the configured exact backend. Matrix diagnostics outside the selected local exact fields have braiding_transparency.status=not_computed; the retained category and other structure remain available."}}})
def list_retained(params, worker, program):
    """List allowed complete roots and optional structure; access does not establish source-blindness."""
    del program
    include_structure = params.get("include_structure", False)
    if type(include_structure) is not bool:
        from autotqft.dshworker import WorkerRefused
        raise WorkerRefused("invalid_request", "include_structure must be boolean")
    unavailable = []
    rows = retained_roots(worker, unavailable=unavailable)
    output = []
    for row in rows:
        view = public_view(row)
        if include_structure:
            spec = row["spec"]
            braided = row.get("categorical_profile", "braided-fusion-category-validity@v1") == "braided-fusion-category-validity@v1"
            view["structure"] = {
                "labels": spec["labels"], "unit": spec["unit"], "N": spec["N"],
                "zero_N_implicit": True,
                "invertible_fusion_group": FUSION.invertible_fusion_group(spec),
                "fusion_grading": FUSION.fusion_grading(spec),
                "scope": "exact fusion structure in the retained basis; no inferred braiding or physical symmetry action",
            }
            if braided:
                view["structure"]["stored_self_braiding"] = {
                    key: value for key, value in spec["R"].items()
                    if key.split("|")[0] == key.split("|")[1]}
                try:
                    view["structure"]["braiding_transparency"] = FUSION.braiding_transparency(spec, allow_native=False)
                except ExactProductRequiresNative as exc:
                    view["structure"]["braiding_transparency"] = {"status": "not_computed", "reason": str(exc)}
                view["structure"]["unit_braiding_implicit_one" if spec["indexing"] == "scalar@v1"
                                  else "unit_braiding_implicit_identity"] = True
        output.append(view)
    output.sort(key=order_key)
    return {"authority": AUTHORITY, "retained": output, "unavailable_inputs": unavailable,
            "scope": "Observed completed-root markers only; unreadable inputs are not absent categories or negative verdicts."}
