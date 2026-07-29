"""Adversarial controls for the proposal-only successor identity authority."""

import copy
import json
import os
import tempfile

import jsonschema

import canonical_identity as CI
import identity_domain_registry as BASE
import identity_domain_registry_successor as SUCCESSOR


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid successor identity registry accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = SUCCESSOR.load_registry()
    digest = SUCCESSOR.registry_semantic_sha256()
    assert digest == SUCCESSOR.PROPOSAL_REGISTRY_SEMANTIC_SHA256
    assert len(digest) == 64
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["registry_version"] == (
        "autotqft-identity-domains@atlas-proposal-2")
    assert len(registry["additional_entries"]) == 17
    assert len(SUCCESSOR.effective_entries(registry)) == 36
    assert SUCCESSOR.base_registry_binding()["file_sha256"] == (
        SUCCESSOR.BASE_REGISTRY_SHA256)
    assert BASE.registry_sha256(BASE.load_registry(
        BASE.proposal_registry_path())) == SUCCESSOR.BASE_REGISTRY_SHA256
    rejects(
        lambda: SUCCESSOR.load_registry(require_released=True),
        "proposal registry acquired release authority")

    base_profile = {
        "object_kind": "based_ring",
        "identity_profile": "based-ring-canonical-key@v1",
        "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
    }
    assert SUCCESSOR.resolve_profile(
        registry, **base_profile)["domain"] == (
            "autotqft.based-ring@isomorphism-v1")
    claim_profile = {
        "object_kind": "scientific_claim_record",
        "identity_profile": "scientific-claim-record-body@v1",
        "equivalence_ruleset": "exact-claim-record-body-equality@v1",
    }
    claim_entry = SUCCESSOR.resolve_profile(registry, **claim_profile)
    assert (claim_entry["domain"], claim_entry["namespace"]) == (
        "autotqft.atlas.scientific-claim@v1", "CL")
    identity = SUCCESSOR.mint_registered_identity(
        registry, claim_profile,
        {"schema": "scientific-claim-record-body@v1", "control": "exact"},
        expected_registry_semantic_sha256=digest)
    assert SUCCESSOR.validate_registered_identity(
        registry, claim_profile, identity,
        expected_registry_semantic_sha256=digest) is identity

    ribbon_profile = {
        "object_kind": "ribbon_refinement_child",
        "identity_profile": "ribbon-refinement-child-key@v2",
        "equivalence_ruleset":
            "restricted-balanced-and-induced-spherical-child-equivalence@v2",
    }
    ribbon_entry = SUCCESSOR.resolve_profile(registry, **ribbon_profile)
    assert ribbon_entry["domain"] == (
        "autotqft.atlas.subject.ribbon-child@"
        "balanced-induced-spherical-equivalence-v2")
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            registry,
            object_kind="ribbon_refinement_child",
            identity_profile="ribbon-refinement-child-key@v1",
            equivalence_ruleset=
                "restricted-balanced-child-equivalence-with-lineage@v1"),
        "superseded unreleased ribbon v1 remained current")
    assert "ribbon_subject_identity_coordinate_decision" not in (
        registry["open_requirements"])

    with tempfile.TemporaryDirectory(
            prefix="autotqft-successor-identity-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        wrong_base = mutated(
            "wrong-base.json",
            lambda document: document["base_registry"].update(
                file_sha256="0" * 64))
        rejects(
            lambda: SUCCESSOR.load_registry(wrong_base),
            "successor detached from immutable base")

        duplicate_domain = mutated(
            "duplicate-domain.json",
            lambda document: document["additional_entries"][1].update(
                domain=document["additional_entries"][0]["domain"]))
        rejects(
            lambda: SUCCESSOR.load_registry(duplicate_domain),
            "one domain assigned to multiple profiles")

        reordered = mutated(
            "reordered.json",
            lambda document: document["additional_entries"].reverse())
        rejects(
            lambda: SUCCESSOR.load_registry(reordered),
            "noncanonical profile order")

        semantic_drift = mutated(
            "semantic-drift.json",
            lambda document: document["additional_entries"][0].update(
                domain=document["additional_entries"][0]["domain"] + "-drift"))
        # The proposal schema permits a future domain change, but a current
        # consumer must not silently reinterpret the same proposal version.
        SUCCESSOR.load_registry(semantic_drift)
        rejects(
            lambda: SUCCESSOR.load_registry(
                semantic_drift,
                expected_semantic_sha256=
                    SUCCESSOR.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
            "consumer accepted unpinned domain/ruleset semantics")

        missing_blocker = mutated(
            "missing-blocker.json",
            lambda document: document["open_requirements"].pop())
        rejects(
            lambda: SUCCESSOR.load_registry(missing_blocker),
            "proposal hid a release blocker")

    changed = copy.deepcopy(registry)
    changed["additional_entries"][0]["namespace"] = "ZZ"
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            changed, **claim_profile,
            expected_registry_semantic_sha256=digest),
        "post-load registry mutation")
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            registry,
            object_kind="scientific_claim_record",
            identity_profile="caller-selected-profile@v1",
            equivalence_ruleset="exact-claim-record-body-equality@v1"),
        "caller-selected identity profile")

    CI.canonical_bytes(registry)
    print(
        "identity_domain_registry_successor_test: immutable-base binding, "
        "effective-union uniqueness, registered minting, and proposal "
        "authority controls pass")


if __name__ == "__main__":
    main()
