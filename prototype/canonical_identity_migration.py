"""Closed-world inventory and plan validation for ADR 0023 migration.

The historical debug KB cannot be upgraded by extending an ``SP-`` or ``EV-``
prefix.  Spine key preimages were not retained, N-row order entered the old
hash, and historical R spines include a superseded joint-gauge rule.  This
module therefore inventories every identity-bearing object and reference, then
requires an item-by-item disposition.

It is proposal-only.  It neither assigns dispositions nor writes ``kb/``.
Passing its genesis mode is a necessary item-accounting condition, not proof
that a remint, equivalence replay, or cited migration evidence is scientifically
sufficient.
"""

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess

import canonical_identity as CI
import kb_identity_v2 as K2


INVENTORY_SCHEMA = "canonical-identity-migration-inventory@v1"
PLAN_SCHEMA = "canonical-identity-migration-plan@v1"
INVENTORY_DOMAIN = "autotqft.canonical-identity-migration-inventory@v1"
PLAN_DOMAIN = "autotqft.canonical-identity-migration-plan@v1"
ITEM_DOMAIN = "autotqft.canonical-identity-migration-item@v1"
TARGET_PROTOCOL = "canonical-identity@v1"

OLD_SPINE = re.compile(r"^SP-[0-9a-f]{16}$")
OLD_EVENT = re.compile(r"^EV-[0-9a-f]{24}$")
OLD_TOKEN_BYTES = re.compile(
    rb"(?:SP-[0-9a-f]{16}|EV-[0-9a-f]{24})")
FULL_SPINE = re.compile(r"^SP2-sha256-[0-9a-f]{64}$")
FULL_EVENT = re.compile(r"^EV2-sha256-[0-9a-f]{64}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")

DISPOSITIONS = {
    "reminted_current",
    "exactly_migrated_current",
    "regenerated_reference",
    "invalidated_history_only",
    "retained_history_only",
    "retired_test_fixture",
    "unresolved",
}
CURRENT_ROLES = {
    "canonical_scientific_record",
    "canonical_scientific_reference",
    "campaign_scientific_reference",
    "diagnostic_scientific_reference",
}


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _strict_json(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return CI.loads_exact_json(text)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not strict exact JSON: %s" % (
            label, exc)) from exc


def _legacy_json(raw, label):
    """Read a historical source without normalizing its numeric vocabulary."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc

    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key in %s" % label)
            result[key] = value
        return result

    return json.loads(
        text,
        object_pairs_hook=object_pairs,
        parse_constant=lambda value: (
            (_ for _ in ()).throw(
                ValueError("non-finite JSON value %s in %s" % (
                    value, label)))),
    )


def _repository_files(repo):
    run = subprocess.run(
        ["git", "-C", repo, "ls-files", "-co", "--exclude-standard", "-z"],
        capture_output=True, check=True)
    paths = []
    for raw in run.stdout.split(b"\0"):
        if not raw:
            continue
        path = raw.decode("utf-8")
        absolute = os.path.join(repo, *path.split("/"))
        if os.path.isfile(absolute):
            paths.append(path)
    return sorted(set(paths))


def _safe_relative_path(path):
    return (
        isinstance(path, str) and
        path and
        not os.path.isabs(path) and
        ".." not in path.split("/") and
        "\x00" not in path
    )


def _make_item(kind, path, locator, legacy_id, role, context):
    item = {
        "kind": kind,
        "path": path,
        "locator": locator,
        "legacy_id": legacy_id,
        "release_role": role,
        "context": context,
    }
    identity = CI.mint_identity(ITEM_DOMAIN, "MI", item)
    return {
        "item_id": identity["id"],
        **item,
    }


def _old_tokens(raw):
    return [
        match.group(0).decode("ascii")
        for match in OLD_TOKEN_BYTES.finditer(raw)
    ]


def _json_file(repo, path):
    raw = open(os.path.join(repo, *path.split("/")), "rb").read()
    return _legacy_json(raw, path), raw


def _spine_items(repo, path):
    document, raw = _json_file(repo, path)
    legacy_id = document.get("spine_id")
    filename_id = os.path.basename(path)[:-5]
    if (
            document.get("schema") != "spine@v1" or
            not OLD_SPINE.fullmatch(str(legacy_id)) or
            filename_id != legacy_id):
        raise ValueError("%s is not a self-addressed spine@v1" % path)
    context = {
        "level": document.get("level"),
        "ring": document.get("ring"),
    }
    items = [
        _make_item(
            "spine_record", path, "/spine_id", legacy_id,
            "canonical_scientific_record", context)
    ]
    expected_tokens = [legacy_id]
    members = document.get("members")
    if not isinstance(members, list):
        raise ValueError("%s has invalid spine membership" % path)
    for index, member in enumerate(members):
        if not isinstance(member, str) or not member:
            raise ValueError("%s has invalid spine member" % path)
        items.append(_make_item(
            "spine_membership",
            path,
            "/members/%d" % index,
            legacy_id,
            "canonical_scientific_reference",
            {
                **context,
                "member": member,
            }))
    if "parent_spine" in document:
        parent = document["parent_spine"]
        if not OLD_SPINE.fullmatch(str(parent)):
            raise ValueError("%s has malformed parent spine" % path)
        items.append(_make_item(
            "spine_parent_reference",
            path,
            "/parent_spine",
            parent,
            "canonical_scientific_reference",
            {
                **context,
                "owner_legacy_id": legacy_id,
            }))
        expected_tokens.append(parent)
    relations = document.get("relations", [])
    if not isinstance(relations, list):
        raise ValueError("%s has invalid relation array" % path)
    for index, relation in enumerate(relations):
        other = relation.get("other") if isinstance(relation, dict) else None
        if not OLD_SPINE.fullmatch(str(other)):
            raise ValueError("%s has malformed relation target" % path)
        items.append(_make_item(
            "spine_relation_reference",
            path,
            "/relations/%d/other" % index,
            other,
            "canonical_scientific_reference",
            {
                **context,
                "owner_legacy_id": legacy_id,
                "relation_kind": relation.get("kind"),
                "other_present": relation.get("other_present"),
            }))
        expected_tokens.append(other)
    return items, expected_tokens, raw


def _validity_items(repo, path):
    raw = open(os.path.join(repo, *path.split("/")), "rb").read()
    items, expected = [], []
    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line:
            raise ValueError("%s contains a blank line" % path)
        event = _legacy_json(line, "%s line %d" % (path, line_number))
        legacy_id = event.get("event_id")
        if (
                event.get("schema") !=
                "kb-evidence-validity-event@v1" or
                not OLD_EVENT.fullmatch(str(legacy_id))):
            raise ValueError("%s contains an invalid v1 event" % path)
        items.append(_make_item(
            "validity_event_record",
            path,
            "/line/%d/event_id" % line_number,
            legacy_id,
            "canonical_scientific_record",
            {
                "seq": event.get("seq"),
                "subject_id": event.get("subject_id"),
            }))
        expected.append(legacy_id)
    return items, expected, raw


def _campaign_items(repo, path):
    document, raw = _json_file(repo, path)
    items, expected = [], []
    rows = document.get("invalidated_targets")
    if not isinstance(rows, list):
        raise ValueError("%s has no invalidated-target inventory" % path)
    for index, row in enumerate(rows):
        legacy_id = (
            row.get("validity_event_id")
            if isinstance(row, dict) else None)
        if not OLD_EVENT.fullmatch(str(legacy_id)):
            raise ValueError("%s has a malformed validity-event ref" % path)
        items.append(_make_item(
            "campaign_event_reference",
            path,
            "/invalidated_targets/%d/validity_event_id" % index,
            legacy_id,
            "campaign_scientific_reference",
            {"ring": row.get("ring")}))
        expected.append(legacy_id)
    return items, expected, raw


def _spine_fixture_items(repo, path):
    document, raw = _json_file(repo, path)
    rows = document.get("degenerate_R_spines")
    if not isinstance(rows, list):
        raise ValueError("%s has no degenerate-R inventory" % path)
    items, expected = [], []
    for index, legacy_id in enumerate(rows):
        if not OLD_SPINE.fullmatch(str(legacy_id)):
            raise ValueError("%s has a malformed spine fixture ref" % path)
        items.append(_make_item(
            "diagnostic_spine_reference",
            path,
            "/degenerate_R_spines/%d" % index,
            legacy_id,
            "diagnostic_scientific_reference",
            {"fixture_schema": document.get("schema")}))
        expected.append(legacy_id)
    return items, expected, raw


def _ledger_items(repo, path):
    raw = open(os.path.join(repo, *path.split("/")), "rb").read()
    items, expected = [], []
    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line:
            raise ValueError("%s contains a blank line" % path)
        event = _legacy_json(line, "%s line %d" % (path, line_number))
        note = event.get("note", "")
        tokens = re.findall(
            r"(?:SP-[0-9a-f]{16}|EV-[0-9a-f]{24})",
            note if isinstance(note, str) else "")
        for occurrence, legacy_id in enumerate(tokens, start=1):
            items.append(_make_item(
                "historical_ledger_mention",
                path,
                "/line/%d/note/old_identity/%d" %
                (line_number, occurrence),
                legacy_id,
                "historical_record",
                {
                    "seq": event.get("seq"),
                    "task": event.get("task"),
                }))
            expected.append(legacy_id)
    return items, expected, raw


def _test_fixture_items(repo, path):
    raw = open(os.path.join(repo, *path.split("/")), "rb").read()
    tokens = _old_tokens(raw)
    items = [
        _make_item(
            "synthetic_test_identity",
            path,
            "/raw-old-identity/%d" % index,
            legacy_id,
            "test_fixture",
            {"synthetic": True})
        for index, legacy_id in enumerate(tokens, start=1)
    ]
    return items, tokens, raw


def _object_reference_items(repo, path):
    document, raw = _json_file(repo, path)
    legacy_id = document.get("spine_id")
    if legacy_id is None:
        return [], [], raw
    if not OLD_SPINE.fullmatch(str(legacy_id)):
        raise ValueError("%s has a malformed entry spine reference" % path)
    return [
        _make_item(
            "entry_spine_reference",
            path,
            "/spine_id",
            legacy_id,
            "canonical_scientific_reference",
            {"entry_id": document.get("id")})
    ], [legacy_id], raw


def _surface_handler(path):
    if re.fullmatch(r"kb/spine/SP-[0-9a-f]{16}\.json", path):
        return _spine_items
    if path == "kb/validity_events.jsonl":
        return _validity_items
    if re.fullmatch(r"kb/objects/[^/]+\.json", path):
        return _object_reference_items
    if path == "prototype/campaigns/c4_nocat_v2.json":
        return _campaign_items
    if path == "prototype/fixtures/spine_edges.json":
        return _spine_fixture_items
    if path == "tasks/ledger.jsonl":
        return _ledger_items
    if re.fullmatch(
            r"(?:prototype|harness/system)/[^/]*_test\.(?:py|jl)",
            path):
        return _test_fixture_items
    return None


def build_inventory(repo):
    """Inventory every old identity token and every spine membership edge.

    Raw scanning is repository-wide.  A token outside the explicitly typed
    surfaces fails closed rather than becoming an unclassified migration
    omission.
    """
    repo = os.path.realpath(repo)
    files = _repository_files(repo)
    raw_token_paths = {}
    for path in files:
        raw = open(os.path.join(repo, *path.split("/")), "rb").read()
        tokens = _old_tokens(raw)
        if tokens:
            raw_token_paths[path] = tokens

    surface_paths = set(raw_token_paths)
    surface_paths.update(
        path for path in files
        if re.fullmatch(r"kb/(?:spine|objects)/[^/]+\.json", path))
    if "kb/validity_events.jsonl" in files:
        surface_paths.add("kb/validity_events.jsonl")

    items = []
    surface_hashes = []
    for path in sorted(surface_paths):
        handler = _surface_handler(path)
        if handler is None:
            raise ValueError(
                "unclassified historical identity surface: %s" % path)
        found, expected_tokens, raw = handler(repo, path)
        actual_tokens = raw_token_paths.get(path, [])
        if collections.Counter(expected_tokens) != collections.Counter(
                actual_tokens):
            raise ValueError(
                "semantic inventory does not account for every old identity "
                "token in %s" % path)
        items.extend(found)
        surface_hashes.append({
            "path": path,
            "sha256": _sha256(raw),
        })

    items.sort(key=lambda item: (
        item["path"], item["locator"], item["kind"], item["item_id"]))
    item_ids = [item["item_id"] for item in items]
    if len(item_ids) != len(set(item_ids)):
        raise ValueError("migration inventory item IDs are not unique")
    counts = dict(sorted(collections.Counter(
        item["kind"] for item in items).items()))
    surface_bytes = CI.canonical_bytes(surface_hashes)
    payload = {
        "schema": INVENTORY_SCHEMA,
        "source_surface": {
            "algorithm": "autotqft-identity-surface-sha256@v1",
            "file_count": len(surface_hashes),
            "sha256": _sha256(surface_bytes),
        },
        "target_protocol": TARGET_PROTOCOL,
        "counts": counts,
        "n_items": len(items),
        "items": items,
    }
    identity = CI.mint_identity(
        INVENTORY_DOMAIN, "MIG", payload)
    document = {
        "schema": INVENTORY_SCHEMA,
        "inventory_id": identity["id"],
        "canonical_identity": identity,
    }
    validate_inventory(document)
    return document


def validate_inventory(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "inventory_id", "canonical_identity"} or
            document.get("schema") != INVENTORY_SCHEMA):
        raise ValueError("invalid identity-migration inventory document")
    identity = document["canonical_identity"]
    CI.validate_identity(
        identity,
        expected_domain=INVENTORY_DOMAIN,
        expected_namespace="MIG")
    if document["inventory_id"] != identity["id"]:
        raise ValueError("migration inventory ID/preimage mismatch")
    payload = identity["payload"]
    if not isinstance(payload, dict) or set(payload) != {
            "schema", "source_surface", "target_protocol",
            "counts", "n_items", "items"}:
        raise ValueError("migration inventory payload shape is invalid")
    if (
            payload["schema"] != INVENTORY_SCHEMA or
            payload["target_protocol"] != TARGET_PROTOCOL or
            not isinstance(payload["source_surface"], dict) or
            set(payload["source_surface"]) != {
                "algorithm", "file_count", "sha256"} or
            payload["source_surface"]["algorithm"] !=
                "autotqft-identity-surface-sha256@v1" or
            not isinstance(payload["source_surface"]["file_count"], int) or
            isinstance(payload["source_surface"]["file_count"], bool) or
            payload["source_surface"]["file_count"] < 0 or
            not SHA256.fullmatch(
                str(payload["source_surface"]["sha256"])) or
            not isinstance(payload["items"], list) or
            payload["n_items"] != len(payload["items"])):
        raise ValueError("migration inventory metadata is invalid")
    ids = []
    counts = collections.Counter()
    for item in payload["items"]:
        required = {
            "item_id", "kind", "path", "locator", "legacy_id",
            "release_role", "context",
        }
        if (
                not isinstance(item, dict) or set(item) != required or
                not _safe_relative_path(item["path"]) or
                not isinstance(item["locator"], str) or
                not item["locator"].startswith("/") or
                not (
                    OLD_SPINE.fullmatch(str(item["legacy_id"])) or
                    OLD_EVENT.fullmatch(str(item["legacy_id"]))) or
                item["release_role"] not in (
                    CURRENT_ROLES | {"historical_record", "test_fixture"}) or
                not isinstance(item["context"], dict)):
            raise ValueError("invalid migration inventory item")
        projection = {
            key: item[key]
            for key in (
                "kind", "path", "locator", "legacy_id",
                "release_role", "context")
        }
        expected = CI.mint_identity(
            ITEM_DOMAIN, "MI", projection)["id"]
        if item["item_id"] != expected:
            raise ValueError("migration item ID does not bind its content")
        ids.append(item["item_id"])
        counts[item["kind"]] += 1
    if len(ids) != len(set(ids)):
        raise ValueError("migration inventory contains duplicate item IDs")
    if payload["counts"] != dict(sorted(counts.items())):
        raise ValueError("migration inventory counts do not match its items")
    return document


def build_plan(inventory, dispositions):
    """Build a plan from explicit caller-supplied per-item dispositions."""
    validate_inventory(inventory)
    inventory_items = inventory["canonical_identity"]["payload"]["items"]
    records = []
    for item in inventory_items:
        supplied = dispositions.get(item["item_id"])
        if supplied is None:
            supplied = {
                "disposition": "unresolved",
                "target_identity": None,
                "evidence": [],
            }
        records.append({
            "item_id": item["item_id"],
            "disposition": supplied["disposition"],
            "target_identity": supplied.get("target_identity"),
            "evidence": supplied.get("evidence", []),
        })
    payload = {
        "schema": PLAN_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "target_protocol": TARGET_PROTOCOL,
        "records": records,
    }
    identity = CI.mint_identity(PLAN_DOMAIN, "MIGP", payload)
    document = {
        "schema": PLAN_SCHEMA,
        "plan_id": identity["id"],
        "canonical_identity": identity,
    }
    validate_plan(document, inventory)
    return document


def _validate_evidence(evidence, repo=None):
    if not isinstance(evidence, list):
        raise ValueError("migration evidence must be an array")
    for reference in evidence:
        if (
                not isinstance(reference, dict) or
                set(reference) != {"path", "sha256"} or
                not _safe_relative_path(reference["path"]) or
                not SHA256.fullmatch(str(reference["sha256"]))):
            raise ValueError("invalid migration evidence reference")
        if repo is not None:
            path = os.path.join(repo, *reference["path"].split("/"))
            if (
                    not os.path.isfile(path) or
                    _sha256(open(path, "rb").read()) != reference["sha256"]):
                raise ValueError(
                    "migration evidence is missing or has changed")


def validate_plan(
        document, inventory, require_genesis_ready=False, repo=None,
        target_resolver=None):
    validate_inventory(inventory)
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "plan_id", "canonical_identity"} or
            document.get("schema") != PLAN_SCHEMA):
        raise ValueError("invalid identity-migration plan document")
    identity = document["canonical_identity"]
    CI.validate_identity(
        identity,
        expected_domain=PLAN_DOMAIN,
        expected_namespace="MIGP")
    if document["plan_id"] != identity["id"]:
        raise ValueError("migration plan ID/preimage mismatch")
    payload = identity["payload"]
    if not isinstance(payload, dict) or set(payload) != {
            "schema", "inventory_id", "target_protocol", "records"}:
        raise ValueError("migration plan payload shape is invalid")
    if (
            payload["schema"] != PLAN_SCHEMA or
            payload["inventory_id"] != inventory["inventory_id"] or
            payload["target_protocol"] != TARGET_PROTOCOL or
            not isinstance(payload["records"], list)):
        raise ValueError("migration plan binding is invalid")
    items = {
        item["item_id"]: item
        for item in inventory["canonical_identity"]["payload"]["items"]
    }
    records = {}
    legacy_targets = {}
    for record in payload["records"]:
        if (
                not isinstance(record, dict) or set(record) != {
                    "item_id", "disposition", "target_identity",
                    "evidence"} or
                record["item_id"] not in items or
                record["item_id"] in records or
                record["disposition"] not in DISPOSITIONS):
            raise ValueError("invalid or duplicate migration disposition")
        item = items[record["item_id"]]
        target = record["target_identity"]
        if target is not None:
            if OLD_SPINE.fullmatch(item["legacy_id"]):
                K2.validate_spine_identity(target)
                if not FULL_SPINE.fullmatch(target["id"]):
                    raise ValueError("spine item maps to a non-spine identity")
            else:
                if target.get("domain") == K2.EVENT_V3_DOMAIN:
                    CI.validate_identity(
                        target,
                        expected_domain=K2.EVENT_V3_DOMAIN,
                        expected_namespace="EV")
                    if K2.canonical_event_body_v3(
                            target["payload"]) != target["payload"]:
                        raise ValueError(
                            "event-v3 migration target is not canonical")
                elif target.get("domain") == K2.EVENT_DOMAIN:
                    CI.validate_identity(
                        target,
                        expected_domain=K2.EVENT_DOMAIN,
                        expected_namespace="EV")
                    K2.validate_event_body(target["payload"])
                else:
                    raise ValueError(
                        "event item maps to an unsupported event identity")
                if not FULL_EVENT.fullmatch(target["id"]):
                    raise ValueError(
                        "event item maps to a non-event identity")
            key = (item["legacy_id"], record["disposition"])
            previous = legacy_targets.setdefault(key, target)
            CI.compare_identity_for_write(previous, target)
        if record["disposition"] in {
                "reminted_current", "exactly_migrated_current",
                "regenerated_reference"}:
            if target is None or not record["evidence"]:
                raise ValueError(
                    "current migration disposition lacks target/evidence")
        elif record["disposition"] in {
                "invalidated_history_only",
                "retained_history_only", "retired_test_fixture"}:
            if not record["evidence"]:
                raise ValueError(
                    "historical/test disposition lacks evidence")
        elif target is not None:
            raise ValueError("unresolved item cannot claim a target identity")
        _validate_evidence(
            record["evidence"],
            repo=os.path.realpath(repo) if repo is not None else None)
        records[record["item_id"]] = record
    if set(records) != set(items):
        raise ValueError("migration plan omits inventory items")

    # All references to one old address that remain current must agree on the
    # same complete target preimage, regardless of item kind.
    by_legacy = {}
    for item_id, record in records.items():
        if record["disposition"] not in {
                "reminted_current", "exactly_migrated_current",
                "regenerated_reference"}:
            continue
        item = items[item_id]
        previous = by_legacy.setdefault(
            item["legacy_id"], record["target_identity"])
        CI.compare_identity_for_write(
            previous, record["target_identity"])

    if require_genesis_ready:
        unresolved = [
            item_id for item_id, record in records.items()
            if record["disposition"] == "unresolved"
        ]
        if unresolved:
            raise ValueError(
                "migration plan has %d unresolved item(s)" %
                len(unresolved))
        for item_id, item in items.items():
            record = records[item_id]
            if (
                    item["release_role"] in CURRENT_ROLES and
                    record["disposition"] in {
                        "retained_history_only",
                        "retired_test_fixture"}):
                raise ValueError(
                    "current scientific item was demoted without a "
                    "regenerated/reminted replacement")
        current_target_pairs = [
            (items[item_id], record["target_identity"])
            for item_id, record in records.items()
            if record["disposition"] in {
                "reminted_current",
                "exactly_migrated_current",
                "regenerated_reference",
            }
        ]
        if current_target_pairs and target_resolver is None:
            raise ValueError(
                "genesis migration requires a closed target-identity "
                "resolver")
        for item, target in current_target_pairs:
            if (
                    OLD_EVENT.fullmatch(item["legacy_id"]) and
                    target["domain"] != K2.EVENT_V3_DOMAIN):
                raise ValueError(
                    "genesis event migration cannot target "
                    "compatibility-only event-v2 identity")
            K2.validate_identity_reference(
                K2.canonical_identity_reference(target),
                resolver=target_resolver)
    return document


def _load_document(path):
    return _strict_json(open(path, "rb").read(), path)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="inventory or validate canonical-identity migration")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("inventory")
    build.add_argument("--repo", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    build.add_argument("--output")
    check = sub.add_parser("validate")
    check.add_argument("inventory")
    check.add_argument("plan")
    check.add_argument("--repo", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    check.add_argument("--require-genesis-ready", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "inventory":
        document = build_inventory(args.repo)
        text = json.dumps(document, indent=1, sort_keys=True) + "\n"
        if args.output:
            if os.path.exists(args.output):
                raise ValueError("inventory output already exists")
            with open(args.output, "x", encoding="utf-8") as handle:
                handle.write(text)
        else:
            print(text, end="")
        return 0

    inventory = _load_document(args.inventory)
    current = build_inventory(args.repo)
    if inventory != current:
        raise ValueError(
            "migration inventory is stale against the current identity surface")
    plan = _load_document(args.plan)
    validate_plan(
        plan, inventory,
        require_genesis_ready=args.require_genesis_ready,
        repo=args.repo)
    print(
        "canonical identity migration: %d item(s), genesis_ready=%s" %
        (
            inventory["canonical_identity"]["payload"]["n_items"],
            str(args.require_genesis_ready).lower(),
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
