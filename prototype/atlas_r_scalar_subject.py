"""Proposal-only scalar joint F/R semantic identity for ADR 0034.

Only a complete, proved-valid multiplicity-free R presentation may enter this
component.  The R proposition first freshly replays its embedded exact F
proposition.  A Julia kernel then rechecks the braided presentation, computes
the exact fusion parent, and computes the canonical ``Aut(N) semidirect Gauge``
orbit identity of the single ``(F,R)`` point.  The existing scalar-F full-
envelope validator independently checks that projected parent without a second
Julia run.  This is not an enumeration of all braidings and not an exhaustive
partition of a solution family.
"""

import os
import subprocess
import tempfile

import atlas_f_scalar_subject as F_SUBJECT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_subject_artifact_current_candidate as ARTIFACT_CONTRACT
import canonical_gauge_lattice as GAUGE_LATTICE
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_current_candidate as IDENTITIES
import kb_identity_v2 as K2


KERNEL_SCHEMA = "atlas-r-scalar-subject-kernel@v1-candidate"
RESOLUTION_SCHEMA = "atlas-r-scalar-subject-resolution@v1-candidate"
FUSION_EQUIVALENCE_RULESET = "equivalence@v1"
BRAIDED_EQUIVALENCE_RULESET = "equivalence@v1-joint-fr-gauge@2"
CANONICALIZATION = (
    "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1")
GAUGE_SIGNATURE_SCHEMA = "scalar-gauge-orbit-signature@v2"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_r_scalar_subject_driver.jl")

# Davidovich--Hagge--Wang Section 4.1 gives the simultaneous F/R gauge
# action, based-ring relabeling action, and orbit/equivalence correspondence.
# Hagge--Titsworth gives the multiplicity-free character-lattice classifier.
# On the fixed support, the joint extension used here is the same diagonal
# algebraic-torus statement applied to the concatenated F/R character matrix;
# the saturated integer left kernel is independently reconstructed below.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1

_ARTIFACT_REGISTRY = (
    ARTIFACT_CONTRACT.open_default_current_subject_artifact_registry())
_R_BINDING = _ARTIFACT_REGISTRY.resolve_artifact_binding("r_coordinates")
_SCALAR_RESOLUTION, _MATRIX_RESOLUTION = (
    _R_BINDING["semantic_subject_resolution"])
_SCALAR_PROFILE = _SCALAR_RESOLUTION["identity_profile"]
if (
        _SCALAR_RESOLUTION != {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "content_bound_candidate_available_not_released",
            "identity_profile": {
                "object_kind": "categorical_spine",
                "identity_profile": "spine-canonical-key@v3",
                "equivalence_ruleset": BRAIDED_EQUIVALENCE_RULESET,
            },
        } or
        _MATRIX_RESOLUTION != {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        } or
        _R_BINDING["scalar_joint_equivalence_profile"] != {
            "ruleset": BRAIDED_EQUIVALENCE_RULESET,
            "fusion_parent_ruleset": FUSION_EQUIVALENCE_RULESET,
            "scope": (
                "multiplicity-free-skeletal-complex-braided-fusion-"
                "categories@v1"),
            "input_requirement": (
                "proved-valid-complete-scalar-r-logical-presentation-with-"
                "proved-f-parent@v1"),
            "canonicalization": CANONICALIZATION,
            "gauge_signature": GAUGE_SIGNATURE_SCHEMA,
            "semantic_identity": "spine-canonical-key@v3",
            "claim_scope": (
                "one-valid-presentation-orbit-identity-no-solution-set-"
                "partition-or-exhaustion@v1"),
            "matrix_disposition":
                "fail-closed-to-general-equivalence-v2",
        }):
    raise RuntimeError(
        "scalar joint F/R identity differs from its artifact contract")

_IDENTITY_REGISTRY = IDENTITIES.open_default_current_identity_registry()
_SEMANTIC_ENTRY = _IDENTITY_REGISTRY.resolve_profile(_SCALAR_PROFILE)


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
    """Losslessly transport one scalar logical R presentation to spec@v3."""
    R_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    f_parent = payload["f_logical_presentation"]
    n_parent = f_parent["payload"]["n_logical_presentation"]["payload"]
    if any(value > 1 for value in n_parent["coefficients"]):
        raise ValueError(
            "genuine multiplicity requires unresolved equivalence@v2")

    document = F_SUBJECT._scalar_transport(f_parent)
    labels = payload["basis_labels"]
    tokens = document["labels"]
    if len(labels) != len(tokens):
        raise ValueError("scalar joint transport changed the simple-object set")
    token = dict(zip(labels, tokens))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if entry["a"] == unit or entry["b"] == unit:
            continue
        if entry["source_row"] != 1 or entry["target_column"] != 1:
            raise ValueError(
                "multiplicity-free R coordinate has a nonscalar basis index")
        key = "|".join(
            token[entry[field]] for field in ("a", "b", "c"))
        if key in table:
            raise ValueError(
                "scalar joint transport repeats one logical R coordinate")
        table[key] = _copy_exact(entry["value"])
    if len(table) != payload["independent_nonunit_coordinate_count"]:
        raise ValueError("scalar joint transport is not R-coordinate-complete")

    document["ring"] = "parent-bound-scalar-joint-fr-artifact"
    document["cat"] = "proved-valid-braided-candidate-presentation"
    document["R"] = table
    DBS.validate_spec_v3(document)
    return document


def _run_kernel(logical_identity):
    document = _scalar_transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for scalar "
            "joint F/R identity")
    with tempfile.TemporaryDirectory() as temporary:
        path = os.path.join(temporary, "scalar-joint-fr.spec.json")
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
        raise RuntimeError("scalar joint F/R identity kernel failed" + suffix)
    return CI.loads_exact_json(completed.stdout)


def _canonical_ring_character_matrices(based_ring_identity):
    K2.validate_based_ring_identity(based_ring_identity)
    payload = based_ring_identity["payload"]
    labels = payload["labels"]
    unit = payload["unit"]
    multiplicities = {
        (row[0], row[1], row[2]): row[3]
        for row in payload["N"]
    }

    def nv(a, b, c):
        return multiplicities.get((a, b, c), 0)

    nonunit = [label for label in labels if label != unit]
    fkeys = [
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if nv(a, b, e) > 0 and nv(e, c, d) > 0 and
        nv(b, c, f) > 0 and nv(a, f, d) > 0
    ]
    rkeys = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if nv(a, b, c) > 0
    ]
    vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if nv(a, b, c) > 0
    ]
    vertex_index = {vertex: index for index, vertex in enumerate(vertices)}
    gauge_dimension = max(len(vertices), 1)

    f_matrix = []
    for a, b, c, d, e, f in fkeys:
        row = [0] * gauge_dimension
        for vertex, sign in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1)):
            if vertex[0] != unit and vertex[1] != unit:
                index = vertex_index.get(vertex)
                if index is not None:
                    row[index] += sign
        f_matrix.append(row)

    r_matrix = []
    for a, b, c in rkeys:
        row = [0] * gauge_dimension
        direct = vertex_index.get((a, b, c))
        reverse = vertex_index.get((b, a, c))
        if direct is not None:
            row[direct] += 1
        if reverse is not None:
            row[reverse] -= 1
        r_matrix.append(row)
    return fkeys, rkeys, vertices, f_matrix, f_matrix + r_matrix


def _validate_lattice_signature(signature, coordinate_count, exponent_matrix):
    document = F_SUBJECT._validate_signature(signature, coordinate_count)
    support_matrix = [
        row for row, present in zip(
            exponent_matrix, document["support_pattern"])
        if present == 1
    ]
    # The serialized basis does not need to be reconstructed before it can be
    # proved.  This validator already establishes containment in the exact
    # kernel, the expected rational rank, integer saturation, and the unique
    # ADR 0023 row-Hermite form.  Together those conditions prove equality
    # with the complete integer kernel.  Reconstructing the same basis first
    # required a second large Smith decomposition and dominated post-Julia SP2
    # validation for large coordinate universes.
    try:
        GAUGE_LATTICE.validate_canonical_saturated_left_kernel(
            support_matrix, document["saturated_kernel_basis"])
    except ValueError as exc:
        raise RuntimeError(
            "Python and Julia canonical gauge-character lattices disagree"
        ) from exc
    return document


def _fusion_resolution_from_joint_kernel(kernel, f_validity_proposition):
    """Validate the joint kernel's F projection through the scalar-F contract.

    The R proposition has already freshly replayed its embedded F proposition.
    Reusing the joint kernel's exact F projection avoids a redundant second
    Julia solve while retaining the same Python full-envelope validation.
    """
    f_kernel = {
        "schema": F_SUBJECT.KERNEL_SCHEMA,
        "profile_outcome": kernel["profile_outcome"],
        "equivalence_ruleset": kernel["fusion_parent_equivalence_ruleset"],
        "canonicalization": F_SUBJECT.CANONICALIZATION,
        "gauge_signature_schema": kernel["gauge_signature_schema"],
        "complete_coordinate_universe":
            kernel["complete_f_coordinate_universe"],
        "scalar_coordinate_count": kernel["scalar_f_coordinate_count"],
        "based_ring_automorphism_order":
            kernel["based_ring_automorphism_order"],
        "semantic_subject": _copy_exact(kernel["fusion_semantic_parent"]),
        "released_authority": False,
        "product_authority": False,
    }
    subject = F_SUBJECT._validate_kernel(
        f_kernel, f_validity_proposition)
    return {
        "schema": F_SUBJECT.RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(f_validity_proposition),
        "kernel_receipt": _copy_exact(f_kernel),
        "semantic_subject": _copy_exact(subject),
        "equivalence_required": True,
        "equivalence_computed": True,
        "released_authority": False,
        "product_authority": False,
    }


def _validate_kernel(kernel, proposition_identity, fusion_semantic_parent):
    required = {
        "schema", "profile_outcome", "equivalence_ruleset",
        "fusion_parent_equivalence_ruleset", "canonicalization",
        "gauge_signature_schema", "complete_f_coordinate_universe",
        "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
        "scalar_f_coordinate_count", "scalar_r_coordinate_count",
        "joint_coordinate_count", "scalar_gauge_vertex_count",
        "f_character_lattice_rank", "joint_character_lattice_rank",
        "based_ring_automorphism_order", "fusion_semantic_parent",
        "semantic_subject", "semantic_orbit_identity_computed",
        "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed", "released_authority",
        "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != required or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["equivalence_ruleset"] != BRAIDED_EQUIVALENCE_RULESET or
            kernel["fusion_parent_equivalence_ruleset"] !=
                FUSION_EQUIVALENCE_RULESET or
            kernel["canonicalization"] != CANONICALIZATION or
            kernel["gauge_signature_schema"] != GAUGE_SIGNATURE_SCHEMA or
            kernel["complete_f_coordinate_universe"] is not True or
            kernel["complete_r_coordinate_universe"] is not True or
            kernel["complete_joint_coordinate_universe"] is not True or
            kernel["semantic_orbit_identity_computed"] is not True or
            kernel["solution_family_exhaustion_computed"] is not False or
            kernel["solution_set_orbit_partition_computed"] is not False or
            kernel["global_braiding_enumeration_computed"] is not False or
            kernel["released_authority"] is not False or
            kernel["product_authority"] is not False):
        raise RuntimeError(
            "scalar joint F/R identity kernel emitted an invalid receipt")
    for field, minimum in (
            ("scalar_f_coordinate_count", 0),
            ("scalar_r_coordinate_count", 0),
            ("joint_coordinate_count", 0),
            ("scalar_gauge_vertex_count", 0),
            ("f_character_lattice_rank", 0),
            ("joint_character_lattice_rank", 0),
            ("based_ring_automorphism_order", 1)):
        value = kernel[field]
        if (
                not isinstance(value, int) or isinstance(value, bool) or
                value < minimum):
            raise RuntimeError(
                "scalar joint F/R kernel emitted an invalid exact count")

    proposition_payload = proposition_identity["payload"]
    logical = proposition_payload["logical_presentation"]
    logical_payload = logical["payload"]
    f_logical = logical_payload["f_logical_presentation"]
    f_payload = f_logical["payload"]
    expected_f_count = f_payload["independent_nonunit_coordinate_count"]
    expected_r_count = logical_payload["independent_nonunit_coordinate_count"]
    if (
            kernel["scalar_f_coordinate_count"] != expected_f_count or
            kernel["scalar_r_coordinate_count"] != expected_r_count or
            kernel["joint_coordinate_count"] !=
                expected_f_count + expected_r_count):
        raise RuntimeError(
            "scalar joint F/R kernel changed its complete coordinate domain")

    K2.validate_spine_identity(fusion_semantic_parent, expected_level="F")
    if not _same_identity(
            kernel["fusion_semantic_parent"], fusion_semantic_parent):
        raise RuntimeError(
            "joint F/R identity kernel changed its exact fusion parent")

    subject = kernel["semantic_subject"]
    CI.validate_identity(
        subject, expected_domain=_SEMANTIC_ENTRY["domain"],
        expected_namespace=_SEMANTIC_ENTRY["namespace"])
    if (
            subject["canonicalizer"] != _SEMANTIC_ENTRY["canonicalizer"] or
            subject["digest_algorithm"] !=
                _SEMANTIC_ENTRY["digest_algorithm"]):
        raise RuntimeError(
            "braided subject differs from its registered identity profile")
    K2.validate_spine_identity(subject, expected_level="R")
    if not _same_identity(
            K2.expected_f_parent_identity(subject), fusion_semantic_parent):
        raise RuntimeError(
            "braided semantic subject has a different fusion-category parent")

    based_ring_parent = fusion_semantic_parent["payload"][
        "based_ring_identity"]
    fkeys, rkeys, vertices, f_matrix, joint_matrix = (
        _canonical_ring_character_matrices(based_ring_parent))
    if (
            len(fkeys) != expected_f_count or
            len(rkeys) != expected_r_count or
            len(vertices) != kernel["scalar_gauge_vertex_count"]):
        raise RuntimeError(
            "Python and Julia scalar joint coordinate universes disagree")

    f_signature = subject["payload"]["canonical_f_orbit_signature"]
    joint_signature = subject["payload"][
        "canonical_joint_fr_orbit_signature"]
    if f_signature != fusion_semantic_parent["payload"][
            "canonical_f_orbit_signature"]:
        raise RuntimeError(
            "braided subject changed the canonical fusion-parent signature")
    f_document = _validate_lattice_signature(
        f_signature, expected_f_count, f_matrix)
    joint_document = _validate_lattice_signature(
        joint_signature, expected_f_count + expected_r_count, joint_matrix)
    if (
            len(f_document["saturated_kernel_basis"]) !=
                kernel["f_character_lattice_rank"] or
            len(joint_document["saturated_kernel_basis"]) !=
                kernel["joint_character_lattice_rank"]):
        raise RuntimeError(
            "scalar joint F/R kernel changed a character-lattice rank")
    if any(
            present != 1
            for present in joint_document["support_pattern"][
                expected_f_count:]):
        raise RuntimeError(
            "proved scalar braiding has a zero R coordinate in its orbit key")

    n_payload = f_payload["n_logical_presentation"]["payload"]
    expected = K2.mint_spine_identity(
        "R",
        n_payload["basis_labels"],
        n_payload["unit_label"],
        _sparse_n(n_payload),
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    if not _same_identity(subject, expected):
        raise RuntimeError(
            "Python and Julia scalar joint F/R full identities disagree")
    if not _same_identity(
            subject["payload"]["based_ring_identity"], based_ring_parent):
        raise RuntimeError(
            "braided semantic subject changed its based-ring parent")
    if kernel["based_ring_automorphism_order"] != based_ring_parent[
            "payload"]["automorphism_order"]:
        raise RuntimeError(
            "scalar joint F/R automorphism census changed")
    return subject


def resolve_scalar_subject(proposition_identity):
    """Replay local validity and exact scalar joint equivalence into a subject."""
    R_ARTIFACT.validate_validity_proposition(proposition_identity)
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
                    "PENDING_CONTENT_BOUND_JOINT_FR_EQUIVALENCE_COMPONENT",
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity requires unresolved equivalence@v2")
        raise ValueError(
            "scalar joint F/R subject requires a proved-valid unresolved "
            "proposition")

    kernel = _run_kernel(payload["logical_presentation"])
    fusion_resolution = _fusion_resolution_from_joint_kernel(
        kernel, payload["f_validity_proposition"])
    fusion_parent = fusion_resolution["semantic_subject"]
    subject = _validate_kernel(kernel, proposition_identity, fusion_parent)
    return {
        "schema": RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(proposition_identity),
        "fusion_semantic_parent_resolution": _copy_exact(fusion_resolution),
        "fusion_semantic_parent": _copy_exact(fusion_parent),
        "kernel_receipt": _copy_exact(kernel),
        "semantic_subject": _copy_exact(subject),
        "semantic_orbit_identity_computed": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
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
            "scalar joint F/R semantic subject does not replay from its "
            "proposition")
    return semantic_subject
