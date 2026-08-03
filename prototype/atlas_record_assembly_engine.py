"""Version-neutral exact conflict and cover mechanics for Atlas assembly.

Adapters validate record-family semantics and choose persisted field names.
This module only partitions already validated records by exact key/value and
compares complete identity covers.  It grants no state, scope, writer,
release, or product authority.
"""

from collections.abc import Mapping

import canonical_identity as CI
import atlas_record_engine as RECORD_ENGINE


class RecordAssemblyConflict(ValueError):
    """An exact admitted record view is incomplete or conflicting."""


def exclusive_exact_value_groups(
        records, *, projection, reference_factory, copy_exact,
        value_group_schema, key_group_schema,
        record_references_field="records", record_count_field="record_count",
        key_reference_field="record_key"):
    """Partition validated records by exact key and exact JSON value."""
    if not isinstance(records, (list, tuple)):
        raise ValueError("assembly conflict input is not an exact array")
    if not all(callable(value) for value in (
            projection, reference_factory, copy_exact)):
        raise ValueError("assembly conflict adapter is incomplete")
    by_key = {}
    for record in records:
        key, value = projection(record)
        RECORD_ENGINE.validate_identity_streaming(key)
        CI.canonical_bytes(value)
        group = by_key.setdefault(key["id"], {
            "key": key,
            "values": {},
        })
        RECORD_ENGINE.same_identity(
            group["key"], key, "current record key", streaming=True)
        value_bytes = CI.canonical_json(value)
        group["values"].setdefault(value_bytes, {
            "value": copy_exact(value), "records": []})["records"].append(
                record)

    rows = []
    conflict_count = 0
    for key_id in sorted(by_key):
        entry = by_key[key_id]
        value_rows = []
        for value_key in sorted(entry["values"]):
            value_entry = entry["values"][value_key]
            references = [
                reference_factory(row) for row in value_entry["records"]]
            references.sort(key=CI.canonical_json)
            value_rows.append({
                "schema": value_group_schema,
                "value": value_entry["value"],
                record_references_field: references,
                record_count_field: len(references),
            })
        outcome = "CONFLICT" if len(value_rows) > 1 else "COMPATIBLE"
        if outcome == "CONFLICT":
            conflict_count += 1
        rows.append({
            "schema": key_group_schema,
            key_reference_field: reference_factory(entry["key"]),
            "relation_profile": "exclusive_exact_value@v1",
            "value_groups": value_rows,
            "distinct_value_count": len(value_rows),
            "outcome": outcome,
        })
    rows.sort(key=CI.canonical_json)
    return rows, conflict_count


def require_exact_identity_cover(left, right, label, *, streaming=False):
    """Require two address maps to contain equal complete identities."""
    if not isinstance(left, Mapping) or not isinstance(right, Mapping):
        raise ValueError("%s cover is not an exact map" % label)
    missing = sorted(set(left) - set(right))
    extra = sorted(set(right) - set(left))
    if missing or extra:
        raise RecordAssemblyConflict(
            "%s exact cover differs (missing=%s, extra=%s)" %
            (label, missing, extra))
    for item_id in sorted(left):
        RECORD_ENGINE.same_identity(
            left[item_id], right[item_id], label, streaming=streaming)
    return left
