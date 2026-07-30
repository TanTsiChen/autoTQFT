"""Proposal-only scalar pivotal-child semantic identity for ADR 0034.

This resolver consumes one complete proved-valid multiplicity-free pivotal
presentation and identifies it under the exact stabilizer of its complete F
parent.  It does not enumerate pivotal structures, certify a complete child
set, or apply the scalar rule to genuine multiplicity.
"""

import os
import subprocess
import tempfile

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_pivotal_primary_artifact as PIVOTAL
import atlas_subject_artifact_registry_v8 as ARTIFACT_CONTRACT
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import scalar_refinement_artifact as REFINEMENT


KERNEL_SCHEMA = "atlas-pivotal-scalar-subject-kernel@v1-candidate"
RESOLUTION_SCHEMA = "atlas-pivotal-scalar-subject-resolution@v1-candidate"
KERNEL_INPUT_SCHEMA = "atlas-pivotal-scalar-subject-input@v1-candidate"
EQUIVALENCE_RULESET = "equivalence@v1-parent-stabilizer@v1"
PARENT_EQUIVALENCE_RULESET = "equivalence@v1"
CANONICALIZATION = "canonical-parent-signature-minimizer-orbit@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_pivotal_scalar_subject_driver.jl")

# The scalar F orbit and stabilizer use the complete character-lattice
# classifier.  The child coordinate orbit then retains every minimizer of that
# parent signature; this is not a sample of automorphisms and not Aut(N).
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    base_document=PIVOTAL._ARTIFACT_REGISTRY,
    identity_document=PIVOTAL._IDENTITY_REGISTRY)
# The load above already validated the exact v8 document and predecessor
# chain.  Re-entering pivotal_binding(document) would repeat the same pure
# validation before any scientific work.
_PIVOTAL_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["replacement_bindings"][0]))
_SCALAR_RESOLUTION, _MATRIX_RESOLUTION = (
    _PIVOTAL_BINDING["semantic_subject_resolution"])
_SCALAR_PROFILE = _SCALAR_RESOLUTION["identity_profile"]
if (
        _SCALAR_RESOLUTION != {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "content_bound_candidate_available_not_released",
            "identity_profile": {
                "object_kind": "categorical_refinement_child",
                "identity_profile": "pivotal-refinement-child-key@v1",
                "equivalence_ruleset": EQUIVALENCE_RULESET,
            },
        } or
        _MATRIX_RESOLUTION != {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        } or
        _PIVOTAL_BINDING["scalar_equivalence_profile"] != {
            "ruleset": EQUIVALENCE_RULESET,
            "scope": (
                "multiplicity-free-pivotal-structures-on-skeletal-complex-"
                "fusion-categories@v1"),
            "input_requirement": (
                "proved-valid-complete-scalar-pivotal-presentation-with-"
                "exact-f-parent@v1"),
            "parent_identity_profile": {
                "object_kind": "categorical_spine",
                "identity_profile": "spine-canonical-key@v3",
                "equivalence_ruleset": PARENT_EQUIVALENCE_RULESET,
            },
            "parent_stabilizer": (
                "all-based-ring-relabelings-returning-complete-f-to-the-"
                "same-exact-scalar-gauge-orbit@v1"),
            "canonicalization": CANONICALIZATION,
            "semantic_identity": "pivotal-refinement-child-key@v1",
            "global_child_set_disposition":
                "not-computed-by-single-child-resolver",
            "matrix_disposition":
                "fail-closed-to-general-matrix-equivalence-v2",
        }):
    raise RuntimeError(
        "scalar pivotal identity implementation differs from its contract")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _sparse_n(parent_payload):
    labels = parent_payload["basis_labels"]
    rank = len(labels)
    return [
        [labels[a], labels[b], labels[c], value]
        for a in range(rank) for b in range(rank) for c in range(rank)
        if (value := parent_payload["coefficients"][
            (a * rank + b) * rank + c]) > 0
    ]


def _scalar_f_transport(logical_identity):
    """Independently reconstruct the complete scalar strict-unit F spec."""
    F_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    parent = payload["n_logical_presentation"]["payload"]
    if any(value > 1 for value in parent["coefficients"]):
        raise ValueError(
            "genuine multiplicity requires unresolved matrix equivalence@v2")
    labels = payload["basis_labels"]
    tokens = ["o%d" % index for index in range(len(labels))]
    token = dict(zip(labels, tokens))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            continue
        if any(entry[field] != 1 for field in (
                "alpha", "beta", "gamma", "delta")):
            raise ValueError(
                "multiplicity-free F coordinate has a non-scalar basis index")
        key = "|".join(
            token[entry[field]]
            for field in ("a", "b", "c", "d", "e", "f"))
        if key in table:
            raise ValueError("scalar F transport repeats one logical coordinate")
        table[key] = _copy_exact(entry["value"])
    expected_count = payload["independent_nonunit_coordinate_count"]
    if len(table) != expected_count:
        raise ValueError("scalar F transport is not coordinate-complete")
    document = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "parent-bound-scalar-pivotal-artifact",
        "cat": "proved-valid-pivotal-parent-presentation",
        "labels": tokens,
        "unit": token[unit],
        "N": [
            [token[a], token[b], token[c], value]
            for a, b, c, value in _sparse_n(parent)
        ],
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    DBS.validate_spec_v3(document)
    return document


def _validate_f_signature(signature, coordinate_count):
    """Validate the exact parent signature envelope, not its mathematics."""
    if not isinstance(signature, str):
        raise RuntimeError("scalar pivotal parent lacks a canonical F signature")
    document = CI.loads_exact_json(signature)
    if CI.canonical_json(document) != signature:
        raise RuntimeError("scalar pivotal parent signature is not canonical JSON")
    required = {
        "schema", "lattice_canonicalization", "support_pattern",
        "saturated_kernel_basis", "invariant_vector",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != "scalar-gauge-orbit-signature@v2" or
            document["lattice_canonicalization"] !=
                "autotqft-saturated-row-hnf@v1" or
            not isinstance(document["support_pattern"], list) or
            len(document["support_pattern"]) != coordinate_count or
            any(
                not isinstance(value, int) or isinstance(value, bool) or
                value not in (0, 1)
                for value in document["support_pattern"]) or
            not isinstance(document["saturated_kernel_basis"], list) or
            not isinstance(document["invariant_vector"], list) or
            len(document["saturated_kernel_basis"]) !=
                len(document["invariant_vector"])):
        raise RuntimeError("scalar pivotal parent signature shape changed")
    support_size = sum(document["support_pattern"])
    for row in document["saturated_kernel_basis"]:
        if (
                not isinstance(row, list) or len(row) != support_size or
                any(not isinstance(value, int) or isinstance(value, bool)
                    for value in row)):
            raise RuntimeError(
                "scalar pivotal parent lattice basis is malformed")
    for value in document["invariant_vector"]:
        F_ARTIFACT._validate_algnum(value)
    return document


def _transport(logical_identity):
    PIVOTAL.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    f_parent = payload["f_logical_presentation"]
    n_parent = f_parent["payload"]["n_logical_presentation"]["payload"]
    if any(value > 1 for value in n_parent["coefficients"]):
        raise ValueError(
            "genuine multiplicity requires unresolved matrix equivalence@v2")
    spec = _scalar_f_transport(f_parent)
    labels = payload["basis_labels"]
    tokens = spec["labels"]
    if len(labels) != len(tokens):
        raise ValueError("scalar pivotal transport changed the parent rank")
    token = dict(zip(labels, tokens))
    coordinates = {}
    for row in payload["coordinates"]:
        mapped = token[row["label"]]
        if mapped in coordinates:
            raise ValueError("scalar pivotal transport repeats one coordinate")
        coordinates[mapped] = _copy_exact(row["value"])
    if set(coordinates) != set(tokens):
        raise ValueError("scalar pivotal transport is not coordinate-complete")
    return spec, {
        "schema": KERNEL_INPUT_SCHEMA,
        "coordinates": coordinates,
    }


def _run_kernel(logical_identity):
    spec, child = _transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for scalar "
            "pivotal identity")
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "scalar-f-parent.spec.json")
        child_path = os.path.join(temporary, "pivotal-child.json")
        with open(spec_path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        with open(child_path, "wb") as handle:
            handle.write(CI.canonical_bytes(child))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                JULIA_DRIVER,
                spec_path,
                child_path,
            ],
            cwd=_REPO,
            text=True,
            capture_output=True,
            check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise RuntimeError("scalar pivotal identity kernel failed" + suffix)
    return CI.loads_exact_json(completed.stdout)


def _parent_from_child(subject):
    payload = subject["payload"]
    reference = payload.get("parent")
    K2.validate_identity_reference(reference)
    return reference["canonical_identity"]


def _validate_kernel(kernel, proposition_identity):
    required = {
        "schema", "profile_outcome", "pivotal_local_outcome",
        "equivalence_ruleset", "parent_equivalence_ruleset",
        "canonicalization", "complete_f_coordinate_universe",
        "complete_pivotal_coordinate_universe", "scalar_f_coordinate_count",
        "simple_coordinate_count", "parent_stabilizer_coordinate_orbit_size",
        "fusion_parent_subject", "semantic_subject",
        "global_refinement_enumeration_computed",
        "independent_mathematical_replay", "released_authority",
        "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != required or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["pivotal_local_outcome"] != "PROVED" or
            kernel["equivalence_ruleset"] != EQUIVALENCE_RULESET or
            kernel["parent_equivalence_ruleset"] !=
                PARENT_EQUIVALENCE_RULESET or
            kernel["canonicalization"] != CANONICALIZATION or
            kernel["complete_f_coordinate_universe"] is not True or
            kernel["complete_pivotal_coordinate_universe"] is not True or
            not isinstance(kernel["scalar_f_coordinate_count"], int) or
            isinstance(kernel["scalar_f_coordinate_count"], bool) or
            kernel["scalar_f_coordinate_count"] < 0 or
            any(
                not isinstance(kernel[field], int) or
                isinstance(kernel[field], bool) or kernel[field] < 1
                for field in (
                    "simple_coordinate_count",
                    "parent_stabilizer_coordinate_orbit_size")) or
            kernel["global_refinement_enumeration_computed"] is not False or
            kernel["independent_mathematical_replay"] is not False or
            kernel["released_authority"] is not False or
            kernel["product_authority"] is not False):
        raise RuntimeError(
            "scalar pivotal identity kernel emitted an invalid receipt")

    pivotal_payload = proposition_identity["payload"]
    logical_payload = pivotal_payload["logical_presentation"]["payload"]
    f_logical = logical_payload["f_logical_presentation"]
    f_payload = f_logical["payload"]
    n_payload = f_payload["n_logical_presentation"]["payload"]
    rank = len(n_payload["basis_labels"])
    if (
            kernel["simple_coordinate_count"] != rank or
            kernel["scalar_f_coordinate_count"] !=
                f_payload["independent_nonunit_coordinate_count"]):
        raise RuntimeError(
            "scalar pivotal kernel changed a complete coordinate universe")

    parent = kernel["fusion_parent_subject"]
    K2.validate_spine_identity(parent, expected_level="F")
    signature = parent["payload"]["canonical_f_orbit_signature"]
    _validate_f_signature(
        signature, kernel["scalar_f_coordinate_count"])
    expected_parent = K2.mint_spine_identity(
        "F", n_payload["basis_labels"], n_payload["unit_label"],
        _sparse_n(n_payload),
        canonical_f_orbit_signature=signature)
    if not _same_identity(parent, expected_parent):
        raise RuntimeError(
            "Python and Julia scalar pivotal parent identities disagree")
    f_proposition = pivotal_payload["f_validity_proposition"]["payload"]
    if not _same_identity(
            parent["payload"]["based_ring_identity"],
            f_proposition["based_ring_semantic_parent"]):
        raise RuntimeError(
            "scalar pivotal identity changed its exact based-ring parent")

    subject = kernel["semantic_subject"]
    REFINEMENT._validate_child_identity(
        subject, kind="pivotal", rank=rank, parent_identity=parent)
    if not _same_identity(_parent_from_child(subject), parent):
        raise RuntimeError(
            "scalar pivotal child changed its fusion-parent subject")
    orbit = subject["payload"][
        "canonical_parent_minimizer_coordinate_orbit"]
    if kernel["parent_stabilizer_coordinate_orbit_size"] != len(orbit):
        raise RuntimeError(
            "scalar pivotal child orbit-size receipt changed")
    return parent, subject


def _resolve_scalar_subject_from_validated_proposition(
        proposition_identity, validation_context):
    """Resolve a freshly validated exact proposition without replaying it.

    The context is a nonserializable, same-process capability issued by the
    pivotal validator only after complete local mathematics.  Exact canonical
    bytes must still match; this route grants no persistent or release
    authority and does not skip the scalar identity kernel.
    """
    PIVOTAL._require_pivotal_validity_context(
        proposition_identity, validation_context)
    payload = proposition_identity["payload"]
    resolution = payload["semantic_identity_resolution"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is not None or
            resolution != {
                "required": True,
                "computed": False,
                "genuine_multiplicity": False,
                "status": (
                    "PENDING_CONTENT_BOUND_PIVOTAL_PARENT_STABILIZER_"
                    "EQUIVALENCE_COMPONENT"),
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity requires unresolved matrix "
                "equivalence@v2")
        raise ValueError(
            "scalar pivotal subject requires a proved-valid unresolved "
            "scalar proposition")
    kernel = _run_kernel(payload["logical_presentation"])
    parent, subject = _validate_kernel(kernel, proposition_identity)
    return {
        "schema": RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(proposition_identity),
        "kernel_receipt": _copy_exact(kernel),
        "fusion_parent_subject": _copy_exact(parent),
        "semantic_subject": _copy_exact(subject),
        "equivalence_required": True,
        "equivalence_computed": True,
        "global_refinement_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }


def resolve_scalar_subject(proposition_identity):
    """Replay one scalar pivotal child and its exact parent-stabilizer key."""
    _identity, context = (
        PIVOTAL._validate_validity_proposition_with_context(
            proposition_identity))
    return _resolve_scalar_subject_from_validated_proposition(
        proposition_identity, context)


def semantic_subject_from_proposition(proposition_identity):
    return resolve_scalar_subject(proposition_identity)["semantic_subject"]


def validate_subject_from_proposition(
        proposition_identity, semantic_subject):
    expected = semantic_subject_from_proposition(proposition_identity)
    if not _same_identity(semantic_subject, expected):
        raise ValueError(
            "scalar pivotal semantic subject does not replay exactly")
    return semantic_subject
