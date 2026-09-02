"""Read and validate the fixed fresh scalar/A1 G5 package.

This is the narrow Python side of the selected independent replay.  It opens
one already-published package record and checks its exact content identity,
typed references, finite accounting, joins, and authority ceiling.  Package
construction, checkpoint recovery, Runtime reconstruction, release-profile
compilation, and category algebra are deliberately outside this reader.
"""

import hashlib
import os
import re
import stat

import canonical_identity as CI


SCHEMA = "scalar-a1-fresh-current-milestone-package@v1-candidate"
PACKAGE_TAG = "autotqft-scalar-a1-fresh-current-milestone-package@v1"
PACKAGE_PREFIX = "scalar-a1-fresh-current-milestone-package-sha256-"
AUTHORITY = (
    "self_contained_fresh_campaign_and_current_terminal_archive_index_no_"
    "scientific_or_release_authority")
ARCHIVE_LAYOUT = "shared-root-last-closed-artifact-archive@v1"

REFERENCE_SCHEMA = "scientific-artifact-reference@v1"
CHECKPOINT_SCHEMA = (
    "scalar-a1-fresh-campaign-durable-checkpoint@v1-candidate")
CHECKPOINT_PREFIX = "scalar-a1-fresh-campaign-checkpoint-sha256-"
MANIFEST_SCHEMA = "closed-artifact-closure-manifest@v1-candidate"
RECEIPT_ASSEMBLY_SCHEMA = (
    "closed-artifact-receipt-assembly@v1-candidate")
TERMINAL_ROOT_SCHEMA = (
    "scientific-category-release-partition-origin-support-qualification@"
    "v1-candidate")
FIXED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262")
TERMINAL_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "128fa9e2ad3cbfdb445da27b72a1d46a71806b15cbb7d07ac5926796fceb718f")

_LAYOUT_TAG = "autotqft-closed-artifact-archive-address@v1"
_REFERENCE_FIELDS = {
    "schema", "artifact_id", "artifact_schema", "media_type",
    "byte_count", "sha256",
}
_ARTIFACT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/-]*$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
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
    """The fixed fresh/current G5 package failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _package_id(body):
    return PACKAGE_PREFIX + _sha256(CI.canonical_bytes([PACKAGE_TAG, body]))


def _reference(reference, schema, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != _REFERENCE_FIELDS or
            reference.get("schema") != REFERENCE_SCHEMA or
            not isinstance(reference.get("artifact_id"), str) or
            not _ARTIFACT_ID.fullmatch(reference["artifact_id"]) or
            not isinstance(reference.get("artifact_schema"), str) or
            not _PROFILE.fullmatch(reference["artifact_schema"]) or
            reference["artifact_schema"] != schema or
            reference.get("media_type") != "application/json" or
            isinstance(reference.get("byte_count"), bool) or
            not isinstance(reference.get("byte_count"), int) or
            reference["byte_count"] < 0 or
            not isinstance(reference.get("sha256"), str) or
            not _SHA256.fullmatch(reference["sha256"])):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            label + " is not an exact typed artifact reference")
    return reference


def validate_package(document):
    """Validate only the immutable package boundary consumed by G5."""
    try:
        exact = CI.loads_exact_json(CI.canonical_json(document))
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
                FIXED_PROFILE_REGISTRY_ID or
            body["current_terminal_profile_registry_id"] !=
                TERMINAL_PROFILE_REGISTRY_ID or
            body["fresh_root_count"] != 5 or
            any(
                isinstance(body[field], bool) or
                not isinstance(body[field], int) or body[field] <= 0
                for field in (
                    "current_terminal_artifact_count",
                    "current_terminal_typed_occurrence_count")) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "fresh/current package changed its fixed claim boundary")
    _reference(body["fresh_checkpoint"], CHECKPOINT_SCHEMA, "checkpoint")
    for field in (
            "fresh_campaign_manifest", "selected_scalar_manifest",
            "selected_a1_manifest", "current_terminal_manifest"):
        _reference(body[field], MANIFEST_SCHEMA, field)
    scalar = _reference(
        body["selected_scalar_assembly"], RECEIPT_ASSEMBLY_SCHEMA,
        "selected scalar assembly")
    a1 = _reference(
        body["selected_a1_assembly"], RECEIPT_ASSEMBLY_SCHEMA,
        "selected A1 assembly")
    terminal = _reference(
        body["current_terminal_root"], TERMINAL_ROOT_SCHEMA,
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


def _package_path(archive_directory, package_id):
    name = _sha256(CI.canonical_bytes([
        _LAYOUT_TAG, "milestone-package", package_id])) + ".json"
    return os.path.join(archive_directory, "packages", name)


def load_package_document(archive_directory, package_id):
    """Open one canonical package record without loading its old writers."""
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package address is invalid")
    archive = os.path.abspath(archive_directory)
    packages = os.path.join(archive, "packages")
    if any(
            not os.path.isdir(path) or os.path.islink(path)
            for path in (archive, packages)):
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package directory is not a real directory")
    path = _package_path(archive, package_id)
    try:
        metadata = os.lstat(path)
        if not stat.S_ISREG(metadata.st_mode):
            raise OSError("package is not a regular file")
        with open(path, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package bytes are unavailable") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package bytes are not canonical")
    exact = validate_package(document)
    if exact["package_id"] != package_id:
        raise ScalarA1FreshCurrentMilestonePackageRejected(
            "milestone package address and content differ")
    return exact, raw
