"""Structural, identity, and mutation controls for scalar refinement bundles."""

from autotqft.identity import spine as SPINE
from autotqft.evidence import reference as REFERENCE
import copy
import json
import os
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import scalar_refinement_artifact as SRA


HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(
    HERE, "fixtures",
    "scalar_refinement_z3.artifact.proposal.json")


def rejects(function, label, contains=None):
    try:
        function()
    except (
            ValueError,
            jsonschema.ValidationError,
            CI.IdentityCollisionError) as error:
        if contains is not None:
            assert contains in str(error), (label, error)
        return
    raise AssertionError(
        "invalid scalar refinement artifact accepted: " + label)


def validated_copy(artifact):
    return SRA.validate_artifact(copy.deepcopy(artifact))


def remint_completeness(artifact):
    artifact["completeness_identity"] = (
        SRA.IDR.mint_registered_identity(
            SRA.REGISTRY,
            SRA.COMPLETENESS_PROFILE,
            artifact["completeness_identity"]["payload"],
            expected_registry_sha256=
                SRA.IDENTITY_DOMAIN_REGISTRY_SHA256))


def main():
    artifact = SRA.load_artifact(FIXTURE)
    assert artifact["activation"] == "proposal-only"
    assert artifact["product_authority"] is False
    assert len(artifact["raw_children"]["pivotal"]) == 3
    assert len(artifact["raw_children"]["balanced"]) == 3
    assert len(
        artifact["quotient_children"]["pivotal"]) == 2
    assert len(
        artifact["quotient_children"]["balanced"]) == 2
    assert len(artifact["lineage_edges"]) == 2
    assert SRA.validate_artifact(artifact) == artifact

    raw = open(FIXTURE, "rb").read()
    assert raw == CI.canonical_bytes(artifact) + b"\n"
    assert SRA.loads_artifact(
        raw.decode("utf-8")) == artifact

    promoted = copy.deepcopy(artifact)
    promoted["product_authority"] = True
    rejects(
        lambda: SRA.validate_artifact(promoted),
        "proposal promoted to product")

    wrong_registry = copy.deepcopy(artifact)
    wrong_registry[
        "identity_domain_registry_sha256"] = "0" * 64
    rejects(
        lambda: SRA.validate_artifact(wrong_registry),
        "wrong identity registry")

    mismatched_f_parent = copy.deepcopy(artifact)
    parent_spec = mismatched_f_parent["parent_spec"]
    wrong_f_parent = SPINE.mint_spine_identity(
        "F",
        parent_spec["labels"],
        parent_spec["unit"],
        parent_spec["N"],
        canonical_f_orbit_signature=
            '{"control":"different-f-parent"}')
    mismatched_f_parent["parent_identities"]["fusion"] = (
        REFERENCE.canonical_identity_reference(
            wrong_f_parent))
    rejects(
        lambda: SRA.validate_artifact(
            mismatched_f_parent),
        "braided-to-fusion parent mismatch")

    missing_raw = copy.deepcopy(artifact)
    missing_raw["raw_children"]["balanced"].pop()
    rejects(
        lambda: SRA.validate_artifact(missing_raw),
        "missing raw balanced child")

    duplicate_raw_index = copy.deepcopy(artifact)
    duplicate_raw_index[
        "raw_children"]["pivotal"][1][
            "raw_index"] = 1
    rejects(
        lambda: SRA.validate_artifact(duplicate_raw_index),
        "duplicate raw index")

    invalid_coordinate = copy.deepcopy(artifact)
    invalid_coordinate[
        "raw_children"]["pivotal"][0][
            "coordinates"][0] = {
                "rat": [2, 2],
            }
    rejects(
        lambda: SRA.validate_artifact(invalid_coordinate),
        "noncanonical exact coordinate")

    missing_group_member = copy.deepcopy(artifact)
    missing_group_member[
        "quotient_children"]["pivotal"][1][
            "raw_members"].pop()
    rejects(
        lambda: SRA.validate_artifact(missing_group_member),
        "quotient partition omission")

    duplicate_group_member = copy.deepcopy(artifact)
    duplicate_group_member[
        "quotient_children"]["pivotal"][0][
            "raw_members"].append(1)
    rejects(
        lambda: SRA.validate_artifact(duplicate_group_member),
        "quotient partition overlap")

    tampered_child_digest = copy.deepcopy(artifact)
    tampered_child_digest[
        "quotient_children"]["pivotal"][0][
            "identity"]["digest"] = "0" * 64
    rejects(
        lambda: SRA.validate_artifact(
            tampered_child_digest),
        "child identity digest")

    # An equal address is not an equality oracle.  Changing the complete
    # embedded parent envelope while retaining its address must fail.
    tampered_parent_envelope = copy.deepcopy(artifact)
    parent_reference = tampered_parent_envelope[
        "quotient_children"]["pivotal"][0][
            "identity"]["payload"]["parent"]
    parent_reference["canonical_identity"][
        "payload"]["level"] = "R"
    rejects(
        lambda: SRA.validate_artifact(
            tampered_parent_envelope),
        "child parent full-envelope mismatch")

    missing_lineage = copy.deepcopy(artifact)
    missing_lineage["lineage_edges"].pop()
    rejects(
        lambda: SRA.validate_artifact(missing_lineage),
        "missing lineage identity")

    tampered_lineage = copy.deepcopy(artifact)
    tampered_lineage["lineage_edges"][0][
        "payload"]["ribbon_spherical_agreement"] = False
    rejects(
        lambda: SRA.validate_artifact(
            tampered_lineage),
        "lineage classification disagreement")

    wrong_count = copy.deepcopy(artifact)
    wrong_count["completeness_identity"][
        "payload"]["balanced"][
            "raw_child_count"] += 1
    rejects(
        lambda: SRA.validate_artifact(wrong_count),
        "completeness raw count")

    missing_claim = copy.deepcopy(artifact)
    missing_claim["completeness_identity"][
        "payload"]["certified_claims"][
            "balanced_raw_set_smith_complete"] = False
    rejects(
        lambda: SRA.validate_artifact(missing_claim),
        "false completeness claim")

    omitted_claim = copy.deepcopy(artifact)
    del omitted_claim["completeness_identity"][
        "payload"]["certified_claims"][
            "balanced_raw_set_smith_complete"]
    remint_completeness(omitted_claim)
    rejects(
        lambda: SRA.validate_artifact(
            omitted_claim),
        "omitted completeness claim")

    wrong_smith_count = copy.deepcopy(artifact)
    wrong_smith_count["completeness_identity"][
        "payload"]["balanced"][
            "smith_invariants"] = [1, 1, 2]
    remint_completeness(wrong_smith_count)
    rejects(
        lambda: SRA.validate_artifact(
            wrong_smith_count),
        "Smith invariant count mismatch")

    wrong_stabilizer_order = copy.deepcopy(artifact)
    wrong_stabilizer_order["completeness_identity"][
        "payload"]["balanced"][
            "parent_stabilizer_order"] = 1
    remint_completeness(wrong_stabilizer_order)
    rejects(
        lambda: SRA.validate_artifact(
            wrong_stabilizer_order),
        "stabilizer order mismatch")

    enlarged_braided_stabilizer = copy.deepcopy(artifact)
    enlarged_braided_stabilizer[
        "replay_diagnostics"][
            "braided_parent_stabilizer_label_actions"
        ].append(["1", "missing", "labels"])
    rejects(
        lambda: SRA.validate_artifact(
            enlarged_braided_stabilizer),
        "invalid braided stabilizer")

    duplicate_forgetful = copy.deepcopy(artifact)
    duplicate_forgetful["replay_diagnostics"][
        "forgetful_membership_witnesses"].append(
            copy.deepcopy(
                duplicate_forgetful[
                    "replay_diagnostics"][
                        "forgetful_membership_witnesses"][0]))
    rejects(
        lambda: SRA.validate_artifact(
            duplicate_forgetful),
        "duplicate forgetful witness")

    wrong_action_target = copy.deepcopy(artifact)
    wrong_action_target["replay_diagnostics"][
        "complete_action_lineage_witnesses"][0][
            "target_balanced_child"] = 2
    wrong_action_target["replay_diagnostics"][
        "complete_action_lineage_witnesses"][0][
            "target_induced_pivotal_child"] = 2
    rejects(
        lambda: SRA.validate_artifact(
            wrong_action_target),
        "wrong Drinfeld action target")

    wrong_orbit_lineage = copy.deepcopy(artifact)
    wrong_orbit_lineage["replay_diagnostics"][
        "orbit_lineage_witnesses"][0][
            "induced_pivotal_child_orbit"] = 2
    rejects(
        lambda: SRA.validate_artifact(
            wrong_orbit_lineage),
        "wrong orbit-lineage target")

    duplicate_key = (
        raw.decode("utf-8").rstrip()[:-1] +
        ',"schema":"scalar-refinement-bundle@proposal-v1"}')
    rejects(
        lambda: SRA.loads_artifact(duplicate_key),
        "duplicate artifact key")

    with tempfile.TemporaryDirectory() as directory:
        noncanonical = os.path.join(
            directory, "artifact.json")
        with open(
                noncanonical, "w",
                encoding="utf-8") as handle:
            json.dump(artifact, handle, indent=2)
        rejects(
            lambda: SRA.load_artifact(noncanonical),
            "noncanonical persisted bytes")

    print(
        "SCALAR REFINEMENT ARTIFACT TEST PASS: "
        "schema, exact references, partitions, completeness, "
        "lineage, and mutations")


if __name__ == "__main__":
    main()
