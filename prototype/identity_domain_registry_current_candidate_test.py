"""Focused controls for the self-contained current identity registry."""

import copy
import hashlib
import os
import sys
import tempfile

from autotqft.evidence import exact_json as CI
import identity_domain_registry as ROOT
import identity_domain_registry_current_candidate as CURRENT
import solver_verifier_contract as CONTRACT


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


def main():
    assert not any(
        name.startswith("identity_domain_registry_artifact_v")
        for name in sys.modules)
    capability = CURRENT.open_default_current_identity_registry()
    assert CURRENT.open_default_current_identity_registry() is capability
    assert capability.entry_count == CURRENT.ENTRY_COUNT == 125
    assert capability.registry_sha256 == CURRENT.REGISTRY_SHA256
    assert hashlib.sha256(capability.raw).hexdigest() == CURRENT.REGISTRY_SHA256
    assert CURRENT.loads_current_identity_registry(
        capability.raw) == capability.document
    assert ROOT.registry_file_bytes(capability.document) == capability.raw
    assert capability.artifact_reference == CONTRACT.artifact_reference(
        CURRENT.ARTIFACT_ID_PREFIX + CURRENT.REGISTRY_SHA256,
        ROOT.SCHEMA, capability.raw, media_type="application/json")
    assert capability.document["registry_version"] == CURRENT.REGISTRY_VERSION
    assert capability.document["activation"] == "proposal-only"
    assert capability.scientific_authority is False
    assert capability.release_authority is False
    assert capability.writer_authority is False
    assert capability.product_authority is False

    # The flat resolver also owns every profile from the original Atlas overlay.
    # Check complete entries and actual identity bytes, not just profile names.
    original_base = ROOT.load_registry(ROOT.proposal_registry_path())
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
        ROOT.profile_key(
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
    assert CURRENT.ValidatedCurrentIdentityRegistry(capability.raw).document == capability.document
    reject(lambda: CURRENT.ValidatedCurrentIdentityRegistry(capability.raw + b"\n"),
           "unchecked registry construction")
    reject(
        lambda: CURRENT.loads_current_identity_registry("not-bytes"),
        "a non-byte direct artifact")
    reject(
        lambda: CURRENT.loads_current_identity_registry(
            capability.raw + b"\n"),
        "mutated direct artifact bytes")

    with tempfile.TemporaryDirectory() as directory:
        def write(name, raw):
            path = os.path.join(directory, name)
            with open(path, "xb") as handle:
                handle.write(raw)
            return path

        reject(
            lambda: CURRENT.open_current_identity_registry(
                write("noncanonical.json", capability.raw + b"\n")),
            "noncanonical trailing bytes")
        missing = capability.document
        missing["entries"].pop()
        reject(
            lambda: CURRENT.open_current_identity_registry(
                write("missing.json", ROOT.registry_file_bytes(missing))),
            "one missing effective entry")
        duplicate = capability.document
        duplicate["entries"].append(copy.deepcopy(duplicate["entries"][-1]))
        reject(
            lambda: CURRENT.open_current_identity_registry(
                write("duplicate.json", CI.canonical_bytes(duplicate) + b"\n")),
            "one duplicate profile key")
        linked = os.path.join(directory, "linked.json")
        os.symlink(CURRENT.DEFAULT_REGISTRY, linked)
        reject(
            lambda: CURRENT.open_current_identity_registry(linked),
            "a symbolic-link registry")
        assert CURRENT.open_default_current_identity_registry() is capability

    print(
        "identity_domain_registry_current_candidate_test: one exact 125-entry "
        "flat artifact opens without numbered predecessors, resolves base and "
        "latest profiles and a typed artifact binding from immutable bytes, "
        "rejects mutation/omission/"
        "duplicate/noncanonical/symlink inputs, and grants no downstream "
        "authority")


if __name__ == "__main__":
    main()
