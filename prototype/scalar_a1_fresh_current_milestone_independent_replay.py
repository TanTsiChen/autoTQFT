"""Validate the independent fresh/current milestone replay receipt."""

import hashlib

import canonical_identity as CI


SCHEMA = (
    "scalar-a1-fresh-current-milestone-independent-replay@v1-candidate")
RECEIPT_TAG = (
    "autotqft-scalar-a1-fresh-current-milestone-independent-replay@v1")
RECEIPT_PREFIX = (
    "scalar-a1-fresh-current-milestone-independent-replay-sha256-")
AUTHORITY = (
    "independent_returned_sibling_validity_and_current_terminal_replay_no_"
    "scientific_or_release_authority")

_TRUE_FIELDS = (
    "fixed30_campaign_archive_independently_replayed",
    "selected_subclosures_independently_replayed",
    "all_two_returned_f_presentations_independently_verified",
    "all_four_returned_scalar_fr_presentations_independently_verified",
    "a1_presentation_independently_verified",
    "complete_returned_sibling_closure_replayed",
    "selected_routes_exactly_joined_to_current_terminal",
    "complete_current_85_profile_terminal_replayed",
    "category_algebra_recomputed_for_every_returned_presentation",
    "rank2_complete_gauge_character_action_independently_reconstructed",
    "returned_batch_equivalence_partition_independently_established",
    "unique_scalar_a1_intersection_independently_established",
    "package_independent_replay_complete",
)
_FALSE_FIELDS = (
    "historical_transport_set_equality_independently_replayed",
    "c8_solution_family_coverage", "global_joint_fr_quotient",
    "all_fresh_siblings_downstream_processed",
    "complete_execution_influence_closure", "exact_source_byte_closure",
    "empty_state_genesis_complete", "fresh_end_to_end_milestone_complete",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "release_authority", "admission_authority",
    "writer_authority", "product_authority", "external_union_authority",
    "genesis_authority",
)
_BODY_FIELDS = {
    "activation", "authority", "package_id", "checkpoint_id",
    "fresh_campaign_manifest_id", "current_terminal_manifest_id",
    "fresh_profile_count", "current_terminal_profile_count",
    "fresh_root_count", "fresh_artifact_count",
    "fresh_typed_occurrence_count", "current_terminal_artifact_count",
    "current_terminal_typed_occurrence_count",
    "returned_f_presentation_count",
    "returned_scalar_fr_presentation_count", "a1_presentation_count",
    *_TRUE_FIELDS, *_FALSE_FIELDS,
}


class ScalarA1FreshCurrentMilestoneReplayRejected(ValueError):
    """The independent fresh/current replay receipt failed closed."""


def _receipt_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([RECEIPT_TAG, body])).hexdigest()
    return RECEIPT_PREFIX + digest


def validate_receipt(document, *, package_document=None):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "receipt_id", "body"} or
            document["schema"] != SCHEMA or
            not isinstance(document["body"], dict) or
            set(document["body"]) != _BODY_FIELDS or
            document["receipt_id"] != _receipt_id(document["body"])):
        raise ScalarA1FreshCurrentMilestoneReplayRejected(
            "fresh/current independent receipt identity changed")
    body = document["body"]
    exact_counts = {
        "fresh_profile_count": 30,
        "current_terminal_profile_count": 85,
        "fresh_root_count": 5,
        "returned_f_presentation_count": 2,
        "returned_scalar_fr_presentation_count": 4,
        "a1_presentation_count": 1,
    }
    positive_counts = (
        "fresh_artifact_count", "fresh_typed_occurrence_count",
        "current_terminal_artifact_count",
        "current_terminal_typed_occurrence_count",
    )
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            any(
                not isinstance(body[field], int) or
                isinstance(body[field], bool) or
                body[field] != expected
                for field, expected in exact_counts.items()) or
            any(
                not isinstance(body[field], int) or
                isinstance(body[field], bool) or body[field] <= 0
                for field in positive_counts) or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise ScalarA1FreshCurrentMilestoneReplayRejected(
            "fresh/current independent receipt changed its exact claims")
    if package_document is not None:
        try:
            package_body = package_document["body"]
            if (
                    body["package_id"] != package_document["package_id"] or
                    body["checkpoint_id"] !=
                        package_body["fresh_checkpoint"]["artifact_id"] or
                    body["fresh_campaign_manifest_id"] !=
                        package_body["fresh_campaign_manifest"][
                            "artifact_id"] or
                    body["current_terminal_manifest_id"] !=
                        package_body["current_terminal_manifest"][
                            "artifact_id"] or
                    body["current_terminal_artifact_count"] !=
                        package_body["current_terminal_artifact_count"] or
                    body["current_terminal_typed_occurrence_count"] !=
                        package_body[
                            "current_terminal_typed_occurrence_count"]):
                raise ValueError("package binding changed")
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarA1FreshCurrentMilestoneReplayRejected(
                "fresh/current independent receipt differs from its package") \
                from exc
    return document


def loads_receipt(raw, *, package_document=None):
    if not isinstance(raw, bytes):
        raise ScalarA1FreshCurrentMilestoneReplayRejected(
            "fresh/current independent receipt is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1FreshCurrentMilestoneReplayRejected(
            "fresh/current independent receipt is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1FreshCurrentMilestoneReplayRejected(
            "fresh/current independent receipt is not canonical")
    return validate_receipt(document, package_document=package_document)
