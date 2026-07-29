"""Proposal-only scalar F semantic identity resolver for ADR 0034.

Only a complete, proved-valid multiplicity-free F presentation may enter this
component.  The Julia kernel computes its exact ``Aut(N) ⋉ Gauge`` orbit key;
Python independently remints the full collision-safe spine envelope and checks
its based-ring parent.  Genuine multiplicity fails closed to the unresolved
general ``equivalence@v2`` lane.
"""

import os
import subprocess
import tempfile

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_subject_artifact_registry_v4 as ARTIFACT_CONTRACT
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_artifact_v3 as IDENTITIES
import kb_identity_v2 as K2


KERNEL_SCHEMA = "atlas-f-scalar-subject-kernel@v1-candidate"
RESOLUTION_SCHEMA = "atlas-f-scalar-subject-resolution@v1-candidate"
EQUIVALENCE_RULESET = "equivalence@v1"
CANONICALIZATION = (
    "canonical-based-ring-aut-n-saturated-character-lattice@v1")
GAUGE_SIGNATURE_SCHEMA = "scalar-gauge-orbit-signature@v2"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_f_scalar_subject_driver.jl")

# The multiplicity-free branch uses the support-plus-character-lattice
# classifier and the final Aut(N) sweep of Hagge--Titsworth, Theorems
# 1.2--1.3 and Corollary 1.4.  Local validity and the complete coordinate
# universe are rechecked here; genuine multiplicity is outside that theorem
# application and fails closed.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_F_BINDING = ARTIFACT_CONTRACT.f_binding(_ARTIFACT_REGISTRY)
_SCALAR_RESOLUTION, _MATRIX_RESOLUTION = (
    _F_BINDING["semantic_subject_resolution"])
_SCALAR_PROFILE = _SCALAR_RESOLUTION["identity_profile"]
if (
        _SCALAR_RESOLUTION != {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "content_bound_candidate_available_not_released",
            "identity_profile": {
                "object_kind": "categorical_spine",
                "identity_profile": "spine-canonical-key@v3",
                "equivalence_ruleset": EQUIVALENCE_RULESET,
            },
        } or
        _MATRIX_RESOLUTION != {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_equivalence_v2",
            "identity_profile": None,
        } or
        _F_BINDING["scalar_equivalence_profile"] != {
            "ruleset": EQUIVALENCE_RULESET,
            "scope":
                "multiplicity-free-skeletal-complex-fusion-categories@v1",
            "input_requirement":
                "proved-valid-complete-scalar-f-logical-presentation@v1",
            "canonicalization": CANONICALIZATION,
            "gauge_signature": GAUGE_SIGNATURE_SCHEMA,
            "semantic_identity": "spine-canonical-key@v3",
            "matrix_disposition":
                "fail-closed-to-general-equivalence-v2",
        }):
    raise RuntimeError(
        "scalar F identity implementation differs from its artifact contract")

_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITIES.load_registry(
    expected_semantic_sha256=IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_SEMANTIC_ENTRY = IDENTITIES.resolve_profile(
    _IDENTITY_REGISTRY, **_SCALAR_PROFILE,
    expected_registry_semantic_sha256=
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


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


def _scalar_transport(logical_identity):
    F_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    parent = payload["n_logical_presentation"]["payload"]
    if any(value > 1 for value in parent["coefficients"]):
        raise ValueError(
            "genuine multiplicity requires unresolved equivalence@v2")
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
    rows = [
        [token[a], token[b], token[c], value]
        for a, b, c, value in _sparse_n(parent)
    ]
    document = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "parent-bound-scalar-f-artifact",
        "cat": "proved-valid-candidate-presentation",
        "labels": tokens,
        "unit": token[unit],
        "N": rows,
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    DBS.validate_spec_v3(document)
    return document


def _run_kernel(logical_identity):
    document = _scalar_transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for scalar F identity")
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "scalar-f.spec.json")
        with open(path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                JULIA_DRIVER,
                path,
            ],
            cwd=_REPO,
            text=True,
            capture_output=True,
            check=False)
    if completed.returncode != 0:
        detail = completed.stderr.strip().splitlines()
        suffix = ": " + detail[-1] if detail else ""
        raise RuntimeError("scalar F identity kernel failed" + suffix)
    return CI.loads_exact_json(completed.stdout)


def _validate_signature(signature, coordinate_count):
    if not isinstance(signature, str):
        raise RuntimeError("scalar F subject lacks a canonical signature")
    document = CI.loads_exact_json(signature)
    if CI.canonical_json(document) != signature:
        raise RuntimeError("scalar F orbit signature is not canonical JSON")
    required = {
        "schema", "lattice_canonicalization", "support_pattern",
        "saturated_kernel_basis", "invariant_vector",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document["schema"] != GAUGE_SIGNATURE_SCHEMA or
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
        raise RuntimeError("scalar F orbit signature shape changed")
    support_size = sum(document["support_pattern"])
    for row in document["saturated_kernel_basis"]:
        if (
                not isinstance(row, list) or
                len(row) != support_size or
                any(not isinstance(value, int) or isinstance(value, bool)
                    for value in row)):
            raise RuntimeError("scalar F orbit lattice basis is malformed")
    for value in document["invariant_vector"]:
        F_ARTIFACT._validate_algnum(value)
    return document


def _validate_kernel(kernel, proposition_identity):
    required = {
        "schema", "profile_outcome", "equivalence_ruleset",
        "canonicalization", "gauge_signature_schema",
        "complete_coordinate_universe", "scalar_coordinate_count",
        "based_ring_automorphism_order", "semantic_subject",
        "released_authority", "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != required or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["equivalence_ruleset"] != EQUIVALENCE_RULESET or
            kernel["canonicalization"] != CANONICALIZATION or
            kernel["gauge_signature_schema"] != GAUGE_SIGNATURE_SCHEMA or
            kernel["complete_coordinate_universe"] is not True or
            not isinstance(kernel["scalar_coordinate_count"], int) or
            isinstance(kernel["scalar_coordinate_count"], bool) or
            kernel["scalar_coordinate_count"] < 0 or
            not isinstance(kernel["based_ring_automorphism_order"], int) or
            isinstance(kernel["based_ring_automorphism_order"], bool) or
            kernel["based_ring_automorphism_order"] < 1 or
            kernel["released_authority"] is not False or
            kernel["product_authority"] is not False):
        raise RuntimeError("scalar F identity kernel emitted an invalid receipt")

    proposition_payload = proposition_identity["payload"]
    logical = proposition_payload["logical_presentation"]
    logical_payload = logical["payload"]
    if kernel["scalar_coordinate_count"] != logical_payload[
            "independent_nonunit_coordinate_count"]:
        raise RuntimeError("scalar F identity kernel changed its coordinate domain")
    subject = kernel["semantic_subject"]
    IDENTITIES.validate_registered_identity(
        _IDENTITY_REGISTRY, _SCALAR_PROFILE, subject,
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    K2.validate_spine_identity(subject, expected_level="F")
    signature = subject["payload"]["canonical_f_orbit_signature"]
    _validate_signature(signature, kernel["scalar_coordinate_count"])

    parent_payload = logical_payload["n_logical_presentation"]["payload"]
    expected = K2.mint_spine_identity(
        "F",
        parent_payload["basis_labels"],
        parent_payload["unit_label"],
        _sparse_n(parent_payload),
        canonical_f_orbit_signature=signature)
    if not _same_identity(subject, expected):
        raise RuntimeError("Python and Julia scalar F full identities disagree")
    based_ring_parent = proposition_payload["based_ring_semantic_parent"]
    if not _same_identity(
            subject["payload"]["based_ring_identity"], based_ring_parent):
        raise RuntimeError("scalar F semantic subject changed its based-ring parent")
    if kernel["based_ring_automorphism_order"] != based_ring_parent[
            "payload"]["automorphism_order"]:
        raise RuntimeError("scalar F identity automorphism census changed")
    return subject


def resolve_scalar_subject(proposition_identity):
    """Replay local validity and exact scalar equivalence into one subject."""
    F_ARTIFACT.validate_validity_proposition(proposition_identity)
    payload = proposition_identity["payload"]
    resolution = payload["semantic_identity_resolution"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is not None or
            resolution != {
                "required": True,
                "computed": False,
                "genuine_multiplicity": False,
                "status":
                    "PENDING_CONTENT_BOUND_SCALAR_EQUIVALENCE_COMPONENT",
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity requires unresolved equivalence@v2")
        raise ValueError(
            "scalar F subject requires a proved-valid unresolved proposition")
    kernel = _run_kernel(payload["logical_presentation"])
    subject = _validate_kernel(kernel, proposition_identity)
    return {
        "schema": RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(proposition_identity),
        "kernel_receipt": _copy_exact(kernel),
        "semantic_subject": _copy_exact(subject),
        "equivalence_required": True,
        "equivalence_computed": True,
        "released_authority": False,
        "product_authority": False,
    }


def semantic_subject_from_proposition(proposition_identity):
    return resolve_scalar_subject(proposition_identity)["semantic_subject"]


def validate_subject_from_proposition(
        proposition_identity, semantic_subject):
    expected = semantic_subject_from_proposition(proposition_identity)
    if not _same_identity(semantic_subject, expected):
        raise ValueError(
            "scalar F semantic subject does not replay from its proposition")
    return semantic_subject
