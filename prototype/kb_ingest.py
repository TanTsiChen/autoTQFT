"""The DYNAMIC KB: append-only ingestion + upgrade semantics -- the LIVING database (task #41; the
data layer of the autonomous-production north star).

The historical ``kb_assemble.py`` snapshot builder and log-parsing braiding
bridge are now compatibility-only because neither carried a content-bound
independent category receipt.  Current native result intake also fails closed
before positive category writes until the successor claim/current-view writer
is released.  The remaining legacy grade stations keep their explicitly
limited debug semantics: run artifacts flow IN as incremental UPGRADES, every
change is an append-only EVENT in `kb/events.jsonl` (committed)
carrying the run pin (artifact sha256), and each touched entry accumulates a `history` item --
supersession, never erasure.  Ingestions are IDEMPOTENT (re-running the same artifact changes
nothing and appends no event) and deterministic given the same artifact sequence.  At the ledger
genesis the event log replays into the ADR 0003 store.

Commands:
  python3 kb_ingest.py r4 <r4_certificates.json>
      grades.completeness -> every SOLVED:<ring>/* entry of a ring whose enumeration is certified
  (next: braidings <sweep log + outdir> -> braided CHILD entries (parent links);
         verdicts <verdicts@v1> -> classification upgrades; union <union_ledger.json> -> back-refs)
"""
import hashlib
import json
import math
import os
import stat
import subprocess
import sys
import tempfile
from copy import deepcopy

import jsonschema
import classification_semantics as CS
import kb_validity

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
KB_SCHEMA = json.load(open(os.path.join(_HERE, "schemas", "kb_entry.schema.json")))
KB_SCHEMA_V2 = json.load(open(os.path.join(_HERE, "schemas", "kb_entry_v2.schema.json")))
EVENTS = os.path.join(KB, "events.jsonl")

# the released rule-set this writer stamps into every v2 window; MUST match the registry's
# `current` (the registry is part of the KB canon -- a missing registry is a hard error, and a
# drifted one means code and canon disagree about the guarantee vocabulary: fail loudly).
RULESET = "autotqft-rules@0.2"
PREVIOUS_RULESET = "autotqft-rules@0.1"
RULESET_BODY_SHA256 = (
    "be70a7084eaa0bf1aeb25bd27f67dee82760dbbc00305106b8aa003a95a729b5")


class NativeIngestCompatibilityOnly(ValueError):
    """A readable legacy producer artifact has no current category authority."""


class NativeIngestRepresentationNotWritable(ValueError):
    """A current exact representation lacks a truthful debug-KB payload type."""


class NativeIngestNoIndependentNocatReplay(ValueError):
    """An EMPTY producer claim lacks an independent content-replay adapter."""


class NativeIngestCategoryContractNotWritable(ValueError):
    """Exact scalar evidence lacks a truthful released KB category contract."""


def _parse_strict_json_bytes(raw):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("native ingest artifact is not UTF-8") from exc

    def unique_object(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON key %r in native ingest artifact" % key)
            out[key] = value
        return out

    def reject_constant(value):
        raise ValueError("non-finite JSON constant %r in native ingest artifact" % value)

    def finite_float(value):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise ValueError("non-finite JSON number in native ingest artifact")
        return parsed

    try:
        document = json.loads(
            text, object_pairs_hook=unique_object,
            parse_float=finite_float,
            parse_constant=reject_constant)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid native ingest JSON: %s" % exc) from exc
    return raw, document, hashlib.sha256(raw).hexdigest()


def _read_regular_fd_once(fd):
    def snapshot(info):
        return (
            info.st_dev, info.st_ino, info.st_size,
            getattr(info, "st_mtime_ns", int(info.st_mtime * 10 ** 9)),
            getattr(info, "st_ctime_ns", int(info.st_ctime * 10 ** 9)),
        )

    before = os.fstat(fd)
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("native ingest requires a regular artifact file")
    chunks = []
    while True:
        chunk = os.read(fd, 1024 * 1024)
        if not chunk:
            break
        chunks.append(chunk)
    raw = b"".join(chunks)
    if snapshot(before) != snapshot(os.fstat(fd)):
        raise ValueError("native ingest artifact changed while it was read")
    return raw


def _strict_json_bytes(path):
    """Read one regular, non-symlink JSON artifact exactly once."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise ValueError("native ingest cannot open a regular artifact file") from exc
    try:
        raw = _read_regular_fd_once(fd)
    finally:
        os.close(fd)
    return _parse_strict_json_bytes(raw)


def _strict_run_json_bytes(root, relative_path):
    """Open every path component relative to a held run-directory fd."""
    if (not isinstance(relative_path, str) or not relative_path or
            os.path.isabs(relative_path) or "\0" in relative_path):
        raise ValueError("native ingest spec reference is not a safe relative path")
    parts = relative_path.replace("\\", "/").split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("native ingest spec reference has a non-canonical path component")
    directory_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | \
        getattr(os, "O_NOFOLLOW", 0)
    file_flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    opened = []
    try:
        current = os.open(root, directory_flags)
        opened.append(current)
        for component in parts[:-1]:
            current = os.open(component, directory_flags, dir_fd=current)
            opened.append(current)
        fd = os.open(parts[-1], file_flags, dir_fd=current)
        opened.append(fd)
        raw = _read_regular_fd_once(fd)
    except OSError as exc:
        raise ValueError(
            "native ingest spec is missing, nonregular, or traverses a symlink: %s" %
            relative_path) from exc
    finally:
        for descriptor in reversed(opened):
            os.close(descriptor)
    return _parse_strict_json_bytes(raw)


def _n_closure_from_exact_spec(spec):
    """Build and independently validate the exact N parent used by F/R adapters."""
    import atlas_n_primary_artifact as N_ARTIFACT
    import canonical_identity as CI

    labels = spec["labels"]
    unit = spec["unit"]
    multiplicities = {
        (a, b, c): value for a, b, c, value in spec["N"]
        if value > 0
    }
    duals = []
    for a in labels:
        candidates = [
            b for b in labels
            if multiplicities.get((a, b, unit), 0) == 1 and
            multiplicities.get((b, a, unit), 0) == 1
        ]
        if len(candidates) != 1:
            raise ValueError("exact N parent does not determine a unique two-sided dual")
        duals.append(candidates[0])
    blob = {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
        "basis_labels": list(labels),
        "unit_label": unit,
        "dual_labels": duals,
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "omitted_coordinate_semantics":
            N_ARTIFACT.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": [
            {"a": a, "b": b, "c": c, "n": value}
            for a, b, c, value in spec["N"] if value > 0
        ],
    }
    decoding = N_ARTIFACT.decode_n_blob(CI.canonical_bytes(blob))
    proposition = N_ARTIFACT.build_validity_proposition(
        decoding["logical_presentation"])
    if proposition["payload"]["outcome"] != "PROVED_VALID":
        raise ValueError("native ingest exact N parent failed independent validity replay")
    return decoding["logical_presentation"], proposition


def _n_logical_from_exact_spec(spec):
    return _n_closure_from_exact_spec(spec)[0]


def _decode_complete_f(spec, n_logical):
    import atlas_f_primary_artifact as F_ARTIFACT
    import canonical_identity as CI

    document = F_ARTIFACT.blob_document_from_spec_v3(spec, n_logical)
    raw = CI.canonical_bytes(document)
    decoding = F_ARTIFACT.decode_f_blob(raw)
    F_ARTIFACT.validate_decoding(raw, decoding)
    return decoding["logical_presentation"]


def _decode_complete_r(spec, f_logical):
    import atlas_r_primary_artifact as R_ARTIFACT
    import canonical_identity as CI

    document = R_ARTIFACT.blob_document_from_spec_v3(spec, f_logical)
    raw = CI.canonical_bytes(document)
    decoding = R_ARTIFACT.decode_r_blob(raw)
    R_ARTIFACT.validate_decoding(raw, decoding)
    return decoding["logical_presentation"]


def _replay_complete_f(f_logical, n_proposition):
    import atlas_f_primary_artifact as F_ARTIFACT

    proposition = F_ARTIFACT.build_validity_proposition(
        f_logical, n_proposition)
    if proposition["payload"]["outcome"] != "PROVED_VALID":
        raise ValueError(
            "native ingest exact F table failed ordinary/independent replay")
    return proposition


def _replay_complete_r(r_logical, f_proposition):
    import atlas_r_primary_artifact as R_ARTIFACT

    proposition = R_ARTIFACT.build_validity_proposition(
        r_logical, f_proposition)
    if proposition["payload"]["outcome"] != "PROVED_VALID":
        raise ValueError(
            "native ingest exact R table failed ordinary/independent replay")
    return proposition


_CLASSIFIER_AUTHORITY_FIELDS = (
    "rank", "twist_h_exact", "twist_h_by_label_exact",
    "gauss_phase_exact", "central_charge_mod_8_exact",
    "pseudo_unitary", "unitarizability",
    "spherical_structure", "spherical_structure_origin",
    "ribbon_structure", "ribbon_structure_origin",
    "muger_center_kind", "muger_center_simple_labels",
    "global_dimension", "fp_global_dimension", "lower_rung",
)


def _fresh_classifier_replay(children):
    """Freshly classify cached positive child bytes in one Julia process."""
    import db_schema

    if not children:
        return
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for native ingest replay")
    driver = os.path.join(_HERE, "jl", "verify_batch.jl")
    repo = os.path.dirname(_HERE)
    names = {}
    with tempfile.TemporaryDirectory() as temporary:
        for ordinal, (coordinate, record) in enumerate(
                sorted(children.items()), 1):
            filename = "positive-%06d.spec.json" % ordinal
            names[filename] = coordinate
            with open(os.path.join(temporary, filename), "wb") as handle:
                handle.write(record["bytes"])
        output = os.path.join(temporary, "verdicts.json")
        completed = subprocess.run(
            [
                julia, "--startup-file=no", "--history-file=no",
                "--project=" + project, driver, temporary, output,
                "--write-once",
            ],
            cwd=repo, text=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE, check=False)
        if completed.returncode != 0:
            detail = completed.stderr.strip().splitlines()
            suffix = ": " + detail[-1] if detail else ""
            raise RuntimeError("native ingest classifier replay failed" + suffix)
        _raw, replay_document, _digest = _strict_json_bytes(output)
    results = db_schema.validate_verdicts(replay_document)["results"]
    if set(results) != set(names):
        raise ValueError("native ingest classifier replay returned a different batch")
    for filename, coordinate in names.items():
        fresh = results[filename]
        record = children[coordinate]
        source = record["classifier_row"]
        if fresh.get("verdict") != source.get("verdict"):
            raise ValueError("native ingest fresh classifier verdict differs from ring_result")
        for field in _CLASSIFIER_AUTHORITY_FIELDS:
            if ((field in fresh) != (field in source) or
                    (field in fresh and not _exact_json_value_equal(
                        fresh[field], source[field]))):
                raise ValueError(
                    "native ingest fresh classifier field %s differs from ring_result" %
                    field)
        scientific = {
            "verdict": fresh["verdict"],
            "profile": {
                field: fresh[field] for field in _CLASSIFIER_AUTHORITY_FIELDS
                if field in fresh
            },
        }
        record["fresh_classifier_scientific_sha256"] = hashlib.sha256(
            json.dumps(
                scientific, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False).encode("utf-8")).hexdigest()
        record["producer_classifier_record_sha256"] = hashlib.sha256(
            json.dumps(
                source, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
        # All category fields below are built from this replay, never from a
        # producer's free text or rounded display values.
        record["fresh_classifier_row"] = fresh


def _same_identity(left, right):
    import canonical_identity as CI
    return left["id"] == right["id"] and CI.compare_identity_for_write(left, right)


def _preflight_native_specs(doc, result_path, specs_dir):
    """Close every positive v2 row over complete exact run-local spec bytes.

    The returned documents are the only spec values used by the writer.  This
    eliminates missing-file fallbacks, path aliases, duplicate-coordinate
    first-wins behavior, partial R tables, and F/R parent drift.  It does not
    pretend that v2 binds these bytes inside the producer artifact; that needs
    the additive content-closed successor contract.
    """
    import db_schema

    root = os.path.realpath(os.path.dirname(os.path.realpath(result_path)))
    if os.path.realpath(specs_dir) != root:
        raise ValueError("native ingest specs_dir must be the ring-result directory")
    loaded = {}
    content_owners = {}

    def load(relative_path, owner):
        if relative_path in loaded:
            raise ValueError("native ingest spec reference is reused by %s" % owner)
        raw, parsed, digest = _strict_run_json_bytes(root, relative_path)
        if digest in content_owners:
            previous_owner, previous_raw = content_owners[digest]
            if previous_raw != raw:
                raise ValueError(
                    "native ingest encountered a SHA-256 collision between %s and %s" %
                    (previous_owner, owner))
        else:
            content_owners[digest] = (owner, raw)
        if (isinstance(parsed, dict) and
                parsed.get("schema") in {
                    db_schema.SPEC_V1, db_schema.SPEC_V2}):
            raise NativeIngestCompatibilityOnly(
                "%s remains verifier-readable compatibility evidence but "
                "cannot mint a current native category; remint exact spec@v3" %
                parsed.get("schema"))
        spec = db_schema.validate_spec_v3(parsed)
        if spec["indexing"] != "scalar@v1":
            raise NativeIngestRepresentationNotWritable(
                "exact multiplicity@v2 evidence is verifier-readable, but the "
                "current debug writer has no released object@umtc-mult-v1 "
                "payload/window contract and must not label it umtc-v1 or "
                "multiplicity-free")
        if spec["ring"] != doc["ring"]:
            raise ValueError("native ingest spec binds a different ring identifier")
        obj = doc["object"]
        if (spec["labels"] != obj["labels"] or spec["unit"] != obj["unit"] or
                {tuple(row[:3]): row[3] for row in spec["N"]} !=
                {tuple(row[:3]): row[3] for row in obj["N"]}):
            raise ValueError("native ingest spec binds a different exact N presentation")
        record = {
            "spec": spec,
            "sha256": digest,
            "bytes": raw,
            "locator": relative_path,
        }
        loaded[relative_path] = record
        return record

    parents = {}
    full_data = doc.get("pentagon", {}).get("status") == "FULL_DATA"
    if full_data:
        positives = [
            row for row in doc.get("braidings", [])
            if row.get("verdict") in db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS
        ]
        if len(doc.get("braidings", [])) != 1 or len(positives) != 1:
            raise ValueError("FULL_DATA native ingest requires exactly one positive row")
        row = positives[0]
        if row.get("f_k") != 1 or row.get("k") != 1:
            raise ValueError("FULL_DATA native ingest requires pair coordinate (1,1)")
        record = load(row.get("spec"), "FULL_DATA pair (1,1)")
        record["classifier_row"] = row
        # All cheap shape/path/byte checks precede the independent N replay.
        n_logical, n_proposition = _n_closure_from_exact_spec(doc["object"])
        f_logical = _decode_complete_f(record["spec"], n_logical)
        f_proposition = _replay_complete_f(f_logical, n_proposition)
        r_logical = _decode_complete_r(record["spec"], f_logical)
        r_proposition = _replay_complete_r(r_logical, f_proposition)
        record.update({
            "n_logical": n_logical,
            "n_validity_proposition": n_proposition,
            "f_logical": f_logical,
            "f_validity_proposition": f_proposition,
            "r_logical": r_logical,
            "r_validity_proposition": r_proposition,
        })
        parents[1] = record
        children = {(1, 1): record}
        _fresh_classifier_replay(children)
        return {"loaded": loaded, "parents": parents, "children": children}

    proved_rows = [
        row for row in doc.get("f_classes", [])
        if row.get("verdict") == "PROVED"
    ]
    if len({row.get("k") for row in proved_rows}) != len(proved_rows):
        raise ValueError("native ingest repeats a proved F-table index")
    for row in proved_rows:
        k = row.get("k")
        if not isinstance(k, int) or isinstance(k, bool) or k < 1:
            raise ValueError("native ingest has an invalid proved F-table index")
        record = load(row.get("spec"), "F table %s" % k)
        if record["spec"].get("R"):
            raise ValueError("a proved F-parent spec must not carry R data")
        parents[k] = record

    children = {}
    for row in doc.get("braidings", []):
        if row.get("verdict") not in db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS:
            continue
        fk, rk = row.get("f_k"), row.get("k")
        if (not isinstance(fk, int) or isinstance(fk, bool) or
                not isinstance(rk, int) or isinstance(rk, bool) or
                fk not in parents or rk < 1):
            raise ValueError("positive braided row lacks a proved exact F parent")
        coordinate = (fk, rk)
        if coordinate in children:
            raise ValueError("native ingest repeats a braided pair coordinate")
        record = load(row.get("spec"), "braided pair (%s,%s)" % coordinate)
        record["classifier_row"] = row
        children[coordinate] = record

    # Cheap row, path, file, JSON, exact-schema, duplicate, and parent-N joins
    # are now closed.  Replay the common based ring once, then decode complete
    # F parents before complete R children.
    n_logical, n_proposition = _n_closure_from_exact_spec(doc["object"])
    seen_f = {}
    for record in parents.values():
        f_logical = _decode_complete_f(record["spec"], n_logical)
        prior = seen_f.get(f_logical["id"])
        if prior is not None:
            if not _same_identity(prior, f_logical):
                raise ValueError("native ingest encountered an F identity digest collision")
            raise ValueError("native ingest repeats one exact F presentation")
        seen_f[f_logical["id"]] = f_logical
        record.update({
            "n_logical": n_logical,
            "n_validity_proposition": n_proposition,
            "f_logical": f_logical,
            "f_validity_proposition": _replay_complete_f(
                f_logical, n_proposition),
        })
    seen_r = {}
    for (fk, _rk), record in children.items():
        f_logical = _decode_complete_f(record["spec"], n_logical)
        if not _same_identity(f_logical, parents[fk]["f_logical"]):
            raise ValueError("positive braided spec binds a different exact F parent")
        r_logical = _decode_complete_r(record["spec"], f_logical)
        prior = seen_r.get(r_logical["id"])
        if prior is not None:
            if not _same_identity(prior, r_logical):
                raise ValueError("native ingest encountered an R identity digest collision")
            raise ValueError("native ingest repeats one exact R presentation")
        seen_r[r_logical["id"]] = r_logical
        if record["sha256"] == parents[fk]["sha256"] and (
                len(record["spec"]["labels"]) != 1 or
                r_logical["payload"][
                    "independent_nonunit_coordinate_count"] != 0):
            raise ValueError(
                "F parent and braided child repeat exact bytes outside the "
                "rank-one forced-braiding theorem")
        record.update({
            "n_logical": n_logical,
            "n_validity_proposition": n_proposition,
            "f_logical": f_logical,
            "f_validity_proposition": parents[fk]["f_validity_proposition"],
            "r_logical": r_logical,
            "r_validity_proposition": _replay_complete_r(
                r_logical, parents[fk]["f_validity_proposition"]),
        })
    _fresh_classifier_replay(children)
    return {"loaded": loaded, "parents": parents, "children": children}


def _native_spec_provenance(record):
    out = {
        "locator": record["locator"],
        "sha256": record["sha256"],
        "schema": record["spec"]["schema"],
        "n_logical_id": record["n_logical"]["id"],
        "n_validity_proposition_id":
            record["n_validity_proposition"]["id"],
        "f_logical_id": record["f_logical"]["id"],
        "f_validity_proposition_id":
            record["f_validity_proposition"]["id"],
    }
    if "r_logical" in record:
        out["r_logical_id"] = record["r_logical"]["id"]
        out["r_validity_proposition_id"] = \
            record["r_validity_proposition"]["id"]
        out["fresh_classifier_scientific_sha256"] = \
            record["fresh_classifier_scientific_sha256"]
        out["producer_classifier_record_sha256"] = \
            record["producer_classifier_record_sha256"]
    return out


def _native_profile_for_verdict(row):
    import db_schema
    asserted = row.get("verdict")
    if asserted not in db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS:
        raise ValueError("non-positive classifier row cannot mint a category")
    return (
        ("modular@v1", "modular")
        if asserted == "MTC_pseudounitary"
        else ("braided@v1", "braided"))


def _native_classification(row, profile=None):
    """Preserve the verifier's exact six-tag verdict at this debug boundary."""
    asserted = row.get("verdict")
    expected_profile, _rung = _native_profile_for_verdict(row)
    if profile is not None and profile != expected_profile:
        raise ValueError(
            "native classifier profile overclaims or understates its exact verdict")
    return {"type": asserted, "profile": expected_profile}


def _native_parent_grades(doc, f_index, result_path):
    """Grant no completeness authority from producer summary fields.

    ``ring_result@v2`` binds producer records and witness digests but this
    consumer does not independently parse and replay those certificate bytes.
    The exact result artifact remains occurrence provenance in the durable
    transaction event; it cannot become an F- or R-family completeness grade.
    """
    return {}


def _native_f_gauge_metadata(doc, f_index):
    """Retain a producer quotient digest without granting gauge authority.

    ring_result@v2 validates the partition/accounting graph, but does not carry
    complete content-bound gauge transformations that this consumer can replay
    from the exact F bytes.  Therefore even a producer ``certified`` summary
    cannot populate the KB gauge-class field here.
    """
    quotient = (doc.get("f_completeness") or {}).get("quotient") or {}
    if quotient.get("certified") is not True:
        return None, None
    digest = hashlib.sha256(json.dumps(
        quotient, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
    return None, digest


def _exact_json_value_equal(left, right):
    """Type-sensitive equality for finite JSON values (so ``true != 1``)."""
    options = {
        "sort_keys": True, "separators": (",", ":"),
        "ensure_ascii": False, "allow_nan": False,
    }
    return json.dumps(left, **options) == json.dumps(right, **options)


def _validate_v2_payload_digest(entry):
    if entry.get("schema") != "kb-entry@v2":
        return
    actual = hashlib.sha256(
        json.dumps(entry["payload"], sort_keys=True).encode()).hexdigest()
    if entry.get("payload_sha256") != actual:
        raise ValueError("native ingest encountered an invalid KB payload digest")


def _plan_native_entry(plan, desired, objdir, filename, entry):
    """Plan one new entry or prove it is preserved by an existing extension.

    An ordinal filename is not a content address.  Therefore a different spec
    digest, exact payload, classifier tag, or parent binding is a hard
    collision; it must never be hidden behind an idempotent ``continue``.
    """
    desired[filename] = entry
    path = os.path.join(objdir, filename)
    if not os.path.exists(path):
        plan[filename] = entry
        return True, entry
    _raw, existing, _digest = _strict_json_bytes(path)
    schema = KB_SCHEMA_V2 if existing.get("schema") == "kb-entry@v2" else KB_SCHEMA
    jsonschema.validate(existing, schema)
    _validate_v2_payload_digest(existing)
    expected_schema = (
        KB_SCHEMA_V2 if entry.get("schema") == "kb-entry@v2" else KB_SCHEMA)
    jsonschema.validate(entry, expected_schema)
    _validate_v2_payload_digest(entry)
    if not _exact_json_value_equal(existing, entry):
        raise ValueError(
            "native ingest address collision at %s: occupied historical/current "
            "content requires a typed successor remint" % filename)
    return False, existing


def _native_entry_sha256(entry):
    return hashlib.sha256(json.dumps(
        entry, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _native_plan_manifest(plan):
    return [
        {
            "filename": filename,
            "id": plan[filename]["id"],
            "entry_sha256": _native_entry_sha256(plan[filename]),
        }
        for filename in sorted(plan)
    ]


def _native_manifest_sha256(manifest):
    return hashlib.sha256(json.dumps(
        manifest, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _native_manifest_index(manifest, label):
    valid_sha = lambda value: (                           # noqa: E731
        isinstance(value, str) and len(value) == 64 and
        all(character in "0123456789abcdef" for character in value))
    if (not isinstance(manifest, list) or
            any(not isinstance(row, dict) or set(row) != {
                "filename", "id", "entry_sha256"} or
                not isinstance(row["filename"], str) or
                not row["filename"] or "/" in row["filename"] or
                "\\" in row["filename"] or "\0" in row["filename"] or
                not isinstance(row["id"], str) or not row["id"] or
                not valid_sha(row["entry_sha256"])
                for row in manifest)):
        raise ValueError("malformed native %s manifest" % label)
    filenames = [row["filename"] for row in manifest]
    ids = sorted(row["id"] for row in manifest)
    if (filenames != sorted(filenames) or
            len(filenames) != len(set(filenames)) or
            len(ids) != len(set(ids))):
        raise ValueError("noncanonical native %s manifest" % label)
    return {row["filename"]: row for row in manifest}, ids


def _native_pending_intent():
    """Return the sole unfinished native transaction, if one exists."""
    if not os.path.exists(EVENTS):
        return None
    with open(EVENTS, "rb") as handle:
        raw = handle.read()
    if raw and not raw.endswith(b"\n"):
        raise ValueError("KB event log ends in a partial record")
    intents = {}
    completions = {}
    for line_number, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        _line_raw, event, _digest = _parse_strict_json_bytes(line)
        if not isinstance(event, dict):
            raise ValueError("KB event %d is not an object" % line_number)
        if event.get("op") == "ingest-ring-result.intent":
            seq = event.get("seq")
            if seq in intents:
                raise ValueError("KB event log repeats a native intent sequence")
            intents[seq] = event
        elif event.get("op") == "ingest-ring-result":
            seq = event.get("seq")
            if seq in completions:
                raise ValueError("KB event log repeats a native completion sequence")
            completions[seq] = event
    for seq, intent in intents.items():
        if "plan" not in intent:                           # readable legacy pair
            continue
        plan = intent["plan"]
        read_set = intent.get("read_set")
        if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
            raise ValueError("KB event log has a malformed native plan intent")
        plan_index, ids = _native_manifest_index(plan, "plan")
        read_index, _read_ids = _native_manifest_index(read_set, "read-set")
        if (set(plan_index) & set(read_index) or
                not isinstance(intent.get("n_entries"), int) or
                isinstance(intent.get("n_entries"), bool) or
                intent["n_entries"] != len(plan) or
                not isinstance(intent.get("n_read_dependencies"), int) or
                isinstance(intent.get("n_read_dependencies"), bool) or
                intent["n_read_dependencies"] != len(read_set) or
                intent.get("changed") != ids or
                intent.get("plan_sha256") != _native_manifest_sha256(plan) or
                intent.get("read_set_sha256") !=
                _native_manifest_sha256(read_set)):
            raise ValueError("KB native intent accounting or digest is inconsistent")
    for seq, completion in completions.items():
        if "plan_sha256" in completion and seq not in intents:
            raise ValueError("KB event log has a planned completion without its intent")
    for seq in set(intents) & set(completions):
        intent = intents[seq]
        completion = completions[seq]
        if "plan" in intent and (
                completion.get("plan_sha256") != intent.get("plan_sha256") or
                completion.get("read_set_sha256") !=
                intent.get("read_set_sha256") or
                completion.get("ring") != intent.get("ring") or
                completion.get("pipeline_status") !=
                intent.get("pipeline_status") or
                not _exact_json_value_equal(
                    completion.get("run"), intent.get("run")) or
                completion.get("changed") != intent.get("changed") or
                not isinstance(completion.get("n_changed"), int) or
                isinstance(completion.get("n_changed"), bool) or
                completion["n_changed"] != len(intent["plan"]) or
                not isinstance(
                    completion.get("recovered_pending_intent"), bool)):
            raise ValueError(
                "completed native transaction disagrees with its intent")
    dangling = [event for seq, event in intents.items()
                if seq not in completions]
    if len(dangling) > 1:
        raise ValueError("KB event log has multiple unfinished native transactions")
    if dangling and "plan" not in dangling[0]:
        raise ValueError(
            "legacy native intent lacks a recoverable plan manifest")
    return dangling[0] if dangling else None


def _append_native_event(event):
    encoded = (json.dumps(
        event, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    fd = os.open(EVENTS, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        offset = 0
        while offset < len(encoded):
            written = os.write(fd, encoded[offset:])
            if written <= 0:
                raise OSError("short write while appending native KB event")
            offset += written
        os.fsync(fd)
    finally:
        os.close(fd)


def _publish_native_new_entry(filename, entry):
    """Atomically publish one complete new object without clobbering."""
    _validate_v2_payload_digest(entry)
    jsonschema.validate(entry, KB_SCHEMA_V2)
    objdir = os.path.join(KB, "objects")
    target = os.path.join(objdir, filename)
    fd, temporary = tempfile.mkstemp(
        prefix=".%s." % filename, suffix=".native-tmp", dir=objdir)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(entry, handle, indent=1, sort_keys=True,
                      ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            os.fchmod(handle.fileno(), 0o644)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, target)
        except FileExistsError as exc:
            raise ValueError(
                "native ingest refuses to clobber an occupied target: %s" %
                filename) from exc
        directory_fd = os.open(objdir, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
    _raw, written, _digest = _strict_json_bytes(target)
    if not _exact_json_value_equal(written, entry):
        raise ValueError("native ingest atomic publish failed exact readback")


def _validate_native_read_set(objdir, manifest, entries):
    """Replay every occupied dependency against its exact planned snapshot."""
    manifest_index, _ids = _native_manifest_index(manifest, "read-set")
    if set(manifest_index) != set(entries):
        raise ValueError(
            "native read-set manifest differs from reconstructed dependencies")
    if not _exact_json_value_equal(_native_plan_manifest(entries), manifest):
        raise ValueError(
            "native read-set differs from its exact reconstructed manifest")
    for row in manifest:
        filename = row["filename"]
        target = os.path.join(objdir, filename)
        _raw, existing, _digest = _strict_json_bytes(target)
        jsonschema.validate(existing, KB_SCHEMA_V2)
        _validate_v2_payload_digest(existing)
        if (not _exact_json_value_equal(existing, entries[filename]) or
                _native_entry_sha256(existing) != row["entry_sha256"] or
                existing.get("id") != row["id"]):
            raise ValueError(
                "native ingest read dependency changed during the transaction: %s" %
                filename)


def _commit_native_new_plan(run, ring, status, plan, desired, changed):
    """Commit or recover one manifest-bound, new-object-only transaction."""
    objdir = os.path.join(KB, "objects")
    pending = _native_pending_intent()
    recovered = pending is not None
    if recovered:
        if (not _exact_json_value_equal(pending.get("run"), run) or
                pending.get("ring") != ring or
                pending.get("pipeline_status") != status or
                not isinstance(pending.get("seq"), int) or
                isinstance(pending.get("seq"), bool)):
            raise ValueError(
                "an unfinished native transaction belongs to a different exact run")
        seq = pending["seq"]
        manifest = pending.get("plan")
        read_manifest = pending.get("read_set")
        manifest_index, _ids = _native_manifest_index(manifest, "plan")
        read_index, _read_ids = _native_manifest_index(
            read_manifest, "read-set")
        filenames = set(manifest_index)
        read_filenames = set(read_index)
        if (filenames & read_filenames or
                filenames | read_filenames != set(desired) or
                not set(plan).issubset(filenames)):
            raise ValueError(
                "unfinished native transaction does not match the reconstructed address set")
        transaction = {filename: desired[filename]
                       for filename in manifest_index}
        read_dependencies = {filename: desired[filename]
                             for filename in read_index}
        for entry in transaction.values():
            for history in entry.get("history", []):
                if history.get("seq") is None:
                    history["seq"] = seq
        reconstructed_manifest = _native_plan_manifest(transaction)
        reconstructed_read_manifest = _native_plan_manifest(read_dependencies)
        if (not _exact_json_value_equal(reconstructed_manifest, manifest) or
                not _exact_json_value_equal(
                    reconstructed_read_manifest, read_manifest) or
                pending.get("plan_sha256") !=
                _native_manifest_sha256(manifest) or
                pending.get("read_set_sha256") !=
                _native_manifest_sha256(read_manifest) or
                pending.get("n_entries") != len(manifest) or
                pending.get("n_read_dependencies") != len(read_manifest) or
                pending.get("changed") !=
                sorted(row["id"] for row in manifest)):
            raise ValueError(
                "unfinished native transaction differs from exact replay")
        transaction_changed = list(pending["changed"])
    else:
        if not plan:
            print("ingest-ring-result: %s -> nothing new (idempotent, no event)" % ring)
            return
        seq = _next_seq()
        transaction = plan
        for entry in transaction.values():
            for history in entry.get("history", []):
                if history.get("seq") is None:
                    history["seq"] = seq
        read_dependencies = {
            filename: entry for filename, entry in desired.items()
            if filename not in transaction
        }
        if set(desired) != set(transaction) | set(read_dependencies):
            raise ValueError(
                "native transaction plan does not partition reconstructed addresses")
        manifest = _native_plan_manifest(transaction)
        read_manifest = _native_plan_manifest(read_dependencies)
        transaction_changed = sorted(row["id"] for row in manifest)
        if transaction_changed != sorted(changed):
            raise ValueError("native ingest change accounting differs from its plan")
        # No current native operation updates an occupied address.  Check once
        # before intent; atomic no-clobber publication closes the remaining
        # race without trusting this advisory existence check.
        for filename in transaction:
            if os.path.exists(os.path.join(objdir, filename)):
                raise ValueError(
                    "native ingest target became occupied before commit: %s" %
                    filename)
        # The child records were constructed from these exact occupied parent
        # snapshots.  Bind them to the transaction before publishing anything.
        _validate_native_read_set(
            objdir, read_manifest, read_dependencies)
        intent = {
            "seq": seq,
            "op": "ingest-ring-result.intent",
            "run": run,
            "ring": ring,
            "pipeline_status": status,
            "n_entries": len(manifest),
            "changed": transaction_changed,
            "plan": manifest,
            "plan_sha256": _native_manifest_sha256(manifest),
            "n_read_dependencies": len(read_manifest),
            "read_set": read_manifest,
            "read_set_sha256": _native_manifest_sha256(read_manifest),
        }
        _append_native_event(intent)                       # durable intent first

    # A recovery is allowed only while every pre-existing scientific
    # dependency is still byte-for-byte the reconstructed object.  This scan
    # is intentionally O(n) per transaction, not O(children * parents).
    if recovered:
        _validate_native_read_set(
            objdir, read_manifest, read_dependencies)

    # Recover an interrupted prefix, or publish a fresh plan.  Existing files
    # are accepted only during recovery and only as exact manifest members.
    manifest_by_filename = {row["filename"]: row for row in manifest}
    for filename in sorted(transaction):
        target = os.path.join(objdir, filename)
        entry = transaction[filename]
        if os.path.exists(target):
            if not recovered:
                raise ValueError(
                    "native ingest target became occupied after intent: %s" %
                    filename)
            _raw, existing, _digest = _strict_json_bytes(target)
            jsonschema.validate(existing, KB_SCHEMA_V2)
            _validate_v2_payload_digest(existing)
            if (not _exact_json_value_equal(existing, entry) or
                    _native_entry_sha256(existing) !=
                    manifest_by_filename[filename]["entry_sha256"]):
                raise ValueError(
                    "unfinished native transaction encountered a divergent object")
            continue
        _publish_native_new_entry(filename, entry)

    # Re-open every target before completing the transaction; completion is a
    # claim about the full manifest, not merely the last file written.
    for row in manifest:
        target = os.path.join(objdir, row["filename"])
        _raw, existing, _digest = _strict_json_bytes(target)
        jsonschema.validate(existing, KB_SCHEMA_V2)
        _validate_v2_payload_digest(existing)
        if (_native_entry_sha256(existing) != row["entry_sha256"] or
                existing.get("id") != row["id"]):
            raise ValueError("native transaction failed final manifest replay")
    # Recheck after all publications.  A dependency replacement must leave a
    # recoverable unfinished intent, never a scientifically false completion.
    _validate_native_read_set(objdir, read_manifest, read_dependencies)
    completion = {
        "seq": seq,
        "op": "ingest-ring-result",
        "run": run,
        "ring": ring,
        "pipeline_status": status,
        "n_changed": len(transaction_changed),
        "changed": transaction_changed,
        "plan_sha256": _native_manifest_sha256(manifest),
        "read_set_sha256": _native_manifest_sha256(read_manifest),
        "recovered_pending_intent": recovered,
    }
    _append_native_event(completion)
    print("ingest-ring-result: %s -> %d entries (event seq %d%s)" % (
        ring, len(transaction_changed), seq,
        ", recovered" if recovered else ""))


def _classification_from_verdict(row, profile):
    asserted = row["verdict"]
    effective = CS.effective_type(asserted, row)
    out = {"type": effective, "profile": profile}
    if effective != asserted:
        out["detail"] = (
            "historical asserted type %s lacks the structured evidence required "
            "by the current profile contract" % asserted)
    return out


def _ruleset_body_sha256(body):
    return hashlib.sha256(json.dumps(
        body, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _registry_current():
    _raw, reg, _digest = _strict_json_bytes(
        os.path.join(KB, "registry", "profiles.json"))
    if (not isinstance(reg, dict) or
            reg.get("schema") != "profiles-registry@v1" or
            not isinstance(reg.get("rulesets"), dict)):
        raise RuntimeError("native ingest registry is malformed or unversioned")
    cur = reg.get("current")
    if cur != RULESET:
        raise RuntimeError("registry current=%s != writer RULESET=%s (release the rule-set "
                           "before ingesting under it)" % (cur, RULESET))
    body = reg["rulesets"].get(RULESET)
    if not isinstance(body, dict):
        raise RuntimeError("native ingest registry lacks the current rule-set body")
    body_sha256 = _ruleset_body_sha256(body)
    if body_sha256 != RULESET_BODY_SHA256:
        raise RuntimeError(
            "native ingest current rule-set body differs from its immutable "
            "scientific contract")
    return cur


def _native_category_contract_gate():
    """Fail closed until the current scalar category envelope is released.

    The immutable rules@0.2 vocabulary predates the six-tag classifier and
    ``pentagon_PROVED`` parent type.  In addition, the legacy ``umtc-v1``
    payload cannot truthfully type every F-only or braided/nonmodular entry.
    ``phase=debug`` is not a safety boundary because legacy readers index it.
    """
    _registry_current()                                  # exact body must still be known
    raise NativeIngestCategoryContractNotWritable(
        "native scalar category minting is disabled until an append-only "
        "six-tag/pentagon ruleset and truthful profile-typed payload/current-"
        "view contract are released")


def _is_solved_parent_filename(filename, ring):
    """Distinguish an F parent from its __R child after removing the ring prefix.

    Testing the complete filename for ``__R`` is wrong because canonical ring identifiers
    themselves begin with ``R``.
    """
    prefix = "SOLVED__%s__" % ring
    return filename.startswith(prefix) and "__R" not in filename[len(prefix):]


def release_c4_ruleset():
    """Mechanically append and activate rules@0.2 after the C4 human ruling.

    Existing rule-set definitions are immutable. The new release inherits 0.1 and adds the
    no-categorification proof-admission contract; intent/completion events bracket the atomic
    registry replacement. Run this writer from the frozen code snapshot used by the campaign.
    """
    path = os.path.join(KB, "registry", "profiles.json")
    reg = json.load(open(path))
    old = reg.get("rulesets", {}).get(PREVIOUS_RULESET)
    if old is None:
        raise RuntimeError("cannot release %s: missing predecessor %s" %
                           (RULESET, PREVIOUS_RULESET))
    new = deepcopy(old)
    new["proof_admission"] = {
        "no_categorification": {
            "version": "C4@v1",
            "scope": "all_categorifications",
            "routes": ["ungauged_localized", "gauge_slice_plus_strata"],
            "requirements": [
                "independently replayed emptiness identity",
                "exhaustive M1-versus-explicit-pivot partition",
                "replayed witness for every non-M1 pivot-zero stratum",
            ],
            "engine_empty_is_candidate_only": True,
        }
    }
    if _ruleset_body_sha256(new) != RULESET_BODY_SHA256:
        raise RuntimeError(
            "cannot release a mutated predecessor as the immutable current rule-set")
    related = []
    if os.path.exists(EVENTS):
        for line in open(EVENTS):
            if line.strip():
                event = json.loads(line)
                if (event.get("from") == PREVIOUS_RULESET and
                        event.get("to") == RULESET and
                        event.get("op") in ("release-ruleset.intent", "release-ruleset")):
                    related.append(event)
    completed = [e for e in related if e["op"] == "release-ruleset"]
    pending = [e for e in related if e["op"] == "release-ruleset.intent" and
               not any(d["seq"] == e["seq"] for d in completed)]
    existing = reg.get("rulesets", {}).get(RULESET)
    if existing is not None:
        if existing != new:
            raise RuntimeError("%s already exists with different immutable content" % RULESET)
        if reg.get("current") != RULESET:
            raise RuntimeError("%s exists but is not current; registry state is inconsistent" %
                               RULESET)
        if not completed:
            if not pending:
                raise RuntimeError("%s is current without a writer intent event" % RULESET)
            event = dict(pending[-1])
            event["op"] = "release-ruleset"
            with open(EVENTS, "a") as fh:
                fh.write(json.dumps(event, sort_keys=True) + "\n")
            print("release-ruleset: recovered completion event for %s (event seq %d)" %
                  (RULESET, event["seq"]))
            return
        print("release-ruleset: %s already current (idempotent, no event)" % RULESET)
        return
    if reg.get("current") != PREVIOUS_RULESET:
        raise RuntimeError("cannot release %s from registry current=%s" %
                           (RULESET, reg.get("current")))

    if pending:
        event = dict(pending[-1])
        seq = event["seq"]
    else:
        seq = _next_seq()
        event = {"seq": seq, "op": "release-ruleset.intent",
                 "from": PREVIOUS_RULESET, "to": RULESET,
                 "basis": "C4 lead ruling, task ledger T-ASYS4 seq 89"}
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps(event, sort_keys=True) + "\n")
    reg["rulesets"][RULESET] = new
    reg["current"] = RULESET
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(reg, fh, indent=1, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, path)
    event["op"] = "release-ruleset"
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps(event, sort_keys=True) + "\n")
    print("release-ruleset: %s -> %s (event seq %d)" %
          (PREVIOUS_RULESET, RULESET, seq))


def _window(rung, completeness, engine_stack, engine_pin, outcome="full", budget_s=None):
    """The kb-entry@v2 window stamp: the entry's self-described guarantee (S3)."""
    return {"ruleset": _registry_current(),
            "reach": {"rung": rung, "completeness": completeness,
                      "budget_s": budget_s, "outcome": outcome},
            "engine": {"stack": engine_stack, "pin": engine_pin},
            "scope_caveats": ["multiplicity-free", "skeletal"]}


def _payload(obj, object_schema="umtc-v1"):
    """Profile-typed payload + its content hash (envelope/payload split, ADR 0015 D1)."""
    p = {"object_schema": object_schema, "object": obj}
    return p, hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()


def _next_seq():
    if not os.path.exists(EVENTS):
        return 1
    n = 0
    for line in open(EVENTS):
        if line.strip():
            n = json.loads(line)["seq"]
    return n + 1


def _run_pin(path, note):
    return {"artifact": os.path.basename(path),
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "note": note}


def _save_entry(fn, e):
    if (e.get("classification", {}).get("type") == "no_categorification" and
            e.get("window", {}).get("ruleset") == RULESET):
        import db_schema
        db_schema.validate_nocat_grade(e.get("grades", {}).get("no_categorification"))
    jsonschema.validate(e, KB_SCHEMA_V2 if e.get("schema") == "kb-entry@v2" else KB_SCHEMA)
    with open(os.path.join(KB, "objects", fn), "w") as fh:
        json.dump(e, fh, indent=1, sort_keys=True)


def ingest_s2_certs(results_path, witness_dir=None, replay_path=None):
    """S2 campaign results -> KB grades + witness references (closing the certified-but-not-
    recorded gap: certificates existed that the KB did not know about; step 5).

    strata rows  (ring-keyed)  -> grades.strata on every F-carrying entry of the ring, with
                                  per-pivot witness refs {file, sha256, replayed};
    hexcert rows (spec-keyed)  -> grades.braiding_completeness on the matching SOLVED parent,
                                  with its hexagon-vdim witness ref.
    TIMEOUT/UNRESOLVED rows make NO claim and are skipped (honest lanes).  `replayed` comes
    from the replay sweep rows (witness_replay.jl) -- a witness is only marked replayed when
    the engine-free chain verified it.  Idempotent; intent-first event."""
    import hashlib as _h
    import re as _re
    rows = [json.loads(l) for l in open(results_path) if l.strip()]
    replayed_ok = set()
    if replay_path and os.path.exists(replay_path):
        for l in open(replay_path):
            if l.strip():
                r = json.loads(l)
                if r.get("kind") == "witness_replay" and r.get("replayed"):
                    replayed_ok.add((r.get("ring") or r.get("input"), r["witness"]))
    run = _run_pin(results_path, "S2 certificate campaign results (strata + hexagon completeness)")
    objdir = os.path.join(KB, "objects")

    def wref(scope_key, subdir, fname):
        p = os.path.join(witness_dir or "", subdir, fname) if witness_dir else None
        if not (p and os.path.exists(p)):
            return None
        return {"file": fname, "sha256": _h.sha256(open(p, "rb").read()).hexdigest(),
                "replayed": (scope_key, fname) in replayed_ok}

    plan, changed = {}, []
    def touch(fn):
        if fn not in plan:
            p = os.path.join(objdir, fn)
            if not os.path.exists(p):
                return None
            plan[fn] = json.load(open(p))
        return plan[fn]

    for r in rows:
        if r.get("kind") == "strata" and r.get("certified"):
            ring = r["ring"]
            grade = ("CERTIFIED_MODULI: every {pentagon, pivot=0} locus empty after bubble "
                     "saturation (%d pivots) -- the slice reaches every nondegenerate orbit"
                     % r.get("pivots", 0))
            wits = []
            if witness_dir and os.path.isdir(os.path.join(witness_dir, ring)):
                wits = [w for w in (wref(ring, ring, f)
                                    for f in sorted(os.listdir(os.path.join(witness_dir, ring))))
                        if w]
            for fn in sorted(os.listdir(objdir)):
                if not _is_solved_parent_filename(fn, ring) \
                        and not fn.startswith("%s__cat_" % ring):
                    continue
                e = touch(fn)
                if e is None or e.get("grades", {}).get("strata") == grade:
                    continue
                e.setdefault("grades", {})["strata"] = grade
                if wits:
                    e["grades"]["strata_witnesses"] = wits
                changed.append(e["id"])
        elif (r.get("kind") == "hexcert" and r.get("certified") and
              r.get("trust") in ("theorem", "witnessed")):
            m = _re.match(r"^solved_(FR_\d+_\d+_\d+_\d+)_(\d+)$", r.get("input", ""))
            if not m:
                continue
            fn = "SOLVED__%s__%s.json" % (m.group(1), m.group(2))
            e = touch(fn)
            grade = ("CERTIFIED: hexagon vdim == extracted == %d (%s)"
                     % (r["extracted"], r["method"]))
            if e is None or e.get("grades", {}).get("braiding_completeness") == grade:
                continue
            w = wref(r["input"], "", r["input"] + "_hex.json")
            if r.get("trust") == "witnessed" and not (w and w["replayed"]):
                continue
            e.setdefault("grades", {})["braiding_completeness"] = grade
            if w:
                e["grades"]["braiding_completeness_witness"] = w
            changed.append(e["id"])

    if not changed:
        print("ingest-s2-certs: nothing new (idempotent, no event)")
        return
    seq = _next_seq()
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-s2-certs.intent", "run": run,
                             "n_entries": len(set(changed))}, sort_keys=True) + "\n")
    for fn, e in plan.items():
        if e["id"] in changed:
            e.setdefault("history", []).append({"seq": seq, "changed": ["grades.s2"], "run": run})
            _save_entry(fn, e)
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-s2-certs", "run": run,
                             "n_entries": len(set(changed))}, sort_keys=True) + "\n")
    print("ingest-s2-certs: %d entries upgraded (event seq %d)" % (len(set(changed)), seq))


def ingest_r4(cert_path):
    """Legacy ring-level R4 certificates -> local slice grades, never global completeness."""
    doc = json.load(open(cert_path))
    run = _run_pin(cert_path, "R4 completeness certificates (vdim == extracted per ring)")
    seq = _next_seq()
    changed = []
    for row in doc["results"]:
        if not row.get("certified"):
            continue
        ring = row["ring"]
        status = ("CERTIFIED_COMPLETE_SLICE: ring-level vdim == extracted == %d (%s)"
                  % (row["extracted"], row["method"]))
        for fn in sorted(os.listdir(os.path.join(KB, "objects"))):
            if not _is_solved_parent_filename(fn, ring):
                continue
            e = json.load(open(os.path.join(KB, "objects", fn)))
            if e.get("grades", {}).get("slice_completeness") == status:
                continue                                   # idempotent
            e.setdefault("grades", {})["slice_completeness"] = status
            e.setdefault("history", []).append({
                "seq": seq, "changed": ["grades.slice_completeness"], "run": run})
            _save_entry(fn, e)
            changed.append(e["id"])
    if changed:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-r4", "run": run,
                                 "field": "grades.slice_completeness",
                                 "n_changed": len(changed),
                                 "changed": changed}, sort_keys=True) + "\n")
    print("ingest-r4: %d entries upgraded (event seq %d)" % (len(changed), seq) if changed
          else "ingest-r4: nothing to change (idempotent)")




_FAM = [
    (r"^km([A-G])(\d+)_(\d+)-?$", lambda m: "WZW (Kac-Moody) %s%s level %s" % (m.group(1), m.group(2), m.group(3))),
    (r"^finiteGr-(\d+)-(\d+)-(\d+)$", lambda m: "finite-group MTC (Drinfeld-double family) [%s-%s-%s]" % m.groups()),
    (r"^ising(\d+)-?$", lambda m: "Ising family (#%s)" % m.group(1)),
    (r"^qs(\d+)-?$", lambda m: "abelian quantum-subgroup family qs%s" % m.group(1)),
    (r"^qn(\d+)-?$", lambda m: "abelian quantum-subgroup family qn%s" % m.group(1)),
    (r"^lee_yang-?$", lambda m: "Lee-Yang family (GH naming; the unitary member IS Fibonacci)"),
    (r"^trivial$", lambda m: "trivial MTC"),
]


def _family_name(gh_id):
    import re
    for pat, fn in _FAM:
        m = re.match(pat, gh_id)
        if m:
            return fn(m)
    return "GH:" + gh_id


def ingest_families(gh_grades_path):
    """R5 Tier-C family tags from the committed GH one-by-one grades (REPRODUCED rows carry
    matched_ours KB ids): each match becomes a family tag at the FINGERPRINT level (necessary-not-
    sufficient, MS caveat recorded in the schema), with the Kac-common-mode independence flag."""
    doc = json.load(open(gh_grades_path))
    run = _run_pin(gh_grades_path, "R5 family tags from GH fingerprint matches (level: fingerprint-match)")
    seq = _next_seq()
    changed = []
    byfile = {}
    for fn in os.listdir(os.path.join(KB, "objects")):
        e = json.load(open(os.path.join(KB, "objects", fn)))
        byfile[e["id"]] = (fn, e)
    for row in doc["rows"]:
        if row["grade"] != "REPRODUCED_BY_OURS" or not row.get("matched_ours"):
            continue
        tag = {"name": _family_name(row["id"]), "via": "GH:" + row["id"],
               "level": "fingerprint-match", "kac_common_mode": bool(row["kac_common_mode"])}
        for kid in row["matched_ours"]:
            if kid not in byfile:
                continue
            fn, e = byfile[kid]
            fams = e.setdefault("characterization", {}).setdefault("families", [])
            if any(f["via"] == tag["via"] for f in fams):
                continue                                   # idempotent
            fams.append(tag)
            if kid not in changed:
                e.setdefault("history", []).append({"seq": seq, "changed": ["characterization.families"], "run": run})
                changed.append(kid)
            _save_entry(fn, e)
    if changed:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-families", "run": run,
                                 "field": "characterization.families", "n_changed": len(changed),
                                 "changed": sorted(changed)}, sort_keys=True) + "\n")
    print("ingest-families: %d entries tagged (event seq %d)" % (len(changed), seq) if changed
          else "ingest-families: nothing to change (idempotent)")




def _make_twist_matcher():
    """Optional external T-candidate corroboration.

    Exact internally derived phases are compared to admitted rational candidates
    from the source decimals.  Numeric-only rows receive an explicitly legacy
    tolerance grade.  Neither path proves source identity, S equality, or
    categorical equivalence.
    """
    if not os.environ.get("ANYONWIKI_DIR"):
        return None
    import db_anyonwiki as AW
    import verify_db_roundtrip as RT
    import db_roundtrip_julia as RJ
    root = AW.corpus_dir()
    db_fps = {}

    def matcher(ring, tw_exact=None, tw_numeric=None):
        if ring not in db_fps:
            try:
                parsed = AW.parse_ring(
                    os.path.join(root, "data", "FusionRings", ring))
                db_fps[ring] = {
                    "exact": RJ._db_candidate_fps(parsed),
                    "numeric": [RJ._canon(x)
                                for x in RT._db_structures(parsed)],
                    "n_source_rows": parsed.get("n_twist_rows", 0),
                    "n_unadmitted_rows": len(
                        parsed.get("twist_candidate_errors", [])),
                    "source_error": None,
                }
            except Exception as exc:                       # noqa: BLE001
                db_fps[ring] = {
                    "exact": [], "numeric": [],
                    "n_source_rows": 0, "n_unadmitted_rows": 0,
                    "source_error": "%s: %s"
                                    % (type(exc).__name__, exc),
                }
        fps = db_fps[ring]
        if fps["source_error"]:
            return RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
        if fps["n_source_rows"] == 0:
            return RJ.VERIFIED_NO_EXTERNAL_TWIST_DATA
        if not fps["exact"]:
            return RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
        if tw_exact is not None:
            fp = RJ._canon_exact(tw_exact)
            if fp in fps["exact"]:
                return RJ.EXTERNAL_TWIST_CANDIDATE_MATCH
            return (
                RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
                if fps["n_unadmitted_rows"]
                else RJ.EXTERNAL_TWIST_CANDIDATE_MISMATCH)
        fp = RJ._canon(tw_numeric)
        hit = any(len(d) == len(fp) and
                  all(abs(a - b) < RJ.TOL for a, b in zip(fp, d))
                  for d in fps["numeric"])
        if hit:
            return RJ.LEGACY_NUMERIC_TWIST_MATCH
        return (
            RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
            if fps["n_unadmitted_rows"]
            else RJ.LEGACY_NUMERIC_TWIST_MISMATCH)
    return matcher


_ENGINE_PIN = "prototype/jl Project+Manifest"


def ingest_ring_result(result_path, specs_dir):
    """Serialize the native writer across every caller targeting this KB."""
    try:
        import fcntl
    except ImportError as exc:
        raise RuntimeError(
            "native ingest requires a platform file lock for single-writer safety") from exc
    os.makedirs(KB, exist_ok=True)
    lock_path = os.path.join(KB, ".native-ingest.lock")
    with open(lock_path, "a+b") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            return _ingest_ring_result_serialized(result_path, specs_dir)
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _ingest_ring_result_serialized(result_path, specs_dir):
    """The ring_pipeline tail: ONE current ring_result@v2 artifact -> KB. Native artifact consumption (the
    mechanization rule: no log parsing in the production path).  The public path first checks the
    immutable category-contract release boundary and currently stops before any expensive N/F/R or
    classifier replay, planning, or writing because no truthful successor KB category contract is
    released.  Test-only fault injection past that gate freshly replays exact N/F/R and classification
    for the retained candidate scalar SOLVED parent/child adapter.
    Producer gauge,
    slice-completeness, and braided-completeness summaries retain no grade/identity authority here;
    only independently replayable exact fields are promoted. EMPTY artifacts
    remain producer evidence only until a content-bound independent no-completion replay adapter
    exists; this writer must not upgrade producer self-attestation into a NOCAT theorem.
    PLAN-THEN-COMMIT: the change set is computed first; a no-op ingest
    writes NO events (idempotent resume stays noise-free), and when there IS work the intent event
    still precedes every object write (intent-first preserved).  Native callers are serialized by
    ``ingest_ring_result``. Published prefixes are visible to legacy readers before completion, so
    the eventual released writer still needs a repository-wide transaction protocol and an atomic
    completed-manifest/current-view boundary shared with every mutating command and reader."""
    import db_schema
    result_raw, result_document, result_sha256 = _strict_json_bytes(result_path)
    doc = db_schema.validate_ring_result(result_document)
    ring = doc["ring"]
    status = doc["pipeline_status"]
    if status == "EMPTY":
        raise NativeIngestNoIndependentNocatReplay(
            "native EMPTY ingestion is disabled: witness bytes are bound but not "
            "independently replayed")
    if status != "OK":
        print("ingest-ring-result: %s is %s -- nothing to ingest" % (ring, status))
        return
    # This release gate is intentionally before every algebraic preflight.  A
    # writer contract known to be unavailable must reject with zero N/F/R or
    # classifier work and zero writes.  Qualification without writing belongs
    # to a separately named evidence path; public ingest must not compute and
    # discard it before an unconditional no-write disposition.
    _native_category_contract_gate()
    native_specs = _preflight_native_specs(doc, result_path, specs_dir)
    run = {
        "artifact": os.path.basename(result_path),
        "sha256": result_sha256,
        "note": "ring_pipeline single-ring artifact (ring_result@v2)",
    }
    if native_specs is not None:
        run["dependency_artifacts"] = [
            {"file": ref, "sha256": record["sha256"]}
            for ref, record in sorted(native_specs["loaded"].items())
        ]
    objdir = os.path.join(KB, "objects")
    plan = {}                                              # new filename -> entry
    desired = {}                                           # every address reconstructed this run
    changed = []
    if doc.get("pentagon", {}).get("status") == "FULL_DATA":
        # F_PRESENT full-data lane (step 5): an externally supplied, LADDER-VERIFIED (N,F,R)
        # becomes parent+child entries -- provenance f_r_origin=external_verified carries the
        # lane; entry shape stays uniform so spine/grade stations treat it like any slice.
        record = native_specs["children"][(1, 1)]
        row = record["fresh_classifier_row"]
        spec = record["spec"]
        pfn = "SOLVED__%s__1.json" % ring
        cfn = "SOLVED__%s__1__R1.json" % ring
        pay, psha = _payload({
            "rank": len(spec["labels"]), "labels": spec["labels"],
            "unit": spec["unit"], "N": spec["N"], "F": spec["F"], "R": {},
        })
        parent = {
            "schema": "kb-entry@v2", "id": "SOLVED:%s/1" % ring,
            "phase": "debug", "spine_id": None, "gauge_class": None,
            "classification": {
                "type": "pentagon_PROVED", "profile": "fusion_cat@v1",
                "detail": "external full-data lane: fusion rung held inside the "
                          "verified modular ladder",
            },
            "grades": {},
            "window": _window(
                "fusion_cat", "none",
                "Verify.verify_modular full-data ladder via ring_pipeline",
                _ENGINE_PIN, budget_s=doc.get("budget_s")),
            "provenance": {
                "f_r_origin": "external_verified",
                "exact_spec": _native_spec_provenance(record),
            },
            "payload": pay, "payload_sha256": psha,
        }
        parent_new, pe = _plan_native_entry(
            plan, desired, objdir, pfn, parent)
        if parent_new:
            changed.append(parent["id"])

        pay, psha = _payload({
            "rank": len(spec["labels"]), "labels": spec["labels"],
            "unit": spec["unit"], "N": spec["N"], "R": spec["R"],
        })
        child_profile, child_rung = _native_profile_for_verdict(row)
        child = {
            "schema": "kb-entry@v2", "id": "SOLVED:%s/1/R1" % ring,
            "phase": "debug", "spine_id": None, "gauge_class": None,
            "parent_id": pe["id"],
            "parent_payload_sha256": pe["payload_sha256"],
            "classification": _native_classification(row, child_profile),
            "grades": {},
            "window": _window(
                child_rung, "none",
                "Verify.verify_modular full-data ladder via ring_pipeline",
                _ENGINE_PIN, budget_s=doc.get("budget_s")),
            "provenance": {
                "f_r_origin": "external_verified",
                "exact_spec": _native_spec_provenance(record),
            },
            "payload": pay, "payload_sha256": psha,
        }
        derived = {}
        derived.update(CS.explicit_profile_evidence(row))
        if derived:
            child["derived"] = derived
        child_new, _ce = _plan_native_entry(
            plan, desired, objdir, cfn, child)
        if child_new:
            changed.append(child["id"])
    else:
        # 1) SOLVED parents for every certified F-class (planned, not yet written)
        for row in doc["f_classes"]:
            if row["verdict"] != "PROVED":
                continue
            k = row["k"]
            fn = "SOLVED__%s__%s.json" % (ring, k)
            record = native_specs["parents"][k]
            spec = record["spec"]
            detail = "certified by ring_pipeline (rung-0 gate + pentagon + M1)"
            gauge_class, quotient_digest = _native_f_gauge_metadata(doc, k)
            pay, psha = _payload({"rank": len(spec["labels"]), "labels": spec["labels"],
                                  "unit": spec["unit"], "N": spec["N"], "F": spec["F"],
                                  "R": {}})
            entry = {
                "schema": "kb-entry@v2", "id": "SOLVED:%s/%s" % (ring, k), "phase": "debug",
                "spine_id": None, "gauge_class": gauge_class,
                "classification": {"type": "pentagon_PROVED", "profile": "fusion_cat@v1",
                                   "detail": detail},
                "grades": _native_parent_grades(doc, k, result_path),
                "window": _window("fusion_cat", "none",
                                  "Solve.jl (Singular stdfglm + Nemo QQBar) -> certified by "
                                  "Verify.verify_fusion_category", _ENGINE_PIN,
                                  budget_s=doc.get("budget_s")),
                "provenance": {
                    "f_r_origin": "solver",
                    "exact_spec": _native_spec_provenance(record),
                },
                "payload": pay, "payload_sha256": psha,
            }
            if quotient_digest is not None:
                entry["provenance"]["producer_f_quotient_record_sha256"] = \
                    quotient_digest
            is_new, _existing = _plan_native_entry(
                plan, desired, objdir, fn, entry)
            if is_new:
                changed.append(entry["id"])
        # 2) braided children per classified braiding (parents resolved from plan OR disk)
        parents = {}
        for producer_row in doc["braidings"]:
            if (producer_row.get("verdict") not in
                    db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS or
                    "k" not in producer_row):
                # The ring result remains the lossless record for rejected,
                # unresolved, unsupported, and future classifier outcomes.
                # None of those outcomes has authority to mint a category.
                continue
            fk, m = producer_row["f_k"], producer_row["k"]
            pfile = "SOLVED__%s__%s.json" % (ring, fk)
            cfile = "SOLVED__%s__%s__R%s.json" % (ring, fk, m)
            if pfile not in parents:
                pe = desired.get(pfile)
                if pe is None:
                    raise ValueError(
                        "positive braided row has no reconstructed exact F parent")
                pobj = pe["payload"]["object"] if pe.get("schema") == "kb-entry@v2" else pe["object"]
                # v2 parent: its payload hash; v1 (pre-migration) parent: sha of object.F
                # (documented in the v2 schema; the genesis bulk wave normalizes)
                fsha = pe.get("payload_sha256") or \
                    hashlib.sha256(json.dumps(pobj.get("F", {}), sort_keys=True).encode()).hexdigest()
                parents[pfile] = (pe, pobj, fsha)
            pe, pobj, fsha = parents[pfile]
            record = native_specs["children"][(fk, m)]
            row = record["fresh_classifier_row"]
            spec = record["spec"]
            rtab = spec["R"]
            pay, psha = _payload({"rank": pobj["rank"], "labels": pobj["labels"],
                                  "unit": pobj["unit"], "N": pobj["N"], "R": rtab})
            child_profile, child_rung = _native_profile_for_verdict(row)
            entry = {
                "schema": "kb-entry@v2",
                "id": "SOLVED:%s/%s/R%s" % (ring, fk, m), "phase": "debug",
                "spine_id": None, "gauge_class": None,
                "parent_id": pe["id"], "parent_payload_sha256": fsha,
                "classification": _native_classification(row, child_profile),
                "grades": {},
                "window": _window(child_rung, "none",
                                  "Solve.solve_hexagon (Singular over Q(zeta_N)) -> "
                                  "Verify.verify_modular classifier", _ENGINE_PIN,
                                  budget_s=doc.get("budget_s")),
                "provenance": {
                    "f_r_origin": "solver",
                    "exact_spec": _native_spec_provenance(record),
                },
                "payload": pay, "payload_sha256": psha,
            }
            derived = {}
            derived.update(CS.explicit_profile_evidence(row))
            if derived:
                entry["derived"] = derived
            is_new, _existing = _plan_native_entry(
                plan, desired, objdir, cfile, entry)
            if is_new:
                changed.append(entry["id"])

    _commit_native_new_plan(
        run, ring, status, plan, desired, changed)


def ingest_braidings(log_path, outdir):
    """RETIRED TRANSITIONAL BRIDGE (2026-07-21): parses a hexagon sweep LOG -- the pre-JSONL era's
    data carrier.  All forward ingestion goes through ingest_ring_result (native ring_result@v2
    artifacts); this command remains ONLY to replay the archived historical sweeps and warns on
    use.  Original semantics: braided-object CHILD entries per (parent, Rk) -- classification +
    twist from the sweep log, R payload from the emitted spec, parent F referenced by sha256;
    closed-loop grade when ANYONWIKI_DIR is set; idempotent per child."""
    raise NativeIngestCompatibilityOnly(
        "retired braiding-log ingestion is compatibility-only: parsed narration "
        "and separately located R files cannot mint a category child; retain the "
        "archive as proposal evidence and use content-bound exact replay")
    import re
    run = _run_pin(log_path, "braided children from a hexagon sweep (normalized: R + parent-F sha)")
    seq = _next_seq()
    matcher = _make_twist_matcher()
    # INTENT event first (interruption must never produce entries without an event)
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps({"seq": seq, "op": "ingest-braidings.intent", "run": run}, sort_keys=True) + "\n")
    # parse the sweep log
    cur = None
    rows = []                                              # (parent_base, k, type, twist or None)
    for line in open(log_path):
        m = re.match(r"^(solved_\S+)\s+braidings=", line)
        if m:
            cur = m.group(1); continue
        m = re.match(r"\s+R(\d+) -> (\w+)(?:\s+twist_h=\[([^\]]*)\])?", line)
        if m and cur:
            tw = [float(x) for x in m.group(3).split(",")] if m.group(3) else None
            rows.append((cur, int(m.group(1)), m.group(2), tw))
    parents = {}
    n_new = 0
    parents_touched = set()
    for base, k, ty, tw in rows:
        m = re.match(r"solved_(FR_[0-9_]+)_(\d+)$", base)
        if not m:
            continue
        ring, idx = m.groups()
        pid_file = "SOLVED__%s__%s.json" % (ring, idx)
        cid_file = "SOLVED__%s__%s__R%d.json" % (ring, idx, k)
        cpath = os.path.join(KB, "objects", cid_file)
        if os.path.exists(cpath):
            continue                                       # idempotent
        if pid_file not in parents:
            ppath = os.path.join(KB, "objects", pid_file)
            if not os.path.exists(ppath):
                continue
            pe = json.load(open(ppath))
            fsha = hashlib.sha256(json.dumps(pe["object"].get("F", {}), sort_keys=True).encode()).hexdigest()
            parents[pid_file] = (pe, fsha)
        pe, fsha = parents[pid_file]
        rspec_path = os.path.join(outdir, "%s_R%d.json" % (base, k))
        rtab = {}
        if os.path.exists(rspec_path):
            rtab = json.load(open(rspec_path)).get("R", {})
        effective = CS.effective_type(ty)
        classification = {"type": effective}
        if effective != ty:
            classification["detail"] = (
                "retired log bridge asserted %s; current-profile re-verification "
                "is required" % ty)
        entry = {
            "schema": "kb-entry@v1",
            "id": "SOLVED:%s/%s/R%d" % (ring, idx, k),
            "phase": "debug",
            "parent": pe["id"],
            "object": {"rank": pe["object"]["rank"], "labels": pe["object"]["labels"],
                       "unit": pe["object"]["unit"], "N": pe["object"]["N"], "R": rtab},
            "classification": classification,
            "grades": {},
            "provenance": {"f_r_origin": "solver",
                           "source": pe["provenance"].get("source", {}),
                           "engine": {"stack": "Solve.solve_hexagon (Singular over Q(zeta_N)) -> "
                                               "Verify.verify_modular classifier",
                                      "pin": "prototype/jl Project+Manifest"},
                           "parent_payload_sha256": fsha},
        }
        if tw is not None:
            entry["derived"] = {"twist_h": tw}
            if matcher and CS.is_current_modular(effective):
                entry["grades"]["closed_loop"] = matcher(
                    ring, tw_numeric=tw)
        _save_entry(cid_file, entry)
        n_new += 1
        parents_touched.add(pe["id"])
    if n_new:
        with open(EVENTS, "a") as fh:
            fh.write(json.dumps({"seq": seq, "op": "ingest-braidings", "run": run,
                                 "n_changed": n_new, "parents": sorted(parents_touched)},
                                sort_keys=True) + "\n")
    print("ingest-braidings: %d children added under %d parents (event seq %d)"
          % (n_new, len(parents_touched), seq) if n_new else "ingest-braidings: nothing new (idempotent)")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "release-c4-ruleset":
        release_c4_ruleset()
        raise SystemExit(0)
    if len(sys.argv) < 3:
        print("usage: kb_ingest.py r4|families <artifact.json> | braidings <sweep.log> <outdir> | "
              "ring-result <ring_result.json> <specs_dir> | release-c4-ruleset")
        raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "r4":
        ingest_r4(sys.argv[2])
    elif cmd == "families":
        ingest_families(sys.argv[2])
    elif cmd == "braidings":
        ingest_braidings(sys.argv[2], sys.argv[3])
    elif cmd == "ring-result":
        ingest_ring_result(sys.argv[2], sys.argv[3])
    else:
        print("unknown command:", cmd); raise SystemExit(2)
