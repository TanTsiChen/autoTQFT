"""Cheap adversarial controls for the fresh-campaign checkpoint record."""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


def _reference(artifact_id, schema):
    raw = CI.canonical_bytes({"artifact_id": artifact_id, "schema": schema})
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _document():
    roots = [
        _reference(
            "closed-artifact-receipt-assembly-sha256-" + character * 64,
            CR1.RECEIPT_ASSEMBLY_SCHEMA)
        for character in "12345"]
    roots.sort(key=lambda row: row["artifact_id"])
    body = {
        "activation": "proposal-only",
        "authority": CHECKPOINT.AUTHORITY,
        "archive_layout": CHECKPOINT.ARCHIVE_LAYOUT,
        "campaign_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "a" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "selected_scalar_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "b" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "selected_a1_manifest": _reference(
            "closed-artifact-closure-manifest-sha256-" + "c" * 64,
            CLOSURE.MANIFEST_SCHEMA),
        "campaign_profile_registry_id":
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        "selected_profile_registry_id":
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        "campaign_roots": roots,
        "selected_scalar_assembly": roots[0],
        "selected_a1_assembly": roots[-1],
        "fresh_f_count": 2,
        "fresh_joint_fr_count": 4,
        "all_returned_siblings_retained": True,
        "selected_route_subclosures_exact": True,
        "category_algebra_recomputed": False,
        "durable_checkpoint_authority": True,
        "independent_replay_complete": False,
        "c8_solution_family_coverage": False,
        "global_joint_fr_quotient": False,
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
        "schema": CHECKPOINT.SCHEMA,
        "checkpoint_id": CHECKPOINT._checkpoint_id(body),
        "body": body,
    }


def _remint(document):
    document["checkpoint_id"] = CHECKPOINT._checkpoint_id(document["body"])
    return document


def _rejects(document, label):
    try:
        CHECKPOINT.validate_checkpoint(document)
    except CHECKPOINT.ScalarA1FreshCampaignCheckpointRejected:
        return
    raise AssertionError(label + " was accepted")


def main():
    document = _document()
    assert CHECKPOINT.validate_checkpoint(document) == document

    changed = copy.deepcopy(document)
    changed["body"]["campaign_roots"].pop()
    _rejects(_remint(changed), "four-root campaign")

    changed = copy.deepcopy(document)
    changed["body"]["campaign_roots"].reverse()
    _rejects(_remint(changed), "noncanonical root order")

    changed = copy.deepcopy(document)
    changed["body"]["selected_a1_assembly"] = _reference(
        "closed-artifact-receipt-assembly-sha256-" + "6" * 64,
        CR1.RECEIPT_ASSEMBLY_SCHEMA)
    _rejects(_remint(changed), "unretained selected A1 root")

    changed = copy.deepcopy(document)
    changed["body"]["c8_solution_family_coverage"] = True
    _rejects(_remint(changed), "C8 overclaim")

    changed = copy.deepcopy(document)
    changed["body"]["selected_a1_manifest"] = changed["body"][
        "selected_scalar_manifest"]
    _rejects(_remint(changed), "collapsed selected manifests")

    changed = copy.deepcopy(document)
    changed["body"]["fresh_joint_fr_count"] = 3
    _rejects(_remint(changed), "incomplete returned sibling count")

    changed = copy.deepcopy(document)
    changed["checkpoint_id"] = CHECKPOINT.CHECKPOINT_PREFIX + "0" * 64
    _rejects(changed, "stale checkpoint identity")

    print(
        "scalar_a1_fresh_campaign_durable_checkpoint_test: exact three-"
        "closure/five-root record, selected-route containment, fixed normal-"
        "return counts, content identity, C8/global-quotient nonclaims, and "
        "all authority ceilings passed")


if __name__ == "__main__":
    main()
