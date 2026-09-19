"""Append-only evidence-validity events for the debug knowledge base.

Historical KB objects are immutable assertions.  When later exact evidence
invalidates an assertion's evidence path, current consumers must derive that
state from this registry instead of editing or deleting the old object.

The only writer currently exposed is the narrow NOCAT-counterexample command:
it binds the historical object's payload to a same-ring exact positive witness
and its family-specific verifier before appending one deterministic event.
Repeating the command is idempotent.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess

from autotqft.evidence import category_contract as db_schema
import fusion_realization

SCHEMA = "kb-evidence-validity-event@v1"
STATUS = {"UNDER_REVIEW", "INVALIDATED", "VALID"}
SHA256 = re.compile(r"^[0-9a-f]{64}$")
EVENT_ID = re.compile(r"^EV-[0-9a-f]{24}$")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
KB = os.environ.get("KB_DIR", os.path.join(REPO, "kb"))
EVENTS_NAME = "validity_events.jsonl"


def _canonical_bytes(doc):
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


def _loads_json_no_duplicates(text):
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(
                    "duplicate JSON key in evidence-validity registry")
            result[key] = value
        return result

    return json.loads(text, object_pairs_hook=object_pairs)


def _event_digest(body):
    """Full digest used before the released v1 display-prefix truncation.

    Tests replace this private primitive to make the collision path
    deterministic.  The v1 format remains historical pending ADR 0023.
    """
    return hashlib.sha256(_canonical_bytes(body)).hexdigest()


def _event_id(body):
    return "EV-" + _event_digest(body)[:24]


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _payload_sha(obj):
    payload = {"object_schema": "umtc-v1", "object": obj}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _safe_repo_path(path, repo=REPO):
    real = os.path.realpath(path)
    root = os.path.realpath(repo)
    try:
        inside = os.path.commonpath([root, real]) == root
    except ValueError:
        inside = False
    if not inside or not os.path.isfile(real):
        raise ValueError("validity evidence must be a file inside the repository")
    return os.path.relpath(real, root).replace(os.sep, "/")


def _validate_event(event, expected_seq=None, repo=REPO):
    required = {
        "schema", "seq", "event_id", "subject_id",
        "subject_payload_sha256", "evidence_validity", "reason_code",
        "evidence",
    }
    if set(event) != required or event.get("schema") != SCHEMA:
        raise ValueError("invalid evidence-validity event shape or schema")
    seq = event["seq"]
    if (not isinstance(seq, int) or isinstance(seq, bool) or seq <= 0 or
            (expected_seq is not None and seq != expected_seq)):
        raise ValueError("evidence-validity event sequence is not contiguous")
    if (not isinstance(event["event_id"], str) or
            not EVENT_ID.fullmatch(event["event_id"]) or
            not isinstance(event["subject_id"], str) or
            not event["subject_id"] or
            not SHA256.fullmatch(str(event["subject_payload_sha256"])) or
            event["evidence_validity"] not in STATUS or
            not isinstance(event["reason_code"], str) or
            not event["reason_code"]):
        raise ValueError("invalid evidence-validity event identity or status")
    evidence = event["evidence"]
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("evidence-validity event requires bound evidence")
    for ref in evidence:
        if set(ref) != {"path", "sha256", "profile", "outcome"}:
            raise ValueError("invalid evidence reference shape")
        if (not isinstance(ref["path"], str) or
                os.path.isabs(ref["path"]) or ".." in ref["path"].split("/") or
                not SHA256.fullmatch(str(ref["sha256"])) or
                not isinstance(ref["profile"], str) or not ref["profile"] or
                not isinstance(ref["outcome"], str) or not ref["outcome"]):
            raise ValueError("invalid evidence reference")
        path = os.path.join(repo, *ref["path"].split("/"))
        if not os.path.isfile(path) or _sha256_file(path) != ref["sha256"]:
            raise ValueError("validity evidence is missing or has changed")
    body = dict(event)
    event_id = body.pop("event_id")
    expected_id = _event_id(body)
    if event_id != expected_id:
        raise ValueError("evidence-validity event ID does not bind its content")
    return event


def load_events(kb=KB, repo=REPO):
    path = os.path.join(kb, EVENTS_NAME)
    if not os.path.exists(path):
        return []
    rows = []
    bodies_by_id = {}
    for line_number, line in enumerate(open(path), start=1):
        if not line.strip():
            raise ValueError("blank line in append-only evidence-validity registry")
        event = _validate_event(
            _loads_json_no_duplicates(line),
            expected_seq=line_number,
            repo=repo)
        body = dict(event)
        event_id = body.pop("event_id")
        canonical_body = _canonical_bytes(body)
        previous = bodies_by_id.setdefault(event_id, canonical_body)
        if previous != canonical_body:
            raise ValueError(
                "one evidence-validity event ID has multiple canonical bodies")
        rows.append(event)
    return rows


def current_validity(kb=KB, repo=REPO):
    """Fold the registry by exact subject payload.

    A subject ID appearing with two payload identities is an integrity error,
    not a status choice.
    """
    by_subject = {}
    payloads = {}
    for event in load_events(kb=kb, repo=repo):
        sid = event["subject_id"]
        payload = event["subject_payload_sha256"]
        previous = payloads.setdefault(sid, payload)
        if previous != payload:
            raise ValueError("one validity subject has multiple payload identities")
        by_subject[sid] = event
    return by_subject


def status_for_entry(entry, kb=KB, repo=REPO, folded=None):
    """Return only explicit evidence-path state.

    Absence is ``NOT_ESTABLISHED``.  It is never an implicit validity
    baseline, category proof, claim admission or current-product decision.
    Released Atlas claim state may start from an explicit admission receipt;
    this legacy KB registry has no such generic baseline.
    """
    folded = current_validity(kb=kb, repo=repo) if folded is None else folded
    event = folded.get(entry["id"])
    if event is None:
        return "NOT_ESTABLISHED"
    if event["subject_payload_sha256"] != entry.get("payload_sha256"):
        raise ValueError("validity event payload does not match the KB entry")
    return event["evidence_validity"]


def historical_nocat_disposition(entry, kb=KB, repo=REPO, folded=None):
    """Typed recertification disposition for the frozen historical NOCAT set.

    This helper cannot be used for a positive category, generic legacy row or
    product selector.  The six explicit exact counterexample events remain
    ``INVALIDATED``; a historical assertion with no evidence event is
    ``UNDER_REVIEW`` until content replay/remint.  An explicit future event is
    returned unchanged.
    """
    if (entry.get("classification") or {}).get("type") != \
            "no_categorification":
        raise ValueError("historical NOCAT disposition requires a NOCAT row")
    status = status_for_entry(entry, kb=kb, repo=repo, folded=folded)
    return "UNDER_REVIEW" if status == "NOT_ESTABLISHED" else status


def _verify_fusion_counterexample(path):
    env = dict(os.environ)
    julia = env.get("JULIA_BIN", "julia")
    project = env.get(
        "JULIA_VERIFY_PROJECT", os.path.join(REPO, "prototype", "jl"))
    script = (
        'include(joinpath(ARGS[1],"src","Verify.jl")); '
        'using .Verify; '
        'v=Verify.verify_fusion_category(ARGS[2]); '
        'println(v[1]); '
        'v[1] == :PROVED || exit(3)'
    )
    run = subprocess.run(
        [julia, "--project=" + project, "-e", script, project, path],
        env=env, capture_output=True, text=True)
    if run.returncode != 0 or run.stdout.strip().splitlines()[-1:] != ["PROVED"]:
        detail = (run.stderr or run.stdout).strip().splitlines()
        raise RuntimeError(
            "exact fusion-category verifier did not prove the counterexample: " +
            (detail[-1] if detail else "no verifier output"))


def _load_positive_counterexample(path):
    """Load and shape-check one supported positive evidence type."""
    doc = json.load(open(path))
    evidence_schema = doc.get("schema")
    if evidence_schema in (db_schema.SPEC_V1, db_schema.SPEC_V3):
        db_schema.validate_scalar_spec(doc)
        return doc
    if evidence_schema == db_schema.FUSION_CATEGORY_REALIZATION_V1:
        db_schema.validate_fusion_realization(doc)
        return doc
    raise ValueError("unsupported positive counterexample evidence schema")


def invalidate_nocat(
        ring, evidence_path, reason_code="exact_fusion_category_counterexample",
        kb=KB, repo=REPO, verify_counterexample=_verify_fusion_counterexample,
        verify_realization=fusion_realization.verify_realization):
    """Append an exact positive-counterexample invalidation for one historical NOCAT."""
    subject_id = "NOCAT:" + ring
    object_path = os.path.join(kb, "objects", "NOCAT__%s.json" % ring)
    if not os.path.isfile(object_path):
        raise ValueError("historical NOCAT object does not exist")
    entry = json.load(open(object_path))
    if (entry.get("id") != subject_id or
            entry.get("classification", {}).get("type") != "no_categorification"):
        raise ValueError("target is not the expected historical NOCAT object")
    relative_evidence = _safe_repo_path(evidence_path, repo=repo)
    counterexample = _load_positive_counterexample(evidence_path)
    if counterexample["ring"] != ring:
        raise ValueError("counterexample ring does not match the NOCAT target")
    counterexample_n = {
        "rank": len(counterexample["labels"]),
        "labels": counterexample["labels"],
        "unit": counterexample["unit"],
        "N": sorted(counterexample["N"]),
    }
    historical = entry["payload"]["object"]
    historical_n = {
        "rank": historical["rank"], "labels": historical["labels"],
        "unit": historical["unit"], "N": sorted(historical["N"]),
    }
    if counterexample_n != historical_n:
        raise ValueError("counterexample fusion tensor differs from the NOCAT target")
    if _payload_sha(historical) != entry.get("payload_sha256"):
        raise ValueError("historical NOCAT payload hash is inconsistent")
    if counterexample["schema"] in (db_schema.SPEC_V1, db_schema.SPEC_V3):
        verify_counterexample(os.path.realpath(evidence_path))
        profile, outcome = "fusion_category@v1", "PROVED"
    else:
        result = verify_realization(os.path.realpath(evidence_path))
        if (result.get("outcome") != "PROVED" or
                result.get("profile") != "fusion_category@v1"):
            raise RuntimeError(
                "constructive fusion-category verifier did not prove the "
                "counterexample")
        profile, outcome = result["profile"], result["outcome"]
    evidence = [{
        "path": relative_evidence,
        "sha256": _sha256_file(evidence_path),
        "profile": profile,
        "outcome": outcome,
    }]
    existing_events = load_events(kb=kb, repo=repo)
    prior = {}
    payloads = {}
    for previous in existing_events:
        previous_subject = previous["subject_id"]
        previous_payload = previous["subject_payload_sha256"]
        known_payload = payloads.setdefault(
            previous_subject, previous_payload)
        if known_payload != previous_payload:
            raise ValueError(
                "one validity subject has multiple payload identities")
        prior[previous_subject] = previous
    if subject_id in prior:
        previous = prior[subject_id]
        if (previous["subject_payload_sha256"] == entry["payload_sha256"] and
                previous["evidence_validity"] == "INVALIDATED" and
                previous["reason_code"] == reason_code and
                previous["evidence"] == evidence):
            print("kb-validity: identical invalidation already present")
            return previous
        raise ValueError("subject already has a different current validity event")
    seq = len(existing_events) + 1
    event = {
        "schema": SCHEMA,
        "seq": seq,
        "subject_id": subject_id,
        "subject_payload_sha256": entry["payload_sha256"],
        "evidence_validity": "INVALIDATED",
        "reason_code": reason_code,
        "evidence": evidence,
    }
    event["event_id"] = _event_id(event)
    _validate_event(event, expected_seq=seq, repo=repo)
    incoming_body = dict(event)
    incoming_id = incoming_body.pop("event_id")
    for previous in existing_events:
        if previous["event_id"] != incoming_id:
            continue
        previous_body = dict(previous)
        previous_body.pop("event_id")
        if _canonical_bytes(previous_body) != _canonical_bytes(incoming_body):
            raise ValueError(
                "evidence-validity event short-ID collision; append refused")
    os.makedirs(kb, exist_ok=True)
    with open(os.path.join(kb, EVENTS_NAME), "a") as fh:
        fh.write(json.dumps(event, sort_keys=True) + "\n")
    print("kb-validity: appended %s for %s" % (event["event_id"], subject_id))
    return event


def main():
    ap = argparse.ArgumentParser(description="append-only KB evidence-validity writer")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("invalidate-nocat")
    p.add_argument("ring")
    p.add_argument("--evidence", required=True)
    p.add_argument(
        "--reason", default="exact_fusion_category_counterexample")
    sub.add_parser("validate")
    args = ap.parse_args()
    if args.command == "invalidate-nocat":
        invalidate_nocat(args.ring, args.evidence, args.reason)
    else:
        rows = load_events()
        print("kb-validity: %d append-only event(s) valid" % len(rows))


if __name__ == "__main__":
    main()
