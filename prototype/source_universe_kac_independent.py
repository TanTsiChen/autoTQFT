"""Independent replay of a typed Kac source-local universe.

This checker does not import the Kac backend, the capture/derivation writer, or
the primary Kac universe adapter.  It re-parses the normalized program
transcripts with separate regular expressions, reconstructs the versioned
query projection, independently evaluates the affine central-charge formula,
and compares every released exact-invariant artifact.  The shared generic
envelope validator is used only for format, hash binding, and authority
separation.

Agreement proves implementation and mapping replay, not external-source
correctness, category equivalence, or product authority.
"""

from fractions import Fraction
import argparse
import hashlib
import json
import os
import re

import source_universe as SOURCE
from autotqft.evidence import exact_json as CI


LOGICAL_CAPTURE_PATH = "kac_source_capture.json"
_DISPLAY = re.compile(
    r"^\s*(\d+)\s+(\([^)]*\))\s+"
    r"([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?)\s+"
    r"(-?\d+(?:/\d+)?)\s*$")
_FUSION_ROW = re.compile(
    r"^\s*\((\d+)\)\s+x\s+\((\d+)\)\s*=\s*(.*?)\s*$")
_FUSION_TERM = re.compile(r"(?:(\d+)\s+x\s+)?\((\d+)\)")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CI.loads_source_json(
        raw, label, allow_float=False), raw


def _item_id():
    return "kac:item-sha256:" + _sha256(
        b"autoTQFT\0kac-source-item@v1\0" +
        LOGICAL_CAPTURE_PATH.encode("ascii"))


def _source_id(manifest_id, kind, rank, level):
    return "KAC:%s:%s:%d:%d" % (manifest_id, kind, rank, level)


def _section(lines, command):
    marker = "> " + command
    try:
        start = lines.index(marker) + 1
    except ValueError:
        return None
    end = next(
        (index for index in range(start, len(lines))
         if lines[index].startswith("> ")),
        len(lines))
    return lines[start:end]


def _fusion_terms(text):
    terms = []
    for part in re.split(r"\s+\+\s+", text.strip()):
        match = _FUSION_TERM.fullmatch(part.strip())
        if match is None:
            raise ValueError("independent Kac fusion term is unparseable")
        terms.append({
            "multiplicity": int(match.group(1) or "1"),
            "label": int(match.group(2)),
        })
    return terms


def _parse_transcript(transcript, query, full_data):
    if not isinstance(transcript, str) or not transcript.endswith("\n"):
        raise ValueError("Kac normalized transcript framing is invalid")
    lines = transcript.splitlines()
    command = "Algebra %s %d %d" % (
        query["algebra_type"], query["lie_rank"], query["level"])
    if not lines or lines[0] != command:
        raise ValueError("Kac transcript addresses another query")
    header = next((
        match for line in lines
        if (match := re.fullmatch(
            r"CFT\s+(.+?);\s+(\d+)\s+primar(?:y|ies)"
            r"(?:\s+\((\d+)\s+simple currents?\))?", line))
    ), None)
    if header is None:
        raise ValueError("Kac transcript has no exact primary count")
    rank = int(header.group(2))

    display = _section(lines, "Display")
    if display is None:
        raise ValueError("Kac transcript has no Display section")
    display_rows = []
    for line in display:
        if re.match(r"^\s*(?:L\.|Lbl\.)\s+.*\bWts\.\s*$", line):
            continue
        match = _DISPLAY.fullmatch(line)
        if match is None:
            raise ValueError("independent Kac Display parser left a line")
        display_rows.append({
            "label": int(match.group(1)),
            "dynkin_label_token": match.group(2),
            "weight_decimal_token": match.group(3),
            "conformal_weight_token": match.group(4),
            "raw_line": line,
        })
    if [row["label"] for row in display_rows] != list(range(rank)):
        raise ValueError("Kac Display labels do not exhaust the source rank")

    central_matches = [
        re.fullmatch(
            r"Central charge\s+"
            r"([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?)",
            line)
        for line in lines
    ]
    central_matches = [match for match in central_matches if match]
    if len(central_matches) != 1:
        raise ValueError("Kac transcript central-charge token is ambiguous")

    fusion_rows = None
    fusion = _section(lines, "Fusion")
    if full_data:
        if fusion is None:
            raise ValueError("full Kac transcript lacks the Fusion section")
        logical = []
        for line in fusion:
            if re.match(r"^\s*\(\d+\)\s+x\s+\(\d+\)\s*=", line):
                logical.append({"text": line, "raw_lines": [line]})
            elif line.lstrip().startswith("+") and logical:
                logical[-1]["text"] += " " + line.strip()
                logical[-1]["raw_lines"].append(line)
            else:
                raise ValueError("independent Kac Fusion parser left a line")
        fusion_rows = []
        for row in logical:
            match = _FUSION_ROW.fullmatch(row["text"])
            if match is None:
                raise ValueError("independent Kac fusion row is unparseable")
            fusion_rows.append({
                "left": int(match.group(1)),
                "right": int(match.group(2)),
                "terms": _fusion_terms(match.group(3)),
                "raw_lines": row["raw_lines"],
            })
        if len(fusion_rows) != rank * (rank + 1) // 2:
            raise ValueError("Kac Fusion pairs do not exhaust the triangle")
    elif fusion is not None:
        raise ValueError("metadata-only Kac transcript unexpectedly has Fusion")
    return {
        "rank": rank,
        "display_rows": display_rows,
        "central_charge_token": central_matches[0].group(1),
        "fusion_rows": fusion_rows,
    }


def _central_charge(kind, rank, level):
    if kind == "A":
        dimension, dual_coxeter = (rank + 1) ** 2 - 1, rank + 1
    elif kind in {"B", "C"}:
        dimension = rank * (2 * rank + 1)
        dual_coxeter = 2 * rank - 1 if kind == "B" else rank + 1
    elif kind == "D":
        dimension, dual_coxeter = rank * (2 * rank - 1), 2 * rank - 2
    else:
        dimension, dual_coxeter = {
            ("E", 6): (78, 12),
            ("E", 7): (133, 18),
            ("E", 8): (248, 30),
            ("F", 4): (52, 9),
            ("G", 2): (14, 4),
        }[(kind, rank)]
    return Fraction(level * dimension, level + dual_coxeter)


def _fraction_mod(value, modulus):
    reduced = Fraction(value) % modulus
    return "%d/%d" % (reduced.numerator, reduced.denominator)


def _fusion_tensor(parsed):
    rows = parsed["fusion_rows"]
    if rows is None:
        return None
    coefficients = {}
    for row in rows:
        for a, b in ((row["left"], row["right"]),
                     (row["right"], row["left"])):
            for term in row["terms"]:
                key = (a, b, term["label"])
                if key in coefficients and coefficients[key] != term["multiplicity"]:
                    raise ValueError("independent commutative expansion disagrees")
                coefficients[key] = term["multiplicity"]
    return {
        "labels": [str(index) for index in range(parsed["rank"])],
        "unit": "0",
        "coefficients": [
            [str(a), str(b), str(c), value]
            for (a, b, c), value in sorted(coefficients.items())
        ],
        "zero_coefficients_implicit": True,
    }


def _expected_invariants(parsed, query):
    invariants = {
        "rank": parsed["rank"],
        "twist_exponents_mod_1_multiset": [
            _fraction_mod(value, 1) for value in sorted(
                Fraction(row["conformal_weight_token"]) % 1
                for row in parsed["display_rows"])],
        "central_charge_mod_8": _fraction_mod(
            _central_charge(
                query["algebra_type"], query["lie_rank"], query["level"]),
            8),
    }
    fusion = _fusion_tensor(parsed)
    if fusion is not None:
        invariants["fusion_tensor"] = fusion
    order = (
        "rank", "fusion_tensor", "twist_exponents_mod_1_multiset",
        "central_charge_mod_8")
    invariants["exact_comparison_fields"] = [
        field for field in order if field in invariants]
    bases = {
        "rank": "SOURCE_EXACT_FIELD",
        "fusion_tensor": "SOURCE_EXACT_FIELD",
        "twist_exponents_mod_1_multiset": (
            "EXACT_TRANSFORM_OF_SOURCE_EXACT_FIELD"),
        "central_charge_mod_8": (
            "EXACT_THEOREM_DERIVATION_FROM_SOURCE_COORDINATES"),
    }
    invariants["field_provenance"] = [
        {"field": field, "basis": bases[field]}
        for field in invariants["exact_comparison_fields"]
    ]
    return invariants


def _query_points(capture, query_manifest_path):
    contract = capture["query_contract"]
    if contract["manifest_sha256"] is not None:
        query, raw = _load(query_manifest_path, "Kac query manifest")
        if (
                _sha256(raw) != contract["manifest_sha256"] or
                query["schema"] != contract["schema"] or
                query["id"] != contract["id"]):
            raise ValueError("Kac query manifest binding is stale")
        if query["schema"] == "kac-query-manifest@v2":
            return [
                (point["algebra_type"], point["lie_rank"], point["level"])
                for point in query["query_points"]]
        return [
            (kind, rank, level)
            for kind, ranks in query["types_ranks"].items()
            for rank in ranks for level in query["levels"]]
    summary = capture["capture_summary"]
    if "query_points" in summary:
        return [
            (point["algebra_type"], point["lie_rank"], point["level"])
            for point in summary["query_points"]]
    return [
        (kind, rank, level)
        for kind, ranks in summary["types_ranks"].items()
        for rank in ranks for level in summary["levels"]]


def replay(
        universe_path, *, capture_path, artifact_root, source_registry,
        query_manifest_path):
    """Return independently replayed counts or raise on any mismatch."""
    universe, _comparisons = SOURCE.load_source_universe(
        universe_path, artifact_root=artifact_root,
        source_registry=source_registry)
    capture, capture_raw = _load(capture_path, "Kac source capture")
    snapshot = SOURCE.source_snapshot_from_registry("kac", source_registry)
    if _sha256(capture_raw) != snapshot["sha256"]:
        raise ValueError("independent Kac replay received another capture")
    points = _query_points(capture, query_manifest_path)
    if points != sorted(set(points)):
        raise ValueError("Kac query projection is duplicated or unordered")
    manifest_id = capture["query_contract"]["id"]
    expected_ids = [
        _source_id(manifest_id, kind, rank, level)
        for kind, rank, level in points]
    capture_records = capture["records"]
    if [record["source_record_id"] for record in capture_records] != expected_ids:
        raise ValueError("Kac capture does not exhaust its query projection")
    universe_by_id = {
        record["record_id"]: record
        for record in universe["body"]["records"]}
    if set(universe_by_id) != set(expected_ids):
        raise ValueError("Kac typed universe differs from the query projection")

    raw_item_id = _item_id()
    source_items = universe["body"]["source_items"]
    if source_items != [{
            "item_id": raw_item_id,
            "relative_path": LOGICAL_CAPTURE_PATH,
            "byte_length": len(capture_raw),
            "sha256": _sha256(capture_raw),
            "classification": "shared_record_support",
            "record_ids": sorted(expected_ids),
    }]:
        raise ValueError("Kac source-item accounting is not exact")

    expected_binary_sha = source_registry["sources"]["kac"][
        "pristine_binary_sha256"]
    parsed_count = 0
    full_fusion_count = 0
    for point, capture_record in zip(points, capture_records):
        kind, rank, level = point
        record_id = capture_record["source_record_id"]
        query = {
            "family": "single_factor_affine_wzw",
            "algebra_type": kind,
            "lie_rank": rank,
            "level": level,
        }
        if capture_record["query"] != query:
            raise ValueError("Kac source record query is stale")
        observation = capture_record["observations"][
            capture_record["canonical_observation"]]
        if (
                observation.get("query") != query or
                observation.get("source_binary_sha256") != expected_binary_sha):
            raise ValueError("Kac observation provenance is stale")
        transcript = observation["normalized_transcript"]
        if _sha256(transcript.encode("utf-8")) != observation[
                "normalized_transcript_sha256"]:
            raise ValueError("Kac transcript digest is stale")
        full_data = capture_record["capture_depth"] == (
            "FULL_S_AND_FUSION_REQUESTED")
        parsed = _parse_transcript(transcript, query, full_data)
        if parsed["rank"] != capture_record["n_primaries"]:
            raise ValueError("independent Kac rank differs from capture")
        source_fields = observation["fields"]
        if (
                source_fields["display"]["rows"] != parsed["display_rows"] or
                source_fields["central_charge"].get("token") !=
                parsed["central_charge_token"] or
                (full_data and
                 source_fields["fusion"]["rows"] != parsed["fusion_rows"])):
            raise ValueError("independent Kac parser disagrees with capture")

        record = universe_by_id[record_id]
        locator = "%s%d_%d" % point
        if (
                record["source_locator"] != locator or
                record["record_kind"] != "wzw_query_record" or
                record["raw_item_ids"] != [raw_item_id] or
                record["parse_state"] != "SOURCE_PRESENT_PARSED"):
            raise ValueError("Kac typed record identity is stale")
        expected_assertions = [
            {"raw_item_id": raw_item_id, "field": field, "value": value}
            for field, value in sorted({
                "query.algebra_type": kind,
                "query.lie_rank": str(rank),
                "query.level": str(level),
                "source_binary_sha256": expected_binary_sha,
            }.items())
        ]
        if record["source_identity_assertions"] != expected_assertions:
            raise ValueError("Kac source identity assertions are stale")
        expected_diagnostics = (
            [] if full_data else [{
                "code": (
                    "FULL_S_AND_FUSION_NOT_REQUESTED_BY_VERSIONED_DATA_DEPTH"),
                "raw_item_ids": [raw_item_id],
            }])
        if record["source_diagnostics"] != expected_diagnostics:
            raise ValueError("Kac source-depth diagnostics are stale")
        invariant_mapping = next(
            mapping for mapping in record["comparison_mappings"]
            if mapping["mapping_kind"] == "exact_necessary_invariants")
        if invariant_mapping["state"] != "AVAILABLE":
            raise ValueError("parsed Kac record lacks exact invariants")
        profile, _raw = _load(
            os.path.join(artifact_root, invariant_mapping["artifact"]["file"]),
            "Kac exact invariant profile")
        expected_profile = SOURCE.seal_exact_reference_invariants({
            "authority": SOURCE.INVARIANT_AUTHORITY,
            "source_id": "kac",
            "source_record_id": record_id,
            "mapping_id": invariant_mapping["mapping_id"],
            "invariants": _expected_invariants(parsed, query),
            "comparison_authority": (
                "necessary_invariants_may_prove_distinctness_but_never_"
                "equivalence"),
        })
        if profile != expected_profile:
            raise ValueError("independent Kac invariant replay disagrees")
        parsed_count += 1
        full_fusion_count += full_data
    return {
        "query_point_count": len(points),
        "parsed_record_count": parsed_count,
        "full_fusion_record_count": full_fusion_count,
        "metadata_only_record_count": len(points) - full_fusion_count,
    }


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--universe", required=True)
    parser.add_argument("--capture", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument(
        "--source-registry", default=SOURCE.SOURCE_REGISTRY_PATH)
    parser.add_argument(
        "--query-manifest",
        default=os.path.join(
            SOURCE.REPO, "sources", "kac_query_manifest_v2.json"))
    args = parser.parse_args()
    source_registry = json.load(open(
        args.source_registry, encoding="utf-8"))
    result = replay(
        args.universe, capture_path=args.capture,
        artifact_root=args.artifact_root,
        source_registry=source_registry,
        query_manifest_path=args.query_manifest)
    print("source_universe_kac_independent=PASS %s" % result)


if __name__ == "__main__":
    _main()
