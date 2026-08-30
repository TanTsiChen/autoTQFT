"""Build and validate generic untrusted Stage-I theory-candidate envelopes.

The envelope content-binds raw proposal bytes and a claim-calibrated
obligation request.  It has proposal authority only: an assertion that one
payload is coordinate-closed is still unverified until the exact profile lane
and independent replay succeed.
"""

import argparse
import hashlib
import json
import os

import jsonschema

import db_schema as DBS
import discovery_claims as CLAIMS


SCHEMA = "theory-candidate@v1"
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "theory_candidate_v1.schema.json")

_EXACT_SPEC_PROFILES = {
    "fusion_category",
    "braided_fusion_category",
}


def _no_duplicate_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key in theory-candidate input")
        out[key] = value
    return out


def _load_json_bytes(raw, label, *, allow_float):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_object,
            parse_float=(
                float if allow_float else
                lambda _value: (
                    (_ for _ in ()).throw(
                        ValueError(
                            "%s contains a floating-point JSON value" %
                            label)))),
            parse_constant=lambda _value: (
                (_ for _ in ()).throw(
                    ValueError(
                        "%s contains a non-finite JSON value" % label))),
        )
    except json.JSONDecodeError as exc:
        raise ValueError("%s is not valid JSON" % label) from exc


def _reject_floats(value):
    if isinstance(value, float):
        raise ValueError("theory-candidate envelope contains a floating value")
    if isinstance(value, list):
        for item in value:
            _reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _candidate_record_id(body):
    digest = hashlib.sha256(
        b"autoTQFT\0theory-candidate@v1\0" +
        _canonical_bytes(body)).hexdigest()
    return "theory-candidate-sha256:" + digest


def _payload_path(root, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("candidate payload path is not a safe relative path")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root_real, resolved]) != root_real or
            direct != resolved):
        raise ValueError("candidate payload path escapes or uses a symlink")
    if not os.path.isfile(resolved):
        raise ValueError("candidate payload file is absent")
    return resolved


def payload_path(root, relative):
    """Resolve one candidate payload without escaping its frozen root."""
    return _payload_path(root, relative)


def _validate_payload(payload, requested_claim, root):
    path = _payload_path(root, payload["file"])
    raw = open(path, "rb").read()
    if len(raw) != payload["byte_length"]:
        raise ValueError("candidate payload byte length is stale")
    if hashlib.sha256(raw).hexdigest() != payload["sha256"]:
        raise ValueError("candidate payload digest is stale")

    kind = payload["kind"]
    assertion = payload["object_coordinate_closure_assertion"]
    media_type = payload["media_type"]
    payload_schema = payload["payload_schema"]
    presentation_profile = requested_claim["presentation_profile"]
    blocking_profile = requested_claim["blocking_profile"]

    if kind == "claimed_exact_presentation":
        if (
                media_type != "application/json" or
                payload_schema != DBS.SPEC_V3 or
                assertion != "claimed_for_blocking_profile_unverified" or
                blocking_profile not in _EXACT_SPEC_PROFILES):
            raise ValueError(
                "claimed exact presentation has incompatible metadata")
        document = _load_json_bytes(
            raw, "claimed exact candidate payload", allow_float=False)
        DBS.validate_spec_v3(document)
        if (
                document["indexing"] != presentation_profile or
                document["unrecognised"]):
            raise ValueError(
                "claimed exact presentation has stale indexing or unresolved values")
        return raw

    if assertion != "not_claimed":
        raise ValueError(
            "only a claimed exact presentation may assert coordinate closure")
    if kind == "partial_exact_constraints":
        if media_type != "application/json":
            raise ValueError("partial exact constraints must be JSON")
        document = _load_json_bytes(
            raw, "partial exact candidate payload", allow_float=False)
        if document.get("schema") != payload_schema:
            raise ValueError("partial exact payload schema binding is stale")
        if payload_schema == DBS.SPEC_V3:
            DBS.validate_spec_v3(document)
            if document["indexing"] != presentation_profile:
                raise ValueError(
                    "partial exact presentation indexing is stale")
        return raw
    if kind == "structured_ansatz":
        if media_type != "application/json":
            raise ValueError("structured ansatz must be JSON")
        document = _load_json_bytes(
            raw, "structured ansatz payload", allow_float=False)
        if (
                not isinstance(document, dict) or
                document.get("schema") != payload_schema):
            raise ValueError("structured ansatz schema binding is stale")
        return raw
    if kind == "generator_program":
        if media_type != "text/plain":
            raise ValueError("generator program must be UTF-8 text")
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("generator program is not UTF-8") from exc
        return raw
    if kind == "heuristic_candidate":
        if media_type == "application/json":
            document = _load_json_bytes(
                raw, "heuristic candidate payload", allow_float=True)
            if (
                    isinstance(document, dict) and
                    "schema" in document and
                    document["schema"] != payload_schema):
                raise ValueError("heuristic payload schema binding is stale")
        else:
            try:
                raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError("heuristic text payload is not UTF-8") from exc
        return raw
    raise ValueError("unsupported theory-candidate payload kind")


def build_envelope(
        root, payload_file, payload_kind, media_type, payload_schema,
        coordinate_lane, producer_kind, producer_ruleset,
        presentation_profile, blocking_profile, blocking_claims,
        optional_enrichment_profiles=(), *,
        registry_path=CLAIMS.DEFAULT_REGISTRY):
    path = _payload_path(root, payload_file)
    raw = open(path, "rb").read()
    plan = CLAIMS.compile_plan(
        presentation_profile,
        blocking_profile,
        blocking_claims,
        optional_enrichment_profiles,
        registry_path=registry_path)
    body = {
        "authority": AUTHORITY,
        "origin": {
            "coordinate_lane": coordinate_lane,
            "producer_kind": producer_kind,
            "producer_ruleset": producer_ruleset,
        },
        "payload": {
            "kind": payload_kind,
            "file": payload_file,
            "media_type": media_type,
            "payload_schema": payload_schema,
            "byte_length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "object_coordinate_closure_assertion": (
                "claimed_for_blocking_profile_unverified"
                if payload_kind == "claimed_exact_presentation" else
                "not_claimed"),
        },
        "requested_claim": {
            "presentation_profile": plan["presentation_profile"],
            "blocking_profile": plan["blocking_profile"],
            "blocking_claims": plan["blocking_claims"],
            "optional_enrichment_profiles":
                plan["optional_enrichment_profiles"],
        },
    }
    envelope = {
        "schema": SCHEMA,
        "candidate_record_id": _candidate_record_id(body),
        "body": body,
    }
    validate_envelope(
        envelope, root=root, registry_path=registry_path)
    return envelope


def validate_envelope(
        envelope, *, root, registry_path=CLAIMS.DEFAULT_REGISTRY):
    _reject_floats(envelope)
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator(schema).validate(envelope)
    body = envelope["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("theory-candidate authority changed")
    if envelope["candidate_record_id"] != _candidate_record_id(body):
        raise ValueError("theory-candidate record identity is stale")
    requested = body["requested_claim"]
    plan = CLAIMS.compile_plan(
        requested["presentation_profile"],
        requested["blocking_profile"],
        requested["blocking_claims"],
        requested["optional_enrichment_profiles"],
        registry_path=registry_path)
    expected_request = {
        "presentation_profile": plan["presentation_profile"],
        "blocking_profile": plan["blocking_profile"],
        "blocking_claims": plan["blocking_claims"],
        "optional_enrichment_profiles":
            plan["optional_enrichment_profiles"],
    }
    if requested != expected_request:
        raise ValueError("theory-candidate claim request is noncanonical")
    _validate_payload(body["payload"], requested, root)
    return envelope


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="build or validate an untrusted theory-candidate envelope")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("root")
    build.add_argument("payload_file")
    build.add_argument("payload_kind")
    build.add_argument("media_type")
    build.add_argument("payload_schema")
    build.add_argument("coordinate_lane")
    build.add_argument("producer_kind")
    build.add_argument("producer_ruleset")
    build.add_argument("presentation_profile")
    build.add_argument("blocking_profile")
    build.add_argument("--claim", action="append", dest="claims", required=True)
    build.add_argument("--optional-profile", action="append", default=[])
    build.add_argument("--registry", default=CLAIMS.DEFAULT_REGISTRY)
    check = sub.add_parser("validate")
    check.add_argument("envelope")
    check.add_argument("--root", required=True)
    check.add_argument("--registry", default=CLAIMS.DEFAULT_REGISTRY)
    args = parser.parse_args(argv)

    if args.command == "build":
        envelope = build_envelope(
            args.root,
            args.payload_file,
            args.payload_kind,
            args.media_type,
            args.payload_schema,
            args.coordinate_lane,
            args.producer_kind,
            args.producer_ruleset,
            args.presentation_profile,
            args.blocking_profile,
            args.claims,
            args.optional_profile,
            registry_path=args.registry)
        print(json.dumps(envelope, indent=1, sort_keys=True))
        return 0
    document = _load_json_bytes(
        open(args.envelope, "rb").read(),
        "theory-candidate envelope", allow_float=False)
    validate_envelope(
        document, root=args.root, registry_path=args.registry)
    print(
        "theory candidate: %s (%s)" %
        (
            document["candidate_record_id"],
            document["body"]["payload"]["kind"],
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
