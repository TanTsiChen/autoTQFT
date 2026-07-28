"""Closed-world and zero-omission tests for ADR 0023 migration."""

import copy
import hashlib
import json
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import canonical_identity_migration as M
import kb_identity_v2 as K2


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, CI.IdentityCollisionError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid identity migration accepted: " + label)


def _target_for(
        item, cache, spine_levels, event_contexts, controls):
    legacy = item["legacy_id"]
    if legacy not in cache:
        if legacy.startswith("SP-"):
            level = spine_levels[legacy]
            signature = CI.canonical_json(
                ["migration-control", legacy])
            kwargs = {}
            if level in ("F", "R"):
                kwargs["canonical_f_orbit_signature"] = signature
            if level == "R":
                kwargs["canonical_joint_fr_orbit_signature"] = (
                    CI.canonical_json(
                        ["migration-control", legacy, "joint"]))
            cache[legacy] = K2.mint_spine_identity(
                level,
                controls["labels"],
                controls["unit"],
                controls["N"],
                **kwargs)
        else:
            context = event_contexts[legacy]
            body = {
                "schema": K2.EVENT_V3_BODY_SCHEMA,
                "subject": K2.canonical_identity_reference(
                    CI.mint_identity(
                        "autotqft.migration-control-subject@v1",
                        "MS",
                        {
                            "schema":
                                "migration-control-subject@v1",
                            "subject_id": context["subject_id"],
                        })),
                "evidence_validity": "INVALIDATED",
                "reason_code": "migration-control",
                "evidence": [{
                    "path": "prototype/fixtures/"
                            "spine_identity_v2_controls.json",
                    "sha256": "1" * 64,
                    "profile": "migration-control@v1",
                    "outcome": "PROVED",
                }],
            }
            cache[legacy] = K2.mint_validity_event_v3(
                body, seq=context["seq"])["canonical_identity"]
    return cache[legacy]


def main():
    schema = json.load(open(os.path.join(
        HERE, "schemas", "canonical_identity_migration_v1.schema.json")))
    inventory = M.build_inventory(REPO)
    M.validate_inventory(inventory)
    jsonschema.validate(inventory, schema)
    payload = inventory["canonical_identity"]["payload"]
    assert payload["n_items"] == 1953, payload["counts"]
    assert payload["counts"] == {
        "campaign_event_reference": 6,
        "diagnostic_spine_reference": 5,
        "historical_ledger_mention": 3,
        "spine_membership": 1237,
        "spine_parent_reference": 199,
        "spine_record": 297,
        "spine_relation_reference": 194,
        "synthetic_test_identity": 6,
        "validity_event_record": 6,
    }

    # No caller-supplied disposition means explicit unresolved, never an
    # inferred migration.  Genesis rejects every such residual.
    draft = M.build_plan(inventory, {})
    M.validate_plan(draft, inventory)
    jsonschema.validate(draft, schema)
    rejects(
        lambda: M.validate_plan(
            draft, inventory, require_genesis_ready=True),
        "unresolved draft at genesis",
        "unresolved")

    evidence_path = "prototype/fixtures/spine_identity_v2_controls.json"
    evidence_sha = hashlib.sha256(open(
        os.path.join(REPO, evidence_path), "rb").read()).hexdigest()
    evidence = [{"path": evidence_path, "sha256": evidence_sha}]
    controls = json.load(open(os.path.join(REPO, evidence_path)))
    spine_levels = {
        item["legacy_id"]: item["context"]["level"]
        for item in payload["items"]
        if item["kind"] == "spine_record"
    }
    event_contexts = {
        item["legacy_id"]: item["context"]
        for item in payload["items"]
        if item["kind"] == "validity_event_record"
    }
    targets = {}
    dispositions = {}
    for item in payload["items"]:
        role = item["release_role"]
        if role == "historical_record":
            disposition = "retained_history_only"
            target = None
        elif role == "test_fixture":
            disposition = "retired_test_fixture"
            target = None
        elif role == "diagnostic_scientific_reference":
            disposition = "regenerated_reference"
            target = _target_for(
                item, targets, spine_levels, event_contexts, controls)
        elif item["legacy_id"].startswith("EV-"):
            disposition = "exactly_migrated_current"
            target = _target_for(
                item, targets, spine_levels, event_contexts, controls)
        else:
            disposition = "reminted_current"
            target = _target_for(
                item, targets, spine_levels, event_contexts, controls)
        dispositions[item["item_id"]] = {
            "disposition": disposition,
            "target_identity": target,
            "evidence": evidence,
        }
    structurally_ready = M.build_plan(inventory, dispositions)
    target_registry = {
        identity["id"]: identity
        for identity in targets.values()
    }
    rejects(
        lambda: M.validate_plan(
            structurally_ready,
            inventory,
            require_genesis_ready=True,
            repo=REPO),
        "genesis plan without closed target registry",
        "closed target-identity resolver")
    M.validate_plan(
        structurally_ready, inventory,
        require_genesis_ready=True,
        repo=REPO,
        target_resolver=target_registry)

    absent_target_registry = dict(target_registry)
    absent_target_registry.pop(next(iter(absent_target_registry)))
    rejects(
        lambda: M.validate_plan(
            structurally_ready,
            inventory,
            require_genesis_ready=True,
            repo=REPO,
            target_resolver=absent_target_registry),
        "migration target absent from closed target registry",
        "does not resolve")

    wrong_target_registry = dict(target_registry)
    target_ids = list(target_registry)
    wrong_target_registry[target_ids[0]] = target_registry[target_ids[1]]
    rejects(
        lambda: M.validate_plan(
            structurally_ready,
            inventory,
            require_genesis_ready=True,
            repo=REPO,
            target_resolver=wrong_target_registry),
        "migration target resolves to a different exact envelope",
        "differs from the expected envelope")

    event_legacy = next(
        item["legacy_id"]
        for item in payload["items"]
        if item["legacy_id"].startswith("EV-"))
    context = event_contexts[event_legacy]
    compatibility_body = {
        "schema": K2.EVENT_BODY_SCHEMA,
        "subject_id": context["subject_id"],
        "subject_payload_sha256": hashlib.sha256(
            event_legacy.encode()).hexdigest(),
        "evidence_validity": "INVALIDATED",
        "reason_code": "migration-control-compatibility-only",
        "evidence": [{
            "path": evidence_path,
            "sha256": evidence_sha,
            "profile": "migration-control@v1",
            "outcome": "PROVED",
        }],
    }
    compatibility_target = K2.mint_validity_event(
        compatibility_body,
        seq=context["seq"])["canonical_identity"]
    compatibility_dispositions = copy.deepcopy(dispositions)
    for item in payload["items"]:
        if item["legacy_id"] == event_legacy:
            compatibility_dispositions[item["item_id"]][
                "target_identity"] = compatibility_target
    compatibility_plan = M.build_plan(
        inventory, compatibility_dispositions)
    compatibility_registry = dict(target_registry)
    compatibility_registry[compatibility_target["id"]] = (
        compatibility_target)
    rejects(
        lambda: M.validate_plan(
            compatibility_plan,
            inventory,
            require_genesis_ready=True,
            repo=REPO,
            target_resolver=compatibility_registry),
        "genesis migration to compatibility-only event-v2",
        "compatibility-only event-v2")

    missing = copy.deepcopy(structurally_ready)
    missing["canonical_identity"]["payload"]["records"].pop()
    # Re-mint so the outer identity is valid; omission must still fail.
    missing_payload = missing["canonical_identity"]["payload"]
    missing_identity = CI.mint_identity(
        M.PLAN_DOMAIN, "MIGP", missing_payload)
    missing = {
        "schema": M.PLAN_SCHEMA,
        "plan_id": missing_identity["id"],
        "canonical_identity": missing_identity,
    }
    rejects(
        lambda: M.validate_plan(missing, inventory),
        "omitted inventory item",
        "omits")

    stale_evidence = copy.deepcopy(structurally_ready)
    records = stale_evidence["canonical_identity"]["payload"]["records"]
    records[0]["evidence"][0]["sha256"] = "0" * 64
    stale_identity = CI.mint_identity(
        M.PLAN_DOMAIN, "MIGP",
        stale_evidence["canonical_identity"]["payload"])
    stale_evidence = {
        "schema": M.PLAN_SCHEMA,
        "plan_id": stale_identity["id"],
        "canonical_identity": stale_identity,
    }
    rejects(
        lambda: M.validate_plan(
            stale_evidence, inventory, repo=REPO),
        "changed migration evidence",
        "missing or has changed")

    # A repository-wide old-ID scan is closed-world.  A newly introduced
    # surface cannot inherit a default classification.
    with tempfile.TemporaryDirectory() as root:
        subprocess.run(["git", "-C", root, "init", "-q"], check=True)
        with open(os.path.join(root, "unknown.json"), "w") as handle:
            json.dump({"spine": "SP-0123456789abcdef"}, handle)
        rejects(
            lambda: M.build_inventory(root),
            "unclassified old-identity surface",
            "unclassified")

    print(
        "canonical_identity_migration_test: 1953 current items, "
        "closed-world scan, typed target binding, exact target resolution, "
        "and structural genesis residual gate pass")


if __name__ == "__main__":
    main()
