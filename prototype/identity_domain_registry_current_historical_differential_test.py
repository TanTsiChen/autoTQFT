"""Explicit G4 differential from historical v19 to the flat current file."""

import canonical_identity as CI
import identity_domain_registry_current_candidate as CURRENT


def main():
    current = CURRENT.open_current_identity_registry()

    # This import is deliberately confined to the explicit historical
    # differential.  The current runtime module above never imports it.
    import identity_domain_registry_artifact_v19 as HISTORICAL

    historical, _raw = HISTORICAL.load_registry(
        expected_semantic_sha256=
            HISTORICAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    old_entries = HISTORICAL.effective_entries(historical)
    new_entries = current.document["entries"]
    assert len(old_entries) == len(new_entries) == CURRENT.ENTRY_COUNT
    assert old_entries == new_entries
    assert [CI.canonical_bytes(row) for row in old_entries] == [
        CI.canonical_bytes(row) for row in new_entries]

    selectors = [{
        "object_kind": row["object_kind"],
        "identity_profile": row["identity_profile"],
        "equivalence_ruleset": row["equivalence_ruleset"],
        "canonicalizer": row["canonicalizer"],
    } for row in old_entries]
    assert list(current.resolve_profiles(selectors)) == old_entries
    print(
        "identity_domain_registry_current_historical_differential_test: "
        "all 125 effective v19 entries and per-entry canonical bytes equal "
        "the self-contained current candidate; no release or compatibility "
        "authority granted")


if __name__ == "__main__":
    main()
