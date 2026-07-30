"""Proposal-only scalar balanced/ribbon semantic resolution for ADR 0034.

This resolver consumes one complete proved-valid multiplicity-free balanced
presentation.  It identifies the braided and fusion parents, the balanced and
verifier-derived pivotal child orbits, and their exact Drinfeld lineage.  A
spherical/ribbon wrapper is minted only when the same derived child is proved
spherical/ribbon.  The resolver does not enumerate the child set or claim a
global quotient.
"""

import os
import subprocess
import tempfile

import atlas_balanced_primary_artifact as BALANCED
import atlas_pivotal_scalar_subject as PIVOTAL_SUBJECT
import atlas_r_scalar_subject as R_SUBJECT
import atlas_subject_artifact_registry_v10 as ARTIFACT_CONTRACT
import canonical_identity as CI
import identity_domain_registry as ROOT_IDENTITIES
import identity_domain_registry_successor as WRAPPER_IDENTITIES
import kb_identity_v2 as K2
import scalar_refinement_artifact as REFINEMENT


KERNEL_SCHEMA = "atlas-balanced-scalar-subject-kernel@v1-candidate"
RESOLUTION_SCHEMA = "atlas-balanced-scalar-subject-resolution@v1-candidate"
KERNEL_INPUT_SCHEMA = "atlas-balanced-scalar-subject-input@v1-candidate"
BALANCED_EQUIVALENCE_RULESET = (
    "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1")
PIVOTAL_EQUIVALENCE_RULESET = "equivalence@v1-parent-stabilizer@v1"
CANONICALIZATION = "canonical-parent-signature-minimizer-orbit@v1"
ORBIT_LINEAGE_PROFILE = (
    "nominated-balanced-parent-stabilizer-orbit-drinfeld-descent@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "atlas_balanced_scalar_subject_driver.jl")

BALANCED_CHILD_PROFILE = REFINEMENT.BALANCED_CHILD_PROFILE
PIVOTAL_CHILD_PROFILE = REFINEMENT.PIVOTAL_CHILD_PROFILE
LINEAGE_PROFILE = REFINEMENT.LINEAGE_PROFILE
SPHERICAL_PROFILE = {
    "object_kind": "spherical_refinement_child",
    "identity_profile": "spherical-refinement-child-key@v1",
    "equivalence_ruleset": "restricted-pivotal-child-equivalence@v1",
}
RIBBON_PROFILE = {
    "object_kind": "ribbon_refinement_child",
    "identity_profile": "ribbon-refinement-child-key@v2",
    "equivalence_ruleset": (
        "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
}
SPHERICAL_KEY_SCHEMA = "spherical-refinement-child-key@v1"
RIBBON_KEY_SCHEMA = "ribbon-refinement-child-key@v2"

# The exact scalar parent stabilizers and their orbit/equivalence meaning are
# the same registered rules already used by the scalar F, joint F/R, and
# pivotal subject components.  This resolver adds no sampled subgroup.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# The pivotal coordinates and lineage are always verifier-derived under the
# fixed convention, never producer premises.
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2

_WRAPPER_REGISTRY, _WRAPPER_RAW = WRAPPER_IDENTITIES.load_registry(
    expected_semantic_sha256=
        WRAPPER_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ARTIFACT_REGISTRY, _ARTIFACT_RAW = ARTIFACT_CONTRACT.load_registry(
    expected_semantic_sha256=
        ARTIFACT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    base_document=BALANCED._ARTIFACT_REGISTRY,
    identity_document=BALANCED._IDENTITY_REGISTRY,
    wrapper_identity_document=_WRAPPER_REGISTRY)
_BALANCED_BINDING = CI.loads_exact_json(CI.canonical_json(
    _ARTIFACT_REGISTRY["replacement_bindings"][0]))
_SCALAR_RESOLUTION, _MATRIX_RESOLUTION = (
    _BALANCED_BINDING["semantic_subject_resolution"])
if (
        _SCALAR_RESOLUTION != {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "content_bound_candidate_available_not_released",
            "identity_profile": BALANCED_CHILD_PROFILE,
        } or
        _MATRIX_RESOLUTION != {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        } or
        _BALANCED_BINDING["scalar_equivalence_profile"] !=
            ARTIFACT_CONTRACT._SCALAR_EQUIVALENCE_PROFILE):
    raise RuntimeError(
        "scalar balanced identity implementation differs from its contract")


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _same_identity(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _parent_from_child(identity):
    reference = identity["payload"]["parent"]
    K2.validate_identity_reference(reference)
    return reference["canonical_identity"]


def _transport(logical_identity):
    BALANCED.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    r_parent = payload["r_logical_presentation"]
    f_parent = r_parent["payload"]["f_logical_presentation"]
    n_payload = f_parent["payload"]["n_logical_presentation"]["payload"]
    if any(value > 1 for value in n_payload["coefficients"]):
        raise ValueError(
            "genuine multiplicity requires unresolved matrix equivalence@v2")

    spec = R_SUBJECT._scalar_transport(r_parent)
    source_labels = payload["basis_labels"]
    tokens = spec["labels"]
    if len(source_labels) != len(tokens):
        raise ValueError("scalar balanced transport changed the parent rank")
    token = dict(zip(source_labels, tokens))
    coordinates = {}
    for row in payload["coordinates"]:
        mapped = token[row["label"]]
        if mapped in coordinates:
            raise ValueError(
                "scalar balanced transport repeats one twist coordinate")
        coordinates[mapped] = _copy_exact(row["value"])
    if set(coordinates) != set(tokens):
        raise ValueError(
            "scalar balanced transport is not coordinate-complete")
    return spec, {
        "schema": KERNEL_INPUT_SCHEMA,
        "coordinates": coordinates,
    }, source_labels, tokens


def _pullback_action(action, pullback, tokens, label):
    if (
            not isinstance(action, list) or len(action) != len(tokens) or
            set(action) != set(tokens)):
        raise RuntimeError(label + " is not a complete label permutation")
    return [pullback[value] for value in action]


def _pullback_kernel_labels(kernel, source_labels, tokens):
    if kernel.get("label_order") != tokens:
        raise RuntimeError("scalar balanced kernel changed transport labels")
    pullback = dict(zip(tokens, source_labels))
    kernel["label_order"] = list(source_labels)
    evidence = kernel.get("lineage_orbit_evidence")
    if not isinstance(evidence, dict):
        raise RuntimeError("scalar balanced kernel omitted lineage evidence")
    for field in (
            "fusion_parent_stabilizer_label_actions",
            "braided_parent_stabilizer_label_actions"):
        actions = evidence.get(field)
        if not isinstance(actions, list):
            raise RuntimeError(field + " is not an action list")
        evidence[field] = [
            _pullback_action(action, pullback, tokens, field)
            for action in actions]
    membership = evidence.get("forgetful_membership_witnesses")
    if not isinstance(membership, list):
        raise RuntimeError("scalar balanced kernel omitted forgetful witnesses")
    for row in membership:
        if not isinstance(row, dict) or set(row) != {
                "braided_label_action", "fusion_label_action"}:
            raise RuntimeError("malformed stabilizer forgetful witness")
        for field in ("braided_label_action", "fusion_label_action"):
            row[field] = _pullback_action(
                row[field], pullback, tokens, field)
    witnesses = evidence.get("checked_action_witnesses")
    if not isinstance(witnesses, list):
        raise RuntimeError("scalar balanced kernel omitted action witnesses")
    for row in witnesses:
        if not isinstance(row, dict) or "action" not in row:
            raise RuntimeError("malformed Drinfeld action witness")
        row["action"] = _pullback_action(
            row["action"], pullback, tokens, "checked action")
    return kernel


def _run_kernel(logical_identity):
    spec, child, source_labels, tokens = _transport(logical_identity)
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for scalar "
            "balanced identity")
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "scalar-fr-parent.spec.json")
        child_path = os.path.join(temporary, "balanced-child.json")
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
        raise RuntimeError("scalar balanced identity kernel failed" + suffix)
    kernel = CI.loads_exact_json(completed.stdout)
    return _pullback_kernel_labels(
        kernel, source_labels, tokens)


def _validate_int(kernel, field, minimum):
    value = kernel.get(field)
    if (
            not isinstance(value, int) or isinstance(value, bool) or
            value < minimum):
        raise RuntimeError(
            "scalar balanced kernel emitted invalid " + field)
    return value


def _validate_action_group(actions, labels, label):
    if not isinstance(actions, list) or not actions:
        raise RuntimeError(label + " is empty or malformed")
    signatures = [tuple(action) for action in actions]
    if len(signatures) != len(set(signatures)):
        raise RuntimeError(label + " repeats a label action")
    label_set = set(labels)
    if any(
            len(action) != len(labels) or set(action) != label_set
            for action in actions):
        raise RuntimeError(label + " contains a non-permutation")
    declared = set(signatures)
    identity = tuple(labels)
    if identity not in declared:
        raise RuntimeError(label + " omits the identity action")
    index = {value: position for position, value in enumerate(labels)}
    for left in signatures:
        inverse = False
        for right in signatures:
            product = tuple(
                left[index[right[position]]]
                for position in range(len(labels)))
            if product not in declared:
                raise RuntimeError(label + " is not composition-closed")
            if product == identity:
                reverse = tuple(
                    right[index[left[position]]]
                    for position in range(len(labels)))
                inverse = inverse or reverse == identity
        if not inverse:
            raise RuntimeError(label + " lacks a two-sided inverse")
    return signatures


def _coordinate_map(logical_payload):
    return {
        row["label"]: row["value"]
        for row in logical_payload["coordinates"]}


def _validate_vector(vector, rank, label):
    if not isinstance(vector, list) or len(vector) != rank:
        raise RuntimeError(label + " has the wrong coordinate count")
    for value in vector:
        BALANCED.R_ARTIFACT.F_ARTIFACT._validate_algnum(value)
    return vector


def _mint_lineage(
        fusion_parent, braided_parent, balanced_child, pivotal_child,
        *, ribbon, spherical):
    if ribbon != spherical:
        raise RuntimeError("lineage ribbon/spherical classifications disagree")
    payload = {
        "schema": REFINEMENT.LINEAGE_BODY_SCHEMA,
        "drinfeld_lineage_convention":
            BALANCED.DRINFELD_LINEAGE_CONVENTION,
        "fusion_parent": _reference(fusion_parent),
        "braided_parent": _reference(braided_parent),
        "balanced_child": _reference(balanced_child),
        "induced_pivotal_child": _reference(pivotal_child),
        "balanced_ribbon": ribbon,
        "induced_pivotal_spherical": spherical,
        "ribbon_spherical_agreement": True,
    }
    return ROOT_IDENTITIES.mint_registered_identity(
        REFINEMENT.REGISTRY, LINEAGE_PROFILE, payload,
        expected_registry_sha256=
            REFINEMENT.IDENTITY_DOMAIN_REGISTRY_SHA256)


def _mint_wrappers(balanced_child, pivotal_child, *, ribbon, spherical):
    if ribbon != spherical:
        raise RuntimeError("wrapper ribbon/spherical classifications disagree")
    if not spherical:
        return None, None
    spherical_subject = WRAPPER_IDENTITIES.mint_registered_identity(
        _WRAPPER_REGISTRY, SPHERICAL_PROFILE, {
            "schema": SPHERICAL_KEY_SCHEMA,
            "pivotal_child": _reference(pivotal_child),
        },
        expected_registry_semantic_sha256=
            WRAPPER_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    ribbon_subject = WRAPPER_IDENTITIES.mint_registered_identity(
        _WRAPPER_REGISTRY, RIBBON_PROFILE, {
            "schema": RIBBON_KEY_SCHEMA,
            "balanced_child": _reference(balanced_child),
            "induced_spherical_child": _reference(spherical_subject),
        },
        expected_registry_semantic_sha256=
            WRAPPER_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return spherical_subject, ribbon_subject


def _validate_kernel(kernel, proposition_identity):
    required = {
        "schema", "profile_outcome", "balanced_local_outcome",
        "balanced_equivalence_ruleset", "pivotal_equivalence_ruleset",
        "canonicalization", "label_order",
        "complete_balanced_coordinate_universe", "simple_coordinate_count",
        "fusion_parent_stabilizer_action_count",
        "braided_parent_stabilizer_action_count",
        "balanced_child_coordinate_orbit_size",
        "induced_pivotal_coordinate_orbit_size", "classification",
        "braided_parent_kernel", "induced_pivotal_kernel",
        "balanced_semantic_subject", "induced_pivotal_semantic_subject",
        "lineage_identity", "lineage_orbit_evidence",
        "semantic_orbit_identity_computed", "lineage_orbit_descent_computed",
        "global_refinement_enumeration_computed",
        "global_refinement_quotient_computed",
        "independent_mathematical_replay", "released_authority",
        "product_authority",
    }
    if (
            not isinstance(kernel, dict) or set(kernel) != required or
            kernel.get("schema") != KERNEL_SCHEMA or
            kernel.get("profile_outcome") != "PROVED" or
            kernel.get("balanced_local_outcome") != "PROVED" or
            kernel.get("balanced_equivalence_ruleset") !=
                BALANCED_EQUIVALENCE_RULESET or
            kernel.get("pivotal_equivalence_ruleset") !=
                PIVOTAL_EQUIVALENCE_RULESET or
            kernel.get("canonicalization") != CANONICALIZATION or
            kernel.get("complete_balanced_coordinate_universe") is not True or
            kernel.get("semantic_orbit_identity_computed") is not True or
            kernel.get("lineage_orbit_descent_computed") is not True or
            kernel.get("global_refinement_enumeration_computed") is not False or
            kernel.get("global_refinement_quotient_computed") is not False or
            kernel.get("independent_mathematical_replay") is not False or
            kernel.get("released_authority") is not False or
            kernel.get("product_authority") is not False):
        raise RuntimeError(
            "scalar balanced identity kernel emitted an invalid receipt")

    proposition_payload = proposition_identity["payload"]
    logical = proposition_payload["logical_presentation"]
    logical_payload = logical["payload"]
    labels = logical_payload["basis_labels"]
    rank = len(labels)
    if (
            kernel["label_order"] != labels or
            _validate_int(kernel, "simple_coordinate_count", 1) != rank):
        raise RuntimeError(
            "scalar balanced kernel changed its complete coordinate universe")
    for field in (
            "fusion_parent_stabilizer_action_count",
            "braided_parent_stabilizer_action_count",
            "balanced_child_coordinate_orbit_size",
            "induced_pivotal_coordinate_orbit_size"):
        _validate_int(kernel, field, 1)

    expected_classification = {
        "balanced": True,
        "ribbon": proposition_payload["classification"]["ribbon"],
        "induced_pivotal_spherical":
            proposition_payload["derived_pivotal"]["validity_proposition"][
                "payload"]["classification"]["spherical"],
    }
    if kernel["classification"] != expected_classification:
        raise RuntimeError(
            "scalar balanced kernel changed the local classification")

    r_proposition = proposition_payload["r_validity_proposition"]
    r_kernel = kernel["braided_parent_kernel"]
    fusion_resolution = R_SUBJECT._fusion_resolution_from_joint_kernel(
        r_kernel, r_proposition["payload"]["f_validity_proposition"])
    fusion_parent = fusion_resolution["semantic_subject"]
    braided_parent = R_SUBJECT._validate_kernel(
        r_kernel, r_proposition, fusion_parent)
    braided_resolution = {
        "schema": R_SUBJECT.RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(r_proposition),
        "fusion_semantic_parent_resolution": _copy_exact(fusion_resolution),
        "fusion_semantic_parent": _copy_exact(fusion_parent),
        "kernel_receipt": _copy_exact(r_kernel),
        "semantic_subject": _copy_exact(braided_parent),
        "semantic_orbit_identity_computed": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }

    pivotal_proposition = proposition_payload["derived_pivotal"][
        "validity_proposition"]
    pivotal_kernel = kernel["induced_pivotal_kernel"]
    pivotal_fusion_parent, pivotal_child = PIVOTAL_SUBJECT._validate_kernel(
        pivotal_kernel, pivotal_proposition)
    if not _same_identity(pivotal_fusion_parent, fusion_parent):
        raise RuntimeError(
            "balanced and induced-pivotal resolutions changed fusion parent")
    pivotal_resolution = {
        "schema": PIVOTAL_SUBJECT.RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(pivotal_proposition),
        "kernel_receipt": _copy_exact(pivotal_kernel),
        "fusion_parent_subject": _copy_exact(fusion_parent),
        "semantic_subject": _copy_exact(pivotal_child),
        "equivalence_required": True,
        "equivalence_computed": True,
        "global_refinement_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    }

    balanced_child = kernel["balanced_semantic_subject"]
    REFINEMENT._validate_child_identity(
        balanced_child, kind="balanced", rank=rank,
        parent_identity=braided_parent)
    if not _same_identity(_parent_from_child(balanced_child), braided_parent):
        raise RuntimeError("balanced child changed its exact braided parent")
    if not _same_identity(
            kernel["induced_pivotal_semantic_subject"], pivotal_child):
        raise RuntimeError(
            "balanced kernel changed its induced pivotal semantic child")
    if (
            kernel["balanced_child_coordinate_orbit_size"] != len(
                balanced_child["payload"][
                    "canonical_parent_minimizer_coordinate_orbit"]) or
            kernel["induced_pivotal_coordinate_orbit_size"] != len(
                pivotal_child["payload"][
                    "canonical_parent_minimizer_coordinate_orbit"])):
        raise RuntimeError("scalar balanced child orbit-size receipt changed")

    evidence = kernel["lineage_orbit_evidence"]
    evidence_required = {
        "profile", "pure_vertex_gauge_action_on_simple_coordinates",
        "drinfeld_lineage_convention",
        "fusion_parent_stabilizer_label_actions",
        "braided_parent_stabilizer_label_actions",
        "forgetful_membership_witnesses", "checked_action_witnesses",
        "every_braided_action_descends_to_one_pivotal_orbit",
    }
    if (
            not isinstance(evidence, dict) or
            set(evidence) != evidence_required or
            evidence.get("profile") != ORBIT_LINEAGE_PROFILE or
            evidence.get("pure_vertex_gauge_action_on_simple_coordinates") !=
                "trivial" or
            evidence.get("drinfeld_lineage_convention") !=
                BALANCED.DRINFELD_LINEAGE_CONVENTION or
            evidence.get(
                "every_braided_action_descends_to_one_pivotal_orbit") is not
                True):
        raise RuntimeError("invalid scalar Drinfeld orbit-lineage evidence")
    fusion_actions = evidence["fusion_parent_stabilizer_label_actions"]
    braided_actions = evidence["braided_parent_stabilizer_label_actions"]
    fusion_signatures = set(_validate_action_group(
        fusion_actions, labels, "fusion-parent stabilizer"))
    braided_signatures = set(_validate_action_group(
        braided_actions, labels, "braided-parent stabilizer"))
    if not braided_signatures <= fusion_signatures:
        raise RuntimeError(
            "braided-parent stabilizer is not contained in fusion parent")
    if (
            len(fusion_actions) !=
                kernel["fusion_parent_stabilizer_action_count"] or
            len(braided_actions) !=
                kernel["braided_parent_stabilizer_action_count"]):
        raise RuntimeError("scalar balanced stabilizer count changed")
    if (
            len(braided_actions) %
                kernel["balanced_child_coordinate_orbit_size"] != 0 or
            len(fusion_actions) %
                kernel["induced_pivotal_coordinate_orbit_size"] != 0):
        raise RuntimeError(
            "scalar child orbit size violates orbit-stabilizer divisibility")
    membership = evidence["forgetful_membership_witnesses"]
    if not isinstance(membership, list):
        raise RuntimeError("stabilizer forgetful witnesses are not a list")
    expected_membership = {
        (tuple(action), tuple(action)) for action in braided_actions}
    actual_membership = {
        (tuple(row["braided_label_action"]),
         tuple(row["fusion_label_action"]))
        for row in membership
        if isinstance(row, dict) and set(row) == {
            "braided_label_action", "fusion_label_action"}}
    if (
            len(actual_membership) != len(membership) or
            actual_membership != expected_membership):
        raise RuntimeError("stabilizer forgetful witnesses are incomplete")

    base_theta = _coordinate_map(logical_payload)
    local_evidence = proposition_payload["exact_local_replay"]["ordinary"][
        "lineage_evidence"]
    base_u = local_evidence["drinfeld_scalars"]
    base_gamma = local_evidence["induced_pivotal_coordinates"]
    checked = evidence["checked_action_witnesses"]
    if not isinstance(checked, list):
        raise RuntimeError("scalar Drinfeld action witnesses are not a list")
    by_action = {}
    witness_required = {
        "action", "twist_coordinate_vector", "drinfeld_scalar_vector",
        "induced_pivotal_coordinate_vector", "balanced_child_id",
        "induced_pivotal_child_id", "drinfeld_equivariance",
    }
    for row in checked:
        if (
                not isinstance(row, dict) or set(row) != witness_required or
                row.get("drinfeld_equivariance") is not True or
                row.get("balanced_child_id") != balanced_child["id"] or
                row.get("induced_pivotal_child_id") != pivotal_child["id"]):
            raise RuntimeError("invalid scalar Drinfeld action witness")
        action = tuple(row["action"])
        if action in by_action:
            raise RuntimeError("one scalar Drinfeld action was replayed twice")
        sigma = dict(zip(labels, action))
        expected_theta = [base_theta[sigma[label]] for label in labels]
        expected_u = [base_u[sigma[label]] for label in labels]
        expected_gamma = [base_gamma[sigma[label]] for label in labels]
        for field, expected in (
                ("twist_coordinate_vector", expected_theta),
                ("drinfeld_scalar_vector", expected_u),
                ("induced_pivotal_coordinate_vector", expected_gamma)):
            vector = _validate_vector(row[field], rank, field)
            if vector != expected:
                raise RuntimeError(
                    "scalar Drinfeld action witness changed exact pullback")
        by_action[action] = row
    if set(by_action) != braided_signatures:
        raise RuntimeError(
            "not every braided-parent stabilizer action has a lineage witness")

    ribbon = expected_classification["ribbon"]
    spherical = expected_classification["induced_pivotal_spherical"]
    lineage = _mint_lineage(
        fusion_parent, braided_parent, balanced_child, pivotal_child,
        ribbon=ribbon, spherical=spherical)
    if not _same_identity(kernel["lineage_identity"], lineage):
        raise RuntimeError("Python and Julia Drinfeld lineage identities disagree")
    spherical_subject, ribbon_subject = _mint_wrappers(
        balanced_child, pivotal_child, ribbon=ribbon, spherical=spherical)
    return {
        "fusion_parent": fusion_parent,
        "braided_parent": braided_parent,
        "balanced_child": balanced_child,
        "pivotal_child": pivotal_child,
        "lineage": lineage,
        "spherical_subject": spherical_subject,
        "ribbon_subject": ribbon_subject,
        "braided_parent_resolution": braided_resolution,
        "pivotal_child_resolution": pivotal_resolution,
    }


def resolve_scalar_subject(proposition_identity):
    """Replay one scalar balanced child and every exact same-child join."""
    BALANCED.validate_validity_proposition(proposition_identity)
    payload = proposition_identity["payload"]
    resolution = payload["semantic_identity_resolution"]
    if (
            payload["outcome"] != "PROVED_VALID" or
            payload["semantic_subject"] is not None or
            payload["ribbon_subject"] is not None or
            resolution != {
                "required": True,
                "computed": False,
                "genuine_multiplicity": False,
                "status": (
                    "PENDING_CONTENT_BOUND_BALANCED_AND_INDUCED_PIVOTAL_"
                    "PARENT_STABILIZER_COMPONENT"),
            }):
        if resolution.get("genuine_multiplicity") is True:
            raise ValueError(
                "genuine multiplicity requires unresolved matrix "
                "equivalence@v2")
        raise ValueError(
            "scalar balanced subject requires a proved-valid unresolved "
            "scalar proposition")
    kernel = _run_kernel(payload["logical_presentation"])
    resolved = _validate_kernel(kernel, proposition_identity)
    return {
        "schema": RESOLUTION_SCHEMA,
        "validity_proposition": _copy_exact(proposition_identity),
        "kernel_receipt": _copy_exact(kernel),
        "fusion_parent_subject": _copy_exact(resolved["fusion_parent"]),
        "braided_parent_resolution": _copy_exact(
            resolved["braided_parent_resolution"]),
        "braided_parent_subject": _copy_exact(resolved["braided_parent"]),
        "semantic_subject": _copy_exact(resolved["balanced_child"]),
        "induced_pivotal_resolution": _copy_exact(
            resolved["pivotal_child_resolution"]),
        "induced_pivotal_subject": _copy_exact(resolved["pivotal_child"]),
        "lineage_identity": _copy_exact(resolved["lineage"]),
        "spherical_subject": _copy_exact(resolved["spherical_subject"]),
        "ribbon_subject": _copy_exact(resolved["ribbon_subject"]),
        "equivalence_required": True,
        "equivalence_computed": True,
        "lineage_orbit_descent_computed": True,
        "global_refinement_enumeration_computed": False,
        "global_refinement_quotient_computed": False,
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
            "scalar balanced semantic subject does not replay exactly")
    return semantic_subject
