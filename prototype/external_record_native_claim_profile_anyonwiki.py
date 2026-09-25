"""Direct AnyonWiki source interpretation for four declared channels.

This source-specific adapter consumes the already frozen source-local universe
and the pinned AnyonWiki bytes.  It inventories only:

* the five independent ring-level FC/PFC/UFC/BFC/MFC status cells;
* one listed-category existence assertion and its five displayed properties;
* one aggregate-archive category occurrence, its exact support/F/pivotal/R
  token streams, and its packaged-copy metadata;
* one fusion-ring-associated S matrix and one paired twist row.

The last subject is deliberately ring-level.  The AnyonWiki S-matrix concept
page explicitly says that a fusion-ring S matrix need not be realized by a
modular category.  No output from this module assigns a category-reference or
novelty role, identifies a category, maps an external occurrence, or grants
writer/product authority.  Aggregate-archive category occurrences do not
inherit properties from the separately listed occurrence, and finite decimal
F/R/pivotal tokens are not promoted to exact algebraic values or source-truth
authority.  Exact official
repository history binds T to a positive existential and F to the source's
negative Boolean nonexistence assertion.  This binding grants that F neither
theorem/proof authority nor authority that the source is scientifically true.
Blank remains absent.

The result has one projection, containing the original field bytes alongside
their parsed values. Ring and listed-property fields use `source_assertion`:
True is source-asserted existence/property, False is a source-asserted negative,
and None is absence. Ring columns need not share a witness. The scope names
separate exact integer N, listed occurrences, finite-decimal category tokens,
and ring-associated S/T; no projection verifies those source assertions.
Aggregate support is multiplicity-free nonzero support with implicit value 1;
its packaged individual ZIP is metadata, not another scientific assertion.
No generic raw-field/item/profile graph or retained-result conversion is needed.
"""

from collections import Counter
from copy import deepcopy
import csv
import hashlib
import io
import json
import os
import posixpath
import re
import subprocess
import zipfile

import jsonschema

import db_anyonwiki as ANYONWIKI
from autotqft.evidence import exact_json as CI
import source_universe as SOURCE


SEMANTIC_SCHEMA = "anyonwiki-native-claim-semantics@v1-candidate"
SEMANTIC_AUTHORITY = (
    "candidate_source_semantics_only_no_released_authentication_authority_"
    "no_category_reference_no_novelty_no_mapping_no_writer_no_product")
AUTHORITY = "source_projection_only_no_validity_reproduction_mapping_error_or_admission"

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
_AGGREGATE_RECORD = re.compile(
    r"^anyonwiki:aggregate-categorification:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"([0-9]+_[0-9]+_[0-9]+)$")
_MODULAR_RECORD = re.compile(
    r"^anyonwiki:modular-data:"
    r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+):"
    r"block-([0-9]+):row-([0-9]+)$")
_ICON = re.compile(r'src="(/images/[A-Za-z]+\.png)"')
_DECIMAL_TOKEN = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")

_AGGREGATE_SEMANTIC_TEXT = (
    "All numeric solutions of the pentagon and hexagon equations",
    "files can be found for the pentagon, hexagon, and pivotal structures",
    "the last two to the real and imaginary parts of the corresponding "
    "F-symbol",
    "A similar convention is used for the solutions to the hexagon and "
    "pivotal equations",
)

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
    """Load the versioned semantics and replay all exact source binds."""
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
    try:
        category_text = source_bytes["category_list"].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki category source document is not UTF-8") from exc
    if any(fragment not in category_text
           for fragment in _AGGREGATE_SEMANTIC_TEXT):
        raise AnyonWikiNativeClaimRejected(
            "the bound category page lacks aggregate numeric-data semantics")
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


def _fusion_tensor_projection(ring, raw):
    try:
        rank = int(ring.split("_")[1])
        coefficients = ANYONWIKI.parse_fusion_coefficients(
            _csv_rows(raw, "AnyonWiki exact multiplication table"), rank, ring)
    except (IndexError, ValueError) as exc:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki exact multiplication table is invalid: " + str(exc)) from exc
    return {
        "rank": rank,
        "labels": [str(label) for label in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a + 1), str(b + 1), str(c + 1), multiplicity]
            for (a, b, c), multiplicity in sorted(coefficients.items())],
        "zero_coefficients_implicit": True,
    }


def _ring_projection(
        ring, semantic, source_bytes, record, root, items_by_path,
        source_cache):
    _bound_source_item(record, items_by_path, root,
                       semantic["source_documents"]["ring_list"]["path"], source_cache)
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
    multtab_path = semantic["based_ring_exact_fusion_tensor"][
        "source_path_template"].replace("{ring}", ring)
    _multtab_item, multtab_raw = _bound_source_item(
        record, items_by_path, root, multtab_path, source_cache)
    return {
        "semantic_scope": (
            "ring_status_and_exact_fusion_tensor_detail_science_pending"),
        "ring": ring,
        "multtab_path": multtab_path,
        "multtab_raw": multtab_raw,
        "fusion_tensor": _fusion_tensor_projection(ring, multtab_raw),
        "fields": [
            {"column": column, "token": token,
             "source_assertion": {"T": True, "F": False, "": None}[token]}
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
            "source_assertion": True if present else None,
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


def _archive_handle(
        root, record, semantic, items_by_path, source_cache, archive_cache):
    relative = semantic["aggregate_archive_categories"]["archive_path"]
    source_item, raw = _bound_source_item(
        record, items_by_path, root, relative, source_cache)
    cached = archive_cache.get(relative)
    if cached is None:
        try:
            archive = zipfile.ZipFile(io.BytesIO(raw))
            infos = archive.infolist()
        except (OSError, zipfile.BadZipFile) as exc:
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki aggregate archive is not a readable ZIP") from exc
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise AnyonWikiNativeClaimRejected(
                "AnyonWiki aggregate archive repeats a member name")
        files = set()
        for info in infos:
            name = info.filename
            normalized = posixpath.normpath(name)
            if (
                    not name or "\\" in name or name.startswith("/") or
                    normalized != name.rstrip("/") or
                    any(part in ("", ".", "..")
                        for part in normalized.split("/"))):
                raise AnyonWikiNativeClaimRejected(
                    "AnyonWiki aggregate archive has a non-portable member")
            if not info.is_dir():
                files.add(name)
        cached = (source_item["item_id"], archive, frozenset(files))
        archive_cache[relative] = cached
    if cached[0] != source_item["item_id"]:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki aggregate archive item identity changed")
    return source_item, cached[1], cached[2]


def _archive_member(archive, names, name, label):
    if name not in names:
        raise AnyonWikiNativeClaimRejected(label + " is absent")
    try:
        return archive.read(name)
    except (KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        raise AnyonWikiNativeClaimRejected(label + " cannot be read") from exc


def _support_summary(raw, rank, label):
    rows = _decoded_lines(raw, label)
    seen = set()
    row_count = 0
    labels = set()
    for row_index, line in enumerate(rows, 1):
        if not line.strip():
            continue
        tokens = line.split()
        if len(tokens) != 3:
            raise AnyonWikiNativeClaimRejected(
                "%s row %d does not contain three labels" % (
                    label, row_index))
        try:
            triple = tuple(int(token) for token in tokens)
        except ValueError as exc:
            raise AnyonWikiNativeClaimRejected(
                label + " contains a noninteger support label") from exc
        if any(value < 1 or value > rank for value in triple):
            raise AnyonWikiNativeClaimRejected(
                label + " has a support label outside the ring rank")
        if triple in seen:
            raise AnyonWikiNativeClaimRejected(
                label + " repeats a multiplicity-free support triple")
        seen.add(triple)
        labels.update(triple)
        row_count += 1
    if row_count == 0 or labels != set(range(1, rank + 1)):
        raise AnyonWikiNativeClaimRejected(
            label + " has an empty or noncontiguous support-label domain")
    return {
        "source_row_count": row_count,
        "coordinate_label_count": 3,
        "source_rank": rank,
        "raw_sha256": _sha256(raw),
    }


def _numeric_solution_summary(raw, rank, coordinate_count, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimRejected(label + " is not UTF-8") from exc
    row_count = 0
    for row_index, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        tokens = line.split()
        if len(tokens) != coordinate_count + 2:
            raise AnyonWikiNativeClaimRejected(
                "%s row %d has the wrong token count" % (
                    label, row_index))
        try:
            coordinates = [int(token) for token in tokens[:coordinate_count]]
        except ValueError as exc:
            raise AnyonWikiNativeClaimRejected(
                label + " contains a noninteger coordinate label") from exc
        if any(value < 1 or value > rank for value in coordinates):
            raise AnyonWikiNativeClaimRejected(
                label + " has a coordinate label outside the ring rank")
        if any(_DECIMAL_TOKEN.fullmatch(token) is None
               for token in tokens[coordinate_count:]):
            raise AnyonWikiNativeClaimRejected(
                label + " contains a non-decimal numeric component")
        row_count += 1
    if row_count == 0:
        raise AnyonWikiNativeClaimRejected(label + " is empty")
    return {
        "source_row_count": row_count,
        "coordinate_label_count": coordinate_count,
        "numeric_component_count": 2,
        "numeric_components": ["real", "imaginary"],
        "raw_sha256": _sha256(raw),
    }


def _aggregate_projection(
        root, record, semantic, source_bytes, items_by_path, source_cache,
        archive_cache, ring, category):
    rules = semantic["aggregate_archive_categories"]
    source_item, archive, names = _archive_handle(
        root, record, semantic, items_by_path, source_cache, archive_cache)
    archive_path = rules["archive_path"]
    archive_root = rules["archive_root"]
    category_path = "%s/%s/cat_%s" % (archive_root, ring, category)
    struct_path = "%s/%s/%s_structconst.txt" % (
        archive_root, ring, ring)
    individual_path = "%s/%s/data_%s.zip" % (
        archive_root, ring, category)
    pentsol_path = "%s/%s_pentsol.txt" % (category_path, category)
    pivsol_path = "%s/%s_pivsol.txt" % (category_path, category)
    hexsol_path = "%s/%s_hexsol.txt" % (category_path, category)
    category_members = {
        name for name in names if name.startswith(category_path + "/")}
    required = {pentsol_path, pivsol_path}
    allowed = required | {hexsol_path}
    if not required.issubset(category_members) or not category_members <= allowed:
        raise AnyonWikiNativeClaimRejected(
            "AnyonWiki aggregate category member shape changed")
    has_hexsol = hexsol_path in category_members

    struct_raw = _archive_member(
        archive, names, struct_path, "aggregate structconst member")
    pentsol_raw = _archive_member(
        archive, names, pentsol_path, "aggregate pentsol member")
    pivsol_raw = _archive_member(
        archive, names, pivsol_path, "aggregate pivsol member")
    hexsol_raw = (
        _archive_member(archive, names, hexsol_path, "aggregate hexsol member")
        if has_hexsol else None)
    individual_zip_raw = _archive_member(
        archive, names, individual_path, "aggregate individual ZIP member")
    try:
        rank = int(ring.split("_")[1])
    except (IndexError, ValueError) as exc:
        raise AnyonWikiNativeClaimRejected(
            "aggregate ring key does not expose its rank") from exc
    support_summary = _support_summary(
        struct_raw, rank, "AnyonWiki aggregate structconst")
    f_summary = _numeric_solution_summary(
        pentsol_raw, rank, rules["f_symbol_coordinate_label_count"],
        "AnyonWiki aggregate pentsol")
    pivotal_summary = _numeric_solution_summary(
        pivsol_raw, rank, rules["pivotal_symbol_coordinate_label_count"],
        "AnyonWiki aggregate pivsol")
    r_summary = (
        _numeric_solution_summary(
            hexsol_raw, rank, rules["r_symbol_coordinate_label_count"],
            "AnyonWiki aggregate hexsol")
        if hexsol_raw is not None else None)

    expected_assertions = {
        "archive.category_path": category_path,
        "archive.structconst_member_sha256": support_summary["raw_sha256"],
        "archive.individual_zip_member_sha256": _sha256(individual_zip_raw),
        "archive.member_sha256:%s" % posixpath.basename(pentsol_path):
            f_summary["raw_sha256"],
        "archive.member_sha256:%s" % posixpath.basename(pivsol_path):
            pivotal_summary["raw_sha256"],
    }
    if hexsol_raw is not None:
        expected_assertions[
            "archive.member_sha256:%s" % posixpath.basename(hexsol_path)
        ] = r_summary["raw_sha256"]
    observed_assertions = {}
    for assertion in record["source_identity_assertions"]:
        if assertion["raw_item_id"] != source_item["item_id"]:
            raise AnyonWikiNativeClaimRejected(
                "aggregate identity assertion names another raw item")
        if assertion["field"] in observed_assertions:
            raise AnyonWikiNativeClaimRejected(
                "aggregate identity assertion field is duplicated")
        observed_assertions[assertion["field"]] = assertion["value"]
    if observed_assertions != expected_assertions:
        raise AnyonWikiNativeClaimRejected(
            "aggregate identity assertions differ from archive bytes")
    expected_locator = "%s!%s" % (archive_path, category_path)
    if record["source_locator"] != expected_locator:
        raise AnyonWikiNativeClaimRejected(
            "aggregate record locator differs from its archive category")

    category_page = semantic["source_documents"]["category_list"]["path"]
    page_item, _page_raw = _bound_source_item(
        record, items_by_path, root, category_page, source_cache)
    if set(record["raw_item_ids"]) != {
            source_item["item_id"], page_item["item_id"]}:
        raise AnyonWikiNativeClaimRejected(
            "aggregate record has an unhandled raw-item role")
    listed_link = "data/NumericCategories/%s/data_%s.zip" % (
        ring, category)
    listed_count = source_bytes["category_list"].count(
        listed_link.encode("utf-8"))
    if listed_count not in (0, 1):
        raise AnyonWikiNativeClaimRejected(
            "aggregate/listed occurrence relation is ambiguous")
    expected_diagnostics = [{
        "code": "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
        "raw_item_ids": [source_item["item_id"]],
    }]
    if not has_hexsol:
        expected_diagnostics.append({
            "code": "SOURCE_HEXAGON_PAYLOAD_ABSENT",
            "raw_item_ids": [source_item["item_id"]],
        })
    if listed_count == 0:
        expected_diagnostics.append({
            "code": "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE",
            "raw_item_ids": sorted([
                source_item["item_id"], page_item["item_id"]]),
        })
    expected_diagnostics.sort(
        key=lambda value: (value["code"], tuple(value["raw_item_ids"])))
    if record["source_diagnostics"] != expected_diagnostics:
        raise AnyonWikiNativeClaimRejected(
            "aggregate source diagnostics differ from exact source state")

    return {
        "semantic_scope": "aggregate_category_numeric_solution_occurrence",
        "ring": ring,
        "category": category,
        "archive_path": archive_path,
        "category_path": category_path,
        "category_path_raw": category_path.encode("utf-8"),
        "struct_path": struct_path,
        "structconst_raw": struct_raw,
        "support_summary": support_summary,
        "pentsol_path": pentsol_path,
        "pentsol_raw": pentsol_raw,
        "f_summary": f_summary,
        "pivsol_path": pivsol_path,
        "pivsol_raw": pivsol_raw,
        "pivotal_summary": pivotal_summary,
        "hexsol_path": hexsol_path,
        "hexsol_raw": hexsol_raw,
        "r_summary": r_summary,
        "individual_zip_path": individual_path,
        "individual_zip_raw": individual_zip_raw,
        "archive_raw_item_id": source_item["item_id"],
    }


def _record_projection(
        record, root, semantic, source_bytes, items_by_path, source_cache,
        archive_cache):
    record_id = record["record_id"]
    match = _RING_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "based_ring_record":
        return _ring_projection(
            match.group(1), semantic, source_bytes, record, root,
            items_by_path, source_cache)
    match = _LISTED_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        _bound_source_item(record, items_by_path, root,
                           semantic["source_documents"]["category_list"]["path"], source_cache)
        return _category_projection(
            match.group(1), match.group(2), semantic, source_bytes)
    match = _AGGREGATE_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        return _aggregate_projection(
            root, record, semantic, source_bytes, items_by_path,
            source_cache, archive_cache, match.group(1), match.group(2))
    match = _MODULAR_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "modular_data_record":
        return _modular_projection(
            root, record, items_by_path, source_cache, match.group(1),
            int(match.group(2)), int(match.group(3)))
    raise AnyonWikiNativeClaimUnsupported(
        "this candidate lane does not reinterpret the source occurrence")


def _item_by_path(universe):
    return {
        row["relative_path"]: row
        for row in universe["body"]["source_items"]
    }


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
        if len(raw) != item["byte_length"] or _sha256(raw) != item["sha256"]:
            raise AnyonWikiNativeClaimRejected(
                "a native source field differs from its source-universe bytes")
        # Private operation-local immutable bytes: bind once, then reuse.
        # Failed reads never poison a later retry after source restoration.
        source_cache[relative] = raw
    return item, raw


def _build_record(
        record, *, root, semantic, source_bytes, items_by_path,
        source_cache, archive_cache, snapshot):
    """Return the independently replayable source projection, not a second item graph."""
    projection = _record_projection(
        record, root, semantic, source_bytes, items_by_path, source_cache,
        archive_cache)
    # Preserve raw bytes in their owning projection; no mutable session
    # context escapes through the result.
    return deepcopy({
        "source_id": "anyonwiki", "record": record, "snapshot": snapshot,
        "authority": AUTHORITY, "projection": projection,
    })


class AnyonWikiNativeClaimSession:
    """Exact-bound process-local cache for an explicit finite record request.

    Construction validates and copies the complete source-universe envelope,
    validates the three frozen semantic documents, and builds exact indices
    once. Each source item's bytes are checked before entering the private
    cache; every use still checks the record/item attachment. This object is not a
    serialized scientific artifact and grants no source-correctness or
    category-identity authority for any of the 2745 source occurrences.
    """

    __slots__ = (
        "_root", "_semantic",
        "_source_bytes", "_source_cache", "_records_by_id",
        "_items_by_path", "_snapshot",
        "_archive_cache")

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
        semantic, _semantic_raw, source_bytes = load_semantic_profile(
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
        self._root = root
        self._semantic = semantic
        self._source_bytes = dict(source_bytes)
        self._source_cache = {}
        self._records_by_id = records_by_id
        self._items_by_path = items_by_path
        self._archive_cache = {}
        self._snapshot = exact_universe["body"]["snapshot"]

    def supported_record_ids(self):
        """Return all four implemented source-record channels."""
        supported = []
        for record_id, record in self._records_by_id.items():
            if (
                    (_RING_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "based_ring_record") or
                    (_LISTED_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "categorification_record") or
                    (_AGGREGATE_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "categorification_record") or
                    (_MODULAR_RECORD.fullmatch(record_id) and
                     record["record_kind"] == "modular_data_record")):
                supported.append(record_id)
        return tuple(sorted(supported))

    def build(self, record_id):
        """Interpret one record without repeating session-wide validation."""
        try:
            record = self._records_by_id[record_id]
        except KeyError as exc:
            raise AnyonWikiNativeClaimRejected(
                "the source universe does not contain the requested record") \
                from exc
        return _build_record(
            record, root=self._root,
            semantic=self._semantic,
            source_bytes=self._source_bytes,
            items_by_path=self._items_by_path,
            source_cache=self._source_cache,
            archive_cache=self._archive_cache,
            snapshot=self._snapshot)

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
