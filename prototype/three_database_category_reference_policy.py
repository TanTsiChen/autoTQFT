"""Strict candidate policy for the finite three-database reference scope.

The artifact validated here assigns a source-native reference role and an
orthogonal exact-comparison capability to every record identity in the frozen
AnyonWiki, legacy GHY, and finite-Kac record union.  It is a policy candidate,
not source authentication, category equivalence, or a
``THREE_DATABASE_UNMATCHED`` verdict.

The compact record payload is a lossless encoding of all 3,848 record IDs.
Validation expands every ID, applies source-specific channel rules, and
recomputes all counts and the complete assignment digest.  Generic
``record_kind`` values are deliberately not used to infer roles: an
AnyonWiki modular-data row and a GHY listed-MTC row have different source
semantics even if an upstream structural schema uses the same generic kind.
"""

import argparse
import base64
from collections import Counter
import hashlib
import json
import os
import re
import zlib

import jsonschema

from autotqft.evidence import exact_json as CI
import external_record_union_selector as UNION
import source_universe as SOURCE


SCHEMA = "three-database-category-reference-policy@v1-candidate"
AUTHORITY = (
    "candidate_exact_three_database_reference_role_and_comparison_policy_"
    "no_source_authentication_no_category_equivalence_no_unmatched_verdict_"
    "no_admission_no_release_no_writer_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
POLICY_PATH = os.path.join(
    REPO, "sources", "three_database_category_reference_policy_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "three_database_category_reference_policy_v1_candidate.schema.json")

_SOURCE_ORDER = ("anyonwiki", "gannon_hoehn", "kac")
_SOURCE_COUNTS = {
    "anyonwiki": 2745,
    "gannon_hoehn": 677,
    "kac": 426,
}

_AW_AGGREGATE = re.compile(
    r"^anyonwiki:aggregate-categorification:"
    r"FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+:[0-9]+_[0-9]+_[0-9]+$")
_AW_BASED_RING = re.compile(
    r"^anyonwiki:based-ring:FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+$")
_AW_LISTED = re.compile(
    r"^anyonwiki:listed-categorification:"
    r"FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+:[0-9]+_[0-9]+_[0-9]+$")
_AW_MODULAR = re.compile(
    r"^anyonwiki:modular-data:FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+:"
    r"block-[0-9]+:row-[0-9]+$")
_GHY_LISTED = re.compile(
    r"^gannon_hoehn:listed-record:[A-Za-z0-9_.+\-\^]+$")
_KAC_QUERY = re.compile(
    r"^KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:"
    r"[ABCDEFG]:[1-9][0-9]*:[1-9][0-9]*$")

class ThreeDatabaseReferencePolicyRejected(ValueError):
    """The candidate policy or one of its live bindings is inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, ValueError) as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy is not exact JSON") from exc


def _policy_id(body):
    digest = _sha256(
        b"autoTQFT\0three-database-category-reference-policy@v1-candidate\0" +
        CI.canonical_bytes(body))
    return "three-database-category-reference-policy-sha256:" + digest


def _load_json_bytes(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " is not exact JSON") from exc


def _read_repo_file(relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ThreeDatabaseReferencePolicyRejected(
            "policy binding path is not a safe repository-relative path")
    path = os.path.abspath(os.path.join(REPO, *relative.split("/")))
    if os.path.commonpath([REPO, path]) != REPO or not os.path.isfile(path):
        raise ThreeDatabaseReferencePolicyRejected(
            "policy binding is absent from the repository")
    with open(path, "rb") as handle:
        return handle.read()


def _json_reference(relative, source_id):
    raw = _read_repo_file(relative)
    document = _load_json_bytes(raw, relative)
    schema = document.get("schema")
    if not isinstance(schema, str) or not schema:
        raise ThreeDatabaseReferencePolicyRejected(
            relative + " has no schema identity")
    return {
        "source_id": source_id,
        "path": relative,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "schema": schema,
    }, document


def _source_snapshot(source_id, source):
    if source_id == "anyonwiki":
        snapshot = source["public_membership_snapshot"]
        return {
            "identity_kind": "external_tree_sha256",
            "identity": snapshot["identity"],
            "sha256": snapshot["sha256"],
        }
    if source_id == "gannon_hoehn":
        return {
            "identity_kind": "external_tree_sha256",
            "identity": source["tree_root_contract"]["id"],
            "sha256": source["tree_sha256"],
        }
    capture = source["source_capture_snapshot"]
    return {
        "identity_kind": "external_capture_sha256",
        "identity": capture["schema"],
        "sha256": capture["sha256"],
    }


def _registry_projection(registry):
    if (
            registry.get("schema") != "sources-manifest@v3" or
            registry.get("source_roles", {}).get(
                "external_database_membership_sources") !=
                list(_SOURCE_ORDER)):
        raise ThreeDatabaseReferencePolicyRejected(
            "source registry does not select the exact three-database order")
    sources = registry.get("sources")
    if not isinstance(sources, dict):
        raise ThreeDatabaseReferencePolicyRejected(
            "source registry has no source bindings")
    universes = []
    for source_id in _SOURCE_ORDER:
        try:
            source = sources[source_id]
            replay = source["source_universe_replay"]
            universe = {
                "source_id": source_id,
                "snapshot": _source_snapshot(source_id, source),
                "schema": replay["schema"],
                "universe_id": replay["universe_id"],
                "universe_definition_id": replay["universe_definition_id"],
                "source_item_count": replay["source_item_count"],
                "source_record_count": replay["source_record_count"],
                "universe_enumeration_complete": replay[
                    "universe_enumeration_complete"],
                "independent_replay_complete": replay[
                    "independent_replay_complete"],
            }
        except (KeyError, TypeError) as exc:
            raise ThreeDatabaseReferencePolicyRejected(
                source_id + " registry universe binding is incomplete") from exc
        if (
                universe["schema"] != "source-local-universe@v1" or
                universe["source_record_count"] != _SOURCE_COUNTS[source_id] or
                universe["universe_enumeration_complete"] is not True or
                universe["independent_replay_complete"] is not True):
            raise ThreeDatabaseReferencePolicyRejected(
                source_id + " registry universe binding is stale")
        universes.append(universe)
    return {
        "schema": registry["schema"],
        "external_database_membership_sources": list(_SOURCE_ORDER),
        "universes": universes,
    }


def _decode_package(container, expected, label):
    if not isinstance(container, dict) or set(container) != set(expected) | {
            "payload"}:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " encoded record-ID package shape changed")
    if {key: container[key] for key in expected} != expected:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " encoded record-ID package metadata changed")
    payload = container["payload"]
    if not isinstance(payload, str) or not payload:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " encoded record-ID payload is absent")
    try:
        compressed = base64.b64decode(payload, validate=True)
    except (ValueError, TypeError) as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record-ID payload is not strict base64") from exc
    if base64.b64encode(compressed).decode("ascii") != payload:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record-ID base64 is not canonical")
    if (
            len(compressed) != expected["compressed_byte_count"] or
            _sha256(compressed) != expected["compressed_sha256"]):
        raise ThreeDatabaseReferencePolicyRejected(
            label + " compressed record-ID bytes changed")

    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(
            compressed, expected["uncompressed_byte_count"] + 1)
        if decoder.unconsumed_tail:
            raise ThreeDatabaseReferencePolicyRejected(
                label + " record-ID expansion exceeds its exact byte count")
        raw += decoder.flush()
    except zlib.error as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record-ID payload is not valid zlib") from exc
    if (
            not decoder.eof or decoder.unused_data or
            len(raw) != expected["uncompressed_byte_count"] or
            _sha256(raw) != expected["uncompressed_sha256"]):
        raise ThreeDatabaseReferencePolicyRejected(
            label + " expanded record-ID bytes changed")
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record-ID expansion is not UTF-8") from exc
    if not text.endswith("\n") or "\r" in text or "\x00" in text:
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record-ID line encoding is not canonical")
    record_ids = text[:-1].split("\n")
    if (
            len(record_ids) != expected["record_count"] or
            any(not value or value != value.strip() for value in record_ids) or
            len(record_ids) != len(set(record_ids))):
        raise ThreeDatabaseReferencePolicyRejected(
            label + " record IDs are empty, duplicated, or miscounted")
    return record_ids


def _channel(record_id):
    if _AW_AGGREGATE.fullmatch(record_id):
        return "anyonwiki", "aggregate_categorification"
    if _AW_BASED_RING.fullmatch(record_id):
        return "anyonwiki", "based_ring"
    if _AW_LISTED.fullmatch(record_id):
        return "anyonwiki", "listed_categorification"
    if _AW_MODULAR.fullmatch(record_id):
        return "anyonwiki", "modular_data"
    if _GHY_LISTED.fullmatch(record_id):
        return "gannon_hoehn", "legacy_listed_mtc"
    if _KAC_QUERY.fullmatch(record_id):
        return "kac", "finite_kac_query"
    raise ThreeDatabaseReferencePolicyRejected(
        "record ID does not match one exact source-specific channel")


def _validate_membership_order(record_ids):
    offset = 0
    for source_id in _SOURCE_ORDER:
        count = _SOURCE_COUNTS[source_id]
        segment = record_ids[offset:offset + count]
        if len(segment) != count or segment != sorted(segment):
            raise ThreeDatabaseReferencePolicyRejected(
                source_id + " record IDs are incomplete or not ordered")
        if any(_channel(record_id)[0] != source_id for record_id in segment):
            raise ThreeDatabaseReferencePolicyRejected(
                source_id + " record-ID segment contains another source")
        offset += count
    if offset != len(record_ids):
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database record-ID sequence has an extra segment")


def _selector_sets(document, membership_ids, declared):
    containers = document["body"]["selector_sets"]
    templates = declared["selector_sets"]
    if set(containers) != set(templates):
        raise ThreeDatabaseReferencePolicyRejected(
            "policy selector-set names changed")
    membership = set(membership_ids)
    decoded = {}
    for name, template in templates.items():
        expected = {key: value for key, value in template.items() if key != "payload"}
        values = _decode_package(containers[name], expected, name)
        if values != sorted(values) or any(value not in membership for value in values):
            raise ThreeDatabaseReferencePolicyRejected(
                name + " is not an ordered subset of external record IDs")
        decoded[name] = set(values)
    if any(_channel(value) != ("anyonwiki", "based_ring")
           for value in decoded["anyonwiki_fc_positive_record_ids"]):
        raise ThreeDatabaseReferencePolicyRejected(
            "AnyonWiki FC-positive selector contains another channel")
    if any(_channel(value) != ("gannon_hoehn", "legacy_listed_mtc")
           for value in decoded["ghy_no_exact_comparison_record_ids"]):
        raise ThreeDatabaseReferencePolicyRejected(
            "GHY unavailable selector contains another channel")
    if any(_channel(value) != ("kac", "finite_kac_query")
           for value in decoded["kac_full_n_record_ids"]):
        raise ThreeDatabaseReferencePolicyRejected(
            "Kac full-N selector contains another channel")
    return decoded


def _assignment(record_id, selectors):
    source_id, channel = _channel(record_id)
    if source_id == "anyonwiki":
        capability = "EXACT_RANK_AND_N_NECESSARY_ONLY"
        if channel in {
                "listed_categorification", "aggregate_categorification"}:
            role = "CATEGORY_REFERENCE_OCCURRENCE"
            applicability = "REQUIRED"
        elif (
                channel == "based_ring" and record_id in
                selectors["anyonwiki_fc_positive_record_ids"]):
            role = "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE"
            applicability = "REQUIRED"
        else:
            role = "NONCATEGORY_ASSOCIATED_RECORD"
            applicability = "NOT_APPLICABLE"
    elif source_id == "gannon_hoehn":
        role = "CATEGORY_REFERENCE_OCCURRENCE"
        applicability = "REQUIRED"
        capability = (
            "NO_EXACT_COMPARISON"
            if record_id in selectors["ghy_no_exact_comparison_record_ids"]
            else "EXACT_RANK_NECESSARY_ONLY")
    else:
        role = "UNRESOLVED_REFERENCE_ROLE"
        applicability = "UNRESOLVED_BLOCKING"
        capability = (
            "EXACT_RANK_AND_N_NECESSARY_ONLY"
            if record_id in selectors["kac_full_n_record_ids"]
            else "EXACT_RANK_NECESSARY_ONLY")
    return {
        "source_id": source_id,
        "record_id": record_id,
        "channel": channel,
        "reference_role": role,
        "novelty_applicability": applicability,
        "comparison_capability": capability,
    }


def _replay_assignments(document, declared):
    expansion = document["body"]["record_id_expansion"]
    if expansion.get("source_order") != list(_SOURCE_ORDER):
        raise ThreeDatabaseReferencePolicyRejected(
            "record-ID expansion source order changed")
    package = {key: value for key, value in expansion.items()
               if key != "source_order"}
    template = declared["record_id_expansion"]
    expected = {key: value for key, value in template.items()
                if key not in {"payload", "source_order"}}
    record_ids = _decode_package(package, expected, "three-database membership")
    _validate_membership_order(record_ids)
    selectors = _selector_sets(document, record_ids, declared)
    return [_assignment(record_id, selectors) for record_id in record_ids]


def _counter(assignments, key):
    return dict(sorted(Counter(row[key] for row in assignments).items()))


def _replayed_summary(assignments):
    applicability = _counter(assignments, "novelty_applicability")
    return {
        "source_record_counts": _counter(assignments, "source_id"),
        "channel_record_counts": _counter(assignments, "channel"),
        "reference_role_counts": _counter(assignments, "reference_role"),
        "novelty_applicability_counts": applicability,
        "comparison_capability_counts": _counter(
            assignments, "comparison_capability"),
        "gate_relevant_or_blocking_record_count": (
            applicability["REQUIRED"] +
            applicability["UNRESOLVED_BLOCKING"]),
        "exact_presentation_record_count": 0,
        "twist_verdict_enabled_record_count": 0,
        "central_charge_verdict_enabled_record_count": 0,
        "external_union_record_count": len(assignments),
        "assignment_projection_sha256": _sha256(
            CI.canonical_bytes(assignments)),
        "every_external_record_id_accounted_exactly_once": (
            len(assignments) == len({row["record_id"] for row in assignments})),
    }


def _validate_native_semantics(bindings):
    expected_files = (
        ("anyonwiki",
         "sources/anyonwiki_native_claim_semantics_v1_candidate.json"),
        ("gannon_hoehn",
         "sources/ghy_legacy_native_claim_semantics_v1_candidate.json"),
        ("kac", "sources/kac_native_claim_semantics_v1_candidate.json"),
    )
    expected = []
    documents = {}
    for source_id, relative in expected_files:
        reference, document = _json_reference(relative, source_id)
        expected.append(reference)
        documents[source_id] = document
    if bindings != expected:
        raise ThreeDatabaseReferencePolicyRejected(
            "native-semantics content bindings changed")

    anyonwiki = documents["anyonwiki"]
    tokens = anyonwiki["ring_categorifiability_status_table"]
    aggregate = anyonwiki["aggregate_archive_categories"]
    modular = anyonwiki["fusion_ring_s_t_rows"]
    if not (
            tokens["tokens"] == {
                "positive_t": "T", "negative_f": "F", "blank": ""} and
            tokens["nonblank_token_semantics"]["T"] ==
                "SOURCE_POSITIVE_EXISTENTIAL_AT_LEAST_ONE" and
            tokens["nonblank_token_semantics"]["F"] ==
                "SOURCE_NEGATIVE_BOOLEAN_ASSERTION_NO_THEOREM_AUTHORITY" and
            tokens["blank_semantics"] == "SOURCE_FIELD_ABSENT_NOT_FALSE" and
            anyonwiki["listed_category_table"][
                "row_existence_assertion_profile"] ==
                "fusion-category-existence-assertion@v1-candidate" and
            aggregate["subject_level"] ==
                "aggregate-fusion-category-source-occurrence@v1-candidate" and
            aggregate["category_identity_implied"] is False and
            modular["category_existence_implied"] is False and
            modular["category_identity_implied"] is False):
        raise ThreeDatabaseReferencePolicyRejected(
            "AnyonWiki native role semantics changed")

    ghy = documents["gannon_hoehn"]
    if not (
            ghy["subject_level"] ==
                "ghy-listed-mtc-source-occurrence@v1-candidate" and
            ghy["field_semantics"]["legacy_listed_mtc_record"][
                "scientific_quantity"] ==
                "source_listed_mtc_record_occurrence"):
        raise ThreeDatabaseReferencePolicyRejected(
            "GHY listed-MTC role semantics changed")

    kac = documents["kac"]
    if not (
            kac["source_scope"]["query_family_source_value"] ==
                "single_factor_affine_wzw" and
            kac["source_scope"][
                "query_family_classification_authority"] is False and
            kac["authority_boundaries"][
                "category_classification_authority"] is False):
        raise ThreeDatabaseReferencePolicyRejected(
            "Kac unresolved category-role boundary changed")


def _validate_bindings(bindings, declared):
    if not isinstance(bindings, dict) or set(bindings) != {
            "source_registry", "native_semantics", "union_selector",
            "ghy_validation_support_annex"}:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy bindings changed")

    registry_binding = bindings["source_registry"]
    if not isinstance(registry_binding, dict) or set(registry_binding) != {
            "path", "projection", "projection_sha256"}:
        raise ThreeDatabaseReferencePolicyRejected(
            "source-registry policy binding shape changed")
    if registry_binding["path"] != "sources/manifest.json":
        raise ThreeDatabaseReferencePolicyRejected(
            "source-registry policy binding path changed")
    registry_raw = _read_repo_file(registry_binding["path"])
    registry = _load_json_bytes(registry_raw, "source registry")
    projection = _registry_projection(registry)
    if (
            registry_binding["projection"] != projection or
            registry_binding["projection_sha256"] !=
                _sha256(CI.canonical_bytes(projection))):
        raise ThreeDatabaseReferencePolicyRejected(
            "source-registry universe projection changed")

    _validate_native_semantics(bindings["native_semantics"])

    # Completed policy metadata identifies the producing selector, not today's
    # implementation. Actual membership and every assignment are checked below;
    # a current-code digest lock would invalidate unchanged completed evidence.
    expected_selector = declared["bindings"]["union_selector"]
    if bindings["union_selector"] != expected_selector or (
            tuple(UNION.MEMBERSHIP_SOURCES) != _SOURCE_ORDER):
        raise ThreeDatabaseReferencePolicyRejected(
            "external-record union-selector binding changed")

    annex_relative = (
        "sources/ghy_current_support_adapter_contract_v1_candidate.json")
    annex_raw = _read_repo_file(annex_relative)
    annex = _load_json_bytes(annex_raw, "GHY validation-support annex")
    expected_annex = {
        "path": annex_relative,
        "byte_length": len(annex_raw),
        "sha256": _sha256(annex_raw),
        "schema": annex["schema"],
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "profile_count": 657,
        "external_union_member": False,
    }
    if bindings["ghy_validation_support_annex"] != expected_annex or not (
            annex.get("annex_role") == "VALIDATION_SUPPORT_ANNEX" and
            annex.get("claim_boundaries", {}).get(
                "external_union_membership_authority") is False):
        raise ThreeDatabaseReferencePolicyRejected(
            "GHY validation-support annex boundary changed")


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)



def _declared_policy():
    """Read existing checked-in policy configuration, not an input candidate.

    It is trusted repository data like the old literal configuration in this
    module, not proof that external assertions are true. Full assignment and
    source-semantic checks remain. No data identity is reminted by a refactor.
    """
    with open(POLICY_PATH, "rb") as handle:
        document = _load_json_bytes(handle.read(), "declared reference policy")
    jsonschema.Draft202012Validator(_load_schema()).validate(document)
    if document["policy_id"] != _policy_id(document["body"]):
        raise ThreeDatabaseReferencePolicyRejected("declared policy identity changed")
    return document


def validate_policy(document):
    """Return a validated policy and its complete 3,848-record assignment list."""
    exact = _copy_exact(document)
    try:
        jsonschema.Draft202012Validator(_load_schema()).validate(exact)
    except jsonschema.ValidationError as exc:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy schema validation failed") from exc
    body = exact["body"]
    declared = _declared_policy()["body"]
    if body["authority"] != AUTHORITY:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy authority changed")
    if exact["policy_id"] != _policy_id(body):
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy identity changed")
    if body["scope"] != declared["scope"]:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy scope changed")
    if body["claim_boundaries"] != declared["claim_boundaries"]:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database policy claim boundaries changed")
    if body["rules"] != declared["rules"]:
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database role or comparison rules changed")
    _validate_bindings(body["bindings"], declared)
    assignments = _replay_assignments(exact, declared)
    replayed_summary = _replayed_summary(assignments)
    if (
            replayed_summary != declared["summary"] or
            body["summary"] != replayed_summary):
        raise ThreeDatabaseReferencePolicyRejected(
            "three-database assignment summary changed")
    return exact, assignments


def read_policy(path=POLICY_PATH):
    """Read the policy and derive every role/capability once, without a code lock."""
    with open(path, "rb") as handle:
        document = _load_json_bytes(
            handle.read(), "three-database category-reference policy")
    return validate_policy(document)


ACTION_KEYS = (
    "exact_rank_mismatch_terminal_eligible_occurrence_ordinals",
    "complete_unit_fixing_n_fibre_required_occurrence_ordinals",
    "compatible_rank_fibre_unresolved_occurrence_ordinals",
    "reference_exact_rank_unavailable_occurrence_ordinals",
    "no_exact_comparison_unresolved_occurrence_ordinals",
    "kac_reference_role_unresolved_occurrence_ordinals",
    "noncategory_not_applicable_occurrence_ordinals",
)


def _comparison_action(row, rank):
    if row["reference_role"] == "UNRESOLVED_REFERENCE_ROLE":
        return ACTION_KEYS[5]
    if row["novelty_applicability"] == "NOT_APPLICABLE":
        return ACTION_KEYS[6]
    if row["comparison_capability"] == "NO_EXACT_COMPARISON":
        return ACTION_KEYS[4]
    if row["exact_rank"] is None:
        return ACTION_KEYS[3]
    if row["exact_rank"] != rank:
        return ACTION_KEYS[0]
    return ACTION_KEYS[1 if row["reference_subject"] is not None else 2]


def prepare_reference_inputs(universe_paths, candidate_ranks):
    """Derive all rank/N comparison inputs directly from the pinned universes.

    The policy owns source roles; source_universe owns complete record and
    invariant validation. This query needs no intermediate scope report,
    reminted evidence or current implementation binding. No rank/N agreement
    proves category validity, equivalence, novelty or external correctness.
    """
    ranks = tuple(candidate_ranks)
    if any(type(rank) is not int or rank < 1 for rank in ranks):
        raise ValueError("candidate ranks must be positive integers")
    policy, assignments = read_policy()
    registry = _load_json_bytes(_read_repo_file("sources/manifest.json"), "source registry")
    bindings = {row["source_id"]: row for row in
                policy["body"]["bindings"]["source_registry"]["projection"]["universes"]}
    records, universes = {}, {}
    for path in universe_paths:
        root = os.path.dirname(os.path.abspath(path))
        universe = SOURCE.load_source_universe(path, artifact_root=root, source_registry=registry)
        body = universe["body"]
        source = body["source_id"]
        if source not in bindings or source in universes:
            raise ValueError("reference sources are duplicated or outside the declared policy")
        binding = bindings[source]
        if (universe["universe_id"] != binding["universe_id"] or
                universe["schema"] != binding["schema"] or
                body["universe_definition_id"] != binding["universe_definition_id"] or
                any(body["enumeration"][key] != binding[key]
                    for key in ("source_item_count", "source_record_count"))):
            raise ValueError("reference universe differs from the pinned policy")
        expected = [row["record_id"] for row in assignments if row["source_id"] == source]
        if [row["record_id"] for row in body["records"]] != expected:
            raise ValueError("reference policy and complete source membership disagree")
        universes[source] = universe["universe_id"]
        records.update({(source,row["record_id"]): (root,row) for row in body["records"]})
    if set(universes) != set(bindings):
        raise ValueError("reference inputs require every declared source")

    rows, artifact_count = [], 0
    for ordinal, assignment in enumerate(assignments):
        source, record_id = assignment["source_id"], assignment["record_id"]
        root, record = records[source,record_id]
        available = [mapping for mapping in record["comparison_mappings"]
                     if mapping["mapping_kind"] == "exact_necessary_invariants"
                     and mapping["state"] == "AVAILABLE"]
        if len(available) > 1:
            raise ValueError("reference exact-invariant mapping is ambiguous")
        # The complete universe read has checked the profile and record join.
        # Reopen its bound bytes, without repeating schema/mathematical checks.
        profile = (SOURCE.read_bound_artifact(root, available[0]["artifact"], "reference invariants")
                   if available else None)
        invariant = profile["body"]["invariants"] if profile else {}
        fusion = invariant.get("fusion_tensor")
        capability = assignment["comparison_capability"]
        if ((capability == "NO_EXACT_COMPARISON" and profile is not None) or
                (capability == "EXACT_RANK_AND_N_NECESSARY_ONLY" and fusion is None) or
                (capability == "EXACT_RANK_NECESSARY_ONLY" and
                 (fusion is not None or (source == "gannon_hoehn" and profile is None)))):
            raise ValueError("reference exact evidence disagrees with its source-native capability")
        subject = None if fusion is None else {
            "labels": fusion["labels"], "unit": fusion["unit"],
            "N": fusion["coefficients"],
            "zero_coefficients_implicit": fusion["zero_coefficients_implicit"],
        }
        rows.append({
            "occurrence_ordinal": ordinal, "source_id": source, "record_id": record_id,
            **{key: assignment[key] for key in (
                "reference_role", "novelty_applicability", "comparison_capability")},
            "exact_rank": invariant.get("rank"),
            "fusion_tensor_state": "COMPLETE_SOURCE_COORDINATE_N" if fusion else "UNAVAILABLE",
            "invariant_profile_id": profile["profile_id"] if profile else None,
            "reference_subject": subject,
            "reference_subject_sha256": _sha256(CI.canonical_bytes(subject)) if subject else None,
        })
        artifact_count += profile is not None
    actions = {}
    for rank in sorted(set(ranks)):
        buckets = {key: [] for key in ACTION_KEYS}
        for row in rows:
            buckets[_comparison_action(row, rank)].append(row["occurrence_ordinal"])
        actions[rank] = {key: tuple(values) for key,values in buckets.items()}
    return {
        "policy_id": policy["policy_id"],
        "source_universes": [{"source_id": source, "universe_id": universes[source]}
                             for source in _SOURCE_ORDER],
        "occurrence_count": len(rows), "rows": rows,
        "artifact_reopen_count": artifact_count, "actions_by_rank": actions,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare complete pinned rank/N reference inputs")
    parser.add_argument("universe", nargs=3)
    parser.add_argument("--candidate-rank", type=int, nargs="+", required=True)
    args = parser.parse_args()
    print(json.dumps(prepare_reference_inputs(args.universe, args.candidate_rank), sort_keys=True))
