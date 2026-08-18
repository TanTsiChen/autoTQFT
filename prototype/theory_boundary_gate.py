"""Exact phase gates over the theory boundary and truncation registry.

The registry describes repository-wide scientific windows, capability gaps,
proposal controls, exact route switches, operational stops, and diagnostic
scope. This module turns that registry into a deterministic phase
disposition. It does not allow a launch manifest to omit a difficult entry or
to silently inherit a default when the registry changes.

Blind product generation remains source-union blind. An open diagnostic scope
may therefore be deferred to post-product validation, but it has no product
authority. Every other open non-retired entry blocks blind product generation.
Every open non-retired entry blocks genesis release.

The v1 all-entry surface below is retained as a historical validator.  New
claim-scoped structural candidates are built through
``theory_boundary_claim_applicability_candidate``.  Until typed subject
schemas and deterministic scope compilers are frozen, they bind only
caller-declared roots and their registry-relative closure and remain
unconditionally non-launch-ready.  They never infer relevance from paths,
names, semantic classes, or learned routing.

Neither surface substitutes for the entry-specific theorem, campaign, replay,
or human rule-evolution evidence required to change an ``open_gap`` status.
"""

import argparse
import hashlib
import json
import os

import jsonschema


SCHEMA = "theory-boundary-disposition@v1"
REGISTRY_SCHEMA = "theory-boundary-registry@v1"
PHASES = ("blind_product_generation", "genesis_release")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(_HERE, "theory_boundary_registry.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "theory_boundary_disposition_v1.schema.json")

_ACTIVE_DISPOSITIONS = {
    "scientific_window": "BOUND_VERSIONED_WINDOW",
    "capability_boundary": "ENFORCED_COMPLETE_OR_FAIL_CLOSED",
    "proposer_control": "EXACT_FALLBACK_OR_UNRESOLVED",
    "lossless_route_switch": "LOSSLESS_EXACT_ROUTE",
    "theorem_bound": "THEOREM_HYPOTHESES_BOUND",
    "operational_stop": "DISABLED_OR_ZERO_RESIDUAL_BEFORE_CLOSURE",
    "diagnostic_scope": "EXCLUDED_FROM_BLIND_PRODUCT_AUTHORITY",
    "representation_shape": "COMPLETE_OBJECT_ENCODING",
}


def _no_duplicate_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key in theory boundary input")
        out[key] = value
    return out


def _load_exact_json_bytes(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_object,
            parse_float=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError("%s contains a floating-point JSON value" % label))),
            parse_constant=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError("%s contains a non-finite JSON value" % label))),
        )
    except json.JSONDecodeError as exc:
        raise ValueError("%s is not valid JSON" % label) from exc


def _reject_floats(value):
    if isinstance(value, float):
        raise ValueError(
            "theory boundary disposition contains a floating-point value")
    if isinstance(value, list):
        for item in value:
            _reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)


def load_registry(path=DEFAULT_REGISTRY):
    raw = open(path, "rb").read()
    registry = _load_exact_json_bytes(raw, "theory boundary registry")
    if not isinstance(registry, dict) or registry.get("schema") != REGISTRY_SCHEMA:
        raise ValueError("unsupported theory boundary registry")
    entries = registry.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("theory boundary registry has no entries")
    ids = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("theory boundary registry entry is not an object")
        if entry.get("status") not in ("active", "open_gap", "retired"):
            raise ValueError("theory boundary registry entry has invalid status")
        if entry.get("semantic_class") not in (
                set(_ACTIVE_DISPOSITIONS) | {"retired_semantic_truncation"}):
            raise ValueError(
                "theory boundary registry entry has invalid semantic class")
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id:
            raise ValueError("theory boundary registry entry has invalid ID")
        if entry["status"] == "retired":
            if entry["semantic_class"] != "retired_semantic_truncation":
                raise ValueError("retired boundary has a non-retired class")
        elif entry["semantic_class"] == "retired_semantic_truncation":
            raise ValueError("active boundary has the retired class")
        ids.append(entry_id)
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate theory boundary registry entry ID")
    return registry, raw


def _entry_disposition(entry, phase):
    status = entry["status"]
    semantic_class = entry["semantic_class"]
    if status == "retired":
        raise ValueError("retired entries do not receive phase dispositions")
    if status == "open_gap":
        if (phase == "blind_product_generation" and
                semantic_class == "diagnostic_scope"):
            return (
                "DEFERRED_TO_POST_PRODUCT_VALIDATION_NO_PRODUCT_AUTHORITY",
                False,
            )
        return "BLOCKS_PHASE_UNRESOLVED_GAP", True
    return _ACTIVE_DISPOSITIONS[semantic_class], False


def build_disposition(phase, registry_path=DEFAULT_REGISTRY):
    if phase not in PHASES:
        raise ValueError("unsupported theory boundary phase")
    registry, raw = load_registry(registry_path)
    rows = []
    for entry in sorted(registry["entries"], key=lambda row: row["id"]):
        if entry["status"] == "retired":
            continue
        disposition, blocks = _entry_disposition(entry, phase)
        rows.append({
            "id": entry["id"],
            "semantic_class": entry["semantic_class"],
            "registry_status": entry["status"],
            "disposition": disposition,
            "blocks_phase": blocks,
        })
    blockers = sorted(row["id"] for row in rows if row["blocks_phase"])
    return {
        "schema": SCHEMA,
        "phase": phase,
        "registry": {
            "schema": registry["schema"],
            "file_sha256": hashlib.sha256(raw).hexdigest(),
            "entry_count": len(registry["entries"]),
            "nonretired_entry_count": len(rows),
        },
        "entries": rows,
        "blockers": blockers,
        "ready": not blockers,
    }


def validate_disposition(
        document, registry_path=DEFAULT_REGISTRY, *, require_ready=False):
    _reject_floats(document)
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    expected = build_disposition(document["phase"], registry_path)
    if document != expected:
        raise ValueError(
            "theory boundary disposition is stale, incomplete, or mutated")
    if require_ready and not document["ready"]:
        raise ValueError(
            "theory boundary phase has unresolved blockers: %s" %
            ", ".join(document["blockers"]))
    return document


def build_claim_scoped_disposition(
        phase, claim_manifest, registry_path=DEFAULT_REGISTRY):
    """Build the fail-closed structural successor diagnostic."""
    import theory_boundary_claim_applicability_candidate as candidate

    return candidate.build_phase_applicability(
        phase, claim_manifest, registry_path)


def validate_claim_scoped_disposition(
        document, registry_path=DEFAULT_REGISTRY, *, require_ready=False):
    """Replay the structural candidate without changing v1 compatibility."""
    import theory_boundary_claim_applicability_candidate as candidate

    return candidate.validate_phase_applicability(
        document, registry_path, require_ready=require_ready)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="build or validate an exact theory-boundary phase disposition")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("phase", choices=PHASES)
    build.add_argument("--registry", default=DEFAULT_REGISTRY)
    check = sub.add_parser("validate")
    check.add_argument("document")
    check.add_argument("--registry", default=DEFAULT_REGISTRY)
    check.add_argument("--require-ready", action="store_true")
    claim_build = sub.add_parser("build-claim-candidate")
    claim_build.add_argument("phase", choices=PHASES)
    claim_build.add_argument("claim_manifest")
    claim_build.add_argument("--registry", default=DEFAULT_REGISTRY)
    claim_check = sub.add_parser("validate-claim-candidate")
    claim_check.add_argument("document")
    claim_check.add_argument("--registry", default=DEFAULT_REGISTRY)
    claim_check.add_argument("--require-ready", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "build":
        print(json.dumps(
            build_disposition(args.phase, args.registry),
            indent=1, sort_keys=True))
        return 0
    if args.command == "build-claim-candidate":
        manifest_raw = open(args.claim_manifest, "rb").read()
        manifest = _load_exact_json_bytes(
            manifest_raw, "theory boundary claim manifest")
        print(json.dumps(
            build_claim_scoped_disposition(
                args.phase, manifest, args.registry),
            indent=1, sort_keys=True))
        return 0

    raw = open(args.document, "rb").read()
    document = _load_exact_json_bytes(raw, "theory boundary disposition")
    if args.command == "validate-claim-candidate":
        validate_claim_scoped_disposition(
            document, args.registry, require_ready=args.require_ready)
        body = document["body"]
        print(
            "theory boundary structural declaration: %s "
            "(%d selected entries, %d blockers)" %
            (
                body["phase"],
                len(body["entries"]),
                len(body["blockers"]),
            ))
        return 0
    else:
        validate_disposition(
            document, args.registry, require_ready=args.require_ready)
    print(
        "theory boundary disposition: %s (%d entries, %d blockers)" %
        (
            document["phase"],
            len(document["entries"]),
            len(document["blockers"]),
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
