"""Legacy v1 mechanical contract for reference-scoped candidate novelty.

The dossier binds one frozen discovery campaign, its candidate bytes, a
verified first-positive result plus fresh replay, four source-local inventories
(own canon and the three external databases), and the original synthetic
versioned-literature scope. Every source-local record receives one
candidate-centered disposition.

The finite-database split remains useful, but the v1 literature-universe model
is compatibility-only and is not the Stage-I admission design. Open literature
requires a documented candidate-bound human-reviewed audit after a positive is
frozen; it is not a finitely exhaustive database and no search-universe
replayer is to be released for this schema. A successor action must combine
typed finite-source replay with that separate open-world evidence.

This module never grants admission, ingest, product-writer, global-quotient,
absolute-novelty, or external-error authority.
"""

import argparse
import datetime
import hashlib
import json
import os

import jsonschema

import candidate_equivalence as EQUIVALENCE
import db_schema as DBS
import discovery_campaign as CAMPAIGN
import first_positive as POSITIVE
import theory_candidate as CANDIDATE


DOSSIER_SCHEMA = "novelty-dossier@v1"
INVENTORY_SCHEMA = "novelty-reference-inventory@v1"
LITERATURE_SCHEMA = "novelty-literature-scope@v1"
AUTHORITY = (
    "candidate_scoped_novelty_evidence_no_admission_no_ingest_no_writer")
INVENTORY_AUTHORITY = (
    "untrusted_source_local_inventory_proposal_no_completeness_authority_"
    "no_writer")
LITERATURE_AUTHORITY = (
    "untrusted_versioned_literature_search_result_proposal_"
    "no_completeness_authority_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DOSSIER_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "novelty_dossier_v1.schema.json")
INVENTORY_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "novelty_reference_inventory_v1.schema.json")
LITERATURE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "novelty_literature_scope_v1.schema.json")
SOURCE_REGISTRY_FILE = "sources/manifest.json"

_SOURCE_IDS = ("own_canon", "anyonwiki", "gannon_hoehn", "kac")
_EXTERNAL_IDS = {"anyonwiki", "gannon_hoehn", "kac"}
_CLAIM_LIMITS = {
    "absolute_novelty": "NOT_CLAIMED",
    "global_equivalence_quotient": "NOT_CLAIMED",
    "source_to_source_deduplication": "FORBIDDEN",
    "external_error_claim": "NOT_AUTHORIZED",
    "product_ingest": "FORBIDDEN",
    "product_writer": "FORBIDDEN",
}

# Universe completeness and record-to-presentation authenticity are separate
# source-specific propositions.  A manifest's declarations and arbitrary
# replay bytes prove neither.  v1 intentionally registers no replayer because
# its inventory schema requires local full ``spec@v3`` presentations and
# cannot faithfully consume the released typed source-local universes.  The
# own-canon, AnyonWiki, finite-Kac, and GHY universe implementations therefore
# remain outside this registry until a successor adapter preserves their exact
# invariant-only and nonterminal states. The literature registry is a legacy
# v1 sentinel and must remain unreleased: current policy uses a separate
# candidate-bound open-world audit, not a literature-universe replayer. A
# future finite-source mapping replayer may authenticate one row without
# claiming complete enumeration; that is enough for a monotone known-match
# result but never for an all-distinct novelty closure.
_INVENTORY_VALIDATOR_REGISTRY = {
    source_id: {
        "universe_validator_id": (
            "unreleased-source-universe-replayer@v1"),
        "record_mapping_validator_id": (
            "unreleased-source-record-N-and-presentation-mapping-"
            "replayer@v1"),
        "universe_replayer": None,
        "record_mapping_replayer": None,
        "universe_implementation_files": (),
        "record_mapping_implementation_files": (),
    }
    for source_id in _SOURCE_IDS
}
_LITERATURE_VALIDATOR_REGISTRY = {
    "universe_validator_id": (
        "unreleased-literature-search-universe-replayer@v1"),
    "record_mapping_validator_id": (
        "unreleased-literature-citation-N-and-presentation-mapping-"
        "replayer@v1"),
    "universe_replayer": None,
    "record_mapping_replayer": None,
    "universe_implementation_files": (),
    "record_mapping_implementation_files": (),
}
_DOSSIER_IMPLEMENTATION_FILES = (
    "prototype/novelty_dossier.py",
    "prototype/schemas/novelty_dossier_v1.schema.json",
    "prototype/schemas/novelty_reference_inventory_v1.schema.json",
    "prototype/schemas/novelty_literature_scope_v1.schema.json",
    "prototype/candidate_equivalence.py",
    "prototype/schemas/candidate_equivalence_v1.schema.json",
    "prototype/db_schema.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/theory_candidate.py",
    "prototype/schemas/theory_candidate_v1.schema.json",
    "prototype/discovery_campaign.py",
    "prototype/schemas/discovery_campaign_v1.schema.json",
    "prototype/discovery_claims.py",
    "prototype/discovery_claim_registry.json",
    "prototype/schemas/discovery_claim_registry_v1.schema.json",
    "prototype/schemas/discovery_obligation_plan_v1.schema.json",
    "prototype/theory_boundary_gate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/theory_boundary_disposition_v1.schema.json",
    "kb/registry/profiles.json",
    "prototype/first_positive.py",
    "prototype/schemas/first_positive_result_v1.schema.json",
    "prototype/schemas/first_positive_replay_v1.schema.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _hash_id(prefix, body):
    digest = hashlib.sha256(
        b"autoTQFT\0" + prefix.encode("ascii") + b"\0" +
        _canonical_bytes(body)).hexdigest()
    return prefix.replace("@v1", "") + "-sha256:" + digest


def _schema(path):
    return json.load(open(path, encoding="utf-8"))


def _implementation_binding():
    dynamic_files = []

    def lane_binding(registered, prefix):
        row = {}
        for lane in ("universe", "record_mapping"):
            replayer = registered[lane + "_replayer"]
            files = registered[lane + "_implementation_files"]
            if (
                    not isinstance(files, tuple) or
                    any(
                        not isinstance(path, str) or not path or
                        os.path.isabs(path) or "\\" in path or
                        any(part in ("", ".", "..")
                            for part in path.split("/"))
                        for path in files) or
                    ((replayer is None) != (len(files) == 0)) or
                    (replayer is not None and not callable(replayer))):
                raise ValueError(
                    "released novelty validator lacks an explicit "
                    "implementation-file binding")
            dynamic_files.extend(files)
            row[lane + "_validator_id"] = registered[
                lane + "_validator_id"]
            row[lane + "_released"] = replayer is not None
        return {"scope": prefix, **row}

    inventory_registry = [
        lane_binding(_INVENTORY_VALIDATOR_REGISTRY[source_id], source_id)
        for source_id in _SOURCE_IDS
    ]
    literature_registry = lane_binding(
        _LITERATURE_VALIDATOR_REGISTRY, "literature")
    relatives = list(_DOSSIER_IMPLEMENTATION_FILES) + dynamic_files
    if len(relatives) != len(set(relatives)):
        raise ValueError("novelty implementation-file registry contains duplicates")
    rows = []
    for relative in relatives:
        direct = os.path.abspath(os.path.join(REPO, relative))
        resolved = os.path.realpath(direct)
        if (
                os.path.commonpath([os.path.realpath(REPO), resolved]) !=
                os.path.realpath(REPO) or
                direct != resolved or not os.path.isfile(resolved)):
            raise ValueError(
                "novelty implementation binding is absent or nonportable")
        raw = open(resolved, "rb").read()
        rows.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    return {
        "contract": "candidate-reference-disposition@v1",
        "validator_registry": {
            "inventory": inventory_registry,
            "literature": literature_registry,
        },
        "files": rows,
    }


def _load_document(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _artifact(root, relative, *, label="artifact"):
    path = CANDIDATE._payload_path(root, relative)
    raw = open(path, "rb").read()
    return path, raw, {
        "file": relative,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _validate_artifact(root, binding, *, label="artifact"):
    _path, _raw, expected = _artifact(
        root, binding["file"], label=label)
    if binding != expected:
        raise ValueError("%s binding is stale" % label)
    return _path, _raw


def _spec_artifact(root, binding, *, label, extra_fields=()):
    core = {
        key: binding[key]
        for key in ("file", "byte_length", "sha256")
    }
    path, raw = _validate_artifact(root, core, label=label)
    document = CANDIDATE._load_json_bytes(
        raw, label, allow_float=False)
    DBS.validate_spec_v3(document)
    if (
            binding["schema"] != document["schema"] or
            binding["indexing"] != document["indexing"]):
        raise ValueError("%s spec profile binding is stale" % label)
    allowed = {
        "file", "byte_length", "sha256", "schema", "indexing",
        *extra_fields,
    }
    if set(binding) != allowed:
        raise ValueError("%s has an unexpected binding field" % label)
    return path, raw, document


def _seal(schema_name, body):
    return {
        "schema": schema_name,
        {
            INVENTORY_SCHEMA: "inventory_id",
            LITERATURE_SCHEMA: "scope_id",
            DOSSIER_SCHEMA: "dossier_id",
        }[schema_name]: _hash_id(schema_name, body),
        "body": body,
    }


def seal_inventory(body, *, root):
    """Content-seal an untrusted inventory proposal.

    This does not validate its completeness; only a registered source-specific
    replayer can do that for dossier closure.
    """
    document = _seal(INVENTORY_SCHEMA, body)
    validate_inventory(document, root=root)
    return document


def seal_literature_scope(body, *, root):
    """Content-seal a versioned search scope without theorem authority."""
    document = _seal(LITERATURE_SCHEMA, body)
    validate_literature_scope(document, root=root)
    return document


def _record_ids(records, label):
    ids = [row["record_id"] for row in records]
    if len(ids) != len(set(ids)):
        raise ValueError("%s contains duplicate source-local record IDs" % label)
    return ids


def validate_inventory(document, *, root):
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(INVENTORY_SCHEMA_PATH)).validate(document)
    body = document["body"]
    if body["authority"] != INVENTORY_AUTHORITY:
        raise ValueError("novelty inventory authority is stale")
    if document["inventory_id"] != _hash_id(INVENTORY_SCHEMA, body):
        raise ValueError("novelty inventory identity is stale")
    source_id = body["source_id"]
    expected_role = (
        "own_canon" if source_id == "own_canon" else "external_source")
    if body["universe_role"] != expected_role:
        raise ValueError("novelty inventory source role is inconsistent")
    records = body["records"]
    _record_ids(records, "novelty inventory")
    enumeration = body["enumeration"]
    if enumeration["source_local_record_count"] != len(records):
        raise ValueError("source-local inventory count is stale")
    _validate_artifact(
        root, enumeration["replay_claim"]["artifact"],
        label="source inventory replay")
    for row in records:
        _validate_artifact(
            root, row["raw_source_record"]["artifact"],
            label="raw source record")
        parse_state = row["parse_state"]
        if source_id == "own_canon":
            if parse_state != "OWN_CANON_PRESENT":
                raise ValueError("own-canon inventory has an external parse state")
        elif parse_state == "OWN_CANON_PRESENT":
            raise ValueError("external inventory has an own-canon parse state")
        presentation = row["comparison_presentation"]
        if presentation["state"] == "AVAILABLE":
            if parse_state not in {
                    "OWN_CANON_PRESENT", "SOURCE_PRESENT_PARSED"}:
                raise ValueError(
                    "unresolved source parse cannot expose a comparison "
                    "presentation")
            artifact = presentation["artifact"]
            expected_layer = (
                "own_canon" if source_id == "own_canon" else
                "validation_derived")
            if (
                    artifact["artifact_layer"] != expected_layer or
                    artifact["source_assertion"] is not False):
                raise ValueError(
                    "comparison presentation changed its artifact layer")
            _spec_artifact(
                root, artifact, label="inventory comparison presentation",
                extra_fields=("artifact_layer", "source_assertion"))
        elif presentation["state"] != "UNAVAILABLE":
            raise ValueError("unknown inventory presentation state")
    return document


def validate_literature_scope(document, *, root):
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(LITERATURE_SCHEMA_PATH),
        format_checker=jsonschema.FormatChecker()).validate(document)
    body = document["body"]
    if body["authority"] != LITERATURE_AUTHORITY:
        raise ValueError("literature-scope authority is stale")
    if document["scope_id"] != _hash_id(LITERATURE_SCHEMA, body):
        raise ValueError("literature-scope identity is stale")
    datetime.date.fromisoformat(body["cutoff_date"])
    method_ids = [row["method_id"] for row in body["methods"]]
    if len(method_ids) != len(set(method_ids)):
        raise ValueError("literature scope contains duplicate method IDs")
    _record_ids(body["records"], "literature scope")
    enumeration = body["enumeration"]
    if enumeration["result_count"] != len(body["records"]):
        raise ValueError("literature search-result count is stale")
    _validate_artifact(
        root, enumeration["replay_claim"]["artifact"],
        label="literature search replay claim")
    for row in body["records"]:
        _validate_artifact(
            root, row["citation"]["artifact"],
            label="literature citation")
        presentation = row["comparison_presentation"]
        if presentation["state"] == "AVAILABLE":
            _spec_artifact(
                root, presentation["artifact"],
                label="literature comparison presentation")
    return document


def _source_registry_binding(repo):
    path = os.path.join(repo, SOURCE_REGISTRY_FILE)
    document, raw = _load_document(path, "external source-pin registry")
    if document.get("schema") != "sources-manifest@v3":
        raise ValueError("external source-pin registry schema is stale")
    return document, {
        "repo_file": SOURCE_REGISTRY_FILE,
        "byte_length": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "schema": document["schema"],
    }


def _validate_source_snapshot(inventory, source_registry):
    source_id = inventory["body"]["source_id"]
    snapshot = inventory["body"]["source_snapshot"]
    if source_id == "own_canon":
        return
    source = source_registry["sources"][source_id]
    if source_id in {"anyonwiki", "gannon_hoehn"}:
        expected = {
            "identity_kind": "tree_sha256",
            "identity": source["tree_root_contract"]["id"],
            "sha256": source["tree_sha256"],
        }
    else:
        capture = source["source_capture_snapshot"]
        expected = {
            "identity_kind": "source_capture_sha256",
            "identity": capture["schema"],
            "sha256": capture["sha256"],
        }
    if snapshot != expected:
        raise ValueError("%s inventory source snapshot is not pinned" % source_id)


def _identified_binding(root, relative, schema_name, record_id):
    _path, raw, core = _artifact(root, relative)
    document = CANDIDATE._load_json_bytes(
        raw, schema_name + " artifact", allow_float=False)
    if document.get("schema") != schema_name:
        raise ValueError("identified artifact schema is stale")
    if document.get(record_id[0]) != record_id[1]:
        raise ValueError("identified artifact record ID is stale")
    return document, {
        **core,
        "schema": schema_name,
        "record_id": record_id[1],
    }


def _inventory_slot(root, source_id, relative):
    if relative is None:
        return {
            "source_id": source_id,
            "state": "MISSING",
            "reason": "no frozen source-local inventory was supplied",
        }, None
    path, raw, core = _artifact(root, relative)
    document = CANDIDATE._load_json_bytes(
        raw, source_id + " novelty inventory", allow_float=False)
    validate_inventory(document, root=root)
    if document["body"]["source_id"] != source_id:
        raise ValueError("novelty inventory is bound to the wrong source")
    return {
        "source_id": source_id,
        "state": "BOUND",
        "artifact": core,
        "inventory_id": document["inventory_id"],
    }, document


def _literature_slot(root, relative):
    if relative is None:
        return {
            "state": "MISSING",
            "reason": "no versioned literature scope was supplied",
        }, None
    path, raw, core = _artifact(root, relative)
    document = CANDIDATE._load_json_bytes(
        raw, "novelty literature scope", allow_float=False)
    validate_literature_scope(document, root=root)
    return {
        "state": "BOUND",
        "artifact": core,
        "scope_id": document["scope_id"],
    }, document


def _comparison_binding(root, relative):
    _path, raw, core = _artifact(root, relative)
    document = CANDIDATE._load_json_bytes(
        raw, "candidate equivalence evidence", allow_float=False)
    # The completed dossier validation below performs the mandatory fresh
    # terminal replay once per distinct evidence digest.  This construction
    # pass checks shape and bindings only, avoiding a redundant process while
    # retaining the public validator's no-cache replay semantics.
    EQUIVALENCE._validate_result(
        document, root=root, replay_terminal=False)
    return document, {
        "state": "BOUND",
        "artifact": core,
        "equivalence_record_id": document["equivalence_record_id"],
    }


def _exact_disposition(evidence):
    kernel = evidence["body"]["kernel"]
    if kernel["outcome"] == "EQUIVALENT":
        return "EXACT_EQUIVALENT"
    if kernel["outcome"] != "DISTINCT":
        return "UNRESOLVED"
    if kernel["proof_kind"] == (
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"):
        return "EXACT_NECESSARY_INVARIANT_EXCLUSION"
    return "EXACT_DISTINCT"


def _inventory_validation(
        source_id, slot, inventory, source_registry, *, root, repo):
    registered = _INVENTORY_VALIDATOR_REGISTRY[source_id]
    if slot["state"] == "MISSING":
        return {
            "source_id": source_id,
            "universe_status": "MISSING",
            "universe_validator_id": registered["universe_validator_id"],
            "universe_reason": "the frozen source-local inventory is missing",
            "record_mapping_validator_id": registered[
                "record_mapping_validator_id"],
            "record_authentication": [],
        }
    records = inventory["body"]["records"]
    mapping_replayer = registered["record_mapping_replayer"]
    if mapping_replayer is None:
        authenticated_ids = set()
        mapping_reason = (
            "no source-record-to-presentation mapping replayer is released")
    else:
        mapping_result = mapping_replayer(
            inventory, source_registry, root=root, repo=repo)
        if not isinstance(mapping_result, dict) or set(mapping_result) != {
                "authenticated_record_ids"}:
            raise ValueError(
                "registered source record-mapping replayer changed contract")
        authenticated = mapping_result["authenticated_record_ids"]
        if (
                not isinstance(authenticated, list) or
                len(authenticated) != len(set(authenticated)) or
                not set(authenticated).issubset({
                    row["record_id"] for row in records
                    if row["comparison_presentation"]["state"] ==
                    "AVAILABLE"})):
            raise ValueError(
                "registered source record-mapping replay is inconsistent")
        authenticated_ids = set(authenticated)
        mapping_reason = "the registered record mapping replay did not authenticate this row"
    record_authentication = [{
        "record_id": row["record_id"],
        "mapping_scope": (
            "raw_record_or_citation_to_exact_N_and_comparison_presentation"),
        "status": (
            "AUTHENTICATED" if row["record_id"] in authenticated_ids else
            "UNRESOLVED"),
        "reason": (
            "the registered replay authenticated the raw record to its exact presentation"
            if row["record_id"] in authenticated_ids else mapping_reason),
    } for row in records]

    universe_status = "UNAVAILABLE"
    universe_reason = None
    # Source-local universe completeness and cross-source union/entity
    # resolution are different propositions.  The source registry deliberately
    # keeps the latter incomplete until Track-T genesis; it must therefore not
    # veto a released source-specific inventory replay.  Snapshot identity is
    # checked separately by _validate_source_snapshot, and the registered
    # replayer alone owns the source-local completeness decision.
    if registered["universe_replayer"] is None:
        universe_reason = (
            "no complete external source-universe replayer is released"
            if source_id in _EXTERNAL_IDS else
            "no complete own-canon inventory replayer is released")
    else:
        replayed = registered["universe_replayer"](
            inventory, source_registry, root=root, repo=repo)
        if replayed is True:
            universe_status = "REPLAYED_COMPLETE"
            universe_reason = "the registered source-universe replay passed"
        else:
            universe_reason = "the registered source-universe replay did not close"
    return {
        "source_id": source_id,
        "universe_status": universe_status,
        "universe_validator_id": registered["universe_validator_id"],
        "universe_reason": universe_reason,
        "record_mapping_validator_id": registered[
            "record_mapping_validator_id"],
        "record_authentication": record_authentication,
    }


def _literature_validation(slot, literature, *, root, repo):
    registered = _LITERATURE_VALIDATOR_REGISTRY
    if slot["state"] == "MISSING":
        return {
            "universe_status": "MISSING",
            "universe_validator_id": registered["universe_validator_id"],
            "universe_reason": (
                "the frozen versioned literature search result is missing"),
            "record_mapping_validator_id": registered[
                "record_mapping_validator_id"],
            "record_authentication": [],
        }
    records = literature["body"]["records"]
    mapping_replayer = registered["record_mapping_replayer"]
    if mapping_replayer is None:
        authenticated_ids = set()
        mapping_reason = (
            "no literature-citation-to-presentation mapping replayer is released")
    else:
        mapping_result = mapping_replayer(
            literature, root=root, repo=repo)
        if not isinstance(mapping_result, dict) or set(mapping_result) != {
                "authenticated_record_ids"}:
            raise ValueError(
                "registered literature record-mapping replayer changed contract")
        authenticated = mapping_result["authenticated_record_ids"]
        if (
                not isinstance(authenticated, list) or
                len(authenticated) != len(set(authenticated)) or
                not set(authenticated).issubset({
                    row["record_id"] for row in records
                    if row["comparison_presentation"]["state"] ==
                    "AVAILABLE"})):
            raise ValueError(
                "registered literature record-mapping replay is inconsistent")
        authenticated_ids = set(authenticated)
        mapping_reason = (
            "the registered literature mapping replay did not authenticate this row")
    record_authentication = [{
        "record_id": row["record_id"],
        "mapping_scope": (
            "raw_record_or_citation_to_exact_N_and_comparison_presentation"),
        "status": (
            "AUTHENTICATED" if row["record_id"] in authenticated_ids else
            "UNRESOLVED"),
        "reason": (
            "the registered replay authenticated the citation to its exact presentation"
            if row["record_id"] in authenticated_ids else mapping_reason),
    } for row in records]

    replayer = registered["universe_replayer"]
    if replayer is None:
        universe_status = "UNAVAILABLE"
        universe_reason = (
            "no registered replay of the declared literature query or "
            "procedure is released")
    elif replayer(literature, root=root, repo=repo) is True:
        universe_status = "REPLAYED_COMPLETE"
        universe_reason = (
            "the registered literature query replay and lossless result "
            "accounting passed")
    else:
        universe_status = "UNAVAILABLE"
        universe_reason = (
            "the registered literature search-universe replayer did not close")
    return {
        "universe_status": universe_status,
        "universe_validator_id": registered["universe_validator_id"],
        "universe_reason": universe_reason,
        "record_mapping_validator_id": registered[
            "record_mapping_validator_id"],
        "record_authentication": record_authentication,
    }


def _reference_status(
        dispositions, all_universes_bound, inventory_validation,
        literature_validation):
    """Derive only source-authenticated reference claims.

    Pairwise exact equivalence proves a statement about two bound
    presentations.  It does not prove that an untrusted presentation belongs
    to the named source record.  Source-inventory replay or replay of the
    versioned literature query/result accounting is therefore required before
    an exact pair result can support a reference claim.  No per-candidate
    human gate is introduced here.
    """
    validation_by_source = {
        row["source_id"]: row
        for row in inventory_validation
    }
    record_status = {}
    for source_id, validation in validation_by_source.items():
        for row in validation["record_authentication"]:
            record_status[(source_id, row["record_id"])] = row["status"]
    for row in literature_validation["record_authentication"]:
        record_status[("literature", row["record_id"])] = row["status"]

    def authenticated(disposition):
        return record_status.get((
            disposition["source_id"], disposition["record_id"])) == (
                "AUTHENTICATED")

    if any(
            row["outcome"] == "EXACT_EQUIVALENT" and authenticated(row)
            for row in dispositions):
        # A single authenticated exact match is monotone: it does not require
        # completeness of every unrelated reference universe.
        return "KNOWN_EQUIVALENT", "REFERENCE_SCOPED_KNOWN_MATCH"
    outcomes = [row["outcome"] for row in dispositions]
    if (
            not all_universes_bound or
            "UNRESOLVED" in outcomes):
        return "UNRESOLVED", "REFERENCE_SCOPED_UNRESOLVED"
    inventories_validated = all(
        validation_by_source.get(source_id, {}).get(
            "universe_status") == "REPLAYED_COMPLETE"
        for source_id in _SOURCE_IDS)
    if not inventories_validated:
        return (
            "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED",
            "REFERENCE_SCOPED_UNRESOLVED")
    if literature_validation["universe_status"] != "REPLAYED_COMPLETE":
        return (
            "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED",
            "REFERENCE_SCOPED_UNRESOLVED")
    if not all(authenticated(row) for row in dispositions):
        return (
            "ITEM_DISPOSITIONS_CLOSED_REFERENCE_UNIVERSE_VALIDATION_UNRESOLVED",
            "REFERENCE_SCOPED_UNRESOLVED")
    # At this point every universe is replayed complete and every disposition
    # has an independently authenticated record-to-presentation mapping.
    if "EXACT_EQUIVALENT" in outcomes:
        return "UNRESOLVED", "REFERENCE_SCOPED_UNRESOLVED"
    return (
        "CLOSED_ALL_EXACT_DISTINCT",
        "REFERENCE_SCOPED_NOVELTY_ESTABLISHED")


def build_dossier(
        root, campaign_file, result_file, replay_file,
        inventory_files, literature_file, comparison_files, *, repo=REPO):
    """Build a dossier from already frozen, independently replayable evidence.

    ``inventory_files`` maps all or a subset of the four source IDs to relative
    manifest paths; an omitted source becomes an explicit unresolved slot.
    ``comparison_files`` maps ``(source_id, record_id)`` or
    ``("literature", record_id)`` to a candidate-equivalence artifact.
    """
    campaign_path, campaign_raw, campaign_binding = _artifact(
        root, campaign_file, label="discovery campaign")
    campaign = CANDIDATE._load_json_bytes(
        campaign_raw, "discovery campaign", allow_float=False)
    CAMPAIGN.validate_campaign(campaign, root=root, repo=repo)
    if "reference_scoped_novelty" not in campaign["body"][
            "obligation_plan"]["blocking_claims"]:
        raise ValueError("campaign does not request reference-scoped novelty")
    campaign_binding["campaign_id"] = campaign["campaign_id"]

    candidate_relative = campaign["body"]["candidate"]["file"]
    _candidate_path, candidate_raw, candidate_core = _artifact(
        root, candidate_relative, label="theory-candidate envelope")
    candidate = CANDIDATE._load_json_bytes(
        candidate_raw, "theory-candidate envelope", allow_float=False)
    CANDIDATE.validate_envelope(candidate, root=root)
    payload_relative = candidate["body"]["payload"]["file"]
    _payload_path, _payload_raw, payload_core = _artifact(
        root, payload_relative, label="theory-candidate payload")

    result_path, result_raw, result_core = _artifact(
        root, result_file, label="first-positive result")
    result = CANDIDATE._load_json_bytes(
        result_raw, "first-positive result", allow_float=False)
    POSITIVE.validate_result(
        result, campaign_path, root=root,
        result_root=os.path.dirname(result_path), repo=repo)
    if result["body"]["execution"]["outcome"] != "VERIFIED_POSITIVE":
        raise ValueError("novelty dossier requires a verified positive object")
    replay_path, replay_raw, replay_core = _artifact(
        root, replay_file, label="first-positive replay")
    replay = CANDIDATE._load_json_bytes(
        replay_raw, "first-positive replay", allow_float=False)
    POSITIVE.validate_replay(
        replay, result_path, campaign_path, root=root, repo=repo)

    output_name = result["body"]["execution"]["output_spec"]["file"]
    output_relative = os.path.normpath(
        os.path.join(os.path.dirname(result_file), output_name)).replace(
            os.sep, "/")
    _output_path, output_raw, output_core = _artifact(
        root, output_relative, label="verified positive exact spec")
    output_spec = CANDIDATE._load_json_bytes(
        output_raw, "verified positive exact spec", allow_float=False)
    DBS.validate_spec_v3(output_spec)
    output_binding = {
        **output_core,
        "schema": output_spec["schema"],
        "indexing": output_spec["indexing"],
    }

    source_registry, source_registry_binding = _source_registry_binding(repo)
    inventory_slots = []
    inventories = {}
    for source_id in _SOURCE_IDS:
        slot, inventory = _inventory_slot(
            root, source_id, inventory_files.get(source_id))
        inventory_slots.append(slot)
        if inventory is not None:
            _validate_source_snapshot(inventory, source_registry)
            inventories[source_id] = inventory
    literature_slot, literature = _literature_slot(root, literature_file)
    inventory_validation = [
        _inventory_validation(
            source_id,
            inventory_slots[index],
            inventories.get(source_id),
            source_registry,
            root=root,
            repo=repo)
        for index, source_id in enumerate(_SOURCE_IDS)
    ]
    literature_validation = _literature_validation(
        literature_slot, literature, root=root, repo=repo)

    dispositions = []
    expected_items = []
    for source_id, inventory in inventories.items():
        role = inventory["body"]["universe_role"]
        for row in inventory["body"]["records"]:
            expected_items.append((
                role, source_id, inventory["inventory_id"], row))
    if literature is not None:
        for row in literature["body"]["records"]:
            expected_items.append((
                "literature", "literature", literature["scope_id"], row))

    comparison_cache = {}
    for role, source_id, parent_id, row in expected_items:
        key = (source_id, row["record_id"])
        relative = comparison_files.get(key)
        if relative is None:
            presentation = row["comparison_presentation"]
            reason = (
                presentation["reason"]
                if presentation["state"] == "UNAVAILABLE" else
                "EXACT_DECISION_NOT_RUN")
            comparison = {"state": "UNAVAILABLE", "reason": reason}
            outcome = "UNRESOLVED"
        else:
            if relative not in comparison_cache:
                comparison_cache[relative] = _comparison_binding(
                    root, relative)
            evidence, comparison = comparison_cache[relative]
            outcome = _exact_disposition(evidence)
        dispositions.append({
            "universe_role": role,
            "source_id": source_id,
            "inventory_or_scope_id": parent_id,
            "record_id": row["record_id"],
            "comparison": comparison,
            "outcome": outcome,
        })

    all_bound = (
        len(inventories) == len(_SOURCE_IDS) and
        literature is not None)
    mechanical, claim_status = _reference_status(
        dispositions, all_bound, inventory_validation,
        literature_validation)
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(),
        "campaign": campaign_binding,
        "candidate": {
            "envelope": candidate_core,
            "candidate_record_id": candidate["candidate_record_id"],
            "payload": payload_core,
        },
        "verified_object": {
            "result": {
                **result_core,
                "schema": result["schema"],
                "record_id": result["result_id"],
            },
            "replay": {
                **replay_core,
                "schema": replay["schema"],
                "record_id": replay["replay_id"],
            },
            "output_spec": output_binding,
            "blocking_profile": result["body"]["request"][
                "blocking_profile"],
        },
        "source_pin_registry": source_registry_binding,
        "reference_inventories": inventory_slots,
        "inventory_validation": inventory_validation,
        "literature_scope": literature_slot,
        "literature_validation": literature_validation,
        "dispositions": dispositions,
        "mechanical_reference_status": mechanical,
        "claim_status": claim_status,
        "claim_limits": dict(_CLAIM_LIMITS),
    }
    dossier = _seal(DOSSIER_SCHEMA, body)
    validate_dossier(dossier, root=root, repo=repo)
    return dossier


def _binding_core(binding):
    return {
        key: binding[key]
        for key in ("file", "byte_length", "sha256")
    }


def validate_dossier(document, *, root, repo=REPO):
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(DOSSIER_SCHEMA_PATH)).validate(document)
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise ValueError("novelty-dossier authority is stale")
    if document["dossier_id"] != _hash_id(DOSSIER_SCHEMA, body):
        raise ValueError("novelty-dossier identity is stale")
    if body["claim_limits"] != _CLAIM_LIMITS:
        raise ValueError("novelty-dossier claim limits are stale")
    if body["implementation"] != _implementation_binding():
        raise ValueError("novelty-dossier implementation binding is stale")

    campaign_binding = body["campaign"]
    campaign_path, campaign_raw = _validate_artifact(
        root, _binding_core(campaign_binding), label="discovery campaign")
    campaign = CANDIDATE._load_json_bytes(
        campaign_raw, "discovery campaign", allow_float=False)
    CAMPAIGN.validate_campaign(campaign, root=root, repo=repo)
    if campaign_binding["campaign_id"] != campaign["campaign_id"]:
        raise ValueError("novelty dossier campaign ID is stale")
    if "reference_scoped_novelty" not in campaign["body"][
            "obligation_plan"]["blocking_claims"]:
        raise ValueError("novelty dossier campaign lacks the novelty claim")

    candidate_binding = body["candidate"]
    envelope_path, envelope_raw = _validate_artifact(
        root, candidate_binding["envelope"],
        label="theory-candidate envelope")
    candidate = CANDIDATE._load_json_bytes(
        envelope_raw, "theory-candidate envelope", allow_float=False)
    CANDIDATE.validate_envelope(candidate, root=root)
    if candidate_binding["candidate_record_id"] != candidate[
            "candidate_record_id"]:
        raise ValueError("novelty dossier candidate ID is stale")
    if campaign["body"]["candidate"] != {
            "file": candidate_binding["envelope"]["file"],
            "file_sha256": candidate_binding["envelope"]["sha256"],
            "candidate_record_id": candidate["candidate_record_id"],
            }:
        raise ValueError("campaign and novelty candidate bindings differ")
    payload = candidate["body"]["payload"]
    if candidate_binding["payload"] != {
            "file": payload["file"],
            "byte_length": payload["byte_length"],
            "sha256": payload["sha256"],
            }:
        raise ValueError("novelty dossier candidate payload binding is stale")
    _validate_artifact(
        root, candidate_binding["payload"],
        label="theory-candidate payload")

    verified = body["verified_object"]
    result_binding = verified["result"]
    result_path, result_raw = _validate_artifact(
        root, _binding_core(result_binding),
        label="first-positive result")
    result = CANDIDATE._load_json_bytes(
        result_raw, "first-positive result", allow_float=False)
    if (
            result_binding["schema"] != result.get("schema") or
            result_binding["record_id"] != result.get("result_id")):
        raise ValueError("first-positive result identity is stale")
    POSITIVE.validate_result(
        result, campaign_path, root=root,
        result_root=os.path.dirname(result_path), repo=repo)
    if result["body"]["execution"]["outcome"] != "VERIFIED_POSITIVE":
        raise ValueError("novelty dossier binds an unresolved object")
    replay_binding = verified["replay"]
    replay_path, replay_raw = _validate_artifact(
        root, _binding_core(replay_binding),
        label="first-positive replay")
    replay = CANDIDATE._load_json_bytes(
        replay_raw, "first-positive replay", allow_float=False)
    if (
            replay_binding["schema"] != replay.get("schema") or
            replay_binding["record_id"] != replay.get("replay_id")):
        raise ValueError("first-positive replay identity is stale")
    POSITIVE.validate_replay(
        replay, result_path, campaign_path, root=root, repo=repo)
    output_path, output_raw, output_spec = _spec_artifact(
        root, verified["output_spec"], label="verified positive exact spec")
    result_output = result["body"]["execution"]["output_spec"]
    if (
            result_output["file_sha256"] != hashlib.sha256(
                output_raw).hexdigest() or
            result_output["byte_length"] != len(output_raw) or
            result_output["schema"] != output_spec["schema"] or
            result_output["indexing"] != output_spec["indexing"] or
            verified["blocking_profile"] != result["body"]["request"][
                "blocking_profile"]):
        raise ValueError("verified object output binding is stale")

    source_registry, expected_registry = _source_registry_binding(repo)
    if body["source_pin_registry"] != expected_registry:
        raise ValueError("novelty dossier source-pin registry is stale")

    slots = body["reference_inventories"]
    if [slot["source_id"] for slot in slots] != list(_SOURCE_IDS):
        raise ValueError("novelty inventory slots are missing, duplicated, or reordered")
    bound_artifact_hashes = []
    bound_inventory_ids = []
    expected_items = {}
    bound_source_count = 0
    bound_inventories = {}
    for slot in slots:
        if slot["state"] == "MISSING":
            continue
        bound_source_count += 1
        path, raw = _validate_artifact(
            root, slot["artifact"],
            label=slot["source_id"] + " novelty inventory")
        inventory = CANDIDATE._load_json_bytes(
            raw, "novelty reference inventory", allow_float=False)
        validate_inventory(inventory, root=root)
        if (
                inventory["inventory_id"] != slot["inventory_id"] or
                inventory["body"]["source_id"] != slot["source_id"]):
            raise ValueError("novelty inventory slot binding is stale")
        _validate_source_snapshot(inventory, source_registry)
        bound_inventories[slot["source_id"]] = inventory
        bound_artifact_hashes.append(slot["artifact"]["sha256"])
        bound_inventory_ids.append(slot["inventory_id"])
        for row in inventory["body"]["records"]:
            key = (slot["source_id"], row["record_id"])
            expected_items[key] = (
                inventory["body"]["universe_role"],
                inventory["inventory_id"], row)
    if (
            len(bound_artifact_hashes) != len(set(bound_artifact_hashes)) or
            len(bound_inventory_ids) != len(set(bound_inventory_ids))):
        raise ValueError("source-local inventory manifests are not independent")

    expected_inventory_validation = [
        _inventory_validation(
            source_id,
            slots[index],
            bound_inventories.get(source_id),
            source_registry,
            root=root,
            repo=repo)
        for index, source_id in enumerate(_SOURCE_IDS)
    ]
    if body["inventory_validation"] != expected_inventory_validation:
        raise ValueError(
            "source inventory completeness validation is stale or fabricated")

    literature_slot = body["literature_scope"]
    literature_bound = literature_slot["state"] == "BOUND"
    if literature_bound:
        path, raw = _validate_artifact(
            root, literature_slot["artifact"],
            label="novelty literature scope")
        literature = CANDIDATE._load_json_bytes(
            raw, "novelty literature scope", allow_float=False)
        validate_literature_scope(literature, root=root)
        if literature["scope_id"] != literature_slot["scope_id"]:
            raise ValueError("literature scope binding is stale")
        for row in literature["body"]["records"]:
            expected_items[("literature", row["record_id"])] = (
                "literature", literature["scope_id"], row)
    else:
        literature = None
    expected_literature_validation = _literature_validation(
        literature_slot, literature, root=root, repo=repo)
    if body["literature_validation"] != expected_literature_validation:
        raise ValueError(
            "literature search-result validation is stale or fabricated")

    seen = set()
    derived_outcomes = []
    equivalence_cache = {}
    for disposition in body["dispositions"]:
        key = (disposition["source_id"], disposition["record_id"])
        if key in seen or key not in expected_items:
            raise ValueError("novelty disposition is duplicate or outside the universe")
        seen.add(key)
        role, parent_id, row = expected_items[key]
        if (
                disposition["universe_role"] != role or
                disposition["inventory_or_scope_id"] != parent_id):
            raise ValueError("novelty disposition source binding is stale")
        presentation = row["comparison_presentation"]
        comparison = disposition["comparison"]
        if comparison["state"] == "BOUND":
            if presentation["state"] != "AVAILABLE":
                raise ValueError("comparison evidence has no reference presentation")
            path, raw = _validate_artifact(
                root, comparison["artifact"],
                label="candidate equivalence evidence")
            digest = comparison["artifact"]["sha256"]
            if digest not in equivalence_cache:
                evidence = CANDIDATE._load_json_bytes(
                    raw, "candidate equivalence evidence", allow_float=False)
                EQUIVALENCE.validate_result(evidence, root=root)
                equivalence_cache[digest] = evidence
            evidence = equivalence_cache[digest]
            if comparison["equivalence_record_id"] != evidence[
                    "equivalence_record_id"]:
                raise ValueError("candidate equivalence ID is stale")
            eq_body = evidence["body"]
            candidate_spec_binding = eq_body["candidate"]
            reference_spec_binding = eq_body["reference"]
            if (
                    candidate_spec_binding["sha256"] != hashlib.sha256(
                        output_raw).hexdigest() or
                    candidate_spec_binding["byte_length"] != len(output_raw) or
                    candidate_spec_binding["schema"] != output_spec["schema"] or
                    candidate_spec_binding["indexing"] != output_spec["indexing"]):
                raise ValueError("equivalence evidence compares a different candidate")
            reference_artifact = presentation["artifact"]
            if any(
                    reference_spec_binding[field] != reference_artifact[field]
                    for field in (
                        "sha256", "byte_length", "schema", "indexing")):
                raise ValueError("equivalence evidence compares a different reference")
            if eq_body["categorical_profile"] != verified[
                    "blocking_profile"]:
                raise ValueError("equivalence evidence uses the wrong profile")
            derived = _exact_disposition(evidence)
        else:
            derived = "UNRESOLVED"
        if disposition["outcome"] != derived:
            raise ValueError("novelty disposition outcome is not mechanically derived")
        derived_outcomes.append(derived)
    if seen != set(expected_items):
        raise ValueError("novelty dossier does not disposition every source-local item")

    all_bound = (
        bound_source_count == len(_SOURCE_IDS) and literature_bound)
    mechanical, claim_status = _reference_status(
        body["dispositions"], all_bound, expected_inventory_validation,
        expected_literature_validation)
    if body["mechanical_reference_status"] != mechanical:
        raise ValueError("mechanical novelty status is stale")
    if body["claim_status"] != claim_status:
        raise ValueError("reference-scoped novelty status is stale")
    return document


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="validate a candidate-scoped novelty dossier")
    parser.add_argument("document")
    parser.add_argument("--root", required=True)
    parser.add_argument("--repo", default=REPO)
    args = parser.parse_args(argv)
    document = CANDIDATE._load_json_bytes(
        open(args.document, "rb").read(),
        "novelty dossier", allow_float=False)
    validate_dossier(document, root=args.root, repo=args.repo)
    print("novelty dossier: %s (%s)" % (
        document["dossier_id"], document["body"]["claim_status"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
