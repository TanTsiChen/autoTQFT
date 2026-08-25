"""Snapshotted one-process runner for symmetry A1 independent C6 replay.

The Julia kernel is the already-audited keyed family kernel, used here only as
a batch executor.  Every row names a distinct F presentation and its exact R
child; no common based ring, shared F context, quotient, or equivalence is
inferred.  This module copies the content-bound Julia sources before launch so
the bytes that run are the bytes named by the implementation receipt.
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile

import canonical_identity as CI
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_contract as CONTRACT


IMPLEMENTATION_SCHEMA = (
    "scientific-causal-a1-independent-c6-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "four_distinct_a1_subjects_independent_n_and_complete_matrix_fr_replay_"
    "no_identity_no_release")
IMPLEMENTATION_PREFIX = "causal-a1-independent-c6-implementation-sha256-"
IMPLEMENTATION_TAG = "autotqft-causal-a1-independent-c6-implementation@v1"

# The reused driver schema says ``family`` because it accepts an arbitrary
# finite keyed batch.  Neither its input contract nor its mathematics assumes
# that rows share a based ring or an associator context.
KERNEL_INPUT_SCHEMA = (
    "scientific-causal-family-independent-c6-input@v1-candidate")
KERNEL_OUTPUT_SCHEMA = (
    "scientific-causal-family-independent-c6-kernel@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_causal_family_independent_c6_driver.jl")

_INDEPENDENT_MATH_KERNEL_FILES = (
    "prototype/atlas_n_based_ring_independent.py",
    _DRIVER_RELATIVE,
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
)

# These components bind the exact primary subjects and typed receipts consumed
# by the independent kernel.  They are deliberately not part of the
# independent mathematical implementation: importing a primary contract to
# validate its evidence is not an independent re-use of its verdict.
_SUBJECT_BINDING_CONTRACT_FILES = (
    "prototype/solver_verifier_causal_symmetry_a1_independent_c6.py",
    "prototype/solver_verifier_causal_symmetry_a1_independent_c6_runner.py",
    "prototype/solver_verifier_causal_symmetry_a1_primary_qualification.py",
    "prototype/kb_identity_v2.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/solver_verifier_contract.py",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
)

_RUNTIME_CONTRACT_FILES = (
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v2.schema.json",
)

_COMPONENT_FILES = tuple(dict.fromkeys(
    _INDEPENDENT_MATH_KERNEL_FILES +
    _SUBJECT_BINDING_CONTRACT_FILES +
    _RUNTIME_CONTRACT_FILES))

_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})

_FORBIDDEN_IMPLEMENTATION_BASENAMES = frozenset({
    "Verify.jl", "A1WZW.jl",
})

_EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
})

_KERNEL_TRUE_FIELDS = (
    "one_fresh_process",
    "each_fusion_proof_computed_once",
    "braided_children_reused_independently_proved_f",
    "complete_matrix_coordinate_domain_algorithm_used",
)

_KERNEL_FALSE_FIELDS = (
    "primary_verifier_imported",
    "unknown_coordinates_selected",
    "solver_invoked",
    "heuristic_pruning_used",
    "solution_family_exhaustion_computed",
    "equivalence_computed",
    "category_identity_computed",
    "admission_computed",
    "release_authority",
    "current_view_authority",
    "writer_invoked",
    "product_authority",
)


class SymmetryA1IndependentC6RunnerRejected(ValueError):
    """A snapshotted implementation, batch input, or kernel output changed."""


class SymmetryA1IndependentC6RunnerUnavailable(RuntimeError):
    """The pinned exact runtime or fresh Julia process was unavailable."""


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _component_profile(relative):
    if relative.endswith(".jl"):
        return "julia-source@v1", "text/plain"
    if relative.endswith(".py"):
        return "python-source@v1", "text/plain"
    if relative.endswith(".schema.json"):
        return "json-schema-source@v1", "application/json"
    if relative.endswith(".json"):
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = "causal-a1-independent-c6-component-sha256-" + _sha256([
        "autotqft-causal-a1-independent-c6-component@v1",
        relative,
        _sha256(raw),
    ])
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def implementation_snapshot():
    """Bind the selected roles and snapshot the independent Julia kernel.

    The Julia F/R matrix implementation runs from the copied bytes below.  The
    Python adapter and N replay run in the current process, so this candidate
    does not claim a complete transitive or freshly snapshotted Python import
    closure.  That limitation is explicit in the receipt rather than being
    hidden behind a misleading whole-implementation closure claim.
    """
    forbidden = [
        relative for relative in _INDEPENDENT_MATH_KERNEL_FILES
        if os.path.basename(relative) in _FORBIDDEN_IMPLEMENTATION_BASENAMES]
    if forbidden:
        raise SymmetryA1IndependentC6RunnerRejected(
            "primary or construction mathematics entered independent C6")

    sources = {}
    rows = []
    for relative in _COMPONENT_FILES:
        path = os.path.join(_REPO, relative)
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise SymmetryA1IndependentC6RunnerUnavailable(
                "an independent C6 implementation component is absent") \
                from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "symmetry-a1-four-distinct-subject-independent-c6@v1"),
        "components": rows,
        "independent_math_kernel_components": sorted(
            _INDEPENDENT_MATH_KERNEL_FILES),
        "subject_binding_contract_components": sorted(
            _SUBJECT_BINDING_CONTRACT_FILES),
        "runtime_contract_components": sorted(_RUNTIME_CONTRACT_FILES),
        "independent_math_claim_limited_to_named_components": True,
        "julia_matrix_kernel_executed_from_bound_snapshot": True,
        "python_n_replay_source_bound_but_process_imported": True,
        "subject_binding_transitive_python_closure_claimed": False,
        "subject_binding_fresh_python_snapshot_executed": False,
        "independent_dense_n_replay": True,
        "complete_matrix_f_replay": True,
        "complete_matrix_r_replay_after_same_member_proved_f": True,
        "one_fresh_julia_batch_process": True,
        "one_f_execution_per_admitted_member": True,
        "shared_based_ring_context": False,
        "shared_fusion_context": False,
        "cross_member_state_reuse": False,
        "primary_verify_jl_imported_by_math_kernel": False,
        "a1_construction_formula_imported_by_math_kernel": False,
        "shared_exact_number_substrate_only": True,
        "independent_cas_assurance": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, sources


def scrubbed_environment(environment=None):
    """Remove external/product controls and resolve only local runtime paths."""
    clean = dict(os.environ if environment is None else environment)
    registry_path = os.path.join(_HERE, "theory_boundary_registry.json")
    try:
        with open(registry_path, encoding="utf-8") as handle:
            registry = json.load(handle)
        theory_controls = {
            control
            for entry in registry["entries"]
            for control in entry["controls"]
        }
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the theory-boundary environment registry is unavailable") \
            from exc
    for key in _EXTERNAL_SOURCE_ENVIRONMENT | theory_controls:
        clean.pop(key, None)

    julia = clean.get("JULIA_BIN", "").strip()
    if not julia:
        julia = shutil.which("julia") or ""
    project = clean.get("JULIA_VERIFY_PROJECT", "").strip()
    if not project:
        project = os.path.join(_HERE, "jl")
    if not julia or not os.path.isfile(julia):
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the Julia executable is unavailable")
    if not os.path.isfile(os.path.join(project, "Project.toml")):
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the pinned Julia project is unavailable")
    clean["JULIA_BIN"] = julia
    clean["JULIA_VERIFY_PROJECT"] = project
    return clean


def observe_runtime(environment):
    try:
        return RUNTIME.observe(
            environment,
            observation_context=RUNTIME.OBSERVATION_CONTEXT,
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, TypeError, ValueError) as exc:
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the independent C6 exact runtime could not be attested") \
            from exc


def _validate_stage(stage, label):
    if (
            not isinstance(stage, dict) or
            set(stage) != {"outcome", "detail"} or
            stage["outcome"] not in CONTRACT.RECEIPT_OUTCOMES or
            not isinstance(stage["detail"], str) or not stage["detail"]):
        raise SymmetryA1IndependentC6RunnerRejected(
            label + " stage is malformed")
    return stage


def validate_kernel_input(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "package_id", "fusion_presentations",
                "braided_presentations"} or
            document.get("schema") != KERNEL_INPUT_SCHEMA or
            not isinstance(document.get("package_id"), str) or
            not document["package_id"]):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 batch input envelope changed")
    fusion = document["fusion_presentations"]
    braided = document["braided_presentations"]
    if (
            not isinstance(fusion, list) or not fusion or
            not isinstance(braided, list) or
            len(fusion) != len(braided) or
            fusion != sorted(fusion, key=lambda row: row["presentation_id"]) or
            braided != sorted(
                braided, key=lambda row: row["presentation_id"])):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 batch rows are absent or noncanonical")
    f_ids = []
    f_by_id = {}
    r_ids = []
    parents = []
    for row in fusion:
        if (
                not isinstance(row, dict) or
                set(row) != {"presentation_id", "transport"} or
                not isinstance(row["presentation_id"], str) or
                not isinstance(row["transport"], dict)):
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 F batch row changed")
        f_ids.append(row["presentation_id"])
        f_by_id[row["presentation_id"]] = row["transport"]
    for row in braided:
        if (
                not isinstance(row, dict) or set(row) != {
                    "presentation_id", "parent_fusion_presentation_id",
                    "transport"} or
                not isinstance(row["presentation_id"], str) or
                not isinstance(row["parent_fusion_presentation_id"], str) or
                not isinstance(row["transport"], dict)):
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 R batch row changed")
        r_ids.append(row["presentation_id"])
        parents.append(row["parent_fusion_presentation_id"])
        parent = f_by_id.get(row["parent_fusion_presentation_id"])
        if parent is not None:
            projection = CI.loads_exact_json(CI.canonical_json(
                row["transport"]))
            projection["ring"] = parent.get("ring")
            projection["cat"] = parent.get("cat")
            projection["R"] = {}
            if projection != parent:
                raise SymmetryA1IndependentC6RunnerRejected(
                    "independent C6 R batch row changed its exact F parent")
    if (
            len(set(f_ids)) != len(f_ids) or
            len(set(r_ids)) != len(r_ids) or
            set(parents) != set(f_ids) or
            len(set(parents)) != len(parents)):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 batch does not contain isolated one-to-one F/R pairs")
    return document


def validate_kernel_output(document, input_document):
    validate_kernel_input(input_document)
    required = {
        "schema", "package_id", "fusion_results", "braided_results",
        "fusion_execution_count", "braided_presentation_count",
        "braided_attempt_count", "braided_kernel_execution_count",
        *_KERNEL_TRUE_FIELDS, *_KERNEL_FALSE_FIELDS,
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != KERNEL_OUTPUT_SCHEMA or
            document.get("package_id") != input_document["package_id"] or
            any(document[field] is not True
                for field in _KERNEL_TRUE_FIELDS) or
            any(document[field] is not False
                for field in _KERNEL_FALSE_FIELDS)):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 Julia kernel crossed its authority boundary")

    f_input = input_document["fusion_presentations"]
    r_input = input_document["braided_presentations"]
    fusion = document["fusion_results"]
    braided = document["braided_results"]
    if (
            not isinstance(fusion, list) or len(fusion) != len(f_input) or
            not isinstance(braided, list) or len(braided) != len(r_input) or
            document["fusion_execution_count"] != len(fusion) or
            document["braided_presentation_count"] != len(braided)):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 Julia kernel changed its presentation domain")
    f_stage = {}
    for source, result in zip(f_input, fusion):
        if (
                not isinstance(result, dict) or
                set(result) != {"presentation_id", "fusion"} or
                result["presentation_id"] != source["presentation_id"]):
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 Julia kernel changed an F binding")
        f_stage[result["presentation_id"]] = _validate_stage(
            result["fusion"], "independent C6 F")

    attempts = 0
    executions = 0
    for source, result in zip(r_input, braided):
        required_row = {
            "presentation_id", "parent_fusion_presentation_id",
            "fusion_parent", "braided_kernel_executed", "braided"}
        if (
                not isinstance(result, dict) or set(result) != required_row or
                result["presentation_id"] != source["presentation_id"] or
                result["parent_fusion_presentation_id"] !=
                    source["parent_fusion_presentation_id"]):
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 Julia kernel changed an R binding")
        parent = f_stage[result["parent_fusion_presentation_id"]]
        if result["fusion_parent"] != parent:
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 Julia kernel changed the exact F parent")
        if parent["outcome"] == "PROVED":
            attempts += 1
            _validate_stage(result["braided"], "independent C6 R")
            if not isinstance(result["braided_kernel_executed"], bool):
                raise SymmetryA1IndependentC6RunnerRejected(
                    "independent C6 R execution flag is malformed")
            if result["braided_kernel_executed"]:
                executions += 1
            elif result["braided"]["outcome"] != "INPUT_INVALID":
                raise SymmetryA1IndependentC6RunnerRejected(
                    "independent C6 skipped a structurally valid R kernel")
        elif (
                result["braided"] is not None or
                result["braided_kernel_executed"] is not False):
            raise SymmetryA1IndependentC6RunnerRejected(
                "independent C6 ran R after a non-positive F parent")
    if (
            document["braided_attempt_count"] != attempts or
            document["braided_kernel_execution_count"] != executions):
        raise SymmetryA1IndependentC6RunnerRejected(
            "independent C6 Julia execution accounting changed")
    return document


def run_kernel(input_document, runtime, environment, sources):
    """Run exactly the snapshotted keyed F/R implementation once."""
    validate_kernel_input(input_document)
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the pinned independent C6 runtime is unavailable")
    input_raw = CI.canonical_bytes(input_document)
    runtime_raw = CI.canonical_bytes(runtime)
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-symmetry-a1-independent-c6-") as temporary:
            input_path = os.path.join(temporary, "batch-input.json")
            runtime_path = os.path.join(temporary, "runtime.json")
            output_path = os.path.join(temporary, "kernel-output.json")
            with open(input_path, "xb") as handle:
                handle.write(input_raw)
            with open(runtime_path, "xb") as handle:
                handle.write(runtime_raw)

            snapshot_root = os.path.join(temporary, "jl")
            for relative in _JULIA_SNAPSHOT_FILES:
                suffix = relative.removeprefix("prototype/jl/")
                target = os.path.join(snapshot_root, *suffix.split("/"))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                try:
                    raw = sources[relative]
                except KeyError as exc:
                    raise SymmetryA1IndependentC6RunnerRejected(
                        "a snapshotted Julia component is absent") from exc
                with open(target, "xb") as handle:
                    handle.write(raw)
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, driver,
                    input_path, runtime_path, output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
            if completed.returncode != 0 or not os.path.isfile(output_path):
                raise SymmetryA1IndependentC6RunnerUnavailable(
                    "the snapshotted independent C6 kernel did not complete")
            with open(output_path, "rb") as handle:
                emitted = handle.read()
    except OSError as exc:
        raise SymmetryA1IndependentC6RunnerUnavailable(
            "the snapshotted independent C6 process could not start") from exc
    try:
        document = CI.loads_exact_json(emitted.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryA1IndependentC6RunnerRejected(
            "the independent C6 kernel emitted non-exact JSON") from exc
    validate_kernel_output(document, input_document)
    return document, CI.canonical_bytes(document)
