"""Complete current/legacy profile parity and actual identity-boundary controls."""

import copy
import hashlib
import json
from pathlib import Path
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.identity import domains as R


HERE = Path(__file__).resolve().parent
BASE_PROFILE = {
    "object_kind": "based_ring",
    "identity_profile": "based-ring-canonical-key@v1",
    "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
}


def reject(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("identity registry accepted " + label)


def main():
    raw = Path(R.DEFAULT_REGISTRY).read_bytes()
    document = R.loads_current_identity_registry(raw)
    registry = R.open_default_current_identity_registry()
    assert R.open_default_current_identity_registry() is registry
    assert len(document["entries"]) == R.ENTRY_COUNT == 125
    assert document["activation"] == "proposal-only"
    assert hashlib.sha256(raw).hexdigest() == R.REGISTRY_SHA256
    schema = json.loads((HERE / "schemas/identity_domain_registry_v1_proposal.schema.json").read_text())
    jsonschema.validate(document, schema)

    # Old files remain the byte-for-byte reference, not executable predecessor
    # APIs. Compare every original entry, not selected names or only a digest.
    legacy_raw = (HERE / "identity_domain_registry_proposal.json").read_bytes()
    assert hashlib.sha256(legacy_raw).hexdigest() == (
        "59630fd7729056299c6cf48e0031178b5c5a1212344720b841e708db63d67439")
    legacy = CI.loads_exact_json(legacy_raw.decode())
    jsonschema.validate(legacy, schema)
    overlay = CI.loads_exact_json(
        (HERE / "identity_domain_registry_successor_proposal.json").read_text())
    for entry in legacy["entries"] + overlay["additional_entries"]:
        selector = {key: entry[key] for key in (
            "object_kind", "identity_profile", "equivalence_ruleset", "canonicalizer")}
        assert registry.resolve_profile(selector) == entry

    # Exercise mint and complete-envelope validation for all 125 domains.
    selectors = []
    for entry in document["entries"]:
        selector = {key: entry[key] for key in (
            "object_kind", "identity_profile", "equivalence_ruleset", "canonicalizer")}
        selectors.append(selector)
        payload = {"schema": entry["identity_profile"], "control": [2**99, "é𝔸", None]}
        expected = CI.mint_identity(entry["domain"], entry["namespace"], payload)
        identity = registry.mint_identity(selector, payload)
        assert CI.canonical_bytes(identity) == CI.canonical_bytes(expected)
        assert registry.validate_identity(selector, identity) is identity
    assert registry.resolve_profiles(selectors) == tuple(document["entries"])
    base = registry.resolve_profile(BASE_PROFILE)
    assert (base["namespace"], base["domain"]) == (
        "BR", "autotqft.based-ring@isomorphism-v1")
    base["namespace"] = "ZZ"
    assert registry.resolve_profile(BASE_PROFILE)["namespace"] == "BR"
    assert copy.copy(registry).resolve_profiles(selectors) == tuple(document["entries"])
    assert R.ValidatedCurrentIdentityRegistry(raw).resolve_profiles(selectors) == tuple(document["entries"])

    identity = registry.mint_identity(BASE_PROFILE, {"control": 1})
    for field, value in (
            ("schema", "unknown"), ("canonicalizer", "unknown"),
            ("digest_algorithm", "unknown"), ("namespace", "ZZ"),
            ("domain", "autotqft.wrong@v1"), ("digest", "0" * 64),
            ("id", "BR2-sha256-" + "0" * 64), ("payload", {"control": 2})):
        changed = dict(identity, **{field: value})
        reject(lambda: registry.validate_identity(BASE_PROFILE, changed), field)
    for wrong in (
            CI.mint_identity("autotqft.caller-selected@v1", "BR", {"control": 1}),
            CI.mint_identity(identity["domain"], "ZZ", {"control": 1}),
            dict(identity, extra=True), {key: value for key, value in identity.items() if key != "payload"}):
        reject(lambda: registry.validate_identity(BASE_PROFILE, wrong), "wrong envelope")
    for selector in (
            {**BASE_PROFILE, "identity_profile": "unknown"},
            {**BASE_PROFILE, "body_schema": "caller-local"},
            {**BASE_PROFILE, "canonicalizer": "unknown"},
            {**BASE_PROFILE, "object_kind": 1},
            {key: value for key, value in BASE_PROFILE.items() if key != "equivalence_ruleset"}):
        reject(lambda: registry.resolve_profile(selector), "invalid selector")
    reject(lambda: registry.resolve_profiles(iter([BASE_PROFILE])), "selector iterator")
    reject(lambda: registry.resolve_profiles([BASE_PROFILE, BASE_PROFILE]), "duplicate selector")

    for invalid in (
            "not-bytes", b"\xff", b" " + raw, raw[:-1], raw + b"\n",
            b'{"activation":"proposal-only","activation":"released"}\n'):
        reject(lambda: R.ValidatedCurrentIdentityRegistry(invalid), "invalid exact bytes")
    for field, value in (
            ("activation", "released"), ("registry_version", "autotqft-identity-domains@other"),
            ("schema", "other"), ("file_encoding", "other"), ("profile_set", "other")):
        changed = copy.deepcopy(document)
        changed[field] = value
        reject(lambda: R.loads_current_identity_registry(CI.canonical_bytes(changed) + b"\n"), field)
    for field, value in (
            ("namespace", "ZZ"), ("domain", "BAD"), ("object_kind", 1),
            ("identity_profile", ""), ("equivalence_ruleset", None),
            ("canonicalizer", "other"), ("digest_algorithm", "other"),
            ("value_language", "other")):
        changed = copy.deepcopy(document)
        changed["entries"][0][field] = value
        reject(lambda: R.loads_current_identity_registry(CI.canonical_bytes(changed) + b"\n"), field)
    mutations = [copy.deepcopy(document) for _ in range(4)]
    mutations[0]["entries"].pop()
    mutations[1]["entries"][1] = mutations[1]["entries"][0]
    mutations[2]["entries"][0], mutations[2]["entries"][1] = (
        mutations[2]["entries"][1], mutations[2]["entries"][0])
    mutations[3]["entries"][1]["domain"] = mutations[3]["entries"][0]["domain"]
    for changed in mutations:
        reject(lambda: R.loads_current_identity_registry(CI.canonical_bytes(changed) + b"\n"),
               "missing, duplicate, reordered profile or reused domain")
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "registry.json"
        path.write_bytes(raw)
        assert R.open_current_identity_registry(str(path)).resolve_profiles(selectors) == tuple(document["entries"])
        path.write_bytes(raw + b"\n")
        reject(lambda: R.open_current_identity_registry(str(path)), "changed file")
        link = Path(directory) / "linked.json"
        link.symlink_to(R.DEFAULT_REGISTRY)
        reject(lambda: R.open_current_identity_registry(str(link)), "linked registry")
        reject(lambda: R.open_current_identity_registry(str(path.parent / "absent")), "absent registry")
    assert registry.resolve_profiles(selectors) == tuple(document["entries"])
    assert Path(R.DEFAULT_REGISTRY).read_bytes() == raw
    assert (HERE / "identity_domain_registry_proposal.json").read_bytes() == legacy_raw
    print("IDENTITY DOMAIN REGISTRY PASS: all 125 complete identities, original "
          "base/overlay entry parity, immutable resolution and adverse identity/data controls")


if __name__ == "__main__":
    main()
