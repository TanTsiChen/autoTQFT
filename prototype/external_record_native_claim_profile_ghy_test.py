"""Focused temporal, semantic, and replay controls for GHY native profiles."""

from collections import Counter
import inspect
import json
import os
import tempfile

import external_record_native_claim_profile_ghy as PRIMARY
import external_record_native_claim_profile_ghy_independent as INDEPENDENT
import source_universe_ghy_online as UNIVERSE


REPRESENTATIVE_LOCATORS = (
    "lee_yang-.qu2",
    "lee_yang-.ising4",
    "qs2^2",
    "ising1",
    "finiteGr-",
    "qu2^5",
    "3fieldsx-.min3fac5-",
)
RATIONAL_DISCRIMINANTS = {
    "N2min11": "17705/6",
    "kmA4_5": "71777/2",
    "kmB4_4": "9603/2",
    "min16": "156995/3",
}


def _record_id(locator):
    return "gannon_hoehn:listed-record:" + locator


def _artifact_json(candidate, schema):
    matches = []
    for raw in candidate.artifact_closure().values():
        try:
            value = json.loads(raw)
        except (TypeError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        if isinstance(value, dict) and value.get("schema") == schema:
            matches.append(value)
    assert len(matches) == 1, (schema, len(matches))
    return matches[0]


def _source_record(candidate):
    reference = candidate.profile["body"]["source_occurrence"]["source_record"]
    return json.loads(candidate.artifact_bytes(reference["artifact_id"]))


def _assert_unique_terminal_partition(candidate):
    body = candidate.profile["body"]
    raw_ids = [value["raw_field_id"] for value in body["raw_fields"]]
    assert len(raw_ids) == len(set(raw_ids))
    references = Counter(
        raw_id
        for item in body["items"]
        for raw_id in item["raw_field_ids"])
    assert references == Counter({raw_id: 1 for raw_id in raw_ids})
    assert body["item_accounting"]["all_bound_raw_fields_referenced"] is True


def _assert_current_global_raw_partition(candidate, isomorphism_page):
    _assert_unique_terminal_partition(candidate)
    body = candidate.profile["body"]
    raw_by_key = {
        value["source_field_occurrence_key"]: value
        for value in body["raw_fields"]
    }
    items = body["items"]
    item_by_key = {value["native_item_key"]: value for value in items}

    assert "support-page/known_mtc_isomorphisms" not in raw_by_key
    assert "support-page:known-mtc-isomorphisms" not in item_by_key
    expected_lines = isomorphism_page.splitlines(keepends=True)
    if not expected_lines:
        expected_lines = [b""]
    expected_line_keys = [
        "known-mtc-isomorphism/line/%04d" % index
        for index in range(len(expected_lines))
    ]
    line_fields = [raw_by_key[key] for key in expected_line_keys]
    observed_lines = [
        candidate.artifact_bytes(
            field["raw_field_artifact"]["artifact_id"])
        for field in line_fields
    ]
    assert observed_lines == expected_lines
    assert b"".join(observed_lines) == isomorphism_page

    for index, (line, field) in enumerate(zip(expected_lines, line_fields)):
        owners = [
            item for item in items
            if field["raw_field_id"] in item["raw_field_ids"]
        ]
        assert len(owners) == 1
        if line.strip():
            assert owners[0]["item_kind"] == "SCIENTIFIC_ASSERTION"
            assert owners[0]["native_item_key"] == (
                "known-mtc-isomorphism:group:%04d" % index
            )
        else:
            assert owners[0]["item_kind"] == "SOURCE_METADATA_NONASSERTION"
            assert owners[0]["native_item_key"] == (
                "known-mtc-isomorphism:blank-line:%04d" % index
            )
            assert owners[0]["non_assertion"]["detail_profile"] == (
                "ghy-known-mtc-isomorphism-blank-line-metadata@v1-candidate"
            )

    complete = raw_by_key["support-page/complete_mtc_list"]
    complete_owners = [
        item for item in items
        if complete["raw_field_id"] in item["raw_field_ids"]
    ]
    assert [value["native_item_key"] for value in complete_owners] == [
        "support-page:current-catalog-scope"
    ]
    assert "support-page:complete_mtc_list" not in item_by_key


def _assert_exact_correlated_m_binding(candidate):
    body = candidate.profile["body"]
    envelope = _artifact_json(candidate, PRIMARY.PARSE_ENVELOPE_SCHEMA)
    graph = envelope["representation_evidence_graph"]
    if graph is None:
        return
    raw_keys = {value["source_field_occurrence_key"]
                for value in body["raw_fields"]}
    items = body["items"]
    exact = [
        relation for relation in graph["representation_correlations"]
        if relation["relation"] == "EXACT_DECODED_VALUE_EQUALITY"]
    assert graph["graph_to_terminal_evidence_domain_census"][
        "m_exact_correlated_leaf_node_count"] == len(exact)
    assert graph["graph_to_terminal_evidence_domain_census"][
        "partition_identity_holds"] is True
    assert graph["graph_to_terminal_evidence_domain_census"][
        "html_scientific_authority"] is False
    for relation in exact:
        m_key = "m-leaf/" + relation["m_path"]
        std_key = "std/" + relation["std_path"]
        assert m_key in raw_keys
        owners = [item for item in items
                  if m_key in item["source_field_occurrence_keys"]]
        assert len(owners) == 1
        assert std_key in owners[0]["source_field_occurrence_keys"]
        assert owners[0]["native_item_key"] == std_key


def _assert_relation_residual(candidate, key, detail):
    body = candidate.profile["body"]
    item = next(value for value in body["items"]
                if value["native_item_key"] == key)
    assert item["item_kind"] == "SOURCE_INTEGRITY_RESIDUAL"
    assert item["source_field_occurrence_keys"] == [key]
    assert item["raw_field_ids"] == []
    assert item["non_assertion"]["detail_profile"] == detail
    assert item["non_assertion"]["evidence_artifacts"] == [
        body["bindings"]["parse_envelope"]]


def _assert_temporal_api_split():
    for callable_value in (
            PRIMARY.GHYNativeClaimSession,
            PRIMARY.build_record_profile,
            PRIMARY.build_record_profiles,
            INDEPENDENT.GHYIndependentReplaySession,
            INDEPENDENT.replay_record_profile):
        assert "current_semantic_support_root" not in inspect.signature(
            callable_value).parameters
    assert "current_semantic_support_root" in inspect.signature(
        PRIMARY.GHYCurrentSupportSession).parameters
    assert "current_semantic_support_root" in inspect.signature(
        INDEPENDENT.GHYCurrentSupportIndependentReplaySession).parameters


def _assert_numeric_adversarial_controls():
    root_expression = "Root[#^2-2&,1,0]"
    sequence = "1,%s,2" % root_expression
    assert PRIMARY._split_top_level_commas(sequence) == [
        "1", root_expression, "2"]
    assert INDEPENDENT._split_numeric_sequence(sequence) == [
        "1", root_expression, "2"]

    exact = ("1", "-2", "3/4")
    assert PRIMARY._numeric_field_classification(exact) == (
        INDEPENDENT._numeric_summary(exact))
    exact_summary = PRIMARY._numeric_field_classification(exact)
    assert exact_summary["terminal_disposition"] == "SCIENTIFIC_ASSERTION"
    assert exact_summary["scientific_comparison_mode"] == (
        "EXACT_EQUALITY_REQUIRED")

    for token in (
            "0.125", root_expression, "Sqrt[]", "1++2", "Sin[Pi/0]",
            "qdimAlias", "1/0"):
        primary = PRIMARY._numeric_field_classification([token])
        independent = INDEPENDENT._numeric_summary([token])
        assert primary == independent
        assert primary["terminal_disposition"] == (
            "SOURCE_SEMANTICS_UNRESOLVED")
        assert primary["scientific_comparison_mode"] == "NOT_AUTHENTICATED"
        assert primary["source_representation_exact"] is False
        assert primary["representation_translation_authenticated"] is False
        assert primary["scientific_value_exactness_asserted"] is False
        assert primary["scientific_value_precision_certified"] is False
        assert primary["scientific_value_tolerance_asserted"] is False
    empty = PRIMARY._numeric_field_classification([""])
    assert empty == INDEPENDENT._numeric_summary([""])
    assert empty["terminal_disposition"] == "SOURCE_INTEGRITY_RESIDUAL"
    assert empty["scientific_comparison_mode"] == "NOT_AUTHENTICATED"


def _assert_temporal_four_way_mutation(
        universe, legacy_root, artifact_root, registry, baseline):
    """Current semantics/query/capture/contract cannot affect legacy bytes."""
    originals = (
        PRIMARY.SEMANTIC_PROFILE_PATH,
        PRIMARY.CURRENT_ADAPTER_CONTRACT_PATH,
        PRIMARY.SUPPORT_CAPTURE.load_query_manifest,
        PRIMARY.SUPPORT_CAPTURE.response_bytes_by_role,
    )

    def forbidden(*_args, **_kwargs):
        raise AssertionError("legacy profile consulted current-only input")

    try:
        PRIMARY.SEMANTIC_PROFILE_PATH = os.path.join(
            artifact_root, "mutated-current-semantics.json")
        PRIMARY.CURRENT_ADAPTER_CONTRACT_PATH = os.path.join(
            artifact_root, "mutated-current-contract.json")
        PRIMARY.SUPPORT_CAPTURE.load_query_manifest = forbidden
        PRIMARY.SUPPORT_CAPTURE.response_bytes_by_role = forbidden
        mutated_session = PRIMARY.GHYNativeClaimSession(
            universe, legacy_capture_root=legacy_root,
            artifact_root=artifact_root, source_registry=registry,
            semantic_profile_path=PRIMARY.LEGACY_SEMANTIC_PROFILE_PATH,
            adapter_contract_path=PRIMARY.LEGACY_ADAPTER_CONTRACT_PATH)
        mutated = mutated_session.build(_record_id("lee_yang-.qu2"))
    finally:
        (PRIMARY.SEMANTIC_PROFILE_PATH,
         PRIMARY.CURRENT_ADAPTER_CONTRACT_PATH,
         PRIMARY.SUPPORT_CAPTURE.load_query_manifest,
         PRIMARY.SUPPORT_CAPTURE.response_bytes_by_role) = originals
    assert mutated.profile_raw == baseline.profile_raw
    assert mutated.artifact_closure() == baseline.artifact_closure()
    for raw in mutated.artifact_closure().values():
        try:
            value = json.loads(raw)
        except (TypeError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        if isinstance(value, dict):
            assert value.get("annex_role") is None


def _assert_representation_and_numeric_census(independent, legacy_root):
    representation_counts = Counter()
    correlation_counts = Counter()
    discriminant_counts = Counter()
    qdim_counts = Counter()
    qdim_modes = Counter()
    qdim_fields = 0
    qdim_records = set()
    discriminant_fields = 0
    discriminant_records = set()
    discriminant_expression_forms = Counter()
    rational_tokens = set()
    std_genera_absent_records = 0
    extra_m_genera_occurrences = 0

    for record_id, row in independent._records.items():
        graph = row.get("_representation_graph")
        if graph is None:
            continue
        representation_counts.update(
            node["representation"] for node in graph["nodes"])
        correlation_counts.update(graph["representation_correlation_counts"])
        std_genera_absent_records += bool(
            graph["std_genera_absent_m_genera_present"])
        extra_m_genera_occurrences += graph[
            "m_only_genera_top_occurrence_count"]

        for observation in graph["numeric_lexical_observations"]:
            if observation["path"] == "discriminant":
                discriminant_fields += 1
                discriminant_records.add(record_id)
                discriminant_counts.update(observation["token_class_counts"])
            elif observation["path"].endswith("/qdims"):
                qdim_fields += 1
                qdim_records.add(record_id)
                counts = observation["token_class_counts"]
                qdim_counts.update(counts)
                if counts["empty_token_integrity_residual"]:
                    qdim_modes["integrity"] += 1
                elif counts["decimal_literal_numeric_semantics_unresolved"]:
                    qdim_modes["decimal"] += 1
                elif (
                        counts[
                            "mathematica_expression_syntax_candidate_"
                            "translation_unresolved"] or
                        counts["unclassified_symbolic_token"]):
                    qdim_modes["expression_syntax_unresolved"] += 1
                else:
                    qdim_modes["literal_only"] += 1

        receipts = {value["endpoint_suffix"]: value
                    for value in row["endpoint_receipts"]}
        std_raw = INDEPENDENT._body_bytes(
            legacy_root, receipts[".std"]["body"])
        discriminants = [
            block["value"] for block in INDEPENDENT._std_top(std_raw)
            if block["tag"] == "discriminant"]
        if discriminants:
            assert len(discriminants) == 1
            token = discriminants[0]
            token_class = INDEPENDENT._numeric_class(token)
            if token_class == "exact_rational_literal":
                rational_tokens.add(token)
            elif token_class == (
                    "mathematica_expression_syntax_candidate_"
                    "translation_unresolved"):
                discriminant_expression_forms[
                    "Root" if INDEPENDENT._ROOT_FORM.fullmatch(token)
                    else "other_expression"] += 1

    assert representation_counts == Counter({
        "std": 7185, "mathematica": 7292, "html": 7940})
    assert correlation_counts == Counter({
        "EXACT_DECODED_VALUE_EQUALITY": 1199,
        "PATH_ONLY_LEAF_CORRELATION_UNRESOLVED": 5291,
        "PATH_ONLY_CONTAINER_CORRELATION_UNRESOLVED": 695,
        "ABSENT_IN_STD_REPRESENTATION": 107,
    })
    assert std_genera_absent_records == 15
    assert extra_m_genera_occurrences == 19

    assert discriminant_fields == 648
    assert len(discriminant_records) == 648
    assert len(independent._records) - len(discriminant_records) == 29
    assert discriminant_counts == Counter({
        "exact_integer_literal": 326,
        "exact_rational_literal": 4,
        "mathematica_expression_syntax_candidate_translation_unresolved": 318,
    })
    assert discriminant_expression_forms == Counter({
        "Root": 200, "other_expression": 118})
    assert rational_tokens == set(RATIONAL_DISCRIMINANTS.values())

    assert qdim_fields == 551
    assert len(qdim_records) == 549
    assert 656 - len(qdim_records) == 107
    assert qdim_counts == Counter({
        "exact_integer_literal": 6361,
        "decimal_literal_numeric_semantics_unresolved": 34263,
        "mathematica_expression_syntax_candidate_translation_unresolved": 18,
        "empty_token_integrity_residual": 1,
    })
    assert qdim_modes == Counter({
        "decimal": 433,
        "expression_syntax_unresolved": 12,
        "literal_only": 105,
        "integrity": 1,
    })


def main():
    _assert_temporal_api_split()
    _assert_numeric_adversarial_controls()
    legacy_root = os.path.realpath(os.environ["GANNONHOEHN_DIR"])
    current_root = os.path.join(
        os.path.dirname(legacy_root),
        "gannon-hoehn-current-semantic-support-v1-20260817")
    assert os.path.isdir(current_root)
    _current_capture, current_support_bytes = (
        PRIMARY.SUPPORT_CAPTURE.response_bytes_by_role(current_root))
    registry = json.load(open(UNIVERSE.SOURCE.SOURCE_REGISTRY_PATH,
                              encoding="utf-8"))

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(legacy_root, artifact_root, registry)
        primary = PRIMARY.GHYNativeClaimSession(
            universe, legacy_capture_root=legacy_root,
            artifact_root=artifact_root, source_registry=registry)
        independent = INDEPENDENT.GHYIndependentReplaySession(
            universe, legacy_capture_root=legacy_root,
            artifact_root=artifact_root, source_registry=registry)
        assert primary.projection == independent.projection
        assert len(primary.supported_record_ids()) == 677
        assert primary.supported_record_ids() == independent.supported_record_ids()

        candidates = {}
        for locator in REPRESENTATIVE_LOCATORS + ("min3fac5",):
            record_id = _record_id(locator)
            candidate = primary.build(record_id)
            assert independent.replay(record_id, candidate) == candidate.profile
            _assert_unique_terminal_partition(candidate)
            _assert_exact_correlated_m_binding(candidate)
            candidates[locator] = candidate

        _assert_relation_residual(
            candidates["lee_yang-.qu2"],
            "integrity-relation:rank-weight-cardinality-mismatch",
            "ghy-rank-weight-cardinality-mismatch@v1-candidate")
        _assert_relation_residual(
            candidates["lee_yang-.ising4"],
            "integrity-relation:source-locator-primary-filename-id-mismatch",
            ("ghy-source-locator-primary-filename-id-mismatch@"
             "v1-candidate"))

        note_candidate = candidates["min3fac5"]
        note_items = {value["native_item_key"]: value
                      for value in note_candidate.profile["body"]["items"]}
        raw_note = note_items["m-leaf/note~raw-414627b6a45d"]
        assert raw_note["item_kind"] == "SOURCE_INTEGRITY_RESIDUAL"
        assert raw_note["non_assertion"]["detail_profile"] == (
            "ghy-mathematica-raw-key-normalization-residual@v1-candidate")
        note_envelope = _artifact_json(
            note_candidate, PRIMARY.PARSE_ENVELOPE_SCHEMA)
        graph = note_envelope["representation_evidence_graph"]
        assert graph["m_raw_tag_residual_paths"] == [
            "note~raw-414627b6a45d"]
        note_nodes = [
            node for node in graph["nodes"]
            if node.get("path") == "note~raw-414627b6a45d"]
        assert len(note_nodes) == 1
        assert note_nodes[0]["raw_tag"] == "note "
        assert note_nodes[0]["normalized_tag"] == "note"

        for locator, token in RATIONAL_DISCRIMINANTS.items():
            record_id = _record_id(locator)
            candidate = primary.build(record_id)
            assert independent.replay(record_id, candidate) == candidate.profile
            _assert_unique_terminal_partition(candidate)
            _assert_exact_correlated_m_binding(candidate)
            item = next(
                value for value in candidate.profile["body"]["items"]
                if value["native_item_key"] == "std/discriminant")
            assert item["item_kind"] == "SCIENTIFIC_ASSERTION"
            payload_ref = item["assertion"]["assertion_payload"]
            payload = json.loads(candidate.artifact_bytes(
                payload_ref["artifact_id"]))
            assert payload["raw_source_token"] == token
            assert payload["source_correctness_authority_asserted"] is False

        baseline = candidates["lee_yang-.qu2"]
        _assert_temporal_four_way_mutation(
            universe, legacy_root, artifact_root, registry, baseline)
        _assert_representation_and_numeric_census(independent, legacy_root)

        current_primary = PRIMARY.GHYCurrentSupportSession(
            universe, legacy_capture_root=legacy_root,
            artifact_root=artifact_root, source_registry=registry,
            current_semantic_support_root=current_root)
        current_independent = (
            INDEPENDENT.GHYCurrentSupportIndependentReplaySession(
                universe, legacy_capture_root=legacy_root,
                artifact_root=artifact_root, source_registry=registry,
                current_semantic_support_root=current_root))
        assert current_primary.projection == current_independent.projection
        current_projection = current_primary.projection["body"]
        assert current_projection["annex_role"] == "VALIDATION_SUPPORT_ANNEX"
        assert current_projection["external_union_membership_authority"] is False
        assert current_projection["legacy_denominator_record_count"] == 677
        locators = current_primary.current_membership_locators()
        assert locators == current_independent.current_membership_locators()
        assert len(locators) == 656

        global_candidate = current_primary.build_current_global()
        assert current_independent.replay_current_global(
            global_candidate) == global_candidate.profile
        _assert_current_global_raw_partition(
            global_candidate,
            current_support_bytes["known_mtc_isomorphisms"])
        semantic_reference = global_candidate.profile["body"]["bindings"][
            "semantic_profile"]
        current_semantic = json.loads(global_candidate.artifact_bytes(
            semantic_reference["artifact_id"]))
        assert set(current_semantic["field_semantics"]) == {
            "current_database_scope", "current_total_catalog_membership",
            "id_secondary"}
        semantic_text = json.dumps(current_semantic, sort_keys=True)
        for legacy_numeric_key in (
                "allowed_comparison_modes", "precision_qualification",
                '"discriminant"', '"qdims"', '"weights"'):
            assert legacy_numeric_key not in semantic_text
        global_items = {
            value["native_item_key"]: value
            for value in global_candidate.profile["body"]["items"]}
        known_bugs = global_items["support-page:known_bugs"]
        assert known_bugs["item_kind"] == "SOURCE_METADATA_NONASSERTION"
        assert known_bugs["non_assertion"]["detail_profile"] == (
            "ghy-known-numeric-approximation-limitations@v1-candidate")
        assert not any("decimal" in key for key in global_items)
        membership_candidate = current_primary.build_current_membership(
            locators[0])
        assert current_independent.replay_current_membership(
            locators[0], membership_candidate) == membership_candidate.profile
        for candidate in (global_candidate, membership_candidate):
            source_record = _source_record(candidate)
            assert source_record["annex_role"] == "VALIDATION_SUPPORT_ANNEX"
            assert source_record["external_union_membership_authority"] is False
            assert source_record["legacy_denominator_record_count"] == 677

    print(
        "external_record_native_claim_profile_ghy_test=PASS temporal split, "
        "independent representative replay, unique terminal partition, "
        "7292-node raw-tag residual, conservative numeric census, four "
        "source-rational discriminants, current-global exact raw partition, "
        "and current annex boundary")


if __name__ == "__main__":
    main()
