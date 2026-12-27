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
import math
import os
from pathlib import Path

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence import category as CATEGORY
from autotqft.evidence import files as FILES, construction as CONSTRUCTION, category_record as RECORD
from autotqft.evidence import reference as REFERENCE
from autotqft.evidence.exact_json import loads_source_json
from autotqft.identity import spine as FUSION
from autotqft.realization.resource_read import JSON_SELECTION, text_page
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


def read_qualification(run_root, entry, ordinal):
    """Read the original derived bytes for a selected Worker occurrence."""
    from autotqft.search.candidate import resolve_file

    name = f"tqft/{ordinal:04d}.json"
    if entry.get("ordinal") != ordinal or entry.get("path") != name:
        raise ValueError("TQFT report ordinal or location changed")
    raw = FILES.read_regular(Path(resolve_file(run_root, name)))
    if entry.get("reference") != REFERENCE.build(name, "tqft-qualification@v1", raw):
        raise ValueError("TQFT report bytes changed")
    return raw


_ID = {"type": "string", "minLength": 1}
_GRAM = {"type": "object", "minProperties": 1, "description":
         "Optional complete exact Gram matrices keyed by a|b|c, including unit channels. "
         "For non-orthonormal fusion bases. These are proposals checked by the verifier.",
         "additionalProperties": {"type": "array", "items": {"type": "array", "items": {"type": "object"}}}}


@parameters({"type": "object", "additionalProperties": False, "required": ["result_id"],
             "properties": {
                 "result_id": {**_ID, "description": "The retained_root_reference from a positive validation, or a result_id from list_retained."},
                 "gram": _GRAM,
                 "seconds": {"type": "number", "exclusiveMinimum": 0},
                 "spin": {"type": "object", "additionalProperties": False,
                          "description": "Only for a selected torus spin refinement with a second complete proof. Map every parent label to its extension label in the same fusion bases.",
                          "required": ["extension_id", "fermion", "embedding"],
                          "properties": {"extension_id": _ID, "fermion": _ID, "extension_gram": _GRAM,
                                         "embedding": {"type": "object", "additionalProperties": _ID}}}}})
def qualify_tqft(params, worker, program):
    """Identify bosonic S,T or fermionic orbit S,T² for verified general N/F/R. Optional spin selects a modular extension."""
    from autotqft.dshworker import WorkerRefused
    from autotqft.evidence import tqft
    from autotqft.search.execution import forward_progress
    import jsonschema

    if not jsonschema.Draft202012Validator(qualify_tqft.parameters).is_valid(params):
        raise WorkerRefused("invalid_request", "Select a retained result_id and optionally a complete spin selection.")
    seconds = params.get("seconds")
    if seconds is not None and (type(seconds) not in (int, float) or not math.isfinite(seconds)):
        raise WorkerRefused("invalid_request", "Use a positive finite allowance or omit seconds.")
    if worker.run_root is None:
        raise WorkerRefused("invalid_request", "A run root is required to retain the qualification report.")
    target, spin = params["result_id"], params.get("spin")
    if spin is not None and "gram" in params:
        raise WorkerRefused("invalid_request", "A spin calculation tests the extension. Use spin.extension_gram.")
    ids = {target} if spin is None else {target, spin["extension_id"]}
    selected = {r["result_id"]: (r["proof"], r["spec"])
                for r in retained_roots(worker, result_ids=ids, include_proof=True)}
    if set(selected) != ids:
        raise WorkerRefused("invalid_request", "Select readable positive proofs from list_retained or this run.")

    def progress(event):
        forward_progress((json.dumps(event) + "\n").encode())

    try:
        if spin is None:
            result = tqft.qualify_checked(selected[target], gram=params.get("gram"), seconds=seconds, progress=progress)
        else:
            result = tqft.qualify_spin_checked(
                selected[target], selected[spin["extension_id"]],
                fermion=spin["fermion"], embedding=spin["embedding"],
                extension_gram=spin.get("extension_gram"), seconds=seconds, progress=progress)
    except ValueError as error:
        raise WorkerRefused("invalid_request", str(error)) from error
    if (result["retained_result_reference"]["artifact_id"] != target or
            spin is not None and result["extension_result_reference"]["artifact_id"] != spin["extension_id"]):
        raise WorkerRefused("invalid_request", "The selected proof changed during qualification.")
    records = worker.ledger.setdefault("tqft_reports", [])
    ordinal = len(records) + 1
    name = f"tqft/{ordinal:04d}.json"
    raw = json.dumps(result, ensure_ascii=True, allow_nan=False, sort_keys=True).encode()
    folder = worker.run_root / "tqft"
    folder.mkdir(exist_ok=True)
    if folder.is_symlink():
        raise WorkerRefused("invalid_request", "The report directory must be local to this run.")
    entry = {"ordinal": ordinal, "path": name, "result_id": target,
             "reference": REFERENCE.build(name, "tqft-qualification@v1", raw),
             "scope": result["scope"], "status": result["status"]}
    if spin is not None:
        entry["extension_id"] = spin["extension_id"]
    FILES.write_bytes_new(worker.run_root / name, raw)
    records.append(entry)
    index = tqft.report_index(result)
    usage = ("Read index.direct.observables or index.spin_torus.observables using read_tqft. "
             "For fermions specify torus spin structure and parity. Resolving periodic-periodic parity needs extra data.")
    if spin is not None or index.get("direct", {}).get("status") == "interpreted":
        usage += " For numerical values use read_tqft with view=numerical and json_path=[]."
        if spin is not None:
            usage += " Read torus_ground_space for parity counts and maps for spin-sector S and T."
    return {"authority": AUTHORITY, **entry, "index": index, "usage": usage}


def _numerical_view(worker, source, field):
    """Render at most one requested observable after the caller verifies the original bytes."""
    from autotqft.evidence import tqft

    cached = getattr(worker, "_numerical_tqft_view", None)
    views = cached[1] if cached is not None and cached[0] == source else {}
    if field in views:
        return views[field]
    if None in views:
        predictions = json.loads(views[None])
    else:
        predictions = tqft.numerical_predictions(json.loads(source), field=field)
    if field is not None and field not in predictions:
        raise ValueError("The requested numerical field is unavailable.")
    value = predictions if field is None else predictions[field]
    rendered = json.dumps(value, sort_keys=True, allow_nan=False).encode()
    if predictions["status"] == "available":
        views[field] = rendered
        worker._numerical_tqft_view = (source, views)
    return rendered


@parameters({"type": "object", "additionalProperties": False, "required": ["ordinal", "json_path"],
             "properties": {"ordinal": {"type": "integer", "minimum": 1},
                            "view": {"type": "string", "enum": ["exact", "numerical"],
                                     "description": "Defaults to exact. Numerical shows direct or selected spin predictions."},
                            "offset": {"type": "integer", "minimum": 0},
                            "characters": {"type": "integer", "minimum": 1},
                            "json_path": {**JSON_SELECTION,
                                          "description": "Keys and zero-based indices in the selected view. Use [] for its root."}}})
def read_tqft(params, worker, program):
    """Read an exact report or its numerical predictions. Follow next_offset for additional pages."""
    from autotqft.dshworker import WorkerRefused

    ordinal, path = params.get("ordinal"), params.get("json_path")
    view = params.get("view", "exact")
    reports = worker.ledger.get("tqft_reports", [])
    if (view not in ("exact", "numerical") or set(params) - {"ordinal", "json_path", "offset", "characters", "view"} or
            any(type(params.get(key, minimum)) is not int or params.get(key, minimum) < minimum
                for key, minimum in (("offset", 0), ("characters", 1))) or type(ordinal) is not int or
            not 1 <= ordinal <= len(reports) or type(path) is not list):
        raise WorkerRefused("invalid_request", "Select a report ordinal and a JSON path.")
    entry = reports[ordinal - 1]
    try:
        raw = read_qualification(worker.run_root, entry, ordinal)
    except (ValueError, OSError) as error:
        raise WorkerRefused("invalid_request", "Original TQFT report is unavailable or changed.") from error
    reference = {"reference": entry["reference"]}
    selection = params
    try:
        if view == "numerical":
            if path and not isinstance(path[0], str):
                raise ValueError("A numerical prediction path starts with a field name.")
            # Status and failure reason describe conversion of the full view.
            field = path[0] if path and path[0] not in ("status", "reason") else None
            raw = _numerical_view(worker, raw, field)
            depth = 0 if field is None else 1
            selection = {**params, "json_path": path[depth:]}
            reference = {"view": view, "source_reference": entry["reference"], "binding_path": path[:depth]}
        page = text_page(raw, selection, default_characters=8000, max_characters=8000)
        if view == "numerical":
            page["json_path"] = path
    except ValueError as error:
        raise WorkerRefused("invalid_request", str(error)) from error
    return {"authority": AUTHORITY, "ordinal": ordinal, **reference, **page}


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
