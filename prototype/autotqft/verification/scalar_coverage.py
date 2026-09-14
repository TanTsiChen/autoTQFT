"""Claim-selected scalar F coverage and per-F R coverage/emptiness.

Shared execution machinery does not merge the mathematical propositions.
Every full ideal witness, positive member and required parent remains checked;
C8 neither repeats object validity nor computes an equivalence quotient.
"""
from autotqft.completion import contract as COMPLETION
import functools
import hashlib
import os
from pathlib import Path
import subprocess
import jsonschema
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import julia_process as BACKEND, exact_runtime as RUNTIME
from autotqft.evidence import exact_json as CI
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.verification import receipt as RECEIPT
import solver_verifier_contract as CONTRACT
import solver_verifier_solution_domain as DOMAIN
import solver_verifier_braided_child_executor as CHILD

_HERE = os.fspath(Path(__file__).resolve().parents[2])
_REPO = os.path.dirname(_HERE)

class ScalarCoverageRejected(ValueError):
    """The selected candidate, domain, evidence or receipt is invalid."""

class ScalarCoverageUnavailable(RuntimeError):
    """The exact runtime required by the selected C8 replay is unavailable."""

def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()

def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))

def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw

class _ScalarCoverage:
    """Shared byte, runtime and receipt machinery for two fixed C8 profiles."""

    CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
    CANDIDATE_DIGEST_ALGORITHM = "sha256"
    _OUTCOMES = {
        "PROVED", "INPUT_INVALID", "UNRESOLVED", "IMPLEMENTATION_FAILURE",
    }
    _COMPONENT_FILES = (
        'prototype/autotqft/verification/environment.py',
        'prototype/autotqft/evidence/exact_json.py',
        'prototype/autotqft/backends/julia_process.py',
        'prototype/autotqft/verification/scalar_coverage.py',
        'prototype/schemas/scientific_scalar_fusion_coverage_candidate_v1_candidate.schema.json',
        'prototype/solver_verifier_solution_domain.py',
        'prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json',
        'prototype/solver_verifier_frozen_family.py',
        'prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json',
        'prototype/solver_verifier_contract.py',
        'prototype/autotqft/verification/receipt.py',
        'prototype/autotqft/evidence/reference.py',
        'prototype/schemas/scientific_solver_request_v1_candidate.schema.json',
        'prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json',
        'prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json',
        'prototype/theory_boundary_registry.json',
        'prototype/autotqft/backends/exact_runtime.py',
        'prototype/schemas/exact_runtime_attestation_v1.schema.json',
        'prototype/schemas/spec_v3.schema.json',
        'prototype/jl/scientific_scalar_coverage_driver.jl',
        'prototype/jl/exact_runtime_probe.jl',
        'prototype/jl/Project.toml',
        'prototype/jl/Manifest.toml',
        'prototype/jl/src/Exact.jl',
        'prototype/jl/src/Verify.jl',
        'prototype/jl/src/ClosedScalar.jl',
        'prototype/jl/src/SpecIO.jl',
        'prototype/jl/src/CoefficientFields.jl',
        'prototype/jl/src/SparsePoly.jl',
        'prototype/jl/src/Presolve.jl',
        'prototype/jl/src/MSolveEngine.jl',
        'prototype/jl/src/Toric.jl',
        'prototype/jl/src/Solve.jl',
        'prototype/jl/src/Witness.jl',
        'prototype/jl/src/ChildCharts.jl',
        'prototype/schemas/scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json',
        'prototype/solver_verifier_braided_child_executor.py',
        'prototype/schemas/scientific_empty_solution_domain_input_v1_candidate.schema.json',
    )
    _JULIA_SNAPSHOT_FILES = tuple(
        relative for relative in _COMPONENT_FILES
        if relative.startswith("prototype/jl/") and
        relative not in {
            "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})

    def validate_exact_json_bytes(self, raw, label):
        """Reject ambiguous or noncanonical persisted mathematical evidence."""
        if not isinstance(raw, bytes):
            raise ScalarCoverageRejected(label + " bytes are not frozen")
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                label + " bytes are not exact JSON") from exc
        if CI.canonical_bytes(document) != raw:
            raise ScalarCoverageRejected(
                label + " bytes are not canonical exact JSON")
        return document

    @functools.lru_cache(maxsize=2)
    def _schema_validator(self):
        with open(self._SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)

    def _candidate_id(self, body):
        return self._slug + "-candidate-sha256-" + _sha256(
            CI.canonical_bytes([
                "autotqft-scientific-" + self._slug + "-candidate@v1",
                self.CANDIDATE_SCHEMA,
                body,
            ]))

    def _safe_logical_name(self, value):
        if (
                not isinstance(value, str) or not value or
                os.path.isabs(value) or "\\" in value or
                any(part in {"", ".", ".."} for part in value.split("/"))):
            raise ScalarCoverageRejected(
                "coverage witness has an unsafe logical name")
        return value

    def witness_artifact_id(self, logical_name, digest):
        return self._slug + "-witness-sha256-" + _sha256(
            CI.canonical_bytes([
                "autotqft-" + self._slug + "-witness@v1",
                logical_name,
                digest,
            ]))

    def loads_candidate(self, raw_bytes):
        if not isinstance(raw_bytes, bytes):
            raise ScalarCoverageRejected(
                "coverage candidate requires frozen exact bytes")
        try:
            document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                "coverage candidate bytes are invalid") from exc
        if CI.canonical_bytes(document) != raw_bytes:
            raise ScalarCoverageRejected(
                "persisted coverage candidate bytes are not canonical")
        return self.validate_candidate(document)

    def candidate_reference(self, candidate):
        self.validate_candidate(candidate)
        raw = CI.canonical_bytes(candidate)
        return CONTRACT.artifact_reference(
            candidate["candidate_id"], self.CANDIDATE_SCHEMA, raw)

    def _implementation_snapshot(self):
        raw_by_file = {}
        rows = []
        for relative in self._COMPONENT_FILES:
            raw = open(os.path.join(_REPO, relative), "rb").read()
            raw_by_file[relative] = raw
            rows.append({
                "logical_name": relative,
                "artifact": CONTRACT.source_component_reference(
                    relative, raw, profile=self._slug),
            })
        rows.sort(key=lambda row: row["logical_name"])
        body = {
            "authority": self.IMPLEMENTATION_AUTHORITY,
            **self._implementation_facts,
            "components": rows,
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "solution_family_coverage_authority": True,
            "exact_equivalence_authority": False,
            "global_quotient_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        implementation_id = (
            self._slug + "-implementation-sha256-" +
            _sha256(CI.canonical_bytes([
                "autotqft-" + self._slug + "-implementation@v1", body])))
        document = {
            "schema": self.IMPLEMENTATION_SCHEMA,
            "canonicalizer": self.CANDIDATE_CANONICALIZER,
            "digest_algorithm": self.CANDIDATE_DIGEST_ALGORITHM,
            "implementation_id": implementation_id,
            "body": body,
        }
        raw = CI.canonical_bytes(document)
        reference = CONTRACT.artifact_reference(
            implementation_id, self.IMPLEMENTATION_SCHEMA, raw)
        closure = sorted(
            [row["artifact"] for row in rows],
            key=lambda reference: reference["artifact_id"])
        return document, raw, reference, closure, raw_by_file

    def _implementation_failure(self, detail):
        return {
            "schema": self.KERNEL_SCHEMA,
            "scope": self.KERNEL_SCOPE,
            "coverage_route": "UNKNOWN",
            "outcome": "IMPLEMENTATION_FAILURE",
            "detail": detail,
            "checks": {"process_result_available": False},
            "contract": {"outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
            "coverage": None,
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "heuristic_pruning_used": False,
            **{field: False for field in self._validity_fields},
            "solution_family_coverage_replayed": False,
            "exact_equivalence_computed": False,
            "global_quotient_computed": False,
            "category_identity_computed": False,
            "writer_invoked": False,
        }

    def _run_kernel(self,
            domain_raw, candidate_raw, proposal_raw_in_order,
            witness_bytes_by_logical_name, runtime_attestation, *,
            implementation_snapshot, environment):
        try:
            runtime = BACKEND.JuliaProcessRuntime.from_environment(environment)
        except BACKEND.ExactBackendProcessConfigurationError:
            return self._implementation_failure(
                "the pinned exact " + self._process_label + " runtime is unavailable")
        files = {
            self._domain_name: domain_raw,
            "coverage-candidate.json": candidate_raw,
            "runtime-attestation.json": CI.canonical_bytes(runtime_attestation),
            **{"proposals/proposal-%06d.json" % i: raw
               for i, raw in enumerate(proposal_raw_in_order, 1)},
            **{"witnesses/" + name: raw
               for name, raw in witness_bytes_by_logical_name.items()},
            **{relative.removeprefix("prototype/"): implementation_snapshot[relative]
               for relative in self._JULIA_SNAPSHOT_FILES},
        }
        with BACKEND.staged_julia_inputs(
                files, prefix="autotqft-scalar-" + self._kind + "-c8-") as temporary:
            (domain_path, candidate_path, runtime_path, output_path,
             proposal_root, witness_root, driver) = [
                os.path.join(temporary, name) for name in (
                    self._domain_name, "coverage-candidate.json",
                    "runtime-attestation.json", "coverage-kernel.json",
                    "proposals", "witnesses", "jl/scientific_scalar_coverage_driver.jl")]
            for directory in (proposal_root, witness_root):
                os.makedirs(directory, exist_ok=True)
            try:
                completed = subprocess.run(
                    runtime.command(driver, self._kind, domain_path, candidate_path,
                        proposal_root, witness_root, runtime_path, output_path),
                    cwd=_REPO, env=environment, check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=(None if environment.get("AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                            else subprocess.DEVNULL))
            except OSError:
                return self._implementation_failure(
                    "the exact " + self._process_label + " process could not start")
            if completed.returncode != 0 or not os.path.isfile(output_path):
                return self._implementation_failure(
                    "the exact " + self._process_label + " process did not emit a result")
            raw = open(output_path, "rb").read()
            try:
                return CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                return self._implementation_failure(
                    "the exact " + self._process_label + " result was not exact JSON")

    def _validate_stage(self, stage, label):
        if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
            raise ScalarCoverageRejected(label + " kernel stage is malformed")
        if stage["outcome"] not in self._OUTCOMES:
            raise ScalarCoverageRejected(label + " kernel outcome is unknown")
        if not isinstance(stage["detail"], str) or not stage["detail"]:
            raise ScalarCoverageRejected(label + " kernel detail is absent")

    def validate_kernel(self, kernel, expected_route):
        required = {
            "schema", "scope", "coverage_route", "outcome", "detail", "checks",
            "contract", "coverage", "unknown_coordinates_selected",
            "solver_invoked", "heuristic_pruning_used",
            *self._validity_fields, "solution_family_coverage_replayed",
            "exact_equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked",
        }
        if not isinstance(kernel, dict) or set(kernel) != required:
            raise ScalarCoverageRejected(
                "scalar coverage kernel fields changed")
        if kernel["schema"] != self.KERNEL_SCHEMA or kernel["scope"] != self.KERNEL_SCOPE:
            raise ScalarCoverageRejected(
                "scalar coverage kernel scope changed")
        if kernel["outcome"] not in self._OUTCOMES:
            raise ScalarCoverageRejected(
                "scalar coverage kernel outcome is unknown")
        if not isinstance(kernel["detail"], str) or not kernel["detail"]:
            raise ScalarCoverageRejected(
                "scalar coverage kernel detail is absent")
        if (
                not isinstance(kernel["checks"], dict) or
                not kernel["checks"] or
                any(not isinstance(key, str) or not isinstance(value, bool)
                    for key, value in kernel["checks"].items())):
            raise ScalarCoverageRejected(
                "scalar coverage checks are not exact booleans")
        for field in (
                "unknown_coordinates_selected", "solver_invoked",
                "heuristic_pruning_used", *self._validity_fields,
                "exact_equivalence_computed", "global_quotient_computed",
                "category_identity_computed", "writer_invoked"):
            if kernel[field] is not False:
                raise ScalarCoverageRejected(
                    "scalar coverage kernel crossed authority at " + field)
        self._validate_stage(kernel["contract"], "contract")
        contract_outcome = kernel["contract"]["outcome"]
        if contract_outcome != "PROVED":
            if (
                    kernel["coverage"] is not None or
                    kernel["outcome"] != contract_outcome or
                    kernel["coverage_route"] != "UNKNOWN" or
                    kernel["solution_family_coverage_replayed"] is not False):
                raise ScalarCoverageRejected(
                    "coverage kernel continued after an input-contract failure")
            return kernel
        if kernel["coverage"] is None:
            raise ScalarCoverageRejected(
                "coverage kernel omitted its C8 stage")
        self._validate_stage(kernel["coverage"], "coverage")
        if (
                kernel["coverage"]["outcome"] != kernel["outcome"] or
                kernel["coverage_route"] != expected_route):
            raise ScalarCoverageRejected(
                "coverage kernel result differs from its selected route")
        if kernel["outcome"] == "PROVED":
            if (
                    any(value is not True for value in kernel["checks"].values()) or
                    kernel["solution_family_coverage_replayed"] is not True):
                raise ScalarCoverageRejected(
                    "positive C8 kernel lacks a complete exact replay")
        elif kernel["solution_family_coverage_replayed"] is not False:
            raise ScalarCoverageRejected(
                "non-positive C8 kernel claims family coverage")
        return kernel

    def _kernel_reference(self, kernel):
        raw = CI.canonical_bytes(kernel)
        return CONTRACT.artifact_reference(
            self._slug + "-kernel-sha256-" + _sha256(raw),
            self.KERNEL_SCHEMA, raw), raw


class _FusionCoverage(_ScalarCoverage):
    _kind = 'fusion'
    _slug = 'scalar-fusion-coverage'
    _domain_name = "coordinate-domain.spec.json"
    _process_label = "scalar coverage"
    _validity_fields = ("object_validity_recomputed",)
    _implementation_facts = {
        "implementation_profile": "fresh-sparsepolys-scalar-pentagon-family-cover@v1",
        "parent_object_receipts_consumed": True,
        "object_validity_recomputed": False,
    }
    CANDIDATE_SCHEMA = (
        "scientific-scalar-fusion-coverage-candidate@v1-candidate")
    CANDIDATE_AUTHORITY = (
        "untrusted_scalar_fusion_coverage_candidate_no_verdict_no_quotient_no_writer")
    COVERAGE_DOMAIN_PROFILE = (
        "all-nondegenerate-scalar-pentagon-solutions-mod-gauge@v1")
    KERNEL_SCHEMA = (
        "scientific-scalar-fusion-coverage-kernel@v1-candidate")
    KERNEL_SCOPE = (
        "declared_scalar_fusion_solution_family_coverage_only_no_quotient_no_writer")
    IMPLEMENTATION_SCHEMA = (
        "scientific-scalar-fusion-coverage-implementation@v1-candidate")
    IMPLEMENTATION_AUTHORITY = (
        "candidate_exact_scalar_fusion_c8_no_quotient_no_admission_no_writer")
    PROPOSITION_PROFILE = (
        "exact-scalar-fusion-solution-family-coverage@v1")
    VERIFICATION_ROUTE_PROFILE = (
        "fresh-exact-scalar-pentagon-coverage-replay@v1")
    _ROUTES = {
        "trivial",
        "main_slice_plus_empty_pivot_strata",
        "full_ideal_child_chart_atlas",
    }
    _SCHEMA_PATH = os.path.join(
        _HERE, "schemas",
        "scientific_scalar_fusion_coverage_candidate_v1_candidate.schema.json")

    def witness_reference_rows(self, coverage):
        route = coverage.get("route") if isinstance(coverage, dict) else None
        try:
            if route == "trivial":
                refs = []
                expected_fields = {"scope", "certified", "route", "reason"}
            elif route == "main_slice_plus_empty_pivot_strata":
                refs = [coverage["slice"]["witness"]]
                refs.extend(
                    row["witness"] for row in coverage["strata"]["strata"])
                expected_fields = {
                    "scope", "certified", "route", "reason", "slice", "strata"}
            elif route == "full_ideal_child_chart_atlas":
                refs = [
                    row["witness"] for row in coverage["atlas"]["leaves"]]
                expected_fields = {
                    "scope", "certified", "route", "reason", "atlas"}
            else:
                raise ScalarCoverageRejected(
                    "unsupported scalar fusion coverage route")
        except (KeyError, TypeError) as exc:
            raise ScalarCoverageRejected(
                "coverage candidate omits route-specific exact evidence") from exc
        if set(coverage) != expected_fields:
            raise ScalarCoverageRejected(
                "coverage candidate has the wrong route-specific fields")
        if (
                coverage["scope"] != "all_nondegenerate_gauge_orbits" or
                coverage["certified"] is not True or
                not isinstance(coverage["reason"], str) or
                not coverage["reason"]):
            raise ScalarCoverageRejected(
                "coverage candidate does not assert its exact algebraic scope")
        rows = []
        seen = set()
        for reference in refs:
            if not isinstance(reference, dict) or set(reference) != {
                    "file", "kind", "sha256"}:
                raise ScalarCoverageRejected(
                    "coverage witness reference is malformed")
            logical_name = self._safe_logical_name(reference["file"])
            if logical_name in seen:
                raise ScalarCoverageRejected(
                    "coverage proof repeats a witness logical name")
            seen.add(logical_name)
            if reference["kind"] not in {"empty", "vdim"}:
                raise ScalarCoverageRejected(
                    "coverage proof uses an unsupported witness kind")
            digest = reference["sha256"]
            if (
                    not isinstance(digest, str) or len(digest) != 64 or
                    any(character not in "0123456789abcdef" for character in digest)):
                raise ScalarCoverageRejected(
                    "coverage witness digest is invalid")
            rows.append((logical_name, reference["kind"], digest))
        return rows

    def validate_candidate(self, document):
        """Validate the portable untrusted coverage candidate."""
        try:
            CI.canonical_bytes(document)
            self._schema_validator().validate(document)
        except (TypeError, ValueError, jsonschema.ValidationError,
                jsonschema.SchemaError) as exc:
            raise ScalarCoverageRejected(
                "scalar fusion coverage candidate structural contract failed") from exc
        if document["candidate_id"] != self._candidate_id(document["body"]):
            raise ScalarCoverageRejected(
                "scalar fusion coverage candidate identity is stale")
        body = document["body"]
        if body["authority"] != self.CANDIDATE_AUTHORITY:
            raise ScalarCoverageRejected(
                "scalar fusion coverage candidate authority changed")
        try:
            CONTRACT.validate_artifact_reference(body["solver_request"])
            CONTRACT.validate_artifact_reference(body["exact_coordinate_domain"])
            for row in body["proposal_bindings"]:
                CONTRACT.validate_artifact_reference(row["proposal_artifact"])
            for row in body["witness_artifacts"]:
                CONTRACT.validate_artifact_reference(row["artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarCoverageRejected(
                "scalar fusion coverage candidate has an invalid artifact reference") from exc
        if body["solver_request"]["artifact_schema"] != CONTRACT.REQUEST_SCHEMA:
            raise ScalarCoverageRejected(
                "coverage candidate does not bind a solver request")
        if body["coverage_domain_profile"] != self.COVERAGE_DOMAIN_PROFILE:
            raise ScalarCoverageRejected(
                "scalar fusion coverage domain profile changed")
        proposal_rows = body["proposal_bindings"]
        if [row["solver_index"] for row in proposal_rows] != list(
                range(1, len(proposal_rows) + 1)):
            raise ScalarCoverageRejected(
                "coverage proposal indices are not consecutive")
        proposal_ids = [
            row["proposal_artifact"]["artifact_id"] for row in proposal_rows]
        if len(proposal_ids) != len(set(proposal_ids)):
            raise ScalarCoverageRejected(
                "coverage candidate repeats a proposal")
        if any(
                row["proposal_artifact"]["artifact_schema"] !=
                body["presentation_profile"]
                for row in proposal_rows):
            raise ScalarCoverageRejected(
                "coverage proposal profile differs from its declared presentation")
        if body["coverage_route"] != body["coverage"].get("route"):
            raise ScalarCoverageRejected(
                "coverage route differs from its exact certificate")

        expected_witnesses = self.witness_reference_rows(body["coverage"])
        witness_rows = body["witness_artifacts"]
        if witness_rows != sorted(
                witness_rows, key=lambda row: row["logical_name"]):
            raise ScalarCoverageRejected(
                "coverage witness artifacts are not in canonical order")
        if [
                (row["logical_name"], row["witness_kind"],
                 row["artifact"]["sha256"])
                for row in witness_rows] != sorted(expected_witnesses):
            raise ScalarCoverageRejected(
                "coverage witness artifact manifest differs from its proof")
        witness_ids = []
        for row in witness_rows:
            expected_id = self.witness_artifact_id(
                row["logical_name"], row["artifact"]["sha256"])
            if (
                    row["artifact"]["artifact_id"] != expected_id or
                    row["artifact"]["artifact_schema"] !=
                    "exact-polynomial-witness@v1" or
                    row["artifact"]["media_type"] != "application/json"):
                raise ScalarCoverageRejected(
                    "coverage witness artifact identity changed")
            witness_ids.append(expected_id)
        if len(witness_ids) != len(set(witness_ids)):
            raise ScalarCoverageRejected(
                "coverage witness identities are not role-distinct")
        return document

    def build_candidate(self,
            request, proposal_references_in_solver_order, coverage,
            witness_bytes_by_logical_name):
        """Freeze one untrusted route-specific coverage candidate."""
        try:
            COMPLETION.validate_request(request)
        except (TypeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                "coverage candidate requires a valid solver request") from exc
        if request["body"]["query_kind"] != (
                "enumerate_declared_finite_solution_domain"):
            raise ScalarCoverageRejected(
                "coverage candidate belongs to a different solver quantifier")
        if (
                not isinstance(proposal_references_in_solver_order, (list, tuple)) or
                not proposal_references_in_solver_order):
            raise ScalarCoverageRejected(
                "coverage candidate requires every materialized proposal")
        if not isinstance(witness_bytes_by_logical_name, dict):
            raise ScalarCoverageRejected(
                "coverage candidate requires an exact witness byte map")
        exact_coverage = _copy_exact(coverage)
        expected_witnesses = self.witness_reference_rows(exact_coverage)
        expected_names = {row[0] for row in expected_witnesses}
        if set(witness_bytes_by_logical_name) != expected_names:
            raise ScalarCoverageRejected(
                "coverage witness byte map differs from the exact proof")
        witness_rows = []
        for logical_name, kind, digest in expected_witnesses:
            raw = witness_bytes_by_logical_name[logical_name]
            self.validate_exact_json_bytes(raw, "coverage witness")
            if _sha256(raw) != digest:
                raise ScalarCoverageRejected(
                    "coverage witness bytes differ from their proof reference")
            artifact_id = self.witness_artifact_id(logical_name, digest)
            witness_rows.append({
                "logical_name": logical_name,
                "witness_kind": kind,
                "artifact": CONTRACT.artifact_reference(
                    artifact_id, "exact-polynomial-witness@v1", raw),
            })
        witness_rows.sort(key=lambda row: row["logical_name"])
        proposals = []
        for index, reference in enumerate(
                proposal_references_in_solver_order, 1):
            try:
                CONTRACT.validate_artifact_reference(reference)
            except (TypeError, ValueError, KeyError) as exc:
                raise ScalarCoverageRejected(
                    "coverage proposal reference is invalid") from exc
            proposals.append({
                "solver_index": index,
                "proposal_artifact": _copy_exact(reference),
            })
        request_body = request["body"]
        body = {
            "authority": self.CANDIDATE_AUTHORITY,
            "solver_request": CONTRACT.document_reference(request),
            "exact_coordinate_domain": _copy_exact(
                request_body["exact_coordinate_domain"]),
            "presentation_profile": request_body["presentation_profile"],
            "member_proposition_profile": request_body["target_profile"],
            "solver_route_profile": request_body["solver_route_profile"],
            "coverage_domain_profile": self.COVERAGE_DOMAIN_PROFILE,
            "coverage_route": exact_coverage["route"],
            "proposal_bindings": proposals,
            "coverage": exact_coverage,
            "witness_artifacts": witness_rows,
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "exact_equivalence_authority": False,
            "global_quotient_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        document = {
            "schema": self.CANDIDATE_SCHEMA,
            "canonicalizer": self.CANDIDATE_CANONICALIZER,
            "digest_algorithm": self.CANDIDATE_DIGEST_ALGORITHM,
            "candidate_id": self._candidate_id(body),
            "body": body,
        }
        return self.validate_candidate(document)

    def execute_family_coverage(self,
            resolved_input, *, witness_bytes_by_logical_name, environment=None):
        """Freshly replay one C8 coverage claim without computing a quotient."""
        if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
            raise ScalarCoverageRejected(
                "scalar fusion C8 requires a resolved solution-domain input")
        if resolved_input.c8_replay_readiness != DOMAIN.READY:
            raise ScalarCoverageRejected(
                "scalar fusion C8 cannot run with nonterminal proposal dispositions")
        input_document = resolved_input.document
        input_body = input_document["body"]
        candidate_reference_in_input = input_body[
            "coverage_certificate_candidate"]
        if candidate_reference_in_input["artifact_schema"] != self.CANDIDATE_SCHEMA:
            raise ScalarCoverageRejected(
                "solution-domain input selected another coverage-certificate profile")
        candidate_raw = resolved_input.artifact_bytes(
            candidate_reference_in_input["artifact_id"])
        candidate = self.loads_candidate(candidate_raw)
        if self.candidate_reference(candidate) != candidate_reference_in_input:
            raise ScalarCoverageRejected(
                "resolved coverage candidate differs from the C8 input")

        request_raw = resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"])
        bundle_raw = resolved_input.artifact_bytes(
            input_body["solver_proposal_bundle"]["artifact_id"])
        try:
            request = CONTRACT.loads_exact_document(request_raw)
            bundle = CONTRACT.loads_exact_document(
                bundle_raw, linked_request=request)
        except (TypeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                "resolved scalar fusion request or bundle is invalid") from exc
        candidate_body = candidate["body"]
        request_body = request["body"]
        if (
                candidate_body["solver_request"] !=
                CONTRACT.document_reference(request) or
                candidate_body["exact_coordinate_domain"] !=
                request_body["exact_coordinate_domain"] or
                candidate_body["presentation_profile"] !=
                request_body["presentation_profile"] or
                candidate_body["member_proposition_profile"] !=
                request_body["target_profile"] or
                candidate_body["member_proposition_profile"] !=
                input_body["member_proposition_profile"] or
                candidate_body["solver_route_profile"] !=
                request_body["solver_route_profile"]):
            raise ScalarCoverageRejected(
                "coverage candidate differs from the declared solver proposition")
        bundle_proposals = {
            row["proposal_artifact"]["artifact_id"]:
                row["proposal_artifact"]
            for row in bundle["body"]["proposals"]}
        candidate_proposals = {
            row["proposal_artifact"]["artifact_id"]:
                row["proposal_artifact"]
            for row in candidate_body["proposal_bindings"]}
        if candidate_proposals != bundle_proposals:
            raise ScalarCoverageRejected(
                "coverage candidate proposal set differs from the lossless bundle")

        # This profile certifies the complete family of nondegenerate scalar
        # Pentagon solutions as positive fusion-category presentations.  A
        # refuted or malformed algebraic point is therefore a contradiction to
        # the selected profile, not an item that may be used to fill the replayed
        # point count.  Other set-certifier profiles may legitimately define a
        # proved subset after terminal negative dispositions; this one may not.
        if any(
                row["outcome"] != "PROVED"
                for row in input_body["proposal_dispositions"]):
            raise ScalarCoverageRejected(
                "scalar fusion family coverage requires every algebraic proposal "
                "to have a positive fusion-category receipt")

        if not isinstance(witness_bytes_by_logical_name, dict):
            raise ScalarCoverageRejected(
                "scalar fusion C8 requires an exact witness byte map")
        witness_rows = candidate_body["witness_artifacts"]
        if set(witness_bytes_by_logical_name) != {
                row["logical_name"] for row in witness_rows}:
            raise ScalarCoverageRejected(
                "resolved C8 witness byte map differs from the candidate")
        witness_bytes_by_id = {}
        for row in witness_rows:
            raw = witness_bytes_by_logical_name[row["logical_name"]]
            self.validate_exact_json_bytes(raw, "resolved C8 witness")
            reference = row["artifact"]
            if not isinstance(raw, bytes) or CONTRACT.artifact_reference(
                    reference["artifact_id"], reference["artifact_schema"], raw,
                    media_type=reference["media_type"]) != reference:
                raise ScalarCoverageRejected(
                    "resolved C8 witness bytes differ from their artifact")
            witness_bytes_by_id[reference["artifact_id"]] = raw

        domain_reference = request_body["exact_coordinate_domain"]
        domain_raw = resolved_input.artifact_bytes(
            domain_reference["artifact_id"])
        proposal_raw_in_order = [
            resolved_input.artifact_bytes(
                row["proposal_artifact"]["artifact_id"])
            for row in candidate_body["proposal_bindings"]]

        (implementation, implementation_raw, implementation_reference,
         component_closure, implementation_snapshot) = self._implementation_snapshot()
        scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
            environment, registry_raw=implementation_snapshot[
                "prototype/theory_boundary_registry.json"])
        try:
            runtime = RUNTIME.observe(
                scientific_environment,
                observation_context=(
                    "scalar_fusion_solution_family_coverage_replay_process"),
                operational_timeout_seconds=None,
                repo=_REPO)
        except (OSError, ValueError) as exc:
            raise ScalarCoverageUnavailable(
                "the pinned exact scalar fusion C8 runtime could not be attested") from exc
        runtime_reference, runtime_raw = _runtime_reference(runtime)
        kernel = self._run_kernel(
            domain_raw, candidate_raw, proposal_raw_in_order,
            witness_bytes_by_logical_name, runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        self.validate_kernel(
            kernel, candidate_body["coverage_route"])
        kernel_reference, kernel_raw = self._kernel_reference(kernel)

        input_raw = CI.canonical_bytes(input_document)
        input_reference = CONTRACT.artifact_reference(
            input_document["input_id"], DOMAIN.SCHEMA, input_raw)
        binding_evidence = [
            input_reference,
            input_body["solver_request"],
            input_body["solver_proposal_bundle"],
            input_body["frozen_positive_family"],
            candidate_reference_in_input,
            domain_reference,
            *[row["proposal_artifact"]
              for row in input_body["proposal_dispositions"]],
            *[row["object_receipt"]
              for row in input_body["proposal_dispositions"]],
        ]
        unique_binding_evidence = {}
        for reference in binding_evidence:
            artifact_id = reference["artifact_id"]
            prior = unique_binding_evidence.get(artifact_id)
            if prior is not None and prior != reference:
                raise ScalarCoverageRejected(
                    "C8 binding evidence contains an unequal identity collision")
            unique_binding_evidence[artifact_id] = reference
        binding_evidence = sorted(
            unique_binding_evidence.values(),
            key=lambda reference: reference["artifact_id"])
        c8_evidence = sorted(
            [kernel_reference, *[row["artifact"] for row in witness_rows]],
            key=lambda reference: reference["artifact_id"])
        predicate_plan = [
            {
                "predicate_id": "declared_domain_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": (
                    "exact-solver-domain-bundle-candidate-and-parent-binding@v1"),
            },
            {
                "predicate_id": "solution_family_coverage",
                "cost_class": "C8_set_claims",
                "depends_on": ["declared_domain_binding"],
                "proposition": self.PROPOSITION_PROFILE,
            },
        ]
        execution_trace = [{
            "predicate_id": "declared_domain_binding",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": binding_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "solution_family_coverage",
                "outcome": kernel["outcome"],
                "evidence_artifacts": c8_evidence,
            })
        parent_receipt_ids = sorted(
            row["object_receipt_id"]
            for row in input_body["proposal_dispositions"])
        receipt = RECEIPT.build_set_certificate_receipt(
            verification_scope="declared_solution_family",
            subject=input_reference,
            proposition_profile=self.PROPOSITION_PROFILE,
            verification_route_profile=self.VERIFICATION_ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=parent_receipt_ids,
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=True)

        return ReceiptEvidence(
            receipt,
            ((key, resolved_input.artifact_bytes(key)) for key in resolved_input.artifact_ids),
            witness_bytes_by_id.items(),
            [(input_reference["artifact_id"], input_raw),
             (runtime_reference["artifact_id"], runtime_raw),
             (implementation_reference["artifact_id"], implementation_raw),
             (kernel_reference["artifact_id"], kernel_raw)],
            ((row["artifact"]["artifact_id"], implementation_snapshot[row["logical_name"]])
             for row in implementation["body"]["components"]))


class _BraidingCoverage(_ScalarCoverage):
    _kind = 'braiding'
    _slug = 'scalar-braiding-coverage'
    _domain_name = "fusion-parent.spec.json"
    _process_label = "scalar braiding C8"
    _validity_fields = (
        "fusion_validity_recomputed", "braided_child_validity_recomputed")
    _implementation_facts = {
        "implementation_profile": "fresh-exact-per-f-scalar-hexagon-domain-cover-or-empty@v1",
        "fusion_parent_receipt_consumed": True,
        "braided_child_receipts_consumed_when_nonempty": True,
        "fusion_validity_recomputed": False,
        "braided_child_validity_recomputed": False,
    }
    CANDIDATE_SCHEMA = (
        "scientific-scalar-braiding-coverage-candidate@v1-candidate")
    CANDIDATE_AUTHORITY = (
        "untrusted_scalar_braiding_coverage_candidate_no_verdict_no_quotient_no_writer")
    COVERAGE_DOMAIN_PROFILE = (
        "all-nondegenerate-scalar-hexagon-solutions-over-one-exact-f-parent@v1")
    KERNEL_SCHEMA = "scientific-scalar-braiding-coverage-kernel@v1-candidate"
    KERNEL_SCOPE = (
        "declared_scalar_r_solution_domain_over_one_f_parent_only_no_joint_quotient")
    IMPLEMENTATION_SCHEMA = (
        "scientific-scalar-braiding-coverage-implementation@v1-candidate")
    IMPLEMENTATION_AUTHORITY = (
        "candidate_exact_scalar_r_family_c8_no_joint_quotient_no_writer")
    PROPOSITION_PROFILE = (
        "exact-scalar-braiding-solution-family-over-one-f-parent-coverage@v1")
    EMPTY_PROPOSITION_PROFILE = (
        "exact-scalar-braiding-empty-locus-over-one-f-parent@v1")
    VERIFICATION_ROUTE_PROFILE = (
        "fresh-exact-scalar-hexagon-witness-and-point-set-replay@v1")
    EMPTY_VERIFICATION_ROUTE_PROFILE = (
        "fresh-exact-scalar-hexagon-emptiness-witness-replay@v1")
    PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"
    MEMBER_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
    _ROUTES = {
        "trivial",
        "replayed_hexagon_witness",
        "replayed_hexagon_empty_witness",
    }
    _SCHEMA_PATH = os.path.join(
        _HERE, "schemas",
        "scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json")

    def _normalized_coverage(self, coverage, proposal_count):
        if not isinstance(coverage, dict):
            raise ScalarCoverageRejected(
                "hexagon coverage candidate is not an exact object")
        permitted = {
            "dim", "vdim", "vdim_radical", "extracted", "certified",
            "trust", "method", "witness", "replay", "seconds", "f_k",
            "scope", "route",
        }
        if not set(coverage).issubset(permitted):
            raise ScalarCoverageRejected(
                "hexagon coverage candidate has unknown scientific fields")
        core = {
            key: _copy_exact(value)
            for key, value in coverage.items()
            if key not in {"seconds", "f_k"}
        }
        declared_scope = core.pop("scope", None)
        declared_route = core.pop("route", None)
        required = {"dim", "extracted", "certified", "trust", "method"}
        if not required.issubset(core):
            raise ScalarCoverageRejected(
                "hexagon coverage candidate omits its exact count claim")
        if (
                isinstance(core["extracted"], bool) or
                not isinstance(core["extracted"], int) or
                core["extracted"] != proposal_count or
                core["certified"] is not True or
                not isinstance(core["method"], str) or not core["method"]):
            raise ScalarCoverageRejected(
                "hexagon coverage count differs from the complete proposal family")
        witness = core.get("witness")
        if witness is None:
            if set(core) != {
                    "dim", "vdim", "extracted", "certified", "trust", "method"}:
                raise ScalarCoverageRejected(
                    "trivial hexagon coverage carries unsupported evidence")
            if (
                    core["dim"] != 0 or core["vdim"] != 1 or
                    core["extracted"] != 1 or core["trust"] != "theorem"):
                raise ScalarCoverageRejected(
                    "unwitnessed hexagon coverage is not the trivial theorem")
            route = "trivial"
        else:
            if not isinstance(witness, dict) or set(witness) != {
                    "file", "kind", "sha256"}:
                raise ScalarCoverageRejected(
                    "hexagon coverage witness reference is malformed")
            self._safe_logical_name(witness["file"])
            if witness["kind"] not in {"empty", "vdim"}:
                raise ScalarCoverageRejected(
                    "hexagon coverage witness has an unsupported claim kind")
            digest = witness["sha256"]
            if (
                    not isinstance(digest, str) or len(digest) != 64 or
                    any(character not in "0123456789abcdef"
                        for character in digest)):
                raise ScalarCoverageRejected(
                    "hexagon coverage witness digest is invalid")
            replay = core.get("replay")
            if (
                    core["trust"] != "witnessed" or
                    not isinstance(replay, dict) or
                    replay.get("replayed") is not True or
                    not isinstance(replay.get("checks"), dict)):
                raise ScalarCoverageRejected(
                    "hexagon coverage lacks a positive exact witness replay")
            if proposal_count == 0:
                if (
                        core["dim"] != -1 or core.get("vdim") != 0 or
                        core["extracted"] != 0):
                    raise ScalarCoverageRejected(
                        "an empty R locus requires an exact zero-point claim")
                route = "replayed_hexagon_empty_witness"
            else:
                if witness["kind"] != "vdim" or core["dim"] != 0:
                    raise ScalarCoverageRejected(
                        "a nonempty R-family requires a zero-dimensional "
                        "distinct-point witness")
                route = "replayed_hexagon_witness"
        core["scope"] = (
            "empty_raw_hexagon_solution_locus_over_exact_f_parent"
            if route == "replayed_hexagon_empty_witness" else
            "all_raw_hexagon_solutions_over_exact_f_parent")
        core["route"] = route
        if declared_scope is not None and declared_scope != core["scope"]:
            raise ScalarCoverageRejected(
                "hexagon coverage scope changed")
        if declared_route is not None and declared_route != route:
            raise ScalarCoverageRejected(
                "hexagon coverage route changed")
        return route, core

    def validate_candidate(self, document):
        try:
            CI.canonical_bytes(document)
            self._schema_validator().validate(document)
        except (TypeError, ValueError, jsonschema.ValidationError,
                jsonschema.SchemaError) as exc:
            raise ScalarCoverageRejected(
                "scalar braiding coverage structural contract failed") from exc
        if document["candidate_id"] != self._candidate_id(document["body"]):
            raise ScalarCoverageRejected(
                "scalar braiding coverage candidate identity is stale")
        body = document["body"]
        if body["authority"] != self.CANDIDATE_AUTHORITY:
            raise ScalarCoverageRejected(
                "scalar braiding coverage authority changed")
        try:
            for field in (
                    "solver_request", "fusion_parent_subject",
                    "fusion_parent_receipt", "exact_coordinate_domain"):
                CONTRACT.validate_artifact_reference(body[field])
            for row in body["proposal_bindings"]:
                CONTRACT.validate_artifact_reference(row["proposal_artifact"])
            for row in body["witness_artifacts"]:
                CONTRACT.validate_artifact_reference(row["artifact"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarCoverageRejected(
                "scalar braiding coverage has an invalid artifact reference") from exc
        if (
                body["solver_request"]["artifact_schema"] !=
                CONTRACT.REQUEST_SCHEMA or
                body["fusion_parent_receipt"]["artifact_schema"] !=
                CONTRACT.RECEIPT_SCHEMA or
                body["coverage_domain_profile"] != self.COVERAGE_DOMAIN_PROFILE or
                body["member_proposition_profile"] !=
                self.MEMBER_PROPOSITION_PROFILE):
            raise ScalarCoverageRejected(
                "scalar braiding coverage binds another proposition")
        proposals = body["proposal_bindings"]
        if [row["solver_index"] for row in proposals] != list(
                range(1, len(proposals) + 1)):
            raise ScalarCoverageRejected(
                "braiding proposal indices are not consecutive")
        proposal_ids = [
            row["proposal_artifact"]["artifact_id"] for row in proposals]
        if len(proposal_ids) != len(set(proposal_ids)):
            raise ScalarCoverageRejected(
                "braiding coverage candidate repeats a proposal")
        if any(
                row["proposal_artifact"]["artifact_schema"] !=
                body["presentation_profile"] for row in proposals):
            raise ScalarCoverageRejected(
                "braiding proposal profile changed")

        route, coverage = self._normalized_coverage(body["coverage"], len(proposals))
        if (
                (route == "replayed_hexagon_empty_witness" and proposals) or
                (route != "replayed_hexagon_empty_witness" and not proposals)):
            raise ScalarCoverageRejected(
                "braiding coverage route and proposal cardinality differ")
        if route != body["coverage_route"] or coverage != body["coverage"]:
            raise ScalarCoverageRejected(
                "braiding coverage route or normalized proof changed")
        witness_rows = body["witness_artifacts"]
        if route == "trivial":
            if witness_rows:
                raise ScalarCoverageRejected(
                    "trivial braiding coverage carries a witness artifact")
        else:
            if len(witness_rows) != 1:
                raise ScalarCoverageRejected(
                    "witnessed braiding coverage lacks its one witness")
            witness = coverage["witness"]
            row = witness_rows[0]
            expected_id = self.witness_artifact_id(
                witness["file"], witness["sha256"])
            if (
                    row["logical_name"] != witness["file"] or
                    row["witness_kind"] != witness["kind"] or
                    row["artifact"]["artifact_id"] != expected_id or
                    row["artifact"]["artifact_schema"] !=
                    "exact-polynomial-witness@v1" or
                    row["artifact"]["sha256"] != witness["sha256"] or
                    row["artifact"]["media_type"] != "application/json"):
                raise ScalarCoverageRejected(
                    "braiding witness manifest differs from its proof")
        return document

    def _validated_parent_request(self,
            request, fusion_parent_subject, fusion_parent_receipt,
            expected_query_kind):
        try:
            COMPLETION.validate_request(request)
            CONTRACT.validate_verification_receipt(fusion_parent_receipt)
            CONTRACT.validate_artifact_reference(fusion_parent_subject)
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarCoverageRejected(
                "braiding coverage requires exact request and parent bindings") from exc
        request_body = request["body"]
        parent_body = fusion_parent_receipt["body"]
        parent_receipt_reference = CONTRACT.document_reference(
            fusion_parent_receipt)
        expected_query_kinds = (
            {expected_query_kind} if isinstance(expected_query_kind, str) else
            set(expected_query_kind))
        if (
                request_body["query_kind"] not in expected_query_kinds or
                request_body["target_profile"] != self.MEMBER_PROPOSITION_PROFILE or
                request_body["exact_coordinate_domain"] !=
                fusion_parent_subject or
                {reference["artifact_id"] for reference in
                 request_body["input_artifacts"]} != {
                     fusion_parent_subject["artifact_id"],
                     parent_receipt_reference["artifact_id"]} or
                parent_body["verification_scope"] !=
                "one_closed_presentation" or
                parent_body["proposition_profile"] !=
                self.PARENT_PROPOSITION_PROFILE or
                parent_body["subject"] != fusion_parent_subject or
                parent_body["outcome"] != "PROVED"):
            raise ScalarCoverageRejected(
                "braiding request does not name exactly one proved fusion parent")
        return request_body, parent_receipt_reference

    def build_candidate(self,
            request, fusion_parent_subject, fusion_parent_receipt,
            proposal_references_in_solver_order, hexagon_coverage,
            witness_bytes_by_logical_name, *, empty_locus=False):
        """Freeze an untrusted per-F R candidate with an explicit empty profile.

        Empty and nonempty claims share their existing byte contract, not their
        mathematical proposition or executor. An absent proposal is not evidence
        of emptiness; that profile still requires its full exact witness replay.
        """
        if not isinstance(empty_locus, bool):
            raise ScalarCoverageRejected("empty-locus selection must be boolean")
        request_body, parent_receipt_reference = self._validated_parent_request(
            request, fusion_parent_subject, fusion_parent_receipt,
            {"propose_empty_domain_certificate", "enumerate_declared_finite_solution_domain"}
            if empty_locus else "enumerate_declared_finite_solution_domain")
        if not isinstance(proposal_references_in_solver_order, (list, tuple)) or (
                bool(proposal_references_in_solver_order) == empty_locus):
            raise ScalarCoverageRejected(
                "R proposal count differs from the selected empty/nonempty profile")
        if empty_locus:
            expected_route = (
                "exact-scalar-hexagon-emptiness@v1"
                if request_body["query_kind"] == "propose_empty_domain_certificate"
                else "scalar-hexagon-enumeration-normal-return-batch@v1")
            if (request_body["solver_route_profile"] != expected_route or
                    request_body["equivalence_profile"] != "joint-fr-equivalence@v1"):
                raise ScalarCoverageRejected(
                    "empty R-locus request changed its exact route or equivalence scope")
        proposals = []
        for index, reference in enumerate(
                proposal_references_in_solver_order, 1):
            try:
                CONTRACT.validate_artifact_reference(reference)
            except (TypeError, ValueError, KeyError) as exc:
                raise ScalarCoverageRejected(
                    "braiding proposal reference is invalid") from exc
            proposals.append({
                "solver_index": index,
                "proposal_artifact": _copy_exact(reference),
            })
        route, coverage = self._normalized_coverage(
            hexagon_coverage, len(proposals))
        if empty_locus and route != "replayed_hexagon_empty_witness":
            raise ScalarCoverageRejected(
                "empty R-locus coverage requires a replayed exact emptiness witness")
        if not isinstance(witness_bytes_by_logical_name, dict):
            raise ScalarCoverageRejected(
                "braiding coverage requires an exact witness byte map")
        expected_names = (
            set() if route == "trivial" else {coverage["witness"]["file"]})
        if set(witness_bytes_by_logical_name) != expected_names:
            raise ScalarCoverageRejected(
                "braiding witness byte map differs from its exact proof")
        witness_rows = []
        if route != "trivial":
            witness = coverage["witness"]
            logical_name = witness["file"]
            raw = witness_bytes_by_logical_name[logical_name]
            self.validate_exact_json_bytes(raw, "braiding coverage witness")
            if _sha256(raw) != witness["sha256"]:
                raise ScalarCoverageRejected(
                    "braiding witness bytes differ from their proof reference")
            witness_rows.append({
                "logical_name": logical_name,
                "witness_kind": witness["kind"],
                "artifact": CONTRACT.artifact_reference(
                    self.witness_artifact_id(logical_name, witness["sha256"]),
                    "exact-polynomial-witness@v1", raw),
            })
        body = {
            "authority": self.CANDIDATE_AUTHORITY,
            "solver_request": CONTRACT.document_reference(request),
            "fusion_parent_subject": _copy_exact(fusion_parent_subject),
            "fusion_parent_receipt": parent_receipt_reference,
            "exact_coordinate_domain": _copy_exact(
                request_body["exact_coordinate_domain"]),
            "presentation_profile": request_body["presentation_profile"],
            "member_proposition_profile": request_body["target_profile"],
            "solver_route_profile": request_body["solver_route_profile"],
            "coverage_domain_profile": self.COVERAGE_DOMAIN_PROFILE,
            "coverage_route": route,
            "proposal_bindings": proposals,
            "coverage": coverage,
            "witness_artifacts": witness_rows,
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "exact_equivalence_authority": False,
            "global_quotient_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        document = {
            "schema": self.CANDIDATE_SCHEMA,
            "canonicalizer": self.CANDIDATE_CANONICALIZER,
            "digest_algorithm": self.CANDIDATE_DIGEST_ALGORITHM,
            "candidate_id": self._candidate_id(body),
            "body": body,
        }
        return self.validate_candidate(document)

    def execute_family_coverage(self,
            resolved_input, *, witness_bytes_by_logical_name, environment=None):
        """Replay one nonempty per-F R-family count without a joint quotient."""
        if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
            raise ScalarCoverageRejected(
                "braiding C8 requires a resolved solution-domain input")
        if resolved_input.c8_replay_readiness != DOMAIN.READY:
            raise ScalarCoverageRejected(
                "braiding C8 cannot use nonterminal child dispositions")
        input_document = resolved_input.document
        input_body = input_document["body"]
        candidate_reference_in_input = input_body[
            "coverage_certificate_candidate"]
        if candidate_reference_in_input["artifact_schema"] != self.CANDIDATE_SCHEMA:
            raise ScalarCoverageRejected(
                "solution-domain input selected another coverage profile")
        candidate_raw = resolved_input.artifact_bytes(
            candidate_reference_in_input["artifact_id"])
        candidate = self.loads_candidate(candidate_raw)
        if self.candidate_reference(candidate) != candidate_reference_in_input:
            raise ScalarCoverageRejected(
                "resolved braiding coverage candidate differs from the C8 input")

        request_raw = resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"])
        bundle_raw = resolved_input.artifact_bytes(
            input_body["solver_proposal_bundle"]["artifact_id"])
        try:
            request = CONTRACT.loads_exact_document(request_raw)
            bundle = CONTRACT.loads_exact_document(
                bundle_raw, linked_request=request)
        except (TypeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                "resolved braiding request or bundle is invalid") from exc
        candidate_body = candidate["body"]
        request_body = request["body"]
        if (
                candidate_body["solver_request"] !=
                CONTRACT.document_reference(request) or
                candidate_body["exact_coordinate_domain"] !=
                request_body["exact_coordinate_domain"] or
                candidate_body["presentation_profile"] !=
                request_body["presentation_profile"] or
                candidate_body["member_proposition_profile"] !=
                request_body["target_profile"] or
                input_body["member_proposition_profile"] !=
                self.MEMBER_PROPOSITION_PROFILE):
            raise ScalarCoverageRejected(
                "braiding coverage differs from the declared solver proposition")
        bundle_proposals = {
            row["proposal_artifact"]["artifact_id"]: row["proposal_artifact"]
            for row in bundle["body"]["proposals"]}
        candidate_proposals = {
            row["proposal_artifact"]["artifact_id"]: row["proposal_artifact"]
            for row in candidate_body["proposal_bindings"]}
        if candidate_proposals != bundle_proposals:
            raise ScalarCoverageRejected(
                "braiding coverage proposal set differs from the lossless bundle")
        if any(
                row["outcome"] != "PROVED"
                for row in input_body["proposal_dispositions"]):
            raise ScalarCoverageRejected(
                "every counted R point requires a positive braided-child receipt")

        parent_reference = candidate_body["fusion_parent_subject"]
        parent_receipt_reference = candidate_body["fusion_parent_receipt"]
        parent_raw = resolved_input.artifact_bytes(parent_reference["artifact_id"])
        parent_receipt_raw = resolved_input.artifact_bytes(
            parent_receipt_reference["artifact_id"])
        try:
            parent_receipt = CONTRACT.loads_exact_document(parent_receipt_raw)
        except (TypeError, ValueError) as exc:
            raise ScalarCoverageRejected(
                "resolved fusion-parent receipt is invalid") from exc
        parent_body = parent_receipt["body"]
        if (
                CONTRACT.document_reference(parent_receipt) !=
                parent_receipt_reference or
                parent_body["subject"] != parent_reference or
                parent_body["proposition_profile"] !=
                self.PARENT_PROPOSITION_PROFILE or
                parent_body["outcome"] != "PROVED"):
            raise ScalarCoverageRejected(
                "braiding C8 fusion-parent dependency changed")
        self.validate_exact_json_bytes(parent_raw, "resolved fusion parent")

        dispositions_by_id = {
            row["proposal_artifact"]["artifact_id"]: row
            for row in input_body["proposal_dispositions"]}
        for proposal_id in candidate_proposals:
            row = dispositions_by_id[proposal_id]
            receipt_raw = resolved_input.artifact_bytes(row["object_receipt_id"])
            child_receipt = CONTRACT.loads_exact_document(receipt_raw)
            child_body = child_receipt["body"]
            if (
                    child_body["verifier_role"] != "dependent_exact" or
                    child_body["proposition_profile"] !=
                    self.MEMBER_PROPOSITION_PROFILE or
                    child_body["parent_receipt_ids"] !=
                    [parent_receipt["receipt_id"]] or
                    child_body["outcome"] != "PROVED"):
                raise ScalarCoverageRejected(
                    "one R child is detached from the exact fusion parent")

        if not isinstance(witness_bytes_by_logical_name, dict):
            raise ScalarCoverageRejected(
                "braiding C8 requires an exact witness byte map")
        witness_rows = candidate_body["witness_artifacts"]
        if set(witness_bytes_by_logical_name) != {
                row["logical_name"] for row in witness_rows}:
            raise ScalarCoverageRejected(
                "resolved braiding witness map differs from the candidate")
        witness_bytes_by_id = {}
        for row in witness_rows:
            raw = witness_bytes_by_logical_name[row["logical_name"]]
            self.validate_exact_json_bytes(raw, "resolved braiding witness")
            reference = row["artifact"]
            if CONTRACT.artifact_reference(
                    reference["artifact_id"], reference["artifact_schema"], raw,
                    media_type=reference["media_type"]) != reference:
                raise ScalarCoverageRejected(
                    "resolved braiding witness bytes differ from their artifact")
            witness_bytes_by_id[reference["artifact_id"]] = raw

        proposal_raw_in_order = [
            resolved_input.artifact_bytes(
                row["proposal_artifact"]["artifact_id"])
            for row in candidate_body["proposal_bindings"]]
        (implementation, implementation_raw, implementation_reference,
         component_closure, implementation_snapshot) = self._implementation_snapshot()
        scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
            environment, registry_raw=implementation_snapshot[
                "prototype/theory_boundary_registry.json"])
        try:
            runtime = RUNTIME.observe(
                scientific_environment,
                observation_context=(
                    "scalar_braiding_solution_family_coverage_replay_process"),
                operational_timeout_seconds=None,
                repo=_REPO)
        except (OSError, ValueError) as exc:
            raise ScalarCoverageUnavailable(
                "the pinned exact braiding C8 runtime could not be attested") from exc
        runtime_reference, runtime_raw = _runtime_reference(runtime)
        kernel = self._run_kernel(
            parent_raw, candidate_raw, proposal_raw_in_order,
            witness_bytes_by_logical_name, runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        self.validate_kernel(
            kernel, candidate_body["coverage_route"])
        kernel_reference, kernel_raw = self._kernel_reference(kernel)

        input_raw = CI.canonical_bytes(input_document)
        input_reference = CONTRACT.artifact_reference(
            input_document["input_id"], DOMAIN.SCHEMA, input_raw)
        binding_evidence = [
            input_reference,
            input_body["solver_request"],
            input_body["solver_proposal_bundle"],
            input_body["frozen_positive_family"],
            candidate_reference_in_input,
            parent_reference,
            parent_receipt_reference,
            *[row["proposal_artifact"]
              for row in input_body["proposal_dispositions"]],
            *[row["object_receipt"]
              for row in input_body["proposal_dispositions"]],
        ]
        unique_binding = {}
        for reference in binding_evidence:
            artifact_id = reference["artifact_id"]
            prior = unique_binding.get(artifact_id)
            if prior is not None and prior != reference:
                raise ScalarCoverageRejected(
                    "braiding C8 binding has an unequal identity collision")
            unique_binding[artifact_id] = reference
        binding_evidence = sorted(
            unique_binding.values(),
            key=lambda reference: reference["artifact_id"])
        c8_evidence = sorted(
            [kernel_reference, *[row["artifact"] for row in witness_rows]],
            key=lambda reference: reference["artifact_id"])
        predicate_plan = [
            {
                "predicate_id": "parent_and_child_family_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": (
                    "exact-f-parent-r-bundle-and-dependent-child-binding@v1"),
            },
            {
                "predicate_id": "braiding_solution_family_coverage",
                "cost_class": "C8_set_claims",
                "depends_on": ["parent_and_child_family_binding"],
                "proposition": self.PROPOSITION_PROFILE,
            },
        ]
        execution_trace = [{
            "predicate_id": "parent_and_child_family_binding",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": binding_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "braiding_solution_family_coverage",
                "outcome": kernel["outcome"],
                "evidence_artifacts": c8_evidence,
            })
        parent_receipt_ids = sorted({
            parent_receipt["receipt_id"],
            *[row["object_receipt_id"]
              for row in input_body["proposal_dispositions"]],
        })
        receipt = RECEIPT.build_set_certificate_receipt(
            verification_scope="declared_solution_family",
            subject=input_reference,
            proposition_profile=self.PROPOSITION_PROFILE,
            verification_route_profile=self.VERIFICATION_ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=parent_receipt_ids,
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=True)

        return ReceiptEvidence(
            receipt,
            ((key, resolved_input.artifact_bytes(key)) for key in resolved_input.artifact_ids),
            witness_bytes_by_id.items(),
            [(input_reference["artifact_id"], input_raw),
             (runtime_reference["artifact_id"], runtime_raw),
             (implementation_reference["artifact_id"], implementation_raw),
             (kernel_reference["artifact_id"], kernel_raw)],
            ((row["artifact"]["artifact_id"], implementation_snapshot[row["logical_name"]])
             for row in implementation["body"]["components"]))

    def execute_empty_locus(self,
            request_or_resolved_input, bundle=None, parent_execution=None,
            candidate=None, *, witness_bytes_by_logical_name, environment=None):
        """Replay exact absence of every scalar R child over one proved F parent.

        This endpoint deliberately has no frozen positive-family input.  An empty
        locus is a C8 theorem over the complete hexagon coordinate domain, not a
        degenerate instance of a nonempty family and not a quotient claim.
        """
        resolved_empty_input = (
            request_or_resolved_input
            if isinstance(
                request_or_resolved_input,
                DOMAIN.ResolvedSolutionDomainInput)
            else None)
        if resolved_empty_input is not None:
            if bundle is not None or parent_execution is not None or candidate is not None:
                raise ScalarCoverageRejected(
                    "resolved empty-domain replay forbids parallel legacy inputs")
            empty_input = resolved_empty_input.document
            DOMAIN.validate_empty_solution_domain_input(empty_input)
            empty_body = empty_input["body"]
            try:
                request = CONTRACT.loads_exact_document(
                    resolved_empty_input.artifact_bytes(
                        empty_body["solver_request"]["artifact_id"]))
                bundle = CONTRACT.loads_exact_document(
                    resolved_empty_input.artifact_bytes(
                        empty_body["solver_proposal_bundle"]["artifact_id"]),
                    linked_request=request)
                candidate_raw = resolved_empty_input.artifact_bytes(
                    empty_body["coverage_certificate_candidate"]["artifact_id"])
                candidate = self.loads_candidate(
                    candidate_raw)
                parent_reference = empty_body["fusion_parent_subject"]
                parent_raw = resolved_empty_input.artifact_bytes(
                    parent_reference["artifact_id"])
                parent_receipt_reference = empty_body["fusion_parent_receipt"]
                parent_receipt_raw = resolved_empty_input.artifact_bytes(
                    parent_receipt_reference["artifact_id"])
                parent_receipt = CONTRACT.loads_exact_document(parent_receipt_raw)
            except (KeyError, TypeError, ValueError) as exc:
                raise ScalarCoverageRejected(
                    "resolved empty-domain input is not exactly closed") from exc
            input_raw = CI.canonical_bytes(empty_input)
            subject_reference = CONTRACT.artifact_reference(
                empty_input["input_id"], DOMAIN.EMPTY_SCHEMA, input_raw)
            compatibility_mode = False
        else:
            request = request_or_resolved_input
            try:
                (
                    parent_receipt, parent_receipt_reference, _parent_receipt_raw,
                    parent_reference, parent_raw,
                ) = CHILD._validate_parent_execution(parent_execution)
            except (TypeError, ValueError, KeyError) as exc:
                raise ScalarCoverageRejected(
                    "empty R-locus replay requires a positive fusion-parent execution") \
                    from exc
            try:
                COMPLETION.validate_request(request)
                COMPLETION.validate_bundle(bundle, request)
                self.validate_candidate(candidate)
            except (TypeError, ValueError, KeyError) as exc:
                raise ScalarCoverageRejected(
                    "empty R-locus request, bundle, or candidate is invalid") from exc
            candidate_raw = CI.canonical_bytes(candidate)
            empty_input = None
            input_raw = None
            subject_reference = None
            compatibility_mode = True
        expected_query = (
            "propose_empty_domain_certificate" if compatibility_mode else
            "enumerate_declared_finite_solution_domain")
        request_body, expected_parent_receipt_reference = (
            self._validated_parent_request(
                request, parent_reference, parent_receipt, expected_query))
        candidate_body = candidate["body"]
        candidate_ref = self.candidate_reference(candidate)
        request_raw = CI.canonical_bytes(request)
        request_ref = CONTRACT.document_reference(request)
        bundle_raw = CI.canonical_bytes(bundle)
        bundle_ref = CONTRACT.artifact_reference(
            bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA, bundle_raw)
        expected_certificates = ([{
            "certificate_kind": "empty_locus", "artifact": candidate_ref,
            "scientific_authority": False,
        }] if compatibility_mode else [])
        if (
                request_body["query_kind"] != expected_query or
                bundle["body"]["proposals"] or
                bundle["body"]["certificate_candidates"] !=
                expected_certificates or
                bundle["body"]["execution_outcome"] != "COMPLETED" or
                bundle["body"]["materialization_accounting"][
                    "all_raw_candidate_dispositions_accounted"] is not True or
                candidate_body["solver_request"] != request_ref or
                candidate_body["fusion_parent_subject"] != parent_reference or
                candidate_body["fusion_parent_receipt"] !=
                expected_parent_receipt_reference or
                candidate_body["exact_coordinate_domain"] != parent_reference or
                candidate_body["coverage_route"] !=
                "replayed_hexagon_empty_witness" or
                candidate_body["proposal_bindings"]):
            raise ScalarCoverageRejected(
                "empty R-locus bindings do not close one exact parent domain")
        if not compatibility_mode and (
                empty_body["coverage_candidate_binding"] !=
                    DOMAIN.POST_ARCHIVE_CANDIDATE or
                empty_body["solver_request"] != request_ref or
                empty_body["solver_proposal_bundle"] != bundle_ref or
                empty_body["coverage_certificate_candidate"] != candidate_ref or
                empty_body["fusion_parent_subject"] != parent_reference or
                empty_body["fusion_parent_receipt"] != parent_receipt_reference):
            raise ScalarCoverageRejected(
                "post-archive empty-domain manifest changed one exact dependency")

        if not isinstance(witness_bytes_by_logical_name, dict):
            raise ScalarCoverageRejected(
                "empty R-locus replay requires an exact witness byte map")
        witness_rows = candidate_body["witness_artifacts"]
        if set(witness_bytes_by_logical_name) != {
                row["logical_name"] for row in witness_rows}:
            raise ScalarCoverageRejected(
                "empty R-locus witness map differs from the candidate")
        witness_bytes_by_id = {}
        for row in witness_rows:
            raw = witness_bytes_by_logical_name[row["logical_name"]]
            self.validate_exact_json_bytes(raw, "resolved empty R-locus witness")
            reference = row["artifact"]
            if CONTRACT.artifact_reference(
                    reference["artifact_id"], reference["artifact_schema"], raw,
                    media_type=reference["media_type"]) != reference:
                raise ScalarCoverageRejected(
                    "empty R-locus witness bytes differ from their artifact")
            witness_bytes_by_id[reference["artifact_id"]] = raw

        (implementation, implementation_raw, implementation_reference,
         component_closure, implementation_snapshot) = self._implementation_snapshot()
        scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
            environment, registry_raw=implementation_snapshot[
                "prototype/theory_boundary_registry.json"])
        try:
            runtime = RUNTIME.observe(
                scientific_environment,
                observation_context=(
                    "scalar_braiding_solution_family_coverage_replay_process"),
                operational_timeout_seconds=None,
                repo=_REPO)
        except (OSError, ValueError) as exc:
            raise ScalarCoverageUnavailable(
                "the pinned exact empty R-locus runtime could not be attested") \
                from exc
        runtime_reference, runtime_raw = _runtime_reference(runtime)
        kernel = self._run_kernel(
            parent_raw, candidate_raw, [], witness_bytes_by_logical_name, runtime,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment)
        self.validate_kernel(
            kernel, "replayed_hexagon_empty_witness")
        kernel_reference, kernel_raw = self._kernel_reference(kernel)

        binding_evidence = sorted(
            ([subject_reference] if subject_reference is not None else []) + [
                request_ref, bundle_ref, candidate_ref, parent_reference,
                parent_receipt_reference,
            ],
            key=lambda reference: reference["artifact_id"])
        c8_evidence = sorted(
            [kernel_reference, *[row["artifact"] for row in witness_rows]],
            key=lambda reference: reference["artifact_id"])
        predicate_plan = [
            {
                "predicate_id": "empty_domain_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": (
                    "exact-f-parent-empty-query-bundle-and-witness-binding@v1"),
            },
            {
                "predicate_id": "braiding_empty_locus",
                "cost_class": "C8_set_claims",
                "depends_on": ["empty_domain_binding"],
                "proposition": self.EMPTY_PROPOSITION_PROFILE,
            },
        ]
        execution_trace = [{
            "predicate_id": "empty_domain_binding",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": binding_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "braiding_empty_locus",
                "outcome": kernel["outcome"],
                "evidence_artifacts": c8_evidence,
            })
        receipt = RECEIPT.build_set_certificate_receipt(
            verification_scope="declared_empty_locus",
            subject=bundle_ref if compatibility_mode else subject_reference,
            proposition_profile=self.EMPTY_PROPOSITION_PROFILE,
            verification_route_profile=self.EMPTY_VERIFICATION_ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=[parent_receipt["receipt_id"]],
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=True)

        parent = parent_execution if compatibility_mode else resolved_empty_input
        return ReceiptEvidence(
            receipt,
            ((key, parent.artifact_bytes(key)) for key in parent.artifact_ids),
            [] if compatibility_mode else [(subject_reference["artifact_id"], input_raw)],
            ((reference["artifact_id"], raw) for reference, raw in (
                (request_ref, request_raw), (bundle_ref, bundle_raw),
                (candidate_ref, candidate_raw), (runtime_reference, runtime_raw),
                (implementation_reference, implementation_raw), (kernel_reference, kernel_raw))),
            witness_bytes_by_id.items(),
            ((row["artifact"]["artifact_id"], implementation_snapshot[row["logical_name"]])
             for row in implementation["body"]["components"]))


FUSION = _FusionCoverage()
BRAIDING = _BraidingCoverage()
