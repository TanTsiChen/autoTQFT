"""Complete scalar N-to-F and parent-bound F-to-R solver returns.

Scalar N->F, per-F R and finite-domain returns share one lossless completion
boundary. Verification and covered-family quotients have their own owners.
Preparation is separate from execution for the existing causal campaign;
all proposals and candidate evidence remain
untrusted until the corresponding independent consumer verifies them.
This owner grants no validity, coverage, emptiness, equivalence, identity,
admission, writer, or product authority.
"""

from autotqft.completion import contract as COMPLETION
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import db_schema
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import julia_process as BACKEND
from autotqft.verification import local_batch as CHILD
from autotqft.evidence import reference as REFERENCE
from autotqft.verification.scalar_coverage import FUSION as F_COVERAGE


CATEGORY_OUTPUT_SCHEMA = (
    "scientific-scalar-category-proposal-output@v1-candidate")
CATEGORY_ATLAS_OUTPUT_SCHEMA = (
    "scientific-scalar-fusion-atlas-proposal-output@v1-candidate")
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
    """One exact scalar/atlas return contract for producers and archive replay."""
    if mode not in {"fusion", "braiding", "fusion_atlas", "fusion_empty"}:
        raise ProposalAdapterRejected("unknown scalar producer mode")
    atlas = mode == "fusion_atlas"
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if atlas:
        required.add("coverage_candidate_payload")
    if mode == "fusion_empty":
        required.add("empty_locus_proof")
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != (
                CATEGORY_ATLAS_OUTPUT_SCHEMA if atlas else CATEGORY_OUTPUT_SCHEMA) or
            output.get("authority") != (
                _ATLAS_OUTPUT_AUTHORITY if atlas else _OUTPUT_AUTHORITY) or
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
        if mode in {"fusion", "fusion_atlas", "fusion_empty"}:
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


def validate_atlas_output(output, input_document, witness_bytes):
    validate_category_output(output, "fusion_atlas", input_document)
    if output["execution_outcome"] != "COMPLETED":
        if output["coverage_candidate_payload"] is not None or witness_bytes:
            raise ProposalAdapterRejected(
                "noncompleted full-atlas return retained set evidence")
        return output
    coverage = output["coverage_candidate_payload"]
    if not isinstance(coverage, dict):
        raise ProposalAdapterRejected(
            "completed full-atlas return omitted its coverage candidate payload")
    try:
        expected_rows = F_COVERAGE.witness_reference_rows(coverage)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "full-atlas coverage payload has invalid witness references") from exc
    expected_names = {row[0] for row in expected_rows}
    if set(witness_bytes) != expected_names:
        raise ProposalAdapterRejected(
            "full-atlas witness bytes differ from its complete manifest")
    for logical_name, _kind, digest in expected_rows:
        raw = witness_bytes[logical_name]
        F_COVERAGE.validate_exact_json_bytes(raw, "full-atlas witness")
        if _sha256(raw) != digest:
            raise ProposalAdapterRejected(
                "full-atlas witness bytes differ from their exact digest")
    return output


def run_category_driver(mode, input_raw, environment, *, launch_observer=None):
    """Execute one scalar return, including all atlas witnesses when declared."""
    with_witnesses = mode in {"fusion_atlas", "fusion_empty"}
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
        witnesses = {}
        if os.path.isdir(witness_directory):
            for root, directories, files in os.walk(witness_directory):
                directories.sort()
                for name in sorted(files):
                    path = os.path.join(root, name)
                    relative = os.path.relpath(path, temporary).replace(os.sep, "/")
                    if relative in witnesses:
                        raise ProposalAdapterRejected(
                            "full-atlas producer repeated a witness path")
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
        source_mode="source_blind_discovery"):
    """Freeze an N-only F search or a declared full-ideal F domain, before launch."""
    if (type(full_domain) is not bool or type(empty_domain) is not bool or
            (full_domain and empty_domain)):
        raise ProposalAdapterRejected(
            "full_domain must declare one exact Boolean quantifier choice")
    input_document = exact_scalar_input(n_raw, "category N-only input")
    COMPLETION.validate_artifact_bytes(n_reference, n_raw, "category N-only input")
    if (input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected("fusion proposal requires exact scalar N-only spec@v3")
    route = ("scalar-pentagon-global-empty-locus@v1" if empty_domain else
             "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1" if full_domain
             else "scalar-pentagon-normal-return-batch@v1")
    request = COMPLETION.build_request(
        **COMPLETION.DIRECT_REQUEST_FIELDS[route],
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile=route,
        source_mode=source_mode)
    return _prepared_scalar(request, "fusion_empty" if empty_domain else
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

    Ordinary F/R, full-atlas and global F-empty outputs share assembly, not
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
    if (witness_bytes is not None or mode in {"fusion_atlas", "fusion_empty"}) and (
            not isinstance(witness_bytes, dict) or any(
                not isinstance(name, str) or not isinstance(raw, bytes)
                for name, raw in witness_bytes.items())):
        raise ProposalAdapterRejected("scalar witness closure is not an exact byte map")
    if mode == "fusion_atlas":
        certificates, retained_certificates, witnesses = atlas_evidence(
            prepared["request"], output, prepared["input_document"], witness_bytes)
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
        CATEGORY_ATLAS_OUTPUT_SCHEMA if mode == "fusion_atlas" else CATEGORY_OUTPUT_SCHEMA,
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


def atlas_evidence(request, output, input_document, witness_bytes):
    """Project the whole returned atlas and witnesses, without a coverage verdict.

    Fresh materialization and archived-return reading share this operation.
    It neither runs algebra nor validates the truth of a candidate certificate.
    """
    validate_atlas_output(output, input_document, witness_bytes)
    certificates, retained_certificates, witnesses = [], [], []
    if output["execution_outcome"] == "COMPLETED":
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
        environment=None, source_mode="source_blind_discovery"):
    """Complete the selected find-one, full-atlas or global-empty F request.

    Retain every returned presentation and witness. An empty return alone is
    not a nonexistence proof; an atlas is not yet independent C8 coverage.
    """
    prepared = prepare_scalar_fusion(
        n_reference, n_raw, full_domain=full_domain, empty_domain=empty_domain,
        environment=environment, source_mode=source_mode)
    returned = run_category_driver(prepared["mode"], n_raw, prepared["environment"])
    output, witnesses = (returned if prepared["mode"] in {"fusion_atlas", "fusion_empty"}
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
