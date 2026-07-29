"""Adversarial controls for the proposal MC-6 policy registry."""

import copy
import json
import os
import tempfile

import jsonschema

import atlas_migration_policy_registry as POLICY


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid migration/query policy accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = POLICY.load_registry(
        expected_semantic_sha256=POLICY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert POLICY.registry_semantic_sha256() == (
        POLICY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert registry["registry_version"] == (
        "autotqft-atlas-migration-query-policy@proposal-1")
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    rejects(
        lambda: POLICY.load_registry(require_released=True),
        "proposal registry acquired release authority")

    classifier = POLICY.occurrence_classifier_profile(
        registry, "registered-format-aware-occurrence-kind@v1")
    assert classifier["occurrence_kinds"] == [
        "legacy_identity_occurrence", "legacy_semantic_occurrence"]
    semantic = POLICY.semantic_disposition(registry, "reverified_current")
    assert semantic == {
        "id": "reverified_current",
        "terminal": True,
        "successor_required": True,
        "public_view": "historical_asserted",
    }
    count = POLICY.count_profile(
        registry, "exact-current-state-count@v1")
    assert count["absence_establishes_false"] is False
    assert count["proved_false_minimum_current_support"] == 1
    assert registry["global_policy"][
        "disposition_or_successor_reference_grants_current_authority"] is False
    assert registry["global_policy"][
        "absence_without_current_support_requires_unknown"] is True
    rejects(
        lambda: POLICY.query_scope_profile(
            registry, "caller-selected-scope@v1"),
        "caller-selected query scope")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-migration-policy-") as temporary:
        def mutated(name, change):
            document = copy.deepcopy(registry)
            change(document)
            path = os.path.join(temporary, name)
            _write(path, document)
            return path

        wrong_surface = mutated(
            "wrong-surface.json",
            lambda document: document["migration_surface_registry"].update(
                file_sha256="0" * 64))
        rejects(
            lambda: POLICY.load_registry(wrong_surface),
            "policy detached from the one all-root registry")
        crossed = mutated(
            "crossed.json",
            lambda document: document["semantic_dispositions"][5].update(
                public_view="current_admitted"))
        rejects(
            lambda: POLICY.load_registry(crossed),
            "migration disposition projected into current_admitted")
        absence_false = mutated(
            "absence-false.json",
            lambda document: document["count_profiles"][0].update(
                absence_establishes_false=True))
        rejects(
            lambda: POLICY.load_registry(absence_false),
            "absence became proved false")
        no_successor = mutated(
            "no-successor.json",
            lambda document: document["semantic_dispositions"][5].update(
                successor_required=False))
        rejects(
            lambda: POLICY.load_registry(no_successor),
            "reverified current lost its successor obligation")
        caller_profile = mutated(
            "caller-profile.json",
            lambda document: document[
                "occurrence_classifier_profiles"][0].update(
                    id="caller-selected-kind@v1"))
        rejects(
            lambda: POLICY.load_registry(caller_profile),
            "caller-selected occurrence classifier")
        hidden_blocker = mutated(
            "hidden-blocker.json",
            lambda document: document["open_requirements"].pop())
        rejects(
            lambda: POLICY.load_registry(hidden_blocker),
            "release blocker omitted")
        reordered = mutated(
            "reordered.json",
            lambda document: document["semantic_dispositions"].reverse())
        rejects(
            lambda: POLICY.load_registry(reordered),
            "noncanonical policy order")

    print(
        "atlas_migration_policy_registry_test: single-universe binding, "
        "registered occurrence/disposition/query/count profiles, exact view "
        "routing, absence-is-not-false, and proposal non-authority pass")


if __name__ == "__main__":
    main()
