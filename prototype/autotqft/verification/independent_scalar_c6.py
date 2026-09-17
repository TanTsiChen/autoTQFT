"""Independent exact C6 kernel for complete scalar presentations.

This current verification boundary transports complete exact scalar ``N/F``
and ``N/F/R`` presentations to a separate Julia implementation.  It checks
each distinct complete N/F transport once within the batch, retains every
original F result, then checks both complete hexagons for each R child only
after that independent F result is positive.  It owns no family package,
archive, solver, identity, admission, release, writer, or product semantics.
"""

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from autotqft.backends import exact_runtime as RUNTIME
from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import scalar_spec as SCALAR_SPEC


INPUT_SCHEMA = "scientific-independent-scalar-c6-input@v1-candidate"
KERNEL_SCHEMA = "scientific-independent-scalar-c6-kernel@v1-candidate"
IMPLEMENTATION_SCHEMA = (
    "scientific-independent-scalar-c6-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "complete_independent_scalar_c6_one_f_once_r_after_proved_f")
F_TRANSPORT_SCHEMA = (
    "scientific-independent-scalar-c6-nf-transport@v1-candidate")
R_TRANSPORT_SCHEMA = (
    "scientific-independent-scalar-c6-nfr-transport@v1-candidate")

INPUT_PREFIX = "independent-scalar-c6-input-sha256-"
INPUT_TAG = "autotqft-independent-scalar-c6-input@v1"
KERNEL_PREFIX = "independent-scalar-c6-kernel-sha256-"
IMPLEMENTATION_PREFIX = (
    "independent-scalar-c6-implementation-sha256-")
IMPLEMENTATION_TAG = (
    "autotqft-independent-scalar-c6-implementation@v1")
RUNTIME_CONTEXT = "single_closed_presentation_independent_c6_process"

_PROTOTYPE = Path(__file__).resolve().parents[2]
REPO = _PROTOTYPE.parent
_DRIVER = _PROTOTYPE / "jl" / "scalar_independent_c6_driver.jl"

_COMPONENT_FILES = (
    "prototype/autotqft/verification/independent_scalar_c6.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/jl/scalar_independent_c6_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
)

KERNEL_TRUE_FIELDS = (
    "one_fresh_process",
    "each_fusion_proof_computed_once",
    "braided_children_reused_independently_proved_f",
    "complete_matrix_coordinate_domain_algorithm_used",
)

KERNEL_FALSE_FIELDS = (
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

ROUTE_PROFILE = {
    "F": "independent-scalar-matrix-fusion@v1",
    "R": "independent-scalar-matrix-braided@v1",
}

_RECEIPT_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "RESOURCE_STOPPED", "INTERRUPTED",
    "IMPLEMENTATION_FAILURE",
}


class IndependentScalarC6Rejected(ValueError):
    """The exact transport, implementation, or kernel contract failed."""


class IndependentScalarC6Unavailable(RuntimeError):
    """The independent exact runtime or kernel was unavailable."""


def copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + sha256([tag, body])


def reference_matches(reference, raw, label):
    try:
        REFERENCE.validate(reference)
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentScalarC6Rejected(
            label + " is not an exact artifact binding") from exc
    if reference != expected:
        raise IndependentScalarC6Rejected(
            label + " bytes differ from their reference")
    return raw


def component_reference(relative, raw):
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and "/schemas/" in relative) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    artifact_id = (
        "independent-scalar-c6-component-sha256-" +
        sha256([
            "autotqft-independent-scalar-c6-component@v1",
            relative, sha256(raw),
        ]))
    return REFERENCE.build(
        artifact_id, schema, raw, media_type=media_type)


def implementation_snapshot(repo=None):
    """Bind exact implementation bytes from the selected source checkout."""
    snapshot_repo = REPO if repo is None else Path(repo)
    if any(relative.endswith("/Verify.jl") for relative in _COMPONENT_FILES):
        raise IndependentScalarC6Rejected(
            "independent scalar C6 imported the primary verifier")
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        raw = (snapshot_repo / relative).read_bytes()
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "complete-scalar-batched-independent-c6@v1",
        "components": rows,
        "primary_verify_jl_imported": False,
        "shared_exact_number_substrate_only": True,
        "complete_matrix_f_replay": True,
        "complete_matrix_r_replay_after_proved_f": True,
        "each_fusion_proof_once": True,
        "one_fresh_process": True,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            IMPLEMENTATION_PREFIX, IMPLEMENTATION_TAG, body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        document["implementation_id"], IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, sources


def scrubbed_environment(environment=None):
    return VERIFY_ENVIRONMENT.scrub_source_blind(environment)


def observe_runtime(environment):
    return RUNTIME.observe(
        environment, repo=REPO, observation_context=RUNTIME_CONTEXT)


def validate_runtime(document, *, repo=REPO):
    return RUNTIME.validate_recorded(
        document, repo=repo, expected_context=RUNTIME_CONTEXT)


def validate_braided_spec(document):
    return SCALAR_SPEC.validate_complete(document)


def validate_fusion_spec(document):
    return SCALAR_SPEC.validate_complete_fusion(document)


def matrix_transport(spec, *, include_r):
    try:
        if include_r or spec.get("R"):
            validate_braided_spec(spec)
        else:
            validate_fusion_spec(spec)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentScalarC6Rejected(
            "independent C6 source is not a complete scalar presentation") \
            from exc
    labels = list(spec["labels"])
    token = {
        label: "o%d" % index for index, label in enumerate(labels)}
    unit = spec["unit"]
    n_rows = []
    for a, b, c, value in spec["N"]:
        if value > 0:
            n_rows.append([token[a], token[b], token[c], value])
    n_rows.sort()

    f_table = {}
    for key in sorted(spec["F"]):
        parts = key.split("|")
        if len(parts) != 6 or any(part not in token for part in parts):
            raise IndependentScalarC6Rejected(
                "independent C6 found a malformed scalar F key")
        if unit in parts[:3]:
            # Projection is legal only after the exact redundant value has
            # been checked. Otherwise the independent kernel would prove its
            # reconstructed strict-unit presentation instead of the supplied
            # complete presentation.
            a, b, c, d, e, f = parts
            expected = (
                int(e == b and f == d) if a == unit else
                int(e == a and f == c) if b == unit else
                int(e == d and f == b))
            if spec["F"][key] != {"rat": [expected, 1]}:
                raise IndependentScalarC6Rejected(
                    "explicit strict-unit F coordinate is contradictory")
            continue
        transported = "|".join(
            [token[part] for part in parts] + ["1", "1", "1", "1"])
        if transported in f_table:
            raise IndependentScalarC6Rejected(
                "independent C6 transport repeats an F coordinate")
        f_table[transported] = copy_exact(spec["F"][key])

    r_table = {}
    if include_r:
        for key in sorted(spec["R"]):
            parts = key.split("|")
            if len(parts) != 3 or any(part not in token for part in parts):
                raise IndependentScalarC6Rejected(
                    "independent C6 found a malformed scalar R key")
            if unit in parts[:2]:
                # The scalar strict-unit braiding block is the identity.
                if spec["R"][key] != {"rat": [1, 1]}:
                    raise IndependentScalarC6Rejected(
                        "explicit strict-unit R coordinate is contradictory")
                continue
            transported = "|".join(
                [token[part] for part in parts] + ["1", "1"])
            if transported in r_table:
                raise IndependentScalarC6Rejected(
                    "independent C6 transport repeats an R coordinate")
            r_table[transported] = copy_exact(spec["R"][key])

    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": (
            "independent-scalar-c6-parent-bound-r" if include_r else
            "independent-scalar-c6-parent-bound-f"),
        "cat": (
            "candidate-independent-braiding-presentation" if include_r else
            "candidate-independent-presentation"),
        "labels": [token[label] for label in labels],
        "unit": token[unit],
        "N": n_rows,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _transport_reference(level, document):
    raw = CI.canonical_bytes(document)
    schema = F_TRANSPORT_SCHEMA if level == "F" else R_TRANSPORT_SCHEMA
    reference = REFERENCE.build(
        "independent-scalar-c6-%s-transport-sha256-%s" % (
            level.lower(), sha256(raw)),
        schema, raw)
    return reference, raw


def build_input(source_id, fusion, braided):
    if not isinstance(source_id, str) or not source_id:
        raise IndependentScalarC6Rejected("independent C6 source identity is absent")
    f_documents = {}
    f_sources = {}
    f_references = {}
    f_raw = {}
    fusion_rows = []
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        reference_matches(row["presentation"], CI.canonical_bytes(row["spec"]),
                          "independent C6 F source")
        if presentation_id in f_documents:
            raise IndependentScalarC6Rejected("independent C6 repeats an F presentation")
        document = matrix_transport(row["spec"], include_r=False)
        reference, raw = _transport_reference("F", document)
        f_documents[presentation_id] = document
        f_sources[presentation_id] = copy_exact(row["presentation"])
        f_references[presentation_id] = reference
        f_raw[presentation_id] = raw
        fusion_rows.append({
            "presentation_id": presentation_id,
            "transport": document,
        })

    if not fusion_rows:
        raise IndependentScalarC6Rejected("independent C6 requires a nonempty F batch")

    r_references = {}
    r_raw = {}
    braided_rows = []
    for row in braided:
        presentation_id = row["presentation"]["artifact_id"]
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        reference_matches(row["presentation"], CI.canonical_bytes(row["spec"]),
                          "independent C6 R source")
        if presentation_id in r_references:
            raise IndependentScalarC6Rejected("independent C6 repeats an R presentation")
        if (parent_id not in f_sources or
                CI.canonical_bytes(row["parent_fusion_presentation"]) !=
                CI.canonical_bytes(f_sources[parent_id])):
            raise IndependentScalarC6Rejected("independent C6 R source changed its F binding")
        document = matrix_transport(row["spec"], include_r=True)
        projection = copy_exact(document)
        projection["ring"] = f_documents[parent_id]["ring"]
        projection["cat"] = f_documents[parent_id]["cat"]
        projection["R"] = {}
        if projection != f_documents[parent_id]:
            raise IndependentScalarC6Rejected(
                "independent C6 R transport changed its exact F parent")
        reference, raw = _transport_reference("R", document)
        r_references[presentation_id] = reference
        r_raw[presentation_id] = raw
        braided_rows.append({
            "presentation_id": presentation_id,
            "parent_fusion_presentation_id": parent_id,
            "transport": document,
        })
    fusion_rows.sort(key=lambda row: row["presentation_id"])
    braided_rows.sort(key=lambda row: row["presentation_id"])
    body = {
        "source_id": source_id,
        "fusion_presentations": fusion_rows,
        "braided_presentations": braided_rows,
    }
    document = {
        "schema": INPUT_SCHEMA,
        **body,
    }
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        _content_id(INPUT_PREFIX, INPUT_TAG, body), INPUT_SCHEMA, raw)
    return {
        "document": document,
        "raw": raw,
        "reference": reference,
        "f_references": f_references,
        "f_raw": f_raw,
        "r_references": r_references,
        "r_raw": r_raw,
    }


def _validate_stage(stage, label):
    if (
            not isinstance(stage, dict) or
            set(stage) != {"outcome", "detail"} or
            stage["outcome"] not in _RECEIPT_OUTCOMES or
            not isinstance(stage["detail"], str) or not stage["detail"]):
        raise IndependentScalarC6Rejected(label + " stage is malformed")
    return stage


def validate_kernel(document, input_document):
    required = {
        "schema", "source_id", "fusion_results", "braided_results",
        "fusion_execution_count", "braided_presentation_count",
        "braided_attempt_count", "braided_kernel_execution_count",
        *KERNEL_TRUE_FIELDS,
        *KERNEL_FALSE_FIELDS,
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != KERNEL_SCHEMA or
            document["source_id"] != input_document["source_id"] or
            any(document[field] is not True
                for field in KERNEL_TRUE_FIELDS) or
            any(document[field] is not False
                for field in KERNEL_FALSE_FIELDS)):
        raise IndependentScalarC6Rejected(
            "independent C6 kernel crossed its boundary")
    for field in ("fusion_execution_count", "braided_presentation_count",
                  "braided_attempt_count", "braided_kernel_execution_count"):
        if type(document[field]) is not int or document[field] < 0:
            raise IndependentScalarC6Rejected(
                "independent C6 execution counts must be nonnegative exact integers")
    fusion_input = input_document["fusion_presentations"]
    braided_input = input_document["braided_presentations"]
    fusion = document["fusion_results"]
    braided = document["braided_results"]
    if (
            not isinstance(fusion, list) or
            len(fusion) != len(fusion_input) or
            not isinstance(braided, list) or
            len(braided) != len(braided_input) or
            document["braided_presentation_count"] != len(braided)):
        raise IndependentScalarC6Rejected(
            "independent C6 kernel changed its presentation domain")
    fusion_stages = {}
    exact_parents = {}
    for source, result in zip(fusion_input, fusion):
        if (
                not isinstance(result, dict) or
                set(result) != {"presentation_id", "fusion"} or
                result["presentation_id"] != source["presentation_id"]):
            raise IndependentScalarC6Rejected(
                "independent C6 kernel changed an F binding")
        fusion_stages[result["presentation_id"]] = _validate_stage(
            result["fusion"], "independent C6 fusion")
        key = CI.canonical_bytes(source["transport"])
        previous = exact_parents.setdefault(key, result["fusion"])
        if (document["fusion_execution_count"] != len(fusion) and
                result["fusion"] != previous):
            raise IndependentScalarC6Rejected(
                "independent C6 shared a parent with unequal exact results")
    # Recorded occurrence-by-occurrence kernels remain valid. Fresh grouped
    # execution preserves all original IDs and reports the actual proof count.
    if document["fusion_execution_count"] not in {len(fusion), len(exact_parents)}:
        raise IndependentScalarC6Rejected(
            "independent C6 changed its complete F execution accounting")
    attempted_r = 0
    executed_r = 0
    for source, result in zip(braided_input, braided):
        if (
                not isinstance(result, dict) or
                set(result) != {
                    "presentation_id", "parent_fusion_presentation_id",
                    "fusion_parent", "braided_kernel_executed", "braided"} or
                result["presentation_id"] != source["presentation_id"] or
                result["parent_fusion_presentation_id"] !=
                    source["parent_fusion_presentation_id"]):
            raise IndependentScalarC6Rejected(
                "independent C6 kernel changed an R binding")
        parent = fusion_stages[result["parent_fusion_presentation_id"]]
        if result["fusion_parent"] != parent:
            raise IndependentScalarC6Rejected(
                "independent C6 kernel changed the proved F parent")
        if parent["outcome"] == "PROVED":
            attempted_r += 1
            _validate_stage(
                result["braided"], "independent C6 braiding")
            if not isinstance(result["braided_kernel_executed"], bool):
                raise IndependentScalarC6Rejected(
                    "independent C6 R kernel execution flag changed")
            if result["braided_kernel_executed"]:
                executed_r += 1
            elif result["braided"]["outcome"] != "INPUT_INVALID":
                raise IndependentScalarC6Rejected(
                    "independent C6 skipped a valid R kernel outcome")
        elif (
                result["braided"] is not None or
                result["braided_kernel_executed"] is not False):
            raise IndependentScalarC6Rejected(
                "independent C6 ran R after a non-positive F parent")
    if (
            document["braided_attempt_count"] != attempted_r or
            document["braided_kernel_execution_count"] != executed_r):
        raise IndependentScalarC6Rejected(
            "independent C6 R execution accounting changed")
    return document


def run_kernel(input_state, runtime, environment):
    # Execute and validate one immutable input, not two independently mutable
    # views that happen to use the same presentation names.
    try:
        input_raw = input_state["raw"]
        input_document = CI.loads_canonical_document(input_raw, "independent C6 input")
        if CI.canonical_bytes(input_state["document"]) != input_raw:
            raise IndependentScalarC6Rejected("independent C6 input document differs from its bytes")
        reference_matches(input_state["reference"], input_raw, "independent C6 input")
        body = {key: input_document[key] for key in (
            "source_id", "fusion_presentations", "braided_presentations")}
        if (input_state["reference"]["artifact_schema"] != INPUT_SCHEMA or
                input_state["reference"]["artifact_id"] !=
                _content_id(INPUT_PREFIX, INPUT_TAG, body)):
            raise IndependentScalarC6Rejected("independent C6 input reference changed its identity")
    except (KeyError, TypeError, ValueError, UnicodeError) as exc:
        raise IndependentScalarC6Rejected(
            "independent C6 input state does not bind the bytes to be verified") from exc
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise IndependentScalarC6Unavailable(
            "independent C6 exact runtime is unavailable")
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-independent-scalar-c6-") as temporary:
            root = Path(temporary)
            input_path = root / "input.json"
            runtime_path = root / "runtime.json"
            output_path = root / "kernel-output.json"
            input_path.write_bytes(input_raw)
            runtime_path.write_bytes(CI.canonical_bytes(runtime))
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, os.fspath(_DRIVER),
                    os.fspath(input_path), os.fspath(runtime_path),
                    os.fspath(output_path),
                ],
                cwd=REPO, env=environment, check=False,
                stdout=subprocess.DEVNULL, stderr=None)
            if completed.returncode != 0 or not output_path.is_file():
                raise IndependentScalarC6Unavailable(
                    "independent C6 kernel did not complete")
            emitted = output_path.read_bytes()
    except OSError as exc:
        raise IndependentScalarC6Unavailable(
            "independent C6 process could not start") from exc
    try:
        document = CI.loads_exact_json(emitted.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise IndependentScalarC6Rejected(
            "independent C6 kernel emitted non-exact JSON") from exc
    validate_kernel(document, input_document)
    return document, CI.canonical_bytes(document)


def predicate_plan(level):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-independent-scalar-transport-binding@v1",
    }]
    if level == "F":
        plan.append({
            "predicate_id": "fusion_coherence",
            "cost_class": "C4_global_coherence",
            "depends_on": ["contract"],
            "proposition": "independent-exact-fusion-category-validity@v1",
        })
    else:
        plan.extend([{
            "predicate_id": "independent_fusion_parent",
            "cost_class": "C4_global_coherence",
            "depends_on": ["contract"],
            "proposition": "reused-independent-exact-fusion-parent@v1",
        }, {
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["independent_fusion_parent"],
            "proposition": "independent-exact-braided-category-validity@v1",
        }])
    return plan


def fusion_trace(stage, input_reference, kernel_reference):
    return [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [input_reference],
    }, {
        "predicate_id": "fusion_coherence",
        "outcome": stage["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]


def braided_trace(
        fusion_stage, braided_stage, input_reference, kernel_reference,
        fusion_receipt_reference):
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [input_reference],
    }, {
        "predicate_id": "independent_fusion_parent",
        "outcome": fusion_stage["outcome"],
        "evidence_artifacts": sorted(
            [fusion_receipt_reference, kernel_reference],
            key=lambda reference: reference["artifact_id"]),
    }]
    if fusion_stage["outcome"] == "PROVED":
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": braided_stage["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    return trace


def braided_outcome(row):
    return (
        row["fusion_parent"]["outcome"]
        if row["fusion_parent"]["outcome"] != "PROVED" else
        row["braided"]["outcome"])
