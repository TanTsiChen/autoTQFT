"""Adversarial controls for the direct scalar/A1 profile compiler."""

import inspect
import sys
from types import SimpleNamespace

import scalar_a1_release_direct_profile_registry as DIRECT
import scalar_a1_release_profile_callback_binding as CALLBACKS
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT


_LEGACY_COMPILER = (
    "solver_verifier_category_v2_release_origin_support_profile_registry")
_FORBIDDEN_RUNTIME_MODULES = {
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "solver_verifier_category_v2_matrix_pair_adapter",
}


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    assert _LEGACY_COMPILER not in sys.modules
    assert not (_FORBIDDEN_RUNTIME_MODULES & set(sys.modules))
    assert not inspect.signature(
        DIRECT.compile_scalar_a1_release_profile_registry_direct_candidate
    ).parameters

    compiled = (
        DIRECT.compile_scalar_a1_release_profile_registry_direct_candidate())
    snapshot, _snapshot_raw = SNAPSHOT.load_registry()
    binding, _binding_raw = CALLBACKS.load_binding()
    assert compiled.document == snapshot
    assert compiled.reference["artifact_id"] == SNAPSHOT.REGISTRY_ID
    assert len(compiled._profiles) == SNAPSHOT.PROFILE_COUNT == 85
    assert len(binding["body"]["callbacks"]) == 170
    assert compiled.scientific_authority is False
    assert _LEGACY_COMPILER not in sys.modules
    assert not (_FORBIDDEN_RUNTIME_MODULES & set(sys.modules))

    module = DIRECT._CALLBACK_MODULES["closed_artifact_closure"]
    original = module.loads_exact_profile_registry
    module.loads_exact_profile_registry = module.loads_exact_closure_manifest
    try:
        _expect_rejected(
            DIRECT.compile_scalar_a1_release_profile_registry_direct_candidate,
            "direct compiler accepted a substituted top-level callback")
    finally:
        module.loads_exact_profile_registry = original

    original_factory = DIRECT.CR1.compile_scalar_a1_profile_registry_candidate
    DIRECT.CR1.compile_scalar_a1_profile_registry_candidate = (
        lambda: SimpleNamespace(_profiles={}))
    try:
        _expect_rejected(
            DIRECT.compile_scalar_a1_release_profile_registry_direct_candidate,
            "direct compiler accepted a substituted local-callback factory")
    finally:
        DIRECT.CR1.compile_scalar_a1_profile_registry_candidate = (
            original_factory)

    print(
        "scalar_a1_release_direct_profile_registry_test: the direct fixed "
        "compiler reproduced all 85 descriptors and 170 exact callback "
        "bindings without importing the legacy compiler, matrix adapter, or "
        "Runtime-v10-v12; callback execution and every authority remain open")


if __name__ == "__main__":
    main()
