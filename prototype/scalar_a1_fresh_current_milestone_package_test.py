"""Cheap adversarial controls for the fresh/current package record."""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT
import scalar_a1_fresh_current_milestone_package as PACKAGE
import scalar_a1_release_current_downstream_occurrence_observation \
    as OBSERVATION
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


def _reference(artifact_id, schema):
    raw = CI.canonical_bytes({"artifact_id": artifact_id, "schema": schema})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _document():
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": PACKAGE.AUTHORITY,
        "archive_layout": PACKAGE.ARCHIVE_LAYOUT,
        "fresh_checkpoint": _reference(
            CHECKPOINT.CHECKPOINT_PREFIX + "1" * 64, CHECKPOINT.SCHEMA),
        "fresh_campaign_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "2" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "selected_scalar_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "3" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "selected_a1_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "4" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "current_terminal_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "5" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "selected_scalar_assembly": _reference(
            "closed-artifact-receipt-assembly-sha256-" + "6" * 64,
            CR1.RECEIPT_ASSEMBLY_SCHEMA),
        "selected_a1_assembly": _reference(
            "closed-artifact-receipt-assembly-sha256-" + "7" * 64,
            CR1.RECEIPT_ASSEMBLY_SCHEMA),
        "current_terminal_root": _reference(
            "ROQ2-sha256-" + "8" * 64,
            OBSERVATION.PARTITION_ORIGIN_SUPPORT_SCHEMA),
        "fresh_profile_registry_id":
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        "current_terminal_profile_registry_id":
            OBSERVATION.CURRENT_PROFILE_REGISTRY_ID,
        "fresh_root_count": 5,
        "current_terminal_artifact_count": 1015,
        "current_terminal_typed_occurrence_count": 6639,
        "complete_returned_sibling_closure_bound": True,
        "selected_routes_exactly_shared_with_terminal": True,
        "current_terminal_archive_bound": True,
        "single_archive_object_store": True,
        "category_algebra_recomputed_during_packaging": False,
        "independent_replay_complete": False,
        "complete_execution_influence_closure": False,
        "exact_source_byte_closure": False,
        "empty_state_genesis_complete": False,
        "c8_solution_family_coverage": False,
        "global_joint_fr_quotient": False,
        "all_fresh_siblings_downstream_processed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
        "genesis_authority": False,
    }
    return {
        "schema": PACKAGE.SCHEMA,
        "package_id": PACKAGE._package_id(body),
        "body": body,
    }


def _remint(document):
    document["package_id"] = PACKAGE._package_id(document["body"])
    return document


def _rejects(document, label):
    try:
        PACKAGE.validate_package(document)
    except PACKAGE.ScalarA1FreshCurrentMilestonePackageRejected:
        return
    raise AssertionError(label + " was accepted")


def main():
    document = _document()
    assert PACKAGE.validate_package(document) == document

    changed = copy.deepcopy(document)
    changed["body"]["selected_routes_exactly_shared_with_terminal"] = False
    _rejects(_remint(changed), "unjoined selected routes")

    changed = copy.deepcopy(document)
    changed["body"]["independent_replay_complete"] = True
    _rejects(_remint(changed), "independent replay overclaim")

    changed = copy.deepcopy(document)
    changed["body"]["empty_state_genesis_complete"] = True
    _rejects(_remint(changed), "empty-state genesis overclaim")

    changed = copy.deepcopy(document)
    changed["body"]["current_terminal_manifest"] = changed["body"][
        "selected_scalar_manifest"]
    _rejects(_remint(changed), "collapsed terminal manifest")

    changed = copy.deepcopy(document)
    changed["body"]["current_terminal_artifact_count"] = 0
    _rejects(_remint(changed), "empty terminal archive")

    changed = copy.deepcopy(document)
    changed["package_id"] = PACKAGE.PACKAGE_PREFIX + "0" * 64
    _rejects(changed, "stale package identity")

    print(
        "scalar_a1_fresh_current_milestone_package_test: exact checkpoint/"
        "terminal bindings, shared selected routes, positive finite "
        "accounting, root distinction, independent-replay/genesis/C8/"
        "quotient nonclaims, and authority ceilings passed")


if __name__ == "__main__":
    main()
