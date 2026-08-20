"""Stream the selected three-source union through native-profile adapters.

This module composes two already separate candidate surfaces:

* the exact, ordered, no-dedup source-record membership selected by
  :mod:`external_record_union_selector`; and
* one source-specific primary native-profile builder plus its independently
  implemented replay session for each selected source.

The result is deliberately only a process-local diagnostic summary.  It does
not retain the per-record candidates, write an artifact, compare against a
blind product, assign an ADR-0031 disposition, or grant reproduction, mapping,
source-correctness, external-error, release, writer, product, or union
authority.
"""

from collections import Counter
import hashlib

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import external_record_union_selector as SELECTOR


AUTHORITY = (
    "streamed_selector_to_source_native_replay_diagnostic_no_reproduction_"
    "no_mapping_no_disposition_no_source_correctness_no_external_error_no_"
    "release_no_writer_no_product_no_union_authority")

_FALSE_AUTHORITIES = {
    "source_authentication_authority": False,
    "source_correctness_authority": False,
    "source_semantic_completeness_authority": False,
    "adapter_inventory_completeness_authority": False,
    "source_assertion_truth_authority": False,
    "native_profile_reproduction_authority": False,
    "exact_category_mapping_authority": False,
    "category_equivalence_authority": False,
    "compatible_fibre_exhaustion_authority": False,
    "exact_s_reconstruction_authority": False,
    "record_disposition_authority": False,
    "external_error_authority": False,
    "blind_product_comparison_authority": False,
    "novelty_authority": False,
    "census_authority": False,
    "genesis_authority": False,
    "release_authority": False,
    "admission_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "external_union_membership_authority": False,
    "external_union_closure_authority": False,
}

_ANYON_REPLAY_KEYS = frozenset({
    "source_id",
    "source_local_occurrence_id",
    "semantic_scope",
    "assertion_item_count",
    "non_assertion_item_count",
    "raw_field_count",
    "category_reference_role_granted",
    "novelty_role_granted",
    "writer_authority_granted",
    "product_authority_granted",
})
_ANYON_FALSE_GRANT_KEYS = frozenset({
    "category_reference_role_granted",
    "novelty_role_granted",
    "writer_authority_granted",
    "product_authority_granted",
})
_ANYON_COUNT_KEYS = frozenset({
    "assertion_item_count",
    "non_assertion_item_count",
    "raw_field_count",
})
_KAC_REPLAY_KEYS = frozenset({
    "source_id",
    "source_record_id",
    "capture_depth",
    "observation_count",
    "observation_field_occurrence_count",
    "construction_metadata_occurrence_count",
    "native_item_count",
    "raw_field_count",
    "assertion_count",
    "non_assertion_count",
    "all_source_field_occurrences_accounted_once",
    "all_present_raw_occurrences_assigned_once",
    "finite_projection_is_capability_boundary",
    "source_correctness_authority_granted",
    "exact_s_reconstruction_authority_granted",
    "category_mapping_or_equivalence_authority_granted",
    "external_error_authority_granted",
    "native_profile_reproduction_authority_granted",
    "release_authority_granted",
    "writer_authority_granted",
    "product_authority_granted",
    "external_union_authority_granted",
})
_KAC_FALSE_GRANT_KEYS = frozenset({
    "source_correctness_authority_granted",
    "exact_s_reconstruction_authority_granted",
    "category_mapping_or_equivalence_authority_granted",
    "external_error_authority_granted",
    "native_profile_reproduction_authority_granted",
    "release_authority_granted",
    "writer_authority_granted",
    "product_authority_granted",
    "external_union_authority_granted",
})
_KAC_COUNT_KEYS = frozenset({
    "observation_count",
    "observation_field_occurrence_count",
    "construction_metadata_occurrence_count",
    "native_item_count",
    "raw_field_count",
    "assertion_count",
    "non_assertion_count",
})


class ExternalRecordSelectedNativeAdapterStreamRejected(ValueError):
    """The selected occurrence did not close through its native route."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "selected-native adapter stream input is not exact JSON") from exc


def _loads_canonical_artifact(raw, label):
    if not isinstance(raw, bytes):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            label + " is not frozen bytes")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(value) != raw:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            label + " is not canonical exact JSON")
    return value


def _framed_update(hasher, raw):
    if not isinstance(raw, bytes):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "stream digest input is not bytes")
    hasher.update(len(raw).to_bytes(8, "big"))
    hasher.update(raw)


def _selection_membership_tables(selection):
    """Return exact source tables while preserving selector iteration order."""
    core = selection["body"]["selection_core"]
    projection_by_id = {}
    expected_ids = {}
    membership_by_projection = {}
    for projection in core["membership_projections"]:
        projection_id = projection["membership_projection_id"]
        body = projection["body"]
        source_id = body["source_id"]
        if projection_id in projection_by_id or source_id in expected_ids:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector membership projection aliases a source")
        projection_by_id[projection_id] = projection
        rows = body["record_memberships"]
        expected_ids[source_id] = tuple(row["record_id"] for row in rows)
        membership_by_projection[projection_id] = {
            row["record_id"]: row for row in rows
        }
        if len(membership_by_projection[projection_id]) != len(rows):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector membership projection aliases a record")
    if set(expected_ids) != set(SELECTOR.MEMBERSHIP_SOURCES):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "selector membership source set changed")
    return (
        core, projection_by_id, membership_by_projection, expected_ids)


def _iter_selected_memberships(
        core, projection_by_id, membership_by_projection):
    """Yield the selector's original identity order without sorting."""
    for identity in core["record_identities"]:
        projection_id = identity["membership_projection_id"]
        try:
            projection = projection_by_id[projection_id]
            membership = membership_by_projection[projection_id][
                identity["record_id"]]
        except KeyError as exc:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector identity lacks its exact membership row") from exc
        source_id = identity["source_id"]
        if projection["body"]["source_id"] != source_id:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector identity crosses source projections")
        yield {
            "source_id": source_id,
            "membership_projection_id": projection_id,
            "record_id": identity["record_id"],
            "source_locator": membership["source_locator"],
        }


def _universe_tables(universes):
    if isinstance(universes, (str, bytes)):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "source universes are not a sequence")
    try:
        exact_universes = [_copy_exact(value) for value in universes]
    except TypeError as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "source universes are not a finite sequence") from exc
    by_source = {}
    records = {}
    for universe in exact_universes:
        try:
            source_id = universe["body"]["source_id"]
            source_records = universe["body"]["records"]
        except (KeyError, TypeError) as exc:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "source universe lacks its record inventory") from exc
        if source_id in by_source:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "source universe is supplied more than once")
        by_source[source_id] = universe
        records[source_id] = {
            row["record_id"]: row for row in source_records
        }
        if len(records[source_id]) != len(source_records):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "source universe aliases a record identity")
    if set(by_source) != set(SELECTOR.MEMBERSHIP_SOURCES):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "selected-native adapter stream requires exactly three universes")
    return exact_universes, by_source, records


def _validate_sessions(primary_sessions, independent_sessions, expected_ids):
    if (
            not isinstance(primary_sessions, dict) or
            set(primary_sessions) != set(SELECTOR.MEMBERSHIP_SOURCES) or
            not isinstance(independent_sessions, dict) or
            set(independent_sessions) != set(SELECTOR.MEMBERSHIP_SOURCES)):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native sessions must name exactly the selected three sources")
    for source_id in SELECTOR.MEMBERSHIP_SOURCES:
        primary = primary_sessions[source_id]
        try:
            supported = primary.supported_record_ids()
        except (AttributeError, TypeError) as exc:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                source_id + " primary session lacks an exact support set") from exc
        if not isinstance(supported, tuple) or supported != expected_ids[source_id]:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                source_id + " native support differs from selector membership")

    # GHY has two time lanes with the same legacy record-key domain.  Only the
    # time-local legacy projection may serve union membership.  This explicit
    # boundary prevents the 657-profile current-support annex from entering by
    # substituting a session object with superficially compatible IDs.
    ghy_primary = primary_sessions["gannon_hoehn"]
    ghy_independent = independent_sessions["gannon_hoehn"]
    try:
        primary_projection = ghy_primary.projection
        independent_projection = ghy_independent.projection
    except AttributeError as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "GHY sessions lack their legacy projection") from exc
    if CI.canonical_bytes(primary_projection) != CI.canonical_bytes(
            independent_projection):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "GHY primary and independent legacy projections differ")
    projection_body = primary_projection.get("body")
    boundaries = (
        projection_body.get("claim_boundaries")
        if isinstance(projection_body, dict) else None)
    if (
            primary_projection.get("schema") !=
            "ghy-native-legacy-successor-projection@v1-candidate" or
            not isinstance(projection_body, dict) or
            projection_body.get("source_id") != "gannon_hoehn" or
            projection_body.get("temporal_scope") != "legacy_capture_only" or
            "annex_role" in projection_body or
            "external_union_membership_authority" in projection_body or
            not isinstance(boundaries, dict) or not boundaries or
            any(value is not False for value in boundaries.values())):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "GHY union route is not the no-authority legacy lane")
    try:
        independent_ids = ghy_independent.supported_record_ids()
    except (AttributeError, TypeError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "GHY independent session lacks its legacy support set") from exc
    if independent_ids != expected_ids["gannon_hoehn"]:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "GHY independent support differs from selector membership")


def _assert_raw_terminal_accounting(profile):
    """Independently recompute the present-raw exactly-once partition."""
    body = profile["body"]
    raw_fields = body["raw_fields"]
    items = body["items"]
    raw_ids = [row["raw_field_id"] for row in raw_fields]
    raw_keys = [row["source_field_occurrence_key"] for row in raw_fields]
    references = Counter(
        raw_id for item in items for raw_id in item["raw_field_ids"])
    expected = Counter({raw_id: 1 for raw_id in raw_ids})
    if (
            len(raw_ids) != len(set(raw_ids)) or
            len(raw_keys) != len(set(raw_keys)) or
            references != expected):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native raw occurrences lack an exactly-once terminal partition")
    accounting = body["item_accounting"]
    if (
            accounting["raw_field_ids"] != sorted(raw_ids) or
            accounting["raw_field_count"] != len(raw_ids) or
            accounting["expected_item_count"] != len(items) or
            accounting["assertion_item_count"] != sum(
                item["item_kind"] == "SCIENTIFIC_ASSERTION"
                for item in items) or
            accounting["non_assertion_item_count"] != sum(
                item["item_kind"] != "SCIENTIFIC_ASSERTION"
                for item in items) or
            accounting[
                "all_adapter_declared_items_accounted_exactly_once"] is not True or
            accounting["all_bound_raw_fields_referenced"] is not True):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native terminal-accounting summary is stale")
    return len(raw_ids), len(items)


def _assert_no_profile_authority(profile):
    boundaries = profile["body"]["claim_boundaries"]
    if not boundaries or any(value is not False for value in boundaries.values()):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native profile escaped its no-authority boundary")


def _artifact_bytes(closure, reference, label):
    try:
        return closure[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            label + " is absent from the candidate closure") from exc


def _assert_strict_nonnegative_counts(summary, keys, source_id):
    """Reject bool-as-int and every non-integral or negative count."""
    if any(
            type(summary.get(key)) is not int or summary[key] < 0
            for key in keys):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            source_id + " independent replay count is not a strict "
            "nonnegative integer")


def _assert_selector_native_join(
        source_id, membership, universe, universe_record, profile, closure):
    record_id = membership["record_id"]
    source_locator = membership["source_locator"]
    if (
            universe_record.get("record_id") != record_id or
            universe_record.get("source_locator") != source_locator):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "selector membership differs from its source-universe record")
    occurrence = profile["body"]["source_occurrence"]
    if occurrence["source_id"] != source_id:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native profile names another selector source")
    snapshot_raw = _artifact_bytes(
        closure, occurrence["source_snapshot"], "source snapshot")
    if snapshot_raw != CI.canonical_bytes(universe["body"]["snapshot"]):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native source snapshot differs from the selected universe")
    source_record_raw = _artifact_bytes(
        closure, occurrence["source_record"], "source record")

    if source_id == "anyonwiki":
        if (
                occurrence["source_local_occurrence_id"] != record_id or
                occurrence["locator"] != NATIVE.build_source_locator(
                    "SOURCE_LOCAL_LOGICAL_KEY",
                    "records/" + record_id.replace(":", "/")) or
                source_record_raw != CI.canonical_bytes(universe_record)):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "AnyonWiki native occurrence differs from selector identity")
        return {"source_record": universe_record}

    source_record = _loads_canonical_artifact(
        source_record_raw, source_id + " native source record")
    if source_id == "gannon_hoehn":
        if (
                source_record.get("schema") !=
                "ghy-native-legacy-successor-record@v1-candidate" or
                source_record.get("legacy_record_id") != record_id or
                source_record.get("source_locator") != source_locator or
                source_record.get("legacy_record") != universe_record or
                source_record.get("source_local_occurrence_id") !=
                occurrence["source_local_occurrence_id"] or
                occurrence["locator"] != NATIVE.build_source_locator(
                    "SOURCE_LOCAL_LOGICAL_KEY",
                    "legacy-listing-locator/" + source_locator)):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "GHY legacy native occurrence differs from selector identity")
        return {"source_record": source_record}

    if source_id != "kac" or not record_id.startswith("KAC:"):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "native composition encountered an unregistered source route")
    local_id = "kac:" + record_id.split(":", 1)[1]
    query = source_record.get("query")
    if not isinstance(query, dict):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "Kac native source record lacks its exact query")
    try:
        query_locator = "%s%d_%d" % (
            query["algebra_type"], query["lie_rank"], query["level"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "Kac native query cannot reconstruct its source locator") from exc
    if (
            source_record.get("source_record_id") != record_id or
            query_locator != source_locator or
            occurrence["source_local_occurrence_id"] != local_id or
            occurrence["locator"] != NATIVE.build_source_locator(
                "SOURCE_LOCAL_LOGICAL_KEY",
                "records/" + "/".join(local_id.split(":")[1:]))):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "Kac native occurrence differs from selector identity")
    return {"source_record": source_record}


def _dispatch_independent_replay(
        source_id, independent, record_id, candidate, profile_raw, closure):
    if source_id == "anyonwiki":
        summary = independent.replay(profile_raw, closure)
        if (
                not isinstance(summary, dict) or
                set(summary) != _ANYON_REPLAY_KEYS or
                summary.get("source_id") != source_id or
                summary.get("source_local_occurrence_id") != record_id or
                summary.get("raw_field_count") is None or
                any(summary[key] is not False
                    for key in _ANYON_FALSE_GRANT_KEYS)):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "AnyonWiki independent replay summary changed")
        _assert_strict_nonnegative_counts(
            summary, _ANYON_COUNT_KEYS, "AnyonWiki")
        return summary
    if source_id == "gannon_hoehn":
        replayed_profile = independent.replay(record_id, candidate)
        if CI.canonical_bytes(replayed_profile) != profile_raw:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "GHY independent replay differs from the primary profile")
        return replayed_profile
    if source_id == "kac":
        summary = independent.replay(profile_raw, closure)
        if (
                not isinstance(summary, dict) or
                set(summary) != _KAC_REPLAY_KEYS or
                summary.get("source_id") != source_id or
                summary.get("source_record_id") != record_id or
                summary.get(
                    "all_source_field_occurrences_accounted_once") is not True or
                summary.get(
                    "all_present_raw_occurrences_assigned_once") is not True or
                summary.get("finite_projection_is_capability_boundary") is not False or
                any(summary[key] is not False
                    for key in _KAC_FALSE_GRANT_KEYS)):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "Kac independent replay summary changed")
        _assert_strict_nonnegative_counts(summary, _KAC_COUNT_KEYS, "Kac")
        return summary
    raise ExternalRecordSelectedNativeAdapterStreamRejected(
        "native composition encountered an unregistered replay route")


def _accumulate_receipt(hasher, receipt):
    """Hash only content-addressed compact identities, never full bytes."""
    _framed_update(hasher, CI.canonical_bytes(receipt))


def _compact_receipt(
        ordinal, membership, profile, closure, replay_result):
    """Retain identities only; never retain profile or artifact bytes."""
    body = profile["body"]
    replay_raw = CI.canonical_bytes(replay_result)
    return {
        "ordinal": ordinal,
        "selector_identity": {
            "source_id": membership["source_id"],
            "membership_projection_id": membership[
                "membership_projection_id"],
            "record_id": membership["record_id"],
        },
        "source_locator": membership["source_locator"],
        "profile_id": profile["profile_id"],
        "source_occurrence_id": body["source_occurrence"][
            "source_occurrence_id"],
        "raw_field_ids": sorted(
            row["raw_field_id"] for row in body["raw_fields"]),
        "item_ids": sorted(row["item_id"] for row in body["items"]),
        "closure_reference_ids": sorted(closure),
        "independent_result_sha256": hashlib.sha256(
            b"autoTQFT\0selected-native-independent-result@v1\0" +
            replay_raw).hexdigest(),
    }


def _finalize_compact_receipts(
        receipts, core, projection_by_id, membership_by_projection):
    """Compare every compact receipt to every selected ordinal exactly."""
    expected_total = core["enumeration"]["total_record_count"]
    expected_source_counts = core["enumeration"]["source_record_counts"]
    if len(receipts) != expected_total:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "compact receipt list does not contain every selector ordinal")
    expected_memberships = _iter_selected_memberships(
        core, projection_by_id, membership_by_projection)
    receipt_source_occurrences = set()
    receipt_profiles = set()
    receipt_raw_fields = set()
    receipt_items = set()
    source_counts = Counter()
    for ordinal, membership in enumerate(expected_memberships):
        receipt = receipts[ordinal]
        expected_selector_identity = {
            "source_id": membership["source_id"],
            "membership_projection_id": membership[
                "membership_projection_id"],
            "record_id": membership["record_id"],
        }
        if (
                receipt["ordinal"] != ordinal or
                receipt["selector_identity"] != expected_selector_identity or
                receipt["source_locator"] != membership["source_locator"]):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "compact receipt differs from its exact selector ordinal")
        for label, values, prior in (
                (
                    "source occurrence", [receipt["source_occurrence_id"]],
                    receipt_source_occurrences),
                ("profile", [receipt["profile_id"]], receipt_profiles),
                ("raw field", receipt["raw_field_ids"], receipt_raw_fields),
                ("native item", receipt["item_ids"], receipt_items)):
            if prior.intersection(values):
                raise ExternalRecordSelectedNativeAdapterStreamRejected(
                    label + " identity is reused in compact receipts")
            prior.update(values)
        if (
                not receipt["closure_reference_ids"] or
                len(receipt["closure_reference_ids"]) !=
                len(set(receipt["closure_reference_ids"])) or
                receipt["raw_field_ids"] != sorted(
                    receipt["raw_field_ids"]) or
                len(receipt["raw_field_ids"]) !=
                len(set(receipt["raw_field_ids"])) or
                receipt["item_ids"] != sorted(receipt["item_ids"]) or
                len(receipt["item_ids"]) != len(set(receipt["item_ids"])) or
                len(receipt["independent_result_sha256"]) != 64):
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "compact receipt closure or independent identity is malformed")
        source_counts[membership["source_id"]] += 1
    if dict(source_counts) != expected_source_counts:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "compact receipts do not reproduce the selector source ordinals")
    return source_counts


def stream_selected_native_adapters(
        selection, universes, *, source_registry, artifact_roots,
        primary_sessions, independent_sessions):
    """Replay and stream every selected source occurrence exactly once.

    The selector and the complete three source universes are replayed before
    dispatch.  Candidate lifetime is one loop iteration.  The function has no
    batch-builder, writer, timeout, RAM ceiling, rank bound, or multiplicity
    bound; resource exhaustion remains an operational failure of the caller.
    """
    exact_universes, universe_by_source, records_by_source = _universe_tables(
        universes)
    try:
        exact_selection = SELECTOR.replay_selection(
            selection, exact_universes, source_registry=source_registry,
            artifact_roots=artifact_roots)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "selector failed exact replay before native dispatch") from exc
    (
        core, projection_by_id, membership_by_projection, expected_ids,
    ) = _selection_membership_tables(exact_selection)
    _validate_sessions(primary_sessions, independent_sessions, expected_ids)

    aggregate = hashlib.sha256()
    _framed_update(
        aggregate, b"autotqft-external-selected-native-adapter-stream@v1-candidate")
    _framed_update(aggregate, exact_selection["selection_id"].encode("utf-8"))
    _framed_update(aggregate, exact_selection["envelope_id"].encode("utf-8"))
    counts = Counter()
    raw_counts = Counter()
    item_counts = Counter()
    seen = set()
    seen_source_occurrence_ids = set()
    seen_profile_ids = set()
    seen_raw_field_ids = set()
    seen_item_ids = set()
    compact_receipts = []

    for ordinal, membership in enumerate(_iter_selected_memberships(
            core, projection_by_id, membership_by_projection)):
        source_id = membership["source_id"]
        record_id = membership["record_id"]
        selected_key = (source_id, membership["membership_projection_id"], record_id)
        if selected_key in seen:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector occurrence was dispatched more than once")
        seen.add(selected_key)
        try:
            universe_record = records_by_source[source_id][record_id]
        except KeyError as exc:
            raise ExternalRecordSelectedNativeAdapterStreamRejected(
                "selector record is absent from its source universe") from exc

        primary = primary_sessions[source_id]
        independent = independent_sessions[source_id]
        candidate = primary.build(record_id)
        profile_raw = candidate.profile_raw
        # Primary candidate construction has already validated the generic
        # profile and complete closure.  Parse canonical bytes here for cheap
        # joins/accounting; the source-specific independent replay below must
        # perform the second full generic profile/closure validation.  A third
        # coordinator validation would add no independent evidence.
        profile = _loads_canonical_artifact(profile_raw, "native profile")
        _assert_no_profile_authority(profile)
        raw_count, item_count = _assert_raw_terminal_accounting(profile)
        body = profile["body"]
        identity_groups = (
            (
                "source occurrence",
                [body["source_occurrence"]["source_occurrence_id"]],
                seen_source_occurrence_ids,
            ),
            ("profile", [profile["profile_id"]], seen_profile_ids),
            (
                "raw field",
                [row["raw_field_id"] for row in body["raw_fields"]],
                seen_raw_field_ids,
            ),
            (
                "native item",
                [row["item_id"] for row in body["items"]],
                seen_item_ids,
            ),
        )
        for label, identities, prior in identity_groups:
            if prior.intersection(identities):
                raise ExternalRecordSelectedNativeAdapterStreamRejected(
                    label + " identity is reused across selected records")
            prior.update(identities)
        closure = candidate.artifact_closure()
        join_context = _assert_selector_native_join(
            source_id, membership, universe_by_source[source_id],
            universe_record, profile, closure)
        replay_result = _dispatch_independent_replay(
            source_id, independent, record_id, candidate, profile_raw, closure)
        if source_id == "anyonwiki":
            accounting = profile["body"]["item_accounting"]
            parse_envelope = _loads_canonical_artifact(
                _artifact_bytes(
                    closure, profile["body"]["bindings"]["parse_envelope"],
                    "AnyonWiki parse envelope"),
                "AnyonWiki parse envelope")
            if (
                    replay_result["semantic_scope"] !=
                    parse_envelope.get("semantic_scope") or
                    replay_result["raw_field_count"] != raw_count or
                    replay_result["assertion_item_count"] !=
                    accounting["assertion_item_count"] or
                    replay_result["non_assertion_item_count"] !=
                    accounting["non_assertion_item_count"]):
                raise ExternalRecordSelectedNativeAdapterStreamRejected(
                    "AnyonWiki independent accounting differs from primary")
        elif source_id == "kac":
            accounting = profile["body"]["item_accounting"]
            source_record = join_context["source_record"]
            observations = source_record.get("observations")
            if (
                    not isinstance(observations, dict) or
                    any(not isinstance(value, dict) or
                        not isinstance(value.get("fields"), dict)
                        for value in observations.values())):
                raise ExternalRecordSelectedNativeAdapterStreamRejected(
                    "Kac exact source observation inventory is malformed")
            observation_field_count = sum(
                len(value["fields"]) for value in observations.values())
            construction_occurrence_count = sum(
                row["source_field_occurrence_key"] ==
                "construction/pinned-source-query-links"
                for row in profile["body"]["raw_fields"])
            if (
                    replay_result["capture_depth"] !=
                    source_record.get("capture_depth") or
                    replay_result["observation_count"] != len(observations) or
                    replay_result["observation_field_occurrence_count"] !=
                    observation_field_count or
                    replay_result["construction_metadata_occurrence_count"] !=
                    construction_occurrence_count or
                    replay_result["raw_field_count"] != raw_count or
                    replay_result["native_item_count"] != item_count or
                    replay_result["assertion_count"] !=
                    accounting["assertion_item_count"] or
                    replay_result["non_assertion_count"] !=
                    accounting["non_assertion_item_count"]):
                raise ExternalRecordSelectedNativeAdapterStreamRejected(
                    "Kac independent accounting differs from primary")
        receipt = _compact_receipt(
            ordinal, membership, profile, closure, replay_result)
        _accumulate_receipt(aggregate, receipt)
        compact_receipts.append(receipt)
        counts[source_id] += 1
        raw_counts[source_id] += raw_count
        item_counts[source_id] += item_count
        del (
            replay_result, closure, profile, profile_raw, candidate,
            universe_record, primary, independent, join_context)

    finalized_counts = _finalize_compact_receipts(
        compact_receipts, core, projection_by_id,
        membership_by_projection)
    expected_total = core["enumeration"]["total_record_count"]
    expected_counts = core["enumeration"]["source_record_counts"]
    if (
            len(seen) != expected_total or
            dict(counts) != expected_counts or
            dict(finalized_counts) != expected_counts):
        raise ExternalRecordSelectedNativeAdapterStreamRejected(
            "streamed native dispatch does not exhaust selector membership")
    return {
        "result_kind": "process-local-selected-native-adapter-stream-diagnostic",
        "authority": AUTHORITY,
        "selection_id": exact_selection["selection_id"],
        "selection_envelope_id": exact_selection["envelope_id"],
        "source_record_counts": {
            source_id: counts[source_id]
            for source_id in SELECTOR.MEMBERSHIP_SOURCES
        },
        "total_record_count": expected_total,
        "raw_terminal_occurrence_counts": {
            source_id: raw_counts[source_id]
            for source_id in SELECTOR.MEMBERSHIP_SOURCES
        },
        "native_item_counts": {
            source_id: item_counts[source_id]
            for source_id in SELECTOR.MEMBERSHIP_SOURCES
        },
        "ordered_stream_sha256": aggregate.hexdigest(),
        "execution_contract": {
            "selector_original_order_preserved": True,
            "deduplicated_before_or_during_dispatch": False,
            "build_many_used": False,
            "candidate_batch_retained": False,
            "compact_identity_receipts_retained_until_finalize": True,
            "full_profile_or_closure_batch_retained": False,
            "global_source_occurrence_profile_raw_field_item_id_reuse_rejected": True,
            "shared_artifact_raw_item_or_equal_bytes_deduplicated": False,
            "persistent_intermediate_written": False,
            "whole_run_timeout_applied": False,
            "memory_cap_applied": False,
            "fixed_expected_stream_digest_required": False,
            "ghy_current_support_annex_included": False,
            "profile_lifetime": "STREAM_ONE_BUILD_REPLAY_ACCOUNT_RELEASE",
        },
        "authority_grants": dict(_FALSE_AUTHORITIES),
    }
