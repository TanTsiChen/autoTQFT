"""Bridge between the exact SOS energy-bound lane and the ``lattice_numerics`` artifact contract.

``lattice_numerics`` (branch ``hu/lattice-numerics-architecture``) takes a Markdown
model specification plus a TOML/JSON run configuration as INPUT and emits typed
JSON artifacts wrapped in the ``artifact-base-v1`` envelope as OUTPUT: every
artifact binds run, producer, method, implementation, environment, the exact
model-snapshot hash, direct parents, numerical controls with semantic roles,
status, limitations, hashed payloads, and a type-specific ``data`` object.

This module makes the SOS lane a ``common``-method stage of that contract:

* INPUT: an exact Pauli Hamiltonian whose ``model_binding`` names the model
  snapshot (the lattice_numerics ``model_source`` block), an SDP problem,
  certificate, and receipt, optionally the ``energies``/``residuals`` of a
  ``low-energy-spectrum-v1`` artifact as untrusted estimates, and the
  repository-relative run directory;
* OUTPUT: a ``certified-energy-bound-v1`` artifact (proposed type) in the
  ``artifact-base-v1`` envelope, with the receipt, certificate, problem, and
  brackets as hashed JSON payloads under ``<run>/outputs/sos/``.

Nothing here grants authority.  A certified bound says only that the finite
Hamiltonian's ground energy in the declared scope is at least the replayed
value.  Spectrum entries are compared as estimates: an entry below the bound by
more than its declared residual is a refuted estimate, never a refuted bound.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Mapping, Sequence

import canonical_identity as CI
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


ARTIFACT_TYPE = "certified-energy-bound-v1"
SCHEMA_VERSION = "certified-energy-bound-v1"
METHOD = "common"
PRODUCER = {"kind": "stage", "component_id": "sos_ground_energy_bound_v1", "component_version": "candidate-2026-09-04"}
IMPLEMENTATION_ID = "sos_ground_energy_bound_python"
IMPLEMENTATION_VERSION = "v2-candidate"
REGISTRY_STATUS = "experimental"
ENVIRONMENT = {"environment_id": "sos-python", "declaration_path": "lattice_numerics/environments/sos-python/Project.toml"}
ENVIRONMENT_LIMITATION = ("environment declaration path is a placeholder: the SOS stage runs in the pinned Python "
                          "environment (requirements.txt plus optional requirements-sdp-solver.txt), not a Julia project")
PAYLOAD_ROLES = ("sos_problem", "sos_certificate", "sos_receipt", "sos_brackets")
DECIMAL_DIGITS = 12

_RUN_DIRECTORY = re.compile(r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*$")
_PARENT_PATH = re.compile(
    r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/"
    r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$")
_IDENTIFIER = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_ARTIFACT_TYPE = re.compile(r"^[a-z0-9][a-z0-9-]*-v[0-9]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ROLE_SEMANTICS = ("physical_scope", "lossless_transform", "search_control", "operational_stop")


class EnergyBoundBridgeRejected(ValueError):
    """The bridge input or the emitted artifact failed a typed contract check."""


def _reject(message: str) -> None:
    raise EnergyBoundBridgeRejected(message)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical(document: object) -> bytes:
    return CI.canonical_bytes(document)


# ---------------------------------------------------------------------------
# Input: spectrum entries as untrusted estimates
# ---------------------------------------------------------------------------

def literal_decimal(value: object) -> str:
    """The exact decimal literal of a float or numeric string (never a binary float)."""
    if isinstance(value, bool):
        _reject("spectrum value cannot be Boolean")
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            _reject("spectrum value must be finite")
        return repr(value)
    if isinstance(value, (int, Fraction)):
        return str(value)
    if isinstance(value, str):
        try:
            Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise EnergyBoundBridgeRejected("spectrum value %r is not a decimal or rational literal" % value) from exc
        return value
    _reject("spectrum value must be a number or numeric string")


def spectrum_estimates(
    hamiltonian: dict[str, object],
    energies: Sequence[object],
    *,
    energy_scope: dict[str, object] | None,
    method: str,
    evidence_binding: str,
) -> list[dict[str, object]]:
    """One ``variational-ground-energy-upper`` ESTIMATE per spectrum entry (literal value)."""
    if not isinstance(energies, (list, tuple)) or not energies:
        _reject("spectrum energies must be a nonempty list")
    return [
        SDP.build_variational_upper_candidate(
            hamiltonian, literal_decimal(energy), method=method,
            evidence_binding="%s#energies[%d]" % (evidence_binding, index), energy_scope=energy_scope)
        for index, energy in enumerate(energies)
    ]


# ---------------------------------------------------------------------------
# Output: the artifact-base-v1 envelope
# ---------------------------------------------------------------------------

def _validate_parents(parents: Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    result = []
    for parent in parents:
        if type(parent) is not dict or set(parent) != {"artifact_type", "artifact_id", "path", "sha256"}:
            _reject("parent artifact must have artifact_type, artifact_id, path, sha256")
        if not _ARTIFACT_TYPE.fullmatch(str(parent["artifact_type"])) or not _IDENTIFIER.fullmatch(str(parent["artifact_id"])):
            _reject("parent artifact type or id is malformed")
        if not isinstance(parent["path"], str) or not _PARENT_PATH.fullmatch(parent["path"]):
            _reject("parent artifact path must be a repository-relative lattice_numerics run payload path")
        if not isinstance(parent["sha256"], str) or not _SHA256.fullmatch(parent["sha256"]):
            _reject("parent artifact hash must be 64 lowercase hex characters")
        result.append(dict(parent))
    return result


def _validate_controls(controls: Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    result = []
    for control in controls:
        if type(control) is not dict or not {"name", "semantic_role", "value"} <= set(control) or not set(control) <= {"name", "semantic_role", "value", "units", "source"}:
            _reject("numerical control must have name, semantic_role, value and optional units/source")
        if not re.fullmatch(r"^[a-z][a-z0-9_]*$", str(control["name"])) or control["semantic_role"] not in _ROLE_SEMANTICS:
            _reject("numerical control name or semantic role is malformed")
        result.append(dict(control))
    return result


def _decimal_pair(value, field) -> dict[str, str]:
    return {"lower": value.decimal_lower_bound(DECIMAL_DIGITS), "upper": value.decimal_upper_bound(DECIMAL_DIGITS)}


def emit_energy_bound_artifact(
    *,
    run_id: str,
    run_directory: str,
    hamiltonian: dict[str, object],
    problem: dict[str, object],
    certificate: dict[str, object],
    receipt: dict[str, object],
    upper_evidence: Sequence[dict[str, object]] = (),
    residuals: Sequence[object] | None = None,
    parent_artifacts: Sequence[Mapping[str, object]] = (),
    numerical_controls: Sequence[Mapping[str, object]] = (),
    implementation_source_sha256: str | None = None,
    limitations: Sequence[str] = (),
) -> tuple[dict[str, object], dict[str, bytes]]:
    """Build the envelope and the canonical payload bytes keyed by repository-relative path.

    ``residuals`` optionally declares one nonnegative numerical enclosure per
    upper-evidence entry (for example an eigensolver residual norm); it is a
    caller-declared error model, not replayed evidence, and only affects the
    spectrum-consistency checks.
    """
    if not isinstance(run_id, str) or not _IDENTIFIER.fullmatch(run_id):
        _reject("run_id must be a lattice_numerics identifier")
    if not isinstance(run_directory, str) or not _RUN_DIRECTORY.fullmatch(run_directory):
        _reject("run_directory must match lattice_numerics/work/<model>/(ed|dmrg)/<run_id>")
    if not run_directory.endswith("/" + run_id):
        _reject("run_directory must end with the run_id")
    PH.validate_hamiltonian(hamiltonian)
    binding = hamiltonian["body"]["model_binding"]
    if binding is None or binding["model_snapshot_sha256"] is None:
        _reject("the Hamiltonian must carry a model_binding with the exact model snapshot hash")
    field = PH.hamiltonian_field(hamiltonian)
    fresh = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    if _canonical(fresh) != _canonical(receipt):
        _reject("supplied receipt does not reproduce under fresh replay")
    certified = fresh["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    lower = PH.parse_scalar(fresh["body"]["lower_bound"], field) if certified else None
    scope = problem["body"]["energy_scope"]
    if residuals is not None and len(residuals) != len(upper_evidence):
        _reject("one residual per upper-evidence entry is required when residuals are declared")
    brackets, checks, bracket_rows = [], [], []
    for index, upper in enumerate(upper_evidence):
        if not certified:
            break
        bracket = SDP.build_ground_energy_bracket(hamiltonian, problem, certificate, upper)
        brackets.append(bracket)
        upper_value = PH.parse_scalar(upper["body"]["upper_value"], field)
        row = {
            "index": index,
            "upper_evidence_id": upper["upper_evidence_id"],
            "grade": upper["body"]["grade"],
            "status": bracket["body"]["status"],
            "upper_value_decimal": _decimal_pair(upper_value, field),
            "width_decimal": _decimal_pair(upper_value - lower, field),
        }
        if residuals is None:
            check_status, criterion = "NOT_APPLICABLE", "no residual enclosure declared for this estimate"
        else:
            residual = field.embed(literal_decimal(residuals[index]))
            if residual < 0:
                _reject("residuals must be nonnegative")
            below = lower - upper_value
            check_status = "PASS" if below <= residual else "FAIL"
            criterion = "estimate >= certified_lower_bound - declared_residual"
            row["declared_residual"] = literal_decimal(residuals[index])
        checks.append({"check_id": "spectrum_entry_%d_not_below_certified_bound" % index,
                       "status": check_status, "observed": row["status"], "criterion": criterion})
        bracket_rows.append(row)
    refuted = [row["index"] for row, check in zip(bracket_rows, checks) if check["status"] == "FAIL"]
    evaluated = [check for check in checks if check["status"] != "NOT_APPLICABLE"]
    consistency = {
        "outcome": "UNRESOLVED" if not evaluated else ("AMBIGUOUS" if refuted else "PASS"),
        "checks": checks,
        "refuted_estimate_indices": refuted,
        "note": "an estimate below the certified bound is a refuted estimate, never a refuted bound",
    }
    output_root = run_directory + "/outputs/sos"
    payload_documents = {
        "sos_problem": (output_root + "/sdp_problem.json", problem),
        "sos_certificate": (output_root + "/sdp_certificate.json", certificate),
        "sos_receipt": (output_root + "/sdp_receipt.json", fresh),
        "sos_brackets": (output_root + "/ground_energy_brackets.json", {"schema": "ground-energy-bracket-list@v2-candidate", "brackets": brackets}),
    }
    payload_bytes = {path: _canonical(document) for path, document in payload_documents.values()}
    payloads = [
        {"role": role, "path": path, "media_type": "application/json", "sha256": _sha256(payload_bytes[path])}
        for role, (path, _) in payload_documents.items()
    ]
    source_sha = implementation_source_sha256 or _sha256(Path(SDP.__file__).read_bytes())
    if not _SHA256.fullmatch(source_sha):
        _reject("implementation source hash must be 64 lowercase hex characters")
    controls = _validate_controls(numerical_controls) + [
        {"name": "gram_basis_policy", "semantic_role": "physical_scope",
         "value": problem["body"]["basis_policy"], "source": "sdp-ground-energy-problem@v2-candidate"},
        {"name": "energy_scope", "semantic_role": "physical_scope", "value": scope,
         "source": "sdp-ground-energy-problem@v2-candidate"},
    ]
    declared_limitations = [ENVIRONMENT_LIMITATION,
                            "finite Hamiltonian only; no thermodynamic limit, gap, degeneracy, or phase claim",
                            "SDP optimality is not claimed; the bound is a replayed feasible dual"]
    for limitation in limitations:
        if not isinstance(limitation, str) or not limitation:
            _reject("limitations must be nonempty strings")
        if limitation not in declared_limitations:
            declared_limitations.append(limitation)
    if not certified:
        declared_limitations.append("the SOS stage did not certify a bound: " + str(fresh["body"]["rejection_reason"]))
    if residuals is None and upper_evidence:
        declared_limitations.append("spectrum estimates carry no declared residual enclosure; literal float values are compared")
    data = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "model_binding": dict(binding),
        "coefficient_field": problem["body"]["coefficient_field"],
        "energy_scope": scope,
        "problem_id": problem["problem_id"],
        "certificate_id": certificate["certificate_id"],
        "receipt_id": fresh["receipt_id"],
        "receipt_status": fresh["body"]["status"],
        "certificate_method": certificate["body"]["method"],
        "certified_lower_bound": None if lower is None else {"exact": PH.scalar_json(lower), "decimal": _decimal_pair(lower, field)},
        "brackets": bracket_rows,
        "spectrum_consistency": consistency,
        "claim_boundary": dict(SDP.RECEIPT_CLAIM_BOUNDARY),
        "authorities": dict(PH._FALSE_AUTHORITIES),
    }
    envelope = {
        "schema_version": SCHEMA_VERSION,
        "artifact_type": ARTIFACT_TYPE,
        "artifact_id": "certified-energy-bound-" + fresh["receipt_id"][-16:],
        "run_id": run_id,
        "producer": dict(PRODUCER),
        "method": METHOD,
        "implementation": {"implementation_id": IMPLEMENTATION_ID, "version": IMPLEMENTATION_VERSION,
                           "source_sha256": source_sha, "registry_status": REGISTRY_STATUS},
        "environment": dict(ENVIRONMENT),
        "model_snapshot_sha256": binding["model_snapshot_sha256"],
        "parent_artifacts": _validate_parents(parent_artifacts),
        "numerical_controls": controls,
        "status": "PASS" if certified else "FAILED",
        "limitations": declared_limitations,
        "payloads": payloads,
        "data": data,
    }
    _canonical(envelope)   # exact JSON only
    return envelope, payload_bytes


def write_payloads(repository_root: os.PathLike | str, envelope: dict[str, object], payload_bytes: Mapping[str, bytes]) -> list[Path]:
    """Write payloads to ``<root>/<repository-relative path>`` transactionally (temp file, verify, rename)."""
    root = Path(repository_root)
    written = []
    for payload in envelope["payloads"]:
        relative = payload["path"]
        data = payload_bytes[relative]
        if _sha256(data) != payload["sha256"]:
            _reject("payload bytes do not match the envelope hash for " + relative)
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_bytes(data)
        if _sha256(temporary.read_bytes()) != payload["sha256"]:
            _reject("payload readback hash mismatch for " + relative)
        os.replace(temporary, target)
        written.append(target)
    return written


def validate_energy_bound_artifact(
    envelope: object,
    *,
    hamiltonian: dict[str, object],
    problem: dict[str, object],
    certificate: dict[str, object],
    payload_bytes: Mapping[str, bytes],
) -> None:
    """Replay the artifact: envelope shape, payload hashes, receipt, bound, and brackets."""
    if type(envelope) is not dict or envelope.get("artifact_type") != ARTIFACT_TYPE:
        _reject("not a certified-energy-bound-v1 artifact")
    data = envelope["data"]
    fresh = SDP.verify_sdp_certificate(hamiltonian, problem, certificate)
    if data["receipt_id"] != fresh["receipt_id"] or data["receipt_status"] != fresh["body"]["status"]:
        _reject("artifact receipt does not replay")
    if (envelope["status"] == "PASS") != (fresh["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER):
        _reject("artifact status does not match the replayed receipt")
    if envelope["model_snapshot_sha256"] != hamiltonian["body"]["model_binding"]["model_snapshot_sha256"]:
        _reject("artifact model snapshot hash does not match the Hamiltonian binding")
    for payload in envelope["payloads"]:
        if payload["path"] not in payload_bytes or _sha256(payload_bytes[payload["path"]]) != payload["sha256"]:
            _reject("payload hash does not replay for " + payload["path"])
    receipt_path = next(p["path"] for p in envelope["payloads"] if p["role"] == "sos_receipt")
    if payload_bytes[receipt_path] != _canonical(fresh):
        _reject("receipt payload bytes do not replay")
    if fresh["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER:
        field = PH.hamiltonian_field(hamiltonian)
        lower = PH.parse_scalar(fresh["body"]["lower_bound"], field)
        if data["certified_lower_bound"]["exact"] != PH.scalar_json(lower):
            _reject("artifact certified bound does not replay")
        if data["certified_lower_bound"]["decimal"] != _decimal_pair(lower, field):
            _reject("artifact decimal enclosure does not replay")
    brackets_path = next(p["path"] for p in envelope["payloads"] if p["role"] == "sos_brackets")
    brackets = json.loads(payload_bytes[brackets_path])["brackets"]
    if len(brackets) != len(data["brackets"]):
        _reject("bracket count does not match")
    for row, bracket in zip(data["brackets"], brackets):
        if row["status"] != bracket["body"]["status"] or row["upper_evidence_id"] != bracket["body"]["upper_evidence_id"]:
            _reject("bracket rows do not replay")
    if data["authorities"] != PH._FALSE_AUTHORITIES:
        _reject("artifact cannot carry authority")
