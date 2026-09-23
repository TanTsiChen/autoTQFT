"""Shared field/item vocabulary for process-local AnyonWiki interpretation.

The primary and independent source readers own meaning. These constructors
only arrange values; they validate nothing and grant no mathematical authority.
Raw source bytes and interpreted payloads are passed directly, without an
artifact-ID graph, candidate serialization or retained-profile protocol.
Historical profiles remain replayable through their producing Git revisions.
"""

AUTHORITY = "source_projection_only_no_validity_reproduction_mapping_error_or_admission"


def build_raw_field(key, raw_item_id, locator, raw, *, media_type="text/plain"):
    return {
        "source_field_occurrence_key": key, "raw_item_id": raw_item_id,
        "field_locator": {"locator_profile": "source-specific-logical-key@v1",
                          "value": locator},
        "raw": raw, "media_type": media_type,
    }


def explicit_profiles(state, profile_ids=()):
    return {"state": state, "profile_ids": sorted(profile_ids)}


def build_assertion_item(
        native_item_key, source_field_occurrence_keys, raw_field_keys, *,
        assertion_profile, assertion_payload, subject_level, source_subject_key,
        epistemic_qualifier, conventions, units, coordinate_ordering, comparison_mode):
    return {
        "native_item_key": native_item_key, "item_kind": "SCIENTIFIC_ASSERTION",
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_keys": sorted(raw_field_keys),
        "assertion": {
            "assertion_profile": assertion_profile, "assertion_payload": assertion_payload,
            "subject": {"subject_level": subject_level, "source_subject_key": source_subject_key},
            "epistemic_qualifier": epistemic_qualifier, "conventions": conventions,
            "units": units, "coordinate_ordering": coordinate_ordering,
            "comparison_mode": comparison_mode,
        },
    }


def build_non_assertion_item(
        native_item_key, item_kind, source_field_occurrence_keys, raw_field_keys, *,
        detail_profile):
    return {
        "native_item_key": native_item_key, "item_kind": item_kind,
        "source_field_occurrence_keys": sorted(source_field_occurrence_keys),
        "raw_field_keys": sorted(raw_field_keys),
        "non_assertion": {"state": item_kind, "detail_profile": detail_profile,
                          "evidence_artifacts": []},
    }
