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
import importlib.metadata
import platform
import json
import os
from pathlib import Path
import re
import time
from typing import Mapping, Sequence

import canonical_identity as CI
import pauli_hamiltonian_candidate as PH
import sdp_ground_energy_candidate as SDP


ARTIFACT_TYPE = "certified-energy-bound-v1"
SCHEMA_VERSION = "certified-energy-bound-v1"
METHOD = "common"
PRODUCER = {"kind": "stage", "component_id": "sos_ground_energy_bound_v1", "component_version": "candidate-2026-09-07"}
IMPLEMENTATION_ID = "sos_ground_energy_bound_python"
IMPLEMENTATION_VERSION = "v3-candidate"
REGISTRY_STATUS = "experimental"
ENVIRONMENT = {"environment_id": "sos-python", "declaration_path": "lattice_numerics/environments/sos-python/Project.toml"}
ENVIRONMENT_LIMITATION = ("the environment declaration describes a Python runtime; Project.toml is the upstream envelope path convention")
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
                         "optimality is not claimed; the lower bound follows from a replayed exact SOS certificate")
NO_RESIDUAL_LIMITATION = "spectrum estimates carry no declared residual enclosure; literal float values are compared"
UNCERTIFIED_LIMITATION_PREFIX = "the SOS stage did not certify a bound: "
CONSISTENCY_NOTE = "an estimate below the certified bound is a refuted estimate, never a refuted bound"

_RUN_DIRECTORY = re.compile(r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*$")
_PARENT_PATH = re.compile(
    r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/"
    r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$")
_PAYLOAD_PATH = re.compile(
    r"^(lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/([a-z0-9][a-z0-9._-]*))/outputs/sos(?:/attempts/([0-9]{3}))?/([a-z0-9_]+\.json)$")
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


def sos_output_directory(run_directory, attempt_id=None):
    """One common output or one immutable, numbered SOS attempt beneath it."""
    if not isinstance(run_directory, str) or not _RUN_DIRECTORY.fullmatch(run_directory):
        _reject("invalid SOS run directory")
    output = run_directory + "/outputs/sos"
    if attempt_id is not None:
        if type(attempt_id) is not str or not re.fullmatch(r"[0-9]{3}", attempt_id) or int(attempt_id) == 0:
            _reject("SOS attempt identifier must be 001 through 999")
        output += "/attempts/" + attempt_id
    return output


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
    attempt_id: str | None = None,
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
    output_root = sos_output_directory(run_directory, attempt_id)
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
        sos_output_directory(match.group(1), match.group(3))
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
        run_directory, run_segment, attempt_id, file_name = match.groups()
        sos_output_directory(run_directory, attempt_id)
        if run_segment != envelope["run_id"] or file_name != PAYLOAD_FILES[payload["role"]] or payload["media_type"] != "application/json":
            _reject("payload %s has a run, file name, or media type that does not match the artifact" % payload["role"])
        run_directories.add((run_directory, attempt_id))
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


# Common ED/DMRG run-config consumer. Model Markdown is already snapshotted by
# the owning source resolver; this stage consumes explicitly resolved terms.
RUN_CONFIG_SCHEMA_PATH = ENVELOPE_SCHEMA_PATH.with_name("run-config-base-v2.schema.json")
SPECTRUM_SCHEMA_PATH = ENVELOPE_SCHEMA_PATH.with_name("low-energy-spectrum-v1.schema.json")
CONTRACT_REFERENCE = re.compile(r"(?<![A-Za-z0-9_./\\-])lattice_contract/[A-Za-z0-9_./-]+\.md(?![A-Za-z0-9_./\\-])")


def run_file(root, relative, *, prefix=None):
    """Resolve a normalized run path, rejecting traversal and symlink escapes."""
    if not isinstance(relative, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", relative):
        _reject("run path must be a normalized relative POSIX path")
    if any(part in ("", ".", "..") for part in relative.split("/")):
        _reject("run path contains an invalid component")
    if prefix is not None and not relative.startswith(prefix + "/"):
        _reject("path lies outside the selected run stage")
    root = Path(root).resolve()
    path = root / relative
    if root not in path.resolve().parents:
        _reject("run path resolves outside the selected storage root")
    return path


def load_run_inputs(root, config_path, *, hamiltonian_path=None, scope_path=None):
    """Read the unchanged common run-config v2 and replay its model bundle hash."""
    import tomllib
    import jsonschema
    path = run_file(root, config_path)
    raw = path.read_bytes()
    config = (json.loads(raw) if path.suffix == ".json" else tomllib.loads(raw.decode("utf-8")))
    jsonschema.Draft202012Validator(json.loads(RUN_CONFIG_SCHEMA_PATH.read_text())).validate(config)
    run = config["run"]["run_directory"]
    if run.split("/")[-1] != config["run"]["run_id"] or run.split("/")[-2] != config["run"]["method"]:
        _reject("run directory, identifier, and method disagree")
    if config_path not in (run + "/run.toml", run + "/run.json"):
        _reject("configuration must be the selected run's run.toml or run.json")
    source = config["model_source"]
    model_path = run_file(root, source["snapshot_path"], prefix=run + "/inputs/model")
    if model_path.name != "model.md":
        _reject("model snapshot entrypoint must be model.md")
    model_bytes = model_path.read_bytes()
    dependencies = sorted(set(CONTRACT_REFERENCE.findall(model_bytes.decode("utf-8"))))
    entries = [("model.md", _sha256(model_bytes))]
    snapshot_root = source["snapshot_path"].rsplit("/", 1)[0]
    for dependency in dependencies:
        data = run_file(root, snapshot_root + "/" + dependency, prefix=snapshot_root).read_bytes()
        entries.append((dependency, _sha256(data)))
    bundle = _sha256("".join(digest + "  " + name + "\n" for name, digest in sorted(entries)).encode())
    if source["sha256"] != bundle:
        _reject("model dependency-bundle hash does not match run configuration")
    h_path = hamiltonian_path or run + "/inputs/exact_hamiltonian.json"
    s_path = scope_path or run + "/inputs/energy_scope.json"
    h_raw = run_file(root, h_path, prefix=run + "/inputs").read_bytes()
    s_raw = run_file(root, s_path, prefix=run + "/inputs").read_bytes()
    h = CI.loads_exact_json(h_raw.decode("utf-8"))
    scope = CI.loads_exact_json(s_raw.decode("utf-8"))
    PH.validate_hamiltonian(h)
    SDP.validate_energy_scope(scope, h)
    if not SDP.scope_invariance_replayed(scope, h):
        _reject("energy scope is not invariant under the supplied Hamiltonian")
    binding = {"source_kind": source["kind"], "model_id": source.get("model_id"),
               "source_uri": source.get("source_uri"), "model_snapshot_sha256": bundle,
               "model_parameters": h["body"]["model_profile"]["parameters"]}
    if h["body"]["model_binding"] is None:
        h["body"]["model_binding"] = binding
    elif any(h["body"]["model_binding"][key] != binding[key]
             for key in ("source_kind", "model_id", "source_uri", "model_snapshot_sha256")):
        _reject("Hamiltonian and run configuration bind different model sources")
    PH.validate_hamiltonian(h)
    inputs = {"run_config_path": config_path, "run_config_sha256": _sha256(raw),
              "model_specification_path": source["snapshot_path"], "model_snapshot_sha256": bundle,
              "hamiltonian_path": h_path, "hamiltonian_sha256": _sha256(h_raw),
              "energy_scope_path": s_path, "energy_scope_sha256": _sha256(s_raw),
              "hamiltonian_id": h["hamiltonian_id"], "energy_scope": scope}
    return config, h, scope, inputs


def load_spectrum_reference(root, path, hamiltonian, scope):
    """A standard ED/DMRG spectrum remains an estimate, with explicit subject controls."""
    raw = run_file(root, path).read_bytes()
    doc = json.loads(raw)
    import jsonschema
    jsonschema.Draft202012Validator(json.loads(ENVELOPE_SCHEMA_PATH.read_text())).validate(doc)
    # The type adds only this subschema; resolve the common envelope locally.
    jsonschema.Draft202012Validator(json.loads(SPECTRUM_SCHEMA_PATH.read_text())["allOf"][1]).validate(doc)
    if (doc.get("artifact_type") != "low-energy-spectrum-v1" or doc.get("status") != "PASS"
            or doc.get("model_snapshot_sha256") != hamiltonian["body"]["model_binding"]["model_snapshot_sha256"]):
        _reject("reference is not a successful spectrum of the same model snapshot")
    controls = doc.get("numerical_controls", [])
    for name, value in (("hamiltonian_id", hamiltonian["hamiltonian_id"]), ("energy_scope", scope)):
        matches = [item.get("value") for item in controls if item.get("name") == name]
        if len(matches) != 1 or _canonical(matches[0]) != _canonical(value):
            _reject("spectrum must bind the same exact " + name + " in numerical_controls")
    energies = doc["data"]["energies"]
    residuals = doc["data"]["residuals"]
    if not energies or len(energies) != len(residuals):
        _reject("reference spectrum energies and residuals must correspond")
    if any(Fraction(literal_decimal(value)) < 0 for value in residuals):
        _reject("spectrum residuals must all be finite and nonnegative")
    index = min(range(len(energies)), key=lambda i: Fraction(literal_decimal(energies[i])))
    energy = literal_decimal(energies[index])
    residual = literal_decimal(residuals[index])
    if Fraction(residual) < 0:
        _reject("spectrum residual must be nonnegative")
    parent = {"artifact_type": doc["artifact_type"], "artifact_id": doc["artifact_id"],
              "path": path, "sha256": _sha256(raw)}
    _validate_parents([parent])
    upper = spectrum_estimates(hamiltonian, [energy], energy_scope=scope,
                              method=doc["method"], evidence_binding="sha256:" + _sha256(raw))
    return upper, [residual], [parent], energy


def write_run_metadata(root, relative, document):
    """Write operational JSON metadata without changing a completed result."""
    path = run_file(root, relative)
    if path.exists():
        raise FileExistsError("run metadata already exists")
    data = (json.dumps(document, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    if temporary.read_bytes() != data:
        raise RuntimeError("run metadata readback mismatch")
    temporary.replace(path)


def run_sos_stage(root, config_path, *, hamiltonian_path=None, scope_path=None, reference_path=None,
                  levels=("auto",), operator_algebra="auto", translation_shape=None,
                  target_total_error="1e-4", method_budget=None, solver_options=None, attempt_id=None):
    """Execute SOS in the existing ED/DMRG run, producing its typed artifact and sidecar.

    Reference data are opened only after the bound has been constructed and
    verified. Missing reference evidence never controls method selection.
    """
    import sos_dmrg_comparison_candidate as C
    from jsonschema.exceptions import ValidationError
    started = time.monotonic()
    root = Path(root).resolve()
    config, h, scope, inputs = load_run_inputs(root, config_path,
        hamiltonian_path=hamiltonian_path, scope_path=scope_path)
    execution_budget = config.get("solver", {}).get("sos_budget")
    if attempt_id is None and execution_budget is not None:
        import sos_budget_candidate as BUDGET
        return BUDGET.run_sos_budget(root, config_path, execution_budget=execution_budget,
            hamiltonian_path=hamiltonian_path, scope_path=scope_path, reference_path=reference_path,
            levels=levels, operator_algebra=operator_algebra, translation_shape=translation_shape,
            target_total_error=target_total_error, method_budget=method_budget, solver_options=solver_options)
    run = config["run"]["run_directory"]
    output = sos_output_directory(run, attempt_id)
    output_path = run_file(root, output)
    for declared in config["outputs"].values():
        if declared["artifact_type"] == ARTIFACT_TYPE and declared["metadata_path"] != sos_output_directory(run) + "/energy_bound.json":
            _reject("declared SOS artifact path differs from the common stage output path")
    checkout = Path(__file__).resolve().parents[1]
    if (output_path.resolve() == checkout or checkout in output_path.resolve().parents
            or any((parent / ".git").exists() for parent in output_path.resolve().parents)):
        _reject("new runs require an external writable storage root")
    target = Fraction(literal_decimal(target_total_error))
    if target <= 0:
        _reject("target_total_error must be positive")
    selection = (C.select_sos_method(h, scope=scope, operator_algebra=operator_algebra,
                    translation_shape=translation_shape, **(method_budget or {}))
                 if tuple(levels) == ("auto",) else {"policy": "explicit", "levels": list(levels)})
    # Validate selection before reserving a fresh stage; never overwrite an attempt.
    output_path.mkdir(parents=True, exist_ok=False)
    runtime = {"python_version": platform.python_version(), "packages": {}}
    for package in ("numpy", "scipy", "cvxpy", "scs", "clarabel", "jsonschema"):
        try:
            runtime["packages"][package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            runtime["packages"][package] = None
    result = {"schema_version": "sos-result-v1", "run": {
                  "run_id": config["run"]["run_id"], "model_id": run.split("/")[2],
                  "method": "sos", "parent_method": config["run"]["method"],
                  "status": "PREPARING", "run_config_path": config_path},
              "resource": {**config["resource"], "environment_id": ENVIRONMENT["environment_id"], "backend": "python-exact-sos"},
              "environment": {**ENVIRONMENT, **runtime},
              "inputs": inputs, "selection": selection, "solver_overrides": dict(solver_options or {}),
              "bounds": [], "artifacts": [],
              "comparison": {"status": "UNRESOLVED", "target_total_error": str(target),
                             "reason": "no same-subject numerical reference supplied"},
              "timing": {}, "validation": {},
              "limitations": ["finite ground energy only; numerical references are not certified upper bounds",
                              "model snapshot binding does not prove the translation from Markdown to operator terms"]}
    preparation = time.monotonic() - started
    compute_started = time.monotonic()
    try:
        entries = C.run_sos(h, scope=scope, levels=levels,
                           translation_algebra=(operator_algebra if operator_algebra != "auto" else selection.get("operator_algebra", "qubit")),
                           translation_shape=translation_shape, method_budget=method_budget,
                           solver_progress=True, **(solver_options or {}))
    except Exception as exc:
        # Operational failure is retained as such, never as a scientific verdict.
        result["run"]["status"] = "FAILED"
        result["failure"] = {"phase": "construct_or_replay", "exception_type": type(exc).__name__}
        elapsed = time.monotonic() - compute_started
        smoke = config["run"]["execution_stage"] == "smoke"
        result["timing"] = {"preparation_seconds": preparation, "smoke_seconds": elapsed if smoke else 0.0,
                            "production_seconds": 0.0 if smoke else elapsed,
                            "validation_seconds": 0.0, "total_seconds": time.monotonic() - started}
        write_run_metadata(root, output + "/result.json", result)
        raise
    compute = time.monotonic() - compute_started
    # Exact documents are immutable before any reference is opened.
    evidence_root = output_path / "levels"
    C.retain_exact_documents(entries, evidence_root, Path(root))
    good = [entry for entry in entries if entry["certified"]]
    result["bounds"] = entries
    if not good:
        result["run"]["status"] = "UNRESOLVED"
        validation = 0.0
    else:
        validation_started = time.monotonic()
        def exact_lower(entry):
            retained = next(item for item in entry["retained"] if item["document"] == "receipt")
            receipt = CI.loads_exact_json(run_file(root, retained["path"]).read_text())
            if receipt["body"]["status"] != SDP.STATUS_CERTIFIED_LOWER:
                _reject("entry certification flag disagrees with the retained receipt")
            return PH.parse_scalar(receipt["body"]["lower_bound"], PH.hamiltonian_field(h))
        best = max(good, key=exact_lower)
        docs = {item["document"]: CI.loads_exact_json(run_file(root, item["path"]).read_text())
                for item in best["retained"]}
        if _canonical(docs["problem"]["body"]["energy_scope"]) != _canonical(scope):
            _reject("constructed proof scope differs from the requested run scope")
        upper, residuals, parents, reference = [], None, [], None
        if reference_path is not None:
            try:
                upper, residuals, parents, reference = load_spectrum_reference(root, reference_path, h, scope)
            except (EnergyBoundBridgeRejected, OSError, ValueError, KeyError, TypeError,
                    ValidationError) as exc:
                reference_error = type(exc).__name__
                result["comparison"]["reason"] = "reference binding or format did not validate: " + reference_error
        envelope, payloads = emit_energy_bound_artifact(
            run_id=config["run"]["run_id"], run_directory=run, hamiltonian=h,
            problem=docs["problem"], certificate=docs["certificate"], receipt=docs["receipt"],
            upper_evidence=upper, residuals=residuals, parent_artifacts=parents, attempt_id=attempt_id,
            numerical_controls=[{"name": "selected_sos_level", "semantic_role": "search_control",
                                 "value": best["level"]}])
        if envelope["status"] != "PASS" or envelope["data"]["certified_lower_bound"] is None:
            _reject("entry certification flag disagrees with fresh exact replay")
        write_payloads(root, envelope, payloads)
        reopened = {path: run_file(root, path).read_bytes() for path in payloads}
        validate_energy_bound_artifact(envelope, hamiltonian=h, problem=docs["problem"],
                                      certificate=docs["certificate"], payload_bytes=reopened)
        artifact_path = output + "/energy_bound.json"
        write_run_metadata(root, artifact_path, envelope)
        result["artifacts"] = [{"artifact_type": ARTIFACT_TYPE, "path": artifact_path,
                                "sha256": _sha256(run_file(root, artifact_path).read_bytes())}]
        result["certified_lower_bound"] = envelope["data"]["certified_lower_bound"]
        if reference is not None:
            field = PH.hamiltonian_field(h)
            gap = field.embed(reference) - PH.parse_scalar(docs["receipt"]["body"]["lower_bound"], field)
            status = "INCONSISTENT_ESTIMATE" if gap < 0 else ("WITHIN_TARGET" if gap <= field.embed(target) else "OUTSIDE_TARGET")
            result["comparison"] = {"status": status, "target_total_error": str(target),
                                    "reference_energy": reference, "reference_path": reference_path,
                                    "total_energy_difference": PH.scalar_json(gap),
                                    "total_energy_difference_decimal": _decimal_pair(gap, field),
                                    "certified_two_sided_bracket": False}
        result["validation"] = {"exact_certificate_replayed": True, "artifact_readback_passed": True,
                                "same_model_snapshot": True, "same_energy_scope": True}
        result["run"]["status"] = "COMPLETED"
        validation = time.monotonic() - validation_started
    smoke = config["run"]["execution_stage"] == "smoke"
    result["timing"] = {"preparation_seconds": preparation, "smoke_seconds": compute if smoke else 0.0,
                        "production_seconds": 0.0 if smoke else compute,
                        "validation_seconds": validation, "total_seconds": time.monotonic() - started}
    write_run_metadata(root, output + "/result.json", result)
    return result


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="SOS common stage for an existing lattice_numerics model/run.toml")
    parser.add_argument("--root", required=True, help="external storage root containing the normalized run paths")
    parser.add_argument("--config", required=True, help="run-relative run.toml or run.json path")
    parser.add_argument("--hamiltonian", help="resolved exact Pauli document; default: <run>/inputs/exact_hamiltonian.json")
    parser.add_argument("--scope", help="explicit scope document; default: <run>/inputs/energy_scope.json")
    parser.add_argument("--reference", help="same-subject low-energy-spectrum-v1 artifact, opened after SOS")
    parser.add_argument("--levels", default="auto", help="auto selects current structural methods; explicit levels remain available")
    parser.add_argument("--operator-algebra", choices=("auto", "qubit", "fermion"), default="auto")
    parser.add_argument("--translation-shape", help="LxxLy or LxxLyxcell; transformations are checked exactly")
    parser.add_argument("--target-total-error", default="1e-4")
    parser.add_argument("--max-particle-dimension", type=int, default=256)
    parser.add_argument("--max-pauli-words", type=int, default=4 ** 9)
    parser.add_argument("--max-basis-words", type=int, default=512)
    parser.add_argument("--solver", choices=("SCS", "CLARABEL"))
    parser.add_argument("--solver-tolerance", type=float)
    parser.add_argument("--solver-max-iterations", type=int)
    parser.add_argument("--denominator-limit", type=int)
    parser.add_argument("--wall-seconds", type=float, help="total SOS execution budget; enables bounded sequential attempts")
    parser.add_argument("--attempt-seconds", type=float, help="maximum seconds for each complete construction/export attempt")
    parser.add_argument("--memory-mib", type=float, help="sampled worker process-group RSS stop threshold")
    parser.add_argument("--threads", type=int, help="numerical thread limit per SOS worker")
    parser.add_argument("--max-attempts", type=int, help="maximum complete SOS attempts, including a cheap baseline")
    parser.add_argument("--plan-only", action="store_true", help="validate inputs and print selection without running algebra")
    args = parser.parse_args(argv)
    budget = {key: getattr(args, key) for key in ("max_particle_dimension", "max_pauli_words", "max_basis_words")}
    shape = tuple(map(int, args.translation_shape.split("x"))) if args.translation_shape else None
    config, _, _, _ = load_run_inputs(args.root, args.config,
                                     hamiltonian_path=args.hamiltonian, scope_path=args.scope)
    execution = dict(config.get("solver", {}).get("sos_budget", {}))
    execution.update({key: getattr(args, key) for key in
                      ("wall_seconds", "attempt_seconds", "memory_mib", "threads", "max_attempts")
                      if getattr(args, key) is not None})
    if execution:
        import sos_budget_candidate as BUDGET
        result = BUDGET.run_sos_budget(args.root, args.config,
            execution_budget=execution, plan_only=args.plan_only,
            hamiltonian_path=args.hamiltonian, scope_path=args.scope,
            reference_path=args.reference, levels=tuple(args.levels.split(",")),
            operator_algebra=args.operator_algebra, translation_shape=shape,
            target_total_error=args.target_total_error, method_budget=budget,
            solver_options={key: getattr(args, key) for key in
                            ("solver", "solver_tolerance", "solver_max_iterations", "denominator_limit")
                            if getattr(args, key) is not None})
        print(json.dumps(result if args.plan_only else {key: result[key] for key in
                         ("run", "selection", "comparison", "timing", "artifacts", "budget", "schedule")}, indent=2))
        if args.plan_only:
            return 0
        if result["run"]["status"] != "COMPLETED":
            return 1
        return 2 if args.reference and result["comparison"]["status"] != "WITHIN_TARGET" else 0
    if args.plan_only:
        import sos_dmrg_comparison_candidate as C
        _, h, scope, _ = load_run_inputs(args.root, args.config, hamiltonian_path=args.hamiltonian, scope_path=args.scope)
        selection = (C.select_sos_method(h, scope=scope, operator_algebra=args.operator_algebra,
                                        translation_shape=shape, **budget)
                     if args.levels == "auto" else {"policy": "explicit", "levels": args.levels.split(",")})
        print(json.dumps(selection, indent=2))
        return 0
    result = run_sos_stage(args.root, args.config, hamiltonian_path=args.hamiltonian, scope_path=args.scope,
                          reference_path=args.reference, levels=args.levels.split(","),
                          operator_algebra=args.operator_algebra, translation_shape=shape,
                          target_total_error=args.target_total_error, method_budget=budget,
                          solver_options={key: getattr(args, key) for key in
                              ("solver", "solver_tolerance", "solver_max_iterations", "denominator_limit")
                              if getattr(args, key) is not None})
    print(json.dumps({key: result[key] for key in ("run", "selection", "comparison", "timing", "artifacts")}, indent=2))
    if result["run"]["status"] != "COMPLETED":
        return 1
    return 2 if args.reference and result["comparison"]["status"] != "WITHIN_TARGET" else 0


if __name__ == "__main__":
    raise SystemExit(main())
