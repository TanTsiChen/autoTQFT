"""Category-coordinate and symmetry-coordinate proposal-only adapters.

Scalar N->F, per-F R, finite-domain F/R, exact A1 construction and covered
scalar-family quotient proposals share one
lossless proposal boundary.  Preparation is separate from execution for the
existing causal campaign; all proposals and candidate evidence remain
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
from autotqft.identity import scalar_quotient as QUOTIENT
import db_schema
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import julia_process as BACKEND
from autotqft.verification import local_batch as CHILD
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import closed_object as OBJECT
from autotqft.verification.scalar_coverage import FUSION as F_COVERAGE
import solver_verifier_solution_domain as DOMAIN
from autotqft.completion import quantum_group as A1


CATEGORY_OUTPUT_SCHEMA = (
    "scientific-scalar-category-proposal-output@v1-candidate")
CATEGORY_ATLAS_OUTPUT_SCHEMA = (
    "scientific-scalar-fusion-atlas-proposal-output@v1-candidate")
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
FUSION_PRESENTATION_PROFILE = "complete-exact-nf-presentation@v1"
BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_CATEGORY_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_category_proposal_driver.jl")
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


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ProposalAdapterRejected(label + " bytes are not frozen")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalAdapterRejected(
            label + " artifact reference is invalid") from exc
    if expected != reference:
        raise ProposalAdapterRejected(
            label + " bytes differ from their artifact reference")


def _exact_spec(raw, label):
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


def _category_driver_command(environment, *arguments):
    """Use the shared Python-owned Julia process boundary."""
    try:
        return BACKEND.configured_julia_command(
            environment, *arguments, repo=_REPO)
    except BACKEND.ExactBackendProcessConfigurationError as exc:
        raise ProposalAdapterUnavailable(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required") from exc


def validate_category_output(output, mode, input_document):
    """One exact scalar/atlas return contract for producers and archive replay."""
    if mode not in {"fusion", "braiding", "fusion_atlas"}:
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
        if mode in {"fusion", "fusion_atlas"}:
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


def _run_category_driver(mode, input_raw, environment, *, launch_observer=None):
    """Execute one scalar return, including all atlas witnesses when declared."""
    atlas = mode == "fusion_atlas"
    with tempfile.TemporaryDirectory(prefix="autotqft-category-proposals-") as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        witness_directory = os.path.join(temporary, "f_completeness")
        with open(input_path, "xb") as handle:
            handle.write(input_raw)
        arguments = [mode, input_path] + ([witness_directory] if atlas else [])
        process = None
        try:
            process = subprocess.Popen(
                _category_driver_command(environment, _CATEGORY_DRIVER, *arguments),
                cwd=_REPO, env=environment, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=(None if environment.get("AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                        else subprocess.DEVNULL))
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
        if not atlas:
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
    body = request["body"]
    return {
        "mode": mode,
        "request": request,
        "input_document": input_document,
        "driver_input_raw": retained[0][1],
        "environment": VERIFY_ENVIRONMENT.scrub_source_blind(environment),
        "lane": "category_coordinates",
        "route": body["solver_route_profile"],
        "source_mode": body["source_mode"],
        "presentation_profile": body["presentation_profile"],
        "input_artifacts": [reference for reference, _raw in retained],
        "retained_input_bytes": retained,
    }


def _prepare_scalar_fusion(
        n_reference, n_raw, *, full_domain=False, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze an N-only F search or a declared full-ideal F domain, before launch."""
    if type(full_domain) is not bool:
        raise ProposalAdapterRejected(
            "full_domain must declare one exact Boolean quantifier choice")
    input_document = _exact_spec(n_raw, "category N-only input")
    _artifact_bytes_match(n_reference, n_raw, "category N-only input")
    if (input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected("fusion proposal requires exact scalar N-only spec@v3")
    request = COMPLETION.build_request(
        query_kind=("enumerate_declared_finite_solution_domain" if full_domain
                    else "find_one_presentation"),
        target_profile="fusion-category-validity@v1",
        presentation_profile=FUSION_PRESENTATION_PROFILE,
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile=(
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1" if full_domain
            else "scalar-pentagon-normal-return-batch@v1"),
        equivalence_profile=("fusion-equivalence@v1" if full_domain
                             else "no-equivalence-claim@v1"),
        source_mode=source_mode)
    return _prepared_scalar(request, "fusion_atlas" if full_domain else "fusion",
                            input_document, [(n_reference, n_raw)], environment)


def _prepare_scalar_braiding(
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
    input_document = _exact_spec(parent_raw, "category F parent")
    if input_document["indexing"] != "scalar@v1" or input_document["R"]:
        raise ProposalAdapterRejected("R proposal requires scalar N/F with no supplied R")
    request = COMPLETION.build_request(
        query_kind=("enumerate_declared_finite_solution_domain" if full_domain
                    else "complete_partial_presentation"),
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=(
            "scalar-hexagon-enumeration-normal-return-batch@v1" if full_domain
            else "scalar-hexagon-normal-return-batch@v1"),
        equivalence_profile=("joint-fr-equivalence@v1" if full_domain
                             else "no-equivalence-claim@v1"),
        source_mode=source_mode)
    return _prepared_scalar(
        request, "braiding", input_document,
        [(parent_reference, parent_raw), (parent_receipt_reference, parent_receipt_raw)],
        environment)


def _complete_scalar_category_children(prepared, output):
    """Interpret one exact producer return without invoking the producer."""
    required = {
        "mode", "request", "input_document", "driver_input_raw",
        "environment", "lane", "route", "source_mode",
        "presentation_profile", "input_artifacts", "retained_input_bytes",
    }
    if not isinstance(prepared, dict) or set(prepared) != required:
        raise ProposalAdapterRejected(
            "prepared scalar category invocation changed shape")
    validate_category_output(
        output, prepared["mode"], prepared["input_document"])
    output_raw = CI.canonical_bytes(output)
    output_reference = REFERENCE.build(
        "category-producer-output-sha256-" + _sha256(output_raw),
        CATEGORY_OUTPUT_SCHEMA, output_raw)
    return COMPLETION.materialize_batch(
        prepared["request"], output["complete_presentations"],
        output["execution_outcome"], output["raw_engine_candidates_seen"],
        output["detail"], lane=prepared["lane"], route=prepared["route"],
        source_mode=prepared["source_mode"],
        presentation_profile=prepared["presentation_profile"],
        input_artifacts=prepared["input_artifacts"],
        retained_input_bytes=prepared["retained_input_bytes"],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])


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


def _complete_scalar_fusion_atlas(prepared, output, witness_bytes):
    """Freeze one returned atlas, its coverage candidate, and all witnesses."""
    required = {
        "mode", "request", "input_document", "driver_input_raw",
        "environment", "lane", "route", "source_mode",
        "presentation_profile", "input_artifacts", "retained_input_bytes",
    }
    if not isinstance(prepared, dict) or set(prepared) != required or (
            prepared["mode"] != "fusion_atlas"):
        raise ProposalAdapterRejected(
            "prepared scalar fusion-atlas invocation changed shape")
    if not isinstance(witness_bytes, dict) or any(
            not isinstance(name, str) or not isinstance(raw, bytes)
            for name, raw in witness_bytes.items()):
        raise ProposalAdapterRejected(
            "full-atlas witness closure is not an exact byte map")
    certificates, retained_certificates, witnesses = atlas_evidence(
        prepared["request"], output, prepared["input_document"], witness_bytes)
    output_raw = CI.canonical_bytes(output)
    output_reference = REFERENCE.build(
        "category-atlas-producer-output-sha256-" + _sha256(output_raw),
        CATEGORY_ATLAS_OUTPUT_SCHEMA, output_raw)
    return COMPLETION.materialize_batch(
        prepared["request"], output["complete_presentations"],
        output["execution_outcome"], output["raw_engine_candidates_seen"],
        output["detail"], lane=prepared["lane"], route=prepared["route"],
        source_mode=prepared["source_mode"],
        presentation_profile=prepared["presentation_profile"],
        input_artifacts=prepared["input_artifacts"],
        retained_input_bytes=prepared["retained_input_bytes"],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)],
        certificate_candidates=certificates,
        retained_certificate_bytes=retained_certificates,
        retained_auxiliary_bytes=[
            (row["artifact"], witness_bytes[row["logical_name"]])
            for row in witnesses])


def collect_native_nocat_return(requests, n_raw, run_directory):
    """Account a completed native NOCAT return using the existing Python contract.

    This does not execute or verify a solver, resume an attempt, or read a DB.
    Every emitted sibling is retained, even after the first fusion witness.
    A native EMPTY is only an untrusted certificate candidate in this bundle.
    """
    queries = ("find_one_presentation", "propose_empty_domain_certificate")
    if len(requests) != 2:
        raise ProposalAdapterRejected("NOCAT requires two distinct scientific requests")
    subject = _exact_spec(n_raw, "NOCAT input")
    if subject["indexing"] != "scalar@v1" or subject["F"] or subject["R"]:
        raise ProposalAdapterRejected("NOCAT requires an N-only scalar input")
    for request, query in zip(requests, queries):
        COMPLETION.validate_request(request)
        body = request["body"]
        if (body["query_kind"] != query or
                body["source_mode"] != "external_validation_no_ingest" or
                body["presentation_profile"] != "complete-exact-scalar-presentation@v1" or
                body["input_artifacts"] != [body["exact_coordinate_domain"]]):
            raise ProposalAdapterRejected("NOCAT request quantifier or input scope changed")
        _artifact_bytes_match(body["exact_coordinate_domain"], n_raw, "NOCAT input")
    root = Path(run_directory)
    result = db_schema.validate_ring_result(CI.loads_source_json(
        (root / "ring_result.json").read_bytes(), "native NOCAT return", allow_float=True))
    if (result["env"].get("nocat_audit_requested") is not True or
            result["object"] != {"rank": len(subject["labels"]),
                                 "labels": subject["labels"], "unit": subject["unit"],
                                 "N": sorted(subject["N"])}):
        raise ProposalAdapterRejected("NOCAT normal return changed its scientific subject")
    manifest = CI.loads_exact_json((root / "nocat_materializations.json").read_text())
    if not isinstance(manifest, dict) or not set(manifest) <= set(queries) or queries[0] not in manifest:
        raise ProposalAdapterRejected("NOCAT normal return changed its executed queries")
    outputs, emitted_paths = {}, set()
    for request, query, stem, prefix in zip(
            requests, queries, ("find_one", "empty_domain"),
            ("nocat-find-proposal-sha256-", "nocat-empty-query-proposal-sha256-")):
        if query not in manifest:
            continue
        materializations = manifest[query]
        if not isinstance(materializations, list):
            raise ProposalAdapterRejected("NOCAT materializations are not a complete list")
        proposals, artifacts, origins = {}, {}, set()
        for row in materializations:
            if (not isinstance(row, dict) or set(row) != {"origin_id", "path"} or
                    not isinstance(row["origin_id"], str) or not row["origin_id"] or
                    row["origin_id"] in origins or not isinstance(row["path"], str) or
                    Path(row["path"]).name != row["path"] or row["path"] in emitted_paths):
                raise ProposalAdapterRejected("NOCAT materialization origin/path is invalid")
            path = root / row["path"]
            if not path.is_file() or path.is_symlink():
                raise ProposalAdapterRejected("NOCAT materialized presentation is unavailable")
            raw = path.read_bytes()
            presentation = _exact_spec(raw, "NOCAT complete presentation")
            if (presentation["labels"] != subject["labels"] or
                    presentation["unit"] != subject["unit"] or
                    sorted(presentation["N"]) != sorted(subject["N"]) or
                    presentation["R"] or presentation["indexing"] != "scalar@v1"):
                raise ProposalAdapterRejected("NOCAT materialized presentation changed its N parent")
            reference = REFERENCE.build(
                prefix + _sha256(raw), request["body"]["presentation_profile"], raw)
            artifact_id = reference["artifact_id"]
            artifacts[stem + "_proposals/" + artifact_id + ".json"] = raw
            proposal = proposals.setdefault(artifact_id, {
                "proposal_artifact": reference, "origin_ids": [],
                "coordinate_closure": "solver_asserted_complete_unverified",
                "verification_state": "NOT_YET_VERIFIED",
                "source_mode": "external_validation_no_ingest"})
            proposal["origin_ids"].append(row["origin_id"])
            origins.add(row["origin_id"])
            emitted_paths.add(row["path"])
        certificates = []
        empty = query == queries[1] and result["pipeline_status"] == "EMPTY"
        if empty:
            candidate = {
                "schema": "nocat-empty-locus-certificate-candidate@v1",
                "authority": "untrusted_empty_locus_candidate_no_verdict_no_admission_no_writer",
                "request_id": request["request_id"], "proof": result["pentagon"]["proof"]}
            # The historical proof envelope also contains floating operational
            # timings. Preserve that metadata; do not weaken exact JSON for
            # mathematical coordinates or reinterpret timings as exact values.
            raw = json.dumps(candidate, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
            reference = REFERENCE.build("nocat-empty-candidate-sha256-" + _sha256(raw),
                                        candidate["schema"], raw)
            certificates = [{"certificate_kind": "empty_locus", "artifact": reference,
                             "scientific_authority": False}]
            artifacts[stem + "_certificate_candidates/" + reference["artifact_id"] + ".json"] = raw
        for proposal in proposals.values():
            proposal["origin_ids"].sort()
        bundle = COMPLETION.build_bundle(
            request, "COMPLETED", [proposals[key] for key in sorted(proposals)],
            len(materializations), len(materializations), empty,
            certificate_candidates=certificates)
        outputs[stem] = (bundle, artifacts)
    physical = {path.name for path in root.iterdir()
                if path.suffix == ".json" and any(path.name.startswith(prefix + subject["ring"] + "_")
                                                  for prefix in ("solved_", "atlas_"))}
    if emitted_paths != physical:
        raise ProposalAdapterRejected("NOCAT normal return omitted materialized siblings")
    if result["pipeline_status"] == "EMPTY" and (queries[1] not in manifest or emitted_paths):
        raise ProposalAdapterRejected("NOCAT empty candidate contradicts its query/materialization record")
    if result["pipeline_status"] == "COUNTEREXAMPLE":
        last_query = queries[1] if queries[1] in manifest else queries[0]
        if (len(manifest[last_query]) != result["pentagon"]["n_solutions"] or
                result["pentagon"]["counterexample_spec"] not in
                {row["path"] for row in manifest[last_query]}):
            raise ProposalAdapterRejected("NOCAT counterexample lost its complete originating batch")
    return outputs


def propose_scalar_fusion_children(
        n_reference, n_raw, *, environment=None, source_mode="source_blind_discovery"):
    """Select all normally returned scalar F tables without verifying them."""
    prepared = _prepare_scalar_fusion(
        n_reference, n_raw, environment=environment, source_mode=source_mode)
    output = _run_category_driver(
        prepared["mode"], prepared["driver_input_raw"],
        prepared["environment"])
    return _complete_scalar_category_children(prepared, output)


def propose_scalar_fusion_atlas(
        n_reference, n_raw, *, environment=None,
        source_mode="source_blind_discovery"):
    """Materialize the declared full-ideal F domain without C8 authority."""
    prepared = _prepare_scalar_fusion(
        n_reference, n_raw, full_domain=True, environment=environment,
        source_mode=source_mode)
    output, witness_bytes = _run_category_driver(
        "fusion_atlas", prepared["driver_input_raw"], prepared["environment"])
    return _complete_scalar_fusion_atlas(prepared, output, witness_bytes)


def propose_scalar_braiding_children(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Select all normally returned scalar R tables over one proved F parent."""
    prepared = _prepare_scalar_braiding(
        parent_execution, environment=environment, source_mode=source_mode)
    output = _run_category_driver(
        prepared["mode"], prepared["driver_input_raw"],
        prepared["environment"])
    return _complete_scalar_category_children(prepared, output)


def propose_scalar_braiding_family(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Enumerate one declared per-F R domain without claiming C8 coverage."""
    prepared = _prepare_scalar_braiding(
        parent_execution, full_domain=True, environment=environment,
        source_mode=source_mode)
    output = _run_category_driver(
        prepared["mode"], prepared["driver_input_raw"],
        prepared["environment"])
    return _complete_scalar_category_children(prepared, output)


def _symmetry_parameter_documents(level):
    if isinstance(level, bool) or not isinstance(level, int) or level <= 0:
        raise ProposalAdapterRejected("A1 symmetry level must be a positive integer")
    ruleset = {
        "schema": "symmetry-construction-ruleset@v1-candidate",
        "ruleset": A1.RULESET,
        "data_profile": A1.DATA_PROFILE,
        "formula_contract": _copy_exact(A1.FORMULA_CONTRACT),
        "scientific_verdict": "NONE",
        "verifier_authority": False,
        "coverage_authority": False,
        "writer_authority": False,
    }
    ruleset_raw = CI.canonical_bytes(ruleset)
    ruleset_reference = REFERENCE.build(
        "symmetry-ruleset-sha256-" + _sha256(ruleset_raw),
        ruleset["schema"], ruleset_raw)
    parameter = {
        "schema": "symmetry-constructor-parameter@v1-candidate",
        "ruleset": ruleset_reference,
        "coordinates": {"level": level},
        "coordinate_semantics": "a1-positive-integral-level",
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "family_exhaustion_authority": False,
        "category_identity_authority": False,
        "writer_authority": False,
    }
    parameter_raw = CI.canonical_bytes(parameter)
    parameter_reference = REFERENCE.build(
        "symmetry-parameter-sha256-" + _sha256(parameter_raw),
        parameter["schema"], parameter_raw)
    return (
        parameter, parameter_raw, parameter_reference,
        ruleset, ruleset_raw, ruleset_reference)


def _prepare_a1_symmetry_category(
        level, *, environment=None, source_mode="source_blind_discovery"):
    """Freeze one exact A1 request and its source-blind environment."""
    (
        parameter, parameter_raw, parameter_reference,
        ruleset, ruleset_raw, ruleset_reference,
    ) = _symmetry_parameter_documents(level)
    request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile="a1-wzw-q6j-fr-constructor@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    return {
        "level": level,
        "request": request,
        "environment": VERIFY_ENVIRONMENT.scrub_source_blind(environment),
        "lane": "symmetry_coordinates",
        "route": "a1-wzw-q6j-fr-constructor@v1",
        "source_mode": source_mode,
        "presentation_profile": BRAIDED_PRESENTATION_PROFILE,
        "input_artifacts": [parameter_reference, ruleset_reference],
        "retained_input_bytes": [
            (parameter_reference, parameter_raw),
            (ruleset_reference, ruleset_raw),
        ],
        "parameter": parameter,
        "ruleset": ruleset,
    }


def _complete_a1_symmetry_category(prepared, primary):
    """Turn one exact constructor return into the ordinary proposal batch."""
    level = prepared["level"]
    if (
            prepared["lane"] != "symmetry_coordinates" or
            prepared["route"] != "a1-wzw-q6j-fr-constructor@v1"):
        raise ProposalAdapterRejected("A1 prepared request changed route")
    A1.validate_primary_output(primary, expected_level=level)
    primary_raw = CI.canonical_bytes(primary)
    primary_reference = REFERENCE.build(
        "a1-primary-output-sha256-" + _sha256(primary_raw),
        A1.PRIMARY_SCHEMA, primary_raw)
    spec = primary["spec"]
    rows = [{
        "origin_id": "a1-wzw-q6j-fr/level-%04d" % level,
        "spec": spec,
    }]
    return COMPLETION.materialize_batch(
        prepared["request"], rows, "COMPLETED", 1,
        "the A1 formula constructor materialized one complete unverified N/F/R presentation",
        lane=prepared["lane"], route=prepared["route"],
        source_mode=prepared["source_mode"],
        presentation_profile=prepared["presentation_profile"],
        input_artifacts=prepared["input_artifacts"],
        retained_input_bytes=prepared["retained_input_bytes"],
        producer_artifacts=[primary_reference],
        retained_producer_bytes=[(primary_reference, primary_raw)])


def propose_a1_symmetry_category(
        level, *, environment=None, source_mode="source_blind_discovery",
        launch_observer=None):
    """Construct one complete A1 N/F/R proposal with no validity authority."""
    prepared = _prepare_a1_symmetry_category(
        level, environment=environment, source_mode=source_mode)
    try:
        primary = A1.generate_primary(
            level, environment=prepared["environment"],
            launch_observer=launch_observer)
    except (
            OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ProposalAdapterUnavailable(
            "A1 symmetry constructor did not materialize an exact proposal") from exc
    return _complete_a1_symmetry_category(prepared, primary)


def verify_one_proposal(
        batch, proposal_id, *, parent_execution=None, environment=None):
    """Dispatch exactly one archived proposal to its route-scoped verifier.

    The immutable proposal bundle remains ``NOT_YET_VERIFIED``; the returned
    process-local execution capability carries the separate scoped receipt.
    No set, quotient, category-identity, admission, or writer operation is
    scheduled here.
    """
    if not isinstance(batch, COMPLETION.MaterializedProposalBatch):
        raise ProposalAdapterRejected(
            "proposal verification requires a resolved proposal batch")
    request = batch.request
    COMPLETION.validate_bundle(batch.bundle, request)
    reference, raw = batch.proposal(proposal_id)
    body = request["body"]
    route = body["solver_route_profile"]
    if route in {"scalar-pentagon-normal-return-batch@v1",
                 "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"}:
        expected_query = (
            "find_one_presentation" if route == "scalar-pentagon-normal-return-batch@v1"
            else "enumerate_declared_finite_solution_domain")
        if (parent_execution is not None or body["query_kind"] != expected_query or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] != FUSION_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected("scalar F proposal has the wrong verifier dispatch binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    if route in {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"}:
        expected_query = (
            "enumerate_declared_finite_solution_domain"
            if route ==
                "scalar-hexagon-enumeration-normal-return-batch@v1"
            else "complete_partial_presentation")
        if (
                parent_execution is None or
                body["query_kind"] != expected_query or
                body["target_profile"] !=
                    "braided-fusion-category-validity@v1" or
                body["presentation_profile"] != BRAIDED_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "scalar R proposal has the wrong verifier dispatch binding")
        return CHILD.execute_braided_child_presentation(
            parent_execution, reference, raw, environment=environment)
    if route == "a1-wzw-q6j-fr-constructor@v1":
        if (
                parent_execution is not None or
                body["target_profile"] !=
                    "braided-fusion-category-validity@v1" or
                body["presentation_profile"] != BRAIDED_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "A1 proposal has the wrong verifier dispatch binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "braided_fusion_category",
            environment=environment)
    raise ProposalAdapterRejected(
        "proposal batch has no registered one-object verifier dispatch")


# Proposal-only classification of already covered scalar families. The separate
# quotient executors still verify every claimed relation; persistence uses the
# ordinary closed-artifact archive, not a second proposal-handle protocol.
_QUOTIENT_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_quotient_candidate_driver.jl")
_QUOTIENT_OUTPUT_FIELDS = {
    "schema", "authority", "execution_outcome", "quotient_claim",
    "scientific_verdict", "exact_equivalence_authority",
    "global_quotient_authority", "category_identity_authority",
    "writer_authority", "product_authority",
}
_QUOTIENT_OUTPUT_PROFILES = {
    "fusion": (
        "scientific-scalar-fusion-quotient-proposal-output@v1-candidate",
        "untrusted_exact_partition_proposal_no_verdict_no_identity_no_writer"),
    "braiding": (
        "scientific-scalar-braiding-quotient-proposal-output@v1-candidate",
        "untrusted_exact_joint_partition_proposal_no_verdict_no_identity_no_writer"),
}


def _run_quotient(kind, arguments, environment):
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    if kind not in _QUOTIENT_OUTPUT_PROFILES:
        raise ProposalAdapterRejected("unknown scalar quotient profile")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-postarchive-quotient-proposer-") as temporary:
        output_path = os.path.join(temporary, "output.json")
        try:
            completed = subprocess.run(
                BACKEND.configured_julia_command(
                    scientific_environment, _QUOTIENT_DRIVER, kind, *arguments, output_path,
                    repo=_REPO),
                cwd=_REPO, env=scientific_environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=None,
                check=False)
        except (
                BACKEND.ExactBackendProcessConfigurationError,
                OSError) as exc:
            raise ProposalAdapterRejected(
                "quotient proposer process could not start") from exc
        if completed.returncode != 0 or not os.path.isfile(output_path):
            raise ProposalAdapterRejected(
                "quotient proposer process did not emit one closed result")
        with open(output_path, "rb") as handle:
            raw = handle.read()
    try:
        output = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "quotient proposer output is not exact JSON") from exc
    schema, authority = _QUOTIENT_OUTPUT_PROFILES[kind]
    if (
            not isinstance(output, dict) or set(output) != _QUOTIENT_OUTPUT_FIELDS or
            output["schema"] != schema or output["authority"] != authority or
            output["execution_outcome"] != "COMPLETED" or
            output["quotient_claim"] is None or
            output["scientific_verdict"] != "NONE" or
            any(output[field] is not False for field in (
                "exact_equivalence_authority", "global_quotient_authority",
                "category_identity_authority", "writer_authority",
                "product_authority"))):
        raise ProposalAdapterRejected(
            "quotient proposer did not return an authority-free exact partition")
    return output["quotient_claim"]


def propose_scalar_fusion_quotient_candidate(
        resolved_input, coverage_execution, *, environment=None):
    """Propose, but do not prove, the quotient of one frozen covered F family."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
        raise ProposalAdapterRejected(
            "fusion quotient proposer requires a resolved domain input")
    # This validates the exact positive C8 parent and all receipt evidence
    # before any proposer process is launched.
    QUOTIENT.validate_fusion_coverage_dependency(
        resolved_input, coverage_execution)
    input_body = resolved_input.document["body"]
    request = COMPLETION.loads_exact_document(resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"]))
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise ProposalAdapterRejected(
            "fusion quotient was not predeclared by the enumeration request")
    coverage = F_COVERAGE.loads_candidate(
        resolved_input.artifact_bytes(
            input_body["coverage_certificate_candidate"]["artifact_id"]))
    rows = coverage["body"]["proposal_bindings"]
    domain_reference = request["body"]["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(domain_reference["artifact_id"])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-fusion-quotient-family-") as temporary:
        domain_path = os.path.join(temporary, "domain.json")
        proposal_root = os.path.join(temporary, "proposals")
        os.makedirs(proposal_root)
        with open(domain_path, "xb") as handle:
            handle.write(domain_raw)
        for index, row in enumerate(rows, 1):
            reference = row["proposal_artifact"]
            raw = resolved_input.artifact_bytes(reference["artifact_id"])
            _artifact_bytes_match(reference, raw, "frozen F proposal")
            with open(os.path.join(
                    proposal_root, "proposal-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        claim = _run_quotient(
            "fusion", [domain_path, proposal_root, str(len(rows))],
            environment)
    try:
        return QUOTIENT.build_scalar_fusion_quotient_candidate(
            resolved_input, coverage_execution, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "fusion quotient proposal did not satisfy its exact contract") from exc


def propose_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, *, environment=None):
    """Propose, but do not prove, the joint quotient of all covered F/R pairs."""
    if not isinstance(
            resolved_braided_family, DOMAIN.ResolvedFrozenParentFamily):
        raise ProposalAdapterRejected(
            "joint quotient proposer requires a resolved braided family")
    portable, pairs, resolved_groups = QUOTIENT.validate_braiding_coverage_groups(
        coverage_groups)
    del portable
    if set(resolved_braided_family.member_ids) != {
            row["proposal_artifact"]["artifact_id"] for row in pairs}:
        raise ProposalAdapterRejected(
            "joint quotient family differs from the covered F/R pair union")
    for resolved_input, _execution in resolved_groups:
        input_body = resolved_input.document["body"]
        request = COMPLETION.loads_exact_document(resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"]))
        if request["body"]["equivalence_profile"] != (
                QUOTIENT.EQUIVALENCE_PROFILE):
            raise ProposalAdapterRejected(
                "joint quotient was not predeclared by one R-family request")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braiding-quotient-family-") as temporary:
        pair_root = os.path.join(temporary, "pairs")
        os.makedirs(pair_root)
        for index, row in enumerate(pairs, 1):
            resolved_input, _execution = resolved_groups[
                row["group_index"] - 1]
            reference = row["proposal_artifact"]
            raw = resolved_input.artifact_bytes(reference["artifact_id"])
            _artifact_bytes_match(reference, raw, "frozen F/R pair")
            with open(os.path.join(
                    pair_root, "pair-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        claim = _run_quotient("braiding", [pair_root, str(len(pairs))], environment)
    try:
        return QUOTIENT.build_scalar_braiding_quotient_candidate(
            resolved_braided_family, coverage_groups, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "joint quotient proposal did not satisfy its exact contract") from exc
