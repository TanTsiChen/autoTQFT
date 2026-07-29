"""Real-bundle controls for spherical/ribbon Atlas subject wrappers."""

import copy
import os

import atlas_refinement_subject_identity as SUBJECTS
import canonical_identity as CI
import scalar_refinement_artifact as REFINEMENT


HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(
    HERE, "fixtures", "scalar_refinement_z3.artifact.proposal.json")


def rejects(action, label):
    try:
        action()
    except (ValueError, CI.IdentityCollisionError):
        return
    raise AssertionError("invalid refinement subject accepted: " + label)


def main():
    artifact = REFINEMENT.load_artifact(FIXTURE)
    subject_set = SUBJECTS.mint_subject_identity_set(artifact)
    assert subject_set["activation"] == "proposal-only"
    assert subject_set["product_authority"] is False
    assert len(subject_set["spherical_children"]) == 1
    assert len(subject_set["ribbon_children"]) == 1
    assert SUBJECTS.validate_subject_identity_set(subject_set, artifact) == (
        subject_set)

    spherical = subject_set["spherical_children"][0]
    ribbon = subject_set["ribbon_children"][0]
    assert set(spherical["payload"]) == {"schema", "pivotal_child"}
    assert set(ribbon["payload"]) == {
        "schema", "balanced_child", "induced_spherical_child"}
    assert ribbon["payload"]["schema"] == SUBJECTS.RIBBON_KEY_SCHEMA
    assert "drinfeld_lineage" not in ribbon["payload"]
    assert "coordinates" not in CI.canonical_json(spherical)
    assert "coordinates" not in CI.canonical_json(ribbon)
    assert SUBJECTS.validate_spherical_identity(spherical, artifact) is spherical
    assert SUBJECTS.validate_ribbon_identity(ribbon, artifact) is ribbon

    pivotal_parent = SUBJECTS.exact_parent(
        spherical, "pivotal_child", artifact)
    balanced_parent = SUBJECTS.exact_parent(
        ribbon, "balanced_child", artifact)
    spherical_parent = SUBJECTS.exact_parent(
        ribbon, "spherical_child", artifact)
    assert pivotal_parent["id"] == spherical[
        "payload"]["pivotal_child"]["id"]
    assert balanced_parent["id"] == ribbon[
        "payload"]["balanced_child"]["id"]
    assert CI.compare_identity_for_write(spherical_parent, spherical)

    non_spherical = next(
        row["identity"] for row in artifact["quotient_children"]["pivotal"]
        if row["classification"] == {"spherical": False})
    rejects(
        lambda: SUBJECTS.mint_spherical_identity(non_spherical, artifact),
        "non-spherical pivotal child acquired spherical identity")
    non_ribbon = next(
        row["identity"] for row in artifact["quotient_children"]["balanced"]
        if row["classification"] == {"ribbon": False})
    rejects(
        lambda: SUBJECTS.mint_ribbon_identity(non_ribbon, artifact),
        "non-ribbon balanced child acquired ribbon identity")

    exact_lineage = next(
        identity for identity in artifact["lineage_edges"]
        if identity["payload"]["balanced_child"]["id"] ==
        ribbon["payload"]["balanced_child"]["id"])
    legacy_payload = {
        "schema": SUBJECTS.LEGACY_RIBBON_KEY_SCHEMA_V1,
        "balanced_child": copy.deepcopy(ribbon["payload"]["balanced_child"]),
        "induced_spherical_child": copy.deepcopy(
            ribbon["payload"]["induced_spherical_child"]),
        "drinfeld_lineage": SUBJECTS.K2.canonical_identity_reference(
            exact_lineage),
    }
    legacy = CI.mint_identity(
        SUBJECTS.LEGACY_RIBBON_DOMAIN_V1,
        SUBJECTS.LEGACY_RIBBON_NAMESPACE_V1,
        legacy_payload)
    reminted = SUBJECTS.remint_legacy_ribbon_identity_v1(legacy, artifact)
    assert reminted["id"] == ribbon["id"]
    assert CI.compare_identity_for_write(reminted, ribbon)
    rejects(
        lambda: SUBJECTS.validate_ribbon_identity(legacy, artifact),
        "superseded v1 identity resolved as the current v2 profile")

    wrong_lineage_payload = copy.deepcopy(legacy_payload)
    wrong_lineage = next(
        identity for identity in artifact["lineage_edges"]
        if identity["id"] != wrong_lineage_payload["drinfeld_lineage"]["id"])
    wrong_lineage_payload["drinfeld_lineage"] = (
        SUBJECTS.K2.canonical_identity_reference(wrong_lineage))
    wrong_lineage_wrapper = CI.mint_identity(
        SUBJECTS.LEGACY_RIBBON_DOMAIN_V1,
        SUBJECTS.LEGACY_RIBBON_NAMESPACE_V1,
        wrong_lineage_payload)
    rejects(
        lambda: SUBJECTS.remint_legacy_ribbon_identity_v1(
            wrong_lineage_wrapper, artifact),
        "legacy ribbon remint accepted another child's lineage")

    wrong_endpoint_payload = copy.deepcopy(legacy_payload)
    wrong_endpoint_payload["induced_spherical_child"] = (
        SUBJECTS.K2.canonical_identity_reference(non_spherical))
    wrong_endpoint_wrapper = CI.mint_identity(
        SUBJECTS.LEGACY_RIBBON_DOMAIN_V1,
        SUBJECTS.LEGACY_RIBBON_NAMESPACE_V1,
        wrong_endpoint_payload)
    rejects(
        lambda: SUBJECTS.remint_legacy_ribbon_identity_v1(
            wrong_endpoint_wrapper, artifact),
        "legacy ribbon remint accepted a non-spherical endpoint")

    missing = copy.deepcopy(subject_set)
    missing["spherical_children"].clear()
    rejects(
        lambda: SUBJECTS.validate_subject_identity_set(missing, artifact),
        "complete wrapper remint omitted a spherical child")
    promoted = copy.deepcopy(subject_set)
    promoted["product_authority"] = True
    rejects(
        lambda: SUBJECTS.validate_subject_identity_set(promoted, artifact),
        "proposal wrapper set self-released")

    print(
        "atlas_refinement_subject_identity_test: real scalar-bundle "
        "stated spherical/ribbon classification, exact dual parents, "
        "mandatory structural Drinfeld lineage outside v2 identity, strict "
        "v1 remint, complete remint, and non-release controls pass")


if __name__ == "__main__":
    main()
