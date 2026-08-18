"""Focused one-fault controls for the lossless AnyonWiki SL2 inventory."""

import copy
from collections import Counter
import hashlib
import os
import tempfile

import canonical_identity as CI
import anyonwiki_sl2_source_occurrence_inventory as PRIMARY
import anyonwiki_sl2_source_occurrence_inventory_independent as INDEPENDENT
import anyonwiki_sl2_source_occurrence_inventory_integration_test as HARNESS
import source_universe as SOURCE
import source_universe_anyonwiki as UNIVERSE
import source_universe_anyonwiki_test as FIXTURE


RING = "FR_1_1_0_1"
RECORD_ID = "anyonwiki:based-ring:" + RING


def _page(*, data_rows=None, table_rows=None):
    if table_rows is None:
        table_rows = [
            b"| $$ \\left(\\begin{array}{c} 1 \\\\\\end{array}\\right) $$ "
            b"| $$ \\begin{array}{l}(0)\\end{array} $$ |\n"]
    if data_rows is None:
        data_rows = [
            b"* [ S-Matrix 1 ]({% link data/FusionRings/FR_1_1_0_1/"
            b"smat_1.csv %}), [ Twist Factors1 ]({% link data/FusionRings/"
            b"FR_1_1_0_1/twistfactors_1.csv %})\n"]
    return (
        b"---\ntitle: fixture\nlayout: default\n---\n# Fixture\n\n"
        b"# Representations of $SL_2(\\mathbb{Z})$\n\n"
        b"The matching source data are the following\n\n"
        b"| $$ S $$-matrix | Twist factors |\n"
        b"| :------ | :------ |\n" + b"".join(table_rows) + b"\n"
        b"# Data\n\nDownload links for numeric data:\n\n"
        b"* [ Multiplication Table ]({% link data/FusionRings/FR_1_1_0_1/"
        b"multtab.csv %})\n"
        b"* [ Quantum Dimensions ]({% link data/FusionRings/FR_1_1_0_1/"
        b"qdims.csv %})\n"
        b"* [ Character Table ]({% link data/FusionRings/FR_1_1_0_1/"
        b"chars.csv %})\n" + b"".join(data_rows))


def _environment(base, page=None, *, add_unrelated_source_item=False):
    FIXTURE._fixture(base)
    FIXTURE._write(
        os.path.join(base, "pages", "FRPages", RING + ".md"),
        _page() if page is None else page)
    if add_unrelated_source_item:
        FIXTURE._write(
            os.path.join(base, "data", "unrelated-source-note.bin"),
            b"unrelated source bytes\n")
    registry = FIXTURE._registry(base)
    artifact_root = os.path.join(base, "artifacts-outside-snapshot")
    os.makedirs(artifact_root)
    universe = UNIVERSE.generate(base, artifact_root, registry)
    session = PRIMARY.AnyonWikiSL2InventorySession(
        universe, root=base, artifact_root=artifact_root,
        source_registry=registry)
    return universe, registry, artifact_root, session


def _must_fail(action):
    try:
        action()
    except (KeyError, ValueError):
        return
    raise AssertionError("invalid SL2 source inventory was accepted")


def _must_assert(action):
    try:
        action()
    except AssertionError:
        return
    raise AssertionError("cross-record identity reuse was accepted")


def _operational_not_rejected(action, operational, rejected):
    try:
        action()
    except operational as exc:
        assert isinstance(exc, RuntimeError)
        assert not isinstance(exc, ValueError)
        assert not isinstance(exc, rejected)
        return
    except rejected as exc:  # pragma: no cover - verdict-collapse guard.
        raise AssertionError(
            "operational unavailability collapsed into rejection") from exc
    raise AssertionError("missing source root was accepted")


def _reseal_wrong_ring_child(universe, artifact_root, registry):
    body = copy.deepcopy(universe["body"])
    child = next(
        record for record in body["records"]
        if record["record_kind"] == "modular_data_record")
    old_id = child["record_id"]
    child["record_id"] = (
        "anyonwiki:modular-data:FR_2_1_0_1:block-1:row-1")
    child["comparison_mappings"] = sorted([{
        "mapping_id": mapping["mapping_id"],
        "mapping_kind": mapping["mapping_kind"],
        "state": "UNAVAILABLE",
        "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
    } if mapping["state"] == "AVAILABLE" else mapping
        for mapping in child["comparison_mappings"]],
        key=lambda mapping: mapping["mapping_id"])
    for item in body["source_items"]:
        if old_id in item["record_ids"]:
            item["record_ids"] = sorted(
                child["record_id"] if value == old_id else value
                for value in item["record_ids"])
    body["records"].sort(key=lambda record: record["record_id"])
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _reseal_extra_smat_reverse_attachment(universe, artifact_root, registry):
    body = copy.deepcopy(universe["body"])
    base = next(record for record in body["records"]
                if record["record_id"] == RECORD_ID)
    smat = next(item for item in body["source_items"]
                if item["relative_path"].endswith("/smat_1.csv"))
    smat["record_ids"] = sorted(smat["record_ids"] + [RECORD_ID])
    base["raw_item_ids"] = sorted(base["raw_item_ids"] + [smat["item_id"]])
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _reseal_base_record_fault(
        universe, artifact_root, registry, *, locator=False, assertion=False):
    body = copy.deepcopy(universe["body"])
    base = next(record for record in body["records"]
                if record["record_id"] == RECORD_ID)
    if locator:
        base["source_locator"] = "pages/Lists/losmffr.md#wrong-source-key"
    if assertion:
        selected = next(
            value for value in base["source_identity_assertions"]
            if value["field"] == "listed.ring_id")
        selected["value"] = "FR_2_1_0_1"
        base["source_identity_assertions"].sort(
            key=lambda value: (
                value["raw_item_id"], value["field"], value["value"]))
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _reseal_item_id_remint(
        universe, artifact_root, registry, *, relative_path):
    """Symmetrically rename an item and all of its reverse references."""
    body = copy.deepcopy(universe["body"])
    item = next(
        value for value in body["source_items"]
        if value["relative_path"] == relative_path)
    old_id = item["item_id"]
    new_id = "anyonwiki:item-sha256:" + hashlib.sha256(
        b"wrong-remint-domain\0" + relative_path.encode("utf-8")).hexdigest()
    assert old_id != new_id
    item["item_id"] = new_id
    for record in body["records"]:
        record["raw_item_ids"] = sorted(
            new_id if value == old_id else value
            for value in record["raw_item_ids"])
        for assertion in record["source_identity_assertions"]:
            if assertion["raw_item_id"] == old_id:
                assertion["raw_item_id"] = new_id
        record["source_identity_assertions"].sort(
            key=lambda value: (
                value["raw_item_id"], value["field"], value["value"]))
        for diagnostic in record["source_diagnostics"]:
            diagnostic["raw_item_ids"] = sorted(
                new_id if value == old_id else value
                for value in diagnostic["raw_item_ids"])
        record["source_diagnostics"].sort(
            key=lambda value: (
                value["code"], tuple(value["raw_item_ids"])))
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _reseal_unrelated_unresolved(universe, artifact_root, registry):
    """Add real unresolved counts outside the selected SL2 record slice."""
    body = copy.deepcopy(universe["body"])
    unattached = next(
        item for item in body["source_items"]
        if item["relative_path"] == "data/unrelated-source-note.bin")
    assert unattached["classification"] == "source_auxiliary"
    assert unattached["record_ids"] == []
    unattached["classification"] = "unresolved_source_item"
    unrelated = next(
        record for record in body["records"]
        if record["record_kind"] == "categorification_record" and
        record["record_id"].endswith(":2_0_1"))
    unrelated["parse_state"] = "SOURCE_PARSE_UNRESOLVED"
    unrelated["source_diagnostics"] = [{
        "code": "SOURCE_PARSE_UNRESOLVED_FIXTURE",
        "raw_item_ids": [unrelated["raw_item_ids"][0]],
    }]
    unrelated["comparison_mappings"] = sorted([{
        "mapping_id": mapping["mapping_id"],
        "mapping_kind": mapping["mapping_kind"],
        "state": "UNAVAILABLE",
        "reason": "SOURCE_PARSE_UNRESOLVED",
    } for mapping in unrelated["comparison_mappings"]],
        key=lambda mapping: mapping["mapping_id"])
    enumeration = body["enumeration"]
    enumeration["unresolved_source_item_count"] = sum(
        item["classification"] == "unresolved_source_item"
        for item in body["source_items"])
    enumeration["unresolved_source_record_count"] = sum(
        record["parse_state"] in {
            "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
        for record in body["records"])
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _reseal_derived_n_mutation(universe, artifact_root, registry):
    """Change legal validation-derived N artifacts for base and child records."""
    body = copy.deepcopy(universe["body"])
    selected = {
        RECORD_ID,
        "anyonwiki:modular-data:%s:block-1:row-1" % RING,
    }
    changed_paths = []
    for record in body["records"]:
        if record["record_id"] not in selected:
            continue
        mapping = next(
            value for value in record["comparison_mappings"]
            if value["state"] == "AVAILABLE" and
            value["mapping_kind"] == "exact_necessary_invariants")
        binding = mapping["artifact"]
        path = os.path.join(artifact_root, *binding["file"].split("/"))
        document = CI.loads_exact_json(open(path, "rb").read().decode("utf-8"))
        derived_body = copy.deepcopy(document["body"])
        coefficient = derived_body["invariants"]["fusion_tensor"][
            "coefficients"][0]
        coefficient[3] += 1
        changed = SOURCE.seal_exact_reference_invariants(derived_body)
        raw = CI.canonical_bytes(changed)
        FIXTURE._write(path, raw)
        mapping["artifact"] = {
            "file": binding["file"],
            "byte_length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "schema": binding["schema"],
            "artifact_layer": binding["artifact_layer"],
            "source_assertion": False,
        }
        changed_paths.append(path)
    assert len(changed_paths) == 2
    resealed = SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)
    return resealed, changed_paths


def _inventory(candidate):
    reference = candidate.profile["body"]["bindings"]["parse_envelope"]
    return CI.loads_exact_json(
        candidate.artifact_bytes(reference["artifact_id"]).decode("utf-8"))


def main():
    identities = set()
    HARNESS._extend_global_identity_set(
        identities, ["source-occurrence-a"], "source occurrence identity")
    _must_assert(lambda: HARNESS._extend_global_identity_set(
        identities, ["source-occurrence-a"], "source occurrence identity"))
    _must_assert(lambda: HARNESS._extend_global_identity_set(
        set(), ["native-item-a", "native-item-a"], "native item identity"))
    # The helper is intentionally identity-specific.  Shared artifact or raw
    # source-item support is not passed to it and remains legal.
    shared_artifact_ids = ["artifact-content-a", "artifact-content-a"]
    shared_raw_item_ids = ["raw-source-listing", "raw-source-listing"]
    assert len(set(shared_artifact_ids)) == 1
    assert len(set(shared_raw_item_ids)) == 1
    shared_counts = Counter()
    HARNESS._update_shared_artifact_counts(
        shared_counts, {"artifact-content-a": b"first bytes"})
    HARNESS._update_shared_artifact_counts(
        shared_counts, {"artifact-content-a": b"other bytes"})
    assert shared_counts == {"artifact-content-a": 2}

    with tempfile.TemporaryDirectory() as base:
        missing = os.path.join(base, "absent")
        _operational_not_rejected(
            lambda: PRIMARY._resolve_root(missing),
            PRIMARY.AnyonWikiSL2InventoryOperationalUnavailable,
            PRIMARY.AnyonWikiSL2InventoryRejected)
        _operational_not_rejected(
            lambda: INDEPENDENT._root(missing),
            INDEPENDENT.AnyonWikiSL2InventoryIndependentOperationalUnavailable,
            INDEPENDENT.AnyonWikiSL2InventoryIndependentRejected)

    with tempfile.TemporaryDirectory() as base:
        universe, registry, artifact_root, session = _environment(base)
        assert session.supported_record_ids() == (RECORD_ID,)
        candidate = session.build(RECORD_ID)
        replay = INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert replay["s_block_count"] == 1
        assert replay["s_h_pairing_count"] == 1
        assert replay["page_h_coordinate_token_count"] == 1
        assert replay["smat_csv_lexeme_count"] == 1
        assert replay["twist_csv_lexeme_count"] == 1
        assert all(
            value is False for key, value in replay.items()
            if key.endswith("authority_granted"))
        assert all(
            value is False
            for value in candidate.profile["body"]["claim_boundaries"].values())
        assert all(
            item["item_kind"] == "SOURCE_SEMANTICS_UNRESOLVED"
            for item in candidate.profile["body"]["items"])

        inventory = _inventory(candidate)
        assert inventory["semantic_boundaries"] == PRIMARY._FALSE_BOUNDARIES
        assert inventory["source_join"]["source_universe_join_accounted"] is True
        assert inventory["page_inventory"]["full_page_bound"] is True
        assert inventory["blocks"][0]["source_association_role"] == (
            "SOURCE_PHYSICAL_BLOCK_AND_ROW_ORDINALS_ONLY")
        assert inventory["blocks"][0]["mathematical_alignment_claimed"] is False
        page_reference = next(
            field["raw_field_artifact"]
            for field in candidate.profile["body"]["raw_fields"]
            if field["source_field_occurrence_key"].endswith("/page/full"))
        page_raw = candidate.artifact_bytes(page_reference["artifact_id"])
        s_occurrence = inventory["blocks"][0]["page_s"]
        s_span = s_occurrence["span"]
        assert page_raw[
            s_span["byte_start"]:s_span["byte_end_exclusive"]].decode(
                "utf-8") == s_occurrence["source_token"]
        for csv_key in ("smat_csv", "twist_csv"):
            csv = inventory["blocks"][0][csv_key]
            raw = candidate.artifact_bytes(csv["source_file"]["artifact_id"])
            for token in csv["tokens"]:
                assert raw[
                    token["byte_start"]:token["byte_end_exclusive"]].decode(
                        "ascii") == token["lexeme"]

        # Poison the primary parser after construction: independent replay must
        # remain operational and must not call back into primary source logic.
        saved = PRIMARY._page_blocks
        PRIMARY._page_blocks = lambda *_args, **_kwargs: (_ for _ in ()).throw(
            AssertionError("primary parser was rerun by independent replay"))
        try:
            assert INDEPENDENT.replay(
                candidate.profile_raw, candidate.artifact_closure(),
                universe=universe, root=base, artifact_root=artifact_root,
                source_registry=registry)["s_h_pairing_count"] == 1
        finally:
            PRIMARY._page_blocks = saved

        # Closure omission/addition, authority escalation, stale summary,
        # ordinal omission, duplicate child identity, and token-byte drift each
        # fail independently.
        closure = candidate.artifact_closure()
        omitted = dict(closure)
        omitted.pop(next(iter(omitted)))
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, omitted, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        extra = dict(closure)
        extra["unreferenced"] = b"annex"
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, extra, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        escalated = copy.deepcopy(candidate.profile)
        escalated["body"]["claim_boundaries"]["writer_authority"] = True
        _must_fail(lambda: INDEPENDENT.replay(
            escalated, closure, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        stale = copy.deepcopy(inventory)
        stale["counts"]["s_block_count"] += 1
        _must_fail(lambda: PRIMARY.validate_inventory(stale))
        stale = copy.deepcopy(inventory)
        stale["blocks"][0]["page_h_vectors"][0]["global_pair_ordinal"] = 2
        _must_fail(lambda: PRIMARY.validate_inventory(stale))
        stale = copy.deepcopy(inventory)
        stale["source_join"]["modular_record_ids"].append(
            stale["source_join"]["modular_record_ids"][0])
        _must_fail(lambda: PRIMARY.validate_inventory(stale))
        stale = copy.deepcopy(inventory)
        stale["blocks"][0]["smat_csv"]["tokens"][0]["sha256"] = "0" * 64
        _must_fail(lambda: PRIMARY.validate_inventory(stale))

        # Independent replay resolves current pinned bytes rather than trusting
        # a self-consistent candidate closure.
        page_path = os.path.join(base, "pages", "FRPages", RING + ".md")
        original_page = open(page_path, "rb").read()
        FIXTURE._write(page_path, original_page + b"\n")
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        FIXTURE._write(page_path, original_page)

        # Re-sealed source-layer one-faults cannot hide behind generic universe
        # validity: wrong-ring modular children, extra reverse attachment, and
        # listing-derived base locator/assertion drift all fail both routes.
        poisoned_universes = [
            _reseal_wrong_ring_child(universe, artifact_root, registry),
            _reseal_extra_smat_reverse_attachment(
                universe, artifact_root, registry),
            _reseal_base_record_fault(
                universe, artifact_root, registry, locator=True),
            _reseal_base_record_fault(
                universe, artifact_root, registry, assertion=True),
            _reseal_item_id_remint(
                universe, artifact_root, registry,
                relative_path="pages/FRPages/%s.md" % RING),
            _reseal_item_id_remint(
                universe, artifact_root, registry,
                relative_path=(
                    "data/FusionRings/%s/smat_1.csv" % RING)),
        ]
        for poisoned in poisoned_universes:
            _must_fail(lambda value=poisoned:
                       PRIMARY.AnyonWikiSL2InventorySession(
                           value, root=base, artifact_root=artifact_root,
                           source_registry=registry).build(RECORD_ID))
            _must_fail(lambda value=poisoned:
                       INDEPENDENT.AnyonWikiSL2InventoryReplaySession(
                           value, root=base, artifact_root=artifact_root,
                           source_registry=registry).replay(
                               candidate.profile_raw, closure))

        # Validation-derived mapping N is deliberately outside source identity.
        # Mutate legal base+child derived artifacts, reseal, and require exact
        # candidate bytes plus independent replay to remain unchanged.
        derived_universe, derived_paths = _reseal_derived_n_mutation(
            universe, artifact_root, registry)
        derived_primary = PRIMARY.AnyonWikiSL2InventorySession(
            derived_universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        derived_candidate = derived_primary.build(RECORD_ID)
        assert derived_candidate.profile_raw == candidate.profile_raw
        assert derived_candidate.artifact_closure() == closure
        assert INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=derived_universe,
            root=base, artifact_root=artifact_root,
            source_registry=registry)["s_h_pairing_count"] == 1
        # Even unavailable derived artifacts cannot become an operational
        # dependency of the source-occurrence lane.
        for path in derived_paths:
            os.rename(path, path + ".held-outside-source-lane")
        assert PRIMARY.AnyonWikiSL2InventorySession(
            derived_universe, root=base, artifact_root=artifact_root,
            source_registry=registry).build(RECORD_ID).profile_raw == (
                candidate.profile_raw)
        assert INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=derived_universe,
            root=base, artifact_root=artifact_root,
            source_registry=registry)["s_h_pairing_count"] == 1

        # A self-consistent universe descriptor cannot authenticate changed
        # source bytes or a symlink escape in the configured pinned root.
        page_path = os.path.join(base, "pages", "FRPages", RING + ".md")
        pinned_page = open(page_path, "rb").read()
        FIXTURE._write(page_path, pinned_page + b"snapshot drift\n")
        _must_fail(lambda: PRIMARY.AnyonWikiSL2InventorySession(
            universe, root=base, artifact_root=artifact_root,
            source_registry=registry))
        _must_fail(lambda: INDEPENDENT.AnyonWikiSL2InventoryReplaySession(
            universe, root=base, artifact_root=artifact_root,
            source_registry=registry))
        FIXTURE._write(page_path, pinned_page)

        chars_path = os.path.join(
            base, "data", "FusionRings", RING, "chars.csv")
        held_path = chars_path + ".held"
        os.rename(chars_path, held_path)
        outside_path = os.path.join(artifact_root, "outside-source.csv")
        FIXTURE._write(outside_path, b"1\n")
        os.symlink(outside_path, chars_path)
        try:
            _must_fail(lambda: PRIMARY.AnyonWikiSL2InventorySession(
                universe, root=base, artifact_root=artifact_root,
                source_registry=registry))
            _must_fail(lambda: INDEPENDENT.AnyonWikiSL2InventoryReplaySession(
                universe, root=base, artifact_root=artifact_root,
                source_registry=registry))
        finally:
            os.unlink(chars_path)
            os.rename(held_path, chars_path)

    # Unresolved counts are exact summaries, not zero-valued admission caps.
    # An unrelated real source item/record may remain unresolved without
    # changing the selected SL2 inventory or either replay result.
    with tempfile.TemporaryDirectory() as base:
        universe, registry, artifact_root, session = _environment(
            base, add_unrelated_source_item=True)
        candidate = session.build(RECORD_ID)
        closure = candidate.artifact_closure()
        unresolved = _reseal_unrelated_unresolved(
            universe, artifact_root, registry)
        assert unresolved["body"]["enumeration"][
            "unresolved_source_item_count"] == 1
        assert unresolved["body"]["enumeration"][
            "unresolved_source_record_count"] == 1
        unresolved_candidate = PRIMARY.AnyonWikiSL2InventorySession(
            unresolved, root=base, artifact_root=artifact_root,
            source_registry=registry).build(RECORD_ID)
        assert unresolved_candidate.profile_raw == candidate.profile_raw
        assert unresolved_candidate.artifact_closure() == closure
        assert INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=unresolved,
            root=base, artifact_root=artifact_root,
            source_registry=registry)["s_h_pairing_count"] == 1

    # Source-dispatch mismatch, duplicate/omitted link rows, and an unlisted
    # annex block are rejected before a candidate can be minted.
    good_link = (
        b"* [ S-Matrix 1 ]({% link data/FusionRings/FR_1_1_0_1/"
        b"smat_1.csv %}), [ Twist Factors1 ]({% link data/FusionRings/"
        b"FR_1_1_0_1/twistfactors_1.csv %})\n")
    wrong_link = good_link.replace(b"Twist Factors1", b"Twist Factors2")
    for page in (
            _page(data_rows=[]),
            _page(data_rows=[good_link, good_link]),
            _page(data_rows=[wrong_link])):
        with tempfile.TemporaryDirectory() as base:
            universe, registry, artifact_root, session = _environment(base, page)
            _must_fail(lambda: session.build(RECORD_ID))

    with tempfile.TemporaryDirectory() as base:
        FIXTURE._fixture(base)
        FIXTURE._write(
            os.path.join(base, "pages", "FRPages", RING + ".md"), _page())
        ring_root = os.path.join(base, "data", "FusionRings", RING)
        FIXTURE._write(os.path.join(ring_root, "smat_2.csv"), b"1\n")
        FIXTURE._write(os.path.join(ring_root, "twistfactors_2.csv"), b"0\n")
        registry = FIXTURE._registry(base)
        artifact_root = os.path.join(base, "artifacts-outside-snapshot")
        os.makedirs(artifact_root)
        universe = UNIVERSE.generate(base, artifact_root, registry)
        session = PRIMARY.AnyonWikiSL2InventorySession(
            universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        _must_fail(lambda: session.build(RECORD_ID))

    # Finite lexemes are preserved, never numerically interpreted.  Unknown
    # grammar and missing/repeated coordinates fail the lossless inventory.
    _must_fail(lambda: PRIMARY._finite_csv(
        b"not-a-number\n", 1, "bad finite lexeme", square=True))
    _must_fail(lambda: INDEPENDENT._csv_tokens(
        b"1, 2\n", 1, "wrong rank", True))

    print(
        "anyonwiki_sl2_source_occurrence_inventory_test=PASS lossless source "
        "bytes/lexemes/ordinals, independent replay, source joins, no-authority "
        "boundaries, operational separation, and one-fault closure")


if __name__ == "__main__":
    main()
