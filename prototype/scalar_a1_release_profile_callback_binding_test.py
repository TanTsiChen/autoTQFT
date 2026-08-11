"""Fast controls for the persisted scalar/A1 callback-definition binding."""

import copy

import scalar_a1_release_profile_callback_binding as BINDING
import scalar_a1_release_profile_callback_binding_independent as INDEPENDENT
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, raw = BINDING.load_binding()
    body = document["body"]
    callbacks = body["callbacks"]
    assert len(callbacks) == BINDING.CALLBACK_COUNT
    assert len({row["artifact_schema"] for row in callbacks}) == (
        BINDING.PROFILE_COUNT)
    assert {row["callback_role"] for row in callbacks} == {
        "validator", "dependency_extractor"}
    assert {row["callable_type"] for row in callbacks} == {
        "builtins.function"}
    assert any(row["callable_kind"] == "factory-local" for row in callbacks)
    assert any(row["callable_kind"] == "factory-lambda" for row in callbacks)
    assert body["profile_coverage_complete"] is True
    assert body["all_callbacks_repo_local_exact_source_bound"] is True
    assert body["callback_execution_independently_replayed"] is False
    assert body["execution_influence_closure_complete"] is False
    for field in BINDING._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False
    _profile, profile_raw = SNAPSHOT.load_registry()
    independent = INDEPENDENT.replay(raw, profile_raw)
    assert independent["binding_id"] == document["binding_id"]
    assert independent["profile_registry_id"] == SNAPSHOT.REGISTRY_ID
    assert independent["profile_count"] == BINDING.PROFILE_COUNT
    assert independent["callback_count"] == BINDING.CALLBACK_COUNT
    assert independent["source_count"] == len(
        body["callback_definition_sources"])
    assert independent["factory_local_count"] > 0
    assert independent["factory_lambda_count"] > 0
    assert independent["callback_execution_independently_replayed"] is False
    assert independent["release_authority"] is False

    changed = copy.deepcopy(document)
    changed["body"]["callbacks"].pop()
    _expect_rejected(
        lambda: BINDING.validate_document(changed),
        "callback binding accepted a missing callback")

    changed = copy.deepcopy(document)
    changed["body"]["callbacks"][0]["source_sha256"] = "0" * 64
    _expect_rejected(
        lambda: BINDING.validate_document(changed),
        "callback binding accepted a changed source digest")

    changed = copy.deepcopy(document)
    changed["body"]["release_authority"] = True
    _expect_rejected(
        lambda: BINDING.validate_document(changed),
        "callback binding accepted release authority")

    _expect_rejected(
        lambda: BINDING.load_binding(require_released=True),
        "callback binding acquired released authority")

    changed_raw = raw.replace(
        b'"release_authority":false', b'"release_authority":true', 1)
    _expect_rejected(
        lambda: INDEPENDENT.replay(changed_raw, profile_raw),
        "independent callback replay accepted changed authority bytes")

    print(
        "scalar_a1_release_profile_callback_binding_test: all 170 callback "
        "definitions were profile-complete and exact-source-bound in both "
        "implementations; factory locals and lambdas stayed explicit, while "
        "execution, transitive closure, occurrences, and every authority "
        "remained open")


if __name__ == "__main__":
    main()
