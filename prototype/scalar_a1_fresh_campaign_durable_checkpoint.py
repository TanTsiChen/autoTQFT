"""Durable, resumable checkpoint for one fresh scalar/A1 campaign.

The checkpoint publishes three already validated CR-1 closure roots into one
shared content-addressed archive: the complete five-root campaign and the two
selected one-root scalar/A1 subclosures.  A small content-addressed checkpoint
record is published last.  Reloading it reconstructs the two process-local
runtime-bound route capabilities without invoking the solver or category
algebra, so an interrupted expensive downstream can resume from exact bytes.

This is operational persistence and exact join evidence only.  It is not an
independent replay, a C8/global-quotient claim, a scientific verdict, or any
form of release, admission, writer, product, external-union, or genesis
authority.
"""

import hashlib
import os

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import scalar_a1_fresh_source_blind_campaign_closure as CAMPAIGN_CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_archive as CR1_ARCHIVE
import solver_verifier_cr1_runtime_adapter as RUNTIME_BOUND


SCHEMA = "scalar-a1-fresh-campaign-durable-checkpoint@v1-candidate"
CHECKPOINT_TAG = "autotqft-scalar-a1-fresh-campaign-durable-checkpoint@v1"
CHECKPOINT_PREFIX = "scalar-a1-fresh-campaign-checkpoint-sha256-"
AUTHORITY = (
    "durable_exact_fresh_campaign_resume_checkpoint_no_scientific_or_"
    "release_authority")
ARCHIVE_LAYOUT = "shared-root-last-closed-artifact-archive@v1"

_BODY_FIELDS = {
    "activation", "authority", "archive_layout",
    "campaign_manifest", "selected_scalar_manifest",
    "selected_a1_manifest", "campaign_profile_registry_id",
    "selected_profile_registry_id", "campaign_roots",
    "selected_scalar_assembly", "selected_a1_assembly",
    "fresh_f_count", "fresh_joint_fr_count",
    "all_returned_siblings_retained",
    "selected_route_subclosures_exact", "category_algebra_recomputed",
    "durable_checkpoint_authority", "independent_replay_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
}
_FALSE_FIELDS = (
    "category_algebra_recomputed", "independent_replay_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)


class ScalarA1FreshCampaignCheckpointRejected(ValueError):
    """The fresh-campaign durable checkpoint failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _checkpoint_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([CHECKPOINT_TAG, body])).hexdigest()
    return CHECKPOINT_PREFIX + digest


def _reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCampaignCheckpointRejected(
            label + " is not an exact artifact reference") from exc
    if (
            reference["artifact_schema"] != schema or
            reference["media_type"] != "application/json"):
        raise ScalarA1FreshCampaignCheckpointRejected(
            label + " has the wrong exact profile")
    return reference


def validate_checkpoint(document):
    """Validate the content identity and authority ceiling of one record."""
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "checkpoint_id", "body"} or
            exact["schema"] != SCHEMA or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _BODY_FIELDS or
            exact["checkpoint_id"] != _checkpoint_id(exact["body"])):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint identity or field set changed")
    body = exact["body"]
    if (
            body["activation"] != "proposal-only" or
            body["authority"] != AUTHORITY or
            body["archive_layout"] != ARCHIVE_LAYOUT or
            body["campaign_profile_registry_id"] !=
                CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID or
            body["selected_profile_registry_id"] !=
                CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID or
            body["fresh_f_count"] != 2 or
            body["fresh_joint_fr_count"] != 4 or
            body["all_returned_siblings_retained"] is not True or
            body["selected_route_subclosures_exact"] is not True or
            body["durable_checkpoint_authority"] is not True or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint changed its reviewed claim boundary")
    _reference(
        body["campaign_manifest"], CLOSURE.MANIFEST_SCHEMA,
        "campaign manifest")
    _reference(
        body["selected_scalar_manifest"], CLOSURE.MANIFEST_SCHEMA,
        "selected scalar manifest")
    _reference(
        body["selected_a1_manifest"], CLOSURE.MANIFEST_SCHEMA,
        "selected A1 manifest")
    roots = body["campaign_roots"]
    if not isinstance(roots, list) or len(roots) != (
            CAMPAIGN_CLOSURE.ROOT_COUNT):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint changed its canonical five roots")
    for index, reference in enumerate(roots):
        _reference(
            reference, CR1.RECEIPT_ASSEMBLY_SCHEMA,
            "campaign root %d" % index)
    root_ids = [row["artifact_id"] for row in roots]
    if root_ids != sorted(set(root_ids)):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint changed its canonical five roots")
    scalar = _reference(
        body["selected_scalar_assembly"], CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "selected scalar assembly")
    a1 = _reference(
        body["selected_a1_assembly"], CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "selected A1 assembly")
    if (
            scalar == a1 or scalar not in roots or a1 not in roots or
            len({
                body["campaign_manifest"]["artifact_id"],
                body["selected_scalar_manifest"]["artifact_id"],
                body["selected_a1_manifest"]["artifact_id"],
            }) != 3):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign selected roots or closure roots collapsed")
    return exact


def _manifest_reference(resolved):
    return CLOSURE.manifest_reference(resolved.manifest)


def _exact_subclosure(campaign_resolved, selected_resolved, label):
    if len(selected_resolved.root_ids) != 1:
        raise ScalarA1FreshCampaignCheckpointRejected(
            label + " does not have one selected assembly root")
    campaign_references = {
        artifact_id: campaign_resolved.artifact_reference(artifact_id)
        for artifact_id in campaign_resolved.artifact_ids}
    if selected_resolved.root_ids[0] not in campaign_resolved.root_ids:
        raise ScalarA1FreshCampaignCheckpointRejected(
            label + " root is absent from the complete campaign")
    for artifact_id in selected_resolved.artifact_ids:
        if (
                campaign_references.get(artifact_id) !=
                    selected_resolved.artifact_reference(artifact_id) or
                campaign_resolved.artifact_bytes(artifact_id) !=
                    selected_resolved.artifact_bytes(artifact_id)):
            raise ScalarA1FreshCampaignCheckpointRejected(
                label + " differs from its complete-campaign subclosure")


def _open_runtime_bound_closure(resolved):
    """Recover one typed route without changing the bound CR-1 source set."""
    context = RUNTIME_BOUND._bound_context()
    if (
            not isinstance(resolved, CLOSURE.ResolvedArtifactClosure) or
            resolved.manifest["body"]["profile_registry"] !=
                context["profile_registry"].reference or
            len(resolved.root_ids) != 1):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "checkpoint route is not one exact fixed-registry closure")
    assembly_reference = resolved.artifact_reference(resolved.root_ids[0])
    if assembly_reference["artifact_schema"] != CR1.RECEIPT_ASSEMBLY_SCHEMA:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "checkpoint route root is not a receipt assembly")
    assembly = CR1._resolved_document(resolved, assembly_reference)
    CR1._validate_receipt_assembly(assembly)
    state_reference = assembly["body"]["receipt_state"]
    state = CR1._resolved_document(resolved, state_reference)
    CR1._validate_receipt_state(state)
    outer_reference = assembly["body"]["receipt_root"]
    if state["body"]["receipt_root"] != outer_reference:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "checkpoint route state/assembly binding changed")
    schema = outer_reference["artifact_schema"]
    if schema == CR1.RUNTIME_BOUND_CHAIN_SCHEMA:
        symmetry = False
    elif schema == CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA:
        symmetry = True
    else:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "checkpoint route selected an unsupported runtime root")
    outer, legacy_reference, runtime_document = (
        RUNTIME_BOUND._validate_runtime_projection(
            resolved, outer_reference, symmetry=symmetry))
    if (
            runtime_document != context["runtime_document"] or
            outer["body"]["closure_runtime_contract"] !=
                context["runtime_reference"]):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "checkpoint route selected another RuntimeContract")
    RUNTIME_BOUND._validate_state_assembly_projection(
        resolved, assembly_reference, state_reference, outer_reference,
        symmetry=symmetry)
    if symmetry:
        _legacy, receipt = CR1._validate_resolved_symmetry(
            resolved, legacy_reference)
        return RUNTIME_BOUND.RuntimeBoundSymmetryReceipt(
            resolved, outer_reference, legacy_reference, state_reference,
            assembly_reference, CI.canonical_bytes(receipt),
            context["component_binding"])
    _legacy, fusion_receipt, braided_receipt = (
        CR1._validate_resolved_chain(resolved, legacy_reference))
    return RUNTIME_BOUND.RuntimeBoundCategoryReceiptChain(
        resolved, outer_reference, legacy_reference, state_reference,
        assembly_reference, CI.canonical_bytes(fusion_receipt),
        CI.canonical_bytes(braided_receipt), context["component_binding"])


def _checkpoint_document(
        campaign_resolved, scalar_resolved, a1_resolved):
    CAMPAIGN_CLOSURE.validate_fresh_campaign_closure(campaign_resolved)
    scalar = _open_runtime_bound_closure(scalar_resolved)
    a1 = _open_runtime_bound_closure(a1_resolved)
    if (
            not isinstance(
                scalar, RUNTIME_BOUND.RuntimeBoundCategoryReceiptChain) or
            not isinstance(a1, RUNTIME_BOUND.RuntimeBoundSymmetryReceipt)):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign selected routes changed scalar/A1 roles")
    _exact_subclosure(campaign_resolved, scalar_resolved, "selected scalar")
    _exact_subclosure(campaign_resolved, a1_resolved, "selected A1")
    roots = [
        campaign_resolved.artifact_reference(root_id)
        for root_id in campaign_resolved.root_ids]
    roots.sort(key=lambda row: row["artifact_id"])
    body = {
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "archive_layout": ARCHIVE_LAYOUT,
        "campaign_manifest": _manifest_reference(campaign_resolved),
        "selected_scalar_manifest": _manifest_reference(scalar_resolved),
        "selected_a1_manifest": _manifest_reference(a1_resolved),
        "campaign_profile_registry_id":
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        "selected_profile_registry_id":
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        "campaign_roots": roots,
        "selected_scalar_assembly":
            scalar_resolved.artifact_reference(scalar_resolved.root_ids[0]),
        "selected_a1_assembly":
            a1_resolved.artifact_reference(a1_resolved.root_ids[0]),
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
    return validate_checkpoint({
        "schema": SCHEMA,
        "checkpoint_id": _checkpoint_id(body),
        "body": body,
    })


def _campaign_archive_session():
    registry = CR1.compile_scalar_a1_profile_registry_candidate()
    return ARCHIVE.open_archive_session(registry)


def _checkpoint_path(archive_directory, checkpoint_id):
    return os.path.join(
        archive_directory, "checkpoints",
        ARCHIVE._layout_name("checkpoint", checkpoint_id, ".json"))


def _publish_checkpoint(document, archive_directory, quarantine_directory):
    archive_directory = ARCHIVE._ensure_directory(archive_directory)
    checkpoints = ARCHIVE._ensure_directory(
        os.path.join(archive_directory, "checkpoints"))
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(archive_directory),
            os.path.basename(archive_directory) + "-quarantine")
    raw = CI.canonical_bytes(validate_checkpoint(document))
    path = _checkpoint_path(archive_directory, document["checkpoint_id"])
    created = ARCHIVE._publish_exact(
        path, raw, kind="checkpoint", address=document["checkpoint_id"],
        quarantine_directory=os.path.abspath(quarantine_directory))
    ARCHIVE._fsync_directory(checkpoints)
    ARCHIVE._fsync_directory(archive_directory)
    if ARCHIVE._read_regular(path, "fresh campaign checkpoint") != raw:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "published fresh campaign checkpoint changed exact bytes")
    return "PUBLISHED" if created else "IDEMPOTENT"


def archive_checkpoint(
        campaign_resolved, scalar_resolved, a1_resolved,
        archive_directory, quarantine_directory=None):
    """Publish all three roots and the resumable record, with no algebra."""
    document = _checkpoint_document(
        campaign_resolved, scalar_resolved, a1_resolved)
    campaign_result = _campaign_archive_session().archive(
        campaign_resolved, archive_directory, quarantine_directory)
    route_session = CR1_ARCHIVE.open_cr1_archive_session()
    scalar_result = route_session.archive(
        scalar_resolved, archive_directory, quarantine_directory)
    a1_result = route_session.archive(
        a1_resolved, archive_directory, quarantine_directory)
    results = (campaign_result, scalar_result, a1_result)
    if (
            [row["manifest_id"] for row in results] != [
                document["body"]["campaign_manifest"]["artifact_id"],
                document["body"]["selected_scalar_manifest"]["artifact_id"],
                document["body"]["selected_a1_manifest"]["artifact_id"],
            ] or
            any(row["physical_closure_replayed"] is not True for row in results) or
            any(row["category_algebra_recomputed"] is not False for row in results) or
            any(row["archive_persistence_authority"] is not True for row in results) or
            any(row[field] is not False for row in results for field in (
                "scientific_authority", "admission_authority",
                "product_writer_authority", "product_authority"))):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign archive results changed their exact boundary")
    publication = _publish_checkpoint(
        document, archive_directory, quarantine_directory)
    return {
        "document": document,
        "checkpoint_id": document["checkpoint_id"],
        "checkpoint_publication": publication,
        "campaign_archive_result": campaign_result,
        "selected_scalar_archive_result": scalar_result,
        "selected_a1_archive_result": a1_result,
        "durable_checkpoint_authority": True,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_checkpoint(archive_directory, checkpoint_id):
    """Reload all roots and recover the selected typed routes exactly."""
    if (
            not isinstance(checkpoint_id, str) or
            not checkpoint_id.startswith(CHECKPOINT_PREFIX)):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    checkpoints = os.path.join(archive_directory, "checkpoints")
    if any(
            not os.path.isdir(path) or os.path.islink(path)
            for path in (archive_directory, checkpoints)):
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint directory is not a real directory")
    path = _checkpoint_path(archive_directory, checkpoint_id)
    try:
        raw = ARCHIVE._read_regular(path, "fresh campaign checkpoint")
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (FileNotFoundError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint bytes are unavailable") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint bytes are not canonical")
    document = validate_checkpoint(document)
    body = document["body"]
    campaign = _campaign_archive_session().load(
        archive_directory, body["campaign_manifest"]["artifact_id"])
    route_session = CR1_ARCHIVE.open_cr1_archive_session()
    scalar_resolved = route_session.load(
        archive_directory, body["selected_scalar_manifest"]["artifact_id"])
    a1_resolved = route_session.load(
        archive_directory, body["selected_a1_manifest"]["artifact_id"])
    expected = _checkpoint_document(
        campaign, scalar_resolved, a1_resolved)
    if expected != document:
        raise ScalarA1FreshCampaignCheckpointRejected(
            "fresh campaign checkpoint differs from its archived closures")
    return {
        "document": document,
        "campaign_resolved": campaign,
        "scalar_resolved": scalar_resolved,
        "a1_resolved": a1_resolved,
        "scalar_route": _open_runtime_bound_closure(scalar_resolved),
        "a1_route": _open_runtime_bound_closure(a1_resolved),
        "durable_checkpoint_authority": True,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
