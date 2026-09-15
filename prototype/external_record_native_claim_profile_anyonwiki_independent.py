"""Independent source replay for candidate AnyonWiki native-claim profiles.

This module intentionally does not import the primary AnyonWiki native-claim
adapter.  It reparses the four pinned source channels and reconstructs the
only permitted generic-profile fields and items.  Passing replay authenticates
that source-local projection; it grants no category-reference, novelty,
mapping, external-error, admission, writer, or product role.

Aggregate numeric rows are independently tokenized from exact member bytes.
Finite decimal F/R/pivotal values remain source tokens rather than exact
algebraic values or source-correctness evidence, and an absent optional
hexagon member remains absence rather than a negative scientific assertion.

Pinned official repository history independently establishes that the table's
current T/F tokens descend from True/False Boolean cells.  Replay therefore
keeps T as a positive existential, represents F as the source's negative
Boolean assertion, and keeps blank as source-field absence.  The history gives
F the source's nonexistence claim, but grants no theorem/proof/truth authority.
"""

import csv
import hashlib
import io
import os
import posixpath
import re
import subprocess
import zipfile

import jsonschema

from autotqft.evidence import exact_json as CI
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
PRIMARY_ADAPTER_PATH = os.path.join(
    _HERE, "external_record_native_claim_profile_anyonwiki.py")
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
_FINAL_FIVE_CELLS = re.compile(
    r"\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|\s*$")
_DECIMAL_TOKEN = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_NONSPACE_TOKEN = re.compile(r"\S+")
_AGGREGATE_SEMANTIC_TEXT = (
    "All numeric solutions of the pentagon and hexagon equations",
    "files can be found for the pentagon, hexagon, and pivotal structures",
    "the last two to the real and imaginary parts of the corresponding "
    "F-symbol",
    "A similar convention is used for the solutions to the hexagon and "
    "pivotal equations",
)
_PROJECTION_RAW_KEYS = frozenset({
    "s_raw", "twist_row_raw", "category_path_raw", "structconst_raw",
    "pentsol_raw", "pivsol_raw", "hexsol_raw", "individual_zip_raw",
    "multtab_raw",
})

_RING_COLUMNS = ("FC", "PFC", "UFC", "BFC", "MFC")
_CATEGORY_PROPERTIES = (
    "braided", "unitary", "spherical", "ribbon", "modular")
_SEMANTIC_PATHS = {
    "ring_list": "pages/Lists/losmffr.md",
    "category_list": "pages/Lists/losmffc.md",
    "s_matrix_concept": "pages/Concepts/S-Matrix.md",
}


class AnyonWikiNativeClaimIndependentRejected(ValueError):
    """Independent source replay failed closed."""


class AnyonWikiNativeClaimIndependentOperationalUnavailable(
        AnyonWikiNativeClaimIndependentRejected):
    """Required local source/history bytes are unavailable; no error verdict."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _exact_json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not exact JSON") from exc


def _resolve_root(configured):
    for candidate in (
            configured,
            os.path.join(configured, "anyonwiki.github.io")
            if configured else None):
        if candidate and os.path.isfile(
                os.path.join(candidate, "pages", "Lists", "losmffr.md")):
            return os.path.realpath(candidate)
    raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
        "cannot resolve the AnyonWiki root")


def _git_head(root):
    completed = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"], capture_output=True,
        text=True, check=False, timeout=30)
    oid = completed.stdout.strip().lower()
    if (
            completed.returncode != 0 or
            re.fullmatch(r"[0-9a-f]{40,64}", oid) is None):
        raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
            "cannot authenticate the AnyonWiki git commit")
    return oid


def _run_git(root, arguments, label):
    result = subprocess.run(
        ["git", "-C", root] + list(arguments), capture_output=True,
        check=False, timeout=30)
    if result.returncode:
        raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
            "official source history is unavailable at " + label)
    return result.stdout


def _object_digest(kind, raw):
    prefix = kind.encode("ascii") + b" " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(prefix + raw).hexdigest()


def _history_object(root, kind, expected, label):
    raw = _run_git(root, ("cat-file", kind, expected["oid"]), label)
    observed = (_object_digest(kind, raw), len(raw), _sha256(raw))
    wanted = (expected["oid"], expected["byte_count"], expected["sha256"])
    if observed != wanted:
        raise AnyonWikiNativeClaimIndependentRejected(
            "official source history object mismatch at " + label)
    return raw


def _history_oid(root, expression, label):
    raw = _run_git(root, ("rev-parse", expression), label)
    try:
        value = raw.decode("ascii").strip().lower()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history OID is not ASCII at " + label) from exc
    if re.fullmatch(r"[0-9a-f]{40}", value) is None:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history OID is malformed at " + label)
    return value


def _independent_history_transition(root, current_oid, path, protocol, row):
    commit = row["commit_oid"]
    parent = row["parent_oid"]
    if row["commit_object"]["oid"] != commit:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history commit OID is not self-consistent")
    commit_bytes = _history_object(
        root, "commit", row["commit_object"], row["role"] + " commit")
    if _history_oid(root, commit + "^", "commit parent") != parent:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history parent relation changed")
    pieces = commit_bytes.split(b"\n\n", 1)
    if len(pieces) != 2:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history commit message has no exact boundary")
    message_bytes = pieces[1]
    if message_bytes.endswith(b"\n"):
        message_bytes = message_bytes[:-1]
    try:
        message = message_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history commit message is not UTF-8") from exc
    if message != row["commit_message"]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history commit message changed")

    before_oid = _history_oid(root, parent + ":" + path, "parent path")
    after_oid = _history_oid(root, commit + ":" + path, "commit path")
    if (
            before_oid != row["before_blob"]["oid"] or
            after_oid != row["after_blob"]["oid"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "history tree-to-blob relation changed")
    before = _history_object(
        root, "blob", row["before_blob"], row["role"] + " before blob")
    after = _history_object(
        root, "blob", row["after_blob"], row["role"] + " after blob")

    if protocol != "git-diff-no-ext-no-textconv-binary-full-index-no-renames@v1":
        raise AnyonWikiNativeClaimIndependentRejected(
            "unknown history diff protocol")
    patch = _run_git(root, (
        "-c", "core.abbrev=40", "-c", "color.ui=false", "diff",
        "--no-ext-diff", "--no-textconv", "--binary", "--full-index",
        "--no-renames", parent, commit, "--", path), "transition diff")
    if (len(patch), _sha256(patch)) != (
            row["diff"]["byte_count"], row["diff"]["sha256"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "history diff bytes changed")
    names = _run_git(root, (
        "diff-tree", "--no-commit-id", "--name-only", "--no-renames",
        "-r", commit), "transition path inventory")
    try:
        changed_paths = names.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history path inventory is not UTF-8") from exc
    if changed_paths != [path]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history transition is not isolated to the ring table")
    ancestry = subprocess.run(
        ["git", "-C", root, "merge-base", "--is-ancestor", commit,
         current_oid], capture_output=True, check=False, timeout=30)
    if ancestry.returncode not in (0, 1):
        raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
            "official source transition ancestry is unavailable")
    if ancestry.returncode == 1:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history transition is not in the current source ancestry")

    change = row["transformation"]
    if change["kind"] == "whole_blob_token_substitution":
        reconstructed = before
        for replacement in change["replacements"]:
            old = replacement["before"].encode("utf-8")
            new = replacement["after"].encode("utf-8")
            if reconstructed.count(old) != replacement["count"]:
                raise AnyonWikiNativeClaimIndependentRejected(
                    "history substitution multiplicity changed")
            reconstructed = reconstructed.replace(old, new)
        if reconstructed != after:
            raise AnyonWikiNativeClaimIndependentRejected(
                "history substitution does not reconstruct the child blob")
        return

    if change["kind"] != "single_ring_status_cell_replacement":
        raise AnyonWikiNativeClaimIndependentRejected(
            "history transformation kind is outside the contract")
    left = before.splitlines(keepends=True)
    right = after.splitlines(keepends=True)
    marker = change["target_row_marker"].encode("utf-8")
    left_targets = [index for index, line in enumerate(left) if marker in line]
    right_targets = [index for index, line in enumerate(right) if marker in line]
    if len(left) != len(right):
        raise AnyonWikiNativeClaimIndependentRejected(
            "explicit-F transition changed the line inventory")
    different = [index for index in range(len(left)) if left[index] != right[index]]
    if left_targets != right_targets or len(left_targets) != 1 or different != left_targets:
        raise AnyonWikiNativeClaimIndependentRejected(
            "explicit-F transition is not a unique-row edit")
    target = left_targets[0]
    try:
        old_cells = _final_five(left[target].decode("utf-8"), "old history row")
        new_cells = _final_five(right[target].decode("utf-8"), "new history row")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "explicit-F history row is not UTF-8") from exc
    position = _RING_COLUMNS.index(change["column"])
    old_others = old_cells[:position] + old_cells[position + 1:]
    new_others = new_cells[:position] + new_cells[position + 1:]
    if (
            old_cells[position] != change["before_token"] or
            new_cells[position] != change["after_token"] or
            old_others != new_others):
        raise AnyonWikiNativeClaimIndependentRejected(
            "explicit-F history cell edit differs from its binding")
    for count_key, blob in (
            ("token_counts_before", before), ("token_counts_after", after)):
        expected_counts = change[count_key]
        if [item["token"] for item in expected_counts] != ["True", "False", "?"]:
            raise AnyonWikiNativeClaimIndependentRejected(
                "explicit-F history count keys changed")
        observed_counts = [
            blob.count(item["token"].encode("utf-8"))
            for item in expected_counts]
        if observed_counts != [item["count"] for item in expected_counts]:
            raise AnyonWikiNativeClaimIndependentRejected(
                "explicit-F history token counts changed")


def _independent_history(root, semantic):
    evidence = semantic["ring_status_history_evidence"]
    by_role = {item["role"]: item for item in evidence["transitions"]}
    if len(by_role) != 3:
        raise AnyonWikiNativeClaimIndependentRejected(
            "history transition role inventory is not unique")
    for row in evidence["transitions"]:
        _independent_history_transition(
            root, semantic["source_commit_oid"], evidence["path"],
            evidence["diff_protocol"], row)
    for requirement in evidence["required_transition_ancestry"]:
        ancestor = by_role[requirement["ancestor_role"]]["commit_oid"]
        descendant = by_role[requirement["descendant_role"]]["commit_oid"]
        result = subprocess.run(
            ["git", "-C", root, "merge-base", "--is-ancestor", ancestor,
             descendant], capture_output=True, check=False, timeout=30)
        if result.returncode not in (0, 1):
            raise AnyonWikiNativeClaimIndependentOperationalUnavailable(
                "history token-transition ancestry is unavailable")
        if result.returncode == 1:
            raise AnyonWikiNativeClaimIndependentRejected(
                "history token-transition ancestry changed")


def _semantic_profile(root, path):
    raw = _read(path)
    document = _exact_json(raw, "AnyonWiki semantic profile")
    schema_raw = _read(SEMANTIC_SCHEMA_PATH)
    schema = _exact_json(schema_raw, "AnyonWiki semantic schema")
    try:
        jsonschema.Draft202012Validator(schema).validate(document)
    except (jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki semantic profile failed its schema") from exc
    if (
            document["schema"] != SEMANTIC_SCHEMA or
            document["authority"] != SEMANTIC_AUTHORITY or
            document["source_id"] != "anyonwiki" or
            {role: value["path"]
             for role, value in document["source_documents"].items()}
            != _SEMANTIC_PATHS or
            [row["column"] for row in
             document["ring_categorifiability_status_table"]["columns"]]
            != list(_RING_COLUMNS) or
            [row["property"] for row in
             document["listed_category_table"]["properties"]]
            != list(_CATEGORY_PROPERTIES) or
            any(document["claim_boundaries"].values())):
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki semantic scope or authority changed")
    if _git_head(root) != document["source_commit_oid"]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki semantic profile names another source commit")
    _independent_history(root, document)

    source_bytes = {}
    for role, relative in _SEMANTIC_PATHS.items():
        content = _read(os.path.join(root, *relative.split("/")))
        binding = document["source_documents"][role]
        if (
                len(content) != binding["byte_count"] or
                _sha256(content) != binding["sha256"]):
            raise AnyonWikiNativeClaimIndependentRejected(
                "AnyonWiki semantic document bytes changed at " + role)
        source_bytes[role] = content
    try:
        concept = source_bytes["s_matrix_concept"].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki S-matrix concept page is not UTF-8") from exc
    if (
            "does not guarantee" not in concept or
            "does not imply that all" not in concept):
        raise AnyonWikiNativeClaimIndependentRejected(
            "the bound concept page lacks the ring/category boundary text")
    try:
        category_text = source_bytes["category_list"].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki category source document is not UTF-8") from exc
    if any(fragment not in category_text
           for fragment in _AGGREGATE_SEMANTIC_TEXT):
        raise AnyonWikiNativeClaimIndependentRejected(
            "the category page lacks aggregate numeric-data semantics")
    return document, raw, schema_raw, source_bytes


def _profile(profile_or_raw):
    if isinstance(profile_or_raw, bytes):
        return NATIVE.loads_exact_profile(profile_or_raw)
    return NATIVE.validate_profile(profile_or_raw)


def _artifact_bytes(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " artifact is absent") from exc
    if not isinstance(raw, bytes):
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " artifact is not bytes")
    return raw


def _one_record(records_by_id, record_id):
    try:
        return records_by_id[record_id]
    except KeyError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "source universe has no unique requested record") from exc


def _source_item(items_by_path, record, root, relative, source_cache):
    try:
        item = items_by_path[relative]
    except KeyError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "source universe has no unique expected raw item") from exc
    if (
            item["item_id"] not in record["raw_item_ids"] or
            record["record_id"] not in item["record_ids"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "expected raw item is not mutually attached to its record")
    raw = source_cache.get(relative)
    if raw is None:
        raw = _read(os.path.join(root, *relative.split("/")))
        source_cache[relative] = raw
    if (
            len(raw) != item["byte_length"] or
            _sha256(raw) != item["sha256"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "source-universe raw item bytes changed")
    return item, raw


def _lines(raw, label):
    try:
        return raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc


def _matching_row(raw, marker, label):
    rows = [line for line in _lines(raw, label) if marker in line]
    if len(rows) != 1:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " has no unique source row")
    return rows[0]


def _final_five(line, label):
    match = _FINAL_FIVE_CELLS.search(line)
    if match is None:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " does not have five terminal property cells")
    return [value.strip() for value in match.groups()]


def _csv_rows(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc
    rows = []
    for row in csv.reader(io.StringIO(text)):
        values = [value.strip() for value in row]
        if any(values):
            if any(not value for value in values):
                raise AnyonWikiNativeClaimIndependentRejected(
                    label + " has an empty token")
            rows.append(values)
    if not rows:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is empty")
    return rows


def _nonblank_lines(raw, label):
    try:
        rows = raw.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " is not UTF-8") from exc
    selected = [row.encode("utf-8") for row in rows if row.strip()]
    if not selected:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is empty")
    return selected


def _fusion_tensor_projection(ring, raw):
    try:
        rank = int(ring.split("_")[1])
        text = raw.decode("utf-8")
    except (IndexError, ValueError, UnicodeDecodeError) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "independent multiplication table has no exact rank/UTF-8") \
            from exc
    coefficients = {}
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        tokens = [token.strip() for token in line.split(",")]
        if len(tokens) != 4 or any(not re.fullmatch(r"[0-9]+", token)
                                   for token in tokens):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent multiplication row is not four natural numbers")
        a, b, c, multiplicity = map(int, tokens)
        if (
                min(a, b, c, multiplicity) < 1 or
                max(a, b, c) > rank or (a, b, c) in coefficients):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent multiplication coordinate is invalid")
        coefficients[(a, b, c)] = multiplicity
    if not coefficients or {
            label for coordinate in coefficients for label in coordinate
    } != set(range(1, rank + 1)):
        raise AnyonWikiNativeClaimIndependentRejected(
            "independent multiplication table has incomplete label support")
    return {
        "rank": rank,
        "labels": [str(value) for value in range(1, rank + 1)],
        "unit_label": "1",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())],
        "zero_coefficients_implicit": True,
    }


def _ring_projection(
        ring, semantic, source_bytes, items_by_path, record, root,
        source_cache):
    row = _matching_row(
        source_bytes["ring_list"], "pages/FRPages/%s.md" % ring,
        "AnyonWiki ring list")
    tokens = _final_five(row, "AnyonWiki ring list")
    allowed = set(semantic[
        "ring_categorifiability_status_table"]["tokens"].values())
    if any(token not in allowed for token in tokens):
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki ring row contains an unknown truth token")
    multtab_path = semantic["based_ring_exact_fusion_tensor"][
        "source_path_template"].replace("{ring}", ring)
    _multtab_item, multtab_raw = _source_item(
        items_by_path, record, root, multtab_path, source_cache)
    return {
        "semantic_scope": (
            "ring_status_and_exact_fusion_tensor_detail_science_pending"),
        "ring": ring,
        "multtab_path": multtab_path,
        "multtab_raw": multtab_raw,
        "fusion_tensor": _fusion_tensor_projection(ring, multtab_raw),
        "fields": [
            {"column": column, "token": token}
            for column, token in zip(_RING_COLUMNS, tokens)],
    }


def _category_projection(ring, category, semantic, source_bytes):
    data_link = "data/NumericCategories/%s/data_%s.zip" % (
        ring, category)
    row = _matching_row(
        source_bytes["category_list"], data_link,
        "AnyonWiki listed-category table")
    cells = _final_five(row, "AnyonWiki listed-category table")
    fields = []
    for rule, cell in zip(
            semantic["listed_category_table"]["properties"], cells):
        icons = _ICON.findall(cell)
        if not cell:
            present = False
        elif icons == [rule["icon_path"]]:
            present = True
        else:
            raise AnyonWikiNativeClaimIndependentRejected(
                "listed-category property is neither blank nor its exact icon")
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


def _modular_projection(
        items_by_path, record, root, source_cache, ring, block, row):
    base = "data/FusionRings/%s" % ring
    s_path = "%s/smat_%d.csv" % (base, block)
    twist_path = "%s/twistfactors_%d.csv" % (base, block)
    _s_item, s_raw = _source_item(
        items_by_path, record, root, s_path, source_cache)
    _twist_item, twist_raw = _source_item(
        items_by_path, record, root, twist_path, source_cache)
    s_tokens = _csv_rows(s_raw, "AnyonWiki fusion-ring S matrix")
    twist_rows = _csv_rows(
        twist_raw, "AnyonWiki fusion-ring twist block")
    raw_twist_rows = _nonblank_lines(
        twist_raw, "AnyonWiki fusion-ring twist block")
    if row < 1 or row > len(twist_rows):
        raise AnyonWikiNativeClaimIndependentRejected(
            "twist-row locator is outside the source block")
    return {
        "semantic_scope": "fusion_ring_associated_s_t_row_only",
        "ring": ring,
        "block": block,
        "row": row,
        "s_path": s_path,
        "twist_path": twist_path,
        "s_tokens": s_tokens,
        "twist_tokens": twist_rows[row - 1],
        "s_raw": s_raw,
        "twist_row_raw": raw_twist_rows[row - 1],
    }


def _aggregate_archive(
        items_by_path, record, root, semantic, source_cache, archive_cache):
    relative = semantic["aggregate_archive_categories"]["archive_path"]
    source_item, archive_raw = _source_item(
        items_by_path, record, root, relative, source_cache)
    cached = archive_cache.get(relative)
    if cached is None:
        try:
            handle = zipfile.ZipFile(io.BytesIO(archive_raw))
            information = handle.infolist()
        except (OSError, zipfile.BadZipFile) as exc:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate source item is not a readable ZIP") from exc
        all_names = tuple(row.filename for row in information)
        if len(set(all_names)) != len(all_names):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate ZIP has duplicate member names")
        file_names = []
        for row in information:
            name = row.filename
            reduced = posixpath.normpath(name)
            parts = reduced.split("/")
            if (
                    not name or "\\" in name or name[:1] == "/" or
                    reduced != name.rstrip("/") or
                    any(part in {"", ".", ".."} for part in parts)):
                raise AnyonWikiNativeClaimIndependentRejected(
                    "aggregate ZIP contains an unsafe member path")
            if not row.is_dir():
                file_names.append(name)
        cached = (
            source_item["item_id"], handle, frozenset(file_names))
        archive_cache[relative] = cached
    if cached[0] != source_item["item_id"]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate ZIP source-item binding changed")
    return source_item, cached[1], cached[2]


def _read_archive_member(handle, names, member, label):
    if member not in names:
        raise AnyonWikiNativeClaimIndependentRejected(label + " is missing")
    try:
        with handle.open(member, "r") as stream:
            return stream.read()
    except (KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " cannot be independently read") from exc


def _independent_support_summary(raw, rank):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate support is not UTF-8") from exc
    triples = set()
    used_labels = set()
    count = 0
    for source_line_number, line in enumerate(text.splitlines(), 1):
        tokens = _NONSPACE_TOKEN.findall(line)
        if not tokens:
            continue
        if len(tokens) != 3 or any(
                re.fullmatch(r"[0-9]+", token) is None for token in tokens):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support row %d is not three positive integers" %
                source_line_number)
        triple = tuple(map(int, tokens))
        if any(not 1 <= value <= rank for value in triple):
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support coordinate is outside its rank")
        if triple in triples:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate support repeats a source triple")
        triples.add(triple)
        used_labels.update(triple)
        count += 1
    if count == 0 or used_labels != set(range(1, rank + 1)):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate support label domain is incomplete")
    return {
        "source_row_count": count,
        "coordinate_label_count": 3,
        "source_rank": rank,
        "raw_sha256": _sha256(raw),
    }


def _independent_numeric_summary(raw, rank, coordinate_count, label):
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " numeric rows are not UTF-8") from exc
    number_of_rows = 0
    for source_line_number, line in enumerate(decoded.splitlines(), 1):
        parts = _NONSPACE_TOKEN.findall(line)
        if not parts:
            continue
        if len(parts) != coordinate_count + 2:
            raise AnyonWikiNativeClaimIndependentRejected(
                "%s row %d has an unexpected arity" % (
                    label, source_line_number))
        coordinates = parts[:coordinate_count]
        if any(re.fullmatch(r"[0-9]+", value) is None
               for value in coordinates):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " has a noninteger coordinate")
        if any(not 1 <= int(value) <= rank for value in coordinates):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " coordinate exceeds the source rank")
        if any(_DECIMAL_TOKEN.fullmatch(value) is None
               for value in parts[-2:]):
            raise AnyonWikiNativeClaimIndependentRejected(
                label + " has a non-decimal real/imaginary token")
        number_of_rows += 1
    if number_of_rows < 1:
        raise AnyonWikiNativeClaimIndependentRejected(
            label + " numeric payload is empty")
    return {
        "source_row_count": number_of_rows,
        "coordinate_label_count": coordinate_count,
        "numeric_component_count": 2,
        "numeric_components": ["real", "imaginary"],
        "raw_sha256": _sha256(raw),
    }


def _aggregate_projection(
        items_by_path, record, root, semantic, source_bytes, source_cache,
        archive_cache, ring, category):
    rules = semantic["aggregate_archive_categories"]
    archive_item, handle, names = _aggregate_archive(
        items_by_path, record, root, semantic, source_cache, archive_cache)
    archive_path = rules["archive_path"]
    archive_root = rules["archive_root"]
    category_path = "/".join((archive_root, ring, "cat_" + category))
    struct_path = "/".join((archive_root, ring, ring + "_structconst.txt"))
    individual_path = "/".join((
        archive_root, ring, "data_" + category + ".zip"))
    pentsol_path = category_path + "/" + category + "_pentsol.txt"
    pivsol_path = category_path + "/" + category + "_pivsol.txt"
    hexsol_path = category_path + "/" + category + "_hexsol.txt"
    observed_category_members = {
        value for value in names if value.startswith(category_path + "/")}
    mandatory = {pentsol_path, pivsol_path}
    possible = mandatory | {hexsol_path}
    if not mandatory <= observed_category_members or not (
            observed_category_members <= possible):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate category member inventory is not exact")
    r_is_present = hexsol_path in observed_category_members
    struct_raw = _read_archive_member(
        handle, names, struct_path, "aggregate structconst")
    pentsol_raw = _read_archive_member(
        handle, names, pentsol_path, "aggregate pentsol")
    pivsol_raw = _read_archive_member(
        handle, names, pivsol_path, "aggregate pivsol")
    hexsol_raw = (
        _read_archive_member(handle, names, hexsol_path, "aggregate hexsol")
        if r_is_present else None)
    individual_raw = _read_archive_member(
        handle, names, individual_path, "aggregate individual ZIP")
    rank_match = re.fullmatch(r"FR_([0-9]+)_[0-9]+_[0-9]+_[0-9]+", ring)
    if rank_match is None:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate ring ID has no independently readable rank")
    rank = int(rank_match.group(1))
    support_summary = _independent_support_summary(struct_raw, rank)
    f_summary = _independent_numeric_summary(
        pentsol_raw, rank, rules["f_symbol_coordinate_label_count"],
        "aggregate F-symbol")
    pivotal_summary = _independent_numeric_summary(
        pivsol_raw, rank, rules["pivotal_symbol_coordinate_label_count"],
        "aggregate pivotal")
    r_summary = (
        _independent_numeric_summary(
            hexsol_raw, rank, rules["r_symbol_coordinate_label_count"],
            "aggregate R-symbol")
        if hexsol_raw is not None else None)

    wanted_assertions = {
        "archive.category_path": category_path,
        "archive.structconst_member_sha256": _sha256(struct_raw),
        "archive.individual_zip_member_sha256": _sha256(individual_raw),
        "archive.member_sha256:" + posixpath.basename(pentsol_path):
            _sha256(pentsol_raw),
        "archive.member_sha256:" + posixpath.basename(pivsol_path):
            _sha256(pivsol_raw),
    }
    if hexsol_raw is not None:
        wanted_assertions[
            "archive.member_sha256:" + posixpath.basename(hexsol_path)
        ] = _sha256(hexsol_raw)
    actual_assertions = {}
    for row in record["source_identity_assertions"]:
        if row["raw_item_id"] != archive_item["item_id"]:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate assertion is attached to a different source item")
        if row["field"] in actual_assertions:
            raise AnyonWikiNativeClaimIndependentRejected(
                "aggregate assertion field appears twice")
        actual_assertions[row["field"]] = row["value"]
    if actual_assertions != wanted_assertions:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate assertions do not replay from member bytes")
    if record["source_locator"] != archive_path + "!" + category_path:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate source locator does not identify its category path")

    page_path = _SEMANTIC_PATHS["category_list"]
    page_item, _page_bytes = _source_item(
        items_by_path, record, root, page_path, source_cache)
    if set(record["raw_item_ids"]) != {
            archive_item["item_id"], page_item["item_id"]}:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate record contains an unmodeled raw-item attachment")
    listed_locator = "data/NumericCategories/%s/data_%s.zip" % (
        ring, category)
    listed_count = source_bytes["category_list"].count(
        listed_locator.encode("utf-8"))
    if listed_count not in (0, 1):
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate/listed relation cannot be independently classified")
    wanted_diagnostics = [{
        "code": "FINITE_DECIMAL_F_R_PIVOTAL_DATA_NOT_SOURCE_EXACT",
        "raw_item_ids": [archive_item["item_id"]],
    }]
    if hexsol_raw is None:
        wanted_diagnostics.append({
            "code": "SOURCE_HEXAGON_PAYLOAD_ABSENT",
            "raw_item_ids": [archive_item["item_id"]],
        })
    if listed_count == 0:
        wanted_diagnostics.append({
            "code": "AGGREGATE_OCCURRENCE_NOT_IN_INDIVIDUAL_CATEGORY_TABLE",
            "raw_item_ids": sorted([
                archive_item["item_id"], page_item["item_id"]]),
        })
    wanted_diagnostics = sorted(
        wanted_diagnostics,
        key=lambda row: (row["code"], tuple(row["raw_item_ids"])))
    if record["source_diagnostics"] != wanted_diagnostics:
        raise AnyonWikiNativeClaimIndependentRejected(
            "aggregate diagnostics do not match replayed source state")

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
        "individual_zip_raw": individual_raw,
        "archive_raw_item_id": archive_item["item_id"],
    }


def _projection(
        items_by_path, record, root, semantic, source_bytes, source_cache,
        archive_cache):
    record_id = record["record_id"]
    match = _RING_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "based_ring_record":
        return _ring_projection(
            match.group(1), semantic, source_bytes, items_by_path, record,
            root, source_cache)
    match = _LISTED_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        return _category_projection(
            match.group(1), match.group(2), semantic, source_bytes)
    match = _AGGREGATE_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "categorification_record":
        return _aggregate_projection(
            items_by_path, record, root, semantic, source_bytes,
            source_cache, archive_cache, match.group(1), match.group(2))
    match = _MODULAR_RECORD.fullmatch(record_id)
    if match and record["record_kind"] == "modular_data_record":
        return _modular_projection(
            items_by_path, record, root, source_cache, match.group(1),
            int(match.group(2)), int(match.group(3)))
    raise AnyonWikiNativeClaimIndependentRejected(
        "record kind is outside the source-native candidate lane")


def _reference(artifacts, schema, raw, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    if artifacts.get(reference["artifact_id"]) != raw:
        raise AnyonWikiNativeClaimIndependentRejected(
            "expected source-derived artifact is absent")
    return reference


def _raw_field(
        occurrence, bindings, artifacts, *, field_key, item_id, locator, raw,
        media_type="text/plain"):
    reference = _reference(
        artifacts, "anyonwiki-source-raw-field@v1-candidate", raw,
        media_type)
    return NATIVE.build_raw_field(
        occurrence, bindings, field_key, item_id,
        NATIVE.build_field_locator(
            "source-specific-logical-key@v1", locator), reference)


def _payload(artifacts, body):
    raw = CI.canonical_bytes({"schema": ASSERTION_PAYLOAD_SCHEMA, **body})
    return _reference(artifacts, ASSERTION_PAYLOAD_SCHEMA, raw)


def _assertion(
        occurrence, bindings, field, payload, *, key, profile, subject,
        convention, comparison="EXACT_EQUALITY_REQUIRED", ordering=None):
    not_applicable = NATIVE.explicit_profiles("NOT_APPLICABLE")
    coordinate_ordering = (
        not_applicable if ordering is None else
        NATIVE.explicit_profiles("DECLARED", [ordering]))
    return NATIVE.build_assertion_item(
        occurrence, bindings, key,
        [field["source_field_occurrence_key"]], [field["raw_field_id"]],
        assertion_profile=profile, assertion_payload=payload,
        subject_level=subject[0], source_subject_key=subject[1],
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        conventions=NATIVE.explicit_profiles("DECLARED", [convention]),
        units=not_applicable, coordinate_ordering=coordinate_ordering,
        comparison_mode=comparison)


def _blank(occurrence, bindings, key, field_key):
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, key, "SOURCE_FIELD_ABSENT", [field_key], [],
        detail_profile="anyonwiki-blank-table-cell-not-false@v1-candidate")


def _absent_aggregate_r(occurrence, bindings):
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, "aggregate-category:r-symbol",
        "SOURCE_FIELD_ABSENT", ["aggregate-category/r-symbol"], [],
        detail_profile=(
            "anyonwiki-aggregate-optional-r-source-field-absent-"
            "not-false-not-nonexistence@v1-candidate"))


def _expected_ring(
        items_by_path, record, root, semantic, projection, occurrence,
        bindings, artifacts, source_cache):
    page = _SEMANTIC_PATHS["ring_list"]
    item, _raw = _source_item(
        items_by_path, record, root, page, source_cache)
    rules = {
        row["column"]: row
        for row in semantic[
            "ring_categorifiability_status_table"]["columns"]}
    raw_fields = []
    items = []
    tensor_semantic = semantic["based_ring_exact_fusion_tensor"]
    multtab_item, multtab_raw = _source_item(
        items_by_path, record, root, projection["multtab_path"], source_cache)
    if multtab_raw != projection["multtab_raw"]:
        raise AnyonWikiNativeClaimIndependentRejected(
            "multiplication bytes changed within independent replay")
    fusion_field = _raw_field(
        occurrence, bindings, artifacts,
        field_key="based-ring/fusion-tensor",
        item_id=multtab_item["item_id"],
        locator="%s#whole-file" % projection["multtab_path"],
        raw=multtab_raw, media_type="text/csv")
    raw_fields.append(fusion_field)
    fusion_payload = _payload(artifacts, {
        "claim_kind": "exact_integer_fusion_tensor",
        "based_ring_source_key": projection["ring"],
        **projection["fusion_tensor"],
        "source_integer_tokens_exact": True,
        "based_ring_axioms_verified_by_this_source_projection": False,
        "detail_page_scientific_fields_complete": False,
    })
    items.append(_assertion(
        occurrence, bindings, fusion_field, fusion_payload,
        key="based-ring:fusion-tensor",
        profile=tensor_semantic["assertion_profile"],
        subject=(tensor_semantic["subject_level"], record["record_id"]),
        convention=tensor_semantic["coordinate_convention"],
        ordering=tensor_semantic["coordinate_ordering"],
        comparison=tensor_semantic["comparison_mode"]))
    subject = (
        semantic["ring_categorifiability_status_table"]["subject_level"],
        record["record_id"])
    for projected in projection["fields"]:
        column = projected["column"]
        token = projected["token"]
        field_key = "ring-categorifiability-status/%s" % column.lower()
        key = "ring-categorifiability-status:%s" % column.lower()
        if token == "":
            items.append(_blank(occurrence, bindings, key, field_key))
            continue
        field = _raw_field(
            occurrence, bindings, artifacts, field_key=field_key,
            item_id=item["item_id"],
            locator="losmffr/rows/%s/%s" % (
                projection["ring"], column), raw=token.encode("ascii"))
        raw_fields.append(field)
        rule = rules[column]
        if token == "F":
            payload = _payload(artifacts, {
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
                occurrence, bindings, field, payload, key=key,
                profile=rule["f_negative_assertion_profile"],
                subject=subject,
                convention=(
                    "anyonwiki-losmffr-source-boolean-table@v1-candidate")))
            continue
        payload = _payload(artifacts, {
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
            occurrence, bindings, field, payload, key=key,
            profile=rule["t_positive_assertion_profile"], subject=subject,
            convention="anyonwiki-losmffr-existence-table@v1-candidate"))
    return raw_fields, items


def _expected_category(
        items_by_path, record, root, semantic, projection, occurrence,
        bindings, artifacts, source_cache):
    page = _SEMANTIC_PATHS["category_list"]
    source_item, _raw = _source_item(
        items_by_path, record, root, page, source_cache)
    subject = (
        semantic["listed_category_table"]["subject_level"],
        record["record_id"])
    raw_fields = []
    items = []
    field = _raw_field(
        occurrence, bindings, artifacts,
        field_key="listed-category/existence",
        item_id=source_item["item_id"],
        locator="losmffc/rows/%s/%s/data-link" % (
            projection["ring"], projection["category"]),
        raw=projection["data_link"].encode("utf-8"))
    raw_fields.append(field)
    payload = _payload(artifacts, {
        "claim_kind": "listed_fusion_category_occurrence_exists",
        "ring_source_key": projection["ring"],
        "category_source_key": projection["category"],
        "source_boolean": True,
    })
    items.append(_assertion(
        occurrence, bindings, field, payload,
        key="listed-category:existence",
        profile=semantic["listed_category_table"][
            "row_existence_assertion_profile"], subject=subject,
        convention="anyonwiki-losmffc-category-table@v1-candidate"))

    rules = {
        row["property"]: row
        for row in semantic["listed_category_table"]["properties"]}
    for projected in projection["fields"]:
        name = projected["property"]
        field_key = "listed-category/property/%s" % name
        key = "listed-category:property:%s" % name
        if not projected["present"]:
            items.append(_blank(occurrence, bindings, key, field_key))
            continue
        field = _raw_field(
            occurrence, bindings, artifacts, field_key=field_key,
            item_id=source_item["item_id"],
            locator="losmffc/rows/%s/%s/property/%s" % (
                projection["ring"], projection["category"], name),
            raw=projected["raw_cell"].encode("utf-8"))
        raw_fields.append(field)
        payload = _payload(artifacts, {
            "claim_kind": "property_of_listed_fusion_category_occurrence",
            "ring_source_key": projection["ring"],
            "category_source_key": projection["category"],
            "property": name,
            "source_boolean": True,
        })
        items.append(_assertion(
            occurrence, bindings, field, payload, key=key,
            profile=rules[name]["assertion_profile"], subject=subject,
            convention="anyonwiki-losmffc-category-table@v1-candidate"))
    return raw_fields, items


def _expected_aggregate(
        items_by_path, record, root, semantic, projection, occurrence,
        bindings, artifacts, source_cache):
    del items_by_path, root, source_cache
    rules = semantic["aggregate_archive_categories"]
    subject = (rules["subject_level"], record["record_id"])
    item_id = projection["archive_raw_item_id"]
    raw_fields = []
    items = []

    existence = _raw_field(
        occurrence, bindings, artifacts,
        field_key="aggregate-category/existence", item_id=item_id,
        locator=projection["category_path"],
        raw=projection["category_path_raw"])
    raw_fields.append(existence)
    existence_payload = _payload(artifacts, {
        "claim_kind": (
            "aggregate_fusion_category_numeric_solution_source_"
            "occurrence_exists"),
        "ring_source_key": projection["ring"],
        "category_source_key": projection["category"],
        "source_boolean": True,
        "listed_occurrence_inherited": False,
        "category_identity_asserted": False,
        "source_correctness_authority_asserted": False,
    })
    items.append(_assertion(
        occurrence, bindings, existence, existence_payload,
        key="aggregate-category:existence",
        profile=rules["record_existence_assertion_profile"],
        subject=subject,
        convention="anyonwiki-aggregate-category-path@v1-candidate"))

    support = _raw_field(
        occurrence, bindings, artifacts,
        field_key="aggregate-category/fusion-support", item_id=item_id,
        locator=projection["struct_path"], raw=projection["structconst_raw"])
    raw_fields.append(support)
    support_payload = _payload(artifacts, {
        "claim_kind": "aggregate_category_fusion_support_source_tokens",
        "ring_source_key": projection["ring"],
        "category_source_key": projection["category"],
        **projection["support_summary"],
        "multiplicity_free_nonzero_support_values_implicit_one": True,
        "listed_occurrence_inherited": False,
        "category_identity_asserted": False,
        "source_correctness_authority_asserted": False,
    })
    items.append(_assertion(
        occurrence, bindings, support, support_payload,
        key="aggregate-category:fusion-support",
        profile=rules["fusion_support_assertion_profile"], subject=subject,
        convention="anyonwiki-aggregate-structconst-support@v1-candidate",
        comparison=rules["integer_support_comparison_mode"],
        ordering=(
            "anyonwiki-aggregate-fusion-support-row-order@v1-candidate")))

    numeric_rows = (
        (
            "f-symbol", "pentsol_path", "pentsol_raw", "f_summary",
            "f_symbol_assertion_profile",
            "aggregate_category_f_symbol_finite_decimal_source_tokens",
            "anyonwiki-aggregate-f-symbol-row-order@v1-candidate"),
        (
            "pivotal-symbol", "pivsol_path", "pivsol_raw",
            "pivotal_summary", "pivotal_symbol_assertion_profile",
            "aggregate_category_pivotal_finite_decimal_source_tokens",
            "anyonwiki-aggregate-pivotal-row-order@v1-candidate"),
    )
    for kind, path_key, raw_key, summary_key, profile_key, claim, ordering in (
            numeric_rows):
        field = _raw_field(
            occurrence, bindings, artifacts,
            field_key="aggregate-category/" + kind, item_id=item_id,
            locator=projection[path_key], raw=projection[raw_key])
        raw_fields.append(field)
        payload = _payload(artifacts, {
            "claim_kind": claim,
            "ring_source_key": projection["ring"],
            "category_source_key": projection["category"],
            **projection[summary_key],
            "finite_decimal_lexemes_preserved_exactly": True,
            "source_exact_algebraic_values_asserted": False,
            "source_correctness_authority_asserted": False,
            "listed_occurrence_inherited": False,
            "category_identity_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, field, payload,
            key="aggregate-category:" + kind,
            profile=rules[profile_key], subject=subject,
            convention=(
                "anyonwiki-aggregate-finite-decimal-solution-rows@v1-"
                "candidate"),
            comparison=rules["numeric_solution_comparison_mode"],
            ordering=ordering))

    if projection["hexsol_raw"] is None:
        items.append(_absent_aggregate_r(occurrence, bindings))
    else:
        r_field = _raw_field(
            occurrence, bindings, artifacts,
            field_key="aggregate-category/r-symbol", item_id=item_id,
            locator=projection["hexsol_path"], raw=projection["hexsol_raw"])
        raw_fields.append(r_field)
        r_payload = _payload(artifacts, {
            "claim_kind": (
                "aggregate_category_r_symbol_finite_decimal_source_tokens"),
            "ring_source_key": projection["ring"],
            "category_source_key": projection["category"],
            **projection["r_summary"],
            "finite_decimal_lexemes_preserved_exactly": True,
            "source_exact_algebraic_values_asserted": False,
            "source_correctness_authority_asserted": False,
            "listed_occurrence_inherited": False,
            "category_identity_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, r_field, r_payload,
            key="aggregate-category:r-symbol",
            profile=rules["r_symbol_assertion_profile"], subject=subject,
            convention=(
                "anyonwiki-aggregate-finite-decimal-solution-rows@v1-"
                "candidate"),
            comparison=rules["numeric_solution_comparison_mode"],
            ordering="anyonwiki-aggregate-r-symbol-row-order@v1-candidate"))

    packaged = _raw_field(
        occurrence, bindings, artifacts,
        field_key="aggregate-category/individual-zip", item_id=item_id,
        locator=projection["individual_zip_path"],
        raw=projection["individual_zip_raw"], media_type="application/zip")
    raw_fields.append(packaged)
    items.append(NATIVE.build_non_assertion_item(
        occurrence, bindings, "aggregate-category:individual-zip",
        "SOURCE_METADATA_NONASSERTION",
        [packaged["source_field_occurrence_key"]],
        [packaged["raw_field_id"]],
        detail_profile=(
            "anyonwiki-aggregate-individual-zip-packaged-copy-metadata-"
            "not-scientific-assertion@v1-candidate")))
    return raw_fields, items


def _expected_modular(
        items_by_path, record, root, semantic, projection, occurrence,
        bindings, artifacts, source_cache):
    rules = semantic["fusion_ring_s_t_rows"]
    raw_fields = []
    items = []
    subject = (rules["subject_level"], record["record_id"])
    specifications = (
        (
            "s-matrix", projection["s_path"], projection["s_raw"],
            projection["s_tokens"], rules["s_matrix_assertion_profile"],
            "fusion_ring_associated_s_matrix_tokens"),
        (
            "twist-row", projection["twist_path"],
            projection["twist_row_raw"], projection["twist_tokens"],
            rules["twist_row_assertion_profile"],
            "fusion_ring_associated_twist_row_tokens"),
    )
    for kind, path, raw, tokens, profile, claim_kind in specifications:
        source_item, source_raw = _source_item(
            items_by_path, record, root, path, source_cache)
        if kind == "s-matrix" and source_raw != raw:
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent S-matrix read changed")
        field = _raw_field(
            occurrence, bindings, artifacts,
            field_key="fusion-ring-s-t/%s" % kind,
            item_id=source_item["item_id"],
            locator="fusion-ring-data/%s/block-%d/row-%d/%s" % (
                projection["ring"], projection["block"],
                projection["row"], kind), raw=raw)
        raw_fields.append(field)
        payload = _payload(artifacts, {
            "claim_kind": claim_kind,
            "ring_source_key": projection["ring"],
            "block": projection["block"],
            "row": projection["row"],
            "source_tokens": tokens,
            "category_existence_asserted": False,
            "category_identity_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, field, payload,
            key="fusion-ring-s-t:%s" % kind, profile=profile,
            subject=subject,
            convention="anyonwiki-fusion-ring-s-t-data@v1-candidate",
            comparison=rules["comparison_mode"],
            ordering="anyonwiki-fusion-ring-label-order@v1-candidate"))
    return raw_fields, items


def _replay_validated(
        profile_or_raw, artifacts, *, universe, records_by_id, items_by_path,
        root, semantic, semantic_raw, schema_raw, source_bytes, source_cache,
        archive_cache, snapshot_raw, primary_adapter_raw):
    """Replay after exact process-local source/session validation."""
    profile = _profile(profile_or_raw)
    NATIVE.validate_artifact_closure(profile, artifacts)
    body = profile["body"]
    if any(body["claim_boundaries"].values()):
        raise AnyonWikiNativeClaimIndependentRejected(
            "generic profile escaped its no-authority boundary")
    occurrence = body["source_occurrence"]
    if occurrence["source_id"] != "anyonwiki":
        raise AnyonWikiNativeClaimIndependentRejected(
            "native profile names another source")
    record = _one_record(
        records_by_id, occurrence["source_local_occurrence_id"])
    if _artifact_bytes(
            artifacts, occurrence["source_snapshot"], "source snapshot") != (
                snapshot_raw):
        raise AnyonWikiNativeClaimIndependentRejected(
            "source occurrence snapshot differs from the source universe")
    if _artifact_bytes(
            artifacts, occurrence["source_record"], "source record") != (
                CI.canonical_bytes(record)):
        raise AnyonWikiNativeClaimIndependentRejected(
            "source occurrence record differs from the source universe")

    bindings = body["bindings"]
    if (
            bindings["parse_envelope"]["artifact_schema"] !=
                PARSE_ENVELOPE_SCHEMA or
            bindings["source_schema"]["artifact_schema"] !=
                SEMANTIC_SCHEMA or
            bindings["semantic_profile"]["artifact_schema"] !=
                SEMANTIC_SCHEMA or
            bindings["source_adapter"]["artifact_schema"] !=
                "anyonwiki-native-claim-adapter-source@v1-candidate" or
            bindings["source_adapter"]["media_type"] != "text/plain"):
        raise AnyonWikiNativeClaimIndependentRejected(
            "AnyonWiki interpretation binding roles changed")
    if _artifact_bytes(
            artifacts, bindings["source_schema"], "source schema") != schema_raw:
        raise AnyonWikiNativeClaimIndependentRejected(
            "bound AnyonWiki semantic schema bytes changed")
    if _artifact_bytes(
            artifacts, bindings["semantic_profile"],
            "semantic profile") != semantic_raw:
        raise AnyonWikiNativeClaimIndependentRejected(
            "bound AnyonWiki semantic-profile bytes changed")
    if _artifact_bytes(
            artifacts, bindings["source_adapter"],
            "source adapter") != primary_adapter_raw:
        raise AnyonWikiNativeClaimIndependentRejected(
            "bound AnyonWiki adapter bytes differ from the replayed component")

    projection = _projection(
        items_by_path, record, root, semantic, source_bytes, source_cache,
        archive_cache)
    expected_parse = CI.canonical_bytes({
        "schema": PARSE_ENVELOPE_SCHEMA,
        "record_id": record["record_id"],
        "record_kind": record["record_kind"],
        "semantic_profile_schema": semantic["schema"],
        "semantic_scope": projection["semantic_scope"],
        "projection": {
            key: value for key, value in projection.items()
            if key not in _PROJECTION_RAW_KEYS},
    })
    if _artifact_bytes(
            artifacts, bindings["parse_envelope"],
            "parse envelope") != expected_parse:
        raise AnyonWikiNativeClaimIndependentRejected(
            "parse envelope differs from independent source projection")

    if projection["semantic_scope"] == (
            "ring_status_and_exact_fusion_tensor_detail_science_pending"):
        raw_fields, items = _expected_ring(
            items_by_path, record, root, semantic, projection, occurrence,
            bindings, artifacts, source_cache)
    elif projection["semantic_scope"] == (
            "listed_category_existence_and_positive_properties_only"):
        raw_fields, items = _expected_category(
            items_by_path, record, root, semantic, projection, occurrence,
            bindings, artifacts, source_cache)
    elif projection["semantic_scope"] == (
            "aggregate_category_numeric_solution_occurrence"):
        raw_fields, items = _expected_aggregate(
            items_by_path, record, root, semantic, projection, occurrence,
            bindings, artifacts, source_cache)
    elif projection["semantic_scope"] == (
            "fusion_ring_associated_s_t_row_only"):
        raw_fields, items = _expected_modular(
            items_by_path, record, root, semantic, projection, occurrence,
            bindings, artifacts, source_cache)
    else:
        raise AnyonWikiNativeClaimIndependentRejected(
            "independent projection escaped its finite semantic scope")

    if body["raw_fields"] != sorted(
            raw_fields, key=lambda value:
            value["source_field_occurrence_key"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "raw-field inventory differs from independent source replay")
    if body["items"] != sorted(
            items, key=lambda value: value["native_item_key"]):
        raise AnyonWikiNativeClaimIndependentRejected(
            "claim inventory differs from independent source replay")
    return {
        "source_id": "anyonwiki",
        "source_local_occurrence_id": record["record_id"],
        "semantic_scope": projection["semantic_scope"],
        "assertion_item_count": sum(
            item["item_kind"] == "SCIENTIFIC_ASSERTION" for item in items),
        "non_assertion_item_count": sum(
            item["item_kind"] != "SCIENTIFIC_ASSERTION" for item in items),
        "raw_field_count": len(raw_fields),
        "category_reference_role_granted": False,
        "novelty_role_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }


class AnyonWikiNativeClaimReplaySession:
    """Validate exact source context once, then replay explicit profiles.

    The cache is process-local and non-authoritative.  Each profile retains
    generic structural/artifact validation and an independent exact source
    projection; only repeated whole-universe validation and byte hashing are
    shared.  It grants no scientific authority beyond exact source-local
    reconstruction for the adapter's four channels.
    """

    __slots__ = (
        "_universe", "_records_by_id", "_items_by_path", "_root",
        "_semantic", "_semantic_raw", "_schema_raw", "_source_bytes",
        "_source_cache", "_archive_cache", "_snapshot_raw",
        "_primary_adapter_raw")

    def __init__(
            self, universe, *, root, artifact_root, source_registry,
            semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
        root = _resolve_root(root)
        exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact_universe, artifact_root=artifact_root,
            source_registry=source_registry)
        if exact_universe["body"]["source_id"] != "anyonwiki":
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent replay received another source universe")
        semantic, semantic_raw, schema_raw, source_bytes = _semantic_profile(
            root, semantic_profile_path)
        records_by_id = {
            row["record_id"]: row
            for row in exact_universe["body"]["records"]}
        items_by_path = {
            row["relative_path"]: row
            for row in exact_universe["body"]["source_items"]}
        if (
                len(records_by_id) !=
                len(exact_universe["body"]["records"]) or
                len(items_by_path) !=
                len(exact_universe["body"]["source_items"])):
            raise AnyonWikiNativeClaimIndependentRejected(
                "independent exact source indices contain aliases")
        self._universe = exact_universe
        self._records_by_id = records_by_id
        self._items_by_path = items_by_path
        self._root = root
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._schema_raw = schema_raw
        self._source_bytes = dict(source_bytes)
        self._source_cache = {
            semantic["source_documents"][role]["path"]: raw
            for role, raw in source_bytes.items()
        }
        self._archive_cache = {}
        self._snapshot_raw = CI.canonical_bytes(
            exact_universe["body"]["snapshot"])
        self._primary_adapter_raw = _read(PRIMARY_ADAPTER_PATH)

    def replay(self, profile_or_raw, artifacts):
        """Replay one profile without repeating session-wide validation."""
        return _replay_validated(
            profile_or_raw, artifacts, universe=self._universe,
            records_by_id=self._records_by_id,
            items_by_path=self._items_by_path, root=self._root,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            schema_raw=self._schema_raw, source_bytes=self._source_bytes,
            source_cache=self._source_cache,
            archive_cache=self._archive_cache,
            snapshot_raw=self._snapshot_raw,
            primary_adapter_raw=self._primary_adapter_raw)


def replay(
        profile_or_raw, artifacts, *, universe, root, artifact_root,
        source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    """Standalone one-profile oracle; validates the whole input every call."""
    session = AnyonWikiNativeClaimReplaySession(
        universe, root=root, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.replay(profile_or_raw, artifacts)
