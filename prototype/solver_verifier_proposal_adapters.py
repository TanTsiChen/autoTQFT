"""Category-coordinate and symmetry-coordinate proposal-only adapters.

The category lane selects unknown scalar F or R coordinates.  The symmetry
lane constructs complete N/F/R coordinates from one exact family parameter.
Both return the same ADR 0039 request/bundle boundary and content-addressed
origin artifacts.  Neither adapter checks category validity, proves coverage
or emptiness, computes equivalence, or writes scientific state.
"""

import hashlib
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import db_schema
import discovery_campaign as CAMPAIGN
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as OBJECT
import symmetry_a1_s1 as A1
import symmetry_braided_tambara_yamagami_v4 as BRAIDED_TY_V4
import symmetry_pointed_bicharacter as POINTED_BICHARACTER
import symmetry_pointed_quadratic_form_v4 as POINTED_QUADRATIC_V4
import theory_candidate as CANDIDATE


CATEGORY_OUTPUT_SCHEMA = (
    "scientific-scalar-category-proposal-output@v1-candidate")
ORIGIN_SCHEMA = "scientific-proposal-origin@v1-candidate"
FUSION_PRESENTATION_PROFILE = "complete-exact-nf-presentation@v1"
BRAIDED_PRESENTATION_PROFILE = "complete-exact-nfr-presentation@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_CATEGORY_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_category_proposal_driver.jl")
_OUTPUT_AUTHORITY = (
    "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer")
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


def _julia_runtime(environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise ProposalAdapterUnavailable(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required")
    return julia, project


def _resolved_package_sysimage(environment, julia, project):
    """Return the configured package-only sysimage iff its resolver agrees.

    Proposal construction is untrusted and grants no scientific verdict, but
    it should still avoid executing a copied or stale package image.  The
    repository resolver checks the pinned Manifest plus the machine-local
    Julia/depot/runtime fingerprint.  A missing or mismatched image is an
    ordinary plain-Julia fallback, never a search or verifier verdict.
    """
    configured = environment.get("JULIA_SYSIMAGE", "").strip()
    if (
            not configured or not os.path.isabs(configured) or
            not os.path.isfile(configured)):
        return None
    resolver = os.path.join(project, "latest_sysimage.sh")
    if not os.path.isfile(resolver):
        return None
    try:
        completed = subprocess.run(
            ["sh", resolver, project, os.path.dirname(configured)],
            cwd=_REPO,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False)
    except OSError:
        return None
    if completed.returncode != 0:
        return None
    try:
        selected = completed.stdout.decode("utf-8").strip()
    except UnicodeDecodeError:
        return None
    if (
            not selected or
            os.path.realpath(selected) != os.path.realpath(configured)):
        return None
    return configured


def _proposal_julia_command(environment, julia, project, *arguments):
    command = [julia, "--startup-file=no", "--history-file=no"]
    sysimage = _resolved_package_sysimage(environment, julia, project)
    if sysimage is not None:
        command += ["-J", sysimage]
    command += ["--project=" + project, *arguments]
    return command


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


def _run_category_driver(mode, input_raw, environment):
    julia, project = _julia_runtime(environment)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-category-proposals-") as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        with open(input_path, "xb") as handle:
            handle.write(input_raw)
        try:
            completed = subprocess.run(
                _proposal_julia_command(
                    environment, julia, project,
                    _CATEGORY_DRIVER, mode, input_path),
                cwd=_REPO,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=(
                    None if environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL),
                check=False)
        except OSError as exc:
            raise ProposalAdapterUnavailable(
                "category-coordinate proposal process could not start") from exc
    if completed.returncode != 0:
        raise ProposalAdapterUnavailable(
            "category-coordinate proposal process did not return normally")
    try:
        output = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            "category-coordinate proposal output is not exact JSON") from exc
    return output


def _origin_document(lane, route, source_mode, input_references,
                     producer_artifacts, raw_origin_id, solver_index,
                     proposal_reference):
    body = {
        "authority": "untrusted_proposal_origin_no_verdict_no_identity_no_writer",
        "lane": lane,
        "route": route,
        "source_mode": source_mode,
        "input_artifacts": _copy_exact(input_references),
        "producer_artifacts": _copy_exact(producer_artifacts),
        "raw_origin_id": raw_origin_id,
        "solver_index": solver_index,
        "proposal_artifact": _copy_exact(proposal_reference),
        "scientific_verdict": "NONE",
        "coverage_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    origin_id = "proposal-origin-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-proposal-origin@v1", body]))
    return {
        "schema": ORIGIN_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "origin_id": origin_id,
        "body": body,
    }


def _bundle_reference(bundle):
    raw = CI.canonical_bytes(bundle)
    return CONTRACT.artifact_reference(
        bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA, raw)


class ResolvedProposalBatch:
    """Process-local request, bundle, proposals, and content-bound origins."""

    __slots__ = (
        "_request_raw", "_bundle_raw", "_artifact_bytes", "_detail",
        "_proposal_rows")

    def __init__(self, request_raw, bundle_raw, artifact_bytes, detail):
        self._request_raw = request_raw
        self._bundle_raw = bundle_raw
        self._artifact_bytes = artifact_bytes
        self._detail = detail
        bundle = CI.loads_exact_json(bundle_raw.decode("utf-8"))
        self._proposal_rows = {
            row["proposal_artifact"]["artifact_id"]:
                CI.canonical_bytes(row)
            for row in bundle["body"]["proposals"]
        }

    def __reduce__(self):
        raise TypeError("resolved proposal batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved proposal batches are process-local")

    def __copy__(self):
        raise TypeError("resolved proposal batches cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved proposal batches cannot be copied")

    @property
    def request(self):
        return CONTRACT.loads_exact_document(self._request_raw)

    @property
    def bundle(self):
        request = self.request
        return CONTRACT.loads_exact_document(
            self._bundle_raw, linked_request=request)

    @property
    def detail(self):
        return self._detail

    @property
    def proposal_ids(self):
        return tuple(sorted(self._proposal_rows))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ProposalAdapterRejected(
                "artifact is outside this resolved proposal batch") from exc

    def proposal(self, proposal_id):
        """Resolve one exact proposal without changing its archive state."""
        try:
            row = CI.loads_exact_json(
                self._proposal_rows[proposal_id].decode("utf-8"))
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            raise ProposalAdapterRejected(
                "proposal is outside this resolved proposal batch") from exc
        reference = row["proposal_artifact"]
        return reference, self.artifact_bytes(reference["artifact_id"])


def _resolved_batch(
        request, materialized_rows, execution_outcome, raw_count, detail,
        *, lane, route, source_mode, presentation_profile,
        input_artifacts, retained_input_bytes, producer_artifacts,
        retained_producer_bytes):
    if not isinstance(materialized_rows, list):
        raise ProposalAdapterRejected("materialized proposal rows are not a list")
    exact_inputs = _copy_exact(input_artifacts)
    exact_producers = sorted(
        _copy_exact(producer_artifacts),
        key=lambda reference: reference["artifact_id"])
    try:
        if (
                request["body"]["input_artifacts"] != exact_inputs or
                request["body"]["solver_route_profile"] != route or
                request["body"]["presentation_profile"] !=
                    presentation_profile or
                request["body"]["source_mode"] != source_mode):
            raise ProposalAdapterRejected(
                "proposal adapter and exact solver request differ")
        for reference in exact_inputs + exact_producers:
            CONTRACT._validate_artifact_reference(reference)
    except (TypeError, ValueError, KeyError) as exc:
        if isinstance(exc, ProposalAdapterRejected):
            raise
        raise ProposalAdapterRejected(
            "proposal adapter artifact closure is invalid") from exc
    input_ids = [reference["artifact_id"] for reference in exact_inputs]
    producer_ids = [
        reference["artifact_id"] for reference in exact_producers]
    if (
            len(input_ids) != len(set(input_ids)) or
            len(producer_ids) != len(set(producer_ids)) or
            not producer_ids or
            set(input_ids) != {
                reference["artifact_id"]
                for reference, _raw in retained_input_bytes} or
            set(producer_ids) != {
                reference["artifact_id"]
                for reference, _raw in retained_producer_bytes}):
        raise ProposalAdapterRejected(
            "proposal adapter retained-artifact closure is incomplete")
    origins_by_key = {}
    references_by_key = {}
    raw_by_key = {}
    origin_documents = []
    for solver_index, row in enumerate(materialized_rows, 1):
        spec_raw = CI.canonical_bytes(row["spec"])
        key = (len(spec_raw), _sha256(spec_raw))
        prior = raw_by_key.get(key)
        if prior is not None and prior != spec_raw:
            raise ProposalAdapterRejected(
                "proposal digest collision has unequal exact bytes")
        raw_by_key[key] = spec_raw
        proposal_reference = references_by_key.get(key)
        if proposal_reference is None:
            typed_digest = _sha256(CI.canonical_bytes([
                "autotqft-solver-proposal-artifact@v1",
                presentation_profile,
                len(spec_raw),
                key[1],
            ]))
            proposal_reference = CONTRACT.artifact_reference(
                "solver-proposal-sha256-" + typed_digest,
                presentation_profile, spec_raw)
            references_by_key[key] = proposal_reference
            origins_by_key[key] = []
        origin = _origin_document(
            lane, route, source_mode, exact_inputs, exact_producers,
            row["origin_id"], solver_index, proposal_reference)
        origin_documents.append(origin)
        origins_by_key[key].append(origin["origin_id"])
    proposals = []
    for key, reference in references_by_key.items():
        proposals.append({
            "proposal_artifact": reference,
            "origin_ids": sorted(origins_by_key[key]),
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": source_mode,
        })
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    bundle = CONTRACT.build_solver_proposal_bundle(
        request=request,
        execution_outcome=execution_outcome,
        proposals=proposals,
        certificate_candidates=[],
        resume_frontiers=[],
        raw_engine_candidates_seen=raw_count,
        complete_presentations_materialized=len(materialized_rows),
        all_raw_candidate_dispositions_accounted=True)
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    artifacts = {}

    def put(reference, raw):
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise ProposalAdapterRejected(
                "proposal batch artifact collision has unequal bytes")
        artifacts[reference["artifact_id"]] = raw

    put(CONTRACT.document_reference(request), request_raw)
    put(_bundle_reference(bundle), bundle_raw)
    for reference, raw in retained_input_bytes:
        _artifact_bytes_match(reference, raw, "proposal input")
        put(reference, raw)
    for reference, raw in retained_producer_bytes:
        _artifact_bytes_match(reference, raw, "proposal producer output")
        put(reference, raw)
    for key, reference in references_by_key.items():
        put(reference, raw_by_key[key])
    for origin in origin_documents:
        raw = CI.canonical_bytes(origin)
        reference = CONTRACT.artifact_reference(
            origin["origin_id"], ORIGIN_SCHEMA, raw)
        put(reference, raw)
    expected_origins = {
        origin_id
        for row in bundle["body"]["proposals"]
        for origin_id in row["origin_ids"]}
    if expected_origins != {origin["origin_id"] for origin in origin_documents}:
        raise ProposalAdapterRejected(
            "proposal bundle and content-bound origin closure differ")
    return ResolvedProposalBatch(
        request_raw, bundle_raw, artifacts, detail)


def propose_scalar_fusion_children(
        n_reference, n_raw, *, environment=None, source_mode="source_blind_discovery"):
    """Select all normally returned scalar F tables without verifying them."""
    input_document = _exact_spec(n_raw, "category N-only input")
    _artifact_bytes_match(n_reference, n_raw, "category N-only input")
    if (
            input_document["indexing"] != "scalar@v1" or
            input_document["F"] or input_document["R"]):
        raise ProposalAdapterRejected(
            "fusion proposal adapter requires exact scalar N-only spec@v3")
    request = CONTRACT.build_solver_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=FUSION_PRESENTATION_PROFILE,
        input_artifacts=[n_reference],
        exact_coordinate_domain=n_reference,
        solver_route_profile="scalar-pentagon-normal-return-batch@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    scientific_environment = _scrubbed_environment(environment)
    output = _run_category_driver("fusion", n_raw, scientific_environment)
    _validate_category_output(output, "fusion", input_document)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" + _sha256(output_raw),
        CATEGORY_OUTPUT_SCHEMA, output_raw)
    return _resolved_batch(
        request, output["complete_presentations"],
        output["execution_outcome"], output["raw_engine_candidates_seen"],
        output["detail"], lane="category_coordinates",
        route="scalar-pentagon-normal-return-batch@v1",
        source_mode=source_mode,
        presentation_profile=FUSION_PRESENTATION_PROFILE,
        input_artifacts=[n_reference],
        retained_input_bytes=[(n_reference, n_raw)],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])


def propose_scalar_braiding_children(
        parent_execution, *, environment=None,
        source_mode="source_blind_discovery"):
    """Select all normally returned scalar R tables over one proved F parent."""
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
    request = CONTRACT.build_solver_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile="scalar-hexagon-normal-return-batch@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    scientific_environment = _scrubbed_environment(environment)
    output = _run_category_driver("braiding", parent_raw, scientific_environment)
    _validate_category_output(output, "braiding", input_document)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" + _sha256(output_raw),
        CATEGORY_OUTPUT_SCHEMA, output_raw)
    return _resolved_batch(
        request, output["complete_presentations"],
        output["execution_outcome"], output["raw_engine_candidates_seen"],
        output["detail"], lane="category_coordinates",
        route="scalar-hexagon-normal-return-batch@v1",
        source_mode=source_mode,
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference, parent_receipt_reference],
        retained_input_bytes=[
            (parent_reference, parent_raw),
            (parent_receipt_reference, parent_receipt_raw),
        ],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])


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


def propose_a1_symmetry_category(
        level, *, environment=None, source_mode="source_blind_discovery"):
    """Construct one complete A1 N/F/R proposal with no validity authority."""
    (
        _parameter, parameter_raw, parameter_reference,
        _ruleset, ruleset_raw, ruleset_reference,
    ) = _symmetry_parameter_documents(level)
    request = CONTRACT.build_solver_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile="a1-wzw-q6j-fr-constructor@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    scientific_environment = _scrubbed_environment(environment)
    try:
        primary = A1.generate_primary(
            level, environment=scientific_environment)
        A1.validate_primary_output(primary, expected_level=level)
    except (
            OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ProposalAdapterUnavailable(
            "A1 symmetry constructor did not materialize an exact proposal") from exc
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
    return _resolved_batch(
        request, rows, "COMPLETED", 1,
        "the A1 formula constructor materialized one complete unverified N/F/R presentation",
        lane="symmetry_coordinates",
        route="a1-wzw-q6j-fr-constructor@v1",
        source_mode=source_mode,
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        retained_input_bytes=[
            (parameter_reference, parameter_raw),
            (ruleset_reference, ruleset_raw),
        ],
        producer_artifacts=[primary_reference],
        retained_producer_bytes=[(primary_reference, primary_raw)])


def _symmetry_parameter_candidate(
        candidate_raw, root, *, constructor, label):
    if not isinstance(candidate_raw, bytes):
        raise ProposalAdapterRejected(
            label + " proposal envelope bytes are not frozen")
    try:
        candidate = CI.loads_exact_json(candidate_raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ProposalAdapterRejected(
            label + " proposal envelope is not exact JSON") from exc
    if CI.canonical_bytes(candidate) != candidate_raw:
        raise ProposalAdapterRejected(
            label + " proposal envelope is not canonical")
    try:
        CANDIDATE.validate_envelope(candidate, root=root)
    except (OSError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ProposalAdapterRejected(
            label + " proposal envelope is invalid") from exc
    body = candidate["body"]
    payload = body["payload"]
    if (
            body["origin"]["coordinate_lane"] != "symmetry_coordinate" or
            payload["kind"] != "structured_ansatz" or
            payload["media_type"] != "application/json" or
            payload["payload_schema"] != constructor.PARAMETER_SCHEMA or
            body["requested_claim"] != {
                "presentation_profile": "scalar@v1",
                "blocking_profile": "braided_fusion_category",
                "blocking_claims": ["object_existence"],
                "optional_enrichment_profiles": [],
            }):
        raise ProposalAdapterRejected(
            label + " proposal changed its symmetry task")
    try:
        payload_path = CANDIDATE._payload_path(root, payload["file"])
        with open(payload_path, "rb") as handle:
            parameter_raw = handle.read()
        parameter = CI.loads_exact_json(parameter_raw.decode("utf-8"))
        if CI.canonical_bytes(parameter) != parameter_raw:
            raise ValueError("parameter bytes are not canonical")
        constructor.validate_parameter(parameter)
    except (
            OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ProposalAdapterRejected(
            label + " parameter is invalid") from exc
    candidate_reference = CONTRACT.artifact_reference(
        candidate["candidate_record_id"], CANDIDATE.SCHEMA, candidate_raw)
    parameter_reference, expected_parameter_raw = (
        constructor.parameter_reference(parameter))
    if expected_parameter_raw != parameter_raw:
        raise ProposalAdapterRejected(
            label + " parameter bytes changed during validation")
    return (
        candidate, candidate_reference, candidate_raw,
        parameter, parameter_reference, parameter_raw)


def _pointed_bicharacter_candidate(candidate_raw, root):
    """Retain the existing method-experiment boundary through the shared path."""
    return _symmetry_parameter_candidate(
        candidate_raw, root, constructor=POINTED_BICHARACTER,
        label="pointed bicharacter")


def _propose_finite_symmetry_parameter_category(
        candidate_raw, *, root, source_mode, constructor, label,
        origin_suffix, completion_detail):
    (
        candidate, candidate_reference, frozen_candidate_raw,
        parameter, parameter_reference, parameter_raw,
    ) = _symmetry_parameter_candidate(
        candidate_raw, root, constructor=constructor, label=label)
    stratum_reference, stratum_raw = constructor.stratum_reference()
    ruleset_reference, ruleset_raw = constructor.ruleset_reference()
    request = CONTRACT.build_solver_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=constructor.CONSTRUCTOR_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode=source_mode)
    try:
        construction = constructor.construct(parameter)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ProposalAdapterUnavailable(
            label + " constructor did not materialize a proposal") from exc
    construction_reference, construction_raw = (
        constructor.construction_reference(construction, parameter=parameter))
    spec = construction["body"]["spec"]
    try:
        db_schema.validate_spec_v3(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ProposalAdapterRejected(
            label + " constructor emitted invalid exact N/F/R") from exc
    rows = [{
        "origin_id": (
            candidate["candidate_record_id"] + "/" +
            origin_suffix(parameter)),
        "spec": spec,
    }]
    return _resolved_batch(
        request, rows, "COMPLETED", 1,
        completion_detail,
        lane="symmetry_coordinates",
        route=constructor.CONSTRUCTOR_ROUTE,
        source_mode=source_mode,
        presentation_profile=BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[
            candidate_reference, parameter_reference,
            stratum_reference, ruleset_reference,
        ],
        retained_input_bytes=[
            (candidate_reference, frozen_candidate_raw),
            (parameter_reference, parameter_raw),
            (stratum_reference, stratum_raw),
            (ruleset_reference, ruleset_raw),
        ],
        producer_artifacts=[construction_reference],
        retained_producer_bytes=[
            (construction_reference, construction_raw)])


def propose_pointed_bicharacter_symmetry_category(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one method-neutral V4 parameter into complete unverified N/F/R.

    ``producer_kind`` remains only in the retained theory-candidate origin.
    Parameter-identical deterministic, main-agent, worker, and human proposals
    therefore reach byte-identical constructor output and verifier subjects.
    """
    return _propose_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=POINTED_BICHARACTER, label="pointed bicharacter",
        origin_suffix=lambda parameter: parameter["body"]["matrix_code"],
        completion_detail=(
            "one frozen V4 symmetry parameter materialized one complete "
            "unverified exact N/F/R presentation"))


def propose_braided_ty_v4_symmetry_category(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one braided-TY V4 normal-form parameter into complete N/F/R."""
    return _propose_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=BRAIDED_TY_V4, label="braided TY V4",
        origin_suffix=lambda parameter: "point-%04d" % parameter["body"][
            "point_ordinal"],
        completion_detail=(
            "one frozen braided TY V4 normal-form parameter materialized one "
            "complete unverified exact N/F/R presentation"))


def propose_pointed_quadratic_v4_symmetry_category(
        candidate_raw, *, root, source_mode="source_blind_discovery"):
    """Compile one labelled V4 quadratic-form parameter into complete N/F/R."""
    return _propose_finite_symmetry_parameter_category(
        candidate_raw, root=root, source_mode=source_mode,
        constructor=POINTED_QUADRATIC_V4,
        label="pointed quadratic-form V4",
        origin_suffix=lambda parameter: parameter["body"]["parameter_code"],
        completion_detail=(
            "one frozen V4 quadratic-form parameter materialized one "
            "complete unverified exact N/F/R presentation"))


def verify_one_proposal(
        batch, proposal_id, *, parent_execution=None, environment=None):
    """Dispatch exactly one archived proposal to its route-scoped verifier.

    The immutable proposal bundle remains ``NOT_YET_VERIFIED``; the returned
    process-local execution capability carries the separate scoped receipt.
    No set, quotient, category-identity, admission, or writer operation is
    scheduled here.
    """
    if not isinstance(batch, ResolvedProposalBatch):
        raise ProposalAdapterRejected(
            "proposal verification requires a resolved proposal batch")
    request = batch.request
    CONTRACT.validate_solver_proposal_bundle(batch.bundle, request)
    reference, raw = batch.proposal(proposal_id)
    body = request["body"]
    route = body["solver_route_profile"]
    if route == "scalar-pentagon-normal-return-batch@v1":
        if (
                parent_execution is not None or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] != FUSION_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "scalar F proposal has the wrong verifier dispatch binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    if route == "scalar-hexagon-normal-return-batch@v1":
        if (
                parent_execution is None or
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
    if route in {
            POINTED_BICHARACTER.CONSTRUCTOR_ROUTE,
            BRAIDED_TY_V4.CONSTRUCTOR_ROUTE,
            POINTED_QUADRATIC_V4.CONSTRUCTOR_ROUTE}:
        if (
                parent_execution is not None or
                body["target_profile"] !=
                    "braided-fusion-category-validity@v1" or
            body["presentation_profile"] != BRAIDED_PRESENTATION_PROFILE):
            raise ProposalAdapterRejected(
                "finite symmetry proposal has the wrong verifier dispatch "
                "binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "braided_fusion_category",
            environment=environment)
    raise ProposalAdapterRejected(
        "proposal batch has no registered one-object verifier dispatch")
