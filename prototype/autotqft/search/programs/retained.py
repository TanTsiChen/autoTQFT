"""Read-only inventory of autoTQFT's own retained verified roots.

Sources: the colon-separated directories in ``AUTOTQFT_RETAINED_ROOTS`` (each
holding retained roots as immediate subdirectories) and the current run
root's ``validations`` and ``verification``. Complete proof-only N/F and
N/F/R inputs have receipt IDs and no asserted category identity. Exposes
only recorded scientific scope, never external status or novelty. Retention
does not establish source-blindness: an allowed root can contain literature
inputs. The launch owner selects roots under the study's information boundary.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.evidence import files as FILES
from autotqft.identity import spine as FUSION
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.verification import closed_object as CLOSED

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
            if (child / "RESULT.json").is_file() or (child / "RECEIPT.json").is_file():
                yield child


def retained_roots(worker, *, result_ids=None, unavailable=None, include_representation=False,
                   include_mathematical_inputs=False, include_execution=False):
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
    Selected proof-only roots can also return their original execution for
    comparison. A complete result alone does not supply a missing proof closure.
    """
    for ordinal, directory in enumerate(_roots(worker), 1):
        # Each observation crosses the public evidence boundary. A path's old
        # verdict cannot authorize new bytes or permanently hide a repaired root.
        try:
            proof_only = not (directory / "RESULT.json").is_file()
            identifier_key = "receipt_id" if proof_only else "result_id"
            if result_ids is not None:
                header = json.loads(FILES.read_regular(directory / ("RECEIPT.json" if proof_only else "RESULT.json")))
                if not isinstance(header, dict) or header.get(identifier_key) not in result_ids:
                    continue
            representation, mathematical_inputs, execution = None, {}, None
            if proof_only:
                execution = CLOSED.reopen_closed_execution(directory)
                result = execution.receipt
                body = result["body"]
                profile = body["proposition_profile"]
                if (body["outcome"] != "PROVED" or profile not in {
                        "fusion-category-validity@v1", "braided-fusion-category-validity@v1"}):
                    raise ValueError("retained input requires a complete positive N/F or N/F/R proof")
                spec = json.loads(execution.artifact_bytes(body["subject"]["artifact_id"]))
                if include_mathematical_inputs:
                    for name, schemas in (
                            ("splitting_basis", (CLOSED.SPLITTING_BASIS_SCHEMA,)),
                            ("coefficient_coordinates", (CLOSED.COEFFICIENT_COORDINATES_SCHEMA,)),
                            ("near_group_source", CLOSED.NEAR_GROUP_SOURCE_SCHEMAS)):
                        for reference in body["execution_trace"][0]["evidence_artifacts"]:
                            if reference["artifact_schema"] in schemas:
                                mathematical_inputs[name] = json.loads(execution.artifact_bytes(reference["artifact_id"]))
                if not include_execution:
                    execution = None
            else:
                inspected = BRIDGE.inspect_retained_result(directory)
                result = inspected["result"]
                profile = {
                    "complete-exact-nf-presentation@v1": "fusion-category-validity@v1",
                    "complete-exact-nfr-presentation@v1": "braided-fusion-category-validity@v1",
                }[inspected["complete_presentation_reference"]["artifact_schema"]]
                spec = json.loads(inspected["complete_spec_raw"])
                if include_mathematical_inputs:
                    mathematical_inputs = dict(inspected["proof_inputs"])
                    if not {"splitting_basis", "near_group_source"} & mathematical_inputs.keys():
                        basis = BRIDGE.construction_splitting_basis(
                            spec, inspected["construction_data"]["construction"])
                        if basis is not None:
                            mathematical_inputs["splitting_basis"] = basis
                if include_representation and "construction_data" in inspected:
                    representation = inspected["construction_data"]["construction"]["body"].get("representation_data")
                del inspected
            if result_ids is not None and result.get(identifier_key) not in result_ids:
                continue
        except (OSError, ValueError) as exc:
            if unavailable is not None:
                unavailable.append({"input_ordinal": ordinal, "error_type": type(exc).__name__})
            # Expected unreadable evidence is not a category verdict. Programming
            # and resource failures propagate instead of becoming an empty pool.
            continue
        body = result.get("body", {})
        identity = body.get("braided_category_identity") or {}
        row = {
            "result_id": result.get(identifier_key),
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
        if include_execution and execution is not None:
            row["execution"] = execution
        yield row
        del row, spec, execution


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
                    view["structure"]["braiding_transparency"] = FUSION.braiding_transparency(spec)
                except ExactProductRequiresNative as exc:
                    view["structure"]["braiding_transparency"] = {"status": "not_computed", "reason": str(exc)}
                view["structure"]["unit_braiding_implicit_one" if spec["indexing"] == "scalar@v1"
                                  else "unit_braiding_implicit_identity"] = True
        output.append(view)
    output.sort(key=order_key)
    return {"authority": AUTHORITY, "retained": output, "unavailable_inputs": unavailable,
            "scope": "Observed completed-root markers only; unreadable inputs are not absent categories or negative verdicts."}
