"""Independent structural and identity replay for scalar refinement bundles.

Julia owns the exact parent equations, Smith enumeration, stabilizer quotient,
and Drinfeld-lineage replay.  This Python module is deliberately a second
implementation only of the persistence boundary: strict schema, exact-value
syntax, registry-bound identity envelopes, complete-reference closure,
partitions, counts, classifications, and immutable bundle byte form.

The artifact remains proposal-only and this module never writes to ``kb/``.
"""

from autotqft.identity import spine as SPINE
from autotqft.evidence import reference as REFERENCE
import functools
import math
import os

import jsonschema

from autotqft.evidence import exact_json as CI
import db_schema as DBS
import identity_domain_registry as IDR


ARTIFACT_SCHEMA = "scalar-refinement-bundle@proposal-v1"
AUTHORITY_SCOPE = "proposal_only_exact_scalar_parent_bound"
CHILD_KEY_SCHEMA = "categorical-refinement-child-key@v1"
COMPLETENESS_BODY_SCHEMA = "scalar-refinement-completeness-body@v1"
LINEAGE_BODY_SCHEMA = (
    "balanced-induced-pivotal-lineage-edge-body@v1")
COORDINATE_CONVENTION = "simple-label-scalars-pullback@v1"
CANONICAL_CHILD_ORBIT = (
    "canonical-parent-signature-minimizer-orbit@v1")
IDENTITY_DOMAIN_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    HERE, "schemas",
    "scalar_refinement_bundle_proposal_v1.schema.json")
REGISTRY = IDR.load_registry(
    IDR.proposal_registry_path(),
    expected_sha256=IDENTITY_DOMAIN_REGISTRY_SHA256,
    require_released=False)

FUSION_PARENT_PROFILE = {
    "object_kind": "categorical_spine",
    "identity_profile": "spine-canonical-key@v3",
    "equivalence_ruleset": "equivalence@v1",
}
BRAIDED_PARENT_PROFILE = {
    "object_kind": "categorical_spine",
    "identity_profile": "spine-canonical-key@v3",
    "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
}
PIVOTAL_CHILD_PROFILE = {
    "object_kind": "categorical_refinement_child",
    "identity_profile": "pivotal-refinement-child-key@v1",
    "equivalence_ruleset":
        "equivalence@v1-parent-stabilizer@v1",
}
BALANCED_CHILD_PROFILE = {
    "object_kind": "categorical_refinement_child",
    "identity_profile": "balanced-refinement-child-key@v1",
    "equivalence_ruleset":
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
}
LINEAGE_PROFILE = {
    "object_kind": "refinement_lineage_edge",
    "identity_profile": LINEAGE_BODY_SCHEMA,
    "equivalence_ruleset": "exact-parent-child-bound-lineage@v1",
}
COMPLETENESS_PROFILE = {
    "object_kind": "refinement_completeness_artifact",
    "identity_profile": COMPLETENESS_BODY_SCHEMA,
    "equivalence_ruleset": "exact-refinement-completeness-body@v1",
}
CERTIFIED_CLAIMS = {
    "fusion_parent_exactly_verified",
    "braided_parent_exactly_verified",
    "pivotal_raw_set_smith_complete",
    "balanced_raw_set_smith_complete",
    "direct_and_induced_pivotal_sets_equal",
    "parent_stabilizer_forgetful_inclusion",
    "drinfeld_action_equivariance_complete",
    "child_parent_stabilizer_quotients_replayed",
    "lineage_orbit_descent_replayed",
}


def _schema():
    import json
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _registered(identity, profile):
    IDR.validate_registered_identity(
        REGISTRY,
        profile,
        identity,
        expected_registry_sha256=
            IDENTITY_DOMAIN_REGISTRY_SHA256)
    return identity


def _reference(reference):
    REFERENCE.validate_identity_reference(reference)
    return reference["canonical_identity"]


def _same_identity(left, right, label):
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError(label + " identity envelope mismatch")


def _same_reference(reference, identity, label):
    embedded = _reference(reference)
    _same_identity(embedded, identity, label)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_algnum(value):
    if (
            not isinstance(value, dict) or
            set(value) not in (
                {"rat"},
                {"coeffs", "root_order", "root_index"})):
        raise ValueError("invalid exact refinement coordinate")
    if set(value) == {"rat"}:
        rat = value["rat"]
        if (
                not isinstance(rat, list) or len(rat) != 2 or
                not all(_is_int(item) for item in rat) or
                rat[1] <= 0 or
                math.gcd(abs(rat[0]), rat[1]) != 1):
            raise ValueError(
                "noncanonical exact rational refinement coordinate")
        return value
    coeffs = value["coeffs"]
    if (
            not isinstance(coeffs, list) or len(coeffs) < 3 or
            not all(_is_int(item) for item in coeffs) or
            coeffs[-1] <= 0 or
            functools.reduce(
                math.gcd, (abs(item) for item in coeffs), 0) != 1 or
            value["root_order"] !=
                "real_imag_lex_exact@v1" or
            not _is_int(value["root_index"]) or
            not 1 <= value["root_index"] <= len(coeffs) - 1 or
            not DBS._is_irreducible_integer_polynomial(
                tuple(coeffs))):
        raise ValueError(
            "noncanonical exact indexed-root refinement coordinate")
    return value


def _validate_coordinate_vector(vector, rank):
    if (
            not isinstance(vector, list) or
            len(vector) != rank):
        raise ValueError(
            "refinement coordinate vector has the wrong rank")
    for value in vector:
        _validate_algnum(value)
    return vector


def _validate_child_identity(
        identity, *, kind, rank, parent_identity):
    profile = (
        PIVOTAL_CHILD_PROFILE
        if kind == "pivotal"
        else BALANCED_CHILD_PROFILE)
    _registered(identity, profile)
    payload = identity["payload"]
    required = {
        "schema",
        "kind",
        "coordinate_convention",
        "canonicalization",
        "equivalence_ruleset",
        "canonical_labels",
        "parent",
        "canonical_parent_minimizer_coordinate_orbit",
    }
    expected_ruleset = profile["equivalence_ruleset"]
    if (
            not isinstance(payload, dict) or
            set(payload) != required or
            payload.get("schema") != CHILD_KEY_SCHEMA or
            payload.get("kind") != kind or
            payload.get("coordinate_convention") !=
                COORDINATE_CONVENTION or
            payload.get("canonicalization") !=
                CANONICAL_CHILD_ORBIT or
            payload.get("equivalence_ruleset") !=
                expected_ruleset or
            not isinstance(payload.get("canonical_labels"), list) or
            len(payload["canonical_labels"]) != rank or
            len(set(payload["canonical_labels"])) != rank or
            not all(
                isinstance(label, str) and label
                for label in payload["canonical_labels"]) or
            not isinstance(
                payload.get(
                    "canonical_parent_minimizer_coordinate_orbit"),
                list) or
            not payload[
                "canonical_parent_minimizer_coordinate_orbit"]):
        raise ValueError(
            "invalid canonical refinement-child identity payload")
    _same_reference(
        payload["parent"], parent_identity,
        kind + " parent")
    orbit = payload[
        "canonical_parent_minimizer_coordinate_orbit"]
    for vector in orbit:
        _validate_coordinate_vector(vector, rank)
    keys = [CI.canonical_bytes(vector) for vector in orbit]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise ValueError(
            "canonical refinement-child coordinate orbit is unordered or duplicated")
    return identity


def _group_maps(
        groups, *, kind, raw_count, rank, parent_identity):
    expected_classification = (
        {"spherical"} if kind == "pivotal" else {"ribbon"})
    identities = {}
    member_to_identity = {}
    ids = []
    for group in groups:
        if (
                not isinstance(group, dict) or
                set(group) != {
                    "identity", "classification", "raw_members"} or
                not isinstance(group["classification"], dict) or
                set(group["classification"]) !=
                    expected_classification or
                not isinstance(
                    next(iter(group["classification"].values())),
                    bool) or
                not isinstance(group["raw_members"], list) or
                not group["raw_members"] or
                any(
                    not _is_int(index) or
                    not 1 <= index <= raw_count
                    for index in group["raw_members"]) or
                group["raw_members"] !=
                    sorted(set(group["raw_members"]))):
            raise ValueError(
                "invalid refinement quotient-child group")
        identity = _validate_child_identity(
            group["identity"],
            kind=kind,
            rank=rank,
            parent_identity=parent_identity)
        identity_id = identity["id"]
        if identity_id in identities:
            raise ValueError(
                "duplicate quotient child identity")
        identities[identity_id] = group
        ids.append(identity_id)
        for index in group["raw_members"]:
            if index in member_to_identity:
                raise ValueError(
                    "raw refinement child occurs in multiple quotient groups")
            member_to_identity[index] = identity
    if ids != sorted(ids):
        raise ValueError(
            "quotient child identities are not canonically ordered")
    if set(member_to_identity) != set(range(1, raw_count + 1)):
        raise ValueError(
            "quotient child groups do not partition the complete raw set")
    return identities, member_to_identity


def _validate_raw_children(
        artifact, *, rank,
        pivotal_member_identity,
        balanced_member_identity):
    raw_pivotal = artifact["raw_children"]["pivotal"]
    raw_balanced = artifact["raw_children"]["balanced"]
    if [row["raw_index"] for row in raw_pivotal] != list(
            range(1, len(raw_pivotal) + 1)):
        raise ValueError(
            "raw pivotal children are not in exact index order")
    if [row["raw_index"] for row in raw_balanced] != list(
            range(1, len(raw_balanced) + 1)):
        raise ValueError(
            "raw balanced children are not in exact index order")
    if len(raw_pivotal) != len(raw_balanced):
        raise ValueError(
            "balanced and induced-pivotal raw sets have different cardinality")

    for row in raw_pivotal:
        _validate_coordinate_vector(row["coordinates"], rank)
        expected = pivotal_member_identity[row["raw_index"]]
        _same_reference(row["child"], expected, "raw pivotal child")
        group = next(
            group for group in
            artifact["quotient_children"]["pivotal"]
            if group["identity"]["id"] == expected["id"])
        if row["spherical"] != group[
                "classification"]["spherical"]:
            raise ValueError(
                "raw pivotal classification differs from its quotient child")

    for row in raw_balanced:
        _validate_coordinate_vector(row["coordinates"], rank)
        _validate_coordinate_vector(
            row["induced_pivotal_coordinates"], rank)
        expected_balanced = balanced_member_identity[
            row["raw_index"]]
        expected_pivotal = pivotal_member_identity[
            row["raw_index"]]
        _same_reference(
            row["child"], expected_balanced,
            "raw balanced child")
        _same_reference(
            row["induced_pivotal_child"],
            expected_pivotal,
            "raw induced pivotal child")
        balanced_group = next(
            group for group in
            artifact["quotient_children"]["balanced"]
            if group["identity"]["id"] ==
                expected_balanced["id"])
        pivotal_group = next(
            group for group in
            artifact["quotient_children"]["pivotal"]
            if group["identity"]["id"] ==
                expected_pivotal["id"])
        if (
                row["ribbon"] !=
                    balanced_group[
                        "classification"]["ribbon"] or
                row["induced_pivotal_spherical"] !=
                    pivotal_group[
                        "classification"]["spherical"] or
                row["ribbon"] !=
                    row["induced_pivotal_spherical"]):
            raise ValueError(
                "raw Drinfeld lineage classification is inconsistent")


def _validate_lineages(
        artifact, *, fusion_parent, braided_parent,
        pivotal_groups, balanced_groups):
    by_balanced = {}
    by_id = {}
    for identity in artifact["lineage_edges"]:
        _registered(identity, LINEAGE_PROFILE)
        payload = identity["payload"]
        required = {
            "schema",
            "drinfeld_lineage_convention",
            "fusion_parent",
            "braided_parent",
            "balanced_child",
            "induced_pivotal_child",
            "balanced_ribbon",
            "induced_pivotal_spherical",
            "ribbon_spherical_agreement",
        }
        if (
                not isinstance(payload, dict) or
                set(payload) != required or
                payload.get("schema") != LINEAGE_BODY_SCHEMA or
                payload.get("drinfeld_lineage_convention") !=
                    "egno-8.30__bartlett-pairing-fair__source-row-r@v1" or
                payload.get("ribbon_spherical_agreement") is not True or
                not isinstance(
                    payload.get("balanced_ribbon"), bool) or
                not isinstance(
                    payload.get(
                        "induced_pivotal_spherical"), bool) or
                payload["balanced_ribbon"] !=
                    payload["induced_pivotal_spherical"]):
            raise ValueError(
                "invalid exact refinement-lineage identity payload")
        _same_reference(
            payload["fusion_parent"], fusion_parent,
            "lineage fusion parent")
        _same_reference(
            payload["braided_parent"], braided_parent,
            "lineage braided parent")
        balanced = _reference(payload["balanced_child"])
        pivotal = _reference(payload["induced_pivotal_child"])
        if (
                balanced["id"] not in balanced_groups or
                pivotal["id"] not in pivotal_groups):
            raise ValueError(
                "lineage endpoint is outside the complete child set")
        _same_identity(
            balanced,
            balanced_groups[balanced["id"]]["identity"],
            "lineage balanced child")
        _same_identity(
            pivotal,
            pivotal_groups[pivotal["id"]]["identity"],
            "lineage pivotal child")
        if (
                payload["balanced_ribbon"] !=
                    balanced_groups[balanced["id"]][
                        "classification"]["ribbon"] or
                payload["induced_pivotal_spherical"] !=
                    pivotal_groups[pivotal["id"]][
                        "classification"]["spherical"]):
            raise ValueError(
                "lineage classification differs from its child identities")
        if balanced["id"] in by_balanced:
            raise ValueError(
                "balanced child has more than one lineage identity")
        by_balanced[balanced["id"]] = identity
        if identity["id"] in by_id:
            raise ValueError(
                "duplicate lineage identity")
        by_id[identity["id"]] = identity
    if set(by_balanced) != set(balanced_groups):
        raise ValueError(
            "lineage identities do not cover every balanced child")
    if list(by_id) != sorted(by_id):
        raise ValueError(
            "lineage identities are not canonically ordered")
    return by_id


def _reference_ids(references, expected, label):
    ids = []
    for reference in references:
        identity = _reference(reference)
        if identity["id"] not in expected:
            raise ValueError(label + " reference is outside its complete set")
        _same_identity(
            identity,
            expected[identity["id"]]["identity"]
            if "identity" in expected[identity["id"]]
            else expected[identity["id"]],
            label)
        ids.append(identity["id"])
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        raise ValueError(label + " references are unordered or duplicated")
    return ids


def _validate_completeness(
        artifact, *, fusion_parent, braided_parent,
        pivotal_groups, balanced_groups, lineage_identities):
    identity = artifact["completeness_identity"]
    _registered(identity, COMPLETENESS_PROFILE)
    payload = identity["payload"]
    required = {
        "schema",
        "authority_scope",
        "product_authority",
        "parent",
        "exact_rules",
        "pivotal",
        "balanced",
        "lineage_edges",
        "certified_claims",
    }
    if (
            not isinstance(payload, dict) or
            set(payload) != required or
            payload.get("schema") !=
                COMPLETENESS_BODY_SCHEMA or
            payload.get("authority_scope") !=
                AUTHORITY_SCOPE or
            payload.get("product_authority") is not False or
            not isinstance(payload.get("parent"), dict) or
            set(payload["parent"]) != {"fusion", "braided"} or
            not isinstance(
                payload.get("certified_claims"), dict) or
            set(payload["certified_claims"]) !=
                CERTIFIED_CLAIMS or
            any(
                value is not True
                for value in
                    payload["certified_claims"].values())):
        raise ValueError(
            "invalid scalar refinement completeness identity payload")
    _same_reference(
        payload["parent"]["fusion"], fusion_parent,
        "completeness fusion parent")
    _same_reference(
        payload["parent"]["braided"], braided_parent,
        "completeness braided parent")

    expected_rules = {
        "parent_value_contract":
            "spec@v3-real_imag_lex_exact@v1",
        "fusion_parent_equivalence":
            "equivalence@v1",
        "braided_parent_equivalence":
            "equivalence@v1-joint-fr-gauge@2",
        "child_coordinate_convention":
            COORDINATE_CONVENTION,
        "child_canonicalization":
            CANONICAL_CHILD_ORBIT,
        "drinfeld_lineage_convention":
            "egno-8.30__bartlett-pairing-fair__source-row-r@v1",
    }
    if payload.get("exact_rules") != expected_rules:
        raise ValueError(
            "completeness identity uses unexpected exact rules")

    raw_pivotal_count = len(
        artifact["raw_children"]["pivotal"])
    raw_balanced_count = len(
        artifact["raw_children"]["balanced"])
    for kind, groups, raw_count, class_field, selected_field in (
            (
                "pivotal", pivotal_groups, raw_pivotal_count,
                "spherical", "spherical_children"),
            (
                "balanced", balanced_groups, raw_balanced_count,
                "ribbon", "ribbon_children")):
        section = payload[kind]
        required_section = {
            "smith_invariants",
            "raw_child_count",
            "parent_stabilizer_order",
            "quotient_child_count",
            "children",
            selected_field,
        }
        if (
                not isinstance(section, dict) or
                set(section) != required_section or
                not isinstance(
                    section["smith_invariants"], list) or
                any(
                    not _is_int(value) or value <= 0
                    for value in section["smith_invariants"]) or
                any(
                    right % left != 0
                    for left, right in zip(
                        section["smith_invariants"],
                        section["smith_invariants"][1:])) or
                not _is_int(section["raw_child_count"]) or
                section["raw_child_count"] != raw_count or
                not _is_int(
                    section["parent_stabilizer_order"]) or
                section["parent_stabilizer_order"] <= 0 or
                not _is_int(
                    section["quotient_child_count"]) or
                section["quotient_child_count"] != len(groups)):
            raise ValueError(
                "invalid " + kind +
                " completeness section")
        smith_count = math.prod(
            section["smith_invariants"])
        if (
                (raw_count == 0 and
                 section["smith_invariants"]) or
                (raw_count > 0 and
                 smith_count != raw_count)):
            raise ValueError(
                kind +
                " Smith invariants do not bind the raw child count")
        child_ids = _reference_ids(
            section["children"], groups,
            "complete " + kind + " child")
        if child_ids != sorted(groups):
            raise ValueError(
                "completeness identity omits a quotient " +
                kind + " child")
        selected = {
            identity_id: group
            for identity_id, group in groups.items()
            if group["classification"][class_field]
        }
        selected_ids = _reference_ids(
            section[selected_field], selected,
            selected_field)
        if selected_ids != sorted(selected):
            raise ValueError(
                "completeness identity classification partition is incomplete")

    lineage_refs = {}
    for reference in payload["lineage_edges"]:
        embedded = _reference(reference)
        if embedded["id"] not in lineage_identities:
            raise ValueError(
                "completeness lineage reference is outside the bundle")
        _same_identity(
            embedded,
            lineage_identities[embedded["id"]],
            "completeness lineage")
        lineage_refs[embedded["id"]] = embedded
    if (
            list(lineage_refs) != sorted(lineage_refs) or
            set(lineage_refs) != set(lineage_identities)):
        raise ValueError(
            "completeness identity does not bind every lineage exactly once")
    return identity


def _validate_action_group(actions, labels, field):
    if (
            not isinstance(actions, list) or
            not actions or
            actions != sorted(actions) or
            len(actions) != len({
                tuple(action) for action in actions
            }) or
            any(
                not isinstance(action, list) or
                len(action) != len(labels) or
                set(action) != set(labels)
                for action in actions)):
        raise ValueError(
            field + " is not a canonical exact permutation list")
    signatures = {
        tuple(action) for action in actions
    }
    identity = tuple(labels)
    if identity not in signatures:
        raise ValueError(
            field + " omits the identity action")
    label_index = {
        label: index
        for index, label in enumerate(labels)
    }
    for left in signatures:
        inverse_found = False
        for right in signatures:
            product = tuple(
                left[label_index[right[index]]]
                for index in range(len(labels)))
            if product not in signatures:
                raise ValueError(
                    field + " is not closed under composition")
            if product == identity:
                reverse_product = tuple(
                    right[label_index[left[index]]]
                    for index in range(len(labels)))
                if reverse_product == identity:
                    inverse_found = True
        if not inverse_found:
            raise ValueError(
                field + " omits a two-sided inverse")
    return signatures


def _validate_diagnostic_partitions(
        artifact, pivotal_groups, balanced_groups, labels):
    diagnostics = artifact["replay_diagnostics"]
    expected_pivotal = {
        tuple(group["raw_members"])
        for group in pivotal_groups.values()
    }
    expected_balanced = {
        tuple(group["raw_members"])
        for group in balanced_groups.values()
    }
    pivotal_orbits = [
        tuple(orbit)
        for orbit in diagnostics["pivotal_child_orbits"]
    ]
    balanced_orbits = [
        tuple(orbit)
        for orbit in diagnostics["balanced_child_orbits"]
    ]
    if (
            any(
                list(orbit) != sorted(orbit)
                for orbit in pivotal_orbits) or
            pivotal_orbits != sorted(
                pivotal_orbits,
                key=lambda orbit: min(orbit)) or
            len(pivotal_orbits) !=
                len(set(pivotal_orbits)) or
            set(pivotal_orbits) != expected_pivotal):
        raise ValueError(
            "diagnostic pivotal orbits differ from child identities")
    if (
            any(
                list(orbit) != sorted(orbit)
                for orbit in balanced_orbits) or
            balanced_orbits != sorted(
                balanced_orbits,
                key=lambda orbit: min(orbit)) or
            len(balanced_orbits) !=
                len(set(balanced_orbits)) or
            set(balanced_orbits) != expected_balanced):
        raise ValueError(
            "diagnostic balanced orbits differ from child identities")
    fusion_action_list = diagnostics[
        "fusion_parent_stabilizer_label_actions"]
    braided_action_list = diagnostics[
        "braided_parent_stabilizer_label_actions"]
    fusion_actions = _validate_action_group(
        fusion_action_list, labels,
        "fusion parent stabilizer")
    braided_actions = _validate_action_group(
        braided_action_list, labels,
        "braided parent stabilizer")
    if not braided_actions <= fusion_actions:
        raise ValueError(
            "diagnostic braided stabilizer is not included in the fusion stabilizer")
    forgetful = diagnostics["forgetful_membership_witnesses"]
    expected_forgetful = [
        {
            "braided_label_action": action,
            "fusion_label_action": action,
        }
        for action in braided_action_list
    ]
    if forgetful != expected_forgetful:
        raise ValueError(
            "diagnostic forgetful edges do not bind the exact label inclusion")
    completeness = artifact[
        "completeness_identity"]["payload"]
    if (
            completeness["pivotal"][
                "parent_stabilizer_order"] !=
                len(fusion_actions) or
            completeness["balanced"][
                "parent_stabilizer_order"] !=
                len(braided_actions)):
        raise ValueError(
            "completeness stabilizer orders differ from the exact diagnostic groups")

    raw_balanced = artifact["raw_children"]["balanced"]
    label_index = {
        label: index
        for index, label in enumerate(labels)
    }
    action_witnesses = diagnostics[
        "complete_action_lineage_witnesses"]
    seen_action_sources = set()
    for witness in action_witnesses:
        action = tuple(witness["action"])
        source = witness["source_balanced_child"]
        target = witness["target_balanced_child"]
        source_pivotal = witness[
            "source_induced_pivotal_child"]
        target_pivotal = witness[
            "target_induced_pivotal_child"]
        key = (action, source)
        if (
                action not in braided_actions or
                key in seen_action_sources or
                not 1 <= source <= len(raw_balanced) or
                not 1 <= target <= len(raw_balanced) or
                source_pivotal != source or
                target_pivotal != target):
            raise ValueError(
                "invalid complete Drinfeld action witness")
        seen_action_sources.add(key)
        source_row = raw_balanced[source - 1]
        target_row = raw_balanced[target - 1]
        expected_balanced = [
            source_row["coordinates"][
                label_index[action[index]]]
            for index in range(len(labels))
        ]
        expected_pivotal = [
            source_row[
                "induced_pivotal_coordinates"][
                    label_index[action[index]]]
            for index in range(len(labels))
        ]
        if (
                target_row["coordinates"] !=
                    expected_balanced or
                target_row[
                    "induced_pivotal_coordinates"] !=
                    expected_pivotal):
            raise ValueError(
                "Drinfeld action witness disagrees with exact child coordinates")
    expected_action_sources = {
        (action, source)
        for action in braided_actions
        for source in range(1, len(raw_balanced) + 1)
    }
    if seen_action_sources != expected_action_sources:
        raise ValueError(
            "Drinfeld action witnesses do not cover the complete action graph")

    pivotal_orbit_of = {}
    for orbit_index, orbit in enumerate(
            pivotal_orbits, start=1):
        for member in orbit:
            pivotal_orbit_of[member] = orbit_index
    expected_orbit_lineage = []
    for balanced_orbit, members in enumerate(
            balanced_orbits, start=1):
        targets = {
            pivotal_orbit_of[member]
            for member in members
        }
        if len(targets) != 1:
            raise ValueError(
                "raw Drinfeld lineage does not descend to one pivotal orbit")
        expected_orbit_lineage.append({
            "balanced_child_orbit": balanced_orbit,
            "induced_pivotal_child_orbit":
                next(iter(targets)),
            "raw_lineage_members": [
                {
                    "balanced_child": member,
                    "induced_pivotal_child": member,
                }
                for member in members
            ],
        })
    if (
            diagnostics["orbit_lineage_witnesses"] !=
                expected_orbit_lineage):
        raise ValueError(
            "orbit-lineage witnesses do not bind the exact quotient descent")


def validate_artifact(artifact):
    """Validate the complete proposal persistence boundary.

    This function does not claim an independent mathematical reconstruction
    of F/R coherence or Drinfeld data.  Those claims require the Julia fresh
    replay; here they are checked as registry-bound, internally closed exact
    statements.
    """
    schema = _schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(artifact, schema)
    CI.canonical_bytes(artifact)
    if (
            artifact.get("schema") != ARTIFACT_SCHEMA or
            artifact.get("activation") != "proposal-only" or
            artifact.get("authority_scope") != AUTHORITY_SCOPE or
            artifact.get("product_authority") is not False or
            artifact.get("identity_domain_registry_sha256") !=
                IDENTITY_DOMAIN_REGISTRY_SHA256):
        raise ValueError(
            "scalar refinement bundle crosses its proposal authority boundary")

    parent_spec = DBS.validate_scalar_spec(
        artifact["parent_spec"])
    if (
            parent_spec.get("schema") != "spec@v3" or
            parent_spec.get("indexing") != "scalar@v1" or
            parent_spec.get("multiplicity_free") is not True or
            parent_spec.get("unrecognised") != []):
        raise ValueError(
            "scalar refinement bundle requires complete scalar spec@v3")
    rank = len(parent_spec["labels"])

    fusion_parent = _reference(
        artifact["parent_identities"]["fusion"])
    braided_parent = _reference(
        artifact["parent_identities"]["braided"])
    _registered(fusion_parent, FUSION_PARENT_PROFILE)
    _registered(braided_parent, BRAIDED_PARENT_PROFILE)
    SPINE.validate_spine_identity(
        fusion_parent, expected_level="F")
    SPINE.validate_spine_identity(
        braided_parent, expected_level="R")
    _same_identity(
        fusion_parent,
        SPINE.expected_f_parent_identity(
            braided_parent),
        "braided-to-fusion parent")
    expected_based_ring = SPINE.mint_based_ring_identity(
        parent_spec["labels"],
        parent_spec["unit"],
        parent_spec["N"])
    _same_identity(
        fusion_parent["payload"][
            "based_ring_identity"],
        expected_based_ring,
        "parent-spec based ring")

    raw_pivotal_count = len(
        artifact["raw_children"]["pivotal"])
    raw_balanced_count = len(
        artifact["raw_children"]["balanced"])
    pivotal_groups, pivotal_member_identity = _group_maps(
        artifact["quotient_children"]["pivotal"],
        kind="pivotal",
        raw_count=raw_pivotal_count,
        rank=rank,
        parent_identity=fusion_parent)
    balanced_groups, balanced_member_identity = _group_maps(
        artifact["quotient_children"]["balanced"],
        kind="balanced",
        raw_count=raw_balanced_count,
        rank=rank,
        parent_identity=braided_parent)
    _validate_raw_children(
        artifact,
        rank=rank,
        pivotal_member_identity=pivotal_member_identity,
        balanced_member_identity=balanced_member_identity)
    lineage_identities = _validate_lineages(
        artifact,
        fusion_parent=fusion_parent,
        braided_parent=braided_parent,
        pivotal_groups=pivotal_groups,
        balanced_groups=balanced_groups)
    _validate_completeness(
        artifact,
        fusion_parent=fusion_parent,
        braided_parent=braided_parent,
        pivotal_groups=pivotal_groups,
        balanced_groups=balanced_groups,
        lineage_identities=lineage_identities)
    _validate_diagnostic_partitions(
        artifact, pivotal_groups, balanced_groups,
        parent_spec["labels"])
    return artifact


def loads_artifact(text):
    artifact = CI.loads_exact_json(text)
    return validate_artifact(artifact)


def load_artifact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeError as error:
        raise ValueError(
            "scalar refinement artifact is not UTF-8") from error
    artifact = loads_artifact(text)
    if raw != CI.canonical_bytes(artifact) + b"\n":
        raise ValueError(
            "scalar refinement artifact is not one canonical exact-JSON line")
    return artifact
