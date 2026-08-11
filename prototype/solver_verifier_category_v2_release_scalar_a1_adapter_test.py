"""Focused controls for the real scalar/A1 ADR-0042 adapter boundary."""

import atlas_runtime_contract_v11 as RUNTIME
import canonical_identity as CI
import solver_verifier_category_v2_release_scalar_a1_adapter as ADAPTER
import solver_verifier_contract as CONTRACT


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid scalar/A1 release adapter accepted: " + label)


def raises_identity_collision(action, label):
    try:
        action()
    except CI.IdentityCollisionError:
        return
    except Exception as exc:
        raise AssertionError(
            "release adapter collision raised the wrong exception: " + label) \
            from exc
    raise AssertionError(
        "release adapter collision was not quarantined: " + label)


def main():
    runtime = RUNTIME.open_category_release_runtime()
    roots = ADAPTER._root_assignments(runtime)
    assert set(roots) == {
        "component_registry_root",
        "identity_registry_root",
        "runtime_contract_root",
    }
    for role, (reference, raw) in roots.items():
        CONTRACT._validate_artifact_reference(reference)
        assert reference["artifact_schema"] == "json-document-source@v1"
        assert reference["byte_count"] == len(raw)
        assert RUNTIME.REPO.encode("utf-8") not in CI.canonical_bytes(
            reference)
        document = CI.loads_exact_json(raw.decode("utf-8"))
        assert (
            document.get("activation") == "release-candidate" or
            document.get("body", {}).get("activation") ==
                "release-candidate")
        assert document.get(
            "product_authority",
            document.get("body", {}).get("product_authority")) is False
        assert role.endswith("_root")

    changed = ADAPTER._root_assignments(runtime)
    changed["identity_registry_root"][0]["sha256"] = "0" * 64
    assert ADAPTER._root_assignments(runtime) == roots

    raw = b"{}"
    first = RUNTIME._source_reference("prototype/a.json", raw)
    second = RUNTIME._source_reference("prototype/b.json", raw)
    third = RUNTIME._source_reference(
        "prototype/a.json", b"{\"a\":1}")
    assert len({
        first["artifact_id"], second["artifact_id"],
        third["artifact_id"],
    }) == 3
    assert "prototype/a.json" not in CI.canonical_json(first)

    rejects(
        lambda: ADAPTER._root_assignments(object()),
        "caller-selected release roots")
    original_root_roles = RUNTIME.root_role_assignments

    def colliding_root_roles(_capability):
        raise CI.IdentityCollisionError(
            "adversarial runtime-root address collision")

    try:
        RUNTIME.root_role_assignments = colliding_root_roles
        raises_identity_collision(
            lambda: ADAPTER._root_assignments(runtime),
            "runtime root assignment")
    finally:
        RUNTIME.root_role_assignments = original_root_roles

    invalid = {
        "levels": ("F", "R"),
        "memberships": {},
        "released_authority": True,
    }
    rejects(
        lambda: ADAPTER.artifact_assignments(invalid),
        "released adapter output")
    rejects(
        lambda: ADAPTER.artifact_assignments({
            "levels": ("R",),
            "memberships": {},
            "released_authority": False,
        }),
        "R-only parentless output")

    print(
        "solver_verifier_category_v2_release_scalar_a1_adapter_test: "
        "repo-relative exact candidate roots, mutation-isolated snapshots, "
        "content-sensitive source references, and no release authority passed")


if __name__ == "__main__":
    main()
