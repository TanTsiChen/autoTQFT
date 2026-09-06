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
import importlib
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
PAYLOAD_FILES = {"sos_problem": "sdp_problem.json", "sos_certificate": "sdp_certificate.json",
                 "sos_receipt": "sdp_receipt.json", "sos_brackets": "ground_energy_brackets.json"}
BRACKET_LIST_SCHEMA = "ground-energy-bracket-list@v2-candidate"
DECIMAL_DIGITS = 12
# The verifier's source closure: every module whose bytes determine what the replay accepts.
IMPLEMENTATION_CLOSURE = ("canonical_identity", "exact_real_field_candidate", "pauli_hamiltonian_candidate",
                          "sdp_ground_energy_candidate", "lattice_numerics_energy_bound_bridge_candidate")
ENVELOPE_SCHEMA_PATH = Path(__file__).resolve().parent / "schemas" / "external" / "lattice_numerics" / "artifact-base-v1.schema.json"
MANDATORY_LIMITATIONS = (ENVIRONMENT_LIMITATION,
                         "finite Hamiltonian only; no thermodynamic limit, gap, degeneracy, or phase claim",
                         "SDP optimality is not claimed; the bound is a replayed feasible dual")
NO_RESIDUAL_LIMITATION = "spectrum estimates carry no declared residual enclosure; literal float values are compared"
UNCERTIFIED_LIMITATION_PREFIX = "the SOS stage did not certify a bound: "
CONSISTENCY_NOTE = "an estimate below the certified bound is a refuted estimate, never a refuted bound"

_RUN_DIRECTORY = re.compile(r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*$")
_PARENT_PATH = re.compile(
    r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/"
    r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$")
_PAYLOAD_PATH = re.compile(
    r"^(lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/([a-z0-9][a-z0-9._-]*))/outputs/sos/([a-z0-9_]+\.json)$")
_IDENTIFIER = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_ARTIFACT_TYPE = re.compile(r"^[a-z0-9][a-z0-9-]*-v[0-9]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ROLE_SEMANTICS = ("physical_scope", "lossless_transform", "search_control", "operational_stop")


class EnergyBoundBridgeRejected(ValueError):
    """The bridge input or the emitted artifact failed a typed contract check."""


class EnergyBoundBridgeUnavailable(RuntimeError):
    """An operational dependency (jsonschema, the vendored schema, a closure source) is missing; never a verdict."""


def _reject(message: str) -> None:
    raise EnergyBoundBridgeRejected(message)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_closure_sha256() -> str:
    """Hash of the verifier's source closure: module name and file hash of every ``IMPLEMENTATION_CLOSURE`` member."""
    digest = hashlib.sha256()
    for name in IMPLEMENTATION_CLOSURE:
        try:
            module = importlib.import_module(name)
            data = Path(module.__file__).read_bytes()
        except (ImportError, AttributeError, OSError, TypeError) as exc:
            raise EnergyBoundBridgeUnavailable("implementation closure member %s is unavailable: %s" % (name, exc)) from exc
        digest.update(name.encode("utf-8") + b"\n" + _sha256(data).encode("ascii") + b"\n")
    return digest.hexdigest()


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
    fresh = SDP.verify_energy_lower_bound(hamiltonian, problem, certificate)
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
        "note": CONSISTENCY_NOTE,
    }
    output_root = run_directory + "/outputs/sos"
    documents = {"sos_problem": problem, "sos_certificate": certificate, "sos_receipt": fresh,
                 "sos_brackets": {"schema": BRACKET_LIST_SCHEMA, "brackets": brackets}}
    payload_documents = {role: (output_root + "/" + PAYLOAD_FILES[role], documents[role]) for role in PAYLOAD_ROLES}
    payload_bytes = {path: _canonical(document) for path, document in payload_documents.values()}
    payloads = [
        {"role": role, "path": path, "media_type": "application/json", "sha256": _sha256(payload_bytes[path])}
        for role, (path, _) in payload_documents.items()
    ]
    source_sha = implementation_source_sha256 or source_closure_sha256()
    if not isinstance(source_sha, str) or not _SHA256.fullmatch(source_sha):
        _reject("implementation source hash must be 64 lowercase hex characters")
    controls = _validate_controls(numerical_controls) + [
        {"name": "gram_basis_policy", "semantic_role": "physical_scope",
         "value": problem["body"].get("basis_policy", problem["body"].get("formulation")), "source": problem["schema"]},
        {"name": "energy_scope", "semantic_role": "physical_scope", "value": scope,
         "source": problem["schema"]},
    ]
    declared_limitations = list(MANDATORY_LIMITATIONS)
    for limitation in limitations:
        if not isinstance(limitation, str) or not limitation:
            _reject("limitations must be nonempty strings")
        if limitation not in declared_limitations:
            declared_limitations.append(limitation)
    if not certified:
        declared_limitations.append(UNCERTIFIED_LIMITATION_PREFIX + str(fresh["body"]["rejection_reason"]))
    if residuals is None and upper_evidence and NO_RESIDUAL_LIMITATION not in declared_limitations:
        declared_limitations.append(NO_RESIDUAL_LIMITATION)
    data = {
        "hamiltonian_id": hamiltonian["hamiltonian_id"],
        "model_binding": dict(binding),
        "coefficient_field": hamiltonian["body"]["subject"]["coefficient_field"],
        "energy_scope": scope,
        "problem_id": problem["problem_id"],
        "certificate_id": certificate["certificate_id"],
        "receipt_id": fresh["receipt_id"],
        "receipt_status": fresh["body"]["status"],
        "certificate_method": certificate["body"].get("method", certificate["body"].get("formulation")),
        "certified_lower_bound": None if lower is None else {"exact": PH.scalar_json(lower), "decimal": _decimal_pair(lower, field)},
        "brackets": bracket_rows,
        "spectrum_consistency": consistency,
        "claim_boundary": dict(SDP.RECEIPT_CLAIM_BOUNDARY),
        "implementation_closure": list(IMPLEMENTATION_CLOSURE),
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
    """Write payloads to ``<root>/<repository-relative path>`` transactionally (temp file, verify, rename).

    Every path must be a lattice_numerics SOS output path of the envelope's run and must resolve
    strictly inside the root; a forged or escaping path rejects the whole write before any byte
    is written."""
    given_root = Path(repository_root)
    root = given_root.resolve()
    if type(envelope) is not dict or type(envelope.get("payloads")) is not list or not isinstance(envelope.get("run_id"), str):
        _reject("envelope payload list or run_id is missing")
    planned = []
    for payload in envelope["payloads"]:
        if type(payload) is not dict or not isinstance(payload.get("path"), str):
            _reject("payload entry must carry a path string")
        relative = payload["path"]
        match = _PAYLOAD_PATH.fullmatch(relative)
        if match is None or match.group(2) != envelope["run_id"]:
            _reject("payload path is not an SOS output path of this run: " + relative)
        if relative not in payload_bytes:
            _reject("no payload bytes supplied for " + relative)
        data = payload_bytes[relative]
        if _sha256(data) != payload.get("sha256"):
            _reject("payload bytes do not match the envelope hash for " + relative)
        target = given_root / relative
        if root not in target.resolve().parents:
            _reject("payload path escapes the repository root: " + relative)
        planned.append((target, data, payload["sha256"]))
    written = []
    for target, data, digest in planned:
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_bytes(data)
        if _sha256(temporary.read_bytes()) != digest:
            _reject("payload readback hash mismatch for " + str(target.name))
        os.replace(temporary, target)
        written.append(target)
    return written


def _envelope_validator():
    try:
        import jsonschema
    except ImportError as exc:
        raise EnergyBoundBridgeUnavailable("jsonschema is not importable; the envelope cannot be validated") from exc
    try:
        schema = CI.loads_exact_json(ENVELOPE_SCHEMA_PATH.read_text(encoding="utf-8"))
    except OSError as exc:
        raise EnergyBoundBridgeUnavailable("vendored artifact-base-v1 schema is unavailable: %s" % exc) from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _payload_paths(envelope: dict[str, object]) -> dict[str, str]:
    """Role -> path after checking roles, file names, media types, and one run directory bound to ``run_id``."""
    payloads = envelope["payloads"]
    if sorted(payload["role"] for payload in payloads) != sorted(PAYLOAD_ROLES):
        _reject("artifact payload roles must be exactly %s" % (PAYLOAD_ROLES,))
    run_directories, paths = set(), {}
    for payload in payloads:
        match = _PAYLOAD_PATH.fullmatch(payload["path"])
        if match is None:
            _reject("payload path is not a lattice_numerics SOS output path: " + payload["path"])
        run_directory, run_segment, file_name = match.groups()
        if run_segment != envelope["run_id"] or file_name != PAYLOAD_FILES[payload["role"]] or payload["media_type"] != "application/json":
            _reject("payload %s has a run, file name, or media type that does not match the artifact" % payload["role"])
        run_directories.add(run_directory)
        paths[payload["role"]] = payload["path"]
    if len(run_directories) != 1:
        _reject("payloads must share one run directory")
    return paths


_DATA_FIELDS = {"hamiltonian_id", "model_binding", "coefficient_field", "energy_scope", "problem_id", "certificate_id",
                "receipt_id", "receipt_status", "certificate_method", "certified_lower_bound", "brackets",
                "spectrum_consistency", "claim_boundary", "implementation_closure", "authorities"}


def validate_energy_bound_artifact(
    envelope: object,
    *,
    hamiltonian: dict[str, object],
    problem: dict[str, object],
    certificate: dict[str, object],
    payload_bytes: Mapping[str, bytes],
    implementation_source_sha256: str | None = None,
) -> None:
    """Replay the artifact completely against the supplied inputs; any mismatch is a rejection.

    Checks, in order: envelope schema; fixed schema/producer/method/environment identity and the
    implementation identity whose hash covers the verifier's source closure; Hamiltonian binding;
    fresh receipt replay, status, and artifact id; data fields against the supplied documents;
    payload roles, paths, hashes, and BYTE equality of the problem, certificate, and receipt
    payloads with the supplied documents; every bracket document and its summary row; the
    spectrum-consistency checks; controls, parents, limitations, and false authorities.
    """
    if type(envelope) is not dict or envelope.get("artifact_type") != ARTIFACT_TYPE:
        _reject("not a certified-energy-bound-v1 artifact")
    errors = sorted(_envelope_validator().iter_errors(envelope), key=lambda error: list(error.absolute_path))
    if errors:
        _reject("envelope violates artifact-base-v1 at %s: %s" % ("/".join(map(str, errors[0].absolute_path)) or "<root>", errors[0].message))
    expected_source = implementation_source_sha256 or source_closure_sha256()
    if (envelope["schema_version"] != SCHEMA_VERSION or envelope["producer"] != PRODUCER or envelope["method"] != METHOD
            or envelope["environment"] != ENVIRONMENT):
        _reject("artifact schema version, producer, method, or environment differs from this stage")
    if envelope["implementation"] != {"implementation_id": IMPLEMENTATION_ID, "version": IMPLEMENTATION_VERSION,
                                      "source_sha256": expected_source, "registry_status": REGISTRY_STATUS}:
        _reject("artifact implementation identity or source-closure hash differs from this stage")
    PH.validate_hamiltonian(hamiltonian)
    binding = hamiltonian["body"]["model_binding"]
    if binding is None or binding["model_snapshot_sha256"] is None:
        _reject("the Hamiltonian must carry a model_binding with the exact model snapshot hash")
    if envelope["model_snapshot_sha256"] != binding["model_snapshot_sha256"]:
        _reject("artifact model snapshot hash does not match the Hamiltonian binding")
    data = envelope["data"]
    if type(data) is not dict or set(data) != _DATA_FIELDS:
        _reject("artifact data has an invalid field set")
    fresh = SDP.verify_energy_lower_bound(hamiltonian, problem, certificate)
    certified = fresh["body"]["status"] == SDP.STATUS_CERTIFIED_LOWER
    if data["receipt_id"] != fresh["receipt_id"] or data["receipt_status"] != fresh["body"]["status"]:
        _reject("artifact receipt does not replay")
    if envelope["status"] != ("PASS" if certified else "FAILED"):
        _reject("artifact status does not match the replayed receipt")
    if envelope["artifact_id"] != "certified-energy-bound-" + fresh["receipt_id"][-16:]:
        _reject("artifact id is not derived from the replayed receipt")
    if (data["hamiltonian_id"] != hamiltonian["hamiltonian_id"] or data["model_binding"] != binding
            or data["coefficient_field"] != hamiltonian["body"]["subject"]["coefficient_field"]
            or data["energy_scope"] != problem["body"]["energy_scope"]
            or data["problem_id"] != problem["problem_id"] or data["certificate_id"] != certificate["certificate_id"]
            or data["certificate_method"] != certificate["body"].get("method", certificate["body"].get("formulation"))
            or data["claim_boundary"] != SDP.RECEIPT_CLAIM_BOUNDARY
            or data["implementation_closure"] != list(IMPLEMENTATION_CLOSURE)):
        _reject("artifact data does not replay the supplied Hamiltonian, problem, certificate, or claim boundary")
    if data["authorities"] != PH._FALSE_AUTHORITIES:
        _reject("artifact cannot carry authority")
    paths = _payload_paths(envelope)
    for payload in envelope["payloads"]:
        if payload["path"] not in payload_bytes or _sha256(payload_bytes[payload["path"]]) != payload["sha256"]:
            _reject("payload hash does not replay for " + payload["path"])
    if payload_bytes[paths["sos_problem"]] != _canonical(problem):
        _reject("problem payload bytes are not the supplied problem")
    if payload_bytes[paths["sos_certificate"]] != _canonical(certificate):
        _reject("certificate payload bytes are not the supplied certificate")
    if payload_bytes[paths["sos_receipt"]] != _canonical(fresh):
        _reject("receipt payload bytes do not replay")
    try:
        bracket_list = json.loads(payload_bytes[paths["sos_brackets"]])
    except ValueError as exc:
        raise EnergyBoundBridgeRejected("bracket payload is not JSON") from exc
    if (type(bracket_list) is not dict or set(bracket_list) != {"schema", "brackets"}
            or bracket_list["schema"] != BRACKET_LIST_SCHEMA or type(bracket_list["brackets"]) is not list):
        _reject("bracket payload has an invalid shape")
    brackets, rows = bracket_list["brackets"], data["brackets"]
    consistency = data["spectrum_consistency"]
    if type(consistency) is not dict or set(consistency) != {"outcome", "checks", "refuted_estimate_indices", "note"}:
        _reject("spectrum consistency block has an invalid field set")
    checks = consistency["checks"]
    if type(rows) is not list or type(checks) is not list or len(brackets) != len(rows) or len(checks) != len(rows):
        _reject("bracket documents, summary rows, and consistency checks must correspond one to one")
    field = PH.hamiltonian_field(hamiltonian)
    if certified:
        lower = PH.parse_scalar(fresh["body"]["lower_bound"], field)
        if data["certified_lower_bound"] != {"exact": PH.scalar_json(lower), "decimal": _decimal_pair(lower, field)}:
            _reject("artifact certified bound or decimal enclosure does not replay")
    elif data["certified_lower_bound"] is not None or brackets:
        _reject("an uncertified artifact carries no bound and no brackets")
    any_residual, refuted = False, []
    for index, (row, bracket, check) in enumerate(zip(rows, brackets, checks)):
        if type(bracket) is not dict or set(bracket) != {"schema", "bracket_id", "body"} or bracket["schema"] != SDP.BRACKET_SCHEMA:
            _reject("bracket %d has an invalid document shape" % index)
        body = bracket["body"]
        if bracket["bracket_id"] != SDP.BRACKET_PREFIX + CI.iterative_canonical_sha256(body):
            _reject("bracket %d id does not replay from its body" % index)
        if (body["hamiltonian_id"] != hamiltonian["hamiltonian_id"] or body["energy_scope"] != problem["body"]["energy_scope"]
                or body["lower_receipt_id"] != fresh["receipt_id"] or body["lower_bound"] != fresh["body"]["lower_bound"]
                or body["claim_boundary"] != SDP.BRACKET_CLAIM_BOUNDARY or body["authorities"] != PH._FALSE_AUTHORITIES):
            _reject("bracket %d is not bound to the replayed lower bound" % index)
        upper_value = PH.parse_scalar(body["upper_value"], field)
        width = PH.parse_scalar(body["width"], field)
        if width != upper_value - lower or body["status"] != SDP.bracket_status(lower, upper_value, body["upper_grade"]):
            _reject("bracket %d width or status does not replay" % index)
        expected_row = {"index": index, "upper_evidence_id": body["upper_evidence_id"], "grade": body["upper_grade"],
                        "status": body["status"], "upper_value_decimal": _decimal_pair(upper_value, field),
                        "width_decimal": _decimal_pair(width, field)}
        check_id = "spectrum_entry_%d_not_below_certified_bound" % index
        if type(row) is dict and "declared_residual" in row:
            residual = field.embed(literal_decimal(row["declared_residual"]))
            if residual < 0:
                _reject("declared residuals must be nonnegative")
            expected_row["declared_residual"] = row["declared_residual"]
            status = "PASS" if lower - upper_value <= residual else "FAIL"
            expected_check = {"check_id": check_id, "status": status, "observed": body["status"],
                              "criterion": "estimate >= certified_lower_bound - declared_residual"}
            any_residual = True
            if status == "FAIL":
                refuted.append(index)
        else:
            expected_check = {"check_id": check_id, "status": "NOT_APPLICABLE", "observed": body["status"],
                              "criterion": "no residual enclosure declared for this estimate"}
        if row != expected_row or check != expected_check:
            _reject("bracket row or consistency check %d does not replay" % index)
    expected_outcome = "UNRESOLVED" if not any_residual else ("AMBIGUOUS" if refuted else "PASS")
    if consistency != {"outcome": expected_outcome, "checks": checks, "refuted_estimate_indices": refuted, "note": CONSISTENCY_NOTE}:
        _reject("spectrum consistency outcome does not replay from its checks")
    controls = _validate_controls(envelope["numerical_controls"])
    for required in ({"name": "gram_basis_policy", "semantic_role": "physical_scope",
                      "value": problem["body"].get("basis_policy", problem["body"].get("formulation")), "source": problem["schema"]},
                     {"name": "energy_scope", "semantic_role": "physical_scope",
                      "value": problem["body"]["energy_scope"], "source": problem["schema"]}):
        if required not in controls:
            _reject("artifact lacks the %s control of the supplied problem" % required["name"])
    _validate_parents(envelope["parent_artifacts"])
    limitations = envelope["limitations"]
    if len(set(limitations)) != len(limitations) or any(text not in limitations for text in MANDATORY_LIMITATIONS):
        _reject("artifact limitations are duplicated or lack the mandatory SOS-stage limitations")
    if not certified and UNCERTIFIED_LIMITATION_PREFIX + str(fresh["body"]["rejection_reason"]) not in limitations:
        _reject("an uncertified artifact must declare the replay rejection reason")
    if rows and not any_residual and NO_RESIDUAL_LIMITATION not in limitations:
        _reject("estimates compared without residuals must be declared as such")
