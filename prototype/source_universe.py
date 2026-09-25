"""Lossless source-local universe and exact necessary-invariant contracts.

This module separates three propositions that older novelty inventory drafts
conflated:

* every raw item in one pinned source snapshot was accounted for exactly once;
* source-local records and their kinds were preserved before entity resolution;
* a particular raw-record-to-exact-comparison mapping was authenticated.

The document validated here is still an untrusted proposal.  A source-specific
registered replayer must rescan the pinned source and authenticate mappings
before a novelty or genesis consumer may claim completeness.  In particular,
validation of this envelope does not prove any external record correct, does
not deduplicate records, and grants no product-writer authority.
"""

import argparse
import base64
from collections import Counter
from fractions import Fraction
import hashlib
import json
import os
import posixpath
import unicodedata
import zipfile
import zlib

import jsonschema

from autotqft.evidence import category_contract as DBS
from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as FILES


UNIVERSE_SCHEMA = "source-local-universe@v1"
INVARIANT_SCHEMA = "exact-reference-invariants@v1"
UNIVERSE_AUTHORITY = (
    "untrusted_lossless_source_local_universe_proposal_no_completeness_"
    "no_mapping_no_writer_authority")
INVARIANT_AUTHORITY = (
    "validation_derived_exact_necessary_invariants_no_equivalence_"
    "no_source_rewrite")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
UNIVERSE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "source_local_universe_v1.schema.json")
INVARIANT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "exact_reference_invariants_v1.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")

_SOURCE_IDS = ("own_canon", "anyonwiki", "gannon_hoehn", "kac")
_EXTERNAL_IDS = set(_SOURCE_IDS) - {"own_canon"}
_INVARIANT_ORDER = (
    "rank",
    "fusion_tensor",
    "twist_exponents_mod_1_multiset",
    "central_charge_mod_8",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _hash_id(prefix, body):
    digest = hashlib.sha256(
        b"autoTQFT\0" + prefix.encode("ascii") + b"\0" +
        _canonical_bytes(body)).hexdigest()
    return prefix.replace("@v1", "") + "-sha256:" + digest


def _schema(path):
    return json.load(open(path, encoding="utf-8"))


def _load_json(path, label):
    raw = open(path, "rb").read()
    return CI.loads_source_json(
        raw, label, allow_float=False), raw


def _seal(schema_name, body):
    return {
        "schema": schema_name,
        {
            UNIVERSE_SCHEMA: "universe_id",
            INVARIANT_SCHEMA: "profile_id",
        }[schema_name]: _hash_id(schema_name, body),
        "body": body,
    }


def _canonical_fraction(value, *, modulus, label):
    try:
        q = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("%s is not a rational" % label) from exc
    canonical = "%d/%d" % (q.numerator, q.denominator)
    if value != canonical:
        raise ValueError("%s is not in canonical reduced form" % label)
    if q < 0 or q >= modulus:
        raise ValueError("%s is outside [0,%s)" % (label, modulus))
    return q


def validate_exact_reference_invariants(document):
    """Validate a content-bound exact necessary-invariant profile.

    The profile can prove a candidate distinct when one of its exact necessary
    invariants differs.  It cannot prove equivalence, source correctness, or
    that a validation-derived value was asserted by the source.
    """
    CI.reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(INVARIANT_SCHEMA_PATH)).validate(document)
    body = document["body"]
    if body["authority"] != INVARIANT_AUTHORITY:
        raise ValueError("exact-reference invariant authority is stale")
    if document["profile_id"] != _hash_id(INVARIANT_SCHEMA, body):
        raise ValueError("exact-reference invariant identity is stale")

    invariants = body["invariants"]
    present = [name for name in _INVARIANT_ORDER if name in invariants]
    if invariants["exact_comparison_fields"] != present:
        raise ValueError(
            "exact_comparison_fields must exactly list present invariants in "
            "canonical order")
    provenance = invariants["field_provenance"]
    if [entry["field"] for entry in provenance] != present:
        raise ValueError(
            "field_provenance must cover present invariants in canonical "
            "order")
    rank = invariants["rank"]

    fusion = invariants.get("fusion_tensor")
    if fusion is not None:
        labels = fusion["labels"]
        if len(labels) != rank or fusion["unit"] not in labels:
            raise ValueError("fusion tensor labels/unit do not match rank")
        index = {label: i for i, label in enumerate(labels)}
        keys = []
        for a, b, c, _n in fusion["coefficients"]:
            if any(label not in index for label in (a, b, c)):
                raise ValueError("fusion coefficient uses an unknown label")
            keys.append((index[a], index[b], index[c]))
        if len(keys) != len(set(keys)):
            raise ValueError("fusion tensor contains duplicate coordinates")
        if keys != sorted(keys):
            raise ValueError("fusion coefficients are not canonically ordered")

    twists = invariants.get("twist_exponents_mod_1_multiset")
    if twists is not None:
        if len(twists) != rank:
            raise ValueError("twist multiset cardinality does not equal rank")
        values = [
            _canonical_fraction(
                value, modulus=1,
                label="twist_exponents_mod_1_multiset[%d]" % i)
            for i, value in enumerate(twists)
        ]
        if values != sorted(values):
            raise ValueError("twist exponent multiset is not sorted")

    if "central_charge_mod_8" in invariants:
        _canonical_fraction(
            invariants["central_charge_mod_8"], modulus=8,
            label="central_charge_mod_8")
    return document


def seal_exact_reference_invariants(body):
    document = _seal(INVARIANT_SCHEMA, body)
    validate_exact_reference_invariants(document)
    return document


def _portable_relative(path, label):
    if (
            not isinstance(path, str) or not path or
            os.path.isabs(path) or "\\" in path or
            path != unicodedata.normalize("NFC", path) or
            posixpath.normpath(path) != path or
            any(part in ("", ".", "..") for part in path.split("/"))):
        raise ValueError("%s is not a normalized portable relative path" % label)
    return path


def _read_artifact(root, relative):
    relative = _portable_relative(relative, "comparison artifact file")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root_real, resolved]) != root_real or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("comparison artifact is absent or escapes its root")
    return open(resolved, "rb").read()


def comparison_artifact(relative, document, artifacts):
    """Encode one derived value in memory using the retained byte contract."""
    _portable_relative(relative, "comparison artifact file")
    raw = (json.dumps(document, indent=1, sort_keys=True) + "\n").encode("utf-8")
    if relative in artifacts:
        raise ValueError("duplicate comparison artifact path")
    artifacts[relative] = raw
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": document["schema"],
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def save_source_universe(path, document, artifacts, *, artifact_root):
    """Persist checked generate() outputs explicitly, without overwriting data."""
    outputs = [(os.path.join(artifact_root, _portable_relative(
                    relative, "comparison artifact file")), raw)
               for relative, raw in artifacts.items()]
    encoded = (json.dumps(document, indent=1, sort_keys=True) + "\n").encode("utf-8")
    outputs.append((path, encoded))
    for output, raw in outputs:
        direct, _resolved = FILES.resolve_output_path(output, REPO, "source extraction")
        os.makedirs(os.path.dirname(direct), exist_ok=True)
        FILES.write_bytes_new(direct, raw)


def source_snapshot_from_registry(source_id, source_registry):
    if source_id not in _EXTERNAL_IDS:
        raise ValueError("own-canon snapshot is release-manifest specific")
    if source_registry.get("schema") != "sources-manifest@v3":
        raise ValueError("source registry schema is stale")
    source = source_registry["sources"][source_id]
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


def _assert_acyclic(records):
    parents = {
        record["record_id"]: record["parent_record_ids"]
        for record in records
    }
    visiting = set()
    visited = set()

    def visit(record_id):
        if record_id in visiting:
            raise ValueError("source-record parent graph contains a cycle")
        if record_id in visited:
            return
        visiting.add(record_id)
        for parent in parents[record_id]:
            visit(parent)
        visiting.remove(record_id)
        visited.add(record_id)

    for record_id in parents:
        visit(record_id)


def validate_source_inventory(document, *, source_registry=None):
    """Check occurrence accounting without consuming derived comparisons.

    This checks the declared envelope, not the truth of source extraction.
    Source-only adapters independently bind their selected raw occurrences.
    """
    CI.reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(UNIVERSE_SCHEMA_PATH)).validate(document)
    body = document["body"]
    if body["authority"] != UNIVERSE_AUTHORITY:
        raise ValueError("source-local universe authority is stale")
    if document["universe_id"] != _hash_id(UNIVERSE_SCHEMA, body):
        raise ValueError("source-local universe identity is stale")

    source_id = body["source_id"]
    expected_role = (
        "own_canon" if source_id == "own_canon" else "external_source")
    if body["universe_role"] != expected_role:
        raise ValueError("source-local universe role is inconsistent")
    if source_registry is not None and source_id in _EXTERNAL_IDS:
        expected = source_snapshot_from_registry(source_id, source_registry)
        if body["snapshot"] != expected:
            raise ValueError("source-local universe snapshot is not pinned")

    items = body["source_items"]
    records = body["records"]
    enumeration = body["enumeration"]
    if enumeration["source_item_count"] != len(items):
        raise ValueError("source item count is stale")
    if enumeration["source_record_count"] != len(records):
        raise ValueError("source record count is stale")

    item_ids = [item["item_id"] for item in items]
    record_ids = [record["record_id"] for record in records]
    if len(item_ids) != len(set(item_ids)):
        raise ValueError("source-local universe contains duplicate item IDs")
    if len(record_ids) != len(set(record_ids)):
        raise ValueError("source-local universe contains duplicate record IDs")
    if record_ids != sorted(record_ids):
        raise ValueError("source-local records are not canonically ordered")
    item_by_id = {item["item_id"]: item for item in items}
    record_by_id = {record["record_id"]: record for record in records}

    paths = []
    for item in items:
        paths.append(_portable_relative(
            item["relative_path"], "source item relative_path"))
        if item["record_ids"] != sorted(item["record_ids"]):
            raise ValueError("source item record IDs are not canonically ordered")
        if not set(item["record_ids"]).issubset(record_by_id):
            raise ValueError("source item references an unknown record")
        if item["classification"] in {
                "source_auxiliary", "unresolved_source_item"} and item["record_ids"]:
            raise ValueError("non-record source item cannot reference records")
        if item["classification"] == "record_payload" and not item["record_ids"]:
            raise ValueError("record payload is not attached to a source record")
    if paths != sorted(paths) or len(paths) != len(set(paths)):
        raise ValueError(
            "source items must have unique canonically ordered relative paths")
    unresolved = sum(
        item["classification"] == "unresolved_source_item" for item in items)
    if enumeration["unresolved_source_item_count"] != unresolved:
        raise ValueError("unresolved source-item count is stale")
    unresolved_records = sum(
        record["parse_state"] in {
            "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
        for record in records)
    if enumeration["unresolved_source_record_count"] != unresolved_records:
        raise ValueError("unresolved source-record count is stale")

    mapping_ids = []
    reverse = {item_id: [] for item_id in item_by_id}
    for record in records:
        record_id = record["record_id"]
        if record["raw_item_ids"] != sorted(record["raw_item_ids"]):
            raise ValueError("raw item IDs are not canonically ordered")
        if record["parent_record_ids"] != sorted(record["parent_record_ids"]):
            raise ValueError("parent record IDs are not canonically ordered")
        if not set(record["raw_item_ids"]).issubset(item_by_id):
            raise ValueError("source record references an unknown raw item")
        identity_assertions = record["source_identity_assertions"]
        assertion_keys = [
            (assertion["raw_item_id"], assertion["field"], assertion["value"])
            for assertion in identity_assertions
        ]
        if assertion_keys != sorted(assertion_keys):
            raise ValueError(
                "source identity assertions are not canonically ordered")
        if len(assertion_keys) != len(set(assertion_keys)):
            raise ValueError("source identity assertions are duplicated")
        if not all(
                assertion["raw_item_id"] in record["raw_item_ids"]
                for assertion in identity_assertions):
            raise ValueError(
                "source identity assertion is not bound to its raw item")
        diagnostics = record["source_diagnostics"]
        diagnostic_keys = [
            (diagnostic["code"], tuple(diagnostic["raw_item_ids"]))
            for diagnostic in diagnostics
        ]
        if diagnostic_keys != sorted(diagnostic_keys):
            raise ValueError("source diagnostics are not canonically ordered")
        if len(diagnostic_keys) != len(set(diagnostic_keys)):
            raise ValueError("source diagnostics are duplicated")
        if not all(
                diagnostic["raw_item_ids"] == sorted(
                    diagnostic["raw_item_ids"]) and
                set(diagnostic["raw_item_ids"]).issubset(
                    record["raw_item_ids"])
                for diagnostic in diagnostics):
            raise ValueError("source diagnostic is not bound to its raw items")
        if record["parse_state"] in {
                "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"} and not diagnostics:
            raise ValueError("unresolved source record lacks a diagnostic")
        if not set(record["parent_record_ids"]).issubset(record_by_id):
            raise ValueError("source record references an unknown parent")
        if record_id in record["parent_record_ids"]:
            raise ValueError("source record cannot parent itself")
        if source_id == "own_canon":
            if record["parse_state"] != "OWN_CANON_PRESENT":
                raise ValueError("own-canon record has an external parse state")
        elif record["parse_state"] == "OWN_CANON_PRESENT":
            raise ValueError("external record has an own-canon parse state")
        for item_id in record["raw_item_ids"]:
            reverse[item_id].append(record_id)

        mappings = record["comparison_mappings"]
        ids = [mapping["mapping_id"] for mapping in mappings]
        if ids != sorted(ids) or len(ids) != len(set(ids)):
            raise ValueError("record mapping IDs are not unique and ordered")
        mapping_ids.extend(ids)
        for mapping in mappings:
            if mapping["state"] != "AVAILABLE":
                continue
            if record["parse_state"] not in {
                    "SOURCE_PRESENT_PARSED", "OWN_CANON_PRESENT"}:
                raise ValueError(
                    "unresolved source parse exposes an exact comparison mapping")
            artifact = mapping["artifact"]
            expected_layer = (
                "own_canon" if source_id == "own_canon" else
                "validation_derived")
            if artifact["artifact_layer"] != expected_layer:
                raise ValueError("comparison mapping changed provenance layer")
            _portable_relative(artifact["file"], "comparison artifact file")
            if mapping["mapping_kind"] == "exact_presentation":
                if artifact["schema"] != "spec@v3":
                    raise ValueError("exact presentation mapping is not spec@v3")
            elif artifact["schema"] != INVARIANT_SCHEMA:
                raise ValueError("necessary-invariant mapping has the wrong schema")

    if len(mapping_ids) != len(set(mapping_ids)):
        raise ValueError("mapping IDs are not source-universe unique")
    for item_id, attached in reverse.items():
        if sorted(attached) != item_by_id[item_id]["record_ids"]:
            raise ValueError(
                "source item and source record membership disagree")
    _assert_acyclic(records)
    return document


def _comparison_values(document, read_bytes):
    comparisons = {}
    for record in document["body"]["records"]:
        for mapping in record["comparison_mappings"]:
            if mapping["state"] != "AVAILABLE":
                continue
            binding = mapping["artifact"]
            raw = read_bytes(binding["file"])
            if (len(raw) != binding["byte_length"] or
                    hashlib.sha256(raw).hexdigest() != binding["sha256"]):
                raise ValueError("source comparison mapping binding is stale")
            comparison = CI.loads_source_json(
                raw, "source comparison mapping", allow_float=False)
            if comparison.get("schema") != binding["schema"]:
                raise ValueError("source comparison mapping schema binding is stale")
            if mapping["mapping_kind"] == "exact_presentation":
                DBS.validate_spec_v3(comparison)
            else:
                validate_exact_reference_invariants(comparison)
                body = comparison["body"]
                if (body["source_id"] != document["body"]["source_id"] or
                        body["source_record_id"] != record["record_id"] or
                        body["mapping_id"] != mapping["mapping_id"]):
                    raise ValueError("necessary-invariant mapping is bound to another record")
            comparisons[mapping["mapping_id"]] = comparison
    return comparisons


def validate_source_universe(document, *, artifact_root, source_registry=None):
    """Check the envelope and decode each required comparison exactly once."""
    validate_source_inventory(document, source_registry=source_registry)
    return document, _comparison_values(
        document, lambda relative: _read_artifact(artifact_root, relative))


def seal_source_universe(body, *, artifacts, source_registry=None):
    document = _seal(UNIVERSE_SCHEMA, body)
    validate_source_inventory(document, source_registry=source_registry)
    _comparison_values(document, artifacts.__getitem__)
    return document


def load_source_universe(path, *, artifact_root=None, source_registry=None):
    """Read once; return the complete checked envelope and mapping values."""
    document, _raw = _load_json(path, "source-local universe")
    return validate_source_universe(
        document,
        artifact_root=artifact_root or os.path.dirname(os.path.abspath(path)),
        source_registry=source_registry)


ACTION_KEYS = (
    "exact_rank_mismatch_terminal_eligible_occurrence_ordinals",
    "complete_unit_fixing_n_fibre_required_occurrence_ordinals",
    "compatible_rank_fibre_unresolved_occurrence_ordinals",
    "reference_exact_rank_unavailable_occurrence_ordinals",
    "no_exact_comparison_unresolved_occurrence_ordinals",
    "kac_reference_role_unresolved_occurrence_ordinals",
    "noncategory_not_applicable_occurrence_ordinals",
)


def _fc_reference_ids(universe):
    """The retained source FC assertions missing from the universe's fields.

    This is scientific configuration, not a policy submission or proof of
    categorifiability. Keep its source binding, not its redundant membership,
    summary, prose hashes or retired producer metadata.
    """
    declaration, _ = _load_json(os.path.join(REPO, "sources",
        "three_database_category_reference_policy_v1_candidate.json"), "source FC assertions")
    body = declaration["body"]
    binding = next(row for row in body["bindings"]["source_registry"]["projection"]["universes"]
                   if row["source_id"] == "anyonwiki")
    if universe["universe_id"] != binding["universe_id"]:
        raise ValueError("source FC assertions refer to another AnyonWiki universe")
    payload = body["selector_sets"]["anyonwiki_fc_positive_record_ids"]["payload"]
    values = zlib.decompress(base64.b64decode(payload, validate=True)).decode("utf-8").splitlines()
    members = {row["record_id"] for row in universe["body"]["records"]}
    if len(set(values)) != len(values) or any(
            not value.startswith("anyonwiki:based-ring:") or value not in members for value in values):
        raise ValueError("source FC assertions are not distinct member based rings")
    return set(values)


def _reference_role(source, record_id, fc_positive):
    if source == "anyonwiki":
        if record_id.startswith(("anyonwiki:listed-categorification:",
                                 "anyonwiki:aggregate-categorification:")):
            return "CATEGORY_REFERENCE_OCCURRENCE", "REQUIRED"
        if record_id.startswith("anyonwiki:based-ring:") and record_id in fc_positive:
            return "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE", "REQUIRED"
        if record_id.startswith(("anyonwiki:based-ring:", "anyonwiki:modular-data:")):
            return "NONCATEGORY_ASSOCIATED_RECORD", "NOT_APPLICABLE"
    elif source == "gannon_hoehn" and record_id.startswith("gannon_hoehn:listed-record:"):
        return "CATEGORY_REFERENCE_OCCURRENCE", "REQUIRED"
    elif source == "kac" and record_id.startswith("KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:"):
        return "UNRESOLVED_REFERENCE_ROLE", "UNRESOLVED_BLOCKING"
    raise ValueError("reference record has no supported source-native role")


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


def prepare_reference_inputs(universe_paths, candidate_ranks, *, source_registry=None):
    """Every source occurrence and its exact rank/N comparison input, once.

    Source-bound native roles and invariant availability are distinct. Neither
    an FC token, an exact N match nor a comparison bucket is category validity,
    equivalence, external correctness, novelty or a terminal verdict.
    """
    ranks = tuple(candidate_ranks)
    if any(type(rank) is not int or rank < 1 for rank in ranks):
        raise ValueError("candidate ranks must be positive integers")
    if source_registry is None:
        source_registry, _ = _load_json(SOURCE_REGISTRY_PATH, "source registry")
    sources = _SOURCE_IDS[1:]
    universes = {}
    for path in universe_paths:
        document, comparisons = load_source_universe(path,
            artifact_root=os.path.dirname(os.path.abspath(path)), source_registry=source_registry)
        source = document["body"]["source_id"]
        if source not in sources or source in universes:
            raise ValueError("reference sources are duplicated or outside the three-source scope")
        binding = source_registry["sources"][source]["source_universe_replay"]
        if document["universe_id"] != binding["universe_id"]:
            raise ValueError("reference universe differs from the recorded complete source")
        universes[source] = document, comparisons
    if set(universes) != set(sources):
        raise ValueError("reference inputs require every declared source")
    fc_positive = _fc_reference_ids(universes["anyonwiki"][0])
    rows, artifact_count = [], 0
    for source in sources:
        document, comparisons = universes[source]
        for record in document["body"]["records"]:
            available = [m for m in record["comparison_mappings"]
                         if m["mapping_kind"] == "exact_necessary_invariants" and m["state"] == "AVAILABLE"]
            if len(available) > 1:
                raise ValueError("reference exact-invariant mapping is ambiguous")
            profile = comparisons[available[0]["mapping_id"]] if available else None
            invariant = profile["body"]["invariants"] if profile else {}
            fusion = invariant.get("fusion_tensor")
            if source == "anyonwiki" and fusion is None:
                raise ValueError("AnyonWiki reference lacks its complete source-coordinate N")
            capability = ("EXACT_RANK_AND_N_NECESSARY_ONLY" if fusion is not None else
                          "EXACT_RANK_NECESSARY_ONLY" if profile is not None else "NO_EXACT_COMPARISON")
            role, applicability = _reference_role(source, record["record_id"], fc_positive)
            subject = None if fusion is None else {
                "labels": fusion["labels"], "unit": fusion["unit"], "N": fusion["coefficients"],
                "zero_coefficients_implicit": fusion["zero_coefficients_implicit"]}
            rows.append({
                "occurrence_ordinal": len(rows), "source_id": source, "record_id": record["record_id"],
                "reference_role": role, "novelty_applicability": applicability,
                "comparison_capability": capability, "exact_rank": invariant.get("rank"),
                "fusion_tensor_state": "COMPLETE_SOURCE_COORDINATE_N" if fusion is not None else "UNAVAILABLE",
                "invariant_profile_id": profile["profile_id"] if profile else None,
                "reference_subject": subject,
            })
            artifact_count += profile is not None
    actions = {}
    for rank in sorted(set(ranks)):
        buckets = {key: [] for key in ACTION_KEYS}
        for row in rows:
            buckets[_comparison_action(row, rank)].append(row["occurrence_ordinal"])
        actions[rank] = {key: tuple(values) for key, values in buckets.items()}
    return {
        "source_universes": [{"source_id": source, "universe_id": universes[source][0]["universe_id"]}
                             for source in sources],
        "occurrence_count": len(rows), "rows": rows,
        "artifact_reopen_count": artifact_count, "actions_by_rank": actions,
    }


def _rank_window_record(source_id, record, comparisons, bound):
    mappings = [mapping for mapping in record["comparison_mappings"]
                if mapping["mapping_kind"] == "exact_necessary_invariants"]
    available = [mapping for mapping in mappings if mapping["state"] == "AVAILABLE"]
    row = {
        "source_id": source_id,
        "source_record_id": record["record_id"],
        "source_record_kind": record["record_kind"],
        "source_parse_state": record["parse_state"],
        "exact_invariant_mapping_ids": sorted(mapping["mapping_id"] for mapping in mappings),
        "exact_invariant_profile_id": None,
        "categorical_rank": None,
        "rank_window_state": "UNRESOLVED",
        "n_fibre_state": "UNRESOLVED",
        "n_fibre_cardinality": None,
        "fusion_multiplicity": None,
        "reason": ("EXACT_INVARIANT_MAPPING_UNAVAILABLE" if not available
                   else "EXACT_INVARIANT_MAPPING_AMBIGUOUS"),
        "record_disposition": "RANK_WINDOW_MEMBERSHIP_UNRESOLVED",
    }
    if len(available) != 1:
        return row
    profile = comparisons[available[0]["mapping_id"]]
    invariants = profile["body"]["invariants"]
    row["exact_invariant_profile_id"] = profile["profile_id"]
    rank = invariants["rank"]
    row.update(categorical_rank=rank, reason=None)
    if rank > bound:
        row.update(record_disposition="OUTSIDE_DECLARED_RANK_WINDOW",
                   rank_window_state="OUTSIDE",
                   n_fibre_state="NOT_REQUESTED_OUTSIDE_RANK_WINDOW")
        return row
    row["rank_window_state"] = "INSIDE"
    fusion = invariants.get("fusion_tensor")
    if fusion is None:
        row.update(record_disposition="COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED",
                   reason="COMPLETE_EXACT_FUSION_TENSOR_OR_EXHAUSTIVE_COMPATIBLE_N_FIBRE_UNAVAILABLE")
    else:
        values = [coordinate[3] for coordinate in fusion["coefficients"]]
        if not values or any(type(value) is not int or value <= 0 for value in values):
            raise ValueError("complete fusion tensor lacks positive nonzero coordinates")
        row.update(record_disposition="EXACT_SOURCE_N_SINGLETON",
                   n_fibre_state="EXACT_SINGLETON", n_fibre_cardinality=1,
                   fusion_multiplicity=max(values))
    return row


def _rank_window_summary(rows, sources):
    counts = Counter(row["record_disposition"] for row in rows)
    multiplicities = Counter(str(row["fusion_multiplicity"]) for row in rows
                             if row["n_fibre_state"] == "EXACT_SINGLETON")
    by_source = {}
    for source in sources:
        selected = [row for row in rows if row["source_id"] == source["source_id"]]
        local = Counter(row["record_disposition"] for row in selected)
        by_source[source["source_id"]] = {
            "source_record_count": len(selected),
            "outside_declared_rank_window_count": local["OUTSIDE_DECLARED_RANK_WINDOW"],
            "rank_window_membership_unresolved_count": local["RANK_WINDOW_MEMBERSHIP_UNRESOLVED"],
            "in_window_exact_n_singleton_count": local["EXACT_SOURCE_N_SINGLETON"],
            "in_window_n_fibre_unresolved_count": local["COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED"],
            "exact_n_record_fusion_multiplicity_counts": dict(Counter(
                str(row["fusion_multiplicity"]) for row in selected
                if row["n_fibre_state"] == "EXACT_SINGLETON")),
        }
    unresolved_rank = counts["RANK_WINDOW_MEMBERSHIP_UNRESOLVED"]
    unresolved_n = counts["COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED"]
    maximum = max(map(int, multiplicities), default=None)
    complete = not (unresolved_rank or unresolved_n)
    return {
        "complete_source_local_record_accounting": all(
            by_source[source["source_id"]]["source_record_count"] == source["source_record_count"]
            for source in sources),
        "source_local_record_count": len(rows),
        "record_disposition_counts": dict(sorted(counts.items())),
        "source_counts": by_source,
        "rank_window_membership_unresolved_count": unresolved_rank,
        "in_window_n_fibre_unresolved_count": unresolved_n,
        "exact_n_record_fusion_multiplicity_counts": dict(multiplicities),
        "exact_n_subset_fusion_multiplicity_max": maximum,
        "external_rank_window_fusion_multiplicity_max": maximum if complete else None,
        "census_outcome": "COMPLETE" if complete else "UNRESOLVED",
    }


def rank_window(universe_paths, *, categorical_rank_max_inclusive, source_registry):
    """Inspect every occurrence in three pinned universes, without minting evidence.

    This is a fresh derived query, not a persisted-result reader or a scientific
    census certificate. Exact N fields give source-coordinate singleton fibres,
    not valid categories or category equivalence. Missing/ambiguous rank or N
    remains unresolved and prevents a whole-window multiplicity maximum.
    """
    bound = categorical_rank_max_inclusive
    if type(bound) is not int or bound < 1:
        raise ValueError("categorical rank bound must be a positive integer")
    if not isinstance(source_registry, dict):
        raise ValueError("rank-window query requires its pinned source registry")
    sources, rows, seen = [], [], set()
    for path in universe_paths:
        root = os.path.dirname(os.path.abspath(path))
        universe, comparisons = load_source_universe(
            path, artifact_root=root, source_registry=source_registry)
        body = universe["body"]
        source_id, enumeration = body["source_id"], body["enumeration"]
        if source_id not in _EXTERNAL_IDS or source_id in seen:
            raise ValueError("rank-window sources are duplicated or unsupported")
        seen.add(source_id)
        if not (enumeration["entire_pinned_snapshot"] and
                enumeration["source_item_accounting_complete"] and
                enumeration["source_local_record_identity_preserved"] and
                not enumeration["deduplicated_before_accounting"] and
                enumeration["unresolved_source_item_count"] == 0):
            raise ValueError("rank-window query requires complete source-item accounting")
        sources.append({
            "source_id": source_id,
            "universe_id": universe["universe_id"],
            "universe_definition_id": body["universe_definition_id"],
            **{key: enumeration[key] for key in (
                "source_item_count", "source_record_count",
                "unresolved_source_item_count", "unresolved_source_record_count")},
        })
        rows.extend(_rank_window_record(source_id, record, comparisons, bound)
                    for record in body["records"])
    if seen != _EXTERNAL_IDS:
        raise ValueError("rank-window query requires all three external sources")
    sources.sort(key=lambda source: source["source_id"])
    rows.sort(key=lambda row: (row["source_id"], row["source_record_id"]))
    return {
        "authority": (
            "non_authoritative_external_record_accounting_no_category_identity_"
            "no_external_error_no_product_or_release_authority"),
        "rank_window": {"categorical_rank_max_inclusive": bound,
                        "semantic_type": "declared_finite_external_record_census_window",
                        "permanent_project_boundary": False},
        "n_fibre_contract": {
            "source_exact_complete_n": (
                "one exact source-coordinate N tensor gives a singleton "
                "N-level fibre for this source occurrence only"),
            "source_n_absent": (
                "the complete compatible exact N fibre must be exhaustively "
                "derived under a separately reviewed exact contract or the "
                "record remains unresolved"),
            "identity_separation": (
                "N-level fibres and equal invariants neither identify nor "
                "deduplicate categories or source records"),
        },
        "source_universes": sources,
        "record_dispositions": rows,
        "summary": _rank_window_summary(rows, sources),
    }


def check_source_snapshots(environment, source_registry, *, repo=REPO):
    """Check recorded input bytes, not equality with today's producer code.

    This reads the selected, already-reviewed source registry. It neither
    creates a new acquisition identity nor requalifies its recorded science.
    Source-universe generation, independent mapping replay and Kac derivation
    remain separate consumers of these same immutable inputs.
    """
    import source_universe_anyonwiki as ANYONWIKI
    import source_universe_ghy_online as GHY

    if source_registry.get("schema") != "sources-manifest@v3":
        raise ValueError("unsupported source registry")
    pins = source_registry["sources"]
    ANYONWIKI.check_snapshot(environment["ANYONWIKI_DIR"], source_registry,
        os.path.join(repo, "sources", "anyonwiki_universe_manifest_v1.json"))
    authentication = pins["anyonwiki"]["online_authentication"]
    authentication_path = "sources/anyonwiki_online_authentication_v1.json"
    if authentication["path"] != authentication_path:
        raise ValueError("AnyonWiki authentication names another contract")
    authentication_document, authentication_raw = _load_json(
        os.path.join(repo, authentication_path), "retained AnyonWiki authentication")
    if hashlib.sha256(authentication_raw).hexdigest() != authentication["sha256"]:
        raise ValueError("AnyonWiki retained authentication bytes differ from their pin")
    if (authentication_document.get("schema") != "anyonwiki-online-authentication@v1" or
            authentication_document.get("artifact_layer") != "external_source_authentication" or
            authentication_document.get("source") != {
                "url": "https://github.com/AnyonWiki/anyonwiki.github.io.git", "branch": "main"}):
        raise ValueError("AnyonWiki authentication names another source")
    head = pins["anyonwiki"]["public_membership_snapshot"]["components"]["git_head"]
    lines = ["ref: refs/heads/main\tHEAD", head + "\tHEAD", head + "\trefs/heads/main"]
    response = ("\n".join(lines) + "\n").encode("utf-8")
    observation = authentication_document["observation"]
    if (observation.get("method") != "git-ls-remote-symref-over-https" or
            observation.get("raw_response_lines") != lines or
            observation.get("raw_response_byte_length_with_terminal_lf") != len(response) or
            observation.get("raw_response_sha256_with_terminal_lf") != hashlib.sha256(response).hexdigest()):
        raise ValueError("AnyonWiki recorded response does not authenticate this snapshot")
    for result in (authentication_document["result"], authentication):
        if any(result[key] != head for key in (
                "remote_head_oid", "remote_main_oid", "local_snapshot_head_oid")):
            raise ValueError("AnyonWiki snapshot differs from the authenticated commit")
        if (result["remote_head_symref"] != "refs/heads/main" or
                result["exact_oid_match"] is not True or
                result["authentication_terminal_for_frozen_snapshot"] is not True):
            raise ValueError("AnyonWiki authentication is not terminal")

    GHY.check_snapshot(environment["GANNONHOEHN_DIR"], source_registry)
    kac = pins["kac"]
    for variable, digest in (
            ("KAC_ARCHIVE", kac["archive_sha256"]),
            ("KAC_BIN", kac["pristine_binary_sha256"]),
            ("KAC_SOURCE_CAPTURE", kac["source_capture_snapshot"]["sha256"]),
            ("KAC_VALIDATION_DERIVED", kac["validation_derived_snapshot"]["sha256"])):
        if FILES.file_sha256(environment[variable]) != digest:
            raise ValueError(variable + " bytes differ from the recorded source pin")
    with zipfile.ZipFile(environment["KAC_ARCHIVE"]) as archive:
        member = kac["archive_member"]
        if member.endswith("/") or archive.namelist().count(member) != 1:
            raise ValueError("Kac archive must contain exactly one pinned binary member")
        digest = hashlib.sha256()
        with archive.open(member) as handle:
            for block in iter(lambda: handle.read(1 << 20), b""):
                digest.update(block)
        if digest.hexdigest() != kac["archive_member_sha256"] or (
                kac["archive_member_sha256"] != kac["pristine_binary_sha256"]):
            raise ValueError("Kac archive member differs from the pristine binary")
    query_path = os.path.join(repo, "sources", "kac_query_manifest_v2.json")
    if FILES.file_sha256(query_path) != kac["query_manifest"]["sha256"]:
        raise ValueError("Kac query bytes differ from the recorded contract")
    return {source_id: source_snapshot_from_registry(source_id, source_registry)
            for source_id in ("anyonwiki", "gannon_hoehn", "kac")}


def _main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("universe", nargs="*")
    parser.add_argument("--check-sources", action="store_true",
        help="authenticate configured snapshot bytes without reminting the source registry")
    parser.add_argument("--artifact-root")
    parser.add_argument("--source-registry", default=SOURCE_REGISTRY_PATH)
    parser.add_argument("--categorical-rank-max-inclusive", type=int)
    parser.add_argument("--candidate-rank", type=int, nargs="+")
    args = parser.parse_args(argv)
    if args.candidate_rank is not None and args.categorical_rank_max_inclusive is not None:
        parser.error("candidate comparison ranks and a diagnostic rank window are separate queries")
    if args.check_sources and (args.universe or args.artifact_root or
            args.categorical_rank_max_inclusive is not None or args.candidate_rank is not None):
        parser.error("source-byte checking is separate from universe/rank-window replay")
    if not args.check_sources and not args.universe:
        parser.error("provide a universe or --check-sources")
    registry, _raw = _load_json(
        args.source_registry, "source registry")
    if args.check_sources:
        check_source_snapshots(os.environ, registry)
        print("source_snapshots=PASS sources=anyonwiki,gannon_hoehn,kac "
              "scope=recorded_input_bytes_no_new_scientific_verdict")
        return
    if args.categorical_rank_max_inclusive is not None:
        if args.artifact_root:
            parser.error("rank-window artifacts resolve beside each universe")
        print(CI.canonical_json(rank_window(args.universe,
            categorical_rank_max_inclusive=args.categorical_rank_max_inclusive,
            source_registry=registry)))
        return
    if args.candidate_rank is not None:
        if args.artifact_root:
            parser.error("reference inputs resolve beside each universe")
        print(json.dumps(prepare_reference_inputs(args.universe,
            args.candidate_rank, source_registry=registry), sort_keys=True))
        return
    if len(args.universe) != 1:
        parser.error("multiple universes require --candidate-rank or an explicit rank window")
    document, _comparisons = load_source_universe(
        args.universe[0],
        artifact_root=args.artifact_root,
        source_registry=registry)
    print("source_universe=PASS source=%s records=%d items=%d" % (
        document["body"]["source_id"],
        len(document["body"]["records"]),
        len(document["body"]["source_items"])))


if __name__ == "__main__":
    _main()
