#!/usr/bin/env python3
"""Plan the next exact pair needed by the selected Z5 survivor partition.

This module adds no equivalence algorithm and executes no scientific kernel.
Its generic control consumes locally valid comparison subjects plus already
terminal pair dispositions, processes the subjects in stable subject-key
order, and returns either one missing pair or the existing category-v2
selected-scope partition.  The production Z5 entry first requires complete
positive-root coverage of one common frozen survivor inventory.

The sufficient proof graph is deliberately sparse: one exact equivalence edge
for every non-anchor class member and one exact distinctness edge between every
pair of class anchors.  Extra completed pairs may inform planning but are not
copied into the terminal partition.  Nonterminal pair records are never
treated as evidence.  The result grants no category identity, quotient,
census, resume, release, writer, or product authority.
"""

from __future__ import annotations

import cyclic_near_group_seed_survivor_verification as SURVIVOR
from autotqft.evidence import exact_json as CI
import solver_verifier_category_v2_candidate as CATEGORY_V2


class SurvivorPartitionPlanRejected(ValueError):
    """The selected scope or terminal pair graph was inconsistent."""


_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "category_identity_authority",
    "global_quotient_authority",
    "census_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)


def _reject(message: str) -> None:
    raise SurvivorPartitionPlanRejected(message)


def _comparison_subject_from_positive_bundle(document, raw_by_id):
    SURVIVOR._proved_parent_member(document, raw_by_id)
    body = document["body"]
    return CATEGORY_V2.unclassified_comparison_subject(
        category_level="F",
        categorical_profile="fusion_category",
        mathematical_ruleset="equivalence@v2",
        presentation=body["subject"],
        local_validity_evidence=body["verification_receipt"],
    )


def comparison_subject_from_reopened_verification(output_root):
    """Derive the stable unclassified subject of one proved Z5 root.

    The verifier owner performs the complete physical reopen and positive
    parent check.  This projection changes neither the root nor its evidence.
    """
    document, raw_by_id = SURVIVOR._reopen_verification_bytes(output_root)
    return _comparison_subject_from_positive_bundle(document, raw_by_id)


def complete_inventory_scope_from_reopened_verifications(output_roots):
    """Bind one complete selected inventory before pair scheduling.

    The generic planner below is intentionally useful for finite focused
    controls.  A real Z5 execution has a stronger boundary: every survivor in
    the common frozen inventory must have one complete positive verification
    root before its canonical order may select the next pair.  This function
    enforces that boundary without executing equivalence or persisting state.
    """
    try:
        roots = tuple(output_roots)
    except TypeError as exc:
        raise SurvivorPartitionPlanRejected(
            "selected inventory verification roots are not iterable") from exc
    if not roots:
        _reject("selected inventory has no verification roots")

    common_inventory_reference = None
    common_inventory_raw = None
    observed = {}
    for root in roots:
        try:
            document, raw_by_id = SURVIVOR._reopen_verification_bytes(root)
            body = document["body"]
            inventory_reference = body["inventory"]
            inventory_raw = raw_by_id[inventory_reference["artifact_id"]]
            ordinal = body["survivor_ordinal"]
            coordinate_key = body["exact_invariant_coordinate_key"]
            subject = _comparison_subject_from_positive_bundle(
                document, raw_by_id)
            verification_id = document["verification_id"]
        except (KeyError, TypeError, ValueError) as exc:
            raise SurvivorPartitionPlanRejected(
                "selected inventory received an invalid positive root") from exc
        if type(ordinal) is not int or ordinal <= 0:
            _reject("selected inventory root has an invalid survivor ordinal")
        if not isinstance(coordinate_key, str) or not coordinate_key:
            _reject("selected inventory root has no exact coordinate key")
        if ordinal in observed:
            _reject("selected inventory repeats one survivor ordinal")
        if common_inventory_reference is None:
            common_inventory_reference = inventory_reference
            common_inventory_raw = inventory_raw
        elif (
                inventory_reference != common_inventory_reference or
                inventory_raw != common_inventory_raw):
            _reject("selected verification roots bind different inventories")
        observed[ordinal] = {
            "survivor_ordinal": ordinal,
            "exact_invariant_coordinate_key": coordinate_key,
            "subject": subject,
            "verification_id": verification_id,
        }

    try:
        inventory = CI.loads_canonical_document(
            common_inventory_raw, "selected survivor inventory")
        rows = inventory["body"]["survivors"]
        declared_count = inventory["body"][
            "distinct_exact_invariant_coordinate_key_count"]
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorPartitionPlanRejected(
            "selected inventory document is invalid") from exc
    if not isinstance(rows, list) or not rows:
        _reject("selected inventory has no survivors")
    if type(declared_count) is not int or declared_count != len(rows):
        _reject("selected inventory survivor denominator changed")

    expected = {}
    for row in rows:
        try:
            ordinal = row["survivor_ordinal"]
            coordinate_key = row["exact_invariant_coordinate_key"]
        except (KeyError, TypeError) as exc:
            raise SurvivorPartitionPlanRejected(
                "selected inventory survivor row is invalid") from exc
        if (
                type(ordinal) is not int or ordinal <= 0 or
                not isinstance(coordinate_key, str) or not coordinate_key):
            _reject("selected inventory survivor row is invalid")
        if ordinal in expected:
            _reject("selected inventory repeats one declared survivor")
        expected[ordinal] = coordinate_key
    if set(expected) != set(range(1, len(expected) + 1)):
        _reject("selected inventory survivor ordinals are not contiguous")
    if len(set(expected.values())) != len(expected):
        _reject("selected inventory repeats one exact coordinate key")
    if set(observed) != set(expected):
        _reject("selected positive roots do not cover the frozen inventory")
    for ordinal, coordinate_key in expected.items():
        if observed[ordinal]["exact_invariant_coordinate_key"] != coordinate_key:
            _reject("selected positive root changed its inventory coordinate")

    records = tuple(observed[ordinal] for ordinal in sorted(observed))
    subject_keys = [row["subject"]["subject_key"] for row in records]
    if len(subject_keys) != len(set(subject_keys)):
        _reject("selected inventory roots repeat one comparison subject")
    return {
        "inventory": dict(common_inventory_reference),
        "records": records,
        "subjects": tuple(row["subject"] for row in records),
    }


def plan_complete_inventory_partition(output_roots, pair_dispositions):
    """Plan only after the common frozen survivor inventory is complete."""
    selected = complete_inventory_scope_from_reopened_verifications(
        output_roots)
    plan = dict(plan_selected_partition(
        selected["subjects"], pair_dispositions))
    plan["selected_inventory"] = selected["inventory"]
    plan["selected_survivors"] = tuple({
        "survivor_ordinal": row["survivor_ordinal"],
        "exact_invariant_coordinate_key": row[
            "exact_invariant_coordinate_key"],
        "subject_key": row["subject"]["subject_key"],
        "verification_id": row["verification_id"],
    } for row in selected["records"])
    return plan


def _pair_key(left_key: str, right_key: str) -> tuple[str, str]:
    if left_key == right_key:
        _reject("a selected partition pair repeats one subject")
    return tuple(sorted((left_key, right_key)))


def _terminal_pair_index(scope_members, pair_dispositions):
    subjects_by_key = {
        subject["subject_key"]: subject for subject in scope_members}
    index = {}
    for pair in pair_dispositions:
        try:
            CATEGORY_V2.validate_pair_disposition(pair)
            body = pair["canonical_identity"]["payload"]
            subjects = body["subjects"]
            disposition = body["disposition"]
        except (IndexError, KeyError, TypeError, ValueError) as exc:
            raise SurvivorPartitionPlanRejected(
                "selected partition received an invalid pair disposition"
            ) from exc
        if disposition not in {"EQUIVALENT", "DISTINCT"}:
            _reject("selected partition received a nonterminal pair")
        key = _pair_key(
            subjects[0]["subject_key"], subjects[1]["subject_key"])
        if key in index:
            _reject("selected partition repeats one terminal pair")
        for subject in subjects:
            scoped = subjects_by_key.get(subject["subject_key"])
            if scoped is None or scoped != subject:
                _reject(
                    "terminal pair endpoint differs from the selected scope")
        index[key] = pair
    return index


def _pair_disposition(pair) -> str:
    return pair["canonical_identity"]["payload"]["disposition"]


def _check_terminal_graph_consistency(scope_members, pair_index) -> None:
    parent = {
        member["subject_key"]: member["subject_key"]
        for member in scope_members
    }

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def union(left, right):
        left_root = find(left)
        right_root = find(right)
        if left_root != right_root:
            parent[max(left_root, right_root)] = min(left_root, right_root)

    for key, pair in pair_index.items():
        if _pair_disposition(pair) == "EQUIVALENT":
            union(*key)
    for key, pair in pair_index.items():
        if (_pair_disposition(pair) == "DISTINCT"
                and find(key[0]) == find(key[1])):
            _reject(
                "terminal distinctness contradicts the terminal equivalence "
                "closure")


def _check_assigned_consistency(classes, pair_index) -> None:
    class_by_key = {}
    for class_index, members in enumerate(classes):
        for member in members:
            class_by_key[member["subject_key"]] = class_index
    for (left, right), pair in pair_index.items():
        if left not in class_by_key or right not in class_by_key:
            continue
        same_class = class_by_key[left] == class_by_key[right]
        disposition = _pair_disposition(pair)
        if disposition == "EQUIVALENT" and not same_class:
            _reject("terminal equivalence crosses two planned classes")
        if disposition == "DISTINCT" and same_class:
            _reject("terminal distinctness lies inside one planned class")


def _result(
        *, scope, classes, required_keys, pair_index, processed_count,
        next_pair=None, partition=None):
    required_pairs = tuple(pair_index[key] for key in required_keys)
    class_keys = tuple(tuple(
        member["subject_key"] for member in members) for members in classes)
    complete = next_pair is None
    return {
        "status": "COMPLETE" if complete else "PAIR_REQUIRED",
        "selected_scope": scope,
        "selected_member_count": scope["canonical_identity"]["payload"]
            ["member_count"],
        "processed_member_count": processed_count,
        "classes": class_keys,
        "required_pair_keys": tuple(required_keys),
        "required_pair_dispositions": required_pairs,
        "terminal_input_pair_count": len(pair_index),
        "next_pair": next_pair,
        "partition": partition,
        **{field: False for field in _FALSE_AUTHORITIES},
    }


def plan_selected_partition(subjects, pair_dispositions):
    """Return one deterministic missing pair or a sufficient exact partition.

    Subjects are processed in the canonical order established by the existing
    selected-scope owner.  A later subject joins an earlier class through the
    lexicographically first already terminal equivalence edge, if one exists.
    Otherwise it is compared with each current class anchor in order.  If all
    anchor pairs are terminally distinct, it starts a new class.
    """
    try:
        scope = CATEGORY_V2.build_selected_scope(tuple(subjects))
        members = scope["canonical_identity"]["payload"]["members"]
        pair_index = _terminal_pair_index(
            members, tuple(pair_dispositions))
        _check_terminal_graph_consistency(members, pair_index)
    except SurvivorPartitionPlanRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorPartitionPlanRejected(
            "selected partition scope is invalid") from exc

    classes = []
    required_keys = []
    required_set = set()

    def require(key):
        if key not in required_set:
            required_set.add(key)
            required_keys.append(key)

    for ordinal, subject in enumerate(members, start=1):
        if not classes:
            classes.append([subject])
            continue

        equivalent_edges = []
        for class_index, class_members in enumerate(classes):
            for prior in class_members:
                key = _pair_key(
                    prior["subject_key"], subject["subject_key"])
                pair = pair_index.get(key)
                if pair is not None and _pair_disposition(pair) == "EQUIVALENT":
                    equivalent_edges.append((key, class_index))
        equivalent_classes = {row[1] for row in equivalent_edges}
        if len(equivalent_classes) > 1:
            _reject(
                "one subject is terminally equivalent to distinct planned "
                "classes")
        if equivalent_edges:
            key, class_index = min(equivalent_edges)
            classes[class_index].append(subject)
            require(key)
            _check_assigned_consistency(classes, pair_index)
            continue

        anchor_distinct_keys = []
        matched_class = None
        for class_index, class_members in enumerate(classes):
            anchor = class_members[0]
            key = _pair_key(
                anchor["subject_key"], subject["subject_key"])
            pair = pair_index.get(key)
            if pair is None:
                return _result(
                    scope=scope,
                    classes=classes,
                    required_keys=required_keys,
                    pair_index=pair_index,
                    processed_count=ordinal - 1,
                    next_pair=tuple(sorted(
                        (anchor, subject), key=lambda row: row["subject_key"])),
                )
            if _pair_disposition(pair) == "EQUIVALENT":
                matched_class = class_index
                require(key)
                break
            anchor_distinct_keys.append(key)

        if matched_class is not None:
            classes[matched_class].append(subject)
        else:
            for key in anchor_distinct_keys:
                require(key)
            classes.append([subject])
        _check_assigned_consistency(classes, pair_index)

    _check_assigned_consistency(classes, pair_index)
    class_keys = tuple(tuple(
        member["subject_key"] for member in class_members)
        for class_members in classes)
    required_pairs = tuple(pair_index[key] for key in required_keys)
    try:
        partition = CATEGORY_V2.build_partition(
            scope, class_keys, required_pairs)
        CATEGORY_V2.validate_partition_with_dependencies(
            partition, scope, required_pairs)
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorPartitionPlanRejected(
            "planned terminal proof subset does not establish the partition"
        ) from exc
    return _result(
        scope=scope,
        classes=classes,
        required_keys=required_keys,
        pair_index=pair_index,
        processed_count=len(members),
        partition=partition,
    )
