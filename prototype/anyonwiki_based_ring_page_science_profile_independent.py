"""Independent source replay for AnyonWiki based-ring page-science profiles.

This implementation does not import the primary page-science adapter.  It
rescans the exact record attachments, reparses the Markdown and CSV bytes, and
reconstructs every generic raw field and item.  Replay authenticates only this
candidate source projection; all scientific/product authorities remain false.
"""

from collections import Counter
import hashlib
import itertools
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
PRIMARY_ADAPTER_PATH = os.path.join(
    _HERE, "anyonwiki_based_ring_page_science_profile.py")
ASSERTION_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_based_ring_page_science_assertion_v1_candidate.schema.json")

_RECORD = re.compile(
    r"^anyonwiki:based-ring:(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)$")
_PAGE_LINK = re.compile(
    rb"\{%\s*link\s+pages/FRPages/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}")
_LINK_TARGET = re.compile(rb"\{%\s*link\s+([^\s%]+)\s*%\}")
_ARRAY_START = re.compile(rb"\\begin\{array\}\{\|([cr]+)\|\}\n")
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
_SLUGS = {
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
_ABSENT_SL2Z = (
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


class AnyonWikiPageScienceIndependentRejected(ValueError):
    """Independent exact source reconstruction failed closed."""


class AnyonWikiPageScienceIndependentOperationalUnavailable(RuntimeError):
    """Required pinned bytes are unavailable; no science verdict follows."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _text(raw, label):
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            label + " is not UTF-8") from exc
    if (
            unicodedata.normalize("NFC", value) != value or
            any(ord(character) < 32 and character not in "\n\t"
                for character in value)):
        raise AnyonWikiPageScienceIndependentRejected(
            label + " is not portable text")
    return value


def _root(configured):
    choices = [configured]
    if configured:
        choices.append(os.path.join(configured, "anyonwiki.github.io"))
    for choice in choices:
        if choice and os.path.isfile(
                os.path.join(choice, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(choice)
    raise AnyonWikiPageScienceIndependentOperationalUnavailable(
        "pinned AnyonWiki checkout cannot be resolved")


def _schema():
    try:
        return CI.loads_exact_json(_read(ASSERTION_SCHEMA_PATH).decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "assertion schema is not exact JSON") from exc


def _check_payload(payload):
    try:
        CI.canonical_bytes(payload)
        jsonschema.Draft202012Validator(_schema()).validate(payload)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "independent assertion payload validation failed") from exc
    return payload


def _artifact_bytes(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            label + " artifact is absent") from exc
    if not isinstance(raw, bytes):
        raise AnyonWikiPageScienceIndependentRejected(
            label + " artifact is not bytes")
    return raw


def _profile(profile_or_raw):
    if isinstance(profile_or_raw, bytes):
        return NATIVE.loads_exact_profile(profile_or_raw)
    try:
        exact = CI.loads_exact_json(CI.canonical_json(profile_or_raw))
    except (TypeError, ValueError) as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "profile is not exact JSON") from exc
    return NATIVE.validate_profile(exact)


def _headings(raw):
    lines = raw.splitlines(keepends=True)
    offsets = []
    cursor = 0
    for line in lines:
        if line.startswith(b"# ") and line.endswith(b"\n"):
            offsets.append((cursor, cursor + len(line), line[2:-1]))
        cursor += len(line)
    if cursor != len(raw):
        raise AnyonWikiPageScienceIndependentRejected(
            "page line partition changed")
    return offsets


def _keywords(preamble):
    lines = _text(preamble, "page preamble").splitlines()
    if not lines or lines[0] != "---":
        raise AnyonWikiPageScienceIndependentRejected(
            "page front matter opening changed")
    try:
        terminal = lines[1:].index("---") + 1
    except ValueError as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "page front matter closing changed") from exc
    fields = []
    for line in lines[1:terminal]:
        parts = line.split(":", 1)
        if len(parts) != 2 or not parts[0] or parts[0].strip() != parts[0]:
            raise AnyonWikiPageScienceIndependentRejected(
                "front matter field syntax changed")
        fields.append((parts[0], parts[1].strip()))
    names = [name for name, _value in fields]
    if len(names) != len(set(names)):
        raise AnyonWikiPageScienceIndependentRejected(
            "front matter field repeats")
    values = [value for name, value in fields if name == "keywords"]
    if len(values) > 1:
        raise AnyonWikiPageScienceIndependentRejected("keyword field repeats")
    if not values:
        return {
            "schema": "anyonwiki-page-keyword-metadata@v1-candidate",
            "state": "ABSENT_METADATA_TAG_NOT_SCIENTIFIC_NEGATIVE",
            "source_token": "",
            "ordered_tokens": [],
            "scientific_assertion": False,
            "scientific_negative": False,
        }
    ordered = [token.strip() for token in values[0].split(",")]
    if not values[0] or any(not token for token in ordered):
        raise AnyonWikiPageScienceIndependentRejected(
            "keyword metadata has an empty token")
    return {
        "schema": "anyonwiki-page-keyword-metadata@v1-candidate",
        "state": "PRESENT_METADATA",
        "source_token": values[0],
        "ordered_tokens": ordered,
        "scientific_assertion": False,
        "scientific_negative": False,
    }


def _partition_page(raw):
    if not raw or b"\r" in raw:
        raise AnyonWikiPageScienceIndependentRejected(
            "page bytes or newline convention changed")
    _text(raw, "based-ring page")
    headings = _headings(raw)
    if len(headings) not in (len(_SECTIONS) + 1, len(_SECTIONS) + 2):
        raise AnyonWikiPageScienceIndependentRejected(
            "page heading cardinality changed")
    names = [_text(row[2], "page heading") for row in headings]
    if tuple(names[1:1 + len(_SECTIONS)]) != _SECTIONS:
        raise AnyonWikiPageScienceIndependentRejected(
            "page section order changed")
    if tuple(names[1 + len(_SECTIONS):]) not in ((), ("References",)):
        raise AnyonWikiPageScienceIndependentRejected(
            "page trailing section changed")
    pieces = [{
        "family": "source-preamble",
        "field_key": "page/source-preamble",
        "raw": raw[:headings[0][0]],
        "body": raw[:headings[0][0]],
    }]
    for index, (start, body_start, _raw_name) in enumerate(headings):
        end = headings[index + 1][0] if index + 1 < len(headings) else len(raw)
        family = "source-title" if index == 0 else names[index]
        pieces.append({
            "family": family,
            "field_key": "page/" + _SLUGS[family],
            "raw": raw[start:end],
            "body": raw[body_start:end],
        })
    if any(not piece["raw"] for piece in pieces) or b"".join(
            piece["raw"] for piece in pieces) != raw:
        raise AnyonWikiPageScienceIndependentRejected(
            "page partition is empty or non-lossless")
    return pieces, names[0], _keywords(pieces[0]["raw"])


def _array_occurrences(raw):
    occurrences = []
    cursor = 0
    while True:
        start = _ARRAY_START.search(raw, cursor)
        if start is None:
            break
        terminal = raw.find(b"\\end{array}", start.end())
        if terminal < 0:
            raise AnyonWikiPageScienceIndependentRejected(
                "character array lacks an exact terminator")
        terminal += len(b"\\end{array}")
        occurrences.append((start.start(), terminal, start.group(1)))
        cursor = terminal
    return occurrences


def _parse_array(raw, rank, expected_spec):
    prefix = b"\\begin{array}{|" + expected_spec + b"|}\n\\hline\n"
    suffix = b"\\hline\n\\end{array}"
    if not raw.startswith(prefix) or not raw.endswith(suffix):
        raise AnyonWikiPageScienceIndependentRejected(
            "character array wrapper changed")
    interior = raw[len(prefix):-len(suffix)]
    divider = b"\\hline\n"
    if interior.count(divider) != 1:
        raise AnyonWikiPageScienceIndependentRejected(
            "character array header divider changed")
    header_bytes, row_bytes = interior.split(divider)

    def decode_rows(block):
        result = []
        for line in block.split(b"\\\\\n"):
            if not line.strip():
                continue
            tokens = [_text(cell.strip(), "character token")
                      for cell in line.strip().split(b"&")]
            if len(tokens) != rank or any(not token for token in tokens):
                raise AnyonWikiPageScienceIndependentRejected(
                    "character row cardinality changed")
            result.append(tokens)
        return result

    headers = decode_rows(header_bytes)
    rows = decode_rows(row_bytes)
    if len(headers) != 1 or not rows:
        raise AnyonWikiPageScienceIndependentRejected(
            "character header or rows are absent")
    labels = []
    for token in headers[0]:
        match = re.fullmatch(r"\\mathbf\{([0-9]+)\}", token)
        if match is None:
            raise AnyonWikiPageScienceIndependentRejected(
                "character header is not a basis label")
        labels.append(match.group(1))
    if sorted(int(label) for label in labels) != list(range(1, rank + 1)):
        raise AnyonWikiPageScienceIndependentRejected(
            "character header is not a rank-sized permutation")
    return {"column_order": labels, "rows": rows}


def _characters(segment, rank):
    found = _array_occurrences(segment["raw"])
    if len(found) != 2:
        raise AnyonWikiPageScienceIndependentRejected(
            "Characters section has the wrong array count")
    symbolic_raw = segment["raw"][found[0][0]:found[0][1]]
    numeric_raw = segment["raw"][found[1][0]:found[1][1]]
    symbolic = _parse_array(symbolic_raw, rank, b"c" * rank)
    numeric = _parse_array(numeric_raw, rank, b"r" * rank)
    if (
            symbolic["column_order"] != numeric["column_order"] or
            len(symbolic["rows"]) != len(numeric["rows"])):
        raise AnyonWikiPageScienceIndependentRejected(
            "page character table shapes differ")
    result = []
    cursor = 0
    for ordinal, ((start, end, _spec), role) in enumerate(zip(
            found, ("symbolic-table", "numeric-table"))):
        if start > cursor:
            result.append({
                "family": "Characters",
                "field_key": "page/characters/context-%d" % ordinal,
                "raw": segment["raw"][cursor:start],
                "body": segment["raw"][cursor:start],
                "character_role": "CONTEXT",
            })
        result.append({
            "family": "Characters",
            "field_key": "page/characters/" + role,
            "raw": segment["raw"][start:end],
            "body": segment["raw"][start:end],
            "character_role": role.upper().replace("-", "_"),
        })
        cursor = end
    if cursor < len(segment["raw"]):
        result.append({
            "family": "Characters",
            "field_key": "page/characters/context-2",
            "raw": segment["raw"][cursor:],
            "body": segment["raw"][cursor:],
            "character_role": "CONTEXT",
        })
    if b"".join(row["raw"] for row in result) != segment["raw"]:
        raise AnyonWikiPageScienceIndependentRejected(
            "independent character partition is not lossless")
    return result, symbolic, numeric


def _csv_rows(raw, rank):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "\r" in text:
        return None
    result = []
    for line in text.splitlines():
        if not line.strip():
            return None
        tokens = [token.strip() for token in line.split(",")]
        if len(tokens) != rank or any(not token for token in tokens):
            return None
        if any(
                unicodedata.normalize("NFC", token) != token or
                any(ord(character) < 32 for character in token)
                for token in tokens):
            return None
        result.append(tokens)
    return result or None


def _independent_multiline_cell(raw):
    """Independently recognize source layout, never a numeric value."""
    if not raw or b"," in raw or b"\r" in raw or b"\t" in raw:
        return None
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if (
            unicodedata.normalize("NFC", value) != value or
            any(ord(character) < 32 and character != "\n"
                for character in value)):
        return None
    pieces = raw.split(b"\n")
    if len(pieces) == 1:
        return (
            "SINGLE_PHYSICAL_LINE" if pieces[0] == pieces[0].strip(b" ")
            else None)
    if len(pieces) != 2:
        return None
    annotation, baseline = pieces
    marker = annotation.lstrip(b" ")
    if (
            annotation == marker or not marker.startswith(b"-") or
            not marker[1:].isdigit() or baseline != baseline.strip(b" ") or
            b"10 " not in baseline or not baseline.endswith(b"I")):
        return None
    return "TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"


def _independent_multiline_row(raw, rank):
    if raw.count(b",") != rank - 1:
        return None
    cells = raw.split(b", ")
    if len(cells) != rank:
        return None
    layouts = [_independent_multiline_cell(cell) for cell in cells]
    if any(layout is None for layout in layouts):
        return None
    return cells, layouts


def _independent_reconstruct_multiline_grid(grid):
    result = bytearray()
    for row, terminator in zip(
            grid["source_token_rows"], grid["row_terminators"]):
        result.extend(b", ".join(token.encode("utf-8") for token in row))
        if terminator == "LF":
            result.extend(b"\n")
        elif terminator != "NONE":
            raise AnyonWikiPageScienceIndependentRejected(
                "independent multiline terminator changed")
    return bytes(result)


def _lossless_multiline_grid(raw, rank):
    """Enumerate physical row-boundary choices independently of primary DP."""
    if (
            type(rank) is not int or rank < 1 or
            not isinstance(raw, bytes) or not raw or b"\r" in raw or
            raw.count(b",") != rank * (rank - 1) or
            raw.count(b", ") != rank * (rank - 1)):
        return None
    try:
        _text(raw, "independent multiline chars occurrence")
    except AnyonWikiPageScienceIndependentRejected:
        return None
    terminal_lf = raw.endswith(b"\n")
    lines = raw[:-1].split(b"\n") if terminal_lf else raw.split(b"\n")
    if len(lines) < rank or any(not line for line in lines):
        return None

    witnesses = []
    # Combinations choose all rank-1 physical row boundaries in one pass;
    # unlike the primary memoized row-extension parser, no primary partition
    # or token helper is imported or replayed here.
    for boundaries in itertools.combinations(range(1, len(lines)), rank - 1):
        endpoints = (0,) + boundaries + (len(lines),)
        parsed_rows = []
        for ordinal in range(rank):
            first, stop = endpoints[ordinal], endpoints[ordinal + 1]
            parsed = _independent_multiline_row(
                b"\n".join(lines[first:stop]), rank)
            if parsed is None:
                break
            parsed_rows.append((first, stop - 1, parsed))
        if len(parsed_rows) != rank or not any(
                layout == "TWO_PHYSICAL_LINE_LEADING_NEGATIVE_INTEGER_LAYOUT"
                for _first, _last, (_cells, layouts) in parsed_rows
                for layout in layouts):
            continue
        witnesses.append(parsed_rows)
        if len(witnesses) == 2:
            return None
    if len(witnesses) != 1:
        return None
    selected = witnesses[0]
    grid = {
        "source_token_rows": [[
            _text(cell, "independent multiline chars token")
            for cell in parsed[0]]
            for _first, _last, parsed in selected],
        "source_token_layout_rows": [parsed[1]
                                     for _first, _last, parsed in selected],
        "row_physical_line_spans": [{
            "first_line": first + 1,
            "last_line": last + 1,
        } for first, last, _parsed in selected],
        "row_terminators": [
            "LF" if last + 1 < len(lines) or terminal_lf else "NONE"
            for _first, last, _parsed in selected],
    }
    if _independent_reconstruct_multiline_grid(grid) != raw:
        raise AnyonWikiPageScienceIndependentRejected(
            "independent multiline grid did not reconstruct source bytes")
    return grid


def _normalized(raw):
    return " ".join(_text(raw, "source section body").split())


def _categorification(raw):
    statement = _normalized(raw)
    if not statement:
        return {"branch": "SOURCE_FIELD_ABSENT"}
    branches = (
        ("UNITARY_CATEGORIFICATION",
         "This fusion ring has no unitary categorifications because "),
        ("PIVOTAL_CATEGORIFICATION",
         "This fusion ring has no pivotal categorifications because "),
        ("FUSION_CATEGORIFICATION",
         "This fusion ring has no categorifications because "),
    )
    for scope, prefix in branches:
        if statement.startswith(prefix) and len(statement) > len(prefix):
            return {
                "branch": "SOURCE_NEGATIVE_CRITERION_ASSERTION",
                "scope": scope,
                "statement": statement,
                "criterion_source_token": statement[len(prefix):],
            }
    return {
        "branch": "POSITIVE_OR_MANUAL_SCIENTIFIC_ASSERTIONS",
        "statement": statement,
    }


def _row(raw, ring):
    marker = ("pages/FRPages/%s.md" % ring).encode("ascii")
    selected = [line for line in raw.splitlines(keepends=True) if marker in line]
    if len(selected) != 1 or _PAGE_LINK.findall(selected[0]) != [
            ring.encode("ascii")]:
        raise AnyonWikiPageScienceIndependentRejected(
            "listing-row correlation is not unique")
    return selected[0]


def _source(items_by_path, record, root, relative):
    if relative not in items_by_path:
        raise AnyonWikiPageScienceIndependentRejected(
            "required source item is absent")
    item = items_by_path[relative]
    if (
            item["item_id"] not in record["raw_item_ids"] or
            record["record_id"] not in item["record_ids"]):
        raise AnyonWikiPageScienceIndependentRejected(
            "record/source-item membership differs")
    raw = _read(os.path.join(root, *relative.split("/")))
    if (len(raw), _digest(raw)) != (item["byte_length"], item["sha256"]):
        raise AnyonWikiPageScienceIndependentRejected(
            "source bytes differ from their pinned item")
    return item, raw


def _project(record, items_by_path, root):
    record_match = _RECORD.fullmatch(record["record_id"])
    if record_match is None or record["record_kind"] != "based_ring_record":
        raise AnyonWikiPageScienceIndependentRejected(
            "profile subject is not a based-ring record")
    ring = record_match.group(1)
    rank = int(ring.split("_")[1])
    core = {
        "listing": "pages/Lists/losmffr.md",
        "page": "pages/FRPages/%s.md" % ring,
        "chars": "data/FusionRings/%s/chars.csv" % ring,
        "multtab": "data/FusionRings/%s/multtab.csv" % ring,
        "qdims": "data/FusionRings/%s/qdims.csv" % ring,
    }
    item_by_id = {row["item_id"]: row for row in items_by_path.values()}
    try:
        attached = {
            item_by_id[item_id]["relative_path"]
            for item_id in record["raw_item_ids"]}
    except KeyError as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "record references an unknown raw item") from exc
    extras = attached - set(core.values())
    extra_rule = re.compile(
        r"^data/NumericCategories/%s/%s_structconst\.txt$" %
        (re.escape(ring), re.escape(ring)))
    if set(core.values()) - attached or any(
            extra_rule.fullmatch(path) is None for path in extras):
        raise AnyonWikiPageScienceIndependentRejected(
            "complete record attachment set changed")
    source = {role: _source(items_by_path, record, root, path)
              for role, path in core.items()}
    source["extra_support"] = [
        (path, *_source(items_by_path, record, root, path))
        for path in sorted(extras)]

    listing = _row(source["listing"][1], ring)
    top, title, keyword = _partition_page(source["page"][1])
    family_index = {piece["family"]: piece for piece in top}
    if len(family_index) != len(top):
        raise AnyonWikiPageScienceIndependentRejected(
            "page repeats a field family")
    char_pieces, symbolic, numeric = _characters(
        family_index["Characters"], rank)
    expanded = []
    for piece in top:
        expanded.extend(char_pieces if piece["family"] == "Characters" else [piece])
    if b"".join(piece["raw"] for piece in expanded) != source["page"][1]:
        raise AnyonWikiPageScienceIndependentRejected(
            "expanded page pieces do not reconstruct the page")
    csv_rows = _csv_rows(source["chars"][1], rank)
    csv_multiline_grid = (
        None if csv_rows is not None else
        _lossless_multiline_grid(source["chars"][1], rank))
    sl2z = _normalized(family_index[
        r"Representations of $SL_2(\mathbb{Z})$"]["body"])
    sl2z_branch = (
        "SOURCE_DATA_AVAILABILITY_NEGATIVE" if sl2z == _ABSENT_SL2Z else
        "SOURCE_ASSOCIATED_DATA_PRESENT_VALUES_UNRESOLVED")
    cat = _categorification(family_index["Categorifications"]["body"])
    links = [_text(value, "Data link target")
             for value in _LINK_TARGET.findall(family_index["Data"]["body"])]
    character_links = []
    for line in family_index["Data"]["body"].splitlines():
        targets = _LINK_TARGET.findall(line)
        if core["chars"].encode("utf-8") not in targets:
            continue
        left, right = line.find(b"["), line.find(b"]")
        if (
                len(targets) != 1 or left < 0 or right <= left or
                b" ".join(line[left + 1:right].split()) != b"Character Table"):
            raise AnyonWikiPageScienceIndependentRejected(
                "chars link lost its exact Character Table label")
        character_links.append(_text(targets[0], "Character Table link"))
    expected_links = [core[name] for name in ("chars", "multtab", "qdims")]
    if any(links.count(path) != 1 for path in expected_links):
        raise AnyonWikiPageScienceIndependentRejected(
            "Data section core-link occurrence count changed")
    if character_links != [core["chars"]]:
        raise AnyonWikiPageScienceIndependentRejected(
            "chars occurrence lost its Character Table source designation")
    return {
        "ring": ring, "rank": rank, "record_id": record["record_id"],
        "core_paths": core, "source": source, "listing_row": listing,
        "page_pieces": expanded, "page_title_source_token": title,
        "keyword_metadata": keyword, "symbolic": symbolic,
        "numeric": numeric, "csv_rows": csv_rows,
        "csv_multiline_grid": csv_multiline_grid,
        "sl2z_statement": sl2z, "sl2z_branch": sl2z_branch,
        "categorification": cat, "data_links": links,
    }


def _envelope(projected):
    source = projected["source"]
    occurrences = []
    for role in ("listing", "page", "chars", "multtab", "qdims"):
        item, raw = source[role]
        occurrences.append({
            "relative_path": item["relative_path"],
            "raw_item_id": item["item_id"],
            "byte_count": len(raw), "sha256": _digest(raw),
        })
    for path, item, raw in source["extra_support"]:
        occurrences.append({
            "relative_path": path, "raw_item_id": item["item_id"],
            "byte_count": len(raw), "sha256": _digest(raw),
        })
    return {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "source_id": "anyonwiki",
        "source_record_id": projected["record_id"],
        "ring_source_key": projected["ring"],
        "rank": projected["rank"],
        "record_raw_item_occurrences": sorted(
            occurrences, key=lambda row: row["relative_path"]),
        "listing_row": {
            "byte_count": len(projected["listing_row"]),
            "sha256": _digest(projected["listing_row"]),
        },
        "page": {
            "byte_count": len(source["page"][1]),
            "sha256": _digest(source["page"][1]),
            "ordered_piece_bindings": [{
                "source_field_occurrence_key": piece["field_key"],
                "byte_count": len(piece["raw"]),
                "sha256": _digest(piece["raw"]),
            } for piece in projected["page_pieces"]],
            "ordered_pieces_reconstruct_exact_page": True,
            "title_source_token": projected["page_title_source_token"],
        },
        "keywords": projected["keyword_metadata"],
        "characters": {
            "page_symbolic_row_count": len(projected["symbolic"]["rows"]),
            "page_numeric_row_count": len(projected["numeric"]["rows"]),
            "chars_csv_parse_state": (
                "FINITE_PRECISION_TOKEN_TABLE_PARSED" if
                projected["csv_rows"] is not None else
                "LOSSLESS_MULTILINE_SOURCE_TOKEN_GRID_PARSED" if
                projected["csv_multiline_grid"] is not None else
                "SOURCE_PARSE_UNRESOLVED"),
            "chars_csv_row_count": (
                len(projected["csv_rows"]) if projected["csv_rows"] is not None
                else len(projected["csv_multiline_grid"]["source_token_rows"])
                if projected["csv_multiline_grid"] is not None else None),
            "chars_csv_numeric_interpretation_state": (
                "UNRESOLVED" if
                projected["csv_multiline_grid"] is not None else
                "NOT_ASSERTED_BY_THIS_PROFILE"),
            "cross_occurrence_alignment_asserted": False,
        },
        "sl2z_branch": projected["sl2z_branch"],
        "categorification_branch": projected["categorification"]["branch"],
        "core_data_links": sorted(
            projected["core_paths"][name]
            for name in ("chars", "multtab", "qdims")),
        "all_data_link_targets": projected["data_links"],
        "complete_record_occurrence_bound": True,
        "source_correctness_authority": False,
        "native_profile_reproduction_authority": False,
        "mapping_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _character_payload(record_id, ring, role, rank, columns, rows):
    if role == "PAGE_SYMBOLIC":
        token_semantics = (
            "EXACT_SOURCE_TOKEN_OCCURRENCE_NO_MATHEMATICAL_EXACTNESS")
        column_semantics = "PAGE_DISPLAYED_BASIS_LABEL_ORDER"
    elif role == "PAGE_NUMERIC":
        token_semantics = "FINITE_PRECISION_SOURCE_TOKEN_OCCURRENCE"
        column_semantics = "PAGE_DISPLAYED_BASIS_LABEL_ORDER"
    else:
        token_semantics = "FINITE_PRECISION_SOURCE_TOKEN_OCCURRENCE"
        column_semantics = (
            "CSV_PHYSICAL_COLUMN_ORDINALS_NO_BASIS_MAPPING_ASSERTED")
    return _check_payload({
        "schema": ASSERTION_SCHEMA,
        "claim_kind": "source_designated_character_token_table_occurrence",
        "source_id": "anyonwiki",
        "source_record_id": record_id,
        "ring_source_key": ring,
        "occurrence_role": role,
        "source_token_semantics": token_semantics,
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
    })


def _lossless_multiline_payload(record_id, ring, rank, grid, raw):
    next_physical_line = 1
    exact_spans = True
    exact_layouts = True
    for cells, layouts, span in zip(
            grid["source_token_rows"],
            grid["source_token_layout_rows"],
            grid["row_physical_line_spans"]):
        last_physical_line = next_physical_line + sum(
            cell.count("\n") for cell in cells)
        exact_spans = exact_spans and (
            span.get("first_line") == next_physical_line and
            span.get("last_line") == last_physical_line and
            set(span) == {"first_line", "last_line"})
        next_physical_line = last_physical_line + 1
        exact_layouts = exact_layouts and all(
            _independent_multiline_cell(cell.encode("utf-8")) == layout
            for cell, layout in zip(cells, layouts))
    if (
            len(grid["source_token_rows"]) != rank or
            any(len(row) != rank for row in grid["source_token_rows"]) or
            len(grid["source_token_layout_rows"]) != rank or
            any(len(row) != rank
                for row in grid["source_token_layout_rows"]) or
            len(grid["row_physical_line_spans"]) != rank or
            len(grid["row_terminators"]) != rank or
            not exact_spans or not exact_layouts or
            _independent_reconstruct_multiline_grid(grid) != raw):
        raise AnyonWikiPageScienceIndependentRejected(
            "independent multiline payload is not exact and rank-shaped")
    return _check_payload({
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
        "source_raw_sha256": _digest(raw),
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
    })


def _field(occurrence, bindings, item, ring, key, raw, schema):
    return NATIVE.build_raw_field(
        occurrence, bindings, "based-ring/%s/%s" % (ring, key),
        item["item_id"],
        NATIVE.build_field_locator("source-specific-logical-key@v1", key),
        NATIVE.artifact_reference(schema, raw, media_type="text/plain"))


def _assertion(
        occurrence, bindings, field, *, key, profile, payload, comparison,
        ordering):
    return NATIVE.build_assertion_item(
        occurrence, bindings, key,
        [field["source_field_occurrence_key"]], [field["raw_field_id"]],
        assertion_profile=profile,
        assertion_payload=NATIVE.artifact_reference(
            ASSERTION_SCHEMA, CI.canonical_bytes(payload)),
        subject_level="external-source-based-ring-record@v1-candidate",
        source_subject_key=occurrence["source_local_occurrence_id"],
        epistemic_qualifier="source-designation-only@v1-candidate",
        conventions=NATIVE.explicit_profiles("DECLARED", [
            "anyonwiki-page-and-data-source-token-convention@v1-candidate"]),
        units=NATIVE.explicit_profiles("NOT_APPLICABLE"),
        coordinate_ordering=NATIVE.explicit_profiles("DECLARED", [ordering]),
        comparison_mode=comparison)


def _nonassertion(
        occurrence, bindings, selected, *, key, kind, detail,
        source_keys=None, evidence=()):
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, key, kind,
        source_keys if source_keys is not None else [
            field["source_field_occurrence_key"] for field in selected],
        [field["raw_field_id"] for field in selected],
        detail_profile=detail, evidence_artifacts=evidence)


def _expected_fields(projected, occurrence, bindings):
    source = projected["source"]
    fields = {}

    def add(key, item, raw, schema):
        if key in fields:
            raise AnyonWikiPageScienceIndependentRejected(
                "independent field key repeats")
        fields[key] = _field(
            occurrence, bindings, item, projected["ring"], key, raw, schema)

    add(
        "listing/row", source["listing"][0], projected["listing_row"],
        "anyonwiki-based-ring-listing-row-occurrence@v1-candidate")
    for piece in projected["page_pieces"]:
        add(
            piece["field_key"], source["page"][0], piece["raw"],
            "anyonwiki-based-ring-page-field-occurrence@v1-candidate")
    for role in ("chars", "multtab", "qdims"):
        add(
            "csv/" + role, source[role][0], source[role][1],
            "anyonwiki-based-ring-%s-csv-occurrence@v1-candidate" % role)
    for ordinal, (_path, item, raw) in enumerate(source["extra_support"], 1):
        add(
            "extra-support/%d" % ordinal, item, raw,
            "anyonwiki-based-ring-attached-support-occurrence@v1-candidate")
    return fields


def _expected_items(projected, occurrence, bindings, fields):
    result = [_nonassertion(
        occurrence, bindings, [fields["listing/row"]],
        key="record-support:listing-row", kind="SOURCE_SEMANTICS_UNRESOLVED",
        detail="anyonwiki-listing-science-owned-by-prior-profile@v1-candidate")]
    keyword_ref = NATIVE.artifact_reference(
        "anyonwiki-page-keyword-metadata@v1-candidate",
        CI.canonical_bytes(projected["keyword_metadata"]))
    result.append(_nonassertion(
        occurrence, bindings, [fields["page/source-preamble"]],
        key="page-science:keywords-metadata",
        kind="SOURCE_METADATA_NONASSERTION",
        detail="anyonwiki-keywords-metadata-not-scientific-polarity@v1-candidate",
        evidence=[keyword_ref]))
    for key in (
            "page/source-title", "page/fusion-rules",
            "page/frobenius-perron-dimensions", "page/adjoint-subring",
            "page/universal-grading"):
        result.append(_nonassertion(
            occurrence, bindings, [fields[key]],
            key="page-science:outside-slice:" + key.rsplit("/", 1)[1],
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-page-science-outside-successor-slice@v1-candidate"))
    for ordinal in range(3):
        key = "page/characters/context-%d" % ordinal
        if key in fields:
            result.append(_nonassertion(
                occurrence, bindings, [fields[key]],
                key="page-science:character-context:%d" % ordinal,
                kind="SOURCE_SEMANTICS_UNRESOLVED",
                detail=(
                    "anyonwiki-character-context-not-mathematical-"
                    "normalization@v1-candidate")))
    for role, key, table in (
            ("PAGE_SYMBOLIC", "page/characters/symbolic-table",
             projected["symbolic"]),
            ("PAGE_NUMERIC", "page/characters/numeric-table",
             projected["numeric"])):
        result.append(_assertion(
            occurrence, bindings, fields[key],
            key="page-science:character:" + role.lower().replace("_", "-"),
            profile="anyonwiki-source-designated-character-token-table@v1-candidate",
            payload=_character_payload(
                projected["record_id"], projected["ring"], role,
                projected["rank"], table["column_order"], table["rows"]),
            comparison=(
                "EXACT_EQUALITY_REQUIRED" if role == "PAGE_SYMBOLIC" else
                "PRECISION_CERTIFIED_AGREEMENT_REQUIRED"),
            ordering=(
                "anyonwiki-page-displayed-character-row-column-order@v1-candidate")))
    if projected["csv_rows"] is None and projected[
            "csv_multiline_grid"] is None:
        result.append(_nonassertion(
            occurrence, bindings, [fields["csv/chars"]],
            key="page-science:character:chars-csv-parse",
            kind="SOURCE_PARSE_UNRESOLVED",
            detail="anyonwiki-chars-csv-two-dimensional-parse@v1-candidate"))
    elif projected["csv_rows"] is not None:
        result.append(_assertion(
            occurrence, bindings, fields["csv/chars"],
            key="page-science:character:chars-csv",
            profile="anyonwiki-source-designated-character-token-table@v1-candidate",
            payload=_character_payload(
                projected["record_id"], projected["ring"], "CHARS_CSV",
                projected["rank"],
                ["csv-column-%d" % (index + 1)
                 for index in range(projected["rank"])],
                projected["csv_rows"]),
            comparison="PRECISION_CERTIFIED_AGREEMENT_REQUIRED",
            ordering="anyonwiki-chars-csv-physical-row-column-order@v1-candidate"))
    else:
        result.append(_assertion(
            occurrence, bindings, fields["csv/chars"],
            key="page-science:character:chars-csv",
            profile=(
                "anyonwiki-source-designated-lossless-multiline-character-"
                "token-grid@v1-candidate"),
            payload=_lossless_multiline_payload(
                projected["record_id"], projected["ring"],
                projected["rank"], projected["csv_multiline_grid"],
                projected["source"]["chars"][1]),
            comparison="EXACT_EQUALITY_REQUIRED",
            ordering=(
                "anyonwiki-chars-csv-lossless-physical-layout-order@v1-"
                "candidate")))
    sl2z_key = "page/sl2z-representations"
    if projected["sl2z_branch"] == "SOURCE_DATA_AVAILABILITY_NEGATIVE":
        result.append(_assertion(
            occurrence, bindings, fields[sl2z_key],
            key="page-science:sl2z:data-availability-negative",
            profile="anyonwiki-sl2z-source-data-availability@v1-candidate",
            payload=_check_payload({
                "schema": ASSERTION_SCHEMA,
                "claim_kind": "source_data_availability_negative",
                "source_id": "anyonwiki",
                "source_record_id": projected["record_id"],
                "ring_source_key": projected["ring"],
                "data_subject": "representations_of_SL2Z",
                "source_availability_state": "SOURCE_DOES_NOT_PROVIDE_DATA",
                "source_sentence": projected["sl2z_statement"],
                "mathematical_nonexistence_asserted": False,
                "mathematical_nonexistence_proved": False,
                "source_correctness_authority": False,
            }), comparison="EXACT_EQUALITY_REQUIRED",
            ordering="anyonwiki-page-section-order@v1-candidate"))
    else:
        result.append(_nonassertion(
            occurrence, bindings, [fields[sl2z_key]],
            key="page-science:sl2z:displayed-values",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-sl2z-displayed-value-semantics@v1-candidate"))
    cat = projected["categorification"]
    if cat["branch"] == "SOURCE_FIELD_ABSENT":
        result.append(_nonassertion(
            occurrence, bindings, [fields["page/categorifications"]],
            key="page-science:categorifications:section-marker",
            kind="SOURCE_METADATA_NONASSERTION",
            detail="anyonwiki-empty-categorifications-section-marker@v1-candidate"))
        result.append(_nonassertion(
            occurrence, bindings, [],
            key="page-science:categorifications:body-absent",
            kind="SOURCE_FIELD_ABSENT",
            detail="anyonwiki-categorifications-body-absence@v1-candidate",
            source_keys=[
                "based-ring/%s/page/categorifications/body" % projected["ring"]]))
    elif cat["branch"] == "SOURCE_NEGATIVE_CRITERION_ASSERTION":
        result.append(_assertion(
            occurrence, bindings, fields["page/categorifications"],
            key="page-science:categorifications:source-negative",
            profile=(
                "anyonwiki-source-categorification-criterion-negative@v1-candidate"),
            payload=_check_payload({
                "schema": ASSERTION_SCHEMA,
                "claim_kind": (
                    "source_categorification_negative_criterion_statement"),
                "source_id": "anyonwiki",
                "source_record_id": projected["record_id"],
                "ring_source_key": projected["ring"],
                "source_negative_scope": cat["scope"],
                "source_statement": cat["statement"],
                "criterion_source_token": cat["criterion_source_token"],
                "theorem_certificate_supplied": False,
                "mathematical_truth_authority": False,
                "source_correctness_authority": False,
            }), comparison="EXACT_EQUALITY_REQUIRED",
            ordering="anyonwiki-page-section-order@v1-candidate"))
    else:
        result.append(_nonassertion(
            occurrence, bindings, [fields["page/categorifications"]],
            key="page-science:categorifications:manual-prose",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-categorification-manual-prose@v1-candidate"))
    result.append(_nonassertion(
        occurrence, bindings, [fields["page/data-links"]],
        key="page-science:data-links", kind="SOURCE_METADATA_NONASSERTION",
        detail="anyonwiki-page-data-link-correlation-metadata@v1-candidate"))
    if "page/references" in fields:
        result.append(_nonassertion(
            occurrence, bindings, [fields["page/references"]],
            key="page-science:references", kind="SOURCE_METADATA_NONASSERTION",
            detail="anyonwiki-page-reference-provenance-metadata@v1-candidate"))
    for role in ("multtab", "qdims"):
        result.append(_nonassertion(
            occurrence, bindings, [fields["csv/" + role]],
            key="record-support:" + role + "-csv",
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-core-csv-science-owned-by-prior-lane@v1-candidate"))
    for ordinal in range(1, len(projected["source"]["extra_support"]) + 1):
        result.append(_nonassertion(
            occurrence, bindings, [fields["extra-support/%d" % ordinal]],
            key="record-support:extra-attached:%d" % ordinal,
            kind="SOURCE_SEMANTICS_UNRESOLVED",
            detail="anyonwiki-attached-support-outside-page-slice@v1-candidate"))
    counts = Counter(
        raw_id for item in result for raw_id in item["raw_field_ids"])
    if counts != Counter({field["raw_field_id"]: 1 for field in fields.values()}):
        raise AnyonWikiPageScienceIndependentRejected(
            "independent item projection does not consume each raw field once")
    return result


def _replay(profile_or_raw, artifacts, universe, records, items, root):
    profile = _profile(profile_or_raw)
    NATIVE.validate_artifact_closure(profile, artifacts)
    body = profile["body"]
    if any(body["claim_boundaries"].values()):
        raise AnyonWikiPageScienceIndependentRejected(
            "page-science profile escaped its no-authority boundary")
    occurrence = body["source_occurrence"]
    if occurrence["source_id"] != "anyonwiki":
        raise AnyonWikiPageScienceIndependentRejected(
            "page-science profile names another source")
    record_id = occurrence["source_local_occurrence_id"]
    try:
        record = records[record_id]
    except KeyError as exc:
        raise AnyonWikiPageScienceIndependentRejected(
            "source record is absent from independent universe") from exc
    if _artifact_bytes(
            artifacts, occurrence["source_snapshot"], "source snapshot") != (
                CI.canonical_bytes(universe["body"]["snapshot"])):
        raise AnyonWikiPageScienceIndependentRejected(
            "source snapshot occurrence differs")
    if _artifact_bytes(
            artifacts, occurrence["source_record"], "source record") != (
                CI.canonical_bytes(record)):
        raise AnyonWikiPageScienceIndependentRejected(
            "source record occurrence differs")

    bindings = body["bindings"]
    expected_binding_types = {
        "parse_envelope": PARSE_ENVELOPE_SCHEMA,
        "source_schema": (
            "anyonwiki-based-ring-page-science-assertion-schema@v1-candidate"),
        "source_adapter": (
            "anyonwiki-based-ring-page-science-adapter-source@v1-candidate"),
        "semantic_profile": SEMANTIC_SCHEMA,
    }
    if {role: ref["artifact_schema"] for role, ref in bindings.items()} != (
            expected_binding_types):
        raise AnyonWikiPageScienceIndependentRejected(
            "page-science binding roles or schemas changed")
    if _artifact_bytes(
            artifacts, bindings["source_schema"], "source schema") != _read(
                ASSERTION_SCHEMA_PATH):
        raise AnyonWikiPageScienceIndependentRejected(
            "bound source schema bytes changed")
    if _artifact_bytes(
            artifacts, bindings["semantic_profile"], "semantic profile") != (
                CI.canonical_bytes(_SEMANTIC_PROFILE)):
        raise AnyonWikiPageScienceIndependentRejected(
            "bound semantic-profile bytes changed")
    if _artifact_bytes(
            artifacts, bindings["source_adapter"], "primary adapter") != _read(
                PRIMARY_ADAPTER_PATH):
        raise AnyonWikiPageScienceIndependentRejected(
            "bound primary adapter bytes changed")

    projected = _project(record, items, root)
    if _artifact_bytes(
            artifacts, bindings["parse_envelope"], "parse envelope") != (
                CI.canonical_bytes(_envelope(projected))):
        raise AnyonWikiPageScienceIndependentRejected(
            "parse envelope differs from independent source replay")
    expected_fields = _expected_fields(projected, occurrence, bindings)
    if body["raw_fields"] != sorted(
            expected_fields.values(),
            key=lambda field: field["source_field_occurrence_key"]):
        raise AnyonWikiPageScienceIndependentRejected(
            "raw-field inventory differs from independent replay")
    expected_items = _expected_items(
        projected, occurrence, bindings, expected_fields)
    if body["items"] != sorted(
            expected_items, key=lambda item: item["native_item_key"]):
        raise AnyonWikiPageScienceIndependentRejected(
            "page-science item inventory differs from independent replay")

    for item in body["items"]:
        if item["item_kind"] != "SCIENTIFIC_ASSERTION":
            continue
        raw = _artifact_bytes(
            artifacts, item["assertion"]["assertion_payload"],
            "assertion payload")
        try:
            payload = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise AnyonWikiPageScienceIndependentRejected(
                "assertion payload is not exact JSON") from exc
        if CI.canonical_bytes(payload) != raw:
            raise AnyonWikiPageScienceIndependentRejected(
                "assertion payload is not canonical")
        _check_payload(payload)
    return {
        "source_id": "anyonwiki",
        "source_local_occurrence_id": record_id,
        "semantic_scope": _SEMANTIC_PROFILE["semantic_scope"],
        "raw_field_count": len(expected_fields),
        "assertion_item_count": sum(
            item["item_kind"] == "SCIENTIFIC_ASSERTION"
            for item in expected_items),
        "non_assertion_item_count": sum(
            item["item_kind"] != "SCIENTIFIC_ASSERTION"
            for item in expected_items),
        "chars_csv_parse_state": _envelope(projected)["characters"][
            "chars_csv_parse_state"],
        "sl2z_branch": projected["sl2z_branch"],
        "categorification_branch": projected["categorification"]["branch"],
        "source_correctness_authority_granted": False,
        "native_profile_reproduction_authority_granted": False,
        "mapping_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }


class AnyonWikiPageScienceReplaySession:
    """Cache source-universe validation, never a serializable authority."""

    __slots__ = ("_universe", "_records", "_items", "_root")

    def __init__(self, universe, *, root, artifact_root, source_registry):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact, artifact_root=artifact_root, source_registry=source_registry)
        if exact["body"]["source_id"] != "anyonwiki":
            raise AnyonWikiPageScienceIndependentRejected(
                "independent session received another source universe")
        self._universe = exact
        self._root = _root(root)
        self._records = {
            record["record_id"]: record for record in exact["body"]["records"]}
        self._items = {
            item["relative_path"]: item for item in exact["body"]["source_items"]}
        if (
                len(self._records) != len(exact["body"]["records"]) or
                len(self._items) != len(exact["body"]["source_items"])):
            raise AnyonWikiPageScienceIndependentRejected(
                "source universe indices contain aliases")

    def replay(self, profile_or_raw, artifacts):
        return _replay(
            profile_or_raw, artifacts, self._universe, self._records,
            self._items, self._root)


def replay(
        profile_or_raw, artifacts, *, universe, root, artifact_root,
        source_registry):
    return AnyonWikiPageScienceReplaySession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry).replay(profile_or_raw, artifacts)
