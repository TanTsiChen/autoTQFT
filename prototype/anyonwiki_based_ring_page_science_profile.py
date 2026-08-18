"""Candidate native page-science profile for one AnyonWiki based-ring record.

The profile is deliberately source-local and non-authoritative.  It binds the
complete based-ring record occurrence (listing row, detail page, three core
CSV files, and any record-attached support file), then normalizes only the
source semantics that can be read without inventing mathematics:

* page symbolic/numeric and parseable ``chars.csv`` occurrences are retained
  as source-designated character *token* tables with explicit physical order;
* the standard SL2Z sentence is a source data-availability negative only;
* criterion-bearing categorification prose retains source-negative polarity;
* an empty Categorifications body is a non-assertion;
* front-matter keywords are metadata, including the state where the tag is
  absent.

Nothing here proves a character theorem, mathematical nonexistence, source
correctness, native-profile reproduction, category identity, or product state.
"""

from collections import Counter
import csv
from functools import lru_cache
import hashlib
import io
import os
import re
import unicodedata

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import source_universe as SOURCE


ASSERTION_SCHEMA = (
    "anyonwiki-based-ring-page-science-assertion@v1-candidate")
SEMANTIC_SCHEMA = (
    "anyonwiki-based-ring-page-science-semantics@v1-candidate")
PARSE_ENVELOPE_SCHEMA = (
    "anyonwiki-based-ring-page-science-parse-envelope@v1-candidate")
SEMANTIC_AUTHORITY = (
    "candidate_source_semantics_only_no_character_theorem_no_mathematical_"
    "nonexistence_no_source_correctness_no_reproduction_no_mapping_no_writer_"
    "no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
ASSERTION_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_based_ring_page_science_assertion_v1_candidate.schema.json")

_RING = re.compile(r"^FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+$")
_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_RING_LINK = re.compile(
    rb"\{%\s*link\s+pages/FRPages/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}")
_DATA_LINK = re.compile(rb"\{%\s*link\s+([^\s%]+)\s*%\}")
_CHARACTER_DATA_LINK = re.compile(
    rb"\[\s*Character Table\s*\]\(\{%\s*link\s+([^\s%]+)\s*%\}\)")
_HEADING = re.compile(rb"(?m)^# ([^\r\n]+)\n")
_ARRAY = re.compile(
    rb"\\begin\{array\}\{\|([cr]+)\|\}\n\\hline\n"
    rb"(.*?)\\hline\n\\end\{array\}", re.S)

_SECTIONS = (
    "Fusion Rules",
    "Frobenius-Perron Dimensions",
    "Characters",
    r"Representations of $SL_2(\mathbb{Z})$",
    "Adjoint Subring",
    "Universal grading",
    "Categorifications",
    "Data",
)
_OPTIONAL_TRAILING = ("References",)
_FAMILY_SLUG = {
    "source-preamble": "source-preamble",
    "source-title": "source-title",
    "Fusion Rules": "fusion-rules",
    "Frobenius-Perron Dimensions": "frobenius-perron-dimensions",
    "Characters": "characters",
    r"Representations of $SL_2(\mathbb{Z})$": "sl2z-representations",
    "Adjoint Subring": "adjoint-subring",
    "Universal grading": "universal-grading",
    "Categorifications": "categorifications",
    "Data": "data-links",
    "References": "references",
}
_SL2Z_NEGATIVE = (
    "This fusion ring does not provide any representations of "
    r"$SL_2(\mathbb{Z}).$")

_SEMANTIC_PROFILE = {
    "schema": SEMANTIC_SCHEMA,
    "authority": SEMANTIC_AUTHORITY,
    "source_id": "anyonwiki",
    "record_kind": "based_ring_record",
    "semantic_scope": (
        "complete_record_occurrence_with_character_tokens_sl2z_availability_"
        "and_categorification_section_candidate_semantics"),
    "character_policy": {
        "page_symbolic_role": "exact_source_token_occurrence_only",
        "page_numeric_role": "finite_precision_source_token_occurrence",
        "chars_csv_standard_role": "finite_precision_source_token_occurrence",
        "chars_csv_multiline_role": (
            "lossless_source_token_grid_no_numeric_interpretation"),
        "multiline_chars_csv_numeric_interpretation": "unresolved",
        "complete_irreducible_table_claimed": False,
        "common_eigenvector_interpretation_claimed": False,
        "cross_occurrence_alignment_claimed": False,
    },
    "sl2z_policy": {
        "negative_sentence_role": "source_data_availability_negative_only",
        "mathematical_nonexistence_claimed": False,
        "displayed_value_semantics_in_this_slice": "unresolved",
    },
    "categorification_policy": {
        "empty_body": "NONASSERTION",
        "criterion_negative": "source_polarity_only_no_theorem",
        "positive_or_manual_prose": "SOURCE_SEMANTICS_UNRESOLVED",
    },
    "keyword_policy": {
        "role": "metadata_only",
        "missing_tag_is_scientific_negative": False,
    },
    "source_correctness_authority": False,
    "native_profile_reproduction_authority": False,
    "mapping_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class AnyonWikiPageScienceRejected(ValueError):
    """Exact source projection or candidate accounting failed closed."""


class AnyonWikiPageScienceOperationalUnavailable(RuntimeError):
    """Pinned source bytes are unavailable; this is not a science verdict."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _portable_text(raw, label):
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiPageScienceRejected(label + " is not UTF-8") from exc
    if (
            unicodedata.normalize("NFC", value) != value or
            any(ord(character) < 32 and character not in "\n\t"
                for character in value)):
        raise AnyonWikiPageScienceRejected(label + " is not portable text")
    return value


def _resolve_root(configured):
    candidates = [configured]
    if configured:
        candidates.append(os.path.join(configured, "anyonwiki.github.io"))
    for candidate in candidates:
        if candidate and os.path.isfile(
                os.path.join(candidate, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(candidate)
    raise AnyonWikiPageScienceOperationalUnavailable(
        "cannot resolve the pinned AnyonWiki checkout")


def _schema_document():
    try:
        return CI.loads_exact_json(_read(ASSERTION_SCHEMA_PATH).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiPageScienceRejected(
            "page-science assertion schema is not exact JSON") from exc


def _validate_payload(payload):
    try:
        CI.canonical_bytes(payload)
        jsonschema.Draft202012Validator(_schema_document()).validate(payload)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiPageScienceRejected(
            "page-science assertion payload is invalid") from exc
    return payload


def _artifact(artifacts, artifact_schema, raw, *, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        artifact_schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise AnyonWikiPageScienceRejected(
            "content artifact identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = bytes(raw)
    return reference


def _payload_artifact(artifacts, payload):
    _validate_payload(payload)
    return _artifact(artifacts, ASSERTION_SCHEMA, CI.canonical_bytes(payload))


def _normalized_body(raw):
    return " ".join(_portable_text(raw, "source section body").split())


def _frontmatter(preamble):
    text = _portable_text(preamble, "page front matter")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise AnyonWikiPageScienceRejected(
            "page front matter has no exact delimiter")
    end = text.find("\n---\n", 4)
    lines = text[4:end].splitlines()
    pairs = []
    for line in lines:
        if ":" not in line:
            raise AnyonWikiPageScienceRejected(
                "page front matter escaped key/value syntax")
        key, value = line.split(":", 1)
        if not key or key.strip() != key:
            raise AnyonWikiPageScienceRejected(
                "page front-matter key is not canonical")
        pairs.append((key, value.strip()))
    keys = [key for key, _value in pairs]
    if len(keys) != len(set(keys)):
        raise AnyonWikiPageScienceRejected(
            "page front matter repeats a key")
    keyword_values = [value for key, value in pairs if key == "keywords"]
    if len(keyword_values) > 1:
        raise AnyonWikiPageScienceRejected("page repeats its keyword tag")
    if keyword_values:
        source_token = keyword_values[0]
        tokens = [token.strip() for token in source_token.split(",")]
        if not source_token or any(not token for token in tokens):
            raise AnyonWikiPageScienceRejected(
                "keyword metadata contains an empty token")
        state = "PRESENT_METADATA"
    else:
        source_token = ""
        tokens = []
        state = "ABSENT_METADATA_TAG_NOT_SCIENTIFIC_NEGATIVE"
    return {
        "schema": "anyonwiki-page-keyword-metadata@v1-candidate",
        "state": state,
        "source_token": source_token,
        "ordered_tokens": tokens,
        "scientific_assertion": False,
        "scientific_negative": False,
    }


def _page_segments(raw, ring):
    if not isinstance(raw, bytes) or not raw or b"\r" in raw:
        raise AnyonWikiPageScienceRejected(
            "based-ring page bytes or newline convention changed")
    _portable_text(raw, "based-ring page")
    matches = list(_HEADING.finditer(raw))
    if len(matches) not in (len(_SECTIONS) + 1, len(_SECTIONS) + 2):
        raise AnyonWikiPageScienceRejected(
            "based-ring page heading count changed")
    names = [
        _portable_text(match.group(1), "page heading") for match in matches]
    if tuple(names[1:1 + len(_SECTIONS)]) != _SECTIONS:
        raise AnyonWikiPageScienceRejected(
            "based-ring scientific sections are missing or reordered")
    if tuple(names[1 + len(_SECTIONS):]) not in ((), _OPTIONAL_TRAILING):
        raise AnyonWikiPageScienceRejected(
            "based-ring page has an unregistered trailing section")
    pieces = [{
        "family": "source-preamble",
        "field_key": "page/source-preamble",
        "raw": raw[:matches[0].start()],
        "body": raw[:matches[0].start()],
    }]
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        family = "source-title" if index == 0 else names[index]
        pieces.append({
            "family": family,
            "field_key": "page/" + _FAMILY_SLUG[family],
            "raw": raw[match.start():end],
            "body": raw[match.end():end],
        })
    if any(not piece["raw"] for piece in pieces):
        raise AnyonWikiPageScienceRejected(
            "page partition contains an empty physical occurrence")
    if b"".join(piece["raw"] for piece in pieces) != raw:
        raise AnyonWikiPageScienceRejected("page partition is not lossless")
    if len({piece["field_key"] for piece in pieces}) != len(pieces):
        raise AnyonWikiPageScienceRejected("page field keys are not unique")
    return pieces, names[0], _frontmatter(pieces[0]["raw"])


def _table(raw, rank, role):
    match = _ARRAY.fullmatch(raw)
    expected_spec = (b"c" if role == "PAGE_SYMBOLIC" else b"r") * rank
    if match is None or match.group(1) != expected_spec:
        raise AnyonWikiPageScienceRejected(
            "character table escaped its rank-shaped source grammar")
    partitions = match.group(2).split(b"\\hline\n")
    if len(partitions) != 2:
        raise AnyonWikiPageScienceRejected(
            "character table header/body partition changed")

    def rows(block):
        result = []
        for raw_row in block.split(b"\\\\\n"):
            raw_row = raw_row.strip()
            if not raw_row:
                continue
            cells = [
                _portable_text(cell.strip(), "character table token")
                for cell in raw_row.split(b"&")]
            if len(cells) != rank or any(not cell for cell in cells):
                raise AnyonWikiPageScienceRejected(
                    "character table row has the wrong token count")
            result.append(cells)
        return result

    headers = rows(partitions[0])
    values = rows(partitions[1])
    if len(headers) != 1 or not values:
        raise AnyonWikiPageScienceRejected(
            "character table lacks one header or a value row")
    labels = []
    for token in headers[0]:
        label = re.fullmatch(r"\\mathbf\{([0-9]+)\}", token)
        if label is None:
            raise AnyonWikiPageScienceRejected(
                "character table header is not a basis-label token")
        labels.append(label.group(1))
    if sorted(map(int, labels)) != list(range(1, rank + 1)):
        raise AnyonWikiPageScienceRejected(
            "character table header is not a basis-label permutation")
    return {"column_order": labels, "rows": values}


def _character_projection(segment, rank):
    matches = list(_ARRAY.finditer(segment["raw"]))
    if len(matches) != 2:
        raise AnyonWikiPageScienceRejected(
            "Characters section does not contain exactly two arrays")
    symbolic = _table(matches[0].group(0), rank, "PAGE_SYMBOLIC")
    numeric = _table(matches[1].group(0), rank, "PAGE_NUMERIC")
    if (
            symbolic["column_order"] != numeric["column_order"] or
            len(symbolic["rows"]) != len(numeric["rows"])):
        raise AnyonWikiPageScienceRejected(
            "page symbolic/numeric physical shapes disagree")
    pieces = []
    cursor = 0
    roles = ("symbolic-table", "numeric-table")
    for ordinal, (match, role) in enumerate(zip(matches, roles)):
        if match.start() > cursor:
            pieces.append({
                "family": "Characters",
                "field_key": "page/characters/context-%d" % ordinal,
                "raw": segment["raw"][cursor:match.start()],
                "body": segment["raw"][cursor:match.start()],
                "character_role": "CONTEXT",
            })
        pieces.append({
            "family": "Characters",
            "field_key": "page/characters/" + role,
            "raw": match.group(0),
            "body": match.group(0),
            "character_role": roles[ordinal].upper().replace("-", "_"),
        })
        cursor = match.end()
    if cursor < len(segment["raw"]):
        pieces.append({
            "family": "Characters",
            "field_key": "page/characters/context-2",
            "raw": segment["raw"][cursor:],
            "body": segment["raw"][cursor:],
            "character_role": "CONTEXT",
        })
    if b"".join(piece["raw"] for piece in pieces) != segment["raw"]:
        raise AnyonWikiPageScienceRejected(
            "character occurrence partition is not lossless")
    return pieces, symbolic, numeric


def _csv_character_projection(raw, rank):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "\r" in text:
        return None
    rows = []
    try:
        for physical_line in text.splitlines():
            if not physical_line.strip():
                return None
            parsed = list(csv.reader(
                io.StringIO(physical_line), skipinitialspace=True, strict=True))
            if len(parsed) != 1:
                return None
            tokens = [token.strip() for token in parsed[0]]
            if len(tokens) != rank or any(not token for token in tokens):
                return None
            if any(
                    unicodedata.normalize("NFC", token) != token or
                    any(ord(character) < 32 for character in token)
                    for token in tokens):
                return None
            rows.append(tokens)
    except csv.Error:
        return None
    return rows or None


_MULTILINE_LEADING_INTEGER_SOURCE_TOKEN = re.compile(
    rb" +-[0-9]+\n[^,\n]*10 +[^,\n]*I")


def _multiline_source_token_layout(raw):
    """Classify one exact token without interpreting its numeric content."""
    if not raw or b"\r" in raw or b"\t" in raw or b"," in raw:
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if (
            unicodedata.normalize("NFC", text) != text or
            any(ord(character) < 32 and character != "\n"
                for character in text)):
        return None
    if b"\n" not in raw:
        if raw != raw.strip(b" "):
            return None
        return "SINGLE_PHYSICAL_LINE"
    if _MULTILINE_LEADING_INTEGER_SOURCE_TOKEN.fullmatch(raw) is None:
        return None
    baseline = raw.split(b"\n", 1)[1]
    if baseline != baseline.strip(b" "):
        return None
    return "TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"


def _multiline_row_candidate(raw, rank):
    if raw.count(b",") != rank - 1 or raw.count(b", ") != rank - 1:
        return None
    tokens = raw.split(b", ")
    if len(tokens) != rank:
        return None
    layouts = [_multiline_source_token_layout(token) for token in tokens]
    if any(layout is None for layout in layouts):
        return None
    return tokens, layouts


def _reconstruct_multiline_source_token_grid(grid):
    rows = []
    for tokens, terminator in zip(
            grid["source_token_rows"], grid["row_terminators"]):
        try:
            raw = b", ".join(token.encode("utf-8") for token in tokens)
        except UnicodeEncodeError as exc:  # pragma: no cover - schema guard.
            raise AnyonWikiPageScienceRejected(
                "multiline source token is not UTF-8") from exc
        if terminator == "LF":
            raw += b"\n"
        elif terminator != "NONE":
            raise AnyonWikiPageScienceRejected(
                "multiline row terminator is unregistered")
        rows.append(raw)
    return b"".join(rows)


def _lossless_multiline_csv_character_projection(raw, rank):
    """Return the unique strict line-partitioned token grid, or unresolved.

    This fallback is used only after the ordinary one-physical-line CSV parser
    fails.  A second complete partition is sufficient to prove ambiguity, so
    the dynamic program retains at most the two logically distinct witnesses.
    """
    if (
            type(rank) is not int or rank < 1 or
            not isinstance(raw, bytes) or not raw or b"\r" in raw or
            raw.count(b",") != rank * (rank - 1) or
            raw.count(b", ") != rank * (rank - 1)):
        return None
    try:
        _portable_text(raw, "multiline chars source occurrence")
    except AnyonWikiPageScienceRejected:
        return None
    final_lf = raw.endswith(b"\n")
    physical_lines = (
        raw[:-1].split(b"\n") if final_lf else raw.split(b"\n"))
    if len(physical_lines) < rank or any(not line for line in physical_lines):
        return None
    line_count = len(physical_lines)

    @lru_cache(maxsize=None)
    def partitions(first_line, row_ordinal):
        if row_ordinal == rank:
            return ((),) if first_line == line_count else ()
        remaining_rows = rank - row_ordinal - 1
        latest_last = line_count - remaining_rows - 1
        witnesses = []
        for last_line in range(first_line, latest_last + 1):
            candidate = _multiline_row_candidate(
                b"\n".join(physical_lines[first_line:last_line + 1]), rank)
            if candidate is None:
                continue
            for suffix in partitions(last_line + 1, row_ordinal + 1):
                witnesses.append(((first_line, last_line, candidate),) + suffix)
                if len(witnesses) == 2:
                    return tuple(witnesses)
        return tuple(witnesses)

    solutions = partitions(0, 0)
    if len(solutions) != 1:
        return None
    selected = solutions[0]
    if not any(
            layout == "TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"
            for _first, _last, (_tokens, layouts) in selected
            for layout in layouts):
        return None
    grid = {
        "source_token_rows": [[
            _portable_text(token, "multiline chars source token")
            for token in candidate[0]]
            for _first, _last, candidate in selected],
        "source_token_layout_rows": [candidate[1]
                                     for _first, _last, candidate in selected],
        "row_physical_line_spans": [{
            "first_line": first + 1,
            "last_line": last + 1,
        } for first, last, _candidate in selected],
        "row_terminators": [
            "LF" if last + 1 < line_count or final_lf else "NONE"
            for _first, last, _candidate in selected],
    }
    if _reconstruct_multiline_source_token_grid(grid) != raw:
        raise AnyonWikiPageScienceRejected(
            "unique multiline token grid did not reconstruct exact source")
    return grid


def _categorification(body):
    statement = _normalized_body(body)
    if not statement:
        return {"branch": "SOURCE_FIELD_ABSENT"}
    patterns = (
        ("UNITARY_CATEGORIFICATION",
         re.compile(r"^This fusion ring has no unitary categorifications because (.+)$")),
        ("PIVOTAL_CATEGORIFICATION",
         re.compile(r"^This fusion ring has no pivotal categorifications because (.+)$")),
        ("FUSION_CATEGORIFICATION",
         re.compile(r"^This fusion ring has no categorifications because (.+)$")),
    )
    for scope, pattern in patterns:
        match = pattern.fullmatch(statement)
        if match is not None:
            return {
                "branch": "SOURCE_NEGATIVE_CRITERION_ASSERTION",
                "scope": scope,
                "statement": statement,
                "criterion_source_token": match.group(1),
            }
    return {
        "branch": "POSITIVE_OR_MANUAL_SCIENTIFIC_ASSERTIONS",
        "statement": statement,
    }


def _listing_row(raw, ring):
    marker = ("pages/FRPages/%s.md" % ring).encode("ascii")
    rows = [line for line in raw.splitlines(keepends=True) if marker in line]
    if len(rows) != 1 or _RING_LINK.findall(rows[0]) != [ring.encode("ascii")]:
        raise AnyonWikiPageScienceRejected(
            "ring listing does not contain one exact page-link row")
    return rows[0]


def _source_item(items_by_path, record, root, relative):
    try:
        item = items_by_path[relative]
    except KeyError as exc:
        raise AnyonWikiPageScienceRejected(
            "based-ring source item is absent from the source universe") from exc
    if (
            item["item_id"] not in record["raw_item_ids"] or
            record["record_id"] not in item["record_ids"]):
        raise AnyonWikiPageScienceRejected(
            "source item and based-ring record attachment disagree")
    raw = _read(os.path.join(root, *relative.split("/")))
    if (len(raw), _sha256(raw)) != (item["byte_length"], item["sha256"]):
        raise AnyonWikiPageScienceRejected(
            "pinned source item bytes differ from the source universe")
    return item, raw


def _character_payload(record_id, ring, role, rank, columns, rows):
    if role == "PAGE_SYMBOLIC":
        semantics = (
            "EXACT_SOURCE_TOKEN_OCCURRENCE_NO_MATHEMATICAL_EXACTNESS")
        column_semantics = "PAGE_DISPLAYED_BASIS_LABEL_ORDER"
    elif role == "PAGE_NUMERIC":
        semantics = "FINITE_PRECISION_SOURCE_TOKEN_OCCURRENCE"
        column_semantics = "PAGE_DISPLAYED_BASIS_LABEL_ORDER"
    else:
        semantics = "FINITE_PRECISION_SOURCE_TOKEN_OCCURRENCE"
        column_semantics = (
            "CSV_PHYSICAL_COLUMN_ORDINALS_NO_BASIS_MAPPING_ASSERTED")
    payload = {
        "schema": ASSERTION_SCHEMA,
        "claim_kind": "source_designated_character_token_table_occurrence",
        "source_id": "anyonwiki",
        "source_record_id": record_id,
        "ring_source_key": ring,
        "occurrence_role": role,
        "source_token_semantics": semantics,
        "rank": rank,
        "row_count": len(rows),
        "column_count": rank,
        "row_order": ["source-row-%d" % (index + 1)
                      for index in range(len(rows))],
        "column_order": list(columns),
        "column_order_semantics": column_semantics,
        "source_token_rows": rows,
        "source_designates_occurrence_as_character_table": True,
        "mathematical_value_exactness_asserted": False,
        "complete_irreducible_character_table_asserted": False,
        "common_fusion_matrix_eigenvector_interpretation_asserted": False,
        "cross_occurrence_row_alignment_asserted": False,
        "cross_occurrence_column_alignment_asserted": False,
    }
    return _validate_payload(payload)


def _lossless_multiline_character_payload(
        record_id, ring, rank, grid, raw):
    payload = {
        "schema": ASSERTION_SCHEMA,
        "claim_kind": (
            "source_designated_lossless_multiline_character_token_grid_"
            "occurrence"),
        "source_id": "anyonwiki",
        "source_record_id": record_id,
        "ring_source_key": ring,
        "occurrence_role": "CHARS_CSV",
        "source_token_semantics": (
            "LOSSLESS_MULTILINE_SOURCE_TOKEN_GRID_NO_NUMERIC_"
            "INTERPRETATION"),
        "rank": rank,
        "row_count": len(grid["source_token_rows"]),
        "column_count": rank,
        "row_order": ["source-row-%d" % (index + 1)
                      for index in range(len(grid["source_token_rows"]))],
        "column_order": ["csv-column-%d" % (index + 1)
                         for index in range(rank)],
        "column_order_semantics": (
            "CSV_PHYSICAL_COLUMN_ORDINALS_NO_BASIS_MAPPING_ASSERTED"),
        "source_token_rows": grid["source_token_rows"],
        "source_token_layout_rows": grid["source_token_layout_rows"],
        "row_physical_line_spans": grid["row_physical_line_spans"],
        "row_terminators": grid["row_terminators"],
        "source_raw_byte_count": len(raw),
        "source_raw_sha256": _sha256(raw),
        "source_token_grid_reconstructs_exact_raw": True,
        "partition_state": (
            "UNIQUE_UNDER_STRICT_MULTILINE_SOURCE_TOKEN_GRAMMAR"),
        "numeric_interpretation_state": "UNRESOLVED",
        "source_designates_occurrence_as_character_table": True,
        "mathematical_value_exactness_asserted": False,
        "complete_irreducible_character_table_asserted": False,
        "common_fusion_matrix_eigenvector_interpretation_asserted": False,
        "cross_occurrence_row_alignment_asserted": False,
        "cross_occurrence_column_alignment_asserted": False,
        "source_correctness_authority": False,
    }
    expected_first_line = 1
    spans_are_exact = True
    layouts_are_exact = True
    for rows, layouts, span in zip(
            grid["source_token_rows"],
            grid["source_token_layout_rows"],
            grid["row_physical_line_spans"]):
        expected_last_line = expected_first_line + sum(
            token.count("\n") for token in rows)
        spans_are_exact = spans_are_exact and span == {
            "first_line": expected_first_line,
            "last_line": expected_last_line,
        }
        expected_first_line = expected_last_line + 1
        layouts_are_exact = layouts_are_exact and all(
            _multiline_source_token_layout(token.encode("utf-8")) == layout
            for token, layout in zip(rows, layouts))
    if (
            len(grid["source_token_rows"]) != rank or
            any(len(row) != rank for row in grid["source_token_rows"]) or
            len(grid["source_token_layout_rows"]) != rank or
            any(len(row) != rank
                for row in grid["source_token_layout_rows"]) or
            len(grid["row_physical_line_spans"]) != rank or
            len(grid["row_terminators"]) != rank or
            not spans_are_exact or not layouts_are_exact or
            _reconstruct_multiline_source_token_grid(grid) != raw):
        raise AnyonWikiPageScienceRejected(
            "multiline character payload is not an exact rank-shaped grid")
    return _validate_payload(payload)


def _projection(record, items_by_path, root):
    match = _RECORD.fullmatch(record["record_id"])
    if match is None or record["record_kind"] != "based_ring_record":
        raise AnyonWikiPageScienceRejected(
            "page-science profile requires one based-ring record")
    ring = match.group(1)
    rank = int(ring.split("_")[1])
    core_paths = {
        "listing": "pages/Lists/losmffr.md",
        "page": "pages/FRPages/%s.md" % ring,
        "chars": "data/FusionRings/%s/chars.csv" % ring,
        "multtab": "data/FusionRings/%s/multtab.csv" % ring,
        "qdims": "data/FusionRings/%s/qdims.csv" % ring,
    }
    item_by_id = {item["item_id"]: item for item in items_by_path.values()}
    try:
        attached_paths = {
            item_by_id[item_id]["relative_path"]
            for item_id in record["raw_item_ids"]}
    except KeyError as exc:
        raise AnyonWikiPageScienceRejected(
            "based-ring record references an unknown source item") from exc
    missing = set(core_paths.values()) - attached_paths
    extras = attached_paths - set(core_paths.values())
    extra_pattern = re.compile(
        r"^data/NumericCategories/%s/%s_structconst\.txt$" %
        (re.escape(ring), re.escape(ring)))
    if missing or any(extra_pattern.fullmatch(path) is None for path in extras):
        raise AnyonWikiPageScienceRejected(
            "based-ring record raw-item closure is incomplete or untyped")

    source = {}
    for role, path in core_paths.items():
        source[role] = _source_item(items_by_path, record, root, path)
    source["extra_support"] = [
        (path, *_source_item(items_by_path, record, root, path))
        for path in sorted(extras)]

    listing_row = _listing_row(source["listing"][1], ring)
    page_pieces, title, keyword_metadata = _page_segments(
        source["page"][1], ring)
    by_family = {piece["family"]: piece for piece in page_pieces}
    if len(by_family) != len(page_pieces):
        raise AnyonWikiPageScienceRejected(
            "page contains a repeated top-level field family")
    character_pieces, symbolic, numeric = _character_projection(
        by_family["Characters"], rank)
    expanded_page_pieces = []
    for piece in page_pieces:
        if piece["family"] == "Characters":
            expanded_page_pieces.extend(character_pieces)
        else:
            expanded_page_pieces.append(piece)
    if b"".join(piece["raw"] for piece in expanded_page_pieces) != source["page"][1]:
        raise AnyonWikiPageScienceRejected(
            "expanded page occurrence partition is not lossless")

    csv_rows = _csv_character_projection(source["chars"][1], rank)
    csv_multiline_grid = (
        None if csv_rows is not None else
        _lossless_multiline_csv_character_projection(
            source["chars"][1], rank))
    sl2z = _normalized_body(by_family[
        r"Representations of $SL_2(\mathbb{Z})$"]["body"])
    sl2z_branch = (
        "SOURCE_DATA_AVAILABILITY_NEGATIVE" if sl2z == _SL2Z_NEGATIVE else
        "SOURCE_ASSOCIATED_DATA_PRESENT_VALUES_UNRESOLVED")
    categorification = _categorification(by_family["Categorifications"]["body"])
    data_links = [
        _portable_text(value, "page data link")
        for value in _DATA_LINK.findall(by_family["Data"]["body"])]
    character_data_links = [
        _portable_text(value, "page Character Table link")
        for value in _CHARACTER_DATA_LINK.findall(
            by_family["Data"]["body"])]
    expected_core_links = [core_paths[key] for key in ("chars", "multtab", "qdims")]
    if any(data_links.count(path) != 1 for path in expected_core_links):
        raise AnyonWikiPageScienceRejected(
            "page Data section does not bind each core CSV exactly once")
    if character_data_links != [core_paths["chars"]]:
        raise AnyonWikiPageScienceRejected(
            "page does not designate the exact chars occurrence as Character Table")

    return {
        "ring": ring,
        "rank": rank,
        "record_id": record["record_id"],
        "core_paths": core_paths,
        "source": source,
        "listing_row": listing_row,
        "page_pieces": expanded_page_pieces,
        "page_title_source_token": title,
        "keyword_metadata": keyword_metadata,
        "symbolic": symbolic,
        "numeric": numeric,
        "csv_rows": csv_rows,
        "csv_multiline_grid": csv_multiline_grid,
        "sl2z_statement": sl2z,
        "sl2z_branch": sl2z_branch,
        "categorification": categorification,
        "data_links": data_links,
    }


def _parse_envelope(projection):
    source = projection["source"]
    paths = []
    for role in ("listing", "page", "chars", "multtab", "qdims"):
        item, raw = source[role]
        paths.append({
            "relative_path": item["relative_path"],
            "raw_item_id": item["item_id"],
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    for path, item, raw in source["extra_support"]:
        paths.append({
            "relative_path": path,
            "raw_item_id": item["item_id"],
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "source_id": "anyonwiki",
        "source_record_id": projection["record_id"],
        "ring_source_key": projection["ring"],
        "rank": projection["rank"],
        "record_raw_item_occurrences": sorted(
            paths, key=lambda row: row["relative_path"]),
        "listing_row": {
            "byte_count": len(projection["listing_row"]),
            "sha256": _sha256(projection["listing_row"]),
        },
        "page": {
            "byte_count": len(source["page"][1]),
            "sha256": _sha256(source["page"][1]),
            "ordered_piece_bindings": [{
                "source_field_occurrence_key": piece["field_key"],
                "byte_count": len(piece["raw"]),
                "sha256": _sha256(piece["raw"]),
            } for piece in projection["page_pieces"]],
            "ordered_pieces_reconstruct_exact_page": True,
            "title_source_token": projection["page_title_source_token"],
        },
        "keywords": projection["keyword_metadata"],
        "characters": {
            "page_symbolic_row_count": len(projection["symbolic"]["rows"]),
            "page_numeric_row_count": len(projection["numeric"]["rows"]),
            "chars_csv_parse_state": (
                "FINITE_PRECISION_TOKEN_TABLE_PARSED" if
                projection["csv_rows"] is not None else
                "LOSSLESS_MULTILINE_SOURCE_TOKEN_GRID_PARSED" if
                projection["csv_multiline_grid"] is not None else
                "SOURCE_PARSE_UNRESOLVED"),
            "chars_csv_row_count": (
                len(projection["csv_rows"]) if
                projection["csv_rows"] is not None else
                len(projection["csv_multiline_grid"]["source_token_rows"])
                if projection["csv_multiline_grid"] is not None else None),
            "chars_csv_numeric_interpretation_state": (
                "UNRESOLVED" if
                projection["csv_multiline_grid"] is not None else
                "NOT_ASSERTED_BY_THIS_PROFILE"),
            "cross_occurrence_alignment_asserted": False,
        },
        "sl2z_branch": projection["sl2z_branch"],
        "categorification_branch": projection["categorification"]["branch"],
        "core_data_links": sorted(
            projection["core_paths"][key]
            for key in ("chars", "multtab", "qdims")),
        "all_data_link_targets": projection["data_links"],
        "complete_record_occurrence_bound": True,
        "source_correctness_authority": False,
        "native_profile_reproduction_authority": False,
        "mapping_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _raw_field(artifacts, occurrence, bindings, item, key, raw, schema):
    reference = _artifact(
        artifacts, schema, raw, media_type="text/plain")
    return NATIVE.build_raw_field(
        occurrence, bindings,
        "based-ring/%s/%s" % (
            occurrence["source_local_occurrence_id"].rsplit(":", 1)[1], key),
        item["item_id"],
        NATIVE.build_field_locator(
            "source-specific-logical-key@v1", key),
        reference)


def _assertion_item(
        artifacts, occurrence, bindings, field, *, key, profile, payload,
        comparison_mode, ordering):
    return NATIVE.build_assertion_item(
        occurrence, bindings, key,
        [field["source_field_occurrence_key"]], [field["raw_field_id"]],
        assertion_profile=profile,
        assertion_payload=_payload_artifact(artifacts, payload),
        subject_level="external-source-based-ring-record@v1-candidate",
        source_subject_key=occurrence["source_local_occurrence_id"],
        epistemic_qualifier="source-designation-only@v1-candidate",
        conventions=NATIVE.explicit_profiles("DECLARED", [
            "anyonwiki-page-and-data-source-token-convention@v1-candidate"]),
        units=NATIVE.explicit_profiles("NOT_APPLICABLE"),
        coordinate_ordering=NATIVE.explicit_profiles("DECLARED", [ordering]),
        comparison_mode=comparison_mode)


def _nonassertion_item(
        occurrence, bindings, fields, *, key, kind, detail,
        source_field_keys=None, evidence=()):
    if source_field_keys is None:
        source_field_keys = [
            field["source_field_occurrence_key"] for field in fields]
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, key, kind, source_field_keys,
        [field["raw_field_id"] for field in fields],
        detail_profile=detail, evidence_artifacts=evidence)


class AnyonWikiPageScienceCandidate:
    """Immutable in-memory candidate and its complete exact-byte closure."""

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

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise AnyonWikiPageScienceRejected(
                "unknown page-science artifact") from exc


def _build(record, projection, universe, adapter_raw):
    artifacts = {}
    snapshot_raw = CI.canonical_bytes(universe["body"]["snapshot"])
    record_raw = CI.canonical_bytes(record)
    source_occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", record["record_id"],
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + record["record_id"].replace(":", "/")),
        _artifact(
            artifacts, "anyonwiki-source-snapshot-binding@v1-candidate",
            snapshot_raw),
        _artifact(artifacts, "source-local-record@v1", record_raw))

    semantic_raw = CI.canonical_bytes(_SEMANTIC_PROFILE)
    parse_raw = CI.canonical_bytes(_parse_envelope(projection))
    bindings = {
        "parse_envelope": _artifact(
            artifacts, PARSE_ENVELOPE_SCHEMA, parse_raw),
        "source_schema": _artifact(
            artifacts,
            "anyonwiki-based-ring-page-science-assertion-schema@v1-candidate",
            _read(ASSERTION_SCHEMA_PATH)),
        "source_adapter": _artifact(
            artifacts,
            "anyonwiki-based-ring-page-science-adapter-source@v1-candidate",
            adapter_raw, media_type="text/plain"),
        "semantic_profile": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }

    raw_fields = []
    fields = {}
    ring = projection["ring"]
    source = projection["source"]

    def add_field(key, item, raw, schema):
        field = _raw_field(
            artifacts, source_occurrence, bindings, item, key, raw, schema)
        if key in fields:
            raise AnyonWikiPageScienceRejected("raw field key repeated")
        fields[key] = field
        raw_fields.append(field)
        return field

    add_field(
        "listing/row", source["listing"][0], projection["listing_row"],
        "anyonwiki-based-ring-listing-row-occurrence@v1-candidate")
    for piece in projection["page_pieces"]:
        add_field(
            piece["field_key"], source["page"][0], piece["raw"],
            "anyonwiki-based-ring-page-field-occurrence@v1-candidate")
    for role in ("chars", "multtab", "qdims"):
        add_field(
            "csv/" + role, source[role][0], source[role][1],
            "anyonwiki-based-ring-%s-csv-occurrence@v1-candidate" % role)
    for ordinal, (path, item, raw) in enumerate(source["extra_support"], 1):
        add_field(
            "extra-support/%d" % ordinal, item, raw,
            "anyonwiki-based-ring-attached-support-occurrence@v1-candidate")

    items = []
    items.append(_nonassertion_item(
        source_occurrence, bindings, [fields["listing/row"]],
        key="record-support:listing-row",
        kind="SOURCE_SEMANTICS_UNRESOLVED",
        detail="anyonwiki-listing-science-owned-by-prior-profile@v1-candidate"))

    keyword_reference = _artifact(
        artifacts, "anyonwiki-page-keyword-metadata@v1-candidate",
        CI.canonical_bytes(projection["keyword_metadata"]))
    items.append(_nonassertion_item(
        source_occurrence, bindings, [fields["page/source-preamble"]],
        key="page-science:keywords-metadata",
        kind="SOURCE_METADATA_NONASSERTION",
        detail="anyonwiki-keywords-metadata-not-scientific-polarity@v1-candidate",
        evidence=[keyword_reference]))

    unresolved_page_keys = (
        "page/source-title", "page/fusion-rules",
        "page/frobenius-perron-dimensions", "page/adjoint-subring",
        "page/universal-grading")
    for key in unresolved_page_keys:
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields[key]],
            key="page-science:outside-slice:" + key.rsplit("/", 1)[1],
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-page-science-outside-successor-slice@v1-candidate"))

    for ordinal in range(3):
        key = "page/characters/context-%d" % ordinal
        if key in fields:
            items.append(_nonassertion_item(
                source_occurrence, bindings, [fields[key]],
                key="page-science:character-context:%d" % ordinal,
                kind="SOURCE_SEMANTICS_UNRESOLVED",
                detail=(
                    "anyonwiki-character-context-not-mathematical-"
                    "normalization@v1-candidate")))

    for role, key, table in (
            ("PAGE_SYMBOLIC", "page/characters/symbolic-table",
             projection["symbolic"]),
            ("PAGE_NUMERIC", "page/characters/numeric-table",
             projection["numeric"])):
        items.append(_assertion_item(
            artifacts, source_occurrence, bindings, fields[key],
            key="page-science:character:" + role.lower().replace("_", "-"),
            profile=(
                "anyonwiki-source-designated-character-token-table@v1-candidate"),
            payload=_character_payload(
                record["record_id"], ring, role, projection["rank"],
                table["column_order"], table["rows"]),
            comparison_mode=(
                "EXACT_EQUALITY_REQUIRED" if role == "PAGE_SYMBOLIC" else
                "PRECISION_CERTIFIED_AGREEMENT_REQUIRED"),
            ordering=(
                "anyonwiki-page-displayed-character-row-column-order@v1-candidate")))

    if projection["csv_rows"] is None and projection[
            "csv_multiline_grid"] is None:
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields["csv/chars"]],
            key="page-science:character:chars-csv-parse",
            kind="SOURCE_PARSE_UNRESOLVED",
            detail="anyonwiki-chars-csv-two-dimensional-parse@v1-candidate"))
    elif projection["csv_rows"] is not None:
        items.append(_assertion_item(
            artifacts, source_occurrence, bindings, fields["csv/chars"],
            key="page-science:character:chars-csv",
            profile=(
                "anyonwiki-source-designated-character-token-table@v1-candidate"),
            payload=_character_payload(
                record["record_id"], ring, "CHARS_CSV", projection["rank"],
                ["csv-column-%d" % (index + 1)
                 for index in range(projection["rank"])],
                projection["csv_rows"]),
            comparison_mode="PRECISION_CERTIFIED_AGREEMENT_REQUIRED",
            ordering=(
                "anyonwiki-chars-csv-physical-row-column-order@v1-candidate")))
    else:
        items.append(_assertion_item(
            artifacts, source_occurrence, bindings, fields["csv/chars"],
            key="page-science:character:chars-csv",
            profile=(
                "anyonwiki-source-designated-lossless-multiline-character-"
                "token-grid@v1-candidate"),
            payload=_lossless_multiline_character_payload(
                record["record_id"], ring, projection["rank"],
                projection["csv_multiline_grid"], source["chars"][1]),
            comparison_mode="EXACT_EQUALITY_REQUIRED",
            ordering=(
                "anyonwiki-chars-csv-lossless-physical-layout-order@v1-"
                "candidate")))

    sl2z_key = "page/sl2z-representations"
    if projection["sl2z_branch"] == "SOURCE_DATA_AVAILABILITY_NEGATIVE":
        sl2z_payload = {
            "schema": ASSERTION_SCHEMA,
            "claim_kind": "source_data_availability_negative",
            "source_id": "anyonwiki",
            "source_record_id": record["record_id"],
            "ring_source_key": ring,
            "data_subject": "representations_of_SL2Z",
            "source_availability_state": "SOURCE_DOES_NOT_PROVIDE_DATA",
            "source_sentence": projection["sl2z_statement"],
            "mathematical_nonexistence_asserted": False,
            "mathematical_nonexistence_proved": False,
            "source_correctness_authority": False,
        }
        items.append(_assertion_item(
            artifacts, source_occurrence, bindings, fields[sl2z_key],
            key="page-science:sl2z:data-availability-negative",
            profile="anyonwiki-sl2z-source-data-availability@v1-candidate",
            payload=sl2z_payload,
            comparison_mode="EXACT_EQUALITY_REQUIRED",
            ordering="anyonwiki-page-section-order@v1-candidate"))
    else:
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields[sl2z_key]],
            key="page-science:sl2z:displayed-values",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-sl2z-displayed-value-semantics@v1-candidate"))

    categorification = projection["categorification"]
    cat_key = "page/categorifications"
    if categorification["branch"] == "SOURCE_FIELD_ABSENT":
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields[cat_key]],
            key="page-science:categorifications:section-marker",
            kind="SOURCE_METADATA_NONASSERTION",
            detail="anyonwiki-empty-categorifications-section-marker@v1-candidate"))
        items.append(_nonassertion_item(
            source_occurrence, bindings, [],
            key="page-science:categorifications:body-absent",
            kind="SOURCE_FIELD_ABSENT",
            detail="anyonwiki-categorifications-body-absence@v1-candidate",
            source_field_keys=[
                "based-ring/%s/page/categorifications/body" % ring]))
    elif categorification["branch"] == "SOURCE_NEGATIVE_CRITERION_ASSERTION":
        cat_payload = {
            "schema": ASSERTION_SCHEMA,
            "claim_kind": (
                "source_categorification_negative_criterion_statement"),
            "source_id": "anyonwiki",
            "source_record_id": record["record_id"],
            "ring_source_key": ring,
            "source_negative_scope": categorification["scope"],
            "source_statement": categorification["statement"],
            "criterion_source_token": (
                categorification["criterion_source_token"]),
            "theorem_certificate_supplied": False,
            "mathematical_truth_authority": False,
            "source_correctness_authority": False,
        }
        items.append(_assertion_item(
            artifacts, source_occurrence, bindings, fields[cat_key],
            key="page-science:categorifications:source-negative",
            profile=(
                "anyonwiki-source-categorification-criterion-negative@v1-candidate"),
            payload=cat_payload,
            comparison_mode="EXACT_EQUALITY_REQUIRED",
            ordering="anyonwiki-page-section-order@v1-candidate"))
    else:
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields[cat_key]],
            key="page-science:categorifications:manual-prose",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-categorification-manual-prose@v1-candidate"))

    items.append(_nonassertion_item(
        source_occurrence, bindings, [fields["page/data-links"]],
        key="page-science:data-links",
        kind="SOURCE_METADATA_NONASSERTION",
        detail="anyonwiki-page-data-link-correlation-metadata@v1-candidate"))
    if "page/references" in fields:
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields["page/references"]],
            key="page-science:references",
            kind="SOURCE_METADATA_NONASSERTION",
            detail="anyonwiki-page-reference-provenance-metadata@v1-candidate"))
    for role in ("multtab", "qdims"):
        items.append(_nonassertion_item(
            source_occurrence, bindings, [fields["csv/" + role]],
            key="record-support:" + role + "-csv",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-core-csv-science-owned-by-prior-lane@v1-candidate"))
    for ordinal in range(1, len(source["extra_support"]) + 1):
        items.append(_nonassertion_item(
            source_occurrence, bindings,
            [fields["extra-support/%d" % ordinal]],
            key="record-support:extra-attached:%d" % ordinal,
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-attached-support-outside-page-slice@v1-candidate"))

    reference_counts = Counter(
        raw_field_id for item in items for raw_field_id in item["raw_field_ids"])
    if reference_counts != Counter({
            field["raw_field_id"]: 1 for field in raw_fields}):
        raise AnyonWikiPageScienceRejected(
            "page-science raw occurrences are not consumed exactly once")

    profile = NATIVE.build_profile(
        source_occurrence=source_occurrence,
        bindings=bindings,
        raw_fields=raw_fields,
        items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in raw_fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for item in items
            for key in item["source_field_occurrence_keys"]}),
    )
    return AnyonWikiPageScienceCandidate(profile, artifacts)


class AnyonWikiPageScienceSession:
    """Validate one finite source universe once, then build requested rings."""

    __slots__ = ("_universe", "_records", "_items", "_root", "_adapter_raw")

    def __init__(self, universe, *, root, artifact_root, source_registry):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact, artifact_root=artifact_root, source_registry=source_registry)
        if exact["body"]["source_id"] != "anyonwiki":
            raise AnyonWikiPageScienceRejected(
                "page-science session received another source universe")
        self._universe = exact
        self._root = _resolve_root(root)
        self._records = {
            record["record_id"]: record for record in exact["body"]["records"]}
        self._items = {
            item["relative_path"]: item for item in exact["body"]["source_items"]}
        if (
                len(self._records) != len(exact["body"]["records"]) or
                len(self._items) != len(exact["body"]["source_items"])):
            raise AnyonWikiPageScienceRejected(
                "source universe contains aliased records or source paths")
        self._adapter_raw = _read(__file__)

    def supported_record_ids(self):
        return tuple(sorted(
            record_id for record_id, record in self._records.items()
            if _RECORD.fullmatch(record_id) is not None and
            record["record_kind"] == "based_ring_record"))

    def build(self, record_id):
        try:
            record = self._records[record_id]
        except KeyError as exc:
            raise AnyonWikiPageScienceRejected(
                "requested record is absent from the source universe") from exc
        projection = _projection(record, self._items, self._root)
        return _build(record, projection, self._universe, self._adapter_raw)

    def build_many(self, record_ids):
        if isinstance(record_ids, (str, bytes)):
            raise AnyonWikiPageScienceRejected(
                "bulk page-science request must be an explicit sequence")
        requested = list(record_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in requested) or
                len(requested) != len(set(requested))):
            raise AnyonWikiPageScienceRejected(
                "bulk page-science request is invalid or duplicated")
        return {record_id: self.build(record_id)
                for record_id in sorted(requested)}


def build_record_profile(
        universe, record_id, *, root, artifact_root, source_registry):
    return AnyonWikiPageScienceSession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry).build(record_id)
