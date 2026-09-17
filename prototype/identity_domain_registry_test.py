"""Mechanical controls for the proposal-only ADR 0023 domain registry."""

import copy
import hashlib
import json
import os
import sys
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import identity_domain_registry as R
import solver_verifier_contract as CONTRACT


HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")

EXPECTED = {
    (
        "based_ring",
        "based-ring-canonical-key@v1",
        "unit-duality-layout-lexmin@v1",
    ): (
        "autotqft.based-ring@isomorphism-v1",
        "BR",
    ),
    (
        "categorical_refinement_child",
        "balanced-refinement-child-key@v1",
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
    ): (
        "autotqft.refinement.child.balanced@equivalence-v1-joint-fr-parent-stabilizer",
        "CH",
    ),
    (
        "categorical_refinement_child",
        "pivotal-refinement-child-key@v1",
        "equivalence@v1-parent-stabilizer@v1",
    ): (
        "autotqft.refinement.child.pivotal@equivalence-v1-parent-stabilizer",
        "CH",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "autotqft-rules@0.2",
    ): (
        "autotqft.spine.nocat@autotqft-rules-0.2",
        "SP",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "equivalence@v1",
    ): (
        "autotqft.spine.f@equivalence-v1",
        "SP",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "equivalence@v1-joint-fr-gauge@2",
    ): (
        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
        "SP",
    ),
    (
        "evidence_validity_event",
        "kb-evidence-validity-event-body@v3",
        "exact-event-body-equality@v3",
    ): (
        "autotqft.kb.evidence-validity-event@v3-exact-subject-envelope",
        "EV",
    ),
    (
        "migration_root_scan",
        "migration-root-scan-body@v1",
        "complete-file-classification-and-exact-item-scan@v1",
    ): (
        "autotqft.migration.root-scan@v1",
        "MRS",
    ),
    (
        "migration_surface_registry",
        "migration-surface-registry-body@v1",
        "exact-surface-and-scanner-registry@v1",
    ): (
        "autotqft.migration.surface-registry@v1",
        "MSR",
    ),
    (
        "migration_universe_item",
        "migration-universe-item-body@v1",
        "exact-scanner-item-content@v1",
    ): (
        "autotqft.migration.universe-item@v1",
        "MUI",
    ),
    (
        "migration_universe_manifest",
        "migration-universe-manifest-body@v1",
        "all-root-exact-snapshot-and-scan@v1",
    ): (
        "autotqft.migration.universe-manifest@v1",
        "MUM",
    ),
    (
        "realization_correspondence_edge",
        "realization-correspondence-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ): (
        "autotqft.edge.realization-correspondence@v1",
        "RC",
    ),
    (
        "refinement_completeness_artifact",
        "scalar-refinement-completeness-body@v1",
        "exact-refinement-completeness-body@v1",
    ): (
        "autotqft.refinement.completeness.scalar@v1",
        "RF",
    ),
    (
        "refinement_lineage_edge",
        "balanced-induced-pivotal-lineage-edge-body@v1",
        "exact-parent-child-bound-lineage@v1",
    ): (
        "autotqft.refinement.lineage.balanced-to-pivotal@v1",
        "LI",
    ),
    (
        "spine_membership_edge",
        "spine-membership-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ): (
        "autotqft.edge.spine-membership@v1",
        "MB",
    ),
    (
        "spine_origin_edge",
        "spine-origin-edge-body@v1",
        "validated-origin-edge@v1",
    ): (
        "autotqft.edge.spine-origin@v1",
        "OR",
    ),
    (
        "spine_provenance_edge",
        "spine-provenance-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ): (
        "autotqft.edge.spine-provenance@v1",
        "PV",
    ),
    (
        "spine_record_revision",
        "spine-record-body@v1",
        "normalized-immutable-edge-assembly@v1",
    ): (
        "autotqft.record.spine@normalized-edges-v1",
        "SR",
    ),
    (
        "spine_relation_edge",
        "spine-relation-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ): (
        "autotqft.edge.spine-relation@v1",
        "RL",
    ),
}


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid identity-domain registry accepted: " + label)


def _load_raw(raw, *, expected_sha256=None, require_released=False):
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "registry.json")
        with open(path, "wb") as handle:
            handle.write(raw)
        return R.load_registry(
            path,
            expected_sha256=expected_sha256,
            require_released=require_released)


def main():
    path = R.proposal_registry_path()
    raw = open(path, "rb").read()
    registry = R.load_registry(
        path, expected_sha256=EXPECTED_SHA256)
    assert R.registry_sha256(registry) == EXPECTED_SHA256
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA256
    assert raw == R.registry_file_bytes(registry)

    schema = json.load(open(os.path.join(
        HERE,
        "schemas",
        "identity_domain_registry_v1_proposal.schema.json")))
    jsonschema.validate(registry, schema)

    for profile, expected in EXPECTED.items():
        entry = R.resolve_profile(
            registry,
            object_kind=profile[0],
            identity_profile=profile[1],
            equivalence_ruleset=profile[2])
        assert (entry["domain"], entry["namespace"]) == expected

    based_ring_profile = {
        "object_kind": "based_ring",
        "identity_profile": "based-ring-canonical-key@v1",
        "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
    }
    payload = {
        "schema": "based-ring-canonical-key@v1",
        "control": [1, "exact"],
    }
    identity = R.mint_registered_identity(
        registry,
        based_ring_profile,
        payload,
        expected_registry_sha256=EXPECTED_SHA256)
    assert identity["domain"] == EXPECTED[
        (
            "based_ring",
            "based-ring-canonical-key@v1",
            "unit-duality-layout-lexmin@v1",
        )][0]
    assert identity["namespace"] == "BR"
    assert R.validate_registered_identity(
        registry,
        based_ring_profile,
        identity,
        expected_registry_sha256=EXPECTED_SHA256) is identity

    rejects(
        lambda: R.resolve_profile(
            registry,
            object_kind="based_ring",
            identity_profile="caller-selected-profile",
            equivalence_ruleset="unit-duality-layout-lexmin@v1"),
        "unregistered caller-selected profile",
        "does not resolve exactly once")
    arbitrary = CI.mint_identity(
        "autotqft.caller-selected-domain@v1",
        "BR",
        payload)
    rejects(
        lambda: R.validate_registered_identity(
            registry, based_ring_profile, arbitrary),
        "caller-selected domain",
        "domain mismatch")
    changed_in_memory = copy.deepcopy(registry)
    changed_in_memory["entries"][0]["namespace"] = "ZZ"
    rejects(
        lambda: R.mint_registered_identity(
            changed_in_memory,
            based_ring_profile,
            payload,
            expected_registry_sha256=EXPECTED_SHA256),
        "post-load in-memory registry mutation",
        "in-memory identity-domain registry differs")
    rejects(
        lambda: R.load_registry(
            path,
            expected_sha256=EXPECTED_SHA256,
            require_released=True),
        "proposal used as released",
        "no product authority")
    rejects(
        lambda: R.load_registry(path, expected_sha256="0" * 64),
        "wrong content binding",
        "bound digest")

    rejects(
        lambda: _load_raw(b" " + raw),
        "noncanonical leading whitespace",
        "not canonical exact JSON line")
    rejects(
        lambda: _load_raw(raw[:-1]),
        "missing canonical line terminator",
        "not canonical exact JSON line")
    rejects(
        lambda: _load_raw(
            b'{"activation":"proposal-only",'
            b'"activation":"released"}\n'),
        "duplicate JSON key",
        "duplicate JSON key")

    unordered = copy.deepcopy(registry)
    unordered["entries"][0], unordered["entries"][1] = (
        unordered["entries"][1], unordered["entries"][0])
    rejects(
        lambda: _load_raw(CI.canonical_bytes(unordered) + b"\n"),
        "unordered profile keys",
        "duplicated or unordered")

    duplicate_domain = copy.deepcopy(registry)
    duplicate_domain["entries"][-1]["domain"] = (
        duplicate_domain["entries"][0]["domain"])
    rejects(
        lambda: _load_raw(
            CI.canonical_bytes(duplicate_domain) + b"\n"),
        "one domain assigned twice",
        "multiple scientific profiles")

    duplicate_profile = copy.deepcopy(registry)
    duplicate = copy.deepcopy(duplicate_profile["entries"][0])
    duplicate["domain"] = "autotqft.duplicate-profile-control@v1"
    duplicate_profile["entries"].insert(1, duplicate)
    rejects(
        lambda: _load_raw(
            CI.canonical_bytes(duplicate_profile) + b"\n"),
        "one profile assigned twice",
        "duplicated or unordered")

    print(
        "IDENTITY DOMAIN REGISTRY TEST PASS:",
        len(EXPECTED),
        "content-bound proposal profiles")


BASE_PROFILE = {
    "object_kind": "based_ring",
    "identity_profile": "based-ring-canonical-key@v1",
    "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
}
LATEST_PROFILE = {
    "object_kind": (
        "scientific_category_release_membership_proposal_origin_support"),
    "identity_profile": (
        "scientific-category-release-membership-proposal-origin-support-"
        "body@v1"),
    "equivalence_ruleset": (
        "exact-route-selected-proposal-origin-set-body-equality@v1"),
}


def reject(action, label, expected=(TypeError, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("current identity registry accepted " + label)


def current_controls():
    assert not any(
        name.startswith("identity_domain_registry_artifact_v")
        for name in sys.modules)
    capability = R.open_default_current_identity_registry()
    assert R.open_default_current_identity_registry() is capability
    assert capability.entry_count == R.ENTRY_COUNT == 125
    assert capability.registry_sha256 == R.REGISTRY_SHA256
    assert hashlib.sha256(capability.raw).hexdigest() == R.REGISTRY_SHA256
    assert R.loads_current_identity_registry(
        capability.raw) == capability.document
    assert R.registry_file_bytes(capability.document) == capability.raw
    assert capability.artifact_reference == CONTRACT.artifact_reference(
        R.ARTIFACT_ID_PREFIX + R.REGISTRY_SHA256,
        R.SCHEMA, capability.raw, media_type="application/json")
    assert capability.document["registry_version"] == R.REGISTRY_VERSION
    assert capability.document["activation"] == "proposal-only"
    assert capability.scientific_authority is False
    assert capability.release_authority is False
    assert capability.writer_authority is False
    assert capability.product_authority is False

    # The flat resolver also owns every profile from the original Atlas overlay.
    # Check complete entries and actual identity bytes, not just profile names.
    original_base = R.load_registry(R.proposal_registry_path())
    with open(os.path.join(os.path.dirname(__file__),
            "identity_domain_registry_successor_proposal.json"), "rb") as handle:
        original_overlay = CI.loads_exact_json(handle.read().decode("utf-8"))
    for entry in original_base["entries"] + original_overlay["additional_entries"]:
        selector = {key: entry[key] for key in (
            "object_kind", "identity_profile", "equivalence_ruleset", "canonicalizer")}
        assert capability.resolve_profile(selector) == entry
        payload = {"schema": entry["identity_profile"], "control": "profile-replay"}
        expected = CI.mint_identity(entry["domain"], entry["namespace"], payload)
        actual = capability.mint_identity(selector, payload)
        assert CI.canonical_bytes(actual) == CI.canonical_bytes(expected)
        assert capability.validate_identity(selector, actual) is actual

    base, latest = capability.resolve_profiles([BASE_PROFILE, LATEST_PROFILE])
    profile_map = capability.resolve_profile_map(
        [BASE_PROFILE, LATEST_PROFILE])
    assert set(profile_map) == {
        R.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"], CI.CANONICALIZER)
        for profile in (BASE_PROFILE, LATEST_PROFILE)}
    assert tuple(
        entry["object_kind"] for entry in capability.effective_entries) == (
            tuple(entry["object_kind"] for entry in capability.document[
                "entries"]))
    assert (base["namespace"], base["domain"]) == (
        "BR", "autotqft.based-ring@isomorphism-v1")
    assert (latest["namespace"], latest["domain"]) == (
        "ROS",
        "autotqft.category.release-membership-proposal-origin-support@"
        "candidate-v1")
    latest["namespace"] = "ZZ"
    profile_map[next(iter(profile_map))]["namespace"] = "ZZ"
    detached_entries = list(capability.effective_entries)
    detached_entries[0]["namespace"] = "ZZ"
    assert capability.resolve_profile(LATEST_PROFILE)["namespace"] == "ROS"
    assert all(
        entry["namespace"] != "ZZ"
        for entry in capability.effective_entries)
    document_copy = capability.document
    document_copy["entries"].pop()
    assert capability.entry_count == 125

    payload = {"schema": "current-registry-focused-payload@v1", "value": 1}
    identity = capability.mint_identity(BASE_PROFILE, payload)
    assert capability.validate_identity(BASE_PROFILE, identity) is identity
    changed = copy.deepcopy(identity)
    changed["namespace"] = "ZZ"
    reject(
        lambda: capability.validate_identity(BASE_PROFILE, changed),
        "a changed identity namespace")
    reject(
        lambda: capability.resolve_profiles(iter([BASE_PROFILE])),
        "a caller-controlled selector iterator")
    reject(
        lambda: capability.resolve_profiles([BASE_PROFILE, BASE_PROFILE]),
        "a repeated selector")
    missing_field = dict(BASE_PROFILE)
    missing_field.pop("equivalence_ruleset")
    reject(
        lambda: capability.resolve_profile(missing_field),
        "a selector missing one identity-key field")
    extra_field = dict(BASE_PROFILE)
    extra_field["body_schema"] = "caller-local-metadata@v1"
    reject(
        lambda: capability.resolve_profile(extra_field),
        "caller-local metadata mixed into an identity selector")
    unknown = dict(BASE_PROFILE)
    unknown["identity_profile"] = "unknown-profile"
    reject(lambda: capability.resolve_profile(unknown), "an unknown profile")
    assert copy.copy(capability).effective_entries == capability.effective_entries
    assert R.ValidatedCurrentIdentityRegistry(capability.raw).document == capability.document
    reject(lambda: R.ValidatedCurrentIdentityRegistry(capability.raw + b"\n"),
           "unchecked registry construction")
    reject(
        lambda: R.loads_current_identity_registry("not-bytes"),
        "a non-byte direct artifact")
    reject(
        lambda: R.loads_current_identity_registry(
            capability.raw + b"\n"),
        "mutated direct artifact bytes")

    with tempfile.TemporaryDirectory() as directory:
        def write(name, raw):
            path = os.path.join(directory, name)
            with open(path, "xb") as handle:
                handle.write(raw)
            return path

        reject(
            lambda: R.open_current_identity_registry(
                write("noncanonical.json", capability.raw + b"\n")),
            "noncanonical trailing bytes")
        missing = capability.document
        missing["entries"].pop()
        reject(
            lambda: R.open_current_identity_registry(
                write("missing.json", R.registry_file_bytes(missing))),
            "one missing effective entry")
        duplicate = capability.document
        duplicate["entries"].append(copy.deepcopy(duplicate["entries"][-1]))
        reject(
            lambda: R.open_current_identity_registry(
                write("duplicate.json", CI.canonical_bytes(duplicate) + b"\n")),
            "one duplicate profile key")
        linked = os.path.join(directory, "linked.json")
        os.symlink(R.DEFAULT_REGISTRY, linked)
        reject(
            lambda: R.open_current_identity_registry(linked),
            "a symbolic-link registry")
        assert R.open_default_current_identity_registry() is capability

    print(
        "identity_domain_registry current-view controls: one exact 125-entry "
        "flat artifact opens without numbered predecessors, resolves base and "
        "latest profiles and a typed artifact binding from immutable bytes, "
        "rejects mutation/omission/"
        "duplicate/noncanonical/symlink inputs, and grants no downstream "
        "authority")


if __name__ == "__main__":
    main()
    current_controls()
