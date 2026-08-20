"""Exact section inventory for pinned AnyonWiki based-ring detail pages.

This module does not validate the truth of a page assertion and does not turn
Markdown into a category proof.  It closes the prior source-accounting gap:
every listed based-ring detail page is byte-partitioned into a fixed field
family, and every family is assigned an explicit downstream scientific or
metadata obligation.  A later native-profile successor must discharge every
scientific obligation before external-union reproduction can pass.
"""
from collections import Counter
import hashlib
import os
import re
import unicodedata


RING = re.compile(r"^FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+$")
RING_LINK = re.compile(
    rb"\{%\s*link\s+pages/FRPages/"
    rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}")
HEADING = re.compile(rb"(?m)^# ([^\r\n]+)\n")

EXPECTED_SECTIONS = (
    "Fusion Rules",
    "Frobenius-Perron Dimensions",
    "Characters",
    r"Representations of $SL_2(\mathbb{Z})$",
    "Adjoint Subring",
    "Universal grading",
    "Categorifications",
    "Data",
)
OPTIONAL_TRAILING_SECTIONS = ("References",)

# These are obligations, not claims that the current adapter discharges them.
SECTION_OBLIGATIONS = {
    "source-preamble": {
        "role": "MIXED_SOURCE_IDENTITY_AND_RENDERING_METADATA",
        "required_successor_work": (
            "parse title and scientific keyword assertions separately from "
            "layout/front-matter metadata"),
    },
    "source-title": {
        "role": "SCIENTIFIC_SOURCE_IDENTITY_ASSERTION",
        "required_successor_work": (
            "correlate source names and formal ring label with exact N; do "
            "not infer equality from a display name"),
    },
    "Fusion Rules": {
        "role": "SCIENTIFIC_ASSERTIONS",
        "required_successor_work": (
            "reconstruct exact N, unit, duals, automorphism generators, and "
            "the complete displayed subfusion-ring inventory"),
    },
    "Frobenius-Perron Dimensions": {
        "role": "SCIENTIFIC_ASSERTIONS",
        "required_successor_work": (
            "derive exact FP dimensions and total FP dimension from N; "
            "compare displayed finite decimals under an explicit precision "
            "contract"),
    },
    "Characters": {
        "role": "SCIENTIFIC_ASSERTIONS",
        "required_successor_work": (
            "derive the complete irreducible character table with its exact "
            "row/column convention; compare displayed numerics separately"),
    },
    r"Representations of $SL_2(\mathbb{Z})$": {
        "role": "SCIENTIFIC_ASSERTIONS_OR_SOURCE_AVAILABILITY",
        "required_successor_work": (
            "compare every displayed S/twist record, or preserve an absent-"
            "from-source statement without promoting it to nonexistence"),
    },
    "Adjoint Subring": {
        "role": "SCIENTIFIC_ASSERTIONS",
        "required_successor_work": (
            "derive the adjoint subring and complete upper central series "
            "from exact N"),
    },
    "Universal grading": {
        "role": "SCIENTIFIC_ASSERTIONS",
        "required_successor_work": (
            "derive the universal grading, degree assignment, and grading-"
            "group multiplication from exact N"),
    },
    "Categorifications": {
        "role": "SCIENTIFIC_ASSERTIONS_OR_SOURCE_FIELD_ABSENCE",
        "required_successor_work": (
            "resolve every positive/manual assertion and every criterion-"
            "based negative assertion; blank remains source-field absence"),
    },
    "Data": {
        "role": "SOURCE_CORRELATION_METADATA",
        "required_successor_work": (
            "bind every download link to its exact source item; links do not "
            "supply independent mathematical truth"),
    },
    "References": {
        "role": "SCIENTIFIC_PROVENANCE_EVIDENCE",
        "required_successor_work": (
            "retain citation evidence and bind it to the claims it supports; "
            "a citation is not itself a verifier verdict"),
    },
}


class AnyonWikiBasedRingInventoryRejected(ValueError):
    """Raised when a page cannot enter the exact scientific inventory."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _portable_ring(ring):
    if not isinstance(ring, str) or not RING.fullmatch(ring):
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring source key is not portable")
    return ring


def _decoded_heading(raw):
    try:
        value = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring page heading is not UTF-8") from exc
    if unicodedata.normalize("NFC", value) != value:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring page heading is not NFC")
    return value


def _categorification_branch(body):
    normalized = " ".join(body.decode("utf-8").split())
    if not normalized:
        return "SOURCE_FIELD_ABSENT"
    if "has no unitary categorifications because" in normalized:
        return "SOURCE_NEGATIVE_UNITARY_CRITERION_ASSERTION"
    if "has no pivotal categorifications because" in normalized:
        return "SOURCE_NEGATIVE_PIVOTAL_CRITERION_ASSERTION"
    if re.search(r"has no\s+categorifications because", normalized):
        return "SOURCE_NEGATIVE_FUSION_CRITERION_ASSERTION"
    return "POSITIVE_OR_MANUAL_SCIENTIFIC_ASSERTIONS"


def _modular_branch(body):
    marker = b"does not provide any representations of $SL_2(\\mathbb{Z}).$"
    return (
        "SOURCE_AVAILABILITY_ABSENT_NOT_NONEXISTENCE"
        if marker in body else "SOURCE_ASSOCIATED_MODULAR_DATA_PRESENT")


def _section_body(raw, section):
    matches = list(HEADING.finditer(raw))
    for index, match in enumerate(matches):
        if _decoded_heading(match.group(1)) != section:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        return raw[match.end():end]
    raise AnyonWikiBasedRingInventoryRejected(
        "based-ring detail page lacks a requested scientific section")


def fusion_tensor_from_page(raw, ring):
    """Independently reconstruct exact N from the displayed fusion table."""
    ring = _portable_ring(ring)
    rank = int(ring.split("_")[1])
    body = _section_body(raw, "Fusion Rules")
    table_pattern = re.compile(
        rb"\\begin\{array\}\{\|" + (b"l" * rank) +
        rb"\|\}\n\\hline\n(.*?)\\hline\n\\end\{array\}", re.S)
    tables = table_pattern.findall(body)
    if len(tables) != 1:
        raise AnyonWikiBasedRingInventoryRejected(
            "fusion-rules section lacks one exact rank-shaped table")
    rows = [row.strip() for row in tables[0].split(b"\\\\\n") if row.strip()]
    if len(rows) != rank:
        raise AnyonWikiBasedRingInventoryRejected(
            "displayed fusion table has the wrong row count")
    coefficients = Counter()
    object_token = re.compile(rb"\\mathbf\{([0-9]+)\}")
    for a, row in enumerate(rows, 1):
        cells = [cell.strip() for cell in row.split(b"&")]
        if len(cells) != rank:
            raise AnyonWikiBasedRingInventoryRejected(
                "displayed fusion table has the wrong column count")
        for b, cell in enumerate(cells, 1):
            compact = re.sub(rb"\s+", b"", cell)
            labels = [int(value) for value in object_token.findall(compact)]
            if (
                    not labels or min(labels) < 1 or max(labels) > rank or
                    b"+".join(
                        b"\\mathbf{" + str(value).encode("ascii") + b"}"
                        for value in labels) != compact):
                raise AnyonWikiBasedRingInventoryRejected(
                    "displayed fusion cell escaped the exact object-sum grammar")
            for c in labels:
                coefficients[(a, b, c)] += 1
    return {
        "rank": rank,
        "labels": [str(value) for value in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())],
        "zero_coefficients_implicit": True,
    }


def fusion_tensor_from_multtab(raw, ring):
    """Reconstruct exact N from CSV by a parser independent of the adapter."""
    ring = _portable_ring(ring)
    rank = int(ring.split("_")[1])
    coefficients = {}
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiBasedRingInventoryRejected(
            "multiplication table is not UTF-8") from exc
    for line in lines:
        if not line.strip():
            continue
        tokens = [token.strip() for token in line.split(",")]
        if len(tokens) != 4 or any(
                not re.fullmatch(r"[0-9]+", token) for token in tokens):
            raise AnyonWikiBasedRingInventoryRejected(
                "multiplication row is not four natural numbers")
        a, b, c, value = map(int, tokens)
        if (
                min(a, b, c, value) < 1 or max(a, b, c) > rank or
                (a, b, c) in coefficients):
            raise AnyonWikiBasedRingInventoryRejected(
                "multiplication coordinate is invalid or repeated")
        coefficients[(a, b, c)] = value
    if not coefficients:
        raise AnyonWikiBasedRingInventoryRejected(
            "multiplication table is empty")
    return {
        "rank": rank,
        "labels": [str(value) for value in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())],
        "zero_coefficients_implicit": True,
    }


def _displayed_object_labels(raw, *, label, allow_empty=False):
    values = [
        value.decode("ascii")
        for value in re.findall(rb"\\mathbf\{([0-9]+)\}", raw)]
    if (not values and not allow_empty) or len(values) != len(set(values)):
        raise AnyonWikiBasedRingInventoryRejected(
            label + " has an empty or repeated displayed object list")
    return values


def _source_automorphism_permutations(body, labels):
    marker = (
        b"The fusion rules are invariant under the group generated by the "
        b"following permutations:")
    if marker not in body:
        return [], False
    tail = body.split(marker, 1)[1]
    subring_marker = (
        b"The following elements form non-trivial sub fusion rings")
    block = tail.split(subring_marker, 1)[0].strip()
    match = re.fullmatch(rb"\$\$\s*\\\{(.*)\\\}\s*\$\$", block, re.S)
    if match is None:
        raise AnyonWikiBasedRingInventoryRejected(
            "automorphism display escaped its registered wrapper")
    entries = [entry.strip() for entry in match.group(1).split(b",")]
    if not entries or any(not entry for entry in entries):
        raise AnyonWikiBasedRingInventoryRejected(
            "automorphism display has an empty permutation")
    permutations = []
    seen = set()
    for entry in entries:
        cycles = re.findall(rb"\(([^()]*)\)", entry)
        remainder = re.sub(rb"\([^()]*\)", b"", entry)
        if not cycles or remainder.strip():
            raise AnyonWikiBasedRingInventoryRejected(
                "automorphism display escaped disjoint-cycle notation")
        mapping = {value: value for value in labels}
        moved = set()
        for cycle in cycles:
            values = _displayed_object_labels(
                cycle, label="automorphism cycle")
            if (
                    len(values) < 2 or any(value not in labels for value in values) or
                    moved.intersection(values)):
                raise AnyonWikiBasedRingInventoryRejected(
                    "automorphism cycle is outside the basis or not disjoint")
            moved.update(values)
            for index, value in enumerate(values):
                mapping[value] = values[(index + 1) % len(values)]
        key = tuple(mapping[value] for value in labels)
        if key in seen:
            raise AnyonWikiBasedRingInventoryRejected(
                "automorphism display repeats a permutation")
        seen.add(key)
        permutations.append(mapping)
    return permutations, True


def _source_subfusion_inventory(body, labels):
    marker = b"The following elements form non-trivial sub fusion rings"
    if marker not in body:
        return [], False
    table = body.split(marker, 1)[1].strip()
    lines = table.splitlines()
    if lines[:2] != [
            b"| Elements | SubRing |", b"| :------ | :------ |"]:
        raise AnyonWikiBasedRingInventoryRejected(
            "subfusion inventory has an unknown table header")
    row_pattern = re.compile(
        rb"^\| \$\$ \\\{(.*?)\\\} \$\$ \| .*"
        rb"\]\(\{% link pages/FRPages/"
        rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md %\}\) \|$")
    rows = []
    seen = set()
    for line in lines[2:]:
        if not line.strip():
            continue
        match = row_pattern.fullmatch(line)
        if match is None:
            raise AnyonWikiBasedRingInventoryRejected(
                "subfusion inventory row escaped its exact grammar")
        subset = _displayed_object_labels(
            match.group(1), label="subfusion inventory row")
        if (
                any(value not in labels for value in subset) or
                "1" not in subset or len(subset) in (1, len(labels))):
            raise AnyonWikiBasedRingInventoryRejected(
                "subfusion inventory row is not a proper nontrivial subset")
        key = tuple(subset)
        if key in seen:
            raise AnyonWikiBasedRingInventoryRejected(
                "subfusion inventory repeats an object subset")
        seen.add(key)
        rows.append({
            "basis_labels": subset,
            "linked_ring": match.group(2).decode("ascii"),
        })
    if not rows:
        raise AnyonWikiBasedRingInventoryRejected(
            "displayed subfusion inventory is empty")
    return rows, True


def _source_adjoint_and_upper_series(body, labels):
    divider = b"The [ upper central series ]"
    if divider not in body:
        raise AnyonWikiBasedRingInventoryRejected(
            "adjoint section lacks the upper-central-series field")
    adjoint_raw, upper_tail = body.split(divider, 1)
    adjoint_link = None
    if b"is the ring itself." in adjoint_raw:
        adjoint = list(labels)
    elif b"is the trivial ring." in adjoint_raw:
        adjoint = ["1"]
    else:
        prefix = adjoint_raw.split(b", form the [ adjoint subring ]", 1)
        if len(prefix) != 2:
            raise AnyonWikiBasedRingInventoryRejected(
                "adjoint-subring assertion escaped its registered grammar")
        adjoint = _displayed_object_labels(
            prefix[0], label="adjoint-subring assertion")
        links = re.findall(
            rb"pages/FRPages/"
            rb"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md", prefix[1])
        if len(links) != 1:
            raise AnyonWikiBasedRingInventoryRejected(
                "adjoint-subring assertion has no unique linked ring")
        adjoint_link = links[0].decode("ascii")
    if any(value not in labels for value in adjoint) or "1" not in adjoint:
        raise AnyonWikiBasedRingInventoryRejected(
            "adjoint-subring assertion leaves the ring basis")
    trivial_branch = b"is trivial." in upper_tail
    displayed_branch_count = upper_tail.count(b"is the following:")
    if trivial_branch == (displayed_branch_count > 0) or displayed_branch_count > 1:
        raise AnyonWikiBasedRingInventoryRejected(
            "upper central series branch is absent or ambiguous")
    if trivial_branch:
        transitions = []
        ring_display_tokens = []
    elif displayed_branch_count == 1:
        branches = upper_tail.split(b"is the following:", 1)
        if len(branches) != 2:
            raise AnyonWikiBasedRingInventoryRejected(
                "upper central series has no unique displayed formula")
        formula_match = re.fullmatch(
            rb"\s*\$\$\s*(.*?)\s*\$\$\s*", branches[1], re.S)
        if formula_match is None:
            raise AnyonWikiBasedRingInventoryRejected(
                "upper central series formula escaped its display grammar")
        formula = formula_match.group(1)
        step_matches = list(re.finditer(
            rb"\\underset\{(.*?)\}\{\\supset\}", formula, re.S))
        if not step_matches:
            raise AnyonWikiBasedRingInventoryRejected(
                "upper central series has no displayed transition")
        raw_ring_tokens = []
        cursor = 0
        for match in step_matches:
            raw_ring_tokens.append(formula[cursor:match.start()])
            cursor = match.end()
        raw_ring_tokens.append(formula[cursor:])
        ring_display_tokens = []
        for raw_token in raw_ring_tokens:
            token = b" ".join(raw_token.split())
            try:
                decoded = token.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise AnyonWikiBasedRingInventoryRejected(
                    "upper-central ring display token is not UTF-8") from exc
            if (
                    not decoded or unicodedata.normalize("NFC", decoded) !=
                    decoded or any(ord(character) < 32 for character in decoded)):
                raise AnyonWikiBasedRingInventoryRejected(
                    "upper-central ring display token is not portable text")
            ring_display_tokens.append(decoded)
        if len(ring_display_tokens) != len(step_matches) + 1:
            raise AssertionError("upper-central lineage partition failed")
        transitions = []
        parent_rank = len(labels)
        for match in step_matches:
            subset = _displayed_object_labels(
                match.group(1), label="upper-central-series transition")
            local_labels = {
                str(value) for value in range(1, parent_rank + 1)}
            if (
                    any(value not in local_labels for value in subset) or
                    "1" not in subset):
                raise AnyonWikiBasedRingInventoryRejected(
                    "upper-central-series transition leaves its local parent "
                    "presentation")
            transitions.append(subset)
            parent_rank = len(subset)
    else:  # pragma: no cover - the exclusive branch check above is exhaustive.
        raise AssertionError("upper-central branch partition failed")
    if transitions and transitions[0] != adjoint:
        raise AnyonWikiBasedRingInventoryRejected(
            "first upper-central transition differs from the displayed "
            "adjoint subset")
    return adjoint, adjoint_link, {
        "transition_basis_labels": transitions,
        "source_ring_display_tokens": ring_display_tokens,
        "rank_sequence": [len(labels)] + [
            len(subset) for subset in transitions],
        "transition_labels_are_local_to_each_parent_presentation": True,
        "inter_presentation_maps_supplied_by_source": False,
    }


def _source_universal_grading(body, labels):
    if b"This fusion ring allows only the trivial grading." in body:
        return {
            "source_group_name_token": "trivial",
            "components": [{"degree": "1", "basis_labels": list(labels)}],
            "degree_by_basis_label": [[label, "1"] for label in labels],
            "multiplication_table": [["1"]],
        }
    pairs = re.findall(
        rb"\\text\{deg\}\(\\mathbf\{([0-9]+)\}\) = "
        rb"\\mathbf\{([0-9]+)\}'", body)
    if len(pairs) != len(labels):
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading does not assign every basis label once")
    degree_by_label = []
    components = {}
    seen_labels = set()
    for raw_label, raw_degree in pairs:
        label = raw_label.decode("ascii")
        degree = raw_degree.decode("ascii")
        if label not in labels or label in seen_labels:
            raise AnyonWikiBasedRingInventoryRejected(
                "universal grading repeats or leaves the basis")
        seen_labels.add(label)
        degree_by_label.append([label, degree])
        components.setdefault(degree, []).append(label)
    if seen_labels != set(labels):
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading omits a basis label")
    degrees = sorted(components, key=int)
    if degrees != [str(index + 1) for index in range(len(degrees))]:
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading degrees are not contiguous source labels")
    name_match = re.search(
        rb"where the degrees form the group \$\$ (.*?) \$\$ with "
        rb"multiplication table:", body, re.S)
    if name_match is None:
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading has no source group-name token")
    count = len(degrees)
    table_pattern = re.compile(
        rb"\\begin\{array\}\{\|" + (b"l" * count) +
        rb"\|\}\n\\hline\n(.*?)\\hline\n\\end\{array\}", re.S)
    tables = table_pattern.findall(body)
    if len(tables) != 1:
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading has no unique rank-shaped group table")
    table = []
    rows = [row.strip() for row in tables[0].split(b"\\\\\n") if row.strip()]
    if len(rows) != count:
        raise AnyonWikiBasedRingInventoryRejected(
            "universal grading group table has the wrong row count")
    token = re.compile(rb"\\mathbf\{([0-9]+)\}'")
    for row in rows:
        cells = [cell.strip() for cell in row.split(b"&")]
        if len(cells) != count:
            raise AnyonWikiBasedRingInventoryRejected(
                "universal grading group table has the wrong column count")
        decoded = []
        for cell in cells:
            match = token.fullmatch(cell)
            if match is None:
                raise AnyonWikiBasedRingInventoryRejected(
                    "universal grading group cell escaped its exact grammar")
            decoded.append(match.group(1).decode("ascii"))
        if any(value not in degrees for value in decoded):
            raise AnyonWikiBasedRingInventoryRejected(
                "universal grading table leaves its degree set")
        table.append(decoded)
    return {
        "source_group_name_token": name_match.group(1).decode("utf-8"),
        "components": [
            {"degree": degree, "basis_labels": components[degree]}
            for degree in degrees],
        "degree_by_basis_label": degree_by_label,
        "multiplication_table": table,
    }


def scientific_structure_assertions_from_page(raw, ring):
    """Parse exact source assertions without deciding their truth."""
    partition_page(raw, ring)
    rank = int(_portable_ring(ring).split("_")[1])
    labels = [str(value) for value in range(1, rank + 1)]
    fusion_body = _section_body(raw, "Fusion Rules")
    permutations, automorphisms_displayed = _source_automorphism_permutations(
        fusion_body, labels)
    subrings, subrings_displayed = _source_subfusion_inventory(
        fusion_body, labels)
    adjoint, adjoint_link, upper = _source_adjoint_and_upper_series(
        _section_body(raw, "Adjoint Subring"), labels)
    grading = _source_universal_grading(
        _section_body(raw, "Universal grading"), labels)
    return {
        "ring": ring,
        "labels": labels,
        "listed_automorphism_permutations": permutations,
        "automorphism_permutations_displayed": automorphisms_displayed,
        "proper_nontrivial_subfusion_inventory": subrings,
        "subfusion_inventory_displayed": subrings_displayed,
        "adjoint_subring": adjoint,
        "adjoint_linked_ring": adjoint_link,
        "upper_central_series_display": upper,
        "universal_grading": grading,
        "source_assertions_validated": False,
        "external_reproduction_authority_granted": False,
    }


def partition_page(raw, ring):
    """Return a unique, lossless page partition and its open obligations."""
    ring = _portable_ring(ring)
    if not isinstance(raw, bytes) or not raw:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page bytes are absent")
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page is not UTF-8") from exc
    if b"\r" in raw:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page has an undeclared newline convention")

    matches = list(HEADING.finditer(raw))
    if len(matches) not in (len(EXPECTED_SECTIONS) + 1,
                            len(EXPECTED_SECTIONS) + 2):
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page has an unexpected heading count")
    title = _decoded_heading(matches[0].group(1))
    names = tuple(_decoded_heading(match.group(1)) for match in matches[1:])
    if names[:len(EXPECTED_SECTIONS)] != EXPECTED_SECTIONS:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring scientific sections are missing or reordered")
    trailing = names[len(EXPECTED_SECTIONS):]
    if trailing not in ((), OPTIONAL_TRAILING_SECTIONS):
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page has an unregistered trailing section")

    segments = []

    def add(key, start, end, body_start=None):
        piece = raw[start:end]
        if not piece:
            raise AnyonWikiBasedRingInventoryRejected(
                "based-ring page partition contains an empty raw segment")
        row = {
            "field_family": key,
            "byte_count": len(piece),
            "sha256": _sha256(piece),
            **SECTION_OBLIGATIONS[key],
        }
        if body_start is not None:
            body = raw[body_start:end]
            row["body_byte_count"] = len(body)
            row["body_sha256"] = _sha256(body)
            if key == "Categorifications":
                row["source_branch"] = _categorification_branch(body)
            elif key == r"Representations of $SL_2(\mathbb{Z})$":
                row["source_branch"] = _modular_branch(body)
        segments.append(row)
        return piece

    pieces = [add("source-preamble", 0, matches[0].start())]
    first_end = matches[1].start()
    pieces.append(add(
        "source-title", matches[0].start(), first_end,
        body_start=matches[0].end()))
    for index, match in enumerate(matches[1:], 1):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        key = names[index - 1]
        pieces.append(add(key, match.start(), end, body_start=match.end()))
    if b"".join(pieces) != raw:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page partition is not lossless")
    if len({row["field_family"] for row in segments}) != len(segments):
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail page repeats a field family")
    return {
        "ring": ring,
        "page_sha256": _sha256(raw),
        "page_byte_count": len(raw),
        "title_source_token": title,
        "field_families": segments,
        "exact_byte_partition": True,
        "scientific_truth_validated": False,
        "external_reproduction_authority_granted": False,
    }


def _resolve_root(configured):
    for candidate in (configured,
                      os.path.join(configured or "", "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(candidate, "pages", "FRPages")):
            return os.path.realpath(candidate)
    raise AnyonWikiBasedRingInventoryRejected(
        "AnyonWiki root does not contain based-ring detail pages")


def census(configured_root):
    """Inventory every ring page selected by the pinned public ring list."""
    root = _resolve_root(configured_root)
    list_path = os.path.join(root, "pages", "Lists", "losmffr.md")
    with open(list_path, "rb") as handle:
        list_raw = handle.read()
    rings = [token.decode("ascii") for token in RING_LINK.findall(list_raw)]
    if not rings or len(rings) != len(set(rings)):
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring list is empty or repeats a detail page")
    rings = sorted(rings)
    page_dir = os.path.join(root, "pages", "FRPages")
    page_rings = []
    for name in sorted(os.listdir(page_dir)):
        match = re.fullmatch(
            r"(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md", name)
        path = os.path.join(page_dir, name)
        if not match or not os.path.isfile(path) or os.path.islink(path):
            raise AnyonWikiBasedRingInventoryRejected(
                "based-ring page tree contains an untyped entry")
        page_rings.append(match.group(1))
    if page_rings != rings:
        raise AnyonWikiBasedRingInventoryRejected(
            "based-ring detail pages differ from public membership")

    field_counts = Counter()
    branch_counts = Counter()
    unique_bodies = {}
    ordered_digest = hashlib.sha256()
    for ring in rings:
        with open(os.path.join(page_dir, ring + ".md"), "rb") as handle:
            raw = handle.read()
        inventory = partition_page(raw, ring)
        page_fusion = fusion_tensor_from_page(raw, ring)
        multtab_path = os.path.join(
            root, "data", "FusionRings", ring, "multtab.csv")
        with open(multtab_path, "rb") as handle:
            multtab_fusion = fusion_tensor_from_multtab(handle.read(), ring)
        if page_fusion != multtab_fusion:
            raise AnyonWikiBasedRingInventoryRejected(
                "detail-page and CSV fusion tensors differ")
        fusion_body = _section_body(raw, "Fusion Rules")
        branch_counts[(
            "Fusion Rules",
            "AUTOMORPHISM_GENERATORS_PRESENT" if
            b"fusion rules are invariant under the group generated" in
            fusion_body else "AUTOMORPHISM_DISPLAY_ABSENT")] += 1
        branch_counts[(
            "Fusion Rules",
            "SUBFUSION_INVENTORY_PRESENT" if
            b"non-trivial sub fusion rings" in fusion_body else
            "SUBFUSION_DISPLAY_ABSENT")] += 1
        ordered_digest.update(ring.encode("ascii") + b"\0")
        ordered_digest.update(inventory["page_sha256"].encode("ascii") + b"\n")
        for row in inventory["field_families"]:
            key = row["field_family"]
            field_counts[key] += 1
            unique_bodies.setdefault(key, set()).add(row.get(
                "body_sha256", row["sha256"]))
            if "source_branch" in row:
                branch_counts[(key, row["source_branch"])] += 1
    return {
        "source_id": "anyonwiki",
        "record_kind": "based_ring_record",
        "pinned_snapshot_page_count": len(rings),
        "field_family_occurrence_counts": dict(sorted(field_counts.items())),
        "field_family_unique_body_counts": {
            key: len(value) for key, value in sorted(unique_bodies.items())},
        "source_branch_counts": [
            {"field_family": key[0], "source_branch": key[1], "count": count}
            for key, count in sorted(branch_counts.items())
        ],
        "ordered_page_digest_sha256": ordered_digest.hexdigest(),
        "all_listed_pages_exactly_partitioned": True,
        "page_csv_exact_fusion_correlations_complete": True,
        "scientific_truth_validated": False,
        "external_reproduction_authority_granted": False,
        "pinned_counts_are_capability_limits": False,
    }
