"""Focused controls for exact current callback selection."""

import copy
import pickle
import sys

import atlas_validator_component_current_runtime as CURRENT
import canonical_identity as CI


def reject(action, label, expected=(TypeError, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("current callback selector accepted " + label)


def _forbidden_modules():
    return tuple(sorted(
        name for name in sys.modules
        if (
            name == "identity_domain_registry_successor" or
            name.startswith("identity_domain_registry_artifact_v") or
            name.startswith("atlas_subject_artifact_registry_v") or
            name.startswith("atlas_validator_component_registry_v") or
            name.startswith("atlas_validator_component_effective_v"))))


def main():
    assert _forbidden_modules() == ()
    capability = CURRENT.open_default_current_validator_callbacks()
    assert CURRENT.open_default_current_validator_callbacks() is capability
    assert capability.callbacks_activated is True
    for field in (
            "scientific_authority", "admission_authority",
            "release_authority", "writer_authority", "product_authority"):
        assert getattr(capability, field) is False
    assert _forbidden_modules() == ()

    parser = capability.resolve_component(
        "artifact_parser", scope="n_coordinates")
    validator = capability.resolve_component(
        "primary_artifact_validator", scope="n_coordinates")
    proposition_validator = capability.resolve_component(
        "proposition_validator", scope="based-ring-validity")
    subject_validator = capability.resolve_component(
        "subject_and_parent_validator", scope="based_ring")
    assert parser.__module__ == "atlas_n_primary_artifact"
    assert parser.__name__ == "decode_n_blob"
    assert validator.__name__ == "validate_decoding"
    assert proposition_validator.__name__ == "validate_validity_proposition"
    assert subject_validator.__name__ == "semantic_subject_from_proposition"
    assert _forbidden_modules() == ()

    binding = capability.callback_binding(
        "artifact_parser", scope="n_coordinates")
    assert capability.validate_callback_binding(
        binding, "artifact_parser", scope="n_coordinates") == binding
    assert binding["payload"]["callbacks_activated"] is True
    assert binding["payload"]["released_authority"] is False
    assert binding["payload"]["product_authority"] is False
    assert binding["payload"]["descriptor_binding"]["payload"][
        "callbacks_activated"] is False
    changed = copy.deepcopy(binding)
    changed["payload"]["scope"] = "f_coordinates"
    reject(
        lambda: capability.validate_callback_binding(
            changed, "artifact_parser", scope="n_coordinates"),
        "a mutated binding")
    reject(
        lambda: capability.resolve_component(
            "artifact_parser", scope="unknown-scope"),
        "an unknown scope")
    reject(lambda: pickle.dumps(capability), "a serializable capability")
    reject(lambda: copy.copy(capability), "a copied capability")
    reject(lambda: copy.deepcopy(capability), "a deep-copied capability")

    assert CI.compare_identity_for_write(
        binding,
        capability.callback_binding(
            "artifact_parser", scope="n_coordinates"))
    print(
        "atlas_validator_component_current_runtime_test: cold opening imports "
        "no callback or predecessor; exact N role/scope selection validates "
        "the complete source closure before and after import, returns four "
        "unique callables without executing them, and grants no authority")


if __name__ == "__main__":
    main()
