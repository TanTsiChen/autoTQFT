"""Lane-neutral scientific projection for bounded discovery results.

The projection removes implementation and operational route details while
retaining every ordered local-validity/identity occurrence claim.  It does not
validate a result and grants no validity, identity, reference, novelty,
admission, release, writer, or product authority.
"""

from __future__ import annotations

from typing import Any

from autotqft.evidence import exact_json as CI


class BoundedDiscoveryScientificProjectionRejected(ValueError):
    """A bounded result lacks one field required by the exact projection."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedDiscoveryScientificProjectionRejected(
            "bounded discovery projection input is not exact JSON") from exc


def scientific_projection(
        result: dict[str, Any],
        validity: dict[str, Any]) -> dict[str, Any]:
    """Return ordered bounded-search science without implementation provenance.

    The validity artifact reference is intentionally not projected: its ID,
    hash, and byte count remint when implementation bindings change.  Instead
    the complete scientific validity content needed here is projected from the
    supplied frozen document itself.
    """
    try:
        body = result["body"]
        validity_body = validity["body"]
        occurrences = []
        for row in body["identity_occurrences"]:
            identity_body = row["survivor_identity_result"]["body"]
            occurrences.append({
                "survivor_locator": row["survivor_locator"],
                "fusion_archive_binding": identity_body[
                    "fusion_archive_binding"],
                "braided_archive_binding": identity_body[
                    "braided_archive_binding"],
                "fusion_semantic_parent": identity_body[
                    "fusion_semantic_parent"],
                "semantic_subject": identity_body["semantic_subject"],
                "equivalence_ruleset": identity_body[
                    "equivalence_ruleset"],
            })
        return _copy_exact({
            "validity": {
                "source_mode": validity_body["source_mode"],
                "cohort": validity_body["cohort"],
                "operational_scope": validity_body["operational_scope"],
                "ring_runs": validity_body["ring_runs"],
                "survivor_locators": validity_body["survivor_locators"],
                "all_proved_f_parents_opened": validity_body[
                    "all_proved_f_parents_opened"],
                "all_normal_return_batches_locally_verified_in_full":
                    validity_body[
                        "all_normal_return_batches_locally_verified_in_full"],
                "all_proved_r_occurrences_retained": validity_body[
                    "all_proved_r_occurrences_retained"],
                "identity_phase_started": validity_body[
                    "identity_phase_started"],
                "execution_topology_observation": validity_body[
                    "execution_topology_observation"],
            },
            "outcome": body["outcome"],
            "identity_occurrence_count": body[
                "identity_kernel_execution_count"],
            "identity_occurrences": occurrences,
            "all_exact_valid_identity_occurrences_retained": body[
                "all_exact_valid_identity_occurrences_retained"],
            "first_positive_short_circuit_used": body[
                "first_positive_short_circuit_used"],
            "local_category_algebra_recomputed_post_freeze": body[
                "local_category_algebra_recomputed_post_freeze"],
        })
    except (KeyError, TypeError) as exc:
        raise BoundedDiscoveryScientificProjectionRejected(
            "bounded discovery result lacks its scientific projection") \
            from exc
