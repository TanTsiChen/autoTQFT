"""Family-scoped independent C6 replay for one causal scalar package.

The ordinary object receipts in the package are exact parents, not substitutes
for this replay.  A separate Julia implementation rechecks every complete F
presentation once and then reuses only an independently proved F parent while
checking both complete hexagons for each R child.  The result is candidate C6
evidence; it computes no solver, quotient, category identity, C7, admission,
release, current-view, writer, product, or census proposition.
"""

import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
import db_schema as DBS
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_causal_finite_family_package as PACKAGE
import solver_verifier_contract as CONTRACT
import theory_candidate as CANDIDATE


SCHEMA = "scientific-causal-family-independent-c6@v1-candidate"
AUTHORITY = (
    "candidate_family_batched_independent_c6_no_c7_no_release_no_writer")
INPUT_SCHEMA = (
    "scientific-causal-family-independent-c6-input@v1-candidate")
KERNEL_SCHEMA = (
    "scientific-causal-family-independent-c6-kernel@v1-candidate")
IMPLEMENTATION_SCHEMA = (
    "scientific-causal-family-independent-c6-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "complete_independent_family_c6_one_f_once_r_after_proved_f")
F_TRANSPORT_SCHEMA = (
    "scientific-causal-family-independent-c6-nf-transport@v1-candidate")
R_TRANSPORT_SCHEMA = (
    "scientific-causal-family-independent-c6-nfr-transport@v1-candidate")

RESULT_PREFIX = "causal-family-independent-c6-sha256-"
RESULT_TAG = "autotqft-causal-family-independent-c6@v1"
INPUT_PREFIX = "causal-family-independent-c6-input-sha256-"
INPUT_TAG = "autotqft-causal-family-independent-c6-input@v1"
KERNEL_PREFIX = "causal-family-independent-c6-kernel-sha256-"
IMPLEMENTATION_PREFIX = (
    "causal-family-independent-c6-implementation-sha256-")
IMPLEMENTATION_TAG = (
    "autotqft-causal-family-independent-c6-implementation@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl", "scientific_causal_family_independent_c6_driver.jl")

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_family_independent_c6.py",
    "prototype/jl/scientific_causal_family_independent_c6_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/solver_verifier_contract.py",
    "prototype/solver_verifier_causal_finite_family_package.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v2.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
)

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

_RESULT_TRUE_FIELDS = (
    "all_package_presentations_bound_to_ordinary_positive_receipts",
    "complete_scalar_coordinates_transported_without_selection",
    "one_fresh_independent_math_kernel_process_used",
    "each_fusion_proof_computed_once",
    "braided_children_reused_independently_proved_f",
    "primary_local_validity_implementation_excluded_from_math_kernel",
)

_RESULT_FALSE_FIELDS = (
    "category_identity_computed",
    "independent_c7_assurance_established",
    "solution_family_exhaustion_recomputed",
    "global_quotient_recomputed",
    "solver_invoked",
    "heuristic_pruning_used",
    "candidate_admission_established",
    "released_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
)

_PROPOSITION_PROFILE = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}

_ROUTE_PROFILE = {
    "F": "causal-family-independent-matrix-fusion@v1",
    "R": "causal-family-independent-matrix-braided@v1",
}


class CausalFamilyIndependentC6Rejected(ValueError):
    """The exact package, transport, result, or evidence join failed."""


class CausalFamilyIndependentC6Unavailable(RuntimeError):
    """The independent exact runtime or family kernel was unavailable."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalFamilyIndependentC6Rejected(label + " changed profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            label + " is not an exact artifact binding") from exc
    if reference != expected:
        raise CausalFamilyIndependentC6Rejected(
            label + " bytes differ from their reference")
    return raw


def _component_reference(relative, raw):
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and "/schemas/" in relative) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    artifact_id = (
        "causal-family-independent-c6-component-sha256-" +
        _sha256([
            "autotqft-causal-family-independent-c6-component@v1",
            relative, _sha256(raw),
        ]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _implementation_snapshot(repo=None):
    """Bind exact implementation bytes from the selected source checkout."""
    snapshot_repo = _REPO if repo is None else os.fspath(repo)
    if any(relative.endswith("/Verify.jl") for relative in _COMPONENT_FILES):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 imported the primary verifier")
    rows = []
    sources = {}
    for relative in _COMPONENT_FILES:
        with open(os.path.join(snapshot_repo, relative), "rb") as handle:
            raw = handle.read()
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile":
            "complete-family-batched-independent-c6@v1",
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


def _scrubbed_environment(environment):
    clean = dict(os.environ if environment is None else environment)
    with open(os.path.join(_HERE, "theory_boundary_registry.json"), "rb") \
            as handle:
        registry_raw = handle.read()
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls:
        clean.pop(key, None)
    return clean


def _resolved_document(resolved, reference, label):
    try:
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalFamilyIndependentC6Rejected(
            label + " is not canonical exact JSON")
    return document


def _package_spec(resolved, reference, level):
    expected = (
        "complete-exact-nf-presentation@v1" if level == "F" else
        "complete-exact-nfr-presentation@v1")
    if reference.get("artifact_schema") != expected:
        raise CausalFamilyIndependentC6Rejected(
            level + " C6 input has the wrong presentation profile")
    document = _resolved_document(
        resolved, reference, level + " C6 presentation")
    try:
        DBS.validate_spec_v3(document)
    except Exception as exc:
        raise CausalFamilyIndependentC6Rejected(
            level + " C6 input is not exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            any(row[3] > 1 for row in document["N"]) or
            (level == "F" and document["R"])):
        raise CausalFamilyIndependentC6Rejected(
            level + " C6 input is outside the complete scalar profile")
    # Empty maps can be the complete strict-unit-normalized representation.
    # The independent kernel derives its required nonunit F/R matrix entries
    # from N and fails INPUT_INCOMPLETE on every absent required block/entry;
    # dictionary truthiness is therefore neither the completeness condition nor
    # a scientifically valid substitute for that independent reconstruction.
    return document


def _positive_object_receipt(resolved, reference, presentation, level):
    receipt = _resolved_document(
        resolved, reference, level + " ordinary object receipt")
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            level + " ordinary object receipt is invalid") from exc
    body = receipt["body"]
    expected = {
        "F": {
            "verifier_role": "primary_exact",
            "proposition_profile": "fusion-category-validity@v1",
        },
        "R": {
            "verifier_role": "dependent_exact",
            "proposition_profile": "braided-fusion-category-validity@v1",
        },
    }[level]
    allowed_execution_topologies = {
        "F": {
            ("exact-scalar-closed-object@v1", False),
            ("shared-process-local-batch-exact-scalar-closed-object@v1",
             False),
        },
        "R": {
            ("fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1",
             True),
            ("shared-process-local-batch-parent-dependent-scalar-or-matrix-"
             "hexagon@v1", False),
        },
    }[level]
    if (
            body["subject"] != presentation or
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            any(body[field] != value for field, value in expected.items()) or
            (body["verification_route_profile"], body["fresh_process"]) not in
                allowed_execution_topologies or
            (level == "F" and body["parent_receipt_ids"] != [])):
        raise CausalFamilyIndependentC6Rejected(
            level + " C6 input lacks its exact ordinary positive receipt")
    return receipt


def _package_inventory(resolved):
    if not isinstance(resolved, PACKAGE.ResolvedCausalFiniteFamilyPackage):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 requires a freshly reopened package")
    package = resolved.document
    if package["body"]["source_lane"] != "category_coordinates":
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 currently requires category coordinates")
    fusion_families = [
        family for family in package["body"]["families"]
        if family["family_kind"] == "fusion"]
    if len(fusion_families) != 1:
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 requires one exact F family")
    fusion = []
    fusion_by_id = {}
    for row in fusion_families[0]["presentations"]:
        reference = row["presentation"]
        spec = _package_spec(resolved, reference, "F")
        receipt = _positive_object_receipt(
            resolved, row["verification_receipt"], reference, "F")
        value = {
            "presentation": _copy_exact(reference),
            "spec": spec,
            "receipt": receipt,
            "receipt_reference": _copy_exact(row["verification_receipt"]),
        }
        if reference["artifact_id"] in fusion_by_id:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 repeats one F presentation")
        fusion.append(value)
        fusion_by_id[reference["artifact_id"]] = value
    if not fusion:
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 requires a nonempty F family")

    braided = []
    braided_ids = set()
    for family in package["body"]["families"]:
        if family["family_kind"] != "braiding":
            continue
        parent_reference = family["parent_fusion_presentation"]
        parent = fusion_by_id.get(parent_reference["artifact_id"])
        if parent is None or parent["presentation"] != parent_reference:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 R family changed its exact F parent")
        for row in family["presentations"]:
            reference = row["presentation"]
            if reference["artifact_id"] in braided_ids:
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 repeats one R presentation")
            braided_ids.add(reference["artifact_id"])
            spec = _package_spec(resolved, reference, "R")
            receipt = _positive_object_receipt(
                resolved, row["verification_receipt"], reference, "R")
            if receipt["body"]["parent_receipt_ids"] != [
                    parent["receipt"]["receipt_id"]]:
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 R receipt changed its F receipt")
            if any(
                    CI.canonical_bytes(spec[field]) !=
                        CI.canonical_bytes(parent["spec"][field])
                    for field in (
                        "schema", "indexing", "labels", "unit", "N", "F",
                        "unrecognised", "multiplicity_free")):
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 R presentation changed its F data")
            braided.append({
                "presentation": _copy_exact(reference),
                "parent_fusion_presentation": _copy_exact(parent_reference),
                "spec": spec,
                "receipt": receipt,
                "receipt_reference": _copy_exact(
                    row["verification_receipt"]),
            })
    fusion.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided.sort(key=lambda row: row["presentation"]["artifact_id"])
    return package, fusion, braided


def _matrix_transport(spec, *, include_r):
    try:
        DBS.validate_spec_v3(spec)
    except Exception as exc:
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 source is not exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 currently requires complete scalar input")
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
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 found a malformed scalar F key")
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
                raise CausalFamilyIndependentC6Rejected(
                    "explicit strict-unit F coordinate is contradictory")
            continue
        transported = "|".join(
            [token[part] for part in parts] + ["1", "1", "1", "1"])
        if transported in f_table:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 transport repeats an F coordinate")
        f_table[transported] = _copy_exact(spec["F"][key])

    r_table = {}
    if include_r:
        for key in sorted(spec["R"]):
            parts = key.split("|")
            if len(parts) != 3 or any(part not in token for part in parts):
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 found a malformed scalar R key")
            if unit in parts[:2]:
                # The scalar strict-unit braiding block is the identity.
                if spec["R"][key] != {"rat": [1, 1]}:
                    raise CausalFamilyIndependentC6Rejected(
                        "explicit strict-unit R coordinate is contradictory")
                continue
            transported = "|".join(
                [token[part] for part in parts] + ["1", "1"])
            if transported in r_table:
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 transport repeats an R coordinate")
            r_table[transported] = _copy_exact(spec["R"][key])

    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": (
            "causal-family-independent-c6-parent-bound-r" if include_r else
            "causal-family-independent-c6-parent-bound-f"),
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
    reference = CONTRACT.artifact_reference(
        "causal-family-independent-c6-%s-transport-sha256-%s" % (
            level.lower(), _sha256(raw)),
        schema, raw)
    return reference, raw


def _input_document(package_id, fusion, braided):
    f_documents = {}
    f_references = {}
    f_raw = {}
    fusion_rows = []
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        document = _matrix_transport(row["spec"], include_r=False)
        reference, raw = _transport_reference("F", document)
        f_documents[presentation_id] = document
        f_references[presentation_id] = reference
        f_raw[presentation_id] = raw
        fusion_rows.append({
            "presentation_id": presentation_id,
            "transport": document,
        })

    r_references = {}
    r_raw = {}
    braided_rows = []
    for row in braided:
        presentation_id = row["presentation"]["artifact_id"]
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        document = _matrix_transport(row["spec"], include_r=True)
        projection = _copy_exact(document)
        projection["ring"] = f_documents[parent_id]["ring"]
        projection["cat"] = f_documents[parent_id]["cat"]
        projection["R"] = {}
        if projection != f_documents[parent_id]:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 R transport changed its exact F parent")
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
        "package_id": package_id,
        "fusion_presentations": fusion_rows,
        "braided_presentations": braided_rows,
    }
    document = {
        "schema": INPUT_SCHEMA,
        **body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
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
            stage["outcome"] not in CONTRACT.RECEIPT_OUTCOMES or
            not isinstance(stage["detail"], str) or not stage["detail"]):
        raise CausalFamilyIndependentC6Rejected(label + " stage is malformed")
    return stage


def _validate_kernel(document, input_document):
    required = {
        "schema", "package_id", "fusion_results", "braided_results",
        "fusion_execution_count", "braided_presentation_count",
        "braided_attempt_count", "braided_kernel_execution_count",
        *_KERNEL_TRUE_FIELDS,
        *_KERNEL_FALSE_FIELDS,
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != KERNEL_SCHEMA or
            document["package_id"] != input_document["package_id"] or
            any(document[field] is not True
                for field in _KERNEL_TRUE_FIELDS) or
            any(document[field] is not False
                for field in _KERNEL_FALSE_FIELDS)):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 kernel crossed its boundary")
    fusion_input = input_document["fusion_presentations"]
    braided_input = input_document["braided_presentations"]
    fusion = document["fusion_results"]
    braided = document["braided_results"]
    if (
            not isinstance(fusion, list) or
            len(fusion) != len(fusion_input) or
            not isinstance(braided, list) or
            len(braided) != len(braided_input) or
            document["fusion_execution_count"] != len(fusion) or
            document["braided_presentation_count"] != len(braided)):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 kernel changed its presentation domain")
    fusion_stages = {}
    for source, result in zip(fusion_input, fusion):
        if (
                not isinstance(result, dict) or
                set(result) != {"presentation_id", "fusion"} or
                result["presentation_id"] != source["presentation_id"]):
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 kernel changed an F binding")
        fusion_stages[result["presentation_id"]] = _validate_stage(
            result["fusion"], "family independent C6 fusion")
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
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 kernel changed an R binding")
        parent = fusion_stages[result["parent_fusion_presentation_id"]]
        if result["fusion_parent"] != parent:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 kernel changed the proved F parent")
        if parent["outcome"] == "PROVED":
            attempted_r += 1
            _validate_stage(
                result["braided"], "family independent C6 braiding")
            if not isinstance(result["braided_kernel_executed"], bool):
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 R kernel execution flag changed")
            if result["braided_kernel_executed"]:
                executed_r += 1
            elif result["braided"]["outcome"] != "INPUT_INVALID":
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 skipped a valid R kernel outcome")
        elif (
                result["braided"] is not None or
                result["braided_kernel_executed"] is not False):
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 ran R after a non-positive F parent")
    if (
            document["braided_attempt_count"] != attempted_r or
            document["braided_kernel_execution_count"] != executed_r):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 R execution accounting changed")
    return document


def _run_kernel(input_state, runtime, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise CausalFamilyIndependentC6Unavailable(
            "family independent C6 exact runtime is unavailable")
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-causal-family-independent-c6-") as temporary:
            input_path = os.path.join(temporary, "family-input.json")
            runtime_path = os.path.join(temporary, "runtime.json")
            output_path = os.path.join(temporary, "kernel-output.json")
            with open(input_path, "xb") as handle:
                handle.write(input_state["raw"])
            with open(runtime_path, "xb") as handle:
                handle.write(CI.canonical_bytes(runtime))
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, _DRIVER,
                    input_path, runtime_path, output_path,
                ],
                cwd=_REPO, env=environment, check=False,
                stdout=subprocess.DEVNULL, stderr=None)
            if completed.returncode != 0 or not os.path.isfile(output_path):
                raise CausalFamilyIndependentC6Unavailable(
                    "family independent C6 kernel did not complete")
            with open(output_path, "rb") as handle:
                emitted = handle.read()
    except OSError as exc:
        raise CausalFamilyIndependentC6Unavailable(
            "family independent C6 process could not start") from exc
    try:
        document = CI.loads_exact_json(emitted.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 kernel emitted non-exact JSON") from exc
    _validate_kernel(document, input_state["document"])
    return document, CI.canonical_bytes(document)


def _predicate_plan(level):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-causal-package-scalar-transport-binding@v1",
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


def _f_trace(stage, input_reference, kernel_reference):
    return [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [input_reference],
    }, {
        "predicate_id": "fusion_coherence",
        "outcome": stage["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]


def _r_trace(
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


def _outcome_for_r(row):
    return (
        row["fusion_parent"]["outcome"]
        if row["fusion_parent"]["outcome"] != "PROVED" else
        row["braided"]["outcome"])


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "family independent C6 evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "family independent C6 artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


def _validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 result is not exact JSON") from exc
    required_body = {
        "activation", "authority", "source_lane", "source_package",
        "implementation", "runtime_contract", "kernel_input",
        "kernel_result", "fusion_replays", "braided_replays",
        "fusion_replay_count", "braided_replay_count",
        "all_presentations_independently_proved",
        "independent_c6_assurance_established", *_RESULT_TRUE_FIELDS,
        *_RESULT_FALSE_FIELDS,
    }
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "result_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != required_body):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "category_coordinates" or
            any(body[field] is not True for field in _RESULT_TRUE_FIELDS) or
            any(body[field] is not False for field in _RESULT_FALSE_FIELDS)):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 result crossed its claim boundary")
    for field, schema in (
            ("source_package", PACKAGE.SCHEMA),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("runtime_contract", RUNTIME.SCHEMA),
            ("kernel_input", INPUT_SCHEMA),
            ("kernel_result", KERNEL_SCHEMA)):
        _validate_reference(body[field], schema, "family C6 " + field)
    fusion = body["fusion_replays"]
    braided = body["braided_replays"]
    f_fields = {
        "presentation", "ordinary_receipt", "independent_receipt",
        "transport", "outcome"}
    r_fields = {
        "presentation", "parent_fusion_presentation", "ordinary_receipt",
        "independent_receipt", "independent_fusion_receipt", "transport",
        "outcome"}
    if (
            not isinstance(fusion, list) or not fusion or
            not isinstance(braided, list) or
            any(not isinstance(row, dict) or set(row) != f_fields
                for row in fusion) or
            any(not isinstance(row, dict) or set(row) != r_fields
                for row in braided) or
            fusion != sorted(
                fusion, key=lambda row: row["presentation"]["artifact_id"]) or
            braided != sorted(
                braided, key=lambda row: row["presentation"]["artifact_id"])):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 result rows are not canonical")
    f_by_id = {}
    presentation_ids = set()
    ordinary_receipt_ids = set()
    independent_receipt_ids = set()
    all_outcomes = []
    for level, rows in (("F", fusion), ("R", braided)):
        for row in rows:
            _validate_reference(
                row["presentation"],
                "complete-exact-nf-presentation@v1" if level == "F" else
                "complete-exact-nfr-presentation@v1",
                "family C6 presentation")
            _validate_reference(
                row["ordinary_receipt"], CONTRACT.RECEIPT_SCHEMA,
                "family C6 ordinary receipt")
            _validate_reference(
                row["independent_receipt"], CONTRACT.RECEIPT_SCHEMA,
                "family C6 independent receipt")
            _validate_reference(
                row["transport"],
                F_TRANSPORT_SCHEMA if level == "F" else R_TRANSPORT_SCHEMA,
                "family C6 transport")
            if row["outcome"] not in CONTRACT.RECEIPT_OUTCOMES:
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 result has an unknown outcome")
            all_outcomes.append(row["outcome"])
            presentation_id = row["presentation"]["artifact_id"]
            ordinary_receipt_id = row["ordinary_receipt"]["artifact_id"]
            independent_receipt_id = row["independent_receipt"]["artifact_id"]
            if (
                    presentation_id in presentation_ids or
                    ordinary_receipt_id in ordinary_receipt_ids or
                    independent_receipt_id in independent_receipt_ids):
                raise CausalFamilyIndependentC6Rejected(
                    "family independent C6 repeats a presentation or its "
                    "ordinary/independent receipt")
            presentation_ids.add(presentation_id)
            ordinary_receipt_ids.add(ordinary_receipt_id)
            independent_receipt_ids.add(independent_receipt_id)
            if level == "F":
                f_by_id[presentation_id] = row
            else:
                _validate_reference(
                    row["parent_fusion_presentation"],
                    "complete-exact-nf-presentation@v1",
                    "family C6 R parent")
                parent_id = row["parent_fusion_presentation"]["artifact_id"]
                parent = f_by_id.get(parent_id)
                if (
                        parent is None or
                        row["parent_fusion_presentation"] !=
                            parent["presentation"] or
                        row["independent_fusion_receipt"] !=
                            parent["independent_receipt"]):
                    raise CausalFamilyIndependentC6Rejected(
                        "family independent C6 R row changed its proved F parent")
    all_proved = bool(all_outcomes) and all(
        outcome == "PROVED" for outcome in all_outcomes)
    if (
            body["fusion_replay_count"] != len(fusion) or
            body["braided_replay_count"] != len(braided) or
            body["all_presentations_independently_proved"] is not all_proved or
            body["independent_c6_assurance_established"] is not all_proved):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 assurance accounting changed")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalFamilyIndependentC6Rejected(
            "family independent C6 result address changed")
    return exact


class CausalFamilyIndependentC6Execution:
    """Process-local independent C6 result and exact evidence closure."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalFamilyIndependentC6Rejected(
                "family independent C6 execution lacks its exact factory")
        validated = _validate_result(result)
        object.__setattr__(
            self, "_result_raw", CI.canonical_bytes(validated))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("family independent C6 is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("family independent C6 is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("family independent C6 is process-local")

    @property
    def result(self):
        return CI.loads_exact_json(self._result_raw.decode("utf-8"))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalFamilyIndependentC6Rejected(
                "artifact is outside this family independent C6 execution") \
                from exc


def execute_family_independent_c6(resolved_package, *, environment=None):
    """Independently replay C6 for every scalar presentation in one package."""
    package, fusion, braided = _package_inventory(resolved_package)
    input_state = _input_document(package["package_id"], fusion, braided)
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = _implementation_snapshot()
    clean = _scrubbed_environment(environment)
    try:
        runtime = RUNTIME.observe(
            clean, observation_context=RUNTIME.OBSERVATION_CONTEXT,
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise CausalFamilyIndependentC6Unavailable(
            "family independent C6 runtime could not be attested") from exc
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    kernel, kernel_raw = _run_kernel(input_state, runtime, clean)
    kernel_reference = CONTRACT.artifact_reference(
        KERNEL_PREFIX + _sha256(kernel_raw), KERNEL_SCHEMA, kernel_raw)

    f_kernel = {
        row["presentation_id"]: row for row in kernel["fusion_results"]}
    r_kernel = {
        row["presentation_id"]: row for row in kernel["braided_results"]}
    f_receipts = {}
    f_receipt_references = {}
    receipt_raw = {}
    for row in fusion:
        presentation_id = row["presentation"]["artifact_id"]
        primary = row["receipt"]
        primary_implementation = primary["body"]["implementation"]
        if primary_implementation["artifact_id"] == implementation_reference[
                "artifact_id"]:
            raise CausalFamilyIndependentC6Rejected(
                "primary implementation was presented as independent C6")
        stage = f_kernel[presentation_id]["fusion"]
        trace = _f_trace(stage, input_state["reference"], kernel_reference)
        receipt = CONTRACT.build_independent_object_receipt(
            subject=row["presentation"],
            proposition_profile=_PROPOSITION_PROFILE["F"],
            verification_route_profile=_ROUTE_PROFILE["F"],
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary_implementation["artifact_id"],
            predicate_plan=_predicate_plan("F"),
            execution_trace=trace,
            outcome=stage["outcome"])
        raw = CI.canonical_bytes(receipt)
        reference = CONTRACT.document_reference(receipt)
        f_receipts[presentation_id] = receipt
        f_receipt_references[presentation_id] = reference
        receipt_raw[reference["artifact_id"]] = (reference, raw)

    r_receipts = {}
    r_receipt_references = {}
    for row in braided:
        presentation_id = row["presentation"]["artifact_id"]
        parent_id = row["parent_fusion_presentation"]["artifact_id"]
        primary = row["receipt"]
        primary_implementation = primary["body"]["implementation"]
        if primary_implementation["artifact_id"] == implementation_reference[
                "artifact_id"]:
            raise CausalFamilyIndependentC6Rejected(
                "primary implementation was presented as independent C6")
        kernel_row = r_kernel[presentation_id]
        trace = _r_trace(
            kernel_row["fusion_parent"], kernel_row["braided"],
            input_state["reference"], kernel_reference,
            f_receipt_references[parent_id])
        outcome = _outcome_for_r(kernel_row)
        receipt = CONTRACT.build_independent_object_receipt(
            subject=row["presentation"],
            proposition_profile=_PROPOSITION_PROFILE["R"],
            verification_route_profile=_ROUTE_PROFILE["R"],
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary_implementation["artifact_id"],
            predicate_plan=_predicate_plan("R"),
            execution_trace=trace,
            outcome=outcome)
        raw = CI.canonical_bytes(receipt)
        reference = CONTRACT.document_reference(receipt)
        r_receipts[presentation_id] = receipt
        r_receipt_references[presentation_id] = reference
        receipt_raw[reference["artifact_id"]] = (reference, raw)

    fusion_rows = [{
        "presentation": row["presentation"],
        "ordinary_receipt": row["receipt_reference"],
        "independent_receipt": f_receipt_references[
            row["presentation"]["artifact_id"]],
        "transport": input_state["f_references"][
            row["presentation"]["artifact_id"]],
        "outcome": f_receipts[row["presentation"]["artifact_id"]][
            "body"]["outcome"],
    } for row in fusion]
    braided_rows = [{
        "presentation": row["presentation"],
        "parent_fusion_presentation": row["parent_fusion_presentation"],
        "ordinary_receipt": row["receipt_reference"],
        "independent_receipt": r_receipt_references[
            row["presentation"]["artifact_id"]],
        "independent_fusion_receipt": f_receipt_references[
            row["parent_fusion_presentation"]["artifact_id"]],
        "transport": input_state["r_references"][
            row["presentation"]["artifact_id"]],
        "outcome": r_receipts[row["presentation"]["artifact_id"]][
            "body"]["outcome"],
    } for row in braided]
    fusion_rows.sort(key=lambda row: row["presentation"]["artifact_id"])
    braided_rows.sort(key=lambda row: row["presentation"]["artifact_id"])
    all_proved = all(
        row["outcome"] == "PROVED"
        for row in fusion_rows + braided_rows)
    package_raw = CI.canonical_bytes(package)
    package_reference = CONTRACT.artifact_reference(
        package["package_id"], PACKAGE.SCHEMA, package_raw)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": package["body"]["source_lane"],
        "source_package": package_reference,
        "implementation": implementation_reference,
        "runtime_contract": runtime_reference,
        "kernel_input": input_state["reference"],
        "kernel_result": kernel_reference,
        "fusion_replays": fusion_rows,
        "braided_replays": braided_rows,
        "fusion_replay_count": len(fusion_rows),
        "braided_replay_count": len(braided_rows),
        "all_presentations_independently_proved": all_proved,
        "independent_c6_assurance_established": all_proved,
        **{field: True for field in _RESULT_TRUE_FIELDS},
        **{field: False for field in _RESULT_FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }

    artifacts = {}
    _put_artifact(artifacts, package_reference, package_raw)
    package_index = {
        reference["artifact_id"]: reference
        for reference in package["body"]["artifact_index"]}
    for artifact_id in resolved_package.artifact_ids:
        _put_artifact(
            artifacts, package_index[artifact_id],
            resolved_package.artifact_bytes(artifact_id))
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for component in implementation["body"]["components"]:
        _put_artifact(
            artifacts, component["artifact"],
            sources[component["logical_name"]])
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    _put_artifact(
        artifacts, input_state["reference"], input_state["raw"])
    _put_artifact(artifacts, kernel_reference, kernel_raw)
    for presentation_id, reference in input_state["f_references"].items():
        _put_artifact(
            artifacts, reference, input_state["f_raw"][presentation_id])
    for presentation_id, reference in input_state["r_references"].items():
        _put_artifact(
            artifacts, reference, input_state["r_raw"][presentation_id])
    for reference, raw in receipt_raw.values():
        _put_artifact(artifacts, reference, raw)
    result_raw = CI.canonical_bytes(result)
    result_reference = CONTRACT.artifact_reference(
        result["result_id"], SCHEMA, result_raw)
    _put_artifact(artifacts, result_reference, result_raw)
    return CausalFamilyIndependentC6Execution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)


def validate_result(document):
    return _validate_result(document)


def result_reference(document):
    validated = _validate_result(document)
    raw = CI.canonical_bytes(validated)
    return CONTRACT.artifact_reference(
        validated["result_id"], SCHEMA, raw)
