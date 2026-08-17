"""Focused controls for the persisted current snapshot and callback binding."""

import copy

import closed_artifact_closure as CLOSURE
import gen_scalar_a1_release_current_profile_callback_binding as GEN_BINDING
import gen_scalar_a1_release_current_profile_registry_snapshot as GEN_SNAPSHOT
import scalar_a1_release_current_direct_profile_registry as DIRECT
import scalar_a1_release_current_profile_callback_binding as BINDING
import scalar_a1_release_current_profile_registry as CURRENT
import scalar_a1_release_current_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_profile_registry_snapshot as HISTORICAL
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_cr1_adapter as CR1


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def _rows(document):
    return {
        row["artifact_schema"]: row
        for row in document["body"]["profiles"]}


def main():
    historical, _historical_raw = HISTORICAL.load_registry()
    snapshot, _snapshot_raw = SNAPSHOT.load_registry()
    binding, _binding_raw = BINDING.load_binding()
    assert snapshot == GEN_SNAPSHOT.expected_document()
    assert binding == GEN_BINDING.expected_document()
    assert len(snapshot["body"]["profiles"]) == 88
    assert len(binding["body"]["callbacks"]) == 176
    assert binding["body"]["profile_registry_snapshot"]["registry_id"] == (
        snapshot["registry_id"])

    historical_rows = _rows(historical)
    current_rows = _rows(snapshot)
    assert set(current_rows) - set(historical_rows) == {
        "identity-domain-registry@v1",
        "atlas-subject-artifact-current-registry@v1-candidate",
        "atlas-validator-component-current-registry@v1-candidate",
    }
    assert {
        schema for schema in historical_rows
        if current_rows[schema] != historical_rows[schema]
    } == {
        CR1.CR1_RUNTIME_SCHEMA,
        CLOSURE.MANIFEST_SCHEMA,
        RELEASE.ROUTE_SCHEMA,
    }
    live = CURRENT.compile_current_origin_support_profile_registry_candidate()
    direct = (
        DIRECT.compile_scalar_a1_release_current_profile_registry_direct_candidate())
    assert live.document == snapshot == direct.document
    assert live.reference == direct.reference
    stage_compilers = (
        (CURRENT.compile_current_successor_profile_registry_candidate,
         DIRECT.compile_current_successor_profile_registry_candidate),
        (CURRENT.compile_current_c6_profile_registry_candidate,
         DIRECT.compile_current_c6_profile_registry_candidate),
        (CURRENT.compile_current_c6_assurance_profile_registry_candidate,
         DIRECT.compile_current_c6_assurance_profile_registry_candidate),
        (CURRENT.compile_current_native_profile_registry_candidate,
         DIRECT.compile_current_native_profile_registry_candidate),
        (CURRENT.compile_current_admission_profile_registry_candidate,
         DIRECT.compile_current_admission_profile_registry_candidate),
        (CURRENT.compile_current_membership_profile_registry_candidate,
         DIRECT.compile_current_membership_profile_registry_candidate),
        (CURRENT.compile_current_independent_c7_profile_registry_candidate,
         DIRECT.compile_current_independent_c7_profile_registry_candidate),
        (CURRENT.compile_current_release_basis_profile_registry_candidate,
         DIRECT.compile_current_release_basis_profile_registry_candidate),
        (CURRENT.compile_current_qualification_profile_registry_candidate,
         DIRECT.compile_current_qualification_profile_registry_candidate),
        (CURRENT.compile_current_origin_support_profile_registry_candidate,
         DIRECT.compile_current_origin_support_profile_registry_candidate),
    )
    for live_compiler, direct_compiler in stage_compilers:
        live_stage = live_compiler()
        direct_stage = direct_compiler()
        assert live_stage.document == direct_stage.document
        assert live_stage.reference == direct_stage.reference

    changed = copy.deepcopy(binding)
    changed["body"]["callbacks"].pop()
    _expect_rejected(
        lambda: BINDING.validate_document(changed),
        "current binding accepted a missing callback")
    changed = copy.deepcopy(binding)
    changed["body"]["release_authority"] = True
    _expect_rejected(
        lambda: BINDING.validate_document(changed),
        "current binding accepted release authority")
    _expect_rejected(
        lambda: SNAPSHOT.load_registry(require_released=True),
        "current snapshot acquired release authority")
    _expect_rejected(
        lambda: BINDING.load_binding(require_released=True),
        "current binding acquired release authority")

    print(
        "scalar_a1_release_current_profile_snapshot_binding_test: exact "
        "historical-85/current-88 Runtime and closure-target differential, "
        "persisted current snapshot, "
        "176 source-bound callback slots, direct/live compiler equality, "
        "mutation rejection, and no-authority controls passed")


if __name__ == "__main__":
    main()
