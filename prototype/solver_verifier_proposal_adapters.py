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
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import db_schema
import discovery_campaign as CAMPAIGN
from autotqft.backends import julia_process as BACKEND
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_coverage as F_COVERAGE
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT
import solver_verifier_solution_domain as DOMAIN
import symmetry_a1_s1 as A1
import theory_candidate as CANDIDATE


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
        expected = CONTRACT.artifact_reference(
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


def _scrubbed_environment(environment=None):
    clean = dict(os.environ if environment is None else environment)
    registry_raw = open(os.path.join(
        _HERE, "theory_boundary_registry.json"), "rb").read()
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    controls = {
        control for entry in registry["entries"] for control in entry["controls"]}
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | controls | {
            "KB_DIR"}:
        clean.pop(key, None)
    return clean


def _category_driver_command(environment, *arguments):
    """Use the shared Python-owned Julia process boundary."""
    try:
        return BACKEND.configured_julia_command(
            environment, *arguments, repo=_REPO)
    except BACKEND.ExactBackendProcessConfigurationError as exc:
        raise ProposalAdapterUnavailable(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required") from exc


def _validate_category_output(output, mode, input_document):
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != CATEGORY_OUTPUT_SCHEMA or
            output.get("authority") != _OUTPUT_AUTHORITY or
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
        if mode == "fusion":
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


def _validate_atlas_output(output, input_document, witness_bytes):
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "coverage_candidate_payload", "scientific_verdict",
        "solution_family_exhaustion_authority", "empty_locus_authority",
        "exact_equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output.get("schema") != CATEGORY_ATLAS_OUTPUT_SCHEMA or
            output.get("authority") != _ATLAS_OUTPUT_AUTHORITY or
            output.get("mode") != "fusion_atlas" or
            output.get("execution_outcome") not in _OUTCOMES or
            not isinstance(output.get("detail"), str) or not output["detail"] or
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
            "full-atlas producer output contract changed")
    rows = output["complete_presentations"]
    if len(rows) != output["raw_engine_candidates_seen"]:
        raise ProposalAdapterRejected(
            "full-atlas returned-row accounting changed")
    # Reuse the exact N/F row checks, but under the atlas schema/authority.
    scalar_projection = {
        key: _copy_exact(output[key]) for key in (
            "mode", "execution_outcome", "detail",
            "raw_engine_candidates_seen", "complete_presentations",
            "scientific_verdict", "solution_family_exhaustion_authority",
            "empty_locus_authority", "exact_equivalence_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")}
    scalar_projection["schema"] = CATEGORY_OUTPUT_SCHEMA
    scalar_projection["authority"] = _OUTPUT_AUTHORITY
    scalar_projection["mode"] = "fusion"
    _validate_category_output(scalar_projection, "fusion", input_document)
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
        expected_rows = F_COVERAGE._witness_reference_rows(coverage)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "full-atlas coverage payload has invalid witness references") from exc
    expected_names = {row[0] for row in expected_rows}
    if set(witness_bytes) != expected_names:
        raise ProposalAdapterRejected(
            "full-atlas witness bytes differ from its complete manifest")
    for logical_name, _kind, digest in expected_rows:
        raw = witness_bytes[logical_name]
        F_COVERAGE._validate_exact_json_bytes(raw, "full-atlas witness")
        if _sha256(raw) != digest:
            raise ProposalAdapterRejected(
                "full-atlas witness bytes differ from their exact digest")
    return output


def _run_category_driver(
        mode, input_raw, environment, *, launch_observer=None):
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-proposals-") as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        with open(input_path, "xb") as handle:
            handle.write(input_raw)
        process = None
        try:
            process = subprocess.Popen(
                _category_driver_command(
                    environment, _CATEGORY_DRIVER, mode, input_path),
                cwd=_REPO,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=(
                    None if environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL))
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
    return output


def _run_category_atlas_driver(
        input_raw, environment, *, launch_observer=None):
    """Run one full-atlas producer and retain every witness before cleanup."""
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-atlas-") as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        witness_directory = os.path.join(temporary, "f_completeness")
        with open(input_path, "xb") as handle:
            handle.write(input_raw)
        process = None
        try:
            process = subprocess.Popen(
                _category_driver_command(
                    environment, _CATEGORY_DRIVER,
                    "fusion_atlas", input_path, witness_directory),
                cwd=_REPO, env=environment, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=(
                    None if environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL))
            if launch_observer is not None:
                if not callable(launch_observer):
                    raise ProposalAdapterRejected(
                        "full-atlas producer launch observer is not callable")
                launch_observer()
            stdout, _stderr = process.communicate()
        except OSError as exc:
            raise ProposalAdapterUnavailable(
                "full-atlas proposal process could not start") from exc
        except BaseException:
            if process is not None and process.poll() is None:
                process.terminate()
                process.communicate()
            raise
        if process.returncode != 0:
            raise ProposalAdapterUnavailable(
                "full-atlas proposal process did not return normally")
        try:
            output = CI.loads_exact_json(stdout.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ProposalAdapterRejected(
                "full-atlas proposal output is not exact JSON") from exc
        witness_bytes = {}
        if os.path.isdir(witness_directory):
            for root, directories, files in os.walk(witness_directory):
                directories.sort()
                for name in sorted(files):
                    path = os.path.join(root, name)
                    relative = os.path.relpath(path, temporary).replace(
                        os.sep, "/")
                    if relative in witness_bytes:
                        raise ProposalAdapterRejected(
                            "full-atlas producer repeated a witness path")
                    with open(path, "rb") as handle:
                        witness_bytes[relative] = handle.read()
    return output, witness_bytes


def _prepare_scalar_fusion_children(
        n_reference, n_raw, *, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze one exact scalar-F producer request before process launch."""
    input_document = _exact_spec(n_raw, "category N-only input")
    _artifact_bytes_match(n_reference, n_raw, "category N-only input")
    if (
            input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected(
            "fusion proposal adapter requires exact scalar N-only spec@v3")
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=FUSION_PRESENTATION_PROFILE,
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile="scalar-pentagon-normal-return-batch@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    scientific_environment = _scrubbed_environment(environment)
    return {
        "mode": "fusion",
        "request": request,
        "input_document": input_document,
        "driver_input_raw": n_raw,
        "environment": scientific_environment,
        "lane": "category_coordinates",
        "route": "scalar-pentagon-normal-return-batch@v1",
        "source_mode": source_mode,
        "presentation_profile": FUSION_PRESENTATION_PROFILE,
        "input_artifacts": [n_reference],
        "retained_input_bytes": [(n_reference, n_raw)],
    }


def _prepare_scalar_fusion_atlas(
        n_reference, n_raw, *, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze one exact full-ideal finite-domain producer request."""
    input_document = _exact_spec(n_raw, "category N-only atlas input")
    _artifact_bytes_match(n_reference, n_raw, "category N-only atlas input")
    if (
            input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected(
            "fusion-atlas adapter requires exact scalar N-only spec@v3")
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=FUSION_PRESENTATION_PROFILE,
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile="scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode=source_mode)
    return {
        "mode": "fusion_atlas",
        "request": request,
        "input_document": input_document,
        "driver_input_raw": n_raw,
        "environment": _scrubbed_environment(environment),
        "lane": "category_coordinates",
        "route": "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
        "source_mode": source_mode,
        "presentation_profile": FUSION_PRESENTATION_PROFILE,
        "input_artifacts": [n_reference],
        "retained_input_bytes": [(n_reference, n_raw)],
    }


def _prepare_scalar_braiding_children(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze one exact scalar-R producer request before process launch."""
    try:
        (
            parent_receipt, parent_receipt_reference, parent_receipt_raw,
            parent_reference, parent_raw,
        ) = CHILD._validate_parent_execution(parent_execution)
    except (TypeError, ValueError, KeyError) as exc:
        raise ProposalAdapterRejected(
            "R proposal adapter requires a positive exact F parent") from exc
    input_document = _exact_spec(parent_raw, "category F parent")
    if (
            input_document["indexing"] != "scalar@v1" or
            input_document["R"]):
        raise ProposalAdapterRejected(
            "R proposal adapter requires scalar N/F with no supplied R")
    request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile="scalar-hexagon-normal-return-batch@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    scientific_environment = _scrubbed_environment(environment)
    return {
        "mode": "braiding",
        "request": request,
        "input_document": input_document,
        "driver_input_raw": parent_raw,
        "environment": scientific_environment,
        "lane": "category_coordinates",
        "route": "scalar-hexagon-normal-return-batch@v1",
        "source_mode": source_mode,
        "presentation_profile": BRAIDED_PRESENTATION_PROFILE,
        "input_artifacts": [parent_reference, parent_receipt_reference],
        "retained_input_bytes": [
            (parent_reference, parent_raw),
            (parent_receipt_reference, parent_receipt_raw),
        ],
    }


def _prepare_scalar_braiding_family(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Freeze a predeclared finite R-family enumeration request.

    The underlying coordinate producer is identical to the partial-completion
    route, but the scientific quantifier is not: this request declares before
    launch that every normally returned R presentation belongs to one finite
    per-F domain.  A later, independent C8 count replay is still mandatory;
    the producer return alone has no exhaustion authority.
    """
    prepared = _prepare_scalar_braiding_children(
        parent_execution, environment=environment, source_mode=source_mode)
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=prepared["input_artifacts"],
        exact_coordinate_domain=prepared["input_artifacts"][0],
        solver_route_profile=(
            "scalar-hexagon-enumeration-normal-return-batch@v1"),
        equivalence_profile="joint-fr-equivalence@v1",
        source_mode=source_mode)
    prepared = dict(prepared)
    prepared["request"] = request
    prepared["route"] = (
        "scalar-hexagon-enumeration-normal-return-batch@v1")
    return prepared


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
    _validate_category_output(
        output, prepared["mode"], prepared["input_document"])
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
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
    _validate_atlas_output(output, prepared["input_document"], witness_bytes)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "category-atlas-producer-output-sha256-" + _sha256(output_raw),
        CATEGORY_ATLAS_OUTPUT_SCHEMA, output_raw)
    certificate_candidates = []
    retained_certificates = []
    retained_witnesses = []
    if output["execution_outcome"] == "COMPLETED":
        # First derive the exact proposal references in solver order.  The
        # final bundle construction repeats this deterministic projection and
        # rejects any byte disagreement.
        proposal_references = []
        for row in output["complete_presentations"]:
            spec_raw = CI.canonical_bytes(row["spec"])
            typed_digest = _sha256(CI.canonical_bytes([
                "autotqft-solver-proposal-artifact@v1",
                prepared["presentation_profile"], len(spec_raw),
                _sha256(spec_raw),
            ]))
            proposal_references.append(CONTRACT.artifact_reference(
                "solver-proposal-sha256-" + typed_digest,
                prepared["presentation_profile"], spec_raw))
        if proposal_references:
            coverage_candidate = (
                F_COVERAGE.build_scalar_fusion_coverage_candidate(
                    prepared["request"], proposal_references,
                    output["coverage_candidate_payload"], witness_bytes))
            coverage_raw = CI.canonical_bytes(coverage_candidate)
            coverage_reference = F_COVERAGE.candidate_reference(
                coverage_candidate)
            certificate_candidates = [{
                "certificate_kind": "solution_family_coverage",
                "artifact": coverage_reference,
                "scientific_authority": False,
            }]
            retained_certificates = [(coverage_reference, coverage_raw)]
            candidate_witness_rows = coverage_candidate["body"][
                "witness_artifacts"]
        else:
            # An empty returned family is not an empty-locus verdict.  Retain
            # every atlas witness, but do not mislabel it as a positive-family
            # C8 candidate; the dedicated empty-domain certifier remains a
            # later, separate proposition.
            candidate_witness_rows = []
            for logical_name, kind, digest in (
                    F_COVERAGE._witness_reference_rows(
                        output["coverage_candidate_payload"])):
                raw = witness_bytes[logical_name]
                candidate_witness_rows.append({
                    "logical_name": logical_name,
                    "witness_kind": kind,
                    "artifact": CONTRACT.artifact_reference(
                        F_COVERAGE._witness_artifact_id(
                            logical_name, digest),
                        "exact-polynomial-witness@v1", raw),
                })
        for row in candidate_witness_rows:
            retained_witnesses.append((
                row["artifact"], witness_bytes[row["logical_name"]]))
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
        certificate_candidates=certificate_candidates,
        retained_certificate_bytes=retained_certificates,
        retained_auxiliary_bytes=retained_witnesses)


def propose_scalar_fusion_children(
        n_reference, n_raw, *, environment=None, source_mode="source_blind_discovery"):
    """Select all normally returned scalar F tables without verifying them."""
    prepared = _prepare_scalar_fusion_children(
        n_reference, n_raw, environment=environment, source_mode=source_mode)
    output = _run_category_driver(
        prepared["mode"], prepared["driver_input_raw"],
        prepared["environment"])
    return _complete_scalar_category_children(prepared, output)


def propose_scalar_fusion_atlas(
        n_reference, n_raw, *, environment=None,
        source_mode="source_blind_discovery"):
    """Materialize the declared full-ideal F domain without C8 authority."""
    prepared = _prepare_scalar_fusion_atlas(
        n_reference, n_raw, environment=environment, source_mode=source_mode)
    output, witness_bytes = _run_category_atlas_driver(
        prepared["driver_input_raw"], prepared["environment"])
    return _complete_scalar_fusion_atlas(prepared, output, witness_bytes)


def propose_scalar_braiding_children(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Select all normally returned scalar R tables over one proved F parent."""
    prepared = _prepare_scalar_braiding_children(
        parent_execution, environment=environment, source_mode=source_mode)
    output = _run_category_driver(
        prepared["mode"], prepared["driver_input_raw"],
        prepared["environment"])
    return _complete_scalar_category_children(prepared, output)


def propose_scalar_braiding_family(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Enumerate one declared per-F R domain without claiming C8 coverage."""
    prepared = _prepare_scalar_braiding_family(
        parent_execution, environment=environment, source_mode=source_mode)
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
    ruleset_reference = CONTRACT.artifact_reference(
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
    parameter_reference = CONTRACT.artifact_reference(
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
        "environment": _scrubbed_environment(environment),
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
    primary_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + _sha256(primary_raw),
        A1.PRIMARY_SCHEMA, primary_raw)
    spec = primary["spec"]
    try:
        db_schema.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ProposalAdapterRejected(
            "A1 symmetry constructor emitted an invalid exact proposal") from exc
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
    if route == "scalar-pentagon-normal-return-batch@v1":
        if (
                parent_execution is not None or
                body["query_kind"] != "find_one_presentation" or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] != FUSION_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "scalar F proposal has the wrong verifier dispatch binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    if route == "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1":
        if (
                parent_execution is not None or
                body["query_kind"] !=
                    "enumerate_declared_finite_solution_domain" or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] != FUSION_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "scalar F-atlas proposal has the wrong verifier dispatch binding")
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
    scientific_environment = _scrubbed_environment(environment)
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
                stderr=(
                    None if scientific_environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL),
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
    F_QUOTIENT._validate_coverage_dependency(
        resolved_input, coverage_execution)
    input_body = resolved_input.document["body"]
    request = CONTRACT.loads_exact_document(resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"]))
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise ProposalAdapterRejected(
            "fusion quotient was not predeclared by the enumeration request")
    coverage = F_QUOTIENT.COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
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
        return F_QUOTIENT.build_scalar_fusion_quotient_candidate(
            resolved_input, coverage_execution, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "fusion quotient proposal did not satisfy its exact contract") from exc


def propose_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, *, environment=None):
    """Propose, but do not prove, the joint quotient of all covered F/R pairs."""
    if not isinstance(
            resolved_braided_family, FAMILY.ResolvedFrozenParentFamily):
        raise ProposalAdapterRejected(
            "joint quotient proposer requires a resolved braided family")
    portable, pairs, resolved_groups = R_QUOTIENT._validated_groups(
        coverage_groups)
    del portable
    if set(resolved_braided_family.member_ids) != {
            row["proposal_artifact"]["artifact_id"] for row in pairs}:
        raise ProposalAdapterRejected(
            "joint quotient family differs from the covered F/R pair union")
    for resolved_input, _execution in resolved_groups:
        input_body = resolved_input.document["body"]
        request = CONTRACT.loads_exact_document(resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"]))
        if request["body"]["equivalence_profile"] != (
                R_QUOTIENT.EQUIVALENCE_PROFILE):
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
        return R_QUOTIENT.build_scalar_braiding_quotient_candidate(
            resolved_braided_family, coverage_groups, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "joint quotient proposal did not satisfy its exact contract") from exc
