"""Complete scalar N-to-F and parent-bound F-to-R solver returns.

Scalar N->F, per-F R and finite-domain returns share one lossless completion
boundary. Verification and covered-family quotients have their own owners.
One-shot and persistent workers share this completion owner.
Preparation remains separate from execution for archive-before-verification;
all proposals and candidate evidence remain
untrusted until the corresponding independent consumer verifies them.
This owner grants no validity, coverage, emptiness, equivalence, identity,
admission, writer, or product authority.
"""

from autotqft.completion import contract as COMPLETION
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import category_contract as db_schema
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import julia_process as BACKEND
from autotqft.backends import singular_progress as SINGULAR_TELEMETRY
from autotqft.verification import local_batch as CHILD
from autotqft.evidence import reference as REFERENCE
from autotqft.verification.scalar_coverage import FUSION as F_COVERAGE


CATEGORY_OUTPUT_SCHEMA = (
    "scientific-scalar-category-proposal-output@v1-candidate")
CATEGORY_ATLAS_OUTPUT_SCHEMA = (
    "scientific-scalar-fusion-atlas-proposal-output@v1-candidate")
CATEGORY_COVERAGE_OUTPUT_SCHEMA = (
    "scientific-scalar-fusion-coverage-proposal-output@v1-candidate")
COVERAGE_MODES = {"fusion_atlas", "fusion_main_slice"}
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
FUSION_PRESENTATION_PROFILE = "complete-exact-nf-presentation@v1"
BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"

_REPO = os.fspath(Path(__file__).resolve().parents[3])
CATEGORY_DRIVER = os.path.join(
    _REPO, "prototype", "jl", "scientific_scalar_category_proposal_driver.jl")
_OUTPUT_AUTHORITY = (
    "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer")
_ATLAS_OUTPUT_AUTHORITY = (
    "untrusted_full_ideal_atlas_output_no_verdict_no_coverage_no_identity_no_writer")
_COVERAGE_OUTPUT_AUTHORITY = (
    "untrusted_fusion_coverage_output_no_verdict_no_coverage_no_identity_no_writer")
_OUTCOMES = {"COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"}


class ProposalAdapterRejected(ValueError):
    """The proposal input, output, or exact origin accounting is invalid."""


class ProposalAdapterUnavailable(RuntimeError):
    """The configured exact constructor/solver runtime is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def exact_scalar_input(raw, label):
    if not isinstance(raw, bytes):
        raise ProposalAdapterRejected(label + " bytes are not frozen")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        db_schema.validate_spec_v3(document)
    except (
            UnicodeDecodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ProposalAdapterRejected(label + " is not exact spec@v3") from exc
    if CI.canonical_bytes(document) != raw:
        raise ProposalAdapterRejected(label + " bytes are not canonical")
    return document


def category_driver_command(environment, *arguments):
    """Use the shared Python-owned Julia process boundary."""
    try:
        return BACKEND.configured_julia_command(
            environment, *arguments, repo=_REPO)
    except BACKEND.ExactBackendProcessConfigurationError as exc:
        raise ProposalAdapterUnavailable(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required") from exc


def validate_category_output(output, mode, input_document):
    """One exact scalar return contract for producers and archive replay."""
    if mode not in {"fusion", "braiding", "fusion_empty"} | COVERAGE_MODES:
        raise ProposalAdapterRejected("unknown scalar producer mode")
    family = mode in COVERAGE_MODES
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if family:
        required.add("coverage_candidate_payload")
    if mode == "fusion_empty":
        required.add("empty_locus_proof")
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != (
                CATEGORY_ATLAS_OUTPUT_SCHEMA if mode == "fusion_atlas" else
                CATEGORY_COVERAGE_OUTPUT_SCHEMA if family else CATEGORY_OUTPUT_SCHEMA) or
            output.get("authority") != (
                _ATLAS_OUTPUT_AUTHORITY if mode == "fusion_atlas" else
                _COVERAGE_OUTPUT_AUTHORITY if family else _OUTPUT_AUTHORITY) or
            output.get("mode") != mode or
            output.get("execution_outcome") not in _OUTCOMES or
            not isinstance(output.get("detail"), str) or
            not output["detail"] or
            isinstance(output.get("raw_engine_candidates_seen"), bool) or
            not isinstance(output.get("raw_engine_candidates_seen"), int) or
            output["raw_engine_candidates_seen"] < 0 or
            not isinstance(output.get("complete_presentations"), list) or
            output.get("scientific_verdict") != "NONE" or
            any(output[field] is not False for field in (
                "solution_family_exhaustion_authority",
                "empty_locus_authority", "exact_equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise ProposalAdapterRejected(
            "category-coordinate solver output contract changed")
    proposals = output["complete_presentations"]
    if len(proposals) != output["raw_engine_candidates_seen"]:
        raise ProposalAdapterRejected(
            "category-coordinate raw/materialized accounting changed")
    origin_ids = []
    for row in proposals:
        if (
                not isinstance(row, dict) or set(row) != {"origin_id", "spec"} or
                not isinstance(row["origin_id"], str) or not row["origin_id"]):
            raise ProposalAdapterRejected(
                "category-coordinate proposal row is malformed")
        try:
            db_schema.validate_spec_v3(row["spec"])
        except (TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise ProposalAdapterRejected(
                "category-coordinate proposal is not exact spec@v3") from exc
        spec = row["spec"]
        if (
                spec["schema"] != "spec@v3" or
                spec["indexing"] != "scalar@v1" or
                spec["ring"] != input_document["ring"] or
                spec["cat"] != input_document["cat"] or
                spec["labels"] != input_document["labels"] or
                spec["unit"] != input_document["unit"] or
                spec["N"] != input_document["N"] or
                spec["unrecognised"] != [] or
                spec["multiplicity_free"] is not True):
            raise ProposalAdapterRejected(
                "category-coordinate proposal changed its exact N parent")
        if mode != "braiding":
            if spec["R"]:
                raise ProposalAdapterRejected(
                    "fusion proposal unexpectedly selected R coordinates")
        elif spec["F"] != input_document["F"]:
            raise ProposalAdapterRejected(
                "braiding proposal changed its exact F parent")
        origin_ids.append(row["origin_id"])
    if len(origin_ids) != len(set(origin_ids)):
        raise ProposalAdapterRejected(
            "category-coordinate solver repeated a materialization origin")
    if output["execution_outcome"] != "COMPLETED" and proposals:
        raise ProposalAdapterRejected(
            "noncompleted category solver retained positive materializations")
    CI.canonical_bytes(output)
    return output


def validate_family_output(mode, output, input_document, witness_bytes):
    validate_category_output(output, mode, input_document)
    if output["execution_outcome"] != "COMPLETED":
        if output["coverage_candidate_payload"] is not None or witness_bytes:
            raise ProposalAdapterRejected(
                "noncompleted finite-domain return retained set evidence")
        return output
    coverage = output["coverage_candidate_payload"]
    if mode == "fusion_main_slice" and coverage is None and not witness_bytes:
        # A normal return still retains every proposal when coverage is open.
        return output
    if not isinstance(coverage, dict):
        raise ProposalAdapterRejected(
            "completed finite-domain return omitted its required coverage payload")
    try:
        expected_rows = F_COVERAGE.witness_reference_rows(coverage)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "finite-domain coverage payload has invalid witness references") from exc
    expected_names = {row[0] for row in expected_rows}
    if set(witness_bytes) != expected_names:
        raise ProposalAdapterRejected(
            "finite-domain witness bytes differ from its complete manifest")
    for logical_name, _kind, digest in expected_rows:
        raw = witness_bytes[logical_name]
        F_COVERAGE.validate_exact_json_bytes(raw, "finite-domain witness")
        if _sha256(raw) != digest:
            raise ProposalAdapterRejected(
                "finite-domain witness bytes differ from their exact digest")
    return output


def run_category_driver(mode, input_raw, environment, *, launch_observer=None):
    """Execute one scalar return, including all completed coverage witnesses."""
    with_witnesses = mode in COVERAGE_MODES | {"fusion_empty"}
    with tempfile.TemporaryDirectory(prefix="autotqft-category-proposals-") as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        witness_directory = os.path.join(
            temporary, "nocat" if mode == "fusion_empty" else "f_completeness")
        with open(input_path, "xb") as handle:
            handle.write(input_raw)
        arguments = [mode, input_path] + ([witness_directory] if with_witnesses else [])
        process = None
        try:
            process = subprocess.Popen(
                category_driver_command(environment, CATEGORY_DRIVER, *arguments),
                cwd=_REPO, env=environment, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=None)
            if launch_observer is not None:
                if not callable(launch_observer):
                    raise ProposalAdapterRejected(
                        "category producer launch observer is not callable")
                launch_observer()
            stdout, _stderr = process.communicate()
        except OSError as exc:
            raise ProposalAdapterUnavailable(
                "category-coordinate proposal process could not start") from exc
        except BaseException:
            if process is not None and process.poll() is None:
                process.terminate()
                process.communicate()
            raise
        if process.returncode != 0:
            raise ProposalAdapterUnavailable(
                "category-coordinate proposal process did not return normally")
        try:
            output = CI.loads_exact_json(stdout.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ProposalAdapterRejected(
                "category-coordinate proposal output is not exact JSON") from exc
        if not with_witnesses:
            return output
        if mode == "fusion_main_slice" and output.get("coverage_candidate_payload") is None:
            # Unclosed proof attempts are scratch, not completed certificates.
            # The returned coordinate batch and its reason are still archived.
            return output, {}
        witnesses = {}
        if os.path.isdir(witness_directory):
            for root, directories, files in os.walk(witness_directory):
                directories.sort()
                for name in sorted(files):
                    path = os.path.join(root, name)
                    relative = os.path.relpath(path, temporary).replace(os.sep, "/")
                    if relative in witnesses:
                        raise ProposalAdapterRejected(
                            "finite-domain producer repeated a witness path")
                    with open(path, "rb") as handle:
                        witnesses[relative] = handle.read()
        return output, witnesses


def _prepared_scalar(request, mode, input_document, retained, environment):
    return {
        "mode": mode,
        "request": request,
        "input_document": input_document,
        "driver_input_raw": retained[0][1],
        "environment": VERIFY_ENVIRONMENT.scrub_source_blind(environment),
        "retained_input_bytes": retained,
    }


def prepare_scalar_fusion(
        n_reference, n_raw, *, full_domain=False, empty_domain=False, environment=None,
        source_mode="source_blind_discovery", coverage_method="full_atlas"):
    """Freeze F search, an explicit finite-domain method, or a global-empty query.

    Main-slice failure grants no coverage and never drops its returned points.
    Full-atlas fallback is a separately recorded request, not a hidden retry.
    """
    if (type(full_domain) is not bool or type(empty_domain) is not bool or
            (full_domain and empty_domain)):
        raise ProposalAdapterRejected(
            "full_domain must declare one exact Boolean quantifier choice")
    if (type(coverage_method) is not str or coverage_method not in {"full_atlas", "main_slice"} or
            (coverage_method != "full_atlas" and not full_domain)):
        raise ProposalAdapterRejected("coverage method requires an explicit finite F domain")
    input_document = exact_scalar_input(n_raw, "category N-only input")
    COMPLETION.validate_artifact_bytes(n_reference, n_raw, "category N-only input")
    if (input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected("fusion proposal requires exact scalar N-only spec@v3")
    route = ("scalar-pentagon-global-empty-locus@v1" if empty_domain else
             "scalar-pentagon-main-slice-normal-return-batch@v1" if full_domain and coverage_method == "main_slice" else
             "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1" if full_domain
             else "scalar-pentagon-normal-return-batch@v1")
    request = COMPLETION.build_request(
        **COMPLETION.DIRECT_REQUEST_FIELDS[route],
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile=route,
        source_mode=source_mode)
    return _prepared_scalar(request, "fusion_empty" if empty_domain else
                            "fusion_main_slice" if full_domain and coverage_method == "main_slice" else
                            "fusion_atlas" if full_domain else "fusion",
                            input_document, [(n_reference, n_raw)], environment)


def prepare_scalar_braiding(
        parent_execution, *, full_domain=False, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze per-F completion or finite R enumeration; neither proves coverage."""
    if type(full_domain) is not bool:
        raise ProposalAdapterRejected(
            "full_domain must declare one exact Boolean quantifier choice")
    try:
        (_parent_receipt, parent_receipt_reference, parent_receipt_raw,
         parent_reference, parent_raw) = CHILD.validate_fusion_parent(parent_execution)
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalAdapterRejected("R proposal requires a positive exact F parent") from exc
    input_document = exact_scalar_input(parent_raw, "category F parent")
    if input_document["indexing"] != "scalar@v1" or input_document["R"]:
        raise ProposalAdapterRejected("R proposal requires scalar N/F with no supplied R")
    route = ("scalar-hexagon-enumeration-normal-return-batch@v1" if full_domain
             else "scalar-hexagon-normal-return-batch@v1")
    request = COMPLETION.build_request(
        **COMPLETION.DIRECT_REQUEST_FIELDS[route],
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=route,
        source_mode=source_mode)
    return _prepared_scalar(
        request, "braiding", input_document,
        [(parent_reference, parent_raw), (parent_receipt_reference, parent_receipt_raw)],
        environment)


def complete_scalar_return(prepared, output, witness_bytes=None):
    """Materialize one entire scalar return, preserving its declared quantifier.

    Ordinary F/R, finite-domain and global F-empty outputs share assembly, not
    mathematical authority. No solver, verifier or archive is invoked here.
    """
    required = {
        "mode", "request", "input_document", "driver_input_raw",
        "environment", "retained_input_bytes",
    }
    if not isinstance(prepared, dict) or set(prepared) != required:
        raise ProposalAdapterRejected(
            "prepared scalar category invocation changed shape")
    mode, request = prepared["mode"], prepared["request"]
    body = request["body"]
    certificates, retained_certificates, auxiliary = [], [], []
    if (witness_bytes is not None or mode in COVERAGE_MODES | {"fusion_empty"}) and (
            not isinstance(witness_bytes, dict) or any(
                not isinstance(name, str) or not isinstance(raw, bytes)
                for name, raw in witness_bytes.items())):
        raise ProposalAdapterRejected("scalar witness closure is not an exact byte map")
    if mode in COVERAGE_MODES:
        certificates, retained_certificates, witnesses = family_evidence(
            mode, prepared["request"], output, prepared["input_document"], witness_bytes)
        auxiliary = [(row["artifact"], witness_bytes[row["logical_name"]]) for row in witnesses]
    else:
        validate_category_output(output, mode, prepared["input_document"])
        if mode == "fusion_empty":
            witnesses = witness_bytes
            proof_ref = output["empty_locus_proof"]
            proof_name = "nocat/empty_proof.json"
            if proof_ref is not None:
                if (output["execution_outcome"] != "COMPLETED" or output["complete_presentations"] or
                        not isinstance(proof_ref, dict) or set(proof_ref) != {"file", "sha256"} or
                        proof_ref["file"] != proof_name or proof_name not in witnesses or
                        proof_ref["sha256"] != _sha256(witnesses[proof_name])):
                    raise ProposalAdapterRejected("global F-empty proof return is inconsistent")
                proof = CI.loads_source_json(
                    witnesses[proof_name], "global F-empty proof diagnostics", allow_float=True)
                proof_schema = db_schema.schema("ring_result_v2.schema.json")
                jsonschema.validate(proof, {"$ref": "#/$defs/nocat_proof", "$defs": proof_schema["$defs"]})
                for ref in db_schema.nocat_proof_witnesses(proof):
                    raw = witnesses.get(ref["file"])
                    if raw is None or _sha256(raw) != ref["sha256"]:
                        raise ProposalAdapterRejected("global F-empty proof omitted or changed a witness")
                    CI.loads_exact_json(raw.decode("utf-8"))
                candidate = {
                    "schema": "nocat-empty-locus-certificate-candidate@v1",
                    "authority": "untrusted_empty_locus_candidate_no_verdict_no_admission_no_writer",
                    "request_id": prepared["request"]["request_id"], "proof": proof}
                raw = json.dumps(candidate, ensure_ascii=False, sort_keys=True,
                                 separators=(",", ":"), allow_nan=False).encode("utf-8")
                reference = REFERENCE.build("nocat-empty-candidate-sha256-" + _sha256(raw),
                                            candidate["schema"], raw)
                certificates = [{"certificate_kind": "empty_locus", "artifact": reference,
                                 "scientific_authority": False}]
                retained_certificates = [(reference, raw)]
            elif proof_name in witnesses:
                raise ProposalAdapterRejected("global F-empty return omitted its proof binding")
            # Keep all returned witnesses, including nonterminal attempts. References
            # identify recorded bytes only; no current-code lock or proof cache.
            for name, raw in sorted(witnesses.items()):
                reference = REFERENCE.build(
                    "nocat-evidence-sha256-" + _sha256(raw),
                    "nocat-proof-diagnostics@v1" if name == proof_name else "exact-polynomial-witness@v1",
                    raw)
                auxiliary.append((reference, raw))
        elif witness_bytes:
            raise ProposalAdapterRejected("ordinary scalar return has undeclared witness bytes")
    output_raw = CI.canonical_bytes(output)
    output_reference = REFERENCE.build(
        ("category-atlas-producer-output-sha256-" if mode == "fusion_atlas" else
         "category-producer-output-sha256-") + _sha256(output_raw),
        CATEGORY_ATLAS_OUTPUT_SCHEMA if mode == "fusion_atlas" else
        CATEGORY_COVERAGE_OUTPUT_SCHEMA if mode == "fusion_main_slice" else CATEGORY_OUTPUT_SCHEMA,
        output_raw)
    return COMPLETION.materialize_batch(
        prepared["request"], output["complete_presentations"],
        output["execution_outcome"], output["raw_engine_candidates_seen"],
        output["detail"], lane="category_coordinates", route=body["solver_route_profile"],
        source_mode=body["source_mode"],
        presentation_profile=body["presentation_profile"],
        input_artifacts=body["input_artifacts"],
        retained_input_bytes=prepared["retained_input_bytes"],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)],
        certificate_candidates=certificates, retained_certificate_bytes=retained_certificates,
        retained_auxiliary_bytes=auxiliary)


def family_evidence(mode, request, output, input_document, witness_bytes):
    """Project the whole returned finite domain without a coverage verdict.

    Fresh materialization and archived-return reading share this operation.
    It neither runs algebra nor validates the truth of a candidate certificate.
    """
    validate_family_output(mode, output, input_document, witness_bytes)
    certificates, retained_certificates, witnesses = [], [], []
    if output["execution_outcome"] == "COMPLETED" and output["coverage_candidate_payload"] is not None:
        proposal_references = [
            COMPLETION.presentation_reference(
                CI.canonical_bytes(row["spec"]),
                request["body"]["presentation_profile"])
            for row in output["complete_presentations"]]
        if proposal_references:
            candidate = F_COVERAGE.build_candidate(
                request, proposal_references,
                output["coverage_candidate_payload"], witness_bytes)
            reference = F_COVERAGE.candidate_reference(candidate)
            certificates = [{
                "certificate_kind": "solution_family_coverage",
                "artifact": reference, "scientific_authority": False}]
            retained_certificates = [(reference, CI.canonical_bytes(candidate))]
            witnesses = candidate["body"]["witness_artifacts"]
        else:
            # An empty family retains all elimination witnesses, not a
            # positive-family candidate or an inferred empty-locus verdict.
            witnesses = [{
                "logical_name": name, "witness_kind": kind,
                "artifact": REFERENCE.build(
                    F_COVERAGE.witness_artifact_id(name, digest),
                    "exact-polynomial-witness@v1", witness_bytes[name]),
            } for name, kind, digest in sorted(
                F_COVERAGE.witness_reference_rows(
                    output["coverage_candidate_payload"]))]
    return certificates, retained_certificates, witnesses


def propose_scalar_fusion(
        n_reference, n_raw, *, full_domain=False, empty_domain=False,
        environment=None, source_mode="source_blind_discovery", coverage_method="full_atlas"):
    """Complete the selected find-one, finite-domain or global-empty F request.

    Retain every returned presentation and witness. An empty return alone is
    not a nonexistence proof; a candidate is not yet independent C8 coverage.
    """
    prepared = prepare_scalar_fusion(
        n_reference, n_raw, full_domain=full_domain, empty_domain=empty_domain,
        environment=environment, source_mode=source_mode, coverage_method=coverage_method)
    returned = run_category_driver(prepared["mode"], n_raw, prepared["environment"])
    output, witnesses = (returned if prepared["mode"] in COVERAGE_MODES | {"fusion_empty"}
                         else (returned, None))
    return complete_scalar_return(prepared, output, witnesses)


def propose_scalar_braiding(
        parent_execution, *, full_domain=False, environment=None,
        source_mode="source_blind_discovery"):
    """Complete or enumerate the declared R domain over one exact proved F."""
    prepared = prepare_scalar_braiding(
        parent_execution, full_domain=full_domain,
        environment=environment, source_mode=source_mode)
    output = run_category_driver(
        prepared["mode"], prepared["driver_input_raw"], prepared["environment"])
    return complete_scalar_return(prepared, output)


COMMAND_SCHEMA = (
    "scientific-scalar-category-proposal-campaign-command@v1-candidate")
SNAPSHOT_SCHEMA = (
    "scientific-causal-proposal-campaign-snapshot@v1-candidate")
SESSION_PROFILE = "persistent-untrusted-direct-scalar-fr-proposer@v1-candidate"
PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"

_DRIVER_RELATIVE = (
    "prototype/jl/scientific_scalar_category_proposal_driver.jl")
_CONTROLLER_SNAPSHOT_FILES = (
    "prototype/autotqft/backends/singular_progress.py",
    "prototype/autotqft/completion/scalar.py",
    "prototype/autotqft/__init__.py",
    "prototype/autotqft/backends/__init__.py",
    "prototype/autotqft/backends/julia_process.py",
)
_SNAPSHOT_FILES = (
    _DRIVER_RELATIVE,
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)
_SESSION_COMPONENT_FILES = _CONTROLLER_SNAPSHOT_FILES + _SNAPSHOT_FILES
_MODES = {"fusion", "braiding"}
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_NS_PER_SECOND = 1_000_000_000
_PROGRESS_SILENCE_SHORT_NS = 5 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_MEDIUM_NS = 15 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_LONG_NS = 30 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_MEDIUM_AFTER_NS = 30 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_LONG_AFTER_NS = 2 * 60 * 60 * _NS_PER_SECOND
_MAX_WORKER_PROTOCOL_LINE_CHARACTERS = 64 * 1024


class CausalProposalCampaignRejected(ValueError):
    """A persistent proposer request is malformed or unsupported."""


class CausalProposalCampaignUnavailable(RuntimeError):
    """The bound persistent proposer worker is operationally unavailable."""

    def __init__(self, detail, *, worker_exit=None):
        super().__init__(detail)
        self.worker_exit = worker_exit


def _progress_silence_interval_ns(elapsed_nanoseconds):
    """Choose a dynamically paced observation interval for a silent worker.

    This is an operational display cadence, not a timeout, budget, progress
    percentage, or scientific input.  The interval widens after the request
    has demonstrated that it belongs to a long opaque stage.
    """
    if elapsed_nanoseconds < _PROGRESS_SILENCE_MEDIUM_AFTER_NS:
        return _PROGRESS_SILENCE_SHORT_NS
    if elapsed_nanoseconds < _PROGRESS_SILENCE_LONG_AFTER_NS:
        return _PROGRESS_SILENCE_MEDIUM_NS
    return _PROGRESS_SILENCE_LONG_NS


def _singular_native_progress_payload(
        *, partial_count, partial_tail, native_counts,
        reported_partial_count, reported_native_counts,
        last_worker_message, last_worker_stage, line_completed):
    """Build one bounded raw+typed view of a native protocol interval."""
    partial_delta = max(0, partial_count - reported_partial_count)
    native_deltas = tuple(
        current - previous for current, previous in
        zip(native_counts, reported_native_counts))
    message = (
        "Singular native protocol advanced by %d characters to %d total "
        "since its last complete line" % (partial_delta, partial_count))
    if line_completed:
        message += "; the overlong protocol line is now complete"
    message += (
        "; internal events since last report: "
        "new_standard_basis_elements=%d, reductions_to_zero=%d, "
        "postponed_reductions=%d, hilbert_criteria=%d" % native_deltas)
    try:
        tail_fields = SINGULAR_TELEMETRY.scan_native_tail(partial_tail)
        for key, label in (("latest_leading_term_degree", "latest leading-term degree"),
                           ("latest_critical_pair_queue", "latest critical-pair queue")):
            if tail_fields[key] is not None:
                message += "; %s=%d" % (label, tail_fields[key])
    except Exception:
        tail_fields = None  # Optional interpretation cannot break raw observation.
    # Keep the bounded raw tail last: terminal renderers may truncate long
    # messages, while interpreted counters must remain visible near the front.
    message += "; raw protocol tail: " + partial_tail
    if last_worker_message is not None:
        message += "; enclosing worker stage: " + last_worker_message
    if tail_fields is None:
        return message, None
    try:
        stage = (
            SINGULAR_TELEMETRY.stage_payload_from_event(last_worker_stage)
            if last_worker_stage is not None else
            SINGULAR_TELEMETRY.parse_stage_message(last_worker_message))
        observation = SINGULAR_TELEMETRY.build_observation(
            protocol_character_delta=partial_delta,
            protocol_character_total=partial_count,
            new_standard_basis_elements_delta=native_deltas[0],
            reductions_to_zero_delta=native_deltas[1],
            postponed_reductions_delta=native_deltas[2],
            hilbert_criteria_delta=native_deltas[3],
            latest_leading_term_degree=tail_fields[
                "latest_leading_term_degree"],
            latest_critical_pair_queue=tail_fields[
                "latest_critical_pair_queue"],
            stage=stage)
    except Exception:
        # Typed telemetry is an optional view over the already retained raw
        # counters/tail.  It can never poison or alter a solver request.
        observation = None
    return message, observation


def validate_snapshot_manifest(document, *, expected_components=None):
    """Check recorded content, optionally enforcing a new producer's inventory.

    A historical descriptor is not a current-source or execution capability.
    Its immutable names must not be compared with today's repository layout.
    New sessions explicitly supply their complete current component inventory.
    """
    required = {
        "schema", "session_profile", "session_nonce", "session_id",
        "implementation_snapshot_sha256", "components",
        "scientific_authority", "coverage_authority", "identity_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != SNAPSHOT_SCHEMA or
            document.get("session_profile") != SESSION_PROFILE or
            not isinstance(document.get("session_nonce"), str) or
            not _OPAQUE.fullmatch(document["session_nonce"]) or
            any(document[field] is not False for field in (
                "scientific_authority", "coverage_authority",
                "identity_authority", "writer_authority",
                "product_authority"))):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot manifest changed shape or authority")
    components = document["components"]
    if not isinstance(components, list) or not components:
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot has no component inventory")
    rows = []
    for row in components:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "byte_count", "sha256"} or
                not isinstance(row.get("logical_name"), str) or
                not row["logical_name"] or
                "\\" in row["logical_name"] or
                PurePosixPath(row["logical_name"]).is_absolute() or
                PurePosixPath(row["logical_name"]).as_posix() != row["logical_name"] or
                any(part in {".", ".."} for part in row["logical_name"].split("/")) or
                isinstance(row.get("byte_count"), bool) or
                not isinstance(row.get("byte_count"), int) or
                row["byte_count"] < 0 or
                not isinstance(row.get("sha256"), str) or
                not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
            raise CausalProposalCampaignRejected(
                "persistent proposer snapshot component is malformed")
        rows.append([
            row["logical_name"], row["byte_count"], row["sha256"]])
    if (
            (expected_components is not None and
             [row[0] for row in rows] != list(expected_components)) or
            len({row[0] for row in rows}) != len(rows)):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot component inventory changed")
    snapshot_digest = _sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))
    expected_session_id = (
        "causal-proposal-campaign-session-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-causal-proposal-campaign-session@v1",
            SESSION_PROFILE, document["session_nonce"], snapshot_digest,
        ])))
    if (
            document["implementation_snapshot_sha256"] != snapshot_digest or
            document["session_id"] != expected_session_id):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot content address is stale")
    return document


def loads_snapshot_manifest(raw):
    try:
        document = CI.loads_canonical_document(raw, "persistent proposer snapshot")
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot is not a canonical exact JSON object") from exc
    return validate_snapshot_manifest(document)


def snapshot_proposer_sources():
    sources = {}
    rows = []
    for relative in _SESSION_COMPONENT_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer component is unavailable") from exc
        if relative in _SNAPSHOT_FILES:
            sources[relative] = raw
        rows.append([relative, len(raw), _sha256(raw)])
    return sources, rows, _sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))


def _write_snapshot(root, sources):
    for relative, raw in sources.items():
        suffix = relative.removeprefix("prototype/jl/")
        target = os.path.join(root, *suffix.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(raw)


def _launch_worker(arguments, *, environment):
    """Single instrumentable launch point for the untrusted proposer worker."""
    stderr_path = os.path.join(os.path.realpath(arguments[-1]),
                               "worker.stderr.log")
    with open(stderr_path, "xb") as stderr_handle:
        return subprocess.Popen(
            arguments, cwd=_REPO, env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr_handle,
            text=True, encoding="utf-8", bufsize=1)


class CausalProposalCampaignSession:
    """One process-local persistent direct-F/R proposal worker."""

    def __init__(self, *, session_nonce, environment=None):
        self._process = None
        self._stderr_reader = None
        self._temporary = None
        self._closed = False
        self._poisoned = False
        self._request_ordinal = 0
        self._telemetry = {
            "session_profile": SESSION_PROFILE,
            "implementation_snapshot_sha256": None,
            "implementation_snapshot_count": 0,
            "implementation_snapshot_file_count": 0,
            "implementation_snapshot_byte_count": 0,
            "worker_process_launch_attempt_count": 0,
            "worker_process_started_count": 0,
            "worker_restart_count": 0,
            "request_count": 0,
            "sealed_request_count": 0,
            "last_sealed_request_ordinal": 0,
            "fusion_request_count": 0,
            "braiding_request_count": 0,
            "raw_engine_candidates_seen": 0,
            "temporary_input_file_write_count": 0,
            "temporary_input_byte_count": 0,
            "temporary_output_file_read_count": 0,
            "temporary_output_byte_count": 0,
            "request_directory_cleanup_count": 0,
            "worker_protocol_log_line_count": 0,
            "worker_progress_event_count": 0,
            "worker_progress_observer_failure_count": 0,
            "worker_poison_count": 0,
            "snapshot_elapsed_ns": 0,
            "worker_startup_elapsed_ns": 0,
            "request_transport_write_elapsed_ns": 0,
            "proposal_roundtrip_elapsed_ns": 0,
            "result_transport_read_elapsed_ns": 0,
            "request_cleanup_elapsed_ns": 0,
            "explicit_fsync_count": 0,
        }
        try:
            if (
                    not isinstance(session_nonce, str) or
                    not _OPAQUE.fullmatch(session_nonce)):
                raise CausalProposalCampaignRejected(
                    "persistent proposer session nonce is not portable")
            started = time.perf_counter_ns()
            self._sources, snapshot_rows, snapshot_digest = snapshot_proposer_sources()
            self._telemetry["snapshot_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["implementation_snapshot_sha256"] = snapshot_digest
            self._telemetry["implementation_snapshot_count"] = 1
            self._telemetry["implementation_snapshot_file_count"] = len(
                snapshot_rows)
            self._telemetry["implementation_snapshot_byte_count"] = sum(
                row[1] for row in snapshot_rows)
            self._session_id = (
                "causal-proposal-campaign-session-sha256-" +
                _sha256(CI.canonical_bytes([
                    "autotqft-causal-proposal-campaign-session@v1",
                    SESSION_PROFILE, session_nonce, snapshot_digest,
                ])))
            self._snapshot_manifest = {
                "schema": SNAPSHOT_SCHEMA,
                "session_profile": SESSION_PROFILE,
                "session_nonce": session_nonce,
                "session_id": self._session_id,
                "implementation_snapshot_sha256": snapshot_digest,
                "components": [
                    {
                        "logical_name": relative,
                        "byte_count": byte_count,
                        "sha256": digest,
                    }
                    for relative, byte_count, digest in snapshot_rows
                ],
                "scientific_authority": False,
                "coverage_authority": False,
                "identity_authority": False,
                "writer_authority": False,
                "product_authority": False,
            }
            validate_snapshot_manifest(
                self._snapshot_manifest, expected_components=_SESSION_COMPONENT_FILES)
            self._snapshot_manifest_raw = CI.canonical_bytes(
                self._snapshot_manifest)
            self._environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
            self._temporary = tempfile.TemporaryDirectory(
                prefix="autotqft-causal-proposal-campaign-")
            self._root = os.path.realpath(self._temporary.name)
            self._stderr_path = os.path.join(
                self._root, "worker.stderr.log")
            snapshot_root = os.path.join(self._root, "jl")
            _write_snapshot(snapshot_root, self._sources)
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            self._telemetry["worker_process_launch_attempt_count"] = 1
            started = time.perf_counter_ns()
            self._process = _launch_worker(
                category_driver_command(
                    self._environment, driver, "--session", self._root),
                environment=self._environment)
            try:
                self._stderr_reader = open(
                    self._stderr_path, encoding="utf-8", errors="replace")
            except OSError:
                pass  # Optional display channel; raw worker logging remains.
            self._telemetry["worker_process_started_count"] = 1
            self._read_marker("AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr")
            self._telemetry["worker_startup_elapsed_ns"] = (
                time.perf_counter_ns() - started)
        except CausalProposalCampaignRejected:
            self._abort()
            raise
        except CausalProposalCampaignUnavailable:
            self._abort()
            raise
        except (OSError, TypeError, ValueError) as exc:
            self._abort()
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker could not be initialized") from exc

    def __reduce__(self):
        raise TypeError("persistent proposer sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("persistent proposer sessions are process-local")

    @property
    def telemetry(self):
        return CI.copy_exact(self._telemetry)

    @property
    def session_id(self):
        return self._session_id

    @property
    def snapshot_manifest(self):
        return CI.copy_exact(self._snapshot_manifest)

    @property
    def snapshot_manifest_raw(self):
        return bytes(self._snapshot_manifest_raw)

    @property
    def next_request_ordinal(self):
        self._require_live()
        return self._request_ordinal + 1

    @property
    def worker_alive(self):
        return (
            not self._closed and not self._poisoned and
            self._process is not None and self._process.poll() is None)

    def _progress_event(
            self, *, event_kind, request_id, mode, event_ordinal,
            elapsed_nanoseconds, message,
            singular_native_observation=None,
            singular_exact_gb_stage=None):
        phase, state = {
            "REQUEST_DISPATCHED": ("producer_request", "STARTED"),
            "WORKER_PROGRESS": ("producer_worker", "OBSERVED"),
            "WORKER_NATIVE_PROTOCOL_PROGRESS":
                ("producer_worker", "PROGRESS"),
            "WORKER_RESPONSE_PENDING": ("producer_worker", "OBSERVED"),
            "REQUEST_RESPONSE_RECEIVED": ("producer_request", "RETURNED"),
        }[event_kind]
        event = {
            "schema": PROGRESS_SCHEMA,
            "lane": "category_persistent_proposer",
            "context": self._session_id,
            "phase": phase,
            "unit_kind": "proposal_request",
            "unit_id": request_id,
            "unit_ordinal": self._request_ordinal,
            "unit_count": None,
            "state": state,
            "event_kind": event_kind,
            "request_ordinal": self._request_ordinal,
            "request_id": request_id,
            "mode": mode,
            "event_ordinal": event_ordinal,
            "elapsed_nanoseconds": elapsed_nanoseconds,
            "message": message,
            "request_identity_influence": False,
            "proposal_result_identity_influence": False,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
            "coverage_authority": False,
            "identity_authority": False,
        }
        # These optional values were already checked by their parsing/building
        # owner. The observer receives its own exact copy in _emit_progress.
        if singular_native_observation is not None:
            event["singular_native_observation"] = singular_native_observation
        if singular_exact_gb_stage is not None:
            event["singular_exact_gb_stage"] = singular_exact_gb_stage
        return event

    def _emit_progress(self, observer, event):
        self._telemetry["worker_progress_event_count"] += 1
        if observer is None:
            return None
        try:
            observer(CI.copy_exact(event))
        except Exception:
            # Progress is operational and verdict-inert.  A broken observer is
            # disabled for the rest of this request without changing the
            # producer request or its scientific result.
            self._telemetry["worker_progress_observer_failure_count"] += 1
            return None
        return observer

    def _read_marker(
            self, expected, *, progress_observer=None,
            progress_context=None, first_event_ordinal=1,
            started_nanoseconds=None):
        """Read one control response; native stderr has no protocol authority.

        The bounded stdout reader is identical with or without an observer.
        Native output is drained in chunks from the existing regular log:
        neither an unterminated line nor a forged marker can swallow or create
        a response. Only a bounded tail and counters survive a long native line.
        """
        if self._process is None or self._process.stdout is None:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker has no response channel")
        received = queue.Queue(maxsize=1)
        control = self._process.stdout

        def read_response():
            try:
                received.put((control.readline(1024), None))
            except Exception as exc:
                received.put((None, exc))

        reader = threading.Thread(
            target=read_response, name="autotqft-proposer-control-reader",
            daemon=True)
        reader.start()
        event_ordinal = first_event_ordinal
        silent_since = time.perf_counter_ns()
        last_worker_message = last_worker_stage = None
        buffered = tail = ""
        count = reported_count = 0
        counts = reported_counts = (0, 0, 0, 0)

        def emit(kind, message, **optional):
            nonlocal progress_observer, event_ordinal, silent_since
            silent_since = time.perf_counter_ns()
            if progress_context is not None:
                progress_observer = self._emit_progress(
                    progress_observer, self._progress_event(
                        event_kind=kind, event_ordinal=event_ordinal,
                        elapsed_nanoseconds=(
                            silent_since - started_nanoseconds
                            if started_nanoseconds is not None else 0),
                        message=message, **optional, **progress_context))
                event_ordinal += 1

        def native_event(completed=False):
            nonlocal reported_count, reported_counts
            if count > reported_count:
                message, observation = _singular_native_progress_payload(
                    partial_count=count, partial_tail=tail,
                    native_counts=counts,
                    reported_partial_count=reported_count,
                    reported_native_counts=reported_counts,
                    last_worker_message=last_worker_message,
                    last_worker_stage=last_worker_stage,
                    line_completed=completed)
                emit("WORKER_NATIVE_PROTOCOL_PROGRESS", message,
                     singular_native_observation=observation)
                reported_count, reported_counts = count, counts

        def drain_native(*, final=False):
            nonlocal buffered, tail, count, counts, reported_count
            nonlocal reported_counts, last_worker_message, last_worker_stage
            handle = self._stderr_reader
            # Final drain happens after the worker flushed stderr and emitted
            # its control response. During computation each poll is bounded.
            remaining_chunks = 4
            while final or remaining_chunks > 0:
                remaining_chunks -= 1
                if handle is None:
                    return
                try:
                    chunk = handle.read(_MAX_WORKER_PROTOCOL_LINE_CHARACTERS)
                except (OSError, ValueError):
                    # A display read failure cannot change the solver result.
                    handle.close()
                    self._stderr_reader = None
                    return
                if not chunk:
                    return
                pieces = chunk.split("\n")
                for index, piece in enumerate(pieces):
                    count += len(piece)
                    tail = (tail + piece)[-512:]
                    counts = tuple(
                        previous + piece.count(token)
                        for previous, token in zip(counts, "s-.h"))
                    if count <= _MAX_WORKER_PROTOCOL_LINE_CHARACTERS:
                        buffered += piece
                    else:
                        buffered = ""
                    if index == len(pieces) - 1:
                        continue
                    self._telemetry["worker_protocol_log_line_count"] += 1
                    if count > _MAX_WORKER_PROTOCOL_LINE_CHARACTERS:
                        native_event(completed=True)
                    else:
                        try:
                            stage = SINGULAR_TELEMETRY.parse_stage_protocol_line(
                                buffered)
                        except Exception:
                            stage = None
                        if stage is not None:
                            last_worker_stage = stage
                        else:
                            last_worker_message = buffered
                        emit("WORKER_PROGRESS", buffered,
                             singular_exact_gb_stage=stage)
                    buffered = tail = ""
                    count = reported_count = 0
                    counts = reported_counts = (0, 0, 0, 0)

        while True:
            drain_native()
            now = time.perf_counter_ns()
            elapsed = now - started_nanoseconds if started_nanoseconds else 0
            interval = _progress_silence_interval_ns(elapsed)
            if now - silent_since >= interval:
                if count > reported_count:
                    native_event()
                elif progress_observer is not None:
                    message = (
                        "worker process remains present; response pending"
                        if self._process.poll() is None else
                        "worker exited; control response pending")
                    if last_worker_message is not None:
                        message += "; last confirmed worker message: " + \
                            last_worker_message
                    emit("WORKER_RESPONSE_PENDING", message)
                else:
                    silent_since = now
            try:
                line, error = received.get(timeout=min(
                    1.0, max(0.001, interval / _NS_PER_SECOND)))
            except queue.Empty:
                continue
            drain_native(final=True)
            native_event()
            reader.join()
            if error is not None:
                raise CausalProposalCampaignUnavailable(
                    "persistent proposer control channel failed") from error
            if line != expected + "\n":
                raise CausalProposalCampaignUnavailable(
                    "persistent proposer control response is absent, "
                    "truncated, or unexpected")
            emit("REQUEST_RESPONSE_RECEIVED", None)
            return

    def _abort(self):
        process = self._process
        self._process = None
        if process is not None and process.poll() is None:
            try:
                process.kill()
                process.wait()
            except OSError:
                pass
        handle = getattr(self, "_stderr_reader", None)
        if handle is not None:
            handle.close()
            self._stderr_reader = None
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None

    def _worker_exit_observation(self):
        """Capture one already-available worker wait status and exact stderr.

        This is operational evidence only.  A live worker whose stdout closed
        without an available wait status is killed by ``_abort`` but is not
        relabelled as an observed process exit.
        """
        process = self._process
        if process is None:
            return None
        returncode = process.poll()
        if returncode is None:
            try:
                returncode = process.wait(timeout=0.05)
            except subprocess.TimeoutExpired:
                return None
        try:
            with open(self._stderr_path, "rb") as handle:
                stderr_raw = handle.read()
        except OSError:
            return None
        if returncode < 0:
            wait_status_kind = "SIGNAL"
            exit_code = None
            signal_number = -returncode
        else:
            wait_status_kind = "EXIT_CODE"
            exit_code = returncode
            signal_number = None
        return {
            "producer_session_id": self._session_id,
            "request_ordinal": self._request_ordinal,
            "wait_status_kind": wait_status_kind,
            "process_returncode": returncode,
            "exit_code": exit_code,
            "signal_number": signal_number,
            "stderr_raw": stderr_raw,
        }

    def _poison(self, detail, exc=None):
        if not self._poisoned:
            self._poisoned = True
            self._telemetry["worker_poison_count"] += 1
        worker_exit = self._worker_exit_observation()
        self._abort()
        error = CausalProposalCampaignUnavailable(
            detail, worker_exit=worker_exit)
        if exc is None:
            raise error
        raise error from exc

    def _require_live(self):
        if self._closed:
            raise CausalProposalCampaignRejected(
                "persistent proposer worker is already closed")
        if self._poisoned or self._process is None:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker is poisoned or unavailable")

    def execute(
            self, mode, input_raw, *, dispatch_observer=None,
            progress_observer=None):
        """Execute one complete direct F or R proposal request."""
        self._require_live()
        if mode not in _MODES:
            raise CausalProposalCampaignRejected(
                "persistent proposer supports direct scalar F/R only")
        try:
            input_document = exact_scalar_input(
                input_raw, "persistent proposer input")
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalProposalCampaignRejected(
                "persistent proposer input is not exact spec@v3") from exc
        if dispatch_observer is not None and not callable(dispatch_observer):
            raise CausalProposalCampaignRejected(
                "persistent proposer dispatch observer is not callable")
        if progress_observer is not None and not callable(progress_observer):
            raise CausalProposalCampaignRejected(
                "persistent proposer progress observer is not callable")
        self._request_ordinal += 1
        request_id = "request-%06d" % self._request_ordinal
        request_directory = os.path.join(self._root, request_id)
        input_path = os.path.join(request_directory, "input.spec.json")
        output_path = os.path.join(request_directory, "proposal-result.json")
        transport_started = time.perf_counter_ns()
        try:
            os.mkdir(request_directory)
            with open(input_path, "xb") as handle:
                handle.write(input_raw)
            self._telemetry["temporary_input_file_write_count"] += 1
            self._telemetry["temporary_input_byte_count"] += len(input_raw)
            self._telemetry["request_transport_write_elapsed_ns"] += (
                time.perf_counter_ns() - transport_started)
            if dispatch_observer is not None:
                dispatch_observer()
            progress_context = {
                "request_id": request_id,
                "mode": mode,
            }
            command = {
                "schema": COMMAND_SCHEMA,
                "command": "propose",
                "request_id": request_id,
                "mode": mode,
                "input_path": input_path,
                "output_path": output_path,
            }
            roundtrip_started = time.perf_counter_ns()
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            progress_observer = self._emit_progress(
                progress_observer,
                self._progress_event(
                    event_kind="REQUEST_DISPATCHED",
                    event_ordinal=1,
                    elapsed_nanoseconds=(
                        time.perf_counter_ns() - roundtrip_started),
                    message=None,
                    **progress_context))
            self._read_marker(
                "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " + request_id,
                progress_observer=progress_observer,
                progress_context=progress_context,
                first_event_ordinal=2,
                started_nanoseconds=roundtrip_started)
            self._telemetry["proposal_roundtrip_elapsed_ns"] += (
                time.perf_counter_ns() - roundtrip_started)
            read_started = time.perf_counter_ns()
            with open(output_path, "rb") as handle:
                output_raw = handle.read()
            self._telemetry["result_transport_read_elapsed_ns"] += (
                time.perf_counter_ns() - read_started)
            self._telemetry["temporary_output_file_read_count"] += 1
            self._telemetry["temporary_output_byte_count"] += len(output_raw)
        except (
                AttributeError, BrokenPipeError, OSError, ValueError,
                CausalProposalCampaignUnavailable) as exc:
            self._poison(
                "persistent proposer failed during one request", exc)
        finally:
            cleanup_started = time.perf_counter_ns()
            if os.path.isdir(request_directory):
                shutil.rmtree(request_directory)
                self._telemetry["request_directory_cleanup_count"] += 1
            self._telemetry["request_cleanup_elapsed_ns"] += (
                time.perf_counter_ns() - cleanup_started)
        try:
            output = CI.loads_exact_json(output_raw.decode("utf-8"))
            if CI.canonical_bytes(output) != output_raw:
                raise ValueError("persistent proposer output is not canonical")
            validate_category_output(output, mode, input_document)
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            self._poison(
                "persistent proposer emitted an invalid exact result", exc)
        self._telemetry["request_count"] += 1
        self._telemetry["sealed_request_count"] += 1
        self._telemetry["last_sealed_request_ordinal"] = self._request_ordinal
        self._telemetry[mode + "_request_count"] += 1
        self._telemetry["raw_engine_candidates_seen"] += output[
            "raw_engine_candidates_seen"]
        return output

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self._poisoned or self._process is None:
            self._abort()
            return
        request_id = "close-%06d" % (self._request_ordinal + 1)
        command = {
            "schema": COMMAND_SCHEMA,
            "command": "close",
            "request_id": request_id,
            "mode": None,
            "input_path": None,
            "output_path": None,
        }
        try:
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            self._read_marker(
                "AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " + request_id)
            if self._process.wait() != 0:
                raise CausalProposalCampaignUnavailable(
                    "persistent proposer worker did not close cleanly")
        except (AttributeError, BrokenPipeError, OSError, ValueError) as exc:
            self._poison(
                "persistent proposer worker could not close cleanly", exc)
        finally:
            self._abort()

    def __enter__(self):
        self._require_live()
        return self

    def __exit__(self, exc_type, _exc, _traceback):
        if exc_type is not None:
            self._abort()
            self._closed = True
            return False
        self.close()
        return False
