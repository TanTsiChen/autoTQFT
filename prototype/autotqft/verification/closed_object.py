"""Exact primary and parent-dependent proofs for complete ``spec@v3`` data.

Scalar and genuine-multiplicity consumers share complete proof validation,
receipt assembly and recorded evidence. Primary-only entrypoints stay primary;
a dependent reader checks its full NF parent without repeating C4.
The selected complete rational/pointed-phase scalar route uses Python exact arithmetic;
other scalar and matrix inputs retain native kernels. Neither selects unknown
coordinates or invokes a solver.
"""

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import scalar as SCALAR
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.backends import julia_process as PROCESS


KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
COEFFICIENT_COORDINATES_SCHEMA = "coefficient-home-coordinates@v1"
KERNEL_SCOPE = (
    "one_frozen_closed_presentation_only_no_solver_no_set_claim")
IMPLEMENTATION_SCHEMA = (
    "scientific-closed-object-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_primary_closed_object_no_solver_no_set_no_writer")

CHILD_ROUTE = (
    "shared-process-local-batch-parent-dependent-scalar-or-matrix-hexagon@v1")
CHILD_KERNEL_SCHEMA = "scientific-braided-child-kernel@v1-candidate"
CHILD_KERNEL_SCOPE = (
    "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay")
CHILD_PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"
CHILD_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
CHILD_VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1")

_PROTOTYPE = Path(__file__).resolve().parents[2]
_REPO = _PROTOTYPE.parent

PROPOSITION_PROFILES = {
    "fusion_category": "fusion-category-validity@v1",
    "braided_fusion_category": "braided-fusion-category-validity@v1",
}
_COMPONENT_FILES = (
    "prototype/autotqft/verification/closed_object.py",
    "prototype/autotqft/evidence/files.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/theory_boundary_registry.json",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_local_verification_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_JULIA_SNAPSHOT_FILES = (
    "prototype/jl/scientific_local_verification_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
SCALAR_PYTHON_FILES = (
    "prototype/autotqft/verification/scalar.py",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/autotqft/evidence/category_contract.py",
    "prototype/autotqft/verification/based_ring.py",
    "prototype/autotqft/backends/exact_algebraic.py",
)
_IMPLEMENTATION_PROFILES = {
    False: "exact-spec-v3-scalar-or-multiplicity-closed-object@v1",
    True: "exact-spec-v3-scalar-braided-closed-object@v1",
}
BATCH_SCHEMA = (
    "scientific-local-verification-batch-kernel@v1-candidate")
BATCH_SCOPE = (
    "one_immutable_batch_one_process_item_scoped_exact_local_verification")
CAMPAIGN_BATCH_SCHEMA = (
    "scientific-local-verification-campaign-batch@v1-candidate")
CAMPAIGN_BATCH_SCOPE = (
    "one_immutable_batch_in_one_bound_persistent_exact_worker")
BATCH_FALSE_FIELDS = (
    "unknown_coordinates_selected", "solver_invoked",
    "heuristic_pruning_used", "solution_family_exhaustion_computed",
    "equivalence_computed", "category_identity_computed", "writer_invoked",
)
BATCH_DIAGNOSTIC_FIELDS = {
    "kernel_process_launch_attempt_count", "kernel_process_started_count",
    "runtime_attestation_observation_count",
    "kernel_runtime_binding_validation_count",
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
    "shared_process_local_batch", "fresh_process_per_item",
    "independent_replay_shared", "validated_kernel_result_completed",
}
SCIENTIFIC_COUNTER_FIELDS = (
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
)
CAMPAIGN_BOOLEAN_DIAGNOSTICS = {
    "worker_runtime_binding_consumed": True,
    "shared_process_campaign_worker": True,
    "fresh_process_per_batch": False,
    "independent_replay_shared": False,
    "validated_campaign_result_completed": True,
}
BATCH_EVALUATION_FIELDS = {
    "based_ring_c1_evaluated", "fusion_c4_evaluated",
    "braided_c5_evaluated",
}


BATCH_IMPLEMENTATION_SCHEMA = "scientific-local-verification-batch-implementation@v1-candidate"
BATCH_IMPLEMENTATION_AUTHORITY = (
    "candidate_shared_process_local_batch_c1_exact_n_reuse_only_no_"
    "independence_no_set_no_writer")
CAMPAIGN_COMMAND_SCHEMA = (
    "scientific-local-verification-campaign-command@v1-candidate")


CAMPAIGN_IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-campaign-implementation@v1-candidate")


CAMPAIGN_IMPLEMENTATION_AUTHORITY = (
    "candidate_persistent_process_local_exact_batch_worker_no_independence_"
    "no_set_no_identity_no_writer")


BATCH_PRIMARY_ROUTES = {
    "scalar@v1": "shared-process-local-batch-exact-scalar-closed-object@v1",
    "multiplicity@v2": "shared-process-local-batch-exact-matrix-closed-object@v1",
    "UNKNOWN": "shared-process-local-batch-exact-closed-object-input-contract@v1",
}
_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}


class ClosedObjectRejected(ValueError):
    """The frozen subject, kernel, or typed receipt contract failed."""


class BatchProtocolRejected(ClosedObjectRejected):
    """One shared-kernel invariant failed; no sibling proof may be retained."""


class ClosedObjectUnavailable(RuntimeError):
    """The pinned exact environment could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _component_binding(relative, digest, *, namespace="closed-object"):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-" + namespace + "-component@v1", relative, digest]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or
                relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = (
        "application/json" if suffix == "json" else "text/plain")
    return (
        namespace + "-component-sha256-" + logical_digest,
        artifact_schema, media_type)


def component_reference(relative, raw, *, batch=False):
    """Bind one actual source using the recorded ordinary or batch namespace."""
    identity, schema, media = _component_binding(relative, _sha256(raw), namespace=(
        "local-verification-batch" if batch else "closed-object"))
    return REFERENCE.build(identity, schema, raw, media_type=media)


def _implementation_snapshot(*, scalar_only=False, python_exact=False):
    raw_by_file = {}
    rows = []
    files = [*_COMPONENT_FILES, *(SCALAR_PYTHON_FILES if scalar_only or python_exact else ())]
    for relative in files:
        raw = (_REPO / relative).read_bytes()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": component_reference(relative, raw),
        })
    return (*implementation_document(rows, _IMPLEMENTATION_PROFILES[scalar_only]), raw_by_file)


def implementation_document(rows, profile="exact-spec-v3-scalar-or-multiplicity-closed-object@v1"):
    """Assemble the existing exact-verifier implementation records in one owner.

    Profiles retain their distinct primary/dependent and process semantics.
    This only binds supplied source rows; it neither chooses a verifier nor
    compares a saved implementation with today's code. Historical batch bytes
    remain readable without reviving the retired one-shot executor.
    """
    body = {field: False for field in (
        "unknown_coordinates_selected", "solver_invoked", "solution_family_exhaustion_authority",
        "equivalence_authority", "global_quotient_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority")}
    if profile in _IMPLEMENTATION_PROFILES.values():
        namespace, schema = "closed-object", IMPLEMENTATION_SCHEMA
        body["authority"] = IMPLEMENTATION_AUTHORITY
    elif profile == "exact-parent-bound-scalar-or-matrix-braided-child@v1":
        namespace, schema = "braided-child", "scientific-braided-child-implementation@v1-candidate"
        body.update(authority="candidate_parent_dependent_exact_braided_child_no_solver_no_writer",
                    positive_fusion_parent_receipt_consumed=True, fusion_validity_recomputed=False)
    elif profile == "exact-local-primary-batch@v1":
        namespace, schema = "local-verification-batch", BATCH_IMPLEMENTATION_SCHEMA
        body.update(authority=BATCH_IMPLEMENTATION_AUTHORITY,
            execution_mode="primary",
            one_implementation_snapshot_per_batch=True, one_runtime_observation_per_batch=True,
            one_julia_kernel_process_per_batch=True, shared_process_local_batch=True,
            fresh_process_per_item=False, independent_replay_shared=False,
            exact_n_domain_based_ring_reuse_only=True,
            complete_f_coordinates_checked_per_c1_positive_presentation=True,
            rigidity_checked_per_coordinate_complete_presentation=True,
            all_associator_determinants_checked_per_rigid_presentation=True,
            all_pentagons_checked_after_positive_earlier_predicates=True,
            parent_nf_binding_checked_per_contract_eligible_child=False,
            complete_r_and_nondegeneracy_checked_per_parent_bound_child=False,
            all_hexagons_checked_after_positive_earlier_predicates=False)
    elif profile == "exact-local-c1-c4-c5-persistent-worker@v1":
        namespace, schema = "local-verification-campaign", CAMPAIGN_IMPLEMENTATION_SCHEMA
        body = {
            "authority": CAMPAIGN_IMPLEMENTATION_AUTHORITY,
            "execution_modes": ["primary", "braided_child"],
            "worker_protocol": CAMPAIGN_COMMAND_SCHEMA,
            "one_implementation_snapshot_per_worker": True,
            "runtime_observations_per_worker": 1,
            "one_runtime_observation_per_verifier_context": False,
            "one_julia_process_per_worker": True,
            "multiple_separately_bound_immutable_batches": True,
            "fresh_process_per_batch": False,
            "exact_n_domain_reuse_across_batches": False,
            "complete_f_coordinates_checked_per_eligible_presentation": True,
            "all_pentagons_checked_per_eligible_presentation": True,
            "parent_nf_binding_checked_per_child": True,
            "complete_r_and_both_hexagons_checked_per_eligible_child": True,
            "unexpected_backend_failure_poisons_worker": True,
            "untrusted_proposer_process_shared": False,
            "independent_replay_shared": False,
            "equivalence_shared": False,
            "admission_shared": False,
            "release_shared": False,
            "writer_shared": False,
            "product_shared": False,
        }
    else:
        raise ClosedObjectRejected("unknown exact-verifier implementation profile")
    rows = sorted(rows, key=lambda row: row["logical_name"])
    body.update(implementation_profile=profile, components=rows)
    implementation_id = namespace + "-implementation-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-" + namespace + "-implementation@v1", body]))
    document = {
        "schema": schema,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        implementation_id, schema, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda item: item["artifact_id"])
    return document, raw, reference, closure


def loads_recorded_implementation(raw, *, scalar_only=None, dependent=False):
    """Check the recorded contract, not a fingerprint of today's source files."""
    document = CI.loads_canonical_document(raw, "closed-object implementation")
    body = document.get("body", {})
    profiles = (("exact-parent-bound-scalar-or-matrix-braided-child@v1",
                 "exact-local-c1-c4-c5-persistent-worker@v1") if dependent else
                (*_IMPLEMENTATION_PROFILES.values(), "exact-local-primary-batch@v1",
                 "exact-local-c1-c4-c5-persistent-worker@v1"))
    if not isinstance(body, dict) or body.get("implementation_profile") not in profiles:
        raise ClosedObjectRejected("retained implementation profile is unknown")
    observed_scalar = body["implementation_profile"] == _IMPLEMENTATION_PROFILES[True]
    batch = body["implementation_profile"] == "exact-local-primary-batch@v1"
    campaign = body["implementation_profile"] == "exact-local-c1-c4-c5-persistent-worker@v1"
    namespace = ("local-verification-campaign" if campaign else
                 "local-verification-batch" if batch else
                 "braided-child" if dependent else "closed-object")
    if scalar_only is not None and (type(scalar_only) is not bool or scalar_only != observed_scalar):
        raise ClosedObjectRejected("retained implementation uses a different verifier profile")
    rows = body.get("components")
    if not isinstance(rows, list) or not rows:
        raise ClosedObjectRejected("retained implementation has no component closure")
    names, identities = set(), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"logical_name", "artifact"}:
            raise ClosedObjectRejected("retained implementation component is malformed")
        name = row["logical_name"]
        if (not isinstance(name, str) or not name or name in names or
                PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or
                PurePosixPath(name).as_posix() != name or "\\" in name):
            raise ClosedObjectRejected("retained implementation logical name is invalid")
        reference = REFERENCE.validate(row["artifact"])
        if (reference["artifact_id"] in identities or
                (reference["artifact_id"], reference["artifact_schema"], reference["media_type"]) !=
                _component_binding(name, reference["sha256"], namespace=namespace)):
            raise ClosedObjectRejected("retained implementation component binding changed")
        names.add(name)
        identities.add(reference["artifact_id"])
    expected = implementation_document(rows, body["implementation_profile"])
    if expected[1] != raw:
        raise ClosedObjectRejected("retained implementation contract changed")
    return document


def implementation_failure(profile, detail):
    """An operational failure is a typed kernel non-proof, never a refutation."""
    return _kernel_result(profile, "IMPLEMENTATION_FAILURE", detail,
                          contract={"outcome": "IMPLEMENTATION_FAILURE", "detail": detail})


def _kernel_result(profile, outcome, detail, *, contract, indexing="UNKNOWN",
                   fusion=None, braided=None):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "categorical_profile": profile,
        "indexing": indexing,
        "contract": contract,
        "fusion": fusion,
        "braided": braided,
        "outcome": outcome,
        "detail": detail,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(
        subject_raw, categorical_profile, *,
        implementation_snapshot, environment, scalar_only=False,
        coefficient_home_raw=None, python_input=None):
    if python_input is not None:
        if (scalar_only and categorical_profile != "braided_fusion_category" or
                not scalar_only and categorical_profile != "fusion_category"):
            raise ClosedObjectRejected("Python scalar arithmetic has the wrong profile")
        runtime = RUNTIME.observe(environment, repo=_REPO, python_exact=True)
        try:
            if categorical_profile == "fusion_category":
                f_result, r_result = SCALAR.check(python_input), None
            else:
                f_result, r_result = SCALAR.check_stages(python_input)
        except MemoryError:
            raise
        except Exception:
            return implementation_failure(categorical_profile, "the Python scalar predicates did not close"), runtime
        fusion = {"outcome": f_result["outcome"], "detail": (
            "all pentagon equations hold" if f_result["outcome"] == "PROVED" else f_result["detail"])}
        braided = None if r_result is None else {"outcome": r_result["outcome"], "detail": (
            "both hexagon equations hold" if r_result["outcome"] == "PROVED" else r_result["detail"])}
        last = fusion if braided is None else braided
        detail = ("the supplied complete presentation satisfies the exact fusion-category proposition"
                  if categorical_profile == "fusion_category" and last["outcome"] == "PROVED"
                  else last["detail"])
        return _kernel_result(categorical_profile, last["outcome"], detail,
            indexing="scalar@v1", contract={"outcome": "PROVED", "detail":
                "exact spec@v3 bytes, indexing, and coefficient domains loaded"},
            fusion=fusion, braided=braided), runtime
    try:
        resolved = PROCESS.resolve_configured_julia_process(environment, repo=_REPO)
    except ValueError as exc:
        raise ClosedObjectUnavailable("the configured exact closed-object runtime is unavailable") from exc
    files = {
        "subject.spec.json": subject_raw,
        **{"jl/" + relative.removeprefix("prototype/jl/"): implementation_snapshot[relative]
           for relative in _JULIA_SNAPSHOT_FILES},
    }
    if coefficient_home_raw is not None:
        files["coefficient-coordinates.json"] = coefficient_home_raw
    with PROCESS.staged_julia_inputs(files, prefix="autotqft-closed-object-") as temporary:
        subject_path = os.path.join(temporary, "subject.spec.json")
        runtime_path = os.path.join(temporary, "runtime-observation.json")
        output_path = os.path.join(temporary, "closed-object-kernel.json")
        driver = os.path.join(temporary, "jl", "scientific_local_verification_driver.jl")
        arithmetic_args = ([os.path.join(temporary, "coefficient-coordinates.json")]
                           if coefficient_home_raw is not None else [])
        try:
            completed = subprocess.run(
                resolved.command(
                    driver,
                    "scalar" if scalar_only else "single",
                    subject_path,
                    categorical_profile,
                    runtime_path,
                    output_path,
                    *arithmetic_args,
                ),
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                # Science is read only from the exact output-file protocol;
                # structured equation progress stays verdict-inert on the
                # caller's inherited stderr transcript.
                stderr=None,
            )
        except OSError as exc:
            raise ClosedObjectUnavailable("the exact closed-object process could not start") from exc
        try:
            runtime = RUNTIME.observe(environment, repo=_REPO,
                native_observation=CI.loads_exact_json(Path(runtime_path).read_text(encoding="utf-8")))
        except (OSError, UnicodeError, TypeError, ValueError) as exc:
            raise ClosedObjectUnavailable("the executing closed-object runtime was not observed") from exc
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return implementation_failure(
                categorical_profile,
                "the exact closed-object process did not emit a result"), runtime
        try:
            raw = Path(output_path).read_bytes()
            return CI.loads_exact_json(raw.decode("utf-8")), runtime
        except (OSError, UnicodeError, ValueError):
            return implementation_failure(
                categorical_profile,
                "the exact closed-object result was not exact JSON"), runtime


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ClosedObjectRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ClosedObjectRejected(label + " kernel detail is absent")


def validate_closed_object_kernel(kernel, categorical_profile, *, scalar_only=False):
    """Check the complete stage trace, profile and absence of extra authority."""
    if categorical_profile not in PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if scalar_only and categorical_profile != "braided_fusion_category":
        raise ClosedObjectRejected("scalar-only kernel requires the braided profile")
    required = {
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "solution_family_exhaustion_computed",
        "equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ClosedObjectRejected("closed-object kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ClosedObjectRejected("closed-object kernel scope changed")
    if kernel["categorical_profile"] != categorical_profile:
        raise ClosedObjectRejected("closed-object kernel profile changed")
    if kernel["indexing"] not in {
            "scalar@v1", "multiplicity@v2", "UNKNOWN"}:
        raise ClosedObjectRejected("closed-object kernel indexing changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected("closed-object kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ClosedObjectRejected("closed-object kernel detail is absent")
    for key in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "solution_family_exhaustion_computed",
            "equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked"):
        if kernel[key] is not False:
            raise ClosedObjectRejected(
                "closed-object kernel crossed its authority at " + key)
    _validate_stage(kernel["contract"], "contract")
    contract_outcome = kernel["contract"]["outcome"]
    if contract_outcome != "PROVED":
        if (kernel["fusion"] is not None or kernel["braided"] is not None or
                kernel["outcome"] != contract_outcome or
                (scalar_only and kernel["indexing"] != "UNKNOWN")):
            raise ClosedObjectRejected(
                "closed-object kernel continued after contract failure")
        return kernel
    if kernel["indexing"] == "UNKNOWN" or kernel["fusion"] is None:
        raise ClosedObjectRejected(
            "closed-object kernel omitted its fusion predicate")
    if scalar_only and kernel["indexing"] != "scalar@v1":
        raise ClosedObjectRejected("scalar-only kernel changed its indexing")
    _validate_stage(kernel["fusion"], "fusion")
    fusion_outcome = kernel["fusion"]["outcome"]
    if fusion_outcome != "PROVED":
        if (kernel["braided"] is not None or
                kernel["outcome"] != fusion_outcome):
            raise ClosedObjectRejected(
                "closed-object kernel continued after fusion failure")
        return kernel
    if categorical_profile == "fusion_category":
        if kernel["braided"] is not None or kernel["outcome"] != "PROVED":
            raise ClosedObjectRejected(
                "fusion-only object kernel crossed into braiding")
        return kernel
    if kernel["braided"] is None:
        raise ClosedObjectRejected(
            "braided object kernel omitted its child predicate")
    _validate_stage(kernel["braided"], "braided")
    if kernel["outcome"] != kernel["braided"]["outcome"]:
        raise ClosedObjectRejected(
            "closed-object outcome differs from its braided predicate")
    return kernel


def validate_kernel_batch(
        document, mode, subject_bindings, categorical_profile, *,
        parent_sha256=None, parent_receipt_sha256=None,
        persistent_worker=False, child_validator=None):
    """Check the actual one-shot or persistent output without converting it.

    Digests bind all ordered occurrences without requiring unrelated subject
    bytes when reopening one result. The live producer supplies hashes of its
    actual inputs; a retained reader joins its own subject and exact kernel.
    A shared protocol failure raises before any sibling proof can be retained.
    The dependent caller supplies its existing child-stage validator.
    """
    if (type(persistent_worker) is not bool or
            mode not in {"primary", "braided_child"}):
        raise ClosedObjectRejected(
            "local-verification batch transport or mode is invalid")
    if mode == "braided_child" and child_validator is None:
        raise ClosedObjectRejected("dependent batch requires its qualified child validator")
    if (not subject_bindings or any(
            not isinstance(identity, str) or not identity or
            not isinstance(digest, str) or len(digest) != 64 or
            any(c not in "0123456789abcdef" for c in digest)
            for identity, digest in subject_bindings) or
            len({identity for identity, _ in subject_bindings}) != len(subject_bindings)):
        raise ClosedObjectRejected("batch subject bindings are empty, repeated or malformed")
    required = {
        "schema", "scope", "mode", "item_ids", "item_count",
        "result_count", "results", "parent_sha256",
        "parent_receipt_sha256", "diagnostics", *BATCH_FALSE_FIELDS,
    }
    if not isinstance(document, dict) or set(document) != required:
        raise ClosedObjectRejected(
            "local-verification batch kernel fields changed")
    expected_ids = [identity for identity, _digest in subject_bindings]
    if (
            document["schema"] != (
                CAMPAIGN_BATCH_SCHEMA if persistent_worker else BATCH_SCHEMA) or
            document["scope"] != (
                CAMPAIGN_BATCH_SCOPE if persistent_worker else BATCH_SCOPE) or
            document["mode"] != mode or
            document["item_ids"] != expected_ids or
            type(document["item_count"]) is not int or
            type(document["result_count"]) is not int or
            document["item_count"] != len(subject_bindings) or
            document["result_count"] != len(subject_bindings) or
            not isinstance(document["results"], list) or
            len(document["results"]) != len(subject_bindings) or
            any(document[field] is not False
                for field in BATCH_FALSE_FIELDS)):
        raise ClosedObjectRejected(
            "local-verification batch accounting or authority changed")
    diagnostics = document["diagnostics"]
    if persistent_worker:
        if (
                not isinstance(diagnostics, dict) or
                set(diagnostics) != set(SCIENTIFIC_COUNTER_FIELDS) | set(
                    CAMPAIGN_BOOLEAN_DIAGNOSTICS) or
                any(diagnostics[field] is not expected
                    for field, expected in CAMPAIGN_BOOLEAN_DIAGNOSTICS.items())):
            raise ClosedObjectRejected(
                "persistent worker batch scope or topology changed")
        integer_fields = SCIENTIFIC_COUNTER_FIELDS
        completed = True
    else:
        integer_fields = BATCH_DIAGNOSTIC_FIELDS - {
            "shared_process_local_batch", "fresh_process_per_item",
            "independent_replay_shared", "validated_kernel_result_completed",
        }
        if (
                not isinstance(diagnostics, dict) or
                set(diagnostics) != BATCH_DIAGNOSTIC_FIELDS or
                diagnostics["kernel_process_launch_attempt_count"] not in {0, 1} or
                diagnostics["kernel_process_started_count"] not in {0, 1} or
                diagnostics["kernel_process_started_count"] >
                    diagnostics["kernel_process_launch_attempt_count"] or
                diagnostics["runtime_attestation_observation_count"] != 1 or
                diagnostics["shared_process_local_batch"] is not True or
                diagnostics["fresh_process_per_item"] is not False or
                diagnostics["independent_replay_shared"] is not False or
                not isinstance(
                    diagnostics["validated_kernel_result_completed"], bool)):
            raise ClosedObjectRejected(
                "local-verification batch execution diagnostics changed")
        completed = diagnostics["validated_kernel_result_completed"]
        if completed:
            if (
                    diagnostics["kernel_process_launch_attempt_count"] != 1 or
                    diagnostics["kernel_process_started_count"] != 1 or
                    diagnostics["kernel_runtime_binding_validation_count"] != 1):
                raise ClosedObjectRejected(
                    "completed local batch did not validate runtime exactly once")
        elif diagnostics["kernel_runtime_binding_validation_count"] != 0:
            raise ClosedObjectRejected(
                "failed local batch claimed an authenticated kernel runtime binding")
    if any(
            type(diagnostics[field]) is not int or diagnostics[field] < 0
            for field in integer_fields):
        raise ClosedObjectRejected(
            "local-verification batch diagnostic count is invalid")
    if mode == "primary":
        if (
                document["parent_sha256"] is not None or
                document["parent_receipt_sha256"] is not None or
                diagnostics["parent_load_count"] != 0 or
                diagnostics["exact_n_domain_count"] !=
                    diagnostics["based_ring_evaluation_count"] or
                diagnostics["based_ring_evaluation_count"] > len(subject_bindings) or
                diagnostics["fusion_presentation_evaluation_count"] >
                    len(subject_bindings) or
                diagnostics["braided_presentation_evaluation_count"] >
                    len(subject_bindings)):
            raise ClosedObjectRejected(
                "primary local batch C1/C4/C5 accounting changed")
    elif (
            document["parent_sha256"] != parent_sha256 or
            document["parent_receipt_sha256"] !=
                parent_receipt_sha256 or
            diagnostics["parent_load_count"] != (1 if completed else 0) or
            diagnostics["exact_n_domain_count"] != 0 or
            diagnostics["based_ring_evaluation_count"] != 0 or
            diagnostics["fusion_presentation_evaluation_count"] != 0 or
            diagnostics["braided_presentation_evaluation_count"] >
                len(subject_bindings)):
        raise ClosedObjectRejected(
            "braided-child local batch parent/C5 accounting changed")

    normalized_results = []
    evaluation_counts = {field: 0 for field in BATCH_EVALUATION_FIELDS}
    for (identity, digest), row in zip(subject_bindings, document["results"]):
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "item_id", "subject_sha256", "evaluation", "kernel"} or
                row["item_id"] != identity or
                row["subject_sha256"] != digest):
            raise ClosedObjectRejected(
                "local-verification batch changed an item binding")
        evaluation = row["evaluation"]
        if (
                not isinstance(evaluation, dict) or
                set(evaluation) != BATCH_EVALUATION_FIELDS or
                any(not isinstance(value, bool)
                    for value in evaluation.values())):
            raise BatchProtocolRejected(
                "the shared kernel emitted invalid per-item evaluation "
                "accounting")
        kernel = row["kernel"]
        try:
            if mode == "primary":
                validate_closed_object_kernel(
                    kernel, categorical_profile)
            else:
                child_validator(kernel)
        except (KeyError, TypeError, ValueError):
            # One malformed row violates a protocol invariant of the shared
            # kernel process.  Its exception-safety and state locality are not
            # established, so no sibling PROVED result from that process is
            # retained.
            raise BatchProtocolRejected(
                "the shared kernel emitted an invalid item result")
        if mode == "primary":
            c4 = evaluation["fusion_c4_evaluated"]
            c5 = evaluation["braided_c5_evaluated"]
            flags_match_kernel = (
                (not c4 or (
                    kernel["contract"]["outcome"] == "PROVED" and
                    kernel["fusion"] is not None)) and
                (kernel["fusion"] is None or
                 kernel["fusion"]["outcome"] != "PROVED" or c4) and
                (not c5 or (
                    categorical_profile == "braided_fusion_category" and
                    c4 and kernel["fusion"]["outcome"] == "PROVED" and
                    kernel["braided"] is not None)) and
                ((kernel["braided"] is not None) == c5))
        else:
            c5 = evaluation["braided_c5_evaluated"]
            flags_match_kernel = (
                evaluation["based_ring_c1_evaluated"] is False and
                evaluation["fusion_c4_evaluated"] is False and
                kernel["braided_child_predicate_evaluated"] == c5 and
                ((kernel["braided"] is not None) == c5) and
                (not c5 or (
                    kernel["contract"]["outcome"] == "PROVED" and
                    kernel["parent_binding"]["outcome"] == "PROVED")))
        if not flags_match_kernel:
            raise BatchProtocolRejected(
                "the shared kernel item result and evaluation accounting "
                "disagree")
        for field, value in evaluation.items():
            evaluation_counts[field] += int(value)
        normalized_results.append({
            "item_id": row["item_id"],
            "subject_sha256": row["subject_sha256"],
            "evaluation": CI.copy_exact(evaluation),
            "kernel": kernel,
        })
    if (
            evaluation_counts["based_ring_c1_evaluated"] !=
                diagnostics["based_ring_evaluation_count"] or
            evaluation_counts["fusion_c4_evaluated"] !=
                diagnostics["fusion_presentation_evaluation_count"] or
            evaluation_counts["braided_c5_evaluated"] !=
                diagnostics["braided_presentation_evaluation_count"]):
        raise BatchProtocolRejected(
            "the shared kernel aggregate and per-item evaluation counts "
            "disagree")
    if not completed and (
            any(row["kernel"]["outcome"] != "IMPLEMENTATION_FAILURE"
                or any(row["evaluation"].values()) for row in normalized_results) or
            any(diagnostics[field] != 0 for field in SCIENTIFIC_COUNTER_FIELDS)):
        raise BatchProtocolRejected("unauthenticated batch retained a scientific result")
    normalized = CI.copy_exact(document)
    normalized["results"] = normalized_results
    return normalized


def kernel_reference(kernel):
    """Bind the exact native result bytes shared by single and batch consumers."""
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "closed-object-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return REFERENCE.build(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _route(indexing, *, scalar_only=False, batch=False):
    if batch:
        if scalar_only:
            raise ClosedObjectRejected("local batch is not the narrow scalar kernel")
        return BATCH_PRIMARY_ROUTES[indexing]
    if scalar_only:
        return "exact-scalar-closed-object@v1"
    return {
        "scalar@v1": "exact-scalar-closed-object@v1",
        "multiplicity@v2": "exact-matrix-closed-object@v1",
        "UNKNOWN": "exact-closed-object-input-contract@v1",
    }[indexing]


def plan_and_trace(kernel, kernel_reference, coefficient_reference=None, *, batch_reference=None):
    """Account for every required stage and the first non-proof, without solving."""
    kernel_evidence = [kernel_reference]
    if batch_reference is not None:
        kernel_evidence.append(batch_reference)
        if len({ref["artifact_id"] for ref in kernel_evidence}) != len(kernel_evidence):
            raise ClosedObjectRejected("batch evidence identity repeated")
        kernel_evidence.sort(key=lambda ref: ref["artifact_id"])
    input_evidence = list(kernel_evidence)
    if coefficient_reference is not None:
        input_evidence.append(coefficient_reference)
        input_evidence.sort(key=lambda ref: ref["artifact_id"])
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-spec-v3-contract-and-indexing@v1",
    }]
    if kernel["contract"]["outcome"] != "PROVED":
        return plan, [{
            "predicate_id": "contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": input_evidence,
        }]
    plan.append({
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    })
    if kernel["categorical_profile"] == "braided_fusion_category":
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "exact-braided-fusion-category-validity@v1",
        })
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": input_evidence,
    }, {
        "predicate_id": "fusion_coherence",
        "outcome": kernel["fusion"]["outcome"],
        "evidence_artifacts": kernel_evidence,
    }]
    if kernel["fusion"]["outcome"] != "PROVED":
        return plan, trace
    if kernel["categorical_profile"] == "braided_fusion_category":
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": kernel_evidence,
        })
    return plan, trace


def validate_proof(receipt_raw, kernel_raw, categorical_profile, *, scalar_only=False, batch_raw=None):
    """Join a recorded receipt to its complete exact kernel, without new algebra."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
    reference, expected_raw = kernel_reference(kernel)
    if expected_raw != kernel_raw:
        raise ClosedObjectRejected("retained kernel is not canonical exact JSON")
    body = receipt["body"]
    coordinate_refs = [ref for ref in body["execution_trace"][0]["evidence_artifacts"]
                       if ref["artifact_schema"] == COEFFICIENT_COORDINATES_SCHEMA]
    if len(coordinate_refs) > 1 or (coordinate_refs and (
            scalar_only or kernel["indexing"] not in {"multiplicity@v2", "UNKNOWN"})):
        raise ClosedObjectRejected("coefficient proposal changed its matrix-only input scope")
    coefficient_reference = coordinate_refs[0] if coordinate_refs else None
    if coefficient_reference is not None and (
            coefficient_reference["artifact_id"] != "coefficient-home-sha256-" + coefficient_reference["sha256"] or
            coefficient_reference["media_type"] != "application/json"):
        raise ClosedObjectRejected("coefficient proposal reference changed")
    batch_reference = None
    if batch_raw is not None:
        if scalar_only or coefficient_reference is not None:
            raise ClosedObjectRejected("batch evidence crossed its general-kernel input scope")
        batch = CI.loads_canonical_document(batch_raw, "closed-object batch evidence")
        bindings = tuple((row["item_id"], row["subject_sha256"]) for row in batch["results"])
        persistent = batch.get("schema") == CAMPAIGN_BATCH_SCHEMA
        validate_kernel_batch(batch, "primary", bindings, categorical_profile,
                              persistent_worker=persistent)
        matches = [row for row in batch["results"] if row["item_id"] == body["subject"]["artifact_id"]]
        if (len(matches) != 1 or matches[0]["subject_sha256"] != body["subject"]["sha256"] or
                CI.canonical_bytes(matches[0]["kernel"]) != kernel_raw):
            raise ClosedObjectRejected("retained batch changed this subject or kernel")
        batch_reference = REFERENCE.build(
            ("local-verification-campaign-batch-sha256-" if persistent else
             "local-verification-batch-kernel-sha256-") + _sha256(batch_raw),
            batch["schema"], batch_raw)
    plan, trace = plan_and_trace(
        kernel, reference, coefficient_reference, batch_reference=batch_reference)
    expected = RECEIPT.build_primary(
        subject=body["subject"], proposition_profile=PROPOSITION_PROFILES[categorical_profile],
        verification_route_profile=_route(kernel["indexing"], scalar_only=scalar_only, batch=batch_raw is not None),
        runtime_contract=body["runtime_contract"], implementation=body["implementation"],
        component_closure=body["component_closure"], predicate_plan=plan,
        execution_trace=trace, outcome=kernel["outcome"])
    if expected != receipt:
        raise ClosedObjectRejected("retained receipt differs from its complete kernel trace")
    return {"receipt": receipt, "receipt_raw": receipt_raw, "kernel": kernel,
            "kernel_raw": kernel_raw, "kernel_reference": reference}


class ClosedObjectExecution(RECEIPT.ReceiptEvidence):
    """Primary-scoped receipt evidence and complete-kernel assembly."""

    __slots__ = ()

    def __init__(self, receipt_raw, artifact_bytes, *additional_artifacts):
        super().__init__(receipt_raw, artifact_bytes.items(), *additional_artifacts, primary_only=True)

    @classmethod
    def from_validated_kernel(
            cls, subject, kernel, *, runtime, implementation, scalar_only=False,
            coefficient_evidence=None, batch_evidence=None):
        """Assemble one result after the caller validates its full kernel/protocol.

        Batch transport is retained, never recast as fresh or independent
        execution. This is shared receipt construction, not a verifier.
        """
        subject_reference, subject_raw = subject
        runtime_reference, runtime_raw = runtime
        (implementation_document, implementation_raw, implementation_reference,
         component_closure, sources) = implementation
        kernel_ref, kernel_raw = kernel_reference(kernel)
        plan, trace = plan_and_trace(
            kernel, kernel_ref,
            None if coefficient_evidence is None else coefficient_evidence[0],
            batch_reference=None if batch_evidence is None else batch_evidence[0])
        receipt = RECEIPT.build_primary(
            subject=subject_reference,
            proposition_profile=PROPOSITION_PROFILES[kernel["categorical_profile"]],
            verification_route_profile=_route(
                kernel["indexing"], scalar_only=scalar_only, batch=batch_evidence is not None),
            runtime_contract=runtime_reference, implementation=implementation_reference,
            component_closure=component_closure, predicate_plan=plan,
            execution_trace=trace, outcome=kernel["outcome"])
        bindings = [
            subject, runtime, (implementation_reference, implementation_raw),
            (kernel_ref, kernel_raw),
            *((row["artifact"], sources[row["logical_name"]])
              for row in implementation_document["body"]["components"]),
        ]
        if coefficient_evidence is not None:
            bindings.append(coefficient_evidence)
        if batch_evidence is not None:
            bindings.append(batch_evidence)
        # The receipt evidence owner retains every binding and checks unequal
        # address aliases, including the receipt itself. Do not shadow it with
        # a second local artifact store or discard duplicate bindings in a dict.
        return cls(CI.canonical_bytes(receipt), {},
                   ((reference["artifact_id"], raw) for reference, raw in bindings))


def execute_closed_presentation(
        subject_reference, subject_raw, categorical_profile, *,
        environment=None, scalar_only=False, coefficient_home_raw=None):
    """Check one complete presentation, optionally with untrusted field coordinates.

    Coordinates change only matrix arithmetic, not the subject or predicate
    denominator. Their original bytes are retained as input evidence. They are
    neither saved verifier state nor permission to reuse a prior verdict.
    """
    if categorical_profile not in PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if type(scalar_only) is not bool or (scalar_only and categorical_profile != "braided_fusion_category"):
        raise ClosedObjectRejected("scalar-only execution requires the braided profile")
    if not isinstance(subject_raw, bytes):
        raise ClosedObjectRejected("closed-object subject bytes are not frozen")
    coefficient_reference = None
    if coefficient_home_raw is not None:
        if scalar_only or not isinstance(coefficient_home_raw, bytes):
            raise ClosedObjectRejected("coefficient coordinates require a matrix subject and frozen bytes")
        try:
            document = CI.loads_exact_json(subject_raw.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise ClosedObjectRejected("coefficient coordinates require an exact matrix subject") from exc
        if not isinstance(document, dict) or document.get("indexing") != "multiplicity@v2":
            raise ClosedObjectRejected("coefficient coordinates require a matrix subject and frozen bytes")
        coefficient_reference = REFERENCE.build(
            "coefficient-home-sha256-" + _sha256(coefficient_home_raw),
            COEFFICIENT_COORDINATES_SCHEMA, coefficient_home_raw)
    try:
        REFERENCE.validate(subject_reference)
        expected_subject = REFERENCE.build(
            subject_reference["artifact_id"],
            subject_reference["artifact_schema"],
            subject_raw,
            media_type=subject_reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ClosedObjectRejected(
            "closed-object subject reference is invalid") from exc
    if expected_subject != subject_reference:
        raise ClosedObjectRejected(
            "closed-object subject bytes differ from their reference")
    python_input = (SCALAR.selected_presentation(
        subject_raw, braided=categorical_profile == "braided_fusion_category")
        if scalar_only or categorical_profile == "fusion_category" else None)
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot(
         scalar_only=scalar_only, python_exact=python_input is not None)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment, registry_raw=implementation_snapshot["prototype/theory_boundary_registry.json"])
    try:
        kernel, runtime = _run_kernel(
            subject_raw, categorical_profile,
            implementation_snapshot=implementation_snapshot,
            environment=scientific_environment, scalar_only=scalar_only,
            **({"python_input": python_input} if python_input is not None else {}),
            **({"coefficient_home_raw": coefficient_home_raw} if coefficient_reference else {}))
    except (OSError, ValueError) as exc:
        raise ClosedObjectUnavailable(
            "the pinned exact closed-object runtime could not be attested") from exc
    validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
    return ClosedObjectExecution.from_validated_kernel(
        (subject_reference, subject_raw), kernel, runtime=_runtime_reference(runtime),
        implementation=(implementation, implementation_raw, implementation_reference,
                        component_closure, implementation_snapshot),
        scalar_only=scalar_only,
        coefficient_evidence=(None if coefficient_reference is None else
                              (coefficient_reference, coefficient_home_raw)))


def _recorded_artifacts(receipt, read_artifact):
    """Read the complete direct evidence bytes for either closed-object role."""
    references = RECEIPT.artifact_references(receipt)
    artifacts = {}
    for reference in references.values():
        raw = read_artifact(reference)
        if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
                raw, media_type=reference["media_type"]) != reference:
            raise ClosedObjectRejected("retained artifact bytes changed")
        artifacts[reference["artifact_id"]] = raw
    return references, artifacts


def resolve_recorded_execution(receipt_raw, read_artifact):
    """Resolve recorded evidence; do not rerun algebra or grant new authority."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    if receipt["schema"] != RECEIPT.SCHEMA:
        raise ClosedObjectRejected("retained root is not a verification receipt")
    body = receipt["body"]
    if body["verifier_role"] != "primary_exact" or body["verification_scope"] != "one_closed_presentation":
        raise ClosedObjectRejected("retained receipt is not one primary closed object")
    references, artifacts = _recorded_artifacts(receipt, read_artifact)
    kernel_references = [reference for reference in references.values()
                         if reference["artifact_schema"] == KERNEL_SCHEMA]
    if len(kernel_references) != 1:
        raise ClosedObjectRejected("retained receipt must resolve one exact kernel result")
    kernel_ref = kernel_references[0]
    kernel_raw = artifacts[kernel_ref["artifact_id"]]
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    implementation_raw = artifacts[body["implementation"]["artifact_id"]]
    implementation = loads_recorded_implementation(implementation_raw)
    implementation_profile = implementation["body"]["implementation_profile"]
    scalar_only = implementation_profile == _IMPLEMENTATION_PROFILES[True]
    batch_schema = {
        "exact-local-primary-batch@v1": BATCH_SCHEMA,
        "exact-local-c1-c4-c5-persistent-worker@v1": CAMPAIGN_BATCH_SCHEMA,
    }.get(implementation_profile)
    batch_refs = [ref for ref in references.values()
                  if ref["artifact_schema"] in {BATCH_SCHEMA, CAMPAIGN_BATCH_SCHEMA}]
    if (len(batch_refs) != int(batch_schema is not None) or
            any(ref["artifact_schema"] != batch_schema for ref in batch_refs)):
        raise ClosedObjectRejected("retained implementation and batch evidence disagree")
    batch_raw = artifacts[batch_refs[0]["artifact_id"]] if batch_refs else None
    validate_proof(receipt_raw, kernel_raw, kernel["categorical_profile"],
                   scalar_only=scalar_only, batch_raw=batch_raw)
    rows = implementation["body"]["components"]
    expected_reference = REFERENCE.build(
        implementation["implementation_id"], implementation["schema"], implementation_raw)
    expected_closure = sorted([row["artifact"] for row in rows], key=lambda ref: ref["artifact_id"])
    if expected_reference != body["implementation"] or expected_closure != body["component_closure"]:
        raise ClosedObjectRejected("retained implementation closure changed")
    artifacts[receipt["receipt_id"]] = receipt_raw
    return ClosedObjectExecution(receipt_raw, artifacts)


class BraidedChildRejected(ClosedObjectRejected):
    """The child, parent receipt, runtime, or typed kernel is invalid."""


def validate_fusion_parent(parent_execution, *, request_inputs=None):
    """Check the complete positive F evidence and any declared request parent."""
    if not isinstance(parent_execution, ClosedObjectExecution):
        raise BraidedChildRejected(
            "braided child requires a process-local fusion-parent execution")
    try:
        # ReceiptEvidence is a byte container, not a positive-proof capability.
        # The primary owner joins the full recorded kernel, trace, source and
        # any batch accounting once. This does not rerun fusion predicates.
        parent_execution = resolve_recorded_execution(
            parent_execution.artifact_bytes(parent_execution.receipt["receipt_id"]),
            lambda ref: parent_execution.artifact_bytes(ref["artifact_id"]))
    except (TypeError, ValueError, KeyError) as exc:
        raise BraidedChildRejected(
            "braided-child fusion-parent proof is invalid") from exc
    return _fusion_parent_state(parent_execution, request_inputs=request_inputs)


def _fusion_parent_state(parent_execution, *, request_inputs=None):
    """Select NF after the ordinary primary owner has checked the full proof."""
    receipt = parent_execution.receipt
    body = receipt["body"]
    if (body["proposition_profile"] != CHILD_PARENT_PROPOSITION_PROFILE or
            body["outcome"] != "PROVED"):
        raise BraidedChildRejected(
            "braided child requires one exact positive fusion-category parent")
    receipt_raw = parent_execution.artifact_bytes(receipt["receipt_id"])
    receipt_reference = REFERENCE.build(receipt["receipt_id"], RECEIPT.SCHEMA, receipt_raw)
    parent_reference = body["subject"]
    parent_raw = parent_execution.artifact_bytes(
        parent_reference["artifact_id"])
    try:
        parent_document = CI.loads_exact_json(parent_raw.decode("utf-8"))
    except (TypeError, ValueError, UnicodeDecodeError) as exc:
        raise BraidedChildRejected(
            "braided child parent is not exact JSON") from exc
    if parent_document.get("R"):
        raise BraidedChildRejected(
            "braided child NF parent contains supplied R coordinates")
    if request_inputs is not None and request_inputs != [parent_reference, receipt_reference]:
        raise BraidedChildRejected(
            "R verifier parent differs from the exact producer request")
    return (
        receipt, receipt_reference, receipt_raw,
        parent_reference, parent_raw)


def child_implementation_failure(detail):
    return {
        "schema": CHILD_KERNEL_SCHEMA,
        "scope": CHILD_KERNEL_SCOPE,
        "indexing": "UNKNOWN",
        "contract": {
            "outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
        "parent_binding": None,
        "braided": None,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "parent_fusion_receipt_consumed": False,
        "fusion_validity_recomputed": False,
        "braided_child_predicate_evaluated": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def validate_braided_child_kernel(kernel):
    required = {
        "schema", "scope", "indexing", "contract", "parent_binding",
        "braided", "outcome", "detail",
        "parent_fusion_receipt_consumed", "fusion_validity_recomputed",
        "braided_child_predicate_evaluated", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise BraidedChildRejected("braided-child kernel fields changed")
    if kernel["schema"] != CHILD_KERNEL_SCHEMA or kernel["scope"] != CHILD_KERNEL_SCOPE:
        raise BraidedChildRejected("braided-child kernel scope changed")
    if kernel["indexing"] not in {
            "scalar@v1", "multiplicity@v2", "UNKNOWN"}:
        raise BraidedChildRejected("braided-child kernel indexing changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise BraidedChildRejected("braided-child kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise BraidedChildRejected("braided-child kernel detail is absent")
    for field in (
            "fusion_validity_recomputed", "unknown_coordinates_selected",
            "solver_invoked", "heuristic_pruning_used",
            "solution_family_exhaustion_computed", "equivalence_computed",
            "global_quotient_computed", "category_identity_computed",
            "writer_invoked"):
        if kernel[field] is not False:
            raise BraidedChildRejected(
                "braided-child kernel crossed authority at " + field)
    _validate_stage(kernel["contract"], "contract")
    if kernel["contract"]["outcome"] != "PROVED":
        if (
                kernel["parent_binding"] is not None or
                kernel["braided"] is not None or
                kernel["outcome"] != kernel["contract"]["outcome"] or
                kernel["parent_fusion_receipt_consumed"] is not False or
                kernel["braided_child_predicate_evaluated"] is not False):
            raise BraidedChildRejected(
                "braided-child kernel continued after contract failure")
        return kernel
    if kernel["parent_binding"] is None:
        raise BraidedChildRejected(
            "braided-child kernel omitted parent binding")
    _validate_stage(kernel["parent_binding"], "parent binding")
    if kernel["parent_fusion_receipt_consumed"] is not True:
        raise BraidedChildRejected(
            "braided-child kernel did not consume its parent receipt")
    if kernel["parent_binding"]["outcome"] != "PROVED":
        if (
                kernel["braided"] is not None or
                kernel["outcome"] != kernel["parent_binding"]["outcome"] or
                kernel["braided_child_predicate_evaluated"] is not False):
            raise BraidedChildRejected(
                "braided-child kernel continued after parent-binding failure")
        return kernel
    if kernel["braided"] is None:
        raise BraidedChildRejected("braided-child kernel omitted hexagon result")
    _validate_stage(kernel["braided"], "braided")
    if (
            kernel["outcome"] != kernel["braided"]["outcome"] or
            kernel["braided_child_predicate_evaluated"] is not True):
        raise BraidedChildRejected(
            "braided-child outcome differs from its evaluated predicate")
    return kernel


def _child_kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "braided-child-kernel-sha256-" + _sha256(raw),
        CHILD_KERNEL_SCHEMA, raw), raw


class BraidedChildExecution(RECEIPT.ReceiptEvidence):
    """Dependent-scoped receipt evidence and complete child-kernel assembly."""

    __slots__ = ()

    def __init__(self, receipt_raw, artifact_bytes, *additional_artifacts):
        super().__init__(receipt_raw, artifact_bytes.items(), *additional_artifacts)
        if self.receipt["body"]["verifier_role"] != "dependent_exact":
            raise BraidedChildRejected("braided-child evidence requires a dependent receipt")

    @classmethod
    def from_validated_kernel(
            cls, parent_execution, parent_state, subject, kernel, *,
            runtime, implementation, verification_route_profile,
            fresh_process, batch_evidence=None):
        """Assemble one dependent result after its caller validates the kernel.

        Python and native callers retain their actual validation, runtime
        and source-snapshot boundaries. Only dependent-R
        receipt/evidence assembly is shared; a batch never becomes fresh or
        independent, and no parent fusion predicate is recomputed here.
        """
        (parent_receipt, parent_receipt_reference, _,
         parent_reference, _) = parent_state
        child_reference, child_raw = subject
        runtime_reference, runtime_raw = runtime
        (implementation, implementation_raw, implementation_reference,
         component_closure, implementation_snapshot) = implementation
        kernel_reference, kernel_raw = _child_kernel_reference(kernel)
        predicate_plan = [
            {
                "predicate_id": "parent_receipt_contract",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": (
                    "exact-positive-fusion-parent-receipt-and-child-bytes@v1"),
            },
            {
                "predicate_id": "parent_nf_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": ["parent_receipt_contract"],
                "proposition": "exact-child-to-parent-nf-coordinate-binding@v1",
            },
            {
                "predicate_id": "braided_coherence",
                "cost_class": "C5_child_profile",
                "depends_on": ["parent_nf_binding"],
                "proposition": "exact-braided-fusion-category-child-validity@v1",
            },
        ]
        contract_evidence = [
            child_reference, parent_reference, parent_receipt_reference,
            kernel_reference,
        ]
        kernel_evidence = [kernel_reference]
        if batch_evidence is not None:
            batch_reference, batch_raw = batch_evidence
            contract_evidence.append(batch_reference)
            kernel_evidence.append(batch_reference)
        for references in (contract_evidence, kernel_evidence):
            references.sort(key=lambda reference: reference["artifact_id"])
            if len({ref["artifact_id"] for ref in references}) != len(references):
                raise BraidedChildRejected(
                    "braided-child evidence identity repeated")
        execution_trace = [{
            "predicate_id": "parent_receipt_contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": contract_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "parent_nf_binding",
                "outcome": kernel["parent_binding"]["outcome"],
                "evidence_artifacts": kernel_evidence,
            })
        if kernel["parent_binding"] is not None and kernel[
                "parent_binding"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "braided_coherence",
                "outcome": kernel["braided"]["outcome"],
                "evidence_artifacts": kernel_evidence,
            })
        receipt = RECEIPT.build_dependent_object_receipt(
            subject=child_reference,
            proposition_profile=CHILD_PROPOSITION_PROFILE,
            verification_route_profile=verification_route_profile,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=[parent_receipt["receipt_id"]],
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=fresh_process)

        artifacts = {identity: parent_execution.artifact_bytes(identity)
                     for identity in parent_execution.artifact_ids}
        bindings = [
            (parent_reference,
             artifacts[parent_reference["artifact_id"]]),
            (parent_receipt_reference,
             artifacts[parent_receipt_reference["artifact_id"]]),
            (child_reference, child_raw),
            (runtime_reference, runtime_raw),
            (implementation_reference, implementation_raw),
            (kernel_reference, kernel_raw),
            *((row["artifact"], implementation_snapshot[row["logical_name"]])
              for row in implementation["body"]["components"]),
        ]
        if batch_evidence is not None:
            bindings.append(batch_evidence)
        for reference, raw in bindings:
            REFERENCE.validate(reference)
            if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
                    raw, media_type=reference["media_type"]) != reference:
                raise BraidedChildRejected("braided-child bytes differ from their reference")
        # ReceiptEvidence already checks every duplicate address against all
        # complete bytes, including the receipt itself; do not maintain a
        # second artifact store or discard colliding bindings in a dict.
        return cls(CI.canonical_bytes(receipt), artifacts,
                   [(reference["artifact_id"], raw) for reference, raw in bindings])


def resolve_recorded_braided_child(receipt_raw, read_artifact):
    """Reopen one recorded dependent proof and its full NF parent, without algebra.

    The existing kernel/batch validators and receipt assembler check the same
    obligations as production. Primary-only readers keep their narrower scope;
    this is not a generic dependency graph or a new persistence protocol.
    """
    receipt = RECEIPT.loads_exact_document(receipt_raw, primary_only=False)
    body = receipt["body"]
    if body["verifier_role"] != "dependent_exact" or body["verification_scope"] != "one_closed_presentation":
        raise BraidedChildRejected("retained child is not one dependent closed object")
    references, artifacts = _recorded_artifacts(receipt, read_artifact)
    parents = [ref for ref in references.values() if ref["artifact_schema"] == RECEIPT.SCHEMA]
    kernels = [ref for ref in references.values() if ref["artifact_schema"] == CHILD_KERNEL_SCHEMA]
    if (len(parents) != 1 or len(kernels) != 1 or
            body["parent_receipt_ids"] != [parents[0]["artifact_id"]]):
        raise BraidedChildRejected("retained child needs one exact NF parent and one child kernel")
    parent = resolve_recorded_execution(artifacts[parents[0]["artifact_id"]], read_artifact)
    parent_state = _fusion_parent_state(parent)
    kernel_raw = artifacts[kernels[0]["artifact_id"]]
    kernel = CI.loads_canonical_document(kernel_raw, "retained child kernel")
    validate_braided_child_kernel(kernel)
    implementation_raw = artifacts[body["implementation"]["artifact_id"]]
    implementation = loads_recorded_implementation(implementation_raw, dependent=True)
    persistent = implementation["body"]["implementation_profile"] == "exact-local-c1-c4-c5-persistent-worker@v1"
    batches = [ref for ref in references.values()
               if ref["artifact_schema"] in {BATCH_SCHEMA, CAMPAIGN_BATCH_SCHEMA}]
    if len(batches) != int(persistent) or any(ref["artifact_schema"] != CAMPAIGN_BATCH_SCHEMA for ref in batches):
        raise BraidedChildRejected("retained child implementation and batch disagree")
    batch_evidence = None
    if persistent:
        batch_ref, = batches
        batch_raw = artifacts[batch_ref["artifact_id"]]
        batch = CI.loads_canonical_document(batch_raw, "retained child batch")
        validate_kernel_batch(batch, "braided_child",
            tuple((row["item_id"], row["subject_sha256"]) for row in batch["results"]),
            "fusion_category", parent_sha256=_sha256(parent_state[4]),
            parent_receipt_sha256=_sha256(parent_state[2]), persistent_worker=True,
            child_validator=validate_braided_child_kernel)
        matches = [row for row in batch["results"] if row["item_id"] == body["subject"]["artifact_id"]]
        if (len(matches) != 1 or matches[0]["subject_sha256"] != body["subject"]["sha256"] or
                CI.canonical_bytes(matches[0]["kernel"]) != kernel_raw or
                batch_ref != REFERENCE.build("local-verification-campaign-batch-sha256-" +
                    _sha256(batch_raw), CAMPAIGN_BATCH_SCHEMA, batch_raw)):
            raise BraidedChildRejected("retained child batch changed its subject or exact kernel")
        batch_evidence = batch_ref, batch_raw
    rows = implementation["body"]["components"]
    rebuilt = BraidedChildExecution.from_validated_kernel(parent, parent_state,
        (body["subject"], artifacts[body["subject"]["artifact_id"]]), kernel,
        runtime=(body["runtime_contract"], artifacts[body["runtime_contract"]["artifact_id"]]),
        implementation=(implementation, implementation_raw,
            REFERENCE.build(implementation["implementation_id"], implementation["schema"], implementation_raw),
            sorted((row["artifact"] for row in rows), key=lambda ref: ref["artifact_id"]),
            {row["logical_name"]: artifacts[row["artifact"]["artifact_id"]] for row in rows}),
        verification_route_profile=CHILD_ROUTE if persistent else CHILD_VERIFICATION_ROUTE_PROFILE,
        fresh_process=False, batch_evidence=batch_evidence)
    if rebuilt.artifact_bytes(rebuilt.receipt["receipt_id"]) != receipt_raw:
        raise BraidedChildRejected("retained child receipt differs from its complete kernel and parent")
    return rebuilt


def persist_closed_execution(execution, output_root):
    """Retain an existing receipt and all its bytes, publishing the root last.

    No new manifest/schema or checkpoint is created. Negative and operational
    outcomes remain the recorded outcomes. A partial directory is not resumable.
    """
    receipt_raw = execution.artifact_bytes(execution.receipt["receipt_id"])
    resolved = resolve_recorded_execution(
        receipt_raw, lambda reference: execution.artifact_bytes(reference["artifact_id"]))
    if resolved.artifact_ids != execution.artifact_ids:
        raise ClosedObjectRejected("execution contains unbound extra artifacts")
    _, path = EVIDENCE_FILES.resolve_output_path(output_root, _REPO, "closed-object evidence")
    root = Path(path)
    root.mkdir(parents=False, exist_ok=False)
    for reference in RECEIPT.artifact_references(resolved.receipt).values():
        target = root / (reference["sha256"] + ".bin")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        if target.exists():
            if target.read_bytes() != raw:
                raise ClosedObjectRejected("retained content digest collision")
        else:
            EVIDENCE_FILES.write_bytes_new(target, raw)
    EVIDENCE_FILES.fsync_directory(root)
    EVIDENCE_FILES.write_bytes_new(root / "RECEIPT.json", receipt_raw)
    EVIDENCE_FILES.fsync_directory(root)
    EVIDENCE_FILES.fsync_directory(root.parent)
    reopened = reopen_closed_execution(root)
    if reopened.receipt != resolved.receipt:
        raise ClosedObjectRejected("retained receipt changed during publication")
    return reopened


def reopen_closed_execution(output_root):
    """Reopen complete recorded bytes without requiring today's source/runtime.

    This is persistence/closure validation, not independent or fresh algebraic
    verification, attempt recovery, category identity, or database activation.
    """
    root = Path(output_root)
    if root.is_symlink() or not root.is_dir():
        raise ClosedObjectRejected("retained root is not one directory")

    def read_leaf(name):
        path = root / name
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise ClosedObjectRejected("retained evidence is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ClosedObjectRejected("retained leaf changed during read")
        return raw

    execution = resolve_recorded_execution(read_leaf("RECEIPT.json"),
        lambda reference: read_leaf(reference["sha256"] + ".bin"))
    expected = {"RECEIPT.json"} | {
        reference["sha256"] + ".bin"
        for reference in RECEIPT.artifact_references(execution.receipt).values()}
    if {path.name for path in root.iterdir()} != expected:
        raise ClosedObjectRejected("retained directory has missing or unbound files")
    return execution


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify or reopen one complete exact presentation")
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify")
    verify.add_argument("spec")
    verify.add_argument("output")
    verify.add_argument("--profile", choices=tuple(PROPOSITION_PROFILES), default="fusion_category")
    verify.add_argument("--coefficient-coordinates", type=Path,
                        help="Optional untrusted exact field/coordinate data for matrix arithmetic; no saved verifier state.")
    reopen = commands.add_parser("reopen")
    reopen.add_argument("output")
    args = parser.parse_args(argv)
    if args.command == "verify":
        if os.path.lexists(args.output):
            raise ClosedObjectRejected("verification output must be fresh")
        source = Path(args.spec)
        if source.is_symlink() or not source.is_file():
            raise ClosedObjectRejected("verification input must be a regular file")
        raw = source.read_bytes()
        reference = REFERENCE.build(
            "closed-presentation-sha256-" + _sha256(raw), "spec@v3", raw)
        coordinates = None
        if args.coefficient_coordinates is not None:
            if args.coefficient_coordinates.is_symlink() or not args.coefficient_coordinates.is_file():
                raise ClosedObjectRejected("coefficient coordinates must be a regular file")
            coordinates = args.coefficient_coordinates.read_bytes()
        execution = persist_closed_execution(execute_closed_presentation(
            reference, raw, args.profile, coefficient_home_raw=coordinates), args.output)
    else:
        execution = reopen_closed_execution(args.output)
    receipt = execution.receipt
    print(CI.canonical_json({
        "receipt_id": receipt["receipt_id"], "outcome": receipt["body"]["outcome"],
        "verification_route_profile": receipt["body"]["verification_route_profile"],
        "recorded_complete_closure_reopened": True,
        "fresh_verification_executed": args.command == "verify",
        "identity_executed": False, "release_authority": False}))
    return 0 if receipt["body"]["outcome"] == "PROVED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
