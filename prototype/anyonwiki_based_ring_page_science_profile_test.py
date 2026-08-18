"""Focused adversarial tests for the AnyonWiki page-science successor."""

from collections import Counter
import copy
import os
import tempfile

import canonical_identity as CI
import anyonwiki_based_ring_page_science_profile as PRIMARY
import anyonwiki_based_ring_page_science_profile_independent as INDEPENDENT
import source_universe_anyonwiki as UNIVERSE
import source_universe_anyonwiki_test as FIXTURE


RING = "FR_1_1_0_1"
RECORD_ID = "anyonwiki:based-ring:" + RING


def _page(*, keywords=True, sl2z_negative=True, categorifications=b""):
    keyword_line = b"keywords: Fusion Ring, Fixture\n" if keywords else b""
    sl2z = (
        b"This fusion ring does not provide any representations of "
        b"$SL_2(\\mathbb{Z}).$\n" if sl2z_negative else
        b"The matching S-matrices and twist factors are displayed here.\n")
    return (
        b"---\ntitle: fixture\nlayout: default\n" + keyword_line +
        b"---\n# Fixture\n\n"
        b"# Fusion Rules\n\n"
        b"$$\n\\begin{array}{|l|}\n\\hline\n"
        b" \\mathbf{1} \\\\\n\\hline\n\\end{array}\n$$\n"
        b"# Frobenius-Perron Dimensions\n\nsource values\n"
        b"# Characters\n\n"
        b"The symbolic character table is the following\n\n$$\n"
        b"\\begin{array}{|c|}\n\\hline\n \\mathbf{1} \\\\\n"
        b"\\hline\n 1 \\\\\n\\hline\n\\end{array}\n$$\n\n"
        b"The numeric character table is the following\n\n$$\n"
        b"\\begin{array}{|r|}\n\\hline\n \\mathbf{1} \\\\\n"
        b"\\hline\n 1.000 \\\\\n\\hline\n\\end{array}\n$$\n\n"
        b"# Representations of $SL_2(\\mathbb{Z})$\n\n" + sl2z +
        b"# Adjoint Subring\n\nsource\n"
        b"# Universal grading\n\nsource\n"
        b"# Categorifications\n\n" + categorifications + b"\n"
        b"# Data\n\n"
        b"* [ Multiplication Table ]({% link data/FusionRings/"
        b"FR_1_1_0_1/multtab.csv %})\n"
        b"* [ Quantum Dimensions ]({% link data/FusionRings/"
        b"FR_1_1_0_1/qdims.csv %})\n"
        b"* [ Character Table ]({% link data/FusionRings/"
        b"FR_1_1_0_1/chars.csv %})\n")


def _environment(base, page, chars=b"1.000000000000000\n"):
    FIXTURE._fixture(base)
    FIXTURE._write(
        os.path.join(base, "pages", "FRPages", RING + ".md"), page)
    FIXTURE._write(
        os.path.join(base, "data", "FusionRings", RING, "chars.csv"), chars)
    registry = FIXTURE._registry(base)
    artifact_root = os.path.join(base, "artifacts")
    os.makedirs(artifact_root)
    universe = UNIVERSE.generate(base, artifact_root, registry)
    candidate = PRIMARY.build_record_profile(
        universe, RECORD_ID, root=base, artifact_root=artifact_root,
        source_registry=registry)
    return universe, registry, artifact_root, candidate


def _payloads(candidate):
    result = {}
    for item in candidate.profile["body"]["items"]:
        if item["item_kind"] != "SCIENTIFIC_ASSERTION":
            continue
        reference = item["assertion"]["assertion_payload"]
        raw = candidate.artifact_bytes(reference["artifact_id"])
        result[item["native_item_key"]] = CI.loads_exact_json(
            raw.decode("utf-8"))
    return result


def _item(candidate, key):
    return next(
        item for item in candidate.profile["body"]["items"]
        if item["native_item_key"] == key)


def _must_fail(action):
    try:
        action()
    except (KeyError, OSError, ValueError):
        return
    raise AssertionError("invalid page-science candidate was accepted")


def _operational_unavailable_is_not_rejection(action, operational, rejected):
    try:
        action()
    except operational as exc:
        assert not isinstance(exc, rejected)
        assert isinstance(exc, RuntimeError)
        assert not isinstance(exc, ValueError)
        return
    except rejected as exc:  # pragma: no cover - this is the collapse guard.
        raise AssertionError(
            "operational unavailability collapsed into scientific rejection") from exc
    raise AssertionError("missing source root was accepted")


def main():
    with tempfile.TemporaryDirectory() as base:
        missing = os.path.join(base, "absent-source-root")
        _operational_unavailable_is_not_rejection(
            lambda: PRIMARY._resolve_root(missing),
            PRIMARY.AnyonWikiPageScienceOperationalUnavailable,
            PRIMARY.AnyonWikiPageScienceRejected)
        _operational_unavailable_is_not_rejection(
            lambda: INDEPENDENT._root(missing),
            INDEPENDENT.AnyonWikiPageScienceIndependentOperationalUnavailable,
            INDEPENDENT.AnyonWikiPageScienceIndependentRejected)

    with tempfile.TemporaryDirectory() as base:
        page = _page()
        universe, registry, artifact_root, candidate = _environment(base, page)
        summary = INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert summary["chars_csv_parse_state"] == (
            "FINITE_PRECISION_TOKEN_TABLE_PARSED")
        assert summary["sl2z_branch"] == "SOURCE_DATA_AVAILABILITY_NEGATIVE"
        assert summary["categorification_branch"] == "SOURCE_FIELD_ABSENT"
        assert all(
            value is False for key, value in summary.items()
            if key.endswith("authority_granted"))
        assert all(
            value is False
            for value in candidate.profile["body"]["claim_boundaries"].values())

        payloads = _payloads(candidate)
        symbolic = payloads["page-science:character:page-symbolic"]
        numeric = payloads["page-science:character:page-numeric"]
        csv_payload = payloads["page-science:character:chars-csv"]
        assert symbolic["source_token_semantics"] == (
            "EXACT_SOURCE_TOKEN_OCCURRENCE_NO_MATHEMATICAL_EXACTNESS")
        assert numeric["source_token_semantics"] == (
            "FINITE_PRECISION_SOURCE_TOKEN_OCCURRENCE")
        assert csv_payload["column_order"] == ["csv-column-1"]
        assert csv_payload["column_order_semantics"] == (
            "CSV_PHYSICAL_COLUMN_ORDINALS_NO_BASIS_MAPPING_ASSERTED")
        for payload in (symbolic, numeric, csv_payload):
            assert payload["source_designates_occurrence_as_character_table"]
            assert payload["mathematical_value_exactness_asserted"] is False
            assert payload["complete_irreducible_character_table_asserted"] is False
            assert payload[
                "common_fusion_matrix_eigenvector_interpretation_asserted"] is False
            assert payload["cross_occurrence_row_alignment_asserted"] is False
            assert payload["cross_occurrence_column_alignment_asserted"] is False
        sl2z = payloads["page-science:sl2z:data-availability-negative"]
        assert sl2z["source_availability_state"] == (
            "SOURCE_DOES_NOT_PROVIDE_DATA")
        assert sl2z["mathematical_nonexistence_asserted"] is False
        assert sl2z["mathematical_nonexistence_proved"] is False
        assert not any(
            payload["claim_kind"].startswith("source_categorification_negative")
            for payload in payloads.values())
        assert _item(
            candidate, "page-science:categorifications:body-absent")[
                "item_kind"] == "SOURCE_FIELD_ABSENT"

        closure = candidate.artifact_closure()
        parse_reference = candidate.profile["body"]["bindings"]["parse_envelope"]
        envelope = CI.loads_exact_json(
            closure[parse_reference["artifact_id"]].decode("utf-8"))
        assert len(envelope["record_raw_item_occurrences"]) == 5
        assert len({
            row["raw_item_id"] for row in
            envelope["record_raw_item_occurrences"]}) == 5
        raw_by_key = {
            field["source_field_occurrence_key"].split(
                "based-ring/%s/" % RING, 1)[1]: closure[
                    field["raw_field_artifact"]["artifact_id"]]
            for field in candidate.profile["body"]["raw_fields"]}
        reconstructed = b"".join(
            raw_by_key[row["source_field_occurrence_key"]]
            for row in envelope["page"]["ordered_piece_bindings"])
        assert reconstructed == page
        references = Counter(
            raw_id for item in candidate.profile["body"]["items"]
            for raw_id in item["raw_field_ids"])
        assert references == Counter({
            field["raw_field_id"]: 1
            for field in candidate.profile["body"]["raw_fields"]})

        missing = dict(closure)
        missing.pop(next(iter(missing)))
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, missing, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        poisoned = dict(closure)
        source_adapter = candidate.profile["body"]["bindings"]["source_adapter"]
        poisoned[source_adapter["artifact_id"]] += b"\n"
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, poisoned, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))
        FIXTURE._write(
            os.path.join(base, "pages", "FRPages", RING + ".md"),
            page + b"\n")
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))

    with tempfile.TemporaryDirectory() as base:
        page = _page(keywords=False, sl2z_negative=False)
        universe, registry, artifact_root, candidate = _environment(base, page)
        summary = INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert summary["sl2z_branch"] == (
            "SOURCE_ASSOCIATED_DATA_PRESENT_VALUES_UNRESOLVED")
        assert _item(
            candidate, "page-science:sl2z:displayed-values")[
                "item_kind"] == "SOURCE_SEMANTICS_UNRESOLVED"
        keyword_item = _item(candidate, "page-science:keywords-metadata")
        assert keyword_item["item_kind"] == "SOURCE_METADATA_NONASSERTION"
        evidence = keyword_item["non_assertion"]["evidence_artifacts"][0]
        metadata = CI.loads_exact_json(
            candidate.artifact_bytes(evidence["artifact_id"]).decode("utf-8"))
        assert metadata["state"] == (
            "ABSENT_METADATA_TAG_NOT_SCIENTIFIC_NEGATIVE")
        assert metadata["scientific_negative"] is False
        assert not any(
            payload["claim_kind"] == "source_data_availability_negative"
            for payload in _payloads(candidate).values())

    with tempfile.TemporaryDirectory() as base:
        malformed = b"1.000, 2.000\ncontinued source token\n"
        universe, registry, artifact_root, candidate = _environment(
            base, _page(), chars=malformed)
        summary = INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert summary["chars_csv_parse_state"] == "SOURCE_PARSE_UNRESOLVED"
        assert _item(
            candidate, "page-science:character:chars-csv-parse")[
                "item_kind"] == "SOURCE_PARSE_UNRESOLVED"
        assert "page-science:character:chars-csv" not in _payloads(candidate)

    with tempfile.TemporaryDirectory() as base:
        negative = (
            b"This fusion ring has no categorifications because of the "
            b"[zero spectrum criterion]({% link "
            b"pages/Concepts/CategorifiabilityCriteria.md %}).\n")
        universe, registry, artifact_root, candidate = _environment(
            base, _page(categorifications=negative))
        summary = INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert summary["categorification_branch"] == (
            "SOURCE_NEGATIVE_CRITERION_ASSERTION")
        payload = _payloads(candidate)[
            "page-science:categorifications:source-negative"]
        assert payload["source_negative_scope"] == "FUSION_CATEGORIFICATION"
        assert payload["theorem_certificate_supplied"] is False
        assert payload["mathematical_truth_authority"] is False
        assert payload["source_correctness_authority"] is False

    with tempfile.TemporaryDirectory() as base:
        manual = b"This ring has one named categorification.\n"
        universe, registry, artifact_root, candidate = _environment(
            base, _page(categorifications=manual))
        INDEPENDENT.replay(
            candidate.profile_raw, candidate.artifact_closure(),
            universe=universe, root=base, artifact_root=artifact_root,
            source_registry=registry)
        assert _item(
            candidate, "page-science:categorifications:manual-prose")[
                "item_kind"] == "SOURCE_SEMANTICS_UNRESOLVED"
        assert not any(
            payload["claim_kind"] == (
                "source_categorification_negative_criterion_statement")
            for payload in _payloads(candidate).values())

    with tempfile.TemporaryDirectory() as base:
        invalid_page = _page().replace(
            b"# Characters\n", b"# Unknown scientific field\n")
        FIXTURE._fixture(base)
        FIXTURE._write(
            os.path.join(base, "pages", "FRPages", RING + ".md"), invalid_page)
        registry = FIXTURE._registry(base)
        artifact_root = os.path.join(base, "artifacts")
        os.makedirs(artifact_root)
        universe = UNIVERSE.generate(base, artifact_root, registry)
        _must_fail(lambda: PRIMARY.build_record_profile(
            universe, RECORD_ID, root=base, artifact_root=artifact_root,
            source_registry=registry))

    with tempfile.TemporaryDirectory() as base:
        invalid_links = _page().replace(
            b"* [ Character Table ]({% link data/FusionRings/"
            b"FR_1_1_0_1/chars.csv %})\n", b"")
        FIXTURE._fixture(base)
        FIXTURE._write(
            os.path.join(base, "pages", "FRPages", RING + ".md"), invalid_links)
        registry = FIXTURE._registry(base)
        artifact_root = os.path.join(base, "artifacts")
        os.makedirs(artifact_root)
        universe = UNIVERSE.generate(base, artifact_root, registry)
        _must_fail(lambda: PRIMARY.build_record_profile(
            universe, RECORD_ID, root=base, artifact_root=artifact_root,
            source_registry=registry))

    overclaim = {
        "schema": PRIMARY.ASSERTION_SCHEMA,
        "claim_kind": "source_data_availability_negative",
        "source_id": "anyonwiki",
        "source_record_id": RECORD_ID,
        "ring_source_key": RING,
        "data_subject": "representations_of_SL2Z",
        "source_availability_state": "SOURCE_DOES_NOT_PROVIDE_DATA",
        "source_sentence": "source sentence",
        "mathematical_nonexistence_asserted": True,
        "mathematical_nonexistence_proved": False,
        "source_correctness_authority": False,
    }
    _must_fail(lambda: PRIMARY._validate_payload(copy.deepcopy(overclaim)))

    print(
        "anyonwiki_based_ring_page_science_profile_test=PASS exact complete-"
        "record occurrence binding, independent page/list/CSV replay, source-"
        "designated character token semantics, finite-precision separation, "
        "SL2Z availability-only negative, empty/manual/criterion "
        "categorification boundaries, metadata-only keywords, and adversarial "
        "fail-closure")


if __name__ == "__main__":
    main()
