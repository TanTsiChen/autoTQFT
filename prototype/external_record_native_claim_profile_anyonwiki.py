"""Candidate AnyonWiki-native source-claim profiles for three exact channels.

This source-specific adapter consumes the already frozen source-local universe
and the pinned AnyonWiki bytes.  It inventories only:

* the five independent ring-level FC/PFC/UFC/BFC/MFC status cells;
* one listed-category existence assertion and its five displayed properties;
* one fusion-ring-associated S matrix and one paired twist row.

The last subject is deliberately ring-level.  The AnyonWiki S-matrix concept
page explicitly says that a fusion-ring S matrix need not be realized by a
modular category.  No output from this module assigns a category-reference or
novelty role, identifies a category, maps an external occurrence, or grants
writer/product authority.  Aggregate-archive category occurrences do not
inherit properties from the separately listed occurrence.  Exact official
repository history binds T to a positive existential and F to the source's
negative Boolean nonexistence assertion.  This binding grants that F neither
theorem/proof authority nor authority that the source is scientifically true.
Blank remains absent.
"""

from collections import Counter
import csv
import hashlib
import io
import json
import os
import re
import subprocess

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import source_universe as SOURCE


SEMANTIC_SCHEMA = "anyonwiki-native-claim-semantics@v1-candidate"
SEMANTIC_AUTHORITY = (
    "candidate_source_semantics_only_no_released_authentication_authority_"
    "no_category_reference_no_novelty_no_mapping_no_writer_no_product")
PARSE_ENVELOPE_SCHEMA = (
    "anyonwiki-native-claim-parse-envelope@v1-candidate")
ASSERTION_PAYLOAD_SCHEMA = (
    "anyonwiki-source-assertion-payload@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_native_claim_semantics_v1_candidate.schema.json")
DEFAULT_SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources",
    "anyonwiki_native_claim_semantics_v1_candidate.json")

_RING_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_LISTED_RECORD = re.compile(
    r"^anyonwiki:listed-categorification:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"([0-9]+_[0-9]+_[0-9]+)$")
_MODULAR_RECORD = re.compile(
    r"^anyonwiki:modular-data:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"block-([0-9]+):row-([0-9]+)$")
_ICON = re.compile(r'src="(/images/[A-Za-z]+\.png)"')

_RING_COLUMNS = ["FC", "PFC", "UFC", "BFC", "MFC"]
_CATEGORY_PROPERTIES = [
    "braided", "unitary", "spherical", "ribbon", "modular"]


class AnyonWikiNativeClaimRejected(ValueError):
    """The frozen source or one source-semantic projection failed closed."""


class AnyonWikiNativeClaimOperationalUnavailable(
        AnyonWikiNativeClaimRejected):
    """Required local source/history bytes are unavailable; no error verdict."""


class AnyonWikiNativeClaimUnsupported(ValueError):
    """The source occurrence is outside this deliberately narrow lane."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _exact_json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiNativeClaimRejected(
            label + " is not exact JSON") from exc


def _resolve_root(configured):
    candidates = [configured]
    if configured:
        candidates.append(os.path.join(configured, "anyonwiki.github.io"))
    for candidate in candidates:
        if candidate and os.path.isfile(
                os.path.join(candidate, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(candidate)
    raise AnyonWikiNativeClaimOperationalUnavailable(
        "cannot resolve the AnyonWiki root")


def _git_head(root):
    completed = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, check=False, timeout=30)
    value = completed.stdout.strip().lower()
    if (
            completed.returncode != 0 or
            re.fullmatch(r"[0-9a-f]{40,64}", value) is None):
        raise AnyonWikiNativeClaimOperationalUnavailable(
            "cannot authenticate the AnyonWiki git commit")
    return value


def _git_bytes(root, arguments, label):
    completed = subprocess.run(
        ["git", "-C", root, *arguments], capture_output=True,
        check=False, timeout=30)
    if completed.returncode != 0:
        raise AnyonWikiNativeClaimOperationalUnavailable(
            "cannot replay AnyonWiki history: " + label)
    return completed.stdout


def _git_object_identity(kind, raw):
    header = ("%s %d\0" % (kind, len(raw))).encode("ascii")
    return hashlib.sha1(header + raw).hexdigest()


def _bound_git_object(root, kind, binding, label):
    raw = _git_bytes(root, ["cat-file", kind, binding["oid"]], label)
    if (
            _git_object_identity(kind, raw) != binding["oid"] or
            len(raw) != binding["byte_count"] or
            _sha256(raw) != binding["sha256"]):
        raise AnyonWikiNativeClaimRejected(
            label + " object identity or bytes changed")
    return raw


def _git_oid(root, revision, label):
    raw = _git_bytes(root, ["rev-parse", revision], label)
    try:
        oid = raw.decode("ascii").strip().lower()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(label + " is not an OID") from exc
    if re.fullmatch(r"[0-9a-f]{40}", oid) is None:
        raise AnyonWikiNativeClaimRejected(label + " is not an OID")
    return oid


def _commit_message(raw):
    if b"\n\n" not in raw:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history commit has no message boundary")
    message = raw.split(b"\n\n", 1)[1]
    if message.endswith(b"\n"):
        message = message[:-1]
    try:
        return message.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history commit message is not UTF-8") from exc


def _verify_history_transition(root, current_oid, path, protocol, transition):
    commit_oid = transition["commit_oid"]
    parent_oid = transition["parent_oid"]
    if transition["commit_object"]["oid"] != commit_oid:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history commit binding is internally inconsistent")
    commit_raw = _bound_git_object(
        root, "commit", transition["commit_object"],
        "AnyonWiki history commit " + transition["role"])
    if (
            _git_oid(root, commit_oid + "^", "history parent") != parent_oid or
            _commit_message(commit_raw) != transition["commit_message"]):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history parent or commit message changed")

    before_oid = _git_oid(
        root, parent_oid + ":" + path, "history before blob")
    after_oid = _git_oid(
        root, commit_oid + ":" + path, "history after blob")
    if (
            before_oid != transition["before_blob"]["oid"] or
            after_oid != transition["after_blob"]["oid"]):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history path/blob binding changed")
    before = _bound_git_object(
        root, "blob", transition["before_blob"], "history before blob")
    after = _bound_git_object(
        root, "blob", transition["after_blob"], "history after blob")

    if protocol != (
            "git-diff-no-ext-no-textconv-binary-full-index-no-renames@v1"):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history diff protocol changed")
    diff = _git_bytes(root, [
        "-c", "core.abbrev=40", "-c", "color.ui=false", "diff",
        "--no-ext-diff", "--no-textconv", "--binary", "--full-index",
        "--no-renames", parent_oid, commit_oid, "--", path,
    ], "history diff")
    if (
            len(diff) != transition["diff"]["byte_count"] or
            _sha256(diff) != transition["diff"]["sha256"]):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history diff identity changed")
    changed_raw = _git_bytes(root, [
        "diff-tree", "--no-commit-id", "--name-only", "--no-renames",
        "-r", commit_oid,
    ], "history changed paths")
    try:
        changed_paths = changed_raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history paths are not UTF-8") from exc
    if changed_paths != [path]:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki semantic transition changed another path")
    ancestor = subprocess.run(
        ["git", "-C", root, "merge-base", "--is-ancestor", commit_oid,
         current_oid], capture_output=True, check=False, timeout=30)
    if ancestor.returncode not in (0, 1):
        raise AnyonWikiNativeClaimOperationalUnavailable(
            "cannot read ancestry for an AnyonWiki semantic transition")
    if ancestor.returncode == 1:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki semantic transition is absent from current history")

    transformation = transition["transformation"]
    if transformation["kind"] == "whole_blob_token_substitution":
        rewritten = before
        for replacement in transformation["replacements"]:
            old = replacement["before"].encode("utf-8")
            new = replacement["after"].encode("utf-8")
            if rewritten.count(old) != replacement["count"]:
                raise AnyonWikiNativeClaimRejected(
                    "AnyonWiki history replacement count changed")
            rewritten = rewritten.replace(old, new)
        if rewritten != after:
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki history is not the bound whole-blob substitution")
    elif transformation["kind"] == "single_ring_status_cell_replacement":
        before_lines = before.splitlines(keepends=True)
        after_lines = after.splitlines(keepends=True)
        marker = transformation["target_row_marker"].encode("utf-8")
        before_matches = [
            index for index, line in enumerate(before_lines)
            if marker in line]
        after_matches = [
            index for index, line in enumerate(after_lines)
            if marker in line]
        changed = [
            index for index, pair in enumerate(zip(before_lines, after_lines))
            if pair[0] != pair[1]]
        if (
                len(before_lines) != len(after_lines) or
                before_matches != after_matches or
                len(before_matches) != 1 or changed != before_matches):
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki explicit-F transition changed more than its row")
        index = before_matches[0]
        try:
            before_line = before_lines[index].decode("utf-8")
            after_line = after_lines[index].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki explicit-F row is not UTF-8") from exc
        before_cells = _rightmost_cells(before_line, 5, "history before row")
        after_cells = _rightmost_cells(after_line, 5, "history after row")
        column_index = _RING_COLUMNS.index(transformation["column"])
        if (
                before_cells[column_index] != transformation["before_token"] or
                after_cells[column_index] != transformation["after_token"] or
                before_cells[:column_index] + before_cells[column_index + 1:] !=
                after_cells[:column_index] + after_cells[column_index + 1:]):
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki explicit-F status-cell transition changed")
        for key, raw in (
                ("token_counts_before", before),
                ("token_counts_after", after)):
            counts = transformation[key]
            if [row["token"] for row in counts] != ["True", "False", "?"]:
                raise AnyonWikiNativeClaimRejected(
                    "AnyonWiki explicit-F token-count domain changed")
            if any(
                    raw.count(row["token"].encode("utf-8")) != row["count"]
                    for row in counts):
                raise AnyonWikiNativeClaimRejected(
                    "AnyonWiki explicit-F token counts changed")
    else:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history transformation is unsupported")


def _verify_ring_status_history(root, document):
    evidence = document["ring_status_history_evidence"]
    path = evidence["path"]
    transitions = {
        row["role"]: row for row in evidence["transitions"]}
    if len(transitions) != len(evidence["transitions"]):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki history transition roles are aliased")
    for transition in evidence["transitions"]:
        _verify_history_transition(
            root, document["source_commit_oid"], path,
            evidence["diff_protocol"], transition)
    for relation in evidence["required_transition_ancestry"]:
        ancestor_oid = transitions[relation["ancestor_role"]]["commit_oid"]
        descendant_oid = transitions[
            relation["descendant_role"]]["commit_oid"]
        completed = subprocess.run(
            ["git", "-C", root, "merge-base", "--is-ancestor",
             ancestor_oid, descendant_oid], capture_output=True,
            check=False, timeout=30)
        if completed.returncode not in (0, 1):
            raise AnyonWikiNativeClaimOperationalUnavailable(
                "cannot read AnyonWiki token-transition ancestry")
        if completed.returncode == 1:
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki token transitions lack their required ancestry")


def validate_semantic_profile(document):
    """Validate the source-specific semantics without granting authority."""
    try:
        CI.canonical_bytes(document)
        schema = _exact_json(
            _read(SEMANTIC_SCHEMA_PATH), "AnyonWiki semantic schema")
        jsonschema.Draft202012Validator(schema).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki native semantics failed their schema") from exc
    if (
            document["schema"] != SEMANTIC_SCHEMA or
            document["authority"] != SEMANTIC_AUTHORITY):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki native semantic authority changed")

    documents = document["source_documents"]
    expected_paths = {
        "ring_list": "pages/Lists/losmffr.md",
        "category_list": "pages/Lists/losmffc.md",
        "s_matrix_concept": "pages/Concepts/S-Matrix.md",
    }
    if {
            role: row["path"] for role, row in documents.items()
    } != expected_paths:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki semantic source-document roles changed")

    columns = document["ring_categorifiability_status_table"]["columns"]
    if [row["column"] for row in columns] != _RING_COLUMNS:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki ring status columns changed order")
    if len({row["t_positive_assertion_profile"]
            for row in columns}) != len(columns):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki ring positive profiles are aliased")
    if len({row["f_negative_assertion_profile"]
            for row in columns}) != len(columns):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki ring negative profiles are aliased")

    properties = document["listed_category_table"]["properties"]
    if [row["property"] for row in properties] != _CATEGORY_PROPERTIES:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki listed-category properties changed order")
    if (
            len({row["icon_path"] for row in properties}) != len(properties) or
            len({row["assertion_profile"] for row in properties}) !=
                len(properties)):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki listed-category property semantics are aliased")
    return document


def load_semantic_profile(root, path=DEFAULT_SEMANTIC_PROFILE_PATH):
    """Load the versioned semantics and replay all three exact source binds."""
    root = _resolve_root(root)
    raw = _read(path)
    document = validate_semantic_profile(
        _exact_json(raw, "AnyonWiki native semantic profile"))
    if _git_head(root) != document["source_commit_oid"]:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki native semantics name another source commit")
    _verify_ring_status_history(root, document)
    source_bytes = {}
    for role, binding in document["source_documents"].items():
        content = _read(os.path.join(root, *binding["path"].split("/")))
        if (
                len(content) != binding["byte_count"] or
                _sha256(content) != binding["sha256"]):
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki semantic source bytes changed at " + role)
        source_bytes[role] = content
    return document, raw, source_bytes


def _decoded_lines(raw, label):
    try:
        return raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(label + " is not UTF-8") from exc


def _unique_matching_line(raw, predicate, label):
    rows = [line for line in _decoded_lines(raw, label) if predicate(line)]
    if len(rows) != 1:
        raise AnyonWikiNativeClaimRejected(
            label + " does not contain exactly one matching row")
    return rows[0]


def _rightmost_cells(line, count, label):
    pieces = line.rsplit("|", count + 1)
    if (
            len(pieces) != count + 2 or pieces[-1].strip() or
            not pieces[0].lstrip().startswith("|")):
        raise AnyonWikiNativeClaimRejected(label + " table row is malformed")
    return [value.strip() for value in pieces[-(count + 1):-1]]


def _ring_projection(ring, semantic, source_bytes):
    marker = "pages/FRPages/%s.md" % ring
    line = _unique_matching_line(
        source_bytes["ring_list"], lambda row: marker in row,
        "AnyonWiki ring list")
    cells = _rightmost_cells(line, 5, "AnyonWiki ring list")
    allowed = set(semantic[
        "ring_categorifiability_status_table"]["tokens"].values())
    if any(cell not in allowed for cell in cells):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki ring status table has an unknown token")
    return {
        "semantic_scope": "ring_categorifiability_status_cells_only",
        "ring": ring,
        "fields": [
            {"column": column, "token": token}
            for column, token in zip(_RING_COLUMNS, cells)
        ],
    }


def _category_projection(ring, category, semantic, source_bytes):
    data_link = (
        "data/NumericCategories/%s/data_%s.zip" % (ring, category))
    line = _unique_matching_line(
        source_bytes["category_list"], lambda row: data_link in row,
        "AnyonWiki category list")
    cells = _rightmost_cells(line, 5, "AnyonWiki category list")
    property_rows = semantic["listed_category_table"]["properties"]
    fields = []
    for rule, cell in zip(property_rows, cells):
        icons = _ICON.findall(cell)
        if not cell:
            present = False
        elif icons == [rule["icon_path"]]:
            present = True
        else:
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki category property cell is not blank or its icon")
        fields.append({
            "property": rule["property"],
            "icon_path": rule["icon_path"],
            "present": present,
            "raw_cell": cell,
        })
    return {
        "semantic_scope": (
            "listed_category_existence_and_positive_properties_only"),
        "ring": ring,
        "category": category,
        "data_link": data_link,
        "fields": fields,
    }


def _csv_rows(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(label + " is not UTF-8") from exc
    rows = []
    for row in csv.reader(io.StringIO(text)):
        values = [token.strip() for token in row]
        if any(values):
            if not values or any(not token for token in values):
                raise AnyonWikiNativeClaimRejected(
                    label + " contains an empty token")
            rows.append(values)
    if not rows:
        raise AnyonWikiNativeClaimRejected(label + " is empty")
    return rows


def _nonblank_raw_lines(raw, label):
    try:
        lines = raw.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(label + " is not UTF-8") from exc
    selected = [line.encode("utf-8") for line in lines if line.strip()]
    if not selected:
        raise AnyonWikiNativeClaimRejected(label + " is empty")
    return selected


def _modular_projection(
        root, record, items_by_path, source_cache, ring, block, row):
    base = "data/FusionRings/%s" % ring
    s_path = "%s/smat_%d.csv" % (base, block)
    t_path = "%s/twistfactors_%d.csv" % (base, block)
    _s_item, s_raw = _bound_source_item(
        record, items_by_path, root, s_path, source_cache)
    _t_item, t_raw = _bound_source_item(
        record, items_by_path, root, t_path, source_cache)
    s_rows = _csv_rows(s_raw, "AnyonWiki fusion-ring S matrix")
    t_rows = _csv_rows(t_raw, "AnyonWiki fusion-ring twist block")
    t_lines = _nonblank_raw_lines(
        t_raw, "AnyonWiki fusion-ring twist block")
    if row < 1 or row > len(t_rows):
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki twist-row locator is outside its source block")
    return {
        "semantic_scope": "fusion_ring_associated_s_t_row_only",
        "ring": ring,
        "block": block,
        "row": row,
        "s_path": s_path,
        "twist_path": t_path,
        "s_tokens": s_rows,
        "twist_tokens": t_rows[row - 1],
        "s_raw": s_raw,
        "twist_row_raw": t_lines[row - 1],
    }


def _record_projection(
        record, root, semantic, source_bytes, items_by_path, source_cache):
    record_id = record["record_id"]
    match = _RING_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "based_ring_record":
        return _ring_projection(match.group(1), semantic, source_bytes)
    match = _LISTED_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        return _category_projection(
            match.group(1), match.group(2), semantic, source_bytes)
    match = _MODULAR_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "modular_data_record":
        return _modular_projection(
            root, record, items_by_path, source_cache, match.group(1),
            int(match.group(2)), int(match.group(3)))
    raise AnyonWikiNativeClaimUnsupported(
        "this candidate lane does not reinterpret the source occurrence")


def _artifact(artifacts, schema, raw, *, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AnyonWikiNativeClaimRejected(
            "one native-claim artifact identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = raw
    return reference


def _item_by_path(universe):
    return {
        row["relative_path"]: row
        for row in universe["body"]["source_items"]
    }


def _record_by_id(universe, record_id):
    records = [
        row for row in universe["body"]["records"]
        if row["record_id"] == record_id]
    if len(records) != 1:
        raise AnyonWikiNativeClaimRejected(
            "the source universe does not contain exactly one requested record")
    return records[0]


def _bound_source_item(
        record, items_by_path, root, relative, source_cache):
    try:
        item = items_by_path[relative]
    except KeyError as exc:
        raise AnyonWikiNativeClaimRejected(
            "a native source field is outside the source universe") from exc
    if (
            item["item_id"] not in record["raw_item_ids"] or
            record["record_id"] not in item["record_ids"]):
        raise AnyonWikiNativeClaimRejected(
            "a native source field is not mutually bound to its record")
    raw = source_cache.get(relative)
    if raw is None:
        raw = _read(os.path.join(root, *relative.split("/")))
        source_cache[relative] = raw
    if (
            len(raw) != item["byte_length"] or
            _sha256(raw) != item["sha256"]):
        raise AnyonWikiNativeClaimRejected(
            "a native source field differs from its source-universe bytes")
    return item, raw


def _payload(artifacts, body):
    raw = CI.canonical_bytes({
        "schema": ASSERTION_PAYLOAD_SCHEMA,
        **body,
    })
    return _artifact(
        artifacts, ASSERTION_PAYLOAD_SCHEMA, raw)


def _raw_field(
        artifacts, source_occurrence, bindings, *, key, raw_item_id,
        locator, raw):
    reference = _artifact(
        artifacts, "anyonwiki-source-raw-field@v1-candidate", raw,
        media_type="text/plain")
    return NATIVE.build_raw_field(
        source_occurrence, bindings, key, raw_item_id,
        NATIVE.build_field_locator(
            "source-specific-logical-key@v1", locator),
        reference)


def _assertion(
        source_occurrence, bindings, *, item_key, field, payload,
        assertion_profile, subject_level, source_subject_key,
        convention, comparison_mode="EXACT_EQUALITY_REQUIRED",
        coordinate_ordering=None):
    not_applicable = NATIVE.explicit_profiles("NOT_APPLICABLE")
    ordering = (
        not_applicable if coordinate_ordering is None else
        NATIVE.explicit_profiles("DECLARED", [coordinate_ordering]))
    return NATIVE.build_assertion_item(
        source_occurrence, bindings, item_key,
        [field["source_field_occurrence_key"]],
        [field["raw_field_id"]],
        assertion_profile=assertion_profile,
        assertion_payload=payload,
        subject_level=subject_level,
        source_subject_key=source_subject_key,
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        conventions=NATIVE.explicit_profiles(
            "DECLARED", [convention]),
        units=not_applicable,
        coordinate_ordering=ordering,
        comparison_mode=comparison_mode)


def _blank_item(source_occurrence, bindings, item_key, field_key):
    return NATIVE.build_non_assertion_item(
        source_occurrence, bindings, item_key, "SOURCE_FIELD_ABSENT",
        [field_key], [],
        detail_profile="anyonwiki-blank-table-cell-not-false@v1-candidate")


def _ring_items(
        projection, semantic, source_occurrence, bindings, artifacts,
        record, items_by_path, root, source_cache):
    page = semantic["source_documents"]["ring_list"]["path"]
    source_item, _page_raw = _bound_source_item(
        record, items_by_path, root, page, source_cache)
    raw_item_id = source_item["item_id"]
    rules = {
        row["column"]: row
        for row in semantic[
            "ring_categorifiability_status_table"]["columns"]}
    raw_fields = []
    items = []
    for field in projection["fields"]:
        column = field["column"]
        token = field["token"]
        field_key = "ring-categorifiability-status/%s" % column.lower()
        item_key = "ring-categorifiability-status:%s" % column.lower()
        if token == "":
            items.append(_blank_item(
                source_occurrence, bindings, item_key, field_key))
            continue
        raw_field = _raw_field(
            artifacts, source_occurrence, bindings,
            key=field_key, raw_item_id=raw_item_id,
            locator="losmffr/rows/%s/%s" % (
                projection["ring"], column),
            raw=token.encode("ascii"))
        raw_fields.append(raw_field)
        rule = rules[column]
        if token == "F":
            assertion_payload = _payload(artifacts, {
                "claim_kind": (
                    "independent_structure_source_negative_boolean_"
                    "over_complex"),
                "based_ring_source_key": projection["ring"],
                "structure_profile": rule["structure_profile"],
                "source_boolean": False,
                "source_token": token,
                "source_polarity": semantic[
                    "ring_categorifiability_status_table"][
                    "nonblank_token_semantics"][token],
                "source_correctness_authority_asserted": False,
                "source_nonexistence_asserted": True,
                "nonexistence_theorem_authority_asserted": False,
                "same_witness_as_other_columns_asserted": False,
            })
            items.append(_assertion(
                source_occurrence, bindings,
                item_key=item_key, field=raw_field,
                payload=assertion_payload,
                assertion_profile=rule["f_negative_assertion_profile"],
                subject_level=semantic[
                    "ring_categorifiability_status_table"]["subject_level"],
                source_subject_key=record["record_id"],
                convention="anyonwiki-losmffr-source-boolean-table@v1-candidate"))
            continue
        assertion_payload = _payload(artifacts, {
            "claim_kind": (
                "independent_structure_positive_existence_over_complex"),
            "based_ring_source_key": projection["ring"],
            "structure_profile": rule["structure_profile"],
            "source_boolean": True,
            "source_token": token,
            "source_polarity": semantic[
                "ring_categorifiability_status_table"][
                "nonblank_token_semantics"][token],
            "same_witness_as_other_columns_asserted": False,
        })
        items.append(_assertion(
            source_occurrence, bindings,
            item_key=item_key, field=raw_field,
            payload=assertion_payload,
            assertion_profile=rule["t_positive_assertion_profile"],
            subject_level=semantic[
                "ring_categorifiability_status_table"]["subject_level"],
            source_subject_key=record["record_id"],
            convention="anyonwiki-losmffr-existence-table@v1-candidate"))
    return raw_fields, items


def _category_items(
        projection, semantic, source_occurrence, bindings, artifacts,
        record, items_by_path, root, source_cache):
    page = semantic["source_documents"]["category_list"]["path"]
    source_item, _page_raw = _bound_source_item(
        record, items_by_path, root, page, source_cache)
    raw_item_id = source_item["item_id"]
    subject_level = semantic["listed_category_table"]["subject_level"]
    raw_fields = []
    items = []

    existence_field = _raw_field(
        artifacts, source_occurrence, bindings,
        key="listed-category/existence", raw_item_id=raw_item_id,
        locator="losmffc/rows/%s/%s/data-link" % (
            projection["ring"], projection["category"]),
        raw=projection["data_link"].encode("utf-8"))
    raw_fields.append(existence_field)
    existence_payload = _payload(artifacts, {
        "claim_kind": "listed_fusion_category_occurrence_exists",
        "ring_source_key": projection["ring"],
        "category_source_key": projection["category"],
        "source_boolean": True,
    })
    items.append(_assertion(
        source_occurrence, bindings,
        item_key="listed-category:existence", field=existence_field,
        payload=existence_payload,
        assertion_profile=semantic["listed_category_table"][
            "row_existence_assertion_profile"],
        subject_level=subject_level,
        source_subject_key=record["record_id"],
        convention="anyonwiki-losmffc-category-table@v1-candidate"))

    rules = {
        row["property"]: row
        for row in semantic["listed_category_table"]["properties"]}
    for field in projection["fields"]:
        name = field["property"]
        field_key = "listed-category/property/%s" % name
        item_key = "listed-category:property:%s" % name
        if not field["present"]:
            items.append(_blank_item(
                source_occurrence, bindings, item_key, field_key))
            continue
        raw_field = _raw_field(
            artifacts, source_occurrence, bindings,
            key=field_key, raw_item_id=raw_item_id,
            locator="losmffc/rows/%s/%s/property/%s" % (
                projection["ring"], projection["category"], name),
            raw=field["raw_cell"].encode("utf-8"))
        raw_fields.append(raw_field)
        property_payload = _payload(artifacts, {
            "claim_kind": (
                "property_of_listed_fusion_category_occurrence"),
            "ring_source_key": projection["ring"],
            "category_source_key": projection["category"],
            "property": name,
            "source_boolean": True,
        })
        items.append(_assertion(
            source_occurrence, bindings,
            item_key=item_key, field=raw_field,
            payload=property_payload,
            assertion_profile=rules[name]["assertion_profile"],
            subject_level=subject_level,
            source_subject_key=record["record_id"],
            convention="anyonwiki-losmffc-category-table@v1-candidate"))
    return raw_fields, items


def _modular_items(
        projection, semantic, source_occurrence, bindings, artifacts,
        record, items_by_path, root, source_cache):
    rules = semantic["fusion_ring_s_t_rows"]
    subject_level = rules["subject_level"]
    raw_fields = []
    items = []
    for kind, path, raw, tokens, assertion_profile in (
            (
                "s-matrix", projection["s_path"], projection["s_raw"],
                projection["s_tokens"], rules["s_matrix_assertion_profile"]),
            (
                "twist-row", projection["twist_path"],
                projection["twist_row_raw"], projection["twist_tokens"],
                rules["twist_row_assertion_profile"])):
        source_item, source_raw = _bound_source_item(
            record, items_by_path, root, path, source_cache)
        if kind == "s-matrix" and source_raw != raw:
            raise AnyonWikiNativeClaimRejected(
                "the modular projection changed its S-matrix bytes")
        raw_item_id = source_item["item_id"]
        field_key = "fusion-ring-s-t/%s" % kind
        raw_field = _raw_field(
            artifacts, source_occurrence, bindings,
            key=field_key, raw_item_id=raw_item_id,
            locator="fusion-ring-data/%s/block-%d/row-%d/%s" % (
                projection["ring"], projection["block"],
                projection["row"], kind),
            raw=raw)
        raw_fields.append(raw_field)
        claim_kind = (
            "fusion_ring_associated_s_matrix_tokens" if kind == "s-matrix"
            else "fusion_ring_associated_twist_row_tokens")
        assertion_payload = _payload(artifacts, {
            "claim_kind": claim_kind,
            "ring_source_key": projection["ring"],
            "block": projection["block"],
            "row": projection["row"],
            "source_tokens": tokens,
            "category_existence_asserted": False,
            "category_identity_asserted": False,
        })
        items.append(_assertion(
            source_occurrence, bindings,
            item_key="fusion-ring-s-t:%s" % kind,
            field=raw_field, payload=assertion_payload,
            assertion_profile=assertion_profile,
            subject_level=subject_level,
            source_subject_key=record["record_id"],
            convention="anyonwiki-fusion-ring-s-t-data@v1-candidate",
            comparison_mode=rules["comparison_mode"],
            coordinate_ordering=(
                "anyonwiki-fusion-ring-label-order@v1-candidate")))
    return raw_fields, items


class AnyonWikiNativeClaimCandidate:
    """In-memory, no-writer candidate profile and its exact artifact closure."""

    __slots__ = ("_profile_raw", "_artifacts")

    def __init__(self, profile, artifacts):
        self._profile_raw = CI.canonical_bytes(profile)
        self._artifacts = dict(artifacts)
        NATIVE.loads_exact_profile(self._profile_raw)
        NATIVE.validate_artifact_closure(profile, self._artifacts)

    @property
    def profile(self):
        return NATIVE.loads_exact_profile(self._profile_raw)

    @property
    def profile_raw(self):
        return bytes(self._profile_raw)

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise AnyonWikiNativeClaimRejected(
                "unknown native-claim artifact") from exc

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}


def _build_validated_record_profile(
        universe, record, *, root, semantic, semantic_raw, source_bytes,
        items_by_path, source_cache, snapshot_raw, semantic_schema_raw,
        adapter_raw):
    """Build after one exact process-local session validation."""
    record_id = record["record_id"]
    projection = _record_projection(
        record, root, semantic, source_bytes, items_by_path, source_cache)

    artifacts = {}
    record_raw = CI.canonical_bytes(record)
    source_snapshot = _artifact(
        artifacts, "anyonwiki-source-snapshot-binding@v1-candidate",
        snapshot_raw)
    source_record = _artifact(
        artifacts, "source-local-record@v1", record_raw)
    source_occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", record_id,
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + record_id.replace(":", "/")),
        source_snapshot, source_record)

    parse_envelope_raw = CI.canonical_bytes({
        "schema": PARSE_ENVELOPE_SCHEMA,
        "record_id": record_id,
        "record_kind": record["record_kind"],
        "semantic_profile_schema": semantic["schema"],
        "semantic_scope": projection["semantic_scope"],
        "projection": {
            key: value for key, value in projection.items()
            if key not in {"s_raw", "twist_row_raw"}
        },
    })
    bindings = {
        "parse_envelope": _artifact(
            artifacts, PARSE_ENVELOPE_SCHEMA, parse_envelope_raw),
        "source_schema": _artifact(
            artifacts, SEMANTIC_SCHEMA,
            semantic_schema_raw),
        "source_adapter": _artifact(
            artifacts,
            "anyonwiki-native-claim-adapter-source@v1-candidate",
            adapter_raw, media_type="text/plain"),
        "semantic_profile": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }

    if projection["semantic_scope"] == (
            "ring_categorifiability_status_cells_only"):
        raw_fields, items = _ring_items(
            projection, semantic, source_occurrence, bindings, artifacts,
            record, items_by_path, root, source_cache)
    elif projection["semantic_scope"] == (
            "listed_category_existence_and_positive_properties_only"):
        raw_fields, items = _category_items(
            projection, semantic, source_occurrence, bindings, artifacts,
            record, items_by_path, root, source_cache)
    elif projection["semantic_scope"] == (
            "fusion_ring_associated_s_t_row_only"):
        raw_fields, items = _modular_items(
            projection, semantic, source_occurrence, bindings, artifacts,
            record, items_by_path, root, source_cache)
    else:
        raise AnyonWikiNativeClaimRejected(
            "the candidate projection escaped its declared scope")

    native_item_keys = sorted(item["native_item_key"] for item in items)
    raw_field_keys = sorted(
        field["source_field_occurrence_key"] for field in raw_fields)
    source_field_keys = sorted({
        key for item in items
        for key in item["source_field_occurrence_keys"]
    })
    profile = NATIVE.build_profile(
        source_occurrence=source_occurrence,
        bindings=bindings,
        raw_fields=raw_fields,
        items=items,
        adapter_declared_native_item_keys=native_item_keys,
        adapter_declared_raw_field_occurrence_keys=raw_field_keys,
        adapter_declared_source_field_occurrence_keys=source_field_keys)
    return AnyonWikiNativeClaimCandidate(profile, artifacts)


class AnyonWikiNativeClaimSession:
    """Exact-bound process-local cache for an explicit finite record request.

    Construction validates and copies the complete source-universe envelope,
    validates the three frozen semantic documents, and builds exact indices
    once.  Per-record construction still verifies every used raw source item
    against its source-universe byte length and digest.  This object is not a
    serialized scientific artifact and does not assert that this partial lane
    covers all 2745 AnyonWiki source occurrences.
    """

    __slots__ = (
        "_universe", "_root", "_semantic", "_semantic_raw",
        "_source_bytes", "_source_cache", "_records_by_id",
        "_items_by_path", "_snapshot_raw", "_semantic_schema_raw",
        "_adapter_raw")

    def __init__(
            self, universe, *, root, artifact_root, source_registry,
            semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
        root = _resolve_root(root)
        exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact_universe, artifact_root=artifact_root,
            source_registry=source_registry)
        if exact_universe["body"]["source_id"] != "anyonwiki":
            raise AnyonWikiNativeClaimRejected(
                "the candidate adapter received another source universe")
        semantic, semantic_raw, source_bytes = load_semantic_profile(
            root, semantic_profile_path)
        records_by_id = {
            row["record_id"]: row
            for row in exact_universe["body"]["records"]}
        items_by_path = _item_by_path(exact_universe)
        if (
                len(records_by_id) !=
                len(exact_universe["body"]["records"]) or
                len(items_by_path) !=
                len(exact_universe["body"]["source_items"])):
            raise AnyonWikiNativeClaimRejected(
                "the exact source-universe indices contain aliases")
        self._universe = exact_universe
        self._root = root
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._source_bytes = dict(source_bytes)
        self._source_cache = {
            _SEMANTIC_PATH: source_bytes[role]
            for role, _SEMANTIC_PATH in (
                ("ring_list", semantic["source_documents"][
                    "ring_list"]["path"]),
                ("category_list", semantic["source_documents"][
                    "category_list"]["path"]),
                ("s_matrix_concept", semantic["source_documents"][
                    "s_matrix_concept"]["path"]))
        }
        self._records_by_id = records_by_id
        self._items_by_path = items_by_path
        self._snapshot_raw = CI.canonical_bytes(
            exact_universe["body"]["snapshot"])
        self._semantic_schema_raw = _read(SEMANTIC_SCHEMA_PATH)
        self._adapter_raw = _read(__file__)

    def supported_record_ids(self):
        """Return records in the three implemented channels, not all records."""
        supported = []
        for record_id, record in self._records_by_id.items():
            if (
                    (_RING_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "based_ring_record") or
                    (_LISTED_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "categorification_record") or
                    (_MODULAR_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "modular_data_record")):
                supported.append(record_id)
        return tuple(sorted(supported))

    def build(self, record_id):
        """Build one candidate without repeating session-wide validation."""
        try:
            record = self._records_by_id[record_id]
        except KeyError as exc:
            raise AnyonWikiNativeClaimRejected(
                "the source universe does not contain the requested record") \
                from exc
        return _build_validated_record_profile(
            self._universe, record, root=self._root,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            source_bytes=self._source_bytes,
            items_by_path=self._items_by_path,
            source_cache=self._source_cache,
            snapshot_raw=self._snapshot_raw,
            semantic_schema_raw=self._semantic_schema_raw,
            adapter_raw=self._adapter_raw)

    def build_many(self, record_ids):
        """Build an explicit finite set; this is not a completeness claim."""
        if isinstance(record_ids, (str, bytes)):
            raise AnyonWikiNativeClaimRejected(
                "bulk record request must be an explicit sequence")
        requested = list(record_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in requested) or
                len(requested) != len(set(requested))):
            raise AnyonWikiNativeClaimRejected(
                "bulk record request contains an invalid or duplicate ID")
        return {
            record_id: self.build(record_id)
            for record_id in sorted(requested)
        }


def build_record_profile(
        universe, record_id, *, root, artifact_root, source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    """Standalone one-record oracle; validates the whole input every call."""
    session = AnyonWikiNativeClaimSession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.build(record_id)


def build_record_profiles(
        universe, record_ids, *, root, artifact_root, source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    """Validate once, then build an explicit finite set in the partial lane."""
    session = AnyonWikiNativeClaimSession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.build_many(record_ids)


def frozen_source_summary(root, path=DEFAULT_SEMANTIC_PROFILE_PATH):
    """Return exact table counts for audit; this grants no scientific role."""
    semantic, _raw, source_bytes = load_semantic_profile(root, path)
    ring_counts = {column: Counter() for column in _RING_COLUMNS}
    ring_rows = 0
    for line in _decoded_lines(source_bytes["ring_list"], "ring list"):
        if "pages/FRPages/FR_" not in line:
            continue
        cells = _rightmost_cells(line, 5, "AnyonWiki ring list")
        if any(cell not in {"T", "F", ""} for cell in cells):
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki ring table summary found an unknown token")
        ring_rows += 1
        for column, token in zip(_RING_COLUMNS, cells):
            ring_counts[column][token] += 1

    property_counts = {
        name: Counter() for name in _CATEGORY_PROPERTIES}
    category_rows = 0
    rules = semantic["listed_category_table"]["properties"]
    for line in _decoded_lines(source_bytes["category_list"], "category list"):
        if "data/NumericCategories/FR_" not in line or "data_" not in line:
            continue
        cells = _rightmost_cells(line, 5, "AnyonWiki category list")
        category_rows += 1
        for rule, cell in zip(rules, cells):
            icons = _ICON.findall(cell)
            if not cell:
                property_counts[rule["property"]]["blank"] += 1
            elif icons == [rule["icon_path"]]:
                property_counts[rule["property"]]["present"] += 1
            else:
                raise AnyonWikiNativeClaimRejected(
                    "AnyonWiki category summary found an unknown icon")
    return {
        "ring_row_count": ring_rows,
        "ring_status_counts": {
            key: dict(sorted(value.items()))
            for key, value in ring_counts.items()
        },
        "listed_category_row_count": category_rows,
        "listed_category_property_counts": {
            key: dict(sorted(value.items()))
            for key, value in property_counts.items()
        },
    }
