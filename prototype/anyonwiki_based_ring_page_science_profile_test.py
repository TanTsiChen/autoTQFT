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
MULTILINE_RING = "FR_2_1_0_1"
MULTILINE_RECORD_ID = "anyonwiki:based-ring:" + MULTILINE_RING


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


def _multiline_environment(base, chars):
    FIXTURE._fixture(base)
    ring_root = os.path.join(base, "data", "FusionRings", MULTILINE_RING)
    FIXTURE._write(os.path.join(ring_root, "qdims.csv"), b"1,1\n")
    FIXTURE._write(os.path.join(ring_root, "multtab.csv"), b"1,1,1,1\n")
    FIXTURE._write(os.path.join(ring_root, "chars.csv"), chars)
    page = _page().replace(RING.encode("ascii"), MULTILINE_RING.encode("ascii"))
    page = page.replace(
        b"\\begin{array}{|c|}\n\\hline\n \\mathbf{1} \\\\\n"
        b"\\hline\n 1 \\\\\n\\hline\n\\end{array}",
        b"\\begin{array}{|cc|}\n\\hline\n"
        b" \\mathbf{1} & \\mathbf{2} \\\\\n\\hline\n"
        b" 1 & 1 \\\\\n 1 & -1 \\\\\n"
        b"\\hline\n\\end{array}")
    page = page.replace(
        b"\\begin{array}{|r|}\n\\hline\n \\mathbf{1} \\\\\n"
        b"\\hline\n 1.000 \\\\\n\\hline\n\\end{array}",
        b"\\begin{array}{|rr|}\n\\hline\n"
        b" \\mathbf{1} & \\mathbf{2} \\\\\n\\hline\n"
        b" 1.000 & 1.000 \\\\\n 1.000 & -1.000 \\\\\n"
        b"\\hline\n\\end{array}")
    FIXTURE._write(
        os.path.join(base, "pages", "FRPages", MULTILINE_RING + ".md"), page)
    FIXTURE._write(os.path.join(base, "pages", "Lists", "losmffr.md"), (
        "| [ring]({%% link pages/FRPages/%s.md %%}) |\n"
        "| [ring]({%% link pages/FRPages/%s.md %%}) |\n" %
        (RING, MULTILINE_RING)))
    registry = FIXTURE._registry(base)
    artifact_root = os.path.join(base, "artifacts")
    os.makedirs(artifact_root)
    universe = UNIVERSE.generate(base, artifact_root, registry)
    candidate = PRIMARY.build_record_profile(
        universe, MULTILINE_RECORD_ID, root=base,
        artifact_root=artifact_root, source_registry=registry)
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
    # A comma-count-only greedy parser would close the first row after physical
    # line 1.  The strict grammar instead proves the unique lossless row spans.
    multiline_rank_two = (
        b"1.,       -15\n0. 10    + 1. I\n1., 2.")
    primary_grid = PRIMARY._lossless_multiline_csv_character_projection(
        multiline_rank_two, 2)
    independent_grid = INDEPENDENT._lossless_multiline_grid(
        multiline_rank_two, 2)
    assert primary_grid == independent_grid
    assert primary_grid["row_physical_line_spans"] == [
        {"first_line": 1, "last_line": 2},
        {"first_line": 3, "last_line": 3},
    ]
    assert PRIMARY._reconstruct_multiline_source_token_grid(
        primary_grid) == multiline_rank_two
    assert INDEPENDENT._independent_reconstruct_multiline_grid(
        independent_grid) == multiline_rank_two
    wrong_span = copy.deepcopy(primary_grid)
    wrong_span["row_physical_line_spans"][0]["last_line"] += 1
    _must_fail(lambda: PRIMARY._lossless_multiline_character_payload(
        MULTILINE_RECORD_ID, MULTILINE_RING, 2, wrong_span,
        multiline_rank_two))
    wrong_layout = copy.deepcopy(independent_grid)
    wrong_layout["source_token_layout_rows"][0][1] = "SINGLE_PHYSICAL_LINE"
    _must_fail(lambda: INDEPENDENT._lossless_multiline_payload(
        MULTILINE_RECORD_ID, MULTILINE_RING, 2, wrong_layout,
        multiline_rank_two))
    wrong_order = copy.deepcopy(primary_grid)
    wrong_order["source_token_rows"].reverse()
    _must_fail(lambda: PRIMARY._lossless_multiline_character_payload(
        MULTILINE_RECORD_ID, MULTILINE_RING, 2, wrong_order,
        multiline_rank_two))

    # Delimiter, leading-integer line, continuation, line-order, and rank
    # one-faults do
    # not acquire a best-effort interpretation.
    multiline_faults = (
        multiline_rank_two.replace(b", 2.", b" 2."),
        multiline_rank_two.replace(b"       -15", b"-15"),
        multiline_rank_two.replace(b"0. 10    + 1. I", b"0. + 1. I"),
        b"1., 0. 10    + 1. I\n       -15\n1., 2.",
    )
    for malformed_grid in multiline_faults:
        assert PRIMARY._lossless_multiline_csv_character_projection(
            malformed_grid, 2) is None
        assert INDEPENDENT._lossless_multiline_grid(
            malformed_grid, 2) is None
    assert PRIMARY._lossless_multiline_csv_character_projection(
        multiline_rank_two, 3) is None
    assert INDEPENDENT._lossless_multiline_grid(
        multiline_rank_two, 3) is None
    for invalid_rank in (0, -1, True):
        assert PRIMARY._lossless_multiline_csv_character_projection(
            multiline_rank_two, invalid_rank) is None
        assert INDEPENDENT._lossless_multiline_grid(
            multiline_rank_two, invalid_rank) is None

    # Exercise the exact ambiguity branch independently of the deliberately
    # narrow current token grammar.  A future grammar broadening must still
    # refuse two complete physical-row partitions.
    ambiguous = b"a, b\nc\nd, e"

    def permissive_row(raw, rank):
        cells = raw.split(b", ")
        if len(cells) != rank:
            return None
        return cells, [
            ("TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"
             if b"\n" in cell else "SINGLE_PHYSICAL_LINE")
            for cell in cells]

    primary_row = PRIMARY._multiline_row_candidate
    independent_row = INDEPENDENT._independent_multiline_row
    try:
        PRIMARY._multiline_row_candidate = permissive_row
        INDEPENDENT._independent_multiline_row = permissive_row
        assert PRIMARY._lossless_multiline_csv_character_projection(
            ambiguous, 2) is None
        assert INDEPENDENT._lossless_multiline_grid(ambiguous, 2) is None
    finally:
        PRIMARY._multiline_row_candidate = primary_row
        INDEPENDENT._independent_multiline_row = independent_row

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
        universe, registry, artifact_root, candidate = _multiline_environment(
            base, multiline_rank_two)
        closure = candidate.artifact_closure()
        summary = INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry)
        assert summary["chars_csv_parse_state"] == (
            "LOSSLESS_MULTILINE_SOURCE_TOKEN_GRID_PARSED")
        payload = _payloads(candidate)["page-science:character:chars-csv"]
        assert payload["claim_kind"] == (
            "source_designated_lossless_multiline_character_token_grid_"
            "occurrence")
        assert payload["source_token_semantics"] == (
            "LOSSLESS_MULTILINE_SOURCE_TOKEN_GRID_NO_NUMERIC_INTERPRETATION")
        assert payload["source_token_rows"] == [
            ["1.", "      -15\n0. 10    + 1. I"],
            ["1.", "2."],
        ]
        assert sum(
            token == "1." for row in payload["source_token_rows"]
            for token in row) == 2
        assert payload["source_token_layout_rows"] == [
            ["SINGLE_PHYSICAL_LINE",
             "TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"],
            ["SINGLE_PHYSICAL_LINE", "SINGLE_PHYSICAL_LINE"],
        ]
        assert payload["row_physical_line_spans"] == [
            {"first_line": 1, "last_line": 2},
            {"first_line": 3, "last_line": 3},
        ]
        assert payload["row_terminators"] == ["LF", "NONE"]
        assert payload["source_raw_byte_count"] == len(multiline_rank_two)
        assert payload["source_token_grid_reconstructs_exact_raw"] is True
        assert payload["numeric_interpretation_state"] == "UNRESOLVED"
        assert payload["mathematical_value_exactness_asserted"] is False
        assert payload[
            "complete_irreducible_character_table_asserted"] is False
        assert payload[
            "common_fusion_matrix_eigenvector_interpretation_asserted"] is False
        assert payload["cross_occurrence_row_alignment_asserted"] is False
        assert payload["cross_occurrence_column_alignment_asserted"] is False
        assert payload["source_correctness_authority"] is False
        assertion = _item(candidate, "page-science:character:chars-csv")[
            "assertion"]
        assert assertion["comparison_mode"] == "EXACT_EQUALITY_REQUIRED"
        raw_references = Counter(
            raw_id for item in candidate.profile["body"]["items"]
            for raw_id in item["raw_field_ids"])
        assert raw_references == Counter({
            field["raw_field_id"]: 1
            for field in candidate.profile["body"]["raw_fields"]})

        # Independent replay remains executable with the primary parser
        # poisoned, and fails if its independently reconstructed token changes.
        primary_parser = PRIMARY._lossless_multiline_csv_character_projection
        try:
            PRIMARY._lossless_multiline_csv_character_projection = (
                lambda *_args, **_kwargs: (_ for _ in ()).throw(
                    AssertionError("primary multiline parser was called")))
            INDEPENDENT.replay(
                candidate.profile_raw, closure, universe=universe, root=base,
                artifact_root=artifact_root, source_registry=registry)
        finally:
            PRIMARY._lossless_multiline_csv_character_projection = primary_parser

        independent_parser = INDEPENDENT._lossless_multiline_grid

        def changed_grid(raw, rank):
            result = copy.deepcopy(independent_parser(raw, rank))
            result["source_token_rows"][0][0] += " "
            return result

        try:
            INDEPENDENT._lossless_multiline_grid = changed_grid
            _must_fail(lambda: INDEPENDENT.replay(
                candidate.profile_raw, closure, universe=universe, root=base,
                artifact_root=artifact_root, source_registry=registry))
        finally:
            INDEPENDENT._lossless_multiline_grid = independent_parser

        chars_path = os.path.join(
            base, "data", "FusionRings", MULTILINE_RING, "chars.csv")
        FIXTURE._write(chars_path, multiline_rank_two + b"\n")
        _must_fail(lambda: INDEPENDENT.replay(
            candidate.profile_raw, closure, universe=universe, root=base,
            artifact_root=artifact_root, source_registry=registry))

        for overclaim_key in (
                "mathematical_value_exactness_asserted",
                "complete_irreducible_character_table_asserted",
                "common_fusion_matrix_eigenvector_interpretation_asserted",
                "cross_occurrence_row_alignment_asserted",
                "cross_occurrence_column_alignment_asserted",
                "source_correctness_authority"):
            overclaim = copy.deepcopy(payload)
            overclaim[overclaim_key] = True
            _must_fail(lambda overclaim=overclaim:
                       PRIMARY._validate_payload(overclaim))
        interpreted = copy.deepcopy(payload)
        interpreted["numeric_interpretation_state"] = "INTERPRETED"
        _must_fail(lambda: PRIMARY._validate_payload(interpreted))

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
        records = {
            record["record_id"]: record
            for record in universe["body"]["records"]}
        items = {
            item["relative_path"]: item
            for item in universe["body"]["source_items"]}
        _must_fail(lambda: INDEPENDENT._project(
            records[RECORD_ID], items, base))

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

    with tempfile.TemporaryDirectory() as base:
        changed_designation = _page().replace(
            b"[ Character Table ]", b"[ Uninterpreted Data ]")
        FIXTURE._fixture(base)
        FIXTURE._write(
            os.path.join(base, "pages", "FRPages", RING + ".md"),
            changed_designation)
        registry = FIXTURE._registry(base)
        artifact_root = os.path.join(base, "artifacts")
        os.makedirs(artifact_root)
        universe = UNIVERSE.generate(base, artifact_root, registry)
        _must_fail(lambda: PRIMARY.build_record_profile(
            universe, RECORD_ID, root=base, artifact_root=artifact_root,
            source_registry=registry))
        records = {
            record["record_id"]: record
            for record in universe["body"]["records"]}
        items = {
            item["relative_path"]: item
            for item in universe["body"]["source_items"]}
        _must_fail(lambda: INDEPENDENT._project(
            records[RECORD_ID], items, base))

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
