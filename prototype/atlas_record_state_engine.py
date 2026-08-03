"""Version-neutral exact validity propagation for admitted Atlas records.

Record-family adapters own admission, event validation, dependency roles, and
the persisted row schema.  This module owns only the common deterministic
fold from direct validity plus an exact acyclic dependency map to effective
validity and blockers.  It mints no identity and grants no admission, event,
writer, release, or product authority.
"""

from collections.abc import Mapping

import atlas_record_engine as RECORD_ENGINE


class RecordStateConflict(ValueError):
    """One exact admitted record universe has no coherent validity fold."""


def fold_effective_validity(
        records, dependencies, direct_states, *, reference_factory,
        blocker_schema, blocker_record_field="record", streaming=False):
    """Propagate exact direct validity through one closed dependency DAG.

    The three validity states and five basis labels are the existing MC-4
    semantics.  Callers choose only the persisted blocker field name so the
    same mechanics can reproduce legacy ``claim`` rows and successor generic
    ``record`` rows without reinterpreting either document family.
    """
    records = RECORD_ENGINE.validate_record_map(
        records, streaming=streaming)
    if not isinstance(dependencies, Mapping):
        raise ValueError("record-state dependencies are not an exact map")
    if set(dependencies) != set(records):
        raise ValueError("record-state dependencies do not cover every record")
    normalized_dependencies = {}
    for record_id, values in dependencies.items():
        if not isinstance(values, (set, frozenset, list, tuple)):
            raise ValueError("record-state dependency row is not an exact set")
        row = set(values)
        if any(not isinstance(value, str) for value in row):
            raise ValueError("record-state dependency address is not a string")
        if not row.issubset(records):
            raise ValueError("record-state dependency escapes its record map")
        normalized_dependencies[record_id] = row
    if not isinstance(direct_states, Mapping):
        raise ValueError("record-state direct validity is not an exact map")
    if set(direct_states) != set(records):
        raise ValueError("record-state direct validity does not cover every record")
    if any(value not in {"VALID", "UNDER_REVIEW", "INVALIDATED"}
           for value in direct_states.values()):
        raise ValueError("record-state direct validity is unsupported")
    if not callable(reference_factory):
        raise ValueError("record-state reference factory is not callable")
    if not isinstance(blocker_schema, str) or not blocker_schema:
        raise ValueError("record-state blocker schema is empty")
    if not isinstance(blocker_record_field, str) or not blocker_record_field:
        raise ValueError("record-state blocker field is empty")

    memo = {}
    visiting = set()

    def fold(record_id):
        if record_id in memo:
            return memo[record_id]
        if record_id in visiting:
            raise RecordStateConflict(
                "record-state dependency graph contains a cycle")
        visiting.add(record_id)
        dependency_ids = sorted(normalized_dependencies[record_id])
        dependency_rows = [fold(value) for value in dependency_ids]
        blockers = [
            {
                "schema": blocker_schema,
                blocker_record_field: reference_factory(
                    records[dependency_id]),
                "effective_validity": dependency_state["effective"],
            }
            for dependency_id, dependency_state in zip(
                dependency_ids, dependency_rows)
            if dependency_state["effective"] != "VALID"
        ]
        direct = direct_states[record_id]
        if direct == "INVALIDATED":
            effective, basis = "INVALIDATED", "DIRECT_INVALIDATION"
        elif any(
                row["effective_validity"] == "INVALIDATED"
                for row in blockers):
            effective, basis = "INVALIDATED", "DEPENDENCY_INVALIDATION"
        elif direct == "UNDER_REVIEW":
            effective, basis = "UNDER_REVIEW", "DIRECT_UNDER_REVIEW"
        elif blockers:
            effective, basis = "UNDER_REVIEW", "DEPENDENCY_UNDER_REVIEW"
        else:
            effective, basis = (
                "VALID", "ADMISSION_OR_EXPLICIT_REVALIDATION")
        visiting.remove(record_id)
        memo[record_id] = {
            "effective": effective,
            "basis": basis,
            "blockers": blockers,
        }
        return memo[record_id]

    for record_id in sorted(records):
        fold(record_id)
    return memo
