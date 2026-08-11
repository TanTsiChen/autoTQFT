"""Adversarial controls for the authority-acceptance gap graph."""

import copy

import scalar_a1_release_authority_acceptance_audit as AUDIT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, _raw = AUDIT.load_audit()
    body = document["body"]
    assert body["runtime_root_count"] == 10
    assert body["type_acceptance_profile_count"] == 85
    assert body["type_acceptance_edge_count"] == 677
    assert body["profile_callback_binding_count"] == 170
    assert [row["stage"] for row in body["adapter_acceptance_stages"]] == [
        "route-membership-and-assurance",
        "pair-and-partition-assurance-qualification",
        "selected-proposal-origin-support",
    ]
    assert body["missing_or_incomplete_adapter_stages"] == []
    assert all(
        row["source_present"] is True and
        row["selected_top_level_callable_present_exactly_once"] is True
        for row in body["adapter_acceptance_stages"])
    assert all(
        row["accepted_by_selected_surface"] is False
        for row in body["deferred_authority_sinks"])
    assert body["profile_target_union_is_instance_occurrence_closure"] is False
    assert body["profile_dependency_is_scientific_authority"] is False
    assert body["selected_adapter_surface_complete"] is True
    assert body["authority_acceptance_graph_established"] is False
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["profile_callback_bindings"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "authority graph accepted a missing callback slot")
    changed = copy.deepcopy(document)
    changed["body"]["profile_dependency_is_scientific_authority"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "authority graph promoted a profile dependency to scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["deferred_authority_sinks"][0][
        "accepted_by_selected_surface"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "authority graph accepted a deferred claim class")
    _expect_rejected(
        lambda: AUDIT.load_audit(require_released=True),
        "authority graph acquired released authority")

    print(
        "scalar_a1_release_authority_acceptance_audit_test: exact semantic "
        "seed, ten Runtime roots, 85 profiles/677 type edges, 170 callback "
        "slots, three present adapter stages, route roles, and deferred sinks "
        "are mechanically accounted without treating source presence or "
        "profile unions as instance closure or authority")


if __name__ == "__main__":
    main()
