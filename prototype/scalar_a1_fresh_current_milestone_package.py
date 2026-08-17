"""One self-contained archive index for the fresh scalar/A1 milestone.

The package record binds a durable five-root fresh-campaign checkpoint to the
current 85-profile terminal closure in the same content-addressed object
store.  It mechanically requires the exact selected scalar and A1 assembly
roots to occur in both graphs.  Publishing the record is root-last and does
not repeat category algebra.

The package is an input to a separate independent replay.  By itself it has
no independent-replay, scientific, release, admission, writer, product,
external-union, or genesis authority, and it makes no C8/global-quotient or
empty-state source-blind claim.
"""

import hashlib
import os

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT
import scalar_a1_release_current_downstream_occurrence_observation \
    as OBSERVATION
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


SCHEMA = "scalar-a1-fresh-current-milestone-package@v1-candidate"
PACKAGE_TAG = "autotqft-scalar-a1-fresh-current-milestone-package@v1"
PACKAGE_PREFIX = "scalar-a1-fresh-current-milestone-package-sha256-"
AUTHORITY = (
    "self_contained_fresh_campaign_and_current_terminal_archive_index_no_"
    "scientific_or_release_authority")
ARCHIVE_LAYOUT = CHECKPOINT.ARCHIVE_LAYOUT

_BODY_FIELDS = {
    "activation", "authority", "archive_layout", "fresh_checkpoint",
    "fresh_campaign_manifest", "selected_scalar_manifest",
    "selected_a1_manifest", "current_terminal_manifest",
    "selected_scalar_assembly", "selected_a1_assembly",
    "current_terminal_root", "fresh_profile_registry_id",
    "current_terminal_profile_registry_id", "fresh_root_count",
    "current_terminal_artifact_count",
    "current_terminal_typed_occurrence_count",
    "complete_returned_sibling_closure_bound",
    "selected_routes_exactly_shared_with_terminal",
    "current_terminal_archive_bound", "single_archive_object_store",
    "category_algebra_recomputed_during_packaging",
    "independent_replay_complete", "complete_execution_influence_closure",
    "exact_source_byte_closure", "empty_state_genesis_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "all_fresh_siblings_downstream_processed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
}
_TRUE_FIELDS = (
    "complete_returned_sibling_closure_bound",
    "selected_routes_exactly_shared_with_terminal",
    "current_terminal_archive_bound", "single_archive_object_store",
)
_FALSE_FIELDS = (
    "category_algebra_recomputed_during_packaging",
    "independent_replay_complete", "complete_execution_influence_closure",
    "exact_source_byte_closure", "empty_state_genesis_complete",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "all_fresh_siblings_downstream_processed",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)


class ScalarA1FreshCurrentMilestonePackageRejected(ValueError):
    """The fresh/current milestone package failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _package_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([PACKAGE_TAG, body])).hexdigest()
    return PACKAGE_PREFIX + digest


def _reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            label + " is not an exact artifact reference") from exc
    if (
            reference["artifact_schema"] != schema or
            reference["media_type"] != "application/json"):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            label + " has the wrong artifact profile")
    return reference


def validate_package(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh/current package is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "package_id", "body"} or
            exact["schema"] != SCHEMA or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _BODY_FIELDS or
            exact["package_id"] != _package_id(exact["body"])):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh/current package identity or field set changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["archive_layout"] != ARCHIVE_LAYOUT or
            body["fresh_profile_registry_id"] !=
                CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID or
            body["current_terminal_profile_registry_id"] !=
                OBSERVATION.CURRENT_PROFILE_REGISTRY_ID or
            body["fresh_root_count"] != 5 or
            not isinstance(body["current_terminal_artifact_count"], int) or
            isinstance(body["current_terminal_artifact_count"], bool) or
            body["current_terminal_artifact_count"] <= 0 or
            not isinstance(
                body["current_terminal_typed_occurrence_count"], int) or
            isinstance(
                body["current_terminal_typed_occurrence_count"], bool) or
            body["current_terminal_typed_occurrence_count"] <= 0 or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh/current package changed its reviewed claim boundary")
    _reference(body["fresh_checkpoint"], CHECKPOINT.SCHEMA,
               "fresh campaign checkpoint")
    for field in (
            "fresh_campaign_manifest", "selected_scalar_manifest",
            "selected_a1_manifest", "current_terminal_manifest"):
        _reference(body[field], CLOSURE.MANIFEST_SCHEMA, field)
    scalar = _reference(
        body["selected_scalar_assembly"],
        CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "selected scalar assembly")
    a1 = _reference(
        body["selected_a1_assembly"],
        CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "selected A1 assembly")
    terminal = _reference(
        body["current_terminal_root"],
        OBSERVATION.PARTITION_ORIGIN_SUPPORT_SCHEMA,
        "current terminal root")
    if (
            scalar == a1 or terminal == scalar or terminal == a1 or
            len({
                body["fresh_campaign_manifest"]["artifact_id"],
                body["selected_scalar_manifest"]["artifact_id"],
                body["selected_a1_manifest"]["artifact_id"],
                body["current_terminal_manifest"]["artifact_id"],
            }) != 4):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh/current package collapsed distinct roots")
    return exact


def _manifest_reference(resolved):
    return CLOSURE.manifest_reference(resolved.manifest)


def _checkpoint_reference(document):
    raw = CI.canonical_bytes(CHECKPOINT.validate_checkpoint(document))
    return CONTRACT.artifact_reference(
        document["checkpoint_id"], CHECKPOINT.SCHEMA, raw)


def _package_document(
        checkpoint_document, campaign_resolved, scalar_resolved, a1_resolved,
        terminal_resolved):
    checkpoint_document = CHECKPOINT.validate_checkpoint(checkpoint_document)
    expected_checkpoint = CHECKPOINT._checkpoint_document(
        campaign_resolved, scalar_resolved, a1_resolved)
    if expected_checkpoint != checkpoint_document:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh checkpoint differs from its supplied exact closures")
    terminal_facts = OBSERVATION.validate_observation(
        terminal_resolved.manifest)
    if len(terminal_resolved.root_ids) != 1:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "current terminal closure does not have one exact root")
    terminal_references = {
        artifact_id: terminal_resolved.artifact_reference(artifact_id)
        for artifact_id in terminal_resolved.artifact_ids}
    checkpoint_body = checkpoint_document["body"]
    for field in ("selected_scalar_assembly", "selected_a1_assembly"):
        reference = checkpoint_body[field]
        if terminal_references.get(reference["artifact_id"]) != reference:
            raise ScalarA1FreshCurrentMilestonePackageRejected(
                "current terminal closure did not consume the exact " + field)
    terminal_root = terminal_resolved.artifact_reference(
        terminal_resolved.root_ids[0])
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "archive_layout": ARCHIVE_LAYOUT,
        "fresh_checkpoint": _checkpoint_reference(checkpoint_document),
        "fresh_campaign_manifest": checkpoint_body["campaign_manifest"],
        "selected_scalar_manifest":
            checkpoint_body["selected_scalar_manifest"],
        "selected_a1_manifest": checkpoint_body["selected_a1_manifest"],
        "current_terminal_manifest": _manifest_reference(terminal_resolved),
        "selected_scalar_assembly":
            checkpoint_body["selected_scalar_assembly"],
        "selected_a1_assembly": checkpoint_body["selected_a1_assembly"],
        "current_terminal_root": terminal_root,
        "fresh_profile_registry_id":
            checkpoint_body["campaign_profile_registry_id"],
        "current_terminal_profile_registry_id":
            terminal_facts["profile_registry_id"],
        "fresh_root_count": len(checkpoint_body["campaign_roots"]),
        "current_terminal_artifact_count": terminal_facts["artifact_count"],
        "current_terminal_typed_occurrence_count":
            terminal_facts["dependency_occurrence_count"],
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
    return validate_package({
        "schema": SCHEMA,
        "package_id": _package_id(body),
        "body": body,
    })


def _package_path(archive_directory, package_id):
    return os.path.join(
        archive_directory, "packages",
        ARCHIVE._layout_name("milestone-package", package_id, ".json"))


def _publish(document, archive_directory, quarantine_directory=None):
    archive_directory = ARCHIVE._ensure_directory(archive_directory)
    packages = ARCHIVE._ensure_directory(
        os.path.join(archive_directory, "packages"))
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(archive_directory),
            os.path.basename(archive_directory) + "-quarantine")
    raw = CI.canonical_bytes(validate_package(document))
    path = _package_path(archive_directory, document["package_id"])
    created = ARCHIVE._publish_exact(
        path, raw, kind="milestone-package", address=document["package_id"],
        quarantine_directory=os.path.abspath(quarantine_directory))
    ARCHIVE._fsync_directory(packages)
    ARCHIVE._fsync_directory(archive_directory)
    if ARCHIVE._read_regular(path, "fresh/current milestone package") != raw:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "published milestone package changed exact bytes")
    return "PUBLISHED" if created else "IDEMPOTENT"


def publish_package(
        checkpoint_result, campaign_resolved, scalar_resolved, a1_resolved,
        terminal_resolved, terminal_archive_result, archive_directory,
        quarantine_directory=None):
    """Publish the final cross-root package record after both archives."""
    try:
        checkpoint_document = checkpoint_result["document"]
        if (
                checkpoint_result["durable_checkpoint_authority"] is not True or
                terminal_archive_result["manifest_id"] !=
                    terminal_resolved.manifest_id or
                terminal_archive_result["physical_closure_replayed"] is not True or
                terminal_archive_result["archive_persistence_authority"] is
                    not True or
                terminal_archive_result["category_algebra_recomputed"] is
                    not False or
                any(
                    terminal_archive_result[field] is not False
                    for field in (
                        "scientific_authority", "admission_authority",
                        "product_writer_authority", "product_authority"))):
            raise ValueError("archive result changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone packaging requires both durable archive results") \
            from exc
    document = _package_document(
        checkpoint_document, campaign_resolved, scalar_resolved,
        a1_resolved, terminal_resolved)
    publication = _publish(
        document, archive_directory, quarantine_directory)
    return {
        "document": document,
        "package_id": document["package_id"],
        "package_publication": publication,
        "self_contained_archive_index_complete": True,
        "category_algebra_recomputed": False,
        "independent_replay_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_package_document(archive_directory, package_id):
    """Load only the exact package index, without replaying closure roots."""
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    packages = os.path.join(archive_directory, "packages")
    if any(
            not os.path.isdir(path) or os.path.islink(path)
            for path in (archive_directory, packages)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package directory is not a real directory")
    path = _package_path(archive_directory, package_id)
    try:
        raw = ARCHIVE._read_regular(path, "fresh/current milestone package")
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (FileNotFoundError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package bytes are unavailable") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package bytes are not canonical")
    return validate_package(document), raw


def load_package(archive_directory, package_id):
    """Replay the primary archive joins; independent replay remains separate."""
    document, _raw = load_package_document(archive_directory, package_id)
    checkpoint_id = document["body"]["fresh_checkpoint"]["artifact_id"]
    loaded = CHECKPOINT.load_checkpoint(archive_directory, checkpoint_id)

    import scalar_a1_release_direct_profile_subregistries as PROFILES

    registry = PROFILES.compile_direct_origin_support_profile_registry_candidate()
    terminal = ARCHIVE.open_archive_session(registry).load(
        archive_directory,
        document["body"]["current_terminal_manifest"]["artifact_id"])
    expected = _package_document(
        loaded["document"], loaded["campaign_resolved"],
        loaded["scalar_resolved"], loaded["a1_resolved"], terminal)
    if expected != document:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package differs from its archived closure roots")
    return {
        "document": document,
        "checkpoint": loaded,
        "terminal_resolved": terminal,
        "self_contained_archive_index_complete": True,
        "category_algebra_recomputed": False,
        "independent_replay_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
