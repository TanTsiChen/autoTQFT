"""Regression for exact-byte sealed effective-registry source reuse."""

import io
import os

import atlas_validator_component_effective_v19 as V19
import atlas_validator_component_effective_v20 as V20
import atlas_validator_component_effective_v21 as V21
import atlas_validator_component_effective_v22 as V22
import atlas_validator_component_effective_v23 as V23
import atlas_validator_component_effective_v24 as V24
import atlas_validator_component_effective_v25 as V25


def _expect_rejected(function, label):
    try:
        function()
    except ValueError:
        return
    raise AssertionError(label)


def _check(module, overlay_module):
    module._validated_default_template.cache_clear()
    base, overlay = module._default_documents()

    base_schema = base["schema"]
    overlay_schema = overlay["schema"]
    base["schema"] = "caller-mutation"
    overlay["schema"] = "caller-mutation"
    fresh_base, fresh_overlay = module._default_documents()
    assert fresh_base["schema"] == base_schema
    assert fresh_overlay["schema"] == overlay_schema

    _base, base_raw, _overlay, overlay_raw = (
        module._validated_default_template())
    ordinary_open = open

    def reject_changed_source(path, raw, label):
        target = os.path.realpath(path)

        def changed_open(candidate, mode="r", *args, **kwargs):
            if (
                    mode == "rb" and
                    os.path.realpath(os.fspath(candidate)) == target):
                return io.BytesIO(raw + b" ")
            return ordinary_open(candidate, mode, *args, **kwargs)

        module.open = changed_open
        try:
            _expect_rejected(
                module._default_documents,
                module.__name__ + " accepted changed exact " + label +
                " bytes")
        finally:
            del module.open

    reject_changed_source(
        module.BASE.DEFAULT_REGISTRY, base_raw, "base predecessor")
    reject_changed_source(
        overlay_module.DEFAULT_REGISTRY, overlay_raw, "overlay predecessor")

    replay_base, replay_overlay = module._default_documents()
    assert replay_base == fresh_base
    assert replay_overlay == fresh_overlay


def main():
    for module, overlay in (
            (V19, V19.NATIVE_OVERLAY),
            (V20, V20.ADMISSION_OVERLAY),
            (V21, V21.MEMBERSHIP_OVERLAY),
            (V22, V22.C7_OVERLAY),
            (V23, V23.CATEGORY_V2_OVERLAY),
            (V24, V24.RELEASE_OVERLAY),
            (V25, V25.QUALIFICATION_OVERLAY)):
        _check(module, overlay)
    print(
        "atlas_validator_component_effective_sealed_source_test: "
        "seven effective contracts reused sealed documents, rejected caller "
        "mutation, and failed closed on changed exact base and overlay "
        "source bytes")


if __name__ == "__main__":
    main()
