"""Exact semantic differential from frozen v1 Runtime to flat current."""

import hashlib
import os

import atlas_runtime_contract_current_candidate as CURRENT
import canonical_identity as CI


HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = os.path.join(HERE, "atlas_runtime_contract_v1_candidate.json")
FROZEN_RAW_SHA256 = (
    "7e011b5ea866572c7c75edea228727fe04a81c3f88265721a1178b27c768364c")
FROZEN_SEMANTIC_SHA256 = (
    "2eda5b1b7b70255751abc9634ce4f1cd89519311b6aecf7d91adc30a736aab97")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    with open(FROZEN, "rb") as handle:
        frozen_raw = handle.read()
    frozen = CI.loads_exact_json(frozen_raw.decode("utf-8"))
    assert _sha256(frozen_raw) == FROZEN_RAW_SHA256
    assert _sha256(CI.canonical_bytes(frozen)) == FROZEN_SEMANTIC_SHA256

    current = CURRENT.open_default_current_runtime_contract().document
    assert current["supported_record_families"] == frozen[
        "supported_record_families"]
    assert current["engine_policy"] == frozen["engine_policy"]
    assert current["adapter_policy"] == frozen["adapter_policy"]
    assert current["release_blockers"] == frozen["release_blockers"]
    for field in CURRENT._BLOB_FIELDS:
        assert current[field]["path"] == frozen[field]["path"]
    assert [
        (row["role"], row["scope"])
        for row in current["required_component_scopes"]
    ] == [
        (row["role"], row["scope"])
        for row in frozen["required_component_scopes"]
    ]
    assert current["legacy_claim_contract"]["semantic_binding"] == frozen[
        "legacy_claim_contract"]["binding"]
    assert current["legacy_claim_contract"]["role"] == frozen[
        "legacy_claim_contract"]["role"]
    assert current["legacy_claim_contract"]["accepted_by_successor"] == frozen[
        "legacy_claim_contract"]["accepted_by_successor"]
    assert current["legacy_claim_contract"]["automatic_upgrade"] == frozen[
        "legacy_claim_contract"]["automatic_upgrade"]

    assert frozen["product_authority"] is False
    assert all(current[field] is False for field in CURRENT._FALSE_AUTHORITY_FIELDS)
    assert current["historical_source_chain_required_at_runtime"] is False
    assert current["callbacks_activated"] is True
    assert all(
        row["component"]["payload"]["callbacks_activated"] is True
        for row in current["required_component_scopes"])
    assert all(
        row["component"]["payload"]["released_authority"] is False and
        row["component"]["payload"]["product_authority"] is False
        for row in current["required_component_scopes"])

    print(
        "atlas_runtime_contract_current_historical_differential_test: "
        "record families, engine and adapter policy, source paths, nine "
        "component scopes, release blockers, legacy disposition, and "
        "authority ceiling are preserved; current provenance is reminted")


if __name__ == "__main__":
    main()
