"""Hermetic and mutation controls for GHY residual-resolution proposals."""

import copy
import hashlib
import json
import os
import tempfile

import jsonschema

import gen_kac_query_manifest_v2 as KAC_QUERY
import gen_sources_manifest as SOURCE_MANIFEST
import ghy_online_capture as CAPTURE
import ghy_residual_resolution as PRIMARY
import ghy_residual_resolution_independent as INDEPENDENT
import source_universe as SOURCE
import source_universe_ghy_online as GHY


BASE = "https://www.math.ksu.edu/~gerald/voas/mtc/"


def _listing():
    return b"""<html>
<LI><B>Level 3:</B> <A href="kmA12_3.html">A12</A>
<LI><B>symmetric/alternating groups:</B> <A href="finiteGr-.html">A6</A>
<LI><B>other:</B> <A href="lee_yang-.qu2.html">lee_yang-.qu2</A>
<LI><B>other:</B> <A href="mystery.html">mystery</A>
<LI><B>other:</B> <A href="passing.html">passing</A>
</html>
"""


def _html_conflict():
    return b"""<html><LI><B>mtc</B><UL>
<LI><B>id</B><UL><LI><A href=lee_yang-.qu2.html>lee_yang-.qu2</A></UL>
<LI><B>central_charge</B><UL><LI>1/2</UL>
<LI><B>simple</B><UL>
<LI><B>number</B><UL><LI>2</UL>
<LI><B>weights</B><UL><LI>0, 1/2, 1/2</UL>
</UL></UL></html>
"""


def _m_conflict():
    return (
        b'voaM="mtc"["id"["lee_yang-.qu2"], "central_charge"["1/2"], '
        b'"simple"["number"["2"], "weights"["0, 1/2, 1/2"]]]\n')


def _std_conflict():
    return b"""%id
lee_yang-.qu2
%central_charge
1/2
%simple
%%number
2
%%weights
0, 1/2, 1/2
"""


def _html_passing():
    return b"""<html><LI><B>mtc</B><UL>
<LI><B>id</B><UL><LI><A href=passing.html>passing</A></UL>
<LI><B>central_charge</B><UL><LI>0</UL>
<LI><B>simple</B><UL>
<LI><B>number</B><UL><LI>2</UL>
<LI><B>weights</B><UL><LI>0, 1/2</UL>
</UL></UL></html>
"""


def _m_passing():
    return (
        b'voaM="mtc"["id"["passing"], "central_charge"["0"], '
        b'"simple"["number"["2"], "weights"["0, 1/2"]]]\n')


def _std_passing():
    return b"""%id
passing
%central_charge
0
%simple
%%number
2
%%weights
0, 1/2
"""


def _responses():
    table = {}
    for relative in (
            "index.html", "mtc-bycc.html", "mtc-bydisc.html",
            "mtc-bylevel.html", "mtc-byrank.html"):
        table[BASE + relative] = (200, BASE + relative, _listing())
    table[BASE + "glossary.txt"] = (
        200, BASE + "glossary.txt", b"""Description of the std-file format
%%number: number of simple objects.
%%weights: list of conformal weights simple objects (rational numbers modulo 1).
""")
    for locator in ("kmA12_3", "finiteGr-", "mystery"):
        for suffix in (".html", ".m", ".std"):
            url = BASE + locator + suffix
            table[url] = (404, url, b"not found\n")
    for suffix, body in {
            ".html": _html_conflict(),
            ".m": _m_conflict(),
            ".std": _std_conflict(),
    }.items():
        url = BASE + "lee_yang-.qu2" + suffix
        table[url] = (200, url, body)
    for suffix, body in {
            ".html": _html_passing(),
            ".m": _m_passing(),
            ".std": _std_passing(),
    }.items():
        url = BASE + "passing" + suffix
        table[url] = (200, url, body)
    return table


def _fetch(url, **_kwargs):
    return _responses()[url]


def _clock():
    values = iter(("2026-07-28T16:00:00Z", "2026-07-28T16:00:01Z"))
    return lambda: next(values)


def _write(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _artifact(root, relative):
    raw = open(os.path.join(root, relative), "rb").read()
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": "exact-reference-invariants@v1",
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def _registry(capture_root):
    tree_sha, _count, _suffixes = SOURCE_MANIFEST.portable_tree_identity(
        capture_root)
    return {
        "schema": "sources-manifest@v3",
        "sources": {
            "gannon_hoehn": {
                "tree_root_contract": {"id": "ghy-capture@test"},
                "tree_sha256": tree_sha,
            },
            "kac": {
                "source_capture_snapshot": {
                    "schema": "kac-source-capture@test",
                    "sha256": "a" * 64,
                },
            },
        },
    }


def _kac_query():
    return {
        "schema": "kac-query-manifest@v2",
        "id": KAC_QUERY.MANIFEST_ID,
        "query_family": "single_factor_affine_wzw",
        "source_database": "Kac",
        "retain_every_query_point": True,
        "capability_boundary": False,
        "query_points": [{
            "algebra_type": "A",
            "lie_rank": 12,
            "level": 3,
            "selection_sources": ["ghy_listing_universe"],
        }],
        "selection_provenance": {
            "union_summary": {
                "baseline_query_point_count": 0,
                "ghy_single_factor_query_point_count": 1,
                "overlap_query_point_count": 0,
                "union_query_point_count": 1,
            },
            "ghy_unmapped_km_source_locators": [],
        },
        "admission_window": {
            "max_primaries": 15,
            "source_membership_boundary": False,
            "kac_capability_boundary": False,
        },
    }


def _kac_universe(root, registry):
    record_id = "KAC:%s:A:12:3" % KAC_QUERY.MANIFEST_ID
    mapping_id = "kac:A12_3:exact-invariants@v1"
    profile = SOURCE.seal_exact_reference_invariants({
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "kac",
        "source_record_id": record_id,
        "mapping_id": mapping_id,
        "invariants": {
            "rank": 2,
            "twist_exponents_mod_1_multiset": ["0/1", "1/2"],
            "central_charge_mod_8": "1/2",
            "exact_comparison_fields": [
                "rank", "twist_exponents_mod_1_multiset",
                "central_charge_mod_8"],
            "field_provenance": [
                {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
                {
                    "field": "twist_exponents_mod_1_multiset",
                    "basis": "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD",
                },
                {
                    "field": "central_charge_mod_8",
                    "basis": "EXACT_THEOREM_DERIVATION_FROM_SOURCE_COORDINATES",
                },
            ],
        },
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    })
    relative = "mappings/kac/a12_3.invariants.json"
    _write(os.path.join(root, relative), profile)
    item_id = "kac:item:synthetic-capture"
    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "kac",
        "universe_role": "external_source",
        "snapshot": SOURCE.source_snapshot_from_registry("kac", registry),
        "universe_definition_id": "synthetic-kac@test",
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": 1,
            "source_record_count": 1,
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": [{
            "item_id": item_id,
            "relative_path": "kac_source_capture.json",
            "byte_length": 1,
            "sha256": "b" * 64,
            "classification": "shared_record_support",
            "record_ids": [record_id],
        }],
        "records": [{
            "record_id": record_id,
            "record_kind": "wzw_query_record",
            "source_locator": "A12_3",
            "raw_item_ids": [item_id],
            "source_identity_assertions": [],
            "source_diagnostics": [],
            "parent_record_ids": [],
            "parse_state": "SOURCE_PRESENT_PARSED",
            "comparison_mappings": [
                {
                    "mapping_id": mapping_id,
                    "mapping_kind": "exact_necessary_invariants",
                    "state": "AVAILABLE",
                    "artifact": _artifact(root, relative),
                },
                {
                    "mapping_id": "kac:A12_3:exact-presentation@v1",
                    "mapping_kind": "exact_presentation",
                    "state": "UNAVAILABLE",
                    "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
                },
            ],
        }],
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=root, source_registry=registry), relative


def _must_fail(action):
    try:
        action()
    except (KeyError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid GHY residual evidence was accepted")


def main():
    with tempfile.TemporaryDirectory() as parent:
        capture_root = os.path.join(parent, "capture")
        CAPTURE.capture(
            capture_root, fetcher=_fetch, clock=_clock(),
            transport_parallelism=2)
        registry = _registry(capture_root)
        registry_path = os.path.join(parent, "sources.json")
        _write(registry_path, registry)

        ghy_root = os.path.join(parent, "ghy-derived")
        os.makedirs(ghy_root)
        ghy_universe = GHY.generate(capture_root, ghy_root, registry)
        ghy_universe_path = os.path.join(ghy_root, "source_universe.json")
        _write(ghy_universe_path, ghy_universe)

        kac_root = os.path.join(parent, "kac-derived")
        os.makedirs(kac_root)
        kac_universe, kac_profile_relative = _kac_universe(kac_root, registry)
        kac_universe_path = os.path.join(kac_root, "source_universe.json")
        _write(kac_universe_path, kac_universe)
        query = _kac_query()
        KAC_QUERY.validate(query)
        query_path = os.path.join(parent, "kac_query.json")
        _write(query_path, query)

        proposal = PRIMARY.build(
            capture_root=capture_root,
            ghy_universe_path=ghy_universe_path,
            ghy_artifact_root=ghy_root,
            kac_universe_path=kac_universe_path,
            kac_artifact_root=kac_root,
            query_manifest_path=query_path,
            source_registry_path=registry_path)
        assert proposal["body"]["summary"] == {
            "source_residual_count": 4,
            "wzw_coordinate_reconstruction_count": 1,
            "broken_listing_locator_count": 1,
            "source_field_conflict_count": 1,
            "other_unresolved_count": 1,
        }
        proposal_path = os.path.join(parent, "proposal.json")
        _write(proposal_path, proposal)

        # The public independent composition is exercised while the already
        # separately tested whole-universe stations are replaced only inside
        # this hermetic process.  Production replay has no hook for bypassing
        # those stations.
        original_ghy_replay = INDEPENDENT.GHY_REPLAY.replay
        original_kac_replay = INDEPENDENT.KAC_REPLAY.replay
        INDEPENDENT.GHY_REPLAY.replay = lambda *_args, **_kwargs: {
            "source_record_count": 5}
        INDEPENDENT.KAC_REPLAY.replay = lambda *_args, **_kwargs: {
            "query_point_count": 1}
        try:
            result = INDEPENDENT.replay(
                proposal_path, capture_root=capture_root,
                ghy_universe_path=ghy_universe_path,
                ghy_artifact_root=ghy_root,
                kac_universe_path=kac_universe_path,
                kac_artifact_root=kac_root,
                kac_capture_path=query_path,
                query_manifest_path=query_path,
                source_registry_path=registry_path)
            assert result["comparison_mapping_released"] is False
            assert result["external_error_claimed"] is False

            def independent_mutation(change, update_summary=False):
                candidate = copy.deepcopy(proposal)
                change(candidate)
                if update_summary:
                    candidate["body"]["summary"][
                        "source_residual_count"] = len(
                            candidate["body"]["records"])
                candidate["proposal_id"] = PRIMARY._proposal_id(
                    candidate["body"])
                _write(proposal_path, candidate)
                return lambda: INDEPENDENT.replay(
                    proposal_path, capture_root=capture_root,
                    ghy_universe_path=ghy_universe_path,
                    ghy_artifact_root=ghy_root,
                    kac_universe_path=kac_universe_path,
                    kac_artifact_root=kac_root,
                    kac_capture_path=query_path,
                    query_manifest_path=query_path,
                    source_registry_path=registry_path)

            _must_fail(independent_mutation(
                lambda d: d["body"]["records"].pop(),
                update_summary=True))
            _must_fail(independent_mutation(
                lambda d: d["body"]["records"][0][
                    "listing_occurrences"][0].update({"heading": "Level 4:"})))
            wzw_index = next(
                index for index, row in enumerate(proposal["body"]["records"])
                if row["adjudication_kind"] ==
                "WZW_COORDINATE_RECONSTRUCTION_PROPOSED")
            _must_fail(independent_mutation(
                lambda d: d["body"]["records"][wzw_index][
                    "validation_reconstruction"]["coordinate"].update({
                        "lie_rank": 13})))
            conflict_index = next(
                index for index, row in enumerate(proposal["body"]["records"])
                if row["adjudication_kind"] ==
                "SOURCE_FIELD_CARDINALITY_CONFLICT")
            _must_fail(independent_mutation(
                lambda d: d["body"]["records"][conflict_index][
                    "validation_reconstruction"]["evidence"].update({
                        "listed_weight_count": 2})))
            _must_fail(independent_mutation(
                lambda d: d["body"]["records"][conflict_index][
                    "validation_reconstruction"]["evidence"].update({
                        "external_error_dossier_state": "RELEASED"})))
            generic_index = next(
                index for index, row in enumerate(proposal["body"]["records"])
                if row["adjudication_kind"] == "OTHER_UNRESOLVED")
            _must_fail(independent_mutation(
                lambda d: d["body"]["records"][generic_index][
                    "validation_reconstruction"]["evidence"].update({
                        "source_diagnostics": []})))

            _write(proposal_path, proposal)
            profile_path = os.path.join(kac_root, kac_profile_relative)
            original_profile = open(profile_path, "rb").read()
            with open(profile_path, "ab") as handle:
                handle.write(b" ")
            _must_fail(lambda: INDEPENDENT.replay(
                proposal_path, capture_root=capture_root,
                ghy_universe_path=ghy_universe_path,
                ghy_artifact_root=ghy_root,
                kac_universe_path=kac_universe_path,
                kac_artifact_root=kac_root,
                kac_capture_path=query_path,
                query_manifest_path=query_path,
                source_registry_path=registry_path))
            with open(profile_path, "wb") as handle:
                handle.write(original_profile)
        finally:
            INDEPENDENT.GHY_REPLAY.replay = original_ghy_replay
            INDEPENDENT.KAC_REPLAY.replay = original_kac_replay

        released = copy.deepcopy(proposal)
        released["body"]["claim_boundaries"][
            "comparison_mapping_released"] = True
        released["proposal_id"] = PRIMARY._proposal_id(released["body"])
        _must_fail(lambda: PRIMARY.validate(released))
        claimed = copy.deepcopy(proposal)
        claimed["body"]["claim_boundaries"]["external_error_claimed"] = True
        claimed["proposal_id"] = PRIMARY._proposal_id(claimed["body"])
        _must_fail(lambda: PRIMARY.validate(claimed))

    print(
        "ghy_residual_resolution_test=PASS proposal-only 4-way residual "
        "classification, independent context/conflict replay, and mutations")


if __name__ == "__main__":
    main()
