"""Read-only producer-envelope and unavailable debug-KB write boundaries.

The closed C4 registry activation and S2/R4/family-grade publishers remain at
their producing source, not in current execution. Original objects, events,
grades, payload readers and validity folds are unchanged. Native ring-result
and braiding-log intake cannot mint categories; complete verification and
retained evidence use the public theory stages.
"""
import hashlib
import json
import math
import os
import stat
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
EVENTS = os.path.join(KB, "events.jsonl")

# The read-only boundary must agree with the released registry's
# `current` (the registry is part of the KB canon -- a missing registry is a hard error, and a
# drifted one means code and canon disagree about the guarantee vocabulary: fail loudly).
RULESET = "autotqft-rules@0.2"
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


def ingest_ring_result(result_path, specs_dir):
    """Validate the producer envelope, then refuse unavailable KB authority.

    The released debug vocabulary predates the six-tag classifier and
    ``pentagon_PROVED`` parent type; its ``umtc-v1`` payload cannot type every
    F-only or braided/nonmodular category truthfully.  No native writer is
    implemented here.  Complete verification and retained evidence belong to
    the public theory stages, not a gate-bypassed candidate KB transaction.
    ``specs_dir`` is retained for the existing caller; no spec is opened.
    """
    import db_schema
    _raw, result_document, _digest = _strict_json_bytes(result_path)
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
    _registry_current()
    raise NativeIngestCategoryContractNotWritable(
        "native scalar category minting is disabled until an append-only "
        "six-tag/pentagon ruleset and truthful profile-typed payload/current-"
        "view contract are released")


def ingest_braidings(log_path, outdir):
    """Refuse the retired log bridge without reading or writing an artifact."""
    raise NativeIngestCompatibilityOnly(
        "retired braiding-log ingestion is compatibility-only: parsed narration "
        "and separately located R files cannot mint a category child; retain the "
        "archive as proposal evidence and use content-bound exact replay")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "ring-result":
        ingest_ring_result(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "braidings":
        ingest_braidings(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(
            "usage: kb_ingest.py ring-result <ring_result.json> <specs_dir> | "
            "braidings <sweep.log> <outdir>; neither route can write categories")
