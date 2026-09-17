"""Focused adversarial tests for the three-source record-union selector."""

import copy
import os
import tempfile

from autotqft.evidence import exact_json as CI
import external_record_union_selector as SELECTOR
import source_universe as SOURCE


def _expect_rejected(callable_, text):
    try:
        callable_()
    except SELECTOR.ExternalRecordUnionRejected as exc:
        assert text in str(exc), (text, str(exc))
    else:
        raise AssertionError("record-union selector failed open: " + text)


def _registry_without_replays():
    return {
        "schema": "sources-manifest@v3",
        "source_roles": {
            "external_database_membership_sources": [
                "anyonwiki", "gannon_hoehn", "kac"],
        },
        "sources": {
            "anyonwiki": {
                "public_membership_snapshot": {
                    "identity": "synthetic-anyonwiki-membership@v1",
                    "sha256": "a" * 64,
                },
            },
            "gannon_hoehn": {
                "tree_root_contract": {
                    "id": "synthetic-ghy-legacy-capture-root@v1",
                },
                "tree_sha256": "b" * 64,
            },
            "kac": {
                "source_capture_snapshot": {
                    "schema": "SyntheticKacSourceCapture@v1",
                    "sha256": "c" * 64,
                },
            },
        },
    }


def _universe(source_id, definition, count, artifact_root, registry):
    source_items = []
    records = []
    for index in range(count):
        record_id = "%s:synthetic-record:%03d" % (source_id, index)
        item_id = "%s:synthetic-item:%03d" % (source_id, index)
        source_items.append({
            "item_id": item_id,
            "relative_path": "records/%03d.raw" % index,
            "byte_length": 1,
            "sha256": "%064x" % (index + 1),
            "classification": "record_payload",
            "record_ids": [record_id],
        })
        records.append({
            "record_id": record_id,
            "record_kind": "source_metadata_record",
            "source_locator": "synthetic/%03d" % index,
            "raw_item_ids": [item_id],
            "source_identity_assertions": [],
            "source_diagnostics": [],
            "parent_record_ids": [],
            "parse_state": "SOURCE_PRESENT_PARSED",
            "comparison_mappings": [{
                "mapping_id": "%s:synthetic-mapping:%03d" % (
                    source_id, index),
                "mapping_kind": "exact_presentation",
                "state": "UNAVAILABLE",
                "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
            }],
        })
    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": source_id,
        "universe_role": "external_source",
        "snapshot": SOURCE.source_snapshot_from_registry(source_id, registry),
        "universe_definition_id": definition,
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(source_items),
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": source_items,
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _fixture(root):
    registry = _registry_without_replays()
    roots = {
        source_id: os.path.join(root, source_id)
        for source_id in SELECTOR.MEMBERSHIP_SOURCES
    }
    for path in roots.values():
        os.makedirs(path)
    counts = {"anyonwiki": 2, "gannon_hoehn": 3, "kac": 2}
    definitions = {
        "anyonwiki": "synthetic-anyonwiki-universe-v1",
        "gannon_hoehn": "synthetic-ghy-legacy-universe-v1",
        "kac": "synthetic-kac-query-universe-v1",
    }
    universes = []
    for source_id in SELECTOR.MEMBERSHIP_SOURCES:
        universe = _universe(
            source_id, definitions[source_id],
            counts[source_id], roots[source_id], registry)
        universes.append(universe)
        enumeration = universe["body"]["enumeration"]
        registry["sources"][source_id]["source_universe_replay"] = {
            "schema": universe["schema"],
            "universe_id": universe["universe_id"],
            "universe_definition_id": universe["body"][
                "universe_definition_id"],
            "source_item_count": enumeration["source_item_count"],
            "source_record_count": enumeration["source_record_count"],
            "universe_enumeration_complete": True,
            "independent_replay_complete": True,
        }
    return registry, roots, universes, counts


def main():
    with tempfile.TemporaryDirectory() as root:
        registry, roots, universes, counts = _fixture(root)
        selection = SELECTOR.select_external_record_union(
            universes, source_registry=registry, artifact_roots=roots)
        assert SELECTOR.validate_selection_envelope(selection) == selection
        assert SELECTOR.replay_selection(
            selection, universes, source_registry=registry,
            artifact_roots=roots) == selection
        core = selection["body"]["selection_core"]
        assert core["enumeration"] == {
            "source_count": 3,
            "source_record_counts": counts,
            "total_record_count": 7,
            "deduplicated_before_accounting": False,
            "every_selected_record_identity_accounted_exactly_once": True,
        }
        identities = core["record_identities"]
        assert len({(
            row["source_id"], row["membership_projection_id"],
            row["record_id"])
            for row in identities}) == 7
        assert not any(selection["body"]["claim_boundaries"].values())

        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            universes[:2], source_registry=registry, artifact_roots=roots),
            "exactly three")
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[1], universes[1], universes[2]],
            source_registry=registry, artifact_roots=roots), "repeats")

        changed = copy.deepcopy(universes[1])
        changed["body"]["records"].pop()
        changed["body"]["source_items"].pop()
        changed["body"]["enumeration"]["source_record_count"] -= 1
        changed["body"]["enumeration"]["source_item_count"] -= 1
        changed = SOURCE.seal_source_universe(
            changed["body"], artifact_root=roots["gannon_hoehn"],
            source_registry=registry)
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[0], changed, universes[2]],
            source_registry=registry, artifact_roots=roots),
            "pinned registry binding")

        duplicate = copy.deepcopy(universes[1])
        duplicate["body"]["records"].append(copy.deepcopy(
            duplicate["body"]["records"][0]))
        duplicate["body"]["enumeration"]["source_record_count"] += 1
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[0], duplicate, universes[2]],
            source_registry=registry, artifact_roots=roots),
            "failed exact validation")

        # A replacement universe is rejected while the pinned registry still
        # selects the predecessor.
        replacement = copy.deepcopy(universes[1])
        replacement["body"]["universe_definition_id"] = "synthetic-ghy-v2"
        replacement = SOURCE.seal_source_universe(
            replacement["body"], artifact_root=roots["gannon_hoehn"],
            source_registry=registry)
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[0], replacement, universes[2]],
            source_registry=registry, artifact_roots=roots),
            "pinned registry binding")

        # Once a new membership replay is intentionally pinned, the selector
        # accepts its new definition without a code change.  A finite source
        # count is a selected-snapshot fact, never an algorithmic cap.
        successor_registry = copy.deepcopy(registry)
        successor_registry["sources"]["gannon_hoehn"][
            "source_universe_replay"].update({
                "universe_id": replacement["universe_id"],
                "universe_definition_id": replacement["body"][
                    "universe_definition_id"],
            })
        successor = SELECTOR.select_external_record_union(
            [universes[0], replacement, universes[2]],
            source_registry=successor_registry, artifact_roots=roots)
        assert successor["selection_id"] != selection["selection_id"]
        assert successor["body"]["selection_core"]["enumeration"] == core[
            "enumeration"]

        # Comparison mappings and other validation-derived state belong to the
        # full-universe replay evidence, not to the external-record membership
        # identity.  Reminting only that state must preserve the selection core
        # while changing the replay envelope.
        remapped_body = copy.deepcopy(universes[1]["body"])
        remapped_body["records"][0]["comparison_mappings"][0][
            "mapping_id"] += "-successor"
        remapped = SOURCE.seal_source_universe(
            remapped_body, artifact_root=roots["gannon_hoehn"],
            source_registry=registry)
        remapped_registry = copy.deepcopy(registry)
        remapped_registry["sources"]["gannon_hoehn"][
            "source_universe_replay"]["universe_id"] = remapped["universe_id"]
        remapped_selection = SELECTOR.select_external_record_union(
            [universes[0], remapped, universes[2]],
            source_registry=remapped_registry, artifact_roots=roots)
        assert remapped_selection["selection_id"] == selection["selection_id"]
        assert remapped_selection["body"]["selection_core"] == core
        assert remapped_selection["body"]["selection_core"][
            "record_identities"] == identities
        assert remapped_selection["body"]["replay_evidence"] != selection[
            "body"]["replay_evidence"]
        assert remapped_selection["envelope_id"] != selection["envelope_id"]
        assert SELECTOR.replay_selection(
            remapped_selection, [universes[0], remapped, universes[2]],
            source_registry=remapped_registry,
            artifact_roots=roots) == remapped_selection
        _expect_rejected(lambda: SELECTOR.replay_selection(
            selection, [universes[0], remapped, universes[2]],
            source_registry=remapped_registry, artifact_roots=roots),
            "differs from exact replay")

        # Nonmembership support entries and unrelated registry metadata do not
        # remint the selected record union.
        support_registry = copy.deepcopy(registry)
        support_registry["sources"]["ghy_current_semantic_support"] = {
            "annex_role": "VALIDATION_SUPPORT_ANNEX",
            "claim_boundaries": {
                "external_union_membership_authority": False,
            },
        }
        support_registry["unrelated_support_metadata"] = {
            "observation": "does not define database membership",
        }
        support_selection = SELECTOR.select_external_record_union(
            universes, source_registry=support_registry, artifact_roots=roots)
        assert support_selection == selection

        annex = {
            "schema": "ghy-current-support-adapter-contract@v1-candidate",
            "source_id": "gannon_hoehn",
            "annex_role": "VALIDATION_SUPPORT_ANNEX",
            "claim_boundaries": {
                "external_union_membership_authority": False,
            },
        }
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[0], annex, universes[2]],
            source_registry=registry, artifact_roots=roots),
            "VALIDATION_SUPPORT_ANNEX")
        authority_false = {
            "schema": "synthetic-annex@v1",
            "claim_boundaries": {
                "external_union_membership_authority": False,
            },
        }
        _expect_rejected(lambda: SELECTOR.select_external_record_union(
            [universes[0], authority_false, universes[2]],
            source_registry=registry, artifact_roots=roots),
            "external_union_membership_authority=false")

        tampered = copy.deepcopy(selection)
        tampered_core = tampered["body"]["selection_core"]
        tampered_core["record_identities"].pop()
        tampered["selection_id"] = SELECTOR._selection_core_id(tampered_core)
        tampered["envelope_id"] = SELECTOR._envelope_id(
            tampered["selection_id"], tampered["body"])
        _expect_rejected(
            lambda: SELECTOR.validate_selection_envelope(tampered),
            "do not exactly reproduce")

        # Content hashes make a document internally tamper-evident, but they
        # cannot authenticate its source.  A forger can consistently remint a
        # membership projection, selection core, and envelope; only exact
        # replay against the pinned source universes rejects that invention.
        forged = copy.deepcopy(selection)
        forged_core = forged["body"]["selection_core"]
        projection = forged_core["membership_projections"][0]
        source_id = projection["body"]["source_id"]
        old_record_id = projection["body"]["record_memberships"][0][
            "record_id"]
        forged_record_id = old_record_id + "-forged"
        projection["body"]["record_memberships"][0][
            "record_id"] = forged_record_id
        projection["membership_projection_id"] = (
            SELECTOR._membership_projection_id(projection["body"]))
        for identity in forged_core["record_identities"]:
            if identity["source_id"] != source_id:
                continue
            identity["membership_projection_id"] = projection[
                "membership_projection_id"]
            if identity["record_id"] == old_record_id:
                identity["record_id"] = forged_record_id
        forged["selection_id"] = SELECTOR._selection_core_id(forged_core)
        forged["envelope_id"] = SELECTOR._envelope_id(
            forged["selection_id"], forged["body"])
        assert SELECTOR.validate_selection_envelope(forged) == forged
        _expect_rejected(lambda: SELECTOR.replay_selection(
            forged, universes, source_registry=registry,
            artifact_roots=roots), "differs from exact replay")

    print(
        "external_record_union_selector_test=PASS exact three-source "
        "membership core; replay rejects forged envelopes; "
        "missing/duplicate/replacement/annex fail closed")


if __name__ == "__main__":
    main()
