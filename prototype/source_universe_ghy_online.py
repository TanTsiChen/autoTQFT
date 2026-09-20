"""Lossless source-universe replay for a pinned GHY online capture.

Membership comes only from the official listing pages retained by
``ghy_online_capture@v1``.  A URL listed on several pages is one source-local
record with every listing assertion preserved; records are never deduplicated
against another database or by modular fingerprints.  Every captured 200 or
404 response is retained as a raw item.

Exact rank, conformal-weight/twist, and central-charge invariants are derived
only when all present machine representations parse and agree and their source
IDs agree with a present HTML object page.  Missing fields and parse conflicts
remain explicit source states.  This adapter never repairs an external record,
proves equivalence, asserts an external error, or writes the product database.
"""

import argparse
from fractions import Fraction
import hashlib
import json
import os
import re
import tempfile

import ghy_online_capture as CAPTURE
from autotqft.evidence import files as FILES
import source_universe as SOURCE


UNIVERSE_DEFINITION_ID = "gannon-hoehn-online-listing-universe-v1"


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _item_id(relative_path):
    return "gannon_hoehn:item-sha256:" + hashlib.sha256(
        b"autoTQFT\0ghy-source-item@v1\0" +
        relative_path.encode("utf-8")).hexdigest()


def _record_id(locator):
    return "gannon_hoehn:listed-record:%s" % locator


def _bracket_content(text, name, *, start=0):
    match = re.search(r'"%s"\s*\[' % re.escape(name), text[start:])
    if not match:
        raise ValueError("missing machine field")
    opening = start + match.end() - 1
    depth = 0
    quoted = False
    escaped = False
    for index in range(opening, len(text)):
        char = text[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return text[opening + 1:index], index + 1
    raise ValueError("unterminated machine field")


def _quoted_strings(text):
    return [
        match.group(1).replace('\\"', '"').replace("\\\\", "\\")
        for match in re.finditer(r'"((?:[^"\\]|\\.)*)"', text,
                                 flags=re.DOTALL)
    ]


def _single_string_field(text, name, *, required=True):
    try:
        content, _end = _bracket_content(text, name)
    except ValueError:
        if required:
            raise
        return None
    values = _quoted_strings(content)
    if not values:
        raise ValueError("machine field contains no string value")
    return values[0]


def _parse_weight_tokens(value):
    return [
        Fraction(token.strip())
        for token in value.split(",") if token.strip()
    ]


def _parse_m_bytes(raw):
    text = raw.decode("utf-8", errors="strict").replace("\\\n", "")
    id_content, _end = _bracket_content(text, "id")
    declared_ids = _quoted_strings(id_content)
    if not declared_ids:
        raise ValueError("machine ID field is empty")
    central = _single_string_field(
        text, "central_charge", required=False)

    try:
        simple, _end = _bracket_content(text, "simple")
    except ValueError:
        simple = None
    if simple is not None:
        rank = int(_single_string_field(simple, "number"))
        weights = _parse_weight_tokens(
            _single_string_field(simple, "weights"))
    else:
        orbits, _end = _bracket_content(text, "simpleorbits")
        weights = []
        cursor = 0
        orbit_count = 0
        while True:
            match = re.search(r'"orbit"\s*\[', orbits[cursor:])
            if not match:
                break
            orbit_start = cursor + match.start()
            orbit, orbit_end = _bracket_content(
                orbits, "orbit", start=orbit_start)
            multiplicity = int(_single_string_field(orbit, "number"))
            orbit_weights = _parse_weight_tokens(
                _single_string_field(orbit, "weights"))
            if len(orbit_weights) != 1:
                raise ValueError(
                    "simple-orbit record has a nonconstant weight")
            weights.extend(orbit_weights * multiplicity)
            orbit_count += 1
            cursor = orbit_end
        if not orbit_count:
            raise ValueError("simple-orbit record contains no orbit")
        rank = len(weights)
    if rank != len(weights):
        raise ValueError("machine rank differs from weight count")
    result = {
        "id": declared_ids[0],
        "ids": declared_ids,
        "rank": rank,
        "weights": weights,
    }
    if central is not None:
        result["c"] = Fraction(central)
    return result


def _std_top_value(lines, tag, *, required=True):
    marker = "%" + tag
    try:
        start = lines.index(marker) + 1
    except ValueError:
        if required:
            raise ValueError("missing structured source field")
        return None
    values = []
    for line in lines[start:]:
        if line.startswith("%"):
            break
        if line:
            values.append(line)
    if not values:
        if required:
            raise ValueError("empty structured source field")
        return None
    return " ".join(values)


def _std_child_value(block, marker):
    try:
        start = block.index(marker) + 1
    except ValueError as exc:
        raise ValueError("missing structured child field") from exc
    values = []
    for line in block[start:]:
        if line.startswith("%%"):
            break
        if line:
            values.append(line)
    if not values:
        raise ValueError("empty structured child field")
    return " ".join(values)


def _std_block(lines, tag):
    marker = "%" + tag
    try:
        start = lines.index(marker) + 1
    except ValueError as exc:
        raise ValueError("missing structured source block") from exc
    block = []
    for line in lines[start:]:
        if line.startswith("%") and not line.startswith("%%"):
            break
        block.append(line)
    return block


def _parse_std_bytes(raw):
    text = raw.decode("utf-8", errors="strict")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    record_id = _std_top_value(lines, "id")
    central = _std_top_value(lines, "central_charge", required=False)
    try:
        simple = _std_block(lines, "simple")
    except ValueError:
        simple = None
    if simple is not None:
        rank = int(_std_child_value(simple, "%%number"))
        weights = _parse_weight_tokens(
            _std_child_value(simple, "%%weights"))
    else:
        orbit_block = _std_block(lines, "simpleorbits")
        orbit_starts = [
            index for index, line in enumerate(orbit_block)
            if line == "%%orbit"
        ]
        if not orbit_starts:
            raise ValueError("structured source contains no simple orbit")
        weights = []
        for position, start in enumerate(orbit_starts):
            end = (
                orbit_starts[position + 1]
                if position + 1 < len(orbit_starts) else len(orbit_block))
            orbit = orbit_block[start + 1:end]
            multiplicity = int(_std_child_value(orbit, "%%%number"))
            orbit_weights = _parse_weight_tokens(
                _std_child_value(orbit, "%%%weights"))
            if len(orbit_weights) != 1:
                raise ValueError(
                    "structured simple orbit has a nonconstant weight")
            weights.extend(orbit_weights * multiplicity)
        rank = len(weights)
    if rank != len(weights):
        raise ValueError("machine rank differs from weight count")
    result = {
        "id": record_id,
        "ids": [record_id],
        "rank": rank,
        "weights": weights,
    }
    if central is not None:
        result["c"] = Fraction(central)
    return result


def _parse_html_id_bytes(raw):
    text = raw.decode("utf-8", errors="replace")
    if not re.search(r"<LI><B>\s*mtc\s*</B>", text, flags=re.IGNORECASE):
        raise ValueError("HTML endpoint is not an object page")
    match = re.search(
        r"<LI><B>\s*id\s*</B>\s*<UL><LI><A[^>]*>([^<]+)</A>",
        text, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        raise ValueError("HTML object ID is not parseable")
    return match.group(1).strip()


def _fraction_mod(value, modulus):
    reduced = value % modulus
    return "%d/%d" % (reduced.numerator, reduced.denominator)


def _mapping_filename(record_id):
    digest = hashlib.sha256(record_id.encode("utf-8")).hexdigest()
    return "mappings/gannon_hoehn/%s.invariants.json" % digest


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _artifact_binding(artifact_root, relative):
    raw = open(os.path.join(artifact_root, relative), "rb").read()
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": SOURCE.INVARIANT_SCHEMA,
        "artifact_layer": "validation_derived",
        "source_assertion": False,
    }


def _response_bytes(capture_root, response):
    path = os.path.join(capture_root, response["body"]["file"])
    return open(path, "rb").read()


def _record_projection(capture_root, capture_record, response_by_id):
    locator = capture_record["source_locator"]
    raw_item_ids = []
    assertions = []
    diagnostics = []
    machine = []
    present_parse_failure = False
    html_id = None

    for request_id in capture_record["endpoint_request_ids"].values():
        response = response_by_id[request_id]
        item_id = _item_id(response["body"]["file"])
        raw_item_ids.append(item_id)
        suffix = response["endpoint_suffix"]
        if response["http_status"] == 404:
            diagnostics.append({
                "code": "ENDPOINT_HTTP_404%s" % suffix.upper(),
                "raw_item_ids": [item_id],
            })
            continue
        raw = _response_bytes(capture_root, response)
        try:
            if suffix == ".html":
                html_id = _parse_html_id_bytes(raw)
                declared = [("html.id", html_id)]
            elif suffix == ".m":
                parsed = _parse_m_bytes(raw)
                machine.append((suffix, item_id, parsed))
                declared = [
                    ("m.id[%04d]" % index, value)
                    for index, value in enumerate(parsed["ids"])
                ]
            elif suffix == ".std":
                parsed = _parse_std_bytes(raw)
                machine.append((suffix, item_id, parsed))
                declared = [("std.id", parsed["id"])]
            else:  # Query validation makes this unreachable.
                raise ValueError("unsupported endpoint suffix")
            assertions.extend({
                "raw_item_id": item_id,
                "field": field,
                "value": value,
            } for field, value in declared)
        except (UnicodeError, ValueError):
            present_parse_failure = True
            diagnostics.append({
                "code": "%s_PARSE_UNRESOLVED" % suffix[1:].upper(),
                "raw_item_ids": [item_id],
            })

    for listing_path in capture_record["listing_relative_paths"]:
        request_id = next(
            response["request_id"] for response in response_by_id.values()
            if response["listing_relative_path"] == listing_path)
        raw_item_ids.append(_item_id(response_by_id[request_id]["body"]["file"]))

    exact = None
    if machine:
        exact = {
            field: machine[0][2][field]
            for field in ("id", "rank", "weights", "c")
            if field in machine[0][2]
        }
        machine_disagreement = False
        for _suffix, _item, parsed in machine[1:]:
            for field in ("id", "rank", "weights", "c"):
                if field in exact and field in parsed:
                    machine_disagreement = (
                        machine_disagreement or exact[field] != parsed[field])
                elif field in parsed:
                    exact[field] = parsed[field]
        if machine_disagreement:
            present_parse_failure = True
            diagnostics.append({
                "code": "MACHINE_EXACT_FIELDS_DISAGREE",
                "raw_item_ids": sorted(item for _suffix, item, _parsed in machine),
            })
        if html_id is not None and html_id != exact["id"]:
            present_parse_failure = True
            diagnostics.append({
                "code": "HTML_MACHINE_SOURCE_ID_DISAGREEMENT",
                "raw_item_ids": sorted(
                    [item for suffix, item, _parsed in machine] + [
                        next(
                            _item_id(response["body"]["file"])
                            for response in response_by_id.values()
                            if response["source_locator"] == locator and
                            response["endpoint_suffix"] == ".html")]),
            })

    raw_item_ids = sorted(set(raw_item_ids))
    assertions = sorted(
        assertions,
        key=lambda value: (
            value["raw_item_id"], value["field"], value["value"]))
    diagnostics = sorted(
        diagnostics,
        key=lambda value: (value["code"], tuple(value["raw_item_ids"])))
    if present_parse_failure:
        return (
            "SOURCE_PARSE_UNRESOLVED", None,
            "SOURCE_PARSE_UNRESOLVED", raw_item_ids, assertions, diagnostics)
    if exact is None:
        if not diagnostics:
            diagnostics = [{
                "code": "NO_MACHINE_EXACT_RECORD",
                "raw_item_ids": raw_item_ids,
            }]
        all_endpoint_404 = all(
            response_by_id[request_id]["http_status"] == 404
            for request_id in capture_record["endpoint_request_ids"].values())
        reason = (
            "SOURCE_RECORD_UNAVAILABLE" if all_endpoint_404 else
            "SOURCE_FIELD_ABSENT")
        return (
            "SOURCE_FIELD_ABSENT", None, reason, raw_item_ids, assertions,
            diagnostics)
    return (
        "SOURCE_PRESENT_PARSED", exact, "SOURCE_FIELD_ABSENT", raw_item_ids,
        assertions, diagnostics)


def check_snapshot(capture_root, source_registry):
    """Authenticate retained capture bytes without generating comparison data."""
    capture_root = os.path.realpath(capture_root)
    capture = CAPTURE.validate_capture(capture_root)
    expected_snapshot = SOURCE.source_snapshot_from_registry(
        "gannon_hoehn", source_registry)
    tree_sha, file_count, _suffixes = FILES.portable_tree_identity(
        capture_root)
    if tree_sha != expected_snapshot["sha256"]:
        raise ValueError("GHY online capture differs from the pinned source tree")
    return capture_root, capture, expected_snapshot, file_count


def generate(capture_root, artifact_root, source_registry):
    """Generate the complete source universe from one pinned online capture."""
    capture_root, capture, expected_snapshot, file_count = check_snapshot(
        capture_root, source_registry)
    artifact_root = os.path.realpath(artifact_root)

    responses = capture["body"]["responses"]
    response_by_id = {
        response["request_id"]: response for response in responses
    }
    record_ids = {
        record["source_locator"]: _record_id(record["source_locator"])
        for record in capture["body"]["records"]
    }
    listing_records = {
        listing["relative_path"]: sorted(
            record_ids[locator]
            for locator in listing["listed_record_locators"])
        for listing in capture["body"]["listings"]
    }

    response_by_file = {
        response["body"]["file"]: response for response in responses
    }
    source_items = []
    for directory, dirnames, filenames in os.walk(
            capture_root, topdown=True, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            path = os.path.join(directory, name)
            relative = os.path.relpath(path, capture_root).replace(os.sep, "/")
            if relative == CAPTURE.CAPTURE_FILENAME:
                classification = "source_auxiliary"
                attached = []
            else:
                response = response_by_file[relative]
                if response["request_role"] == "listing":
                    classification = "shared_record_support"
                    attached = listing_records[response["listing_relative_path"]]
                elif response["request_role"] == "source_auxiliary":
                    classification = "source_auxiliary"
                    attached = []
                else:
                    classification = (
                        "record_payload" if response["http_status"] == 200 else
                        "record_availability_evidence")
                    attached = [record_ids[response["source_locator"]]]
            source_items.append({
                "item_id": _item_id(relative),
                "relative_path": relative,
                "byte_length": os.path.getsize(path),
                "sha256": _sha256_file(path),
                "classification": classification,
                "record_ids": attached,
            })
    source_items.sort(key=lambda value: value["relative_path"])
    if len(source_items) != file_count:
        raise ValueError("GHY capture file accounting differs from tree accounting")

    records = []
    for capture_record in capture["body"]["records"]:
        locator = capture_record["source_locator"]
        record_id = record_ids[locator]
        (
            parse_state, exact, unavailable_reason, raw_item_ids,
            assertions, diagnostics,
        ) = _record_projection(
            capture_root, capture_record, response_by_id)
        mapping_id = "gannon_hoehn:%s:exact-invariants@v1" % locator
        if exact is None:
            invariant_mapping = {
                "mapping_id": mapping_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "UNAVAILABLE",
                "reason": unavailable_reason,
            }
        else:
            invariants = {
                "rank": exact["rank"],
                "twist_exponents_mod_1_multiset": [
                    _fraction_mod(value, 1)
                    for value in sorted(
                        value % 1 for value in exact["weights"])
                ],
            }
            if "c" in exact:
                invariants["central_charge_mod_8"] = _fraction_mod(
                    exact["c"], 8)
            invariants["exact_comparison_fields"] = [
                field for field in (
                    "rank", "twist_exponents_mod_1_multiset",
                    "central_charge_mod_8")
                if field in invariants
            ]
            invariants["field_provenance"] = [
                {
                    "field": field,
                    "basis": (
                        "SOURCE_EXACT_FIELD" if field == "rank" else
                        "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD"),
                }
                for field in invariants["exact_comparison_fields"]
            ]
            profile_body = {
                "authority": SOURCE.INVARIANT_AUTHORITY,
                "source_id": "gannon_hoehn",
                "source_record_id": record_id,
                "mapping_id": mapping_id,
                "invariants": invariants,
                "comparison_authority": (
                    "necessary_invariants_may_prove_distinctness_but_never_"
                    "equivalence"),
            }
            profile = SOURCE.seal_exact_reference_invariants(profile_body)
            relative = _mapping_filename(record_id)
            _write_json(os.path.join(artifact_root, relative), profile)
            invariant_mapping = {
                "mapping_id": mapping_id,
                "mapping_kind": "exact_necessary_invariants",
                "state": "AVAILABLE",
                "artifact": _artifact_binding(artifact_root, relative),
            }
        records.append({
            "record_id": record_id,
            "record_kind": "modular_data_record",
            "source_locator": locator,
            "raw_item_ids": raw_item_ids,
            "source_identity_assertions": assertions,
            "source_diagnostics": diagnostics,
            "parent_record_ids": [],
            "parse_state": parse_state,
            "comparison_mappings": sorted([
                invariant_mapping,
                {
                    "mapping_id": (
                        "gannon_hoehn:%s:exact-presentation@v1" % locator),
                    "mapping_kind": "exact_presentation",
                    "state": "UNAVAILABLE",
                    "reason": unavailable_reason,
                },
            ], key=lambda value: value["mapping_id"]),
        })
    records.sort(key=lambda value: value["record_id"])

    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "gannon_hoehn",
        "universe_role": "external_source",
        "snapshot": expected_snapshot,
        "universe_definition_id": UNIVERSE_DEFINITION_ID,
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(source_items),
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": sum(
                record["parse_state"] in {
                    "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"}
                for record in records),
        },
        "source_items": source_items,
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=source_registry)


def replay(document, *, capture_root, artifact_root, source_registry):
    SOURCE.validate_source_universe(
        document, artifact_root=artifact_root,
        source_registry=source_registry)
    with tempfile.TemporaryDirectory() as fresh_root:
        reconstructed = generate(
            capture_root, fresh_root, source_registry)
    return reconstructed == document


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture-root", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    source_registry = json.load(open(
        args.source_registry, encoding="utf-8"))
    if args.replay:
        document, _comparisons = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root,
            source_registry=source_registry)
        if not replay(
                document, capture_root=args.capture_root,
                artifact_root=args.artifact_root,
                source_registry=source_registry):
            raise SystemExit("source_universe_ghy_online=FAIL replay mismatch")
    else:
        document = generate(
            args.capture_root, args.artifact_root, source_registry)
        _write_json(args.output, document)
    print("source_universe_ghy_online=PASS records=%d items=%d unresolved=%d" % (
        len(document["body"]["records"]),
        len(document["body"]["source_items"]),
        document["body"]["enumeration"]["unresolved_source_record_count"]))


if __name__ == "__main__":
    _main()
