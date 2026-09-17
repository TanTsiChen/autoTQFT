"""Claim-scoped selector for the frozen three-source external-record union.

The denominator is the disjoint union of records in exactly three already
validated, registry-pinned source-universe documents.  It is never assembled
from a directory of native profiles, source labels, fingerprints, current web
pages, or cross-time relations.  In particular, GHY current semantic-support
profiles are validation annex evidence and cannot enter this selector.

This candidate performs exact structural selection only.  It grants no source
authentication, source-universe completeness, scientific verdict, native-
profile reproduction, mapping, admission, writer, or product authority.
"""

import hashlib

from autotqft.evidence import exact_json as CI
import source_universe as SOURCE


SCHEMA = "external-record-union-selection@v1-candidate"
MEMBERSHIP_PROJECTION_SCHEMA = (
    "external-source-record-membership@v1-candidate")
AUTHORITY = (
    "claim_scoped_exact_external_record_union_selection_no_source_"
    "authentication_no_completeness_no_verdict_no_admission_no_writer_no_"
    "product")
SELECTION_ROLE = "EXTERNAL_RECORD_UNION_DENOMINATOR_CANDIDATE"
ANNEX_ROLE = "VALIDATION_SUPPORT_ANNEX"

MEMBERSHIP_SOURCES = ("anyonwiki", "gannon_hoehn", "kac")


class ExternalRecordUnionRejected(ValueError):
    """The requested denominator is not the exact pinned three-source union."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalRecordUnionRejected(
            "external record-union input is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _membership_projection_id(body):
    digest = _sha256(
        b"autoTQFT\0external-source-record-membership@v1-candidate\0" +
        CI.canonical_bytes(body))
    return "external-source-record-membership-sha256:" + digest


def _selection_core_id(core):
    digest = _sha256(
        b"autoTQFT\0external-record-union-selection-core@v1-candidate\0" +
        CI.canonical_bytes(core))
    return "external-record-union-selection-sha256:" + digest


def _envelope_id(selection_id, body):
    digest = _sha256(
        b"autoTQFT\0external-record-union-selection-envelope@v1-candidate\0" +
        CI.canonical_bytes([selection_id, body]))
    return "external-record-union-selection-envelope-sha256:" + digest


def _claim_boundaries():
    return {
        "source_authentication_authority": False,
        "source_universe_completeness_authority": False,
        "native_profile_completeness_authority": False,
        "native_profile_reproduction_authority": False,
        "exact_category_mapping_authority": False,
        "scientific_verdict_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _validate_membership_projection(document):
    """Validate one self-contained source-membership projection.

    The projection deliberately excludes comparison mappings, parse state,
    validation-derived artifacts, and the full source-universe identity.  Its
    only claim is which source-local record identities belong to one pinned
    source snapshot under one universe definition.
    """
    exact = _copy_exact(document)
    if set(exact) != {"schema", "membership_projection_id", "body"}:
        raise ExternalRecordUnionRejected(
            "source-membership projection shape changed")
    if exact["schema"] != MEMBERSHIP_PROJECTION_SCHEMA:
        raise ExternalRecordUnionRejected(
            "source-membership projection schema changed")
    body = exact["body"]
    if not isinstance(body, dict) or set(body) != {
            "source_id", "snapshot", "universe_definition_id",
            "record_memberships", "enumeration"}:
        raise ExternalRecordUnionRejected(
            "source-membership projection body shape changed")
    source_id = body["source_id"]
    if source_id not in MEMBERSHIP_SOURCES:
        raise ExternalRecordUnionRejected(
            "source-membership projection names an unselected source")
    if not isinstance(body["snapshot"], dict) or not body["snapshot"]:
        raise ExternalRecordUnionRejected(
            "source-membership projection snapshot is absent")
    if (
            not isinstance(body["universe_definition_id"], str) or
            not body["universe_definition_id"]):
        raise ExternalRecordUnionRejected(
            "source-membership projection definition is absent")

    memberships = body["record_memberships"]
    if not isinstance(memberships, list):
        raise ExternalRecordUnionRejected(
            "source-membership records are not a list")
    keys = []
    for row in memberships:
        if not isinstance(row, dict) or set(row) != {
                "record_id", "source_locator"}:
            raise ExternalRecordUnionRejected(
                "source-membership record shape changed")
        if (
                not isinstance(row["record_id"], str) or
                not row["record_id"] or
                not isinstance(row["source_locator"], str) or
                not row["source_locator"]):
            raise ExternalRecordUnionRejected(
                "source-membership record identity is empty")
        keys.append(row["record_id"])
    if keys != sorted(keys):
        raise ExternalRecordUnionRejected(
            "source-membership records are not canonically ordered")
    if len(keys) != len(set(keys)):
        raise ExternalRecordUnionRejected(
            "source-membership record identity is duplicated")
    expected_enumeration = {
        "source_record_count": len(memberships),
        "deduplicated_before_accounting": False,
    }
    if body["enumeration"] != expected_enumeration:
        raise ExternalRecordUnionRejected(
            "source-membership enumeration is stale")
    if exact["membership_projection_id"] != _membership_projection_id(body):
        raise ExternalRecordUnionRejected(
            "source-membership projection identity is stale")
    return exact


def _build_membership_projection(universe):
    body = universe["body"]
    projection_body = {
        "source_id": body["source_id"],
        "snapshot": _copy_exact(body["snapshot"]),
        "universe_definition_id": body["universe_definition_id"],
        "record_memberships": [{
            "record_id": record["record_id"],
            "source_locator": record["source_locator"],
        } for record in body["records"]],
        "enumeration": {
            "source_record_count": len(body["records"]),
            "deduplicated_before_accounting": False,
        },
    }
    return _validate_membership_projection({
        "schema": MEMBERSHIP_PROJECTION_SCHEMA,
        "membership_projection_id": _membership_projection_id(
            projection_body),
        "body": projection_body,
    })


def _reject_annex(document):
    """Reject an annex before generic source-universe validation obscures it."""
    if not isinstance(document, dict):
        return
    body = document.get("body")
    containers = [document]
    if isinstance(body, dict):
        containers.append(body)
    for container in containers:
        if container.get("annex_role") == ANNEX_ROLE:
            raise ExternalRecordUnionRejected(
                "VALIDATION_SUPPORT_ANNEX cannot enter the record-union "
                "denominator")
        boundaries = container.get("claim_boundaries")
        if not isinstance(boundaries, dict):
            continue
        if boundaries.get("external_union_membership_authority") is False:
            raise ExternalRecordUnionRejected(
                "an entry with external_union_membership_authority=false "
                "cannot enter the record-union denominator")
        if boundaries.get("external_union_membership_authority") is True:
            raise ExternalRecordUnionRejected(
                "an input cannot self-grant external-union membership authority")


def _validate_registry(source_registry):
    if not isinstance(source_registry, dict):
        raise ExternalRecordUnionRejected("source registry is not an object")
    if source_registry.get("schema") != "sources-manifest@v3":
        raise ExternalRecordUnionRejected("source registry schema is stale")
    roles = source_registry.get("source_roles")
    if not isinstance(roles, dict) or roles.get(
            "external_database_membership_sources") != list(MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "source registry does not select exactly the three external databases")
    sources = source_registry.get("sources")
    if not isinstance(sources, dict) or not set(MEMBERSHIP_SOURCES).issubset(
            sources):
        raise ExternalRecordUnionRejected(
            "source registry omitted or renamed a selected external database")
    for source_id in MEMBERSHIP_SOURCES:
        replay = sources[source_id].get("source_universe_replay")
        if not isinstance(replay, dict):
            raise ExternalRecordUnionRejected(
                "%s lacks a pinned source-universe replay" % source_id)
        if not isinstance(replay.get("universe_definition_id"), str) or not (
                replay["universe_definition_id"]):
            raise ExternalRecordUnionRejected(
                "%s source-universe definition is absent" % source_id)
        if replay.get("universe_enumeration_complete") is not True:
            raise ExternalRecordUnionRejected(
                "%s source-universe enumeration is not replayed complete" %
                source_id)
        if replay.get("independent_replay_complete") is not True:
            raise ExternalRecordUnionRejected(
                "%s source-universe lacks independent replay" % source_id)
    return source_registry


def _membership_registry_projection(source_registry):
    """Project replay-sensitive membership-source pins, excluding support data."""
    sources = source_registry["sources"]
    projection = {
        "schema": source_registry["schema"],
        "external_database_membership_sources": list(MEMBERSHIP_SOURCES),
        "membership_source_bindings": [],
    }
    for source_id in MEMBERSHIP_SOURCES:
        replay = sources[source_id]["source_universe_replay"]
        projection["membership_source_bindings"].append({
            "source_id": source_id,
            "snapshot": SOURCE.source_snapshot_from_registry(
                source_id, source_registry),
            "source_universe_replay": {
                key: replay[key] for key in (
                    "schema", "universe_id", "universe_definition_id",
                    "source_item_count", "source_record_count",
                    "universe_enumeration_complete",
                    "independent_replay_complete")
            },
        })
    return projection


def _registry_universe_binding(source_registry, universe):
    body = universe["body"]
    source_id = body["source_id"]
    replay = source_registry["sources"][source_id]["source_universe_replay"]
    enumeration = body["enumeration"]
    actual = {
        "schema": universe["schema"],
        "universe_id": universe["universe_id"],
        "universe_definition_id": body["universe_definition_id"],
        "source_item_count": enumeration["source_item_count"],
        "source_record_count": enumeration["source_record_count"],
    }
    expected = {key: replay.get(key) for key in actual}
    if actual != expected:
        raise ExternalRecordUnionRejected(
            "%s source universe differs from its pinned registry binding" %
            source_id)
    return actual


def validate_selection_envelope(document):
    """Validate envelope self-consistency, never source authenticity.

    A caller can recompute every content identifier in a forged but internally
    consistent envelope.  Therefore success here grants no evidence that the
    selected records came from the pinned external sources.  Current evidence
    requires :func:`replay_selection`, which reconstructs the whole envelope
    from validated source universes and their registry pins.
    """
    exact = _copy_exact(document)
    if set(exact) != {"schema", "selection_id", "envelope_id", "body"}:
        raise ExternalRecordUnionRejected("selection document shape changed")
    if exact["schema"] != SCHEMA:
        raise ExternalRecordUnionRejected("selection schema changed")
    body = exact["body"]
    if not isinstance(body, dict) or set(body) != {
            "authority", "selection_core", "replay_evidence",
            "claim_boundaries"}:
        raise ExternalRecordUnionRejected("selection body shape changed")
    if (
            body["authority"] != AUTHORITY or
            body["claim_boundaries"] != _claim_boundaries()):
        raise ExternalRecordUnionRejected("selection authority changed")

    core = body["selection_core"]
    if not isinstance(core, dict) or set(core) != {
            "selection_role", "membership_sources",
            "membership_projections", "record_identities", "enumeration"}:
        raise ExternalRecordUnionRejected("selection core shape changed")
    if (
            core["selection_role"] != SELECTION_ROLE or
            core["membership_sources"] != list(MEMBERSHIP_SOURCES)):
        raise ExternalRecordUnionRejected("selection role or sources changed")

    raw_projections = core["membership_projections"]
    if not isinstance(raw_projections, list):
        raise ExternalRecordUnionRejected(
            "source-membership projections are not a list")
    projections = [
        _validate_membership_projection(projection)
        for projection in raw_projections
    ]
    if [projection["body"]["source_id"] for projection in projections] != list(
            MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "source-membership projections are incomplete or reordered")
    projection_by_source = {
        projection["body"]["source_id"]: projection
        for projection in projections
    }
    if len(projection_by_source) != len(MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "selection repeats a source-membership projection")

    expected_records = []
    for source_id in MEMBERSHIP_SOURCES:
        projection = projection_by_source[source_id]
        projection_id = projection["membership_projection_id"]
        expected_records.extend({
            "source_id": source_id,
            "membership_projection_id": projection_id,
            "record_id": membership["record_id"],
        } for membership in projection["body"]["record_memberships"])
    records = core["record_identities"]
    if not isinstance(records, list):
        raise ExternalRecordUnionRejected("record identities are not a list")
    for row in records:
        if not isinstance(row, dict) or set(row) != {
                "source_id", "membership_projection_id", "record_id"}:
            raise ExternalRecordUnionRejected("record identity shape changed")
    if records != expected_records:
        raise ExternalRecordUnionRejected(
            "record identities do not exactly reproduce source memberships")

    counts = {
        source_id: projection_by_source[source_id]["body"]["enumeration"][
            "source_record_count"]
        for source_id in MEMBERSHIP_SOURCES
    }
    expected_enumeration = {
        "source_count": len(MEMBERSHIP_SOURCES),
        "source_record_counts": counts,
        "total_record_count": len(expected_records),
        "deduplicated_before_accounting": False,
        "every_selected_record_identity_accounted_exactly_once": True,
    }
    if core["enumeration"] != expected_enumeration:
        raise ExternalRecordUnionRejected("selection enumeration is stale")
    if exact["selection_id"] != _selection_core_id(core):
        raise ExternalRecordUnionRejected("selection core identity is stale")

    evidence = body["replay_evidence"]
    if not isinstance(evidence, dict) or set(evidence) != {
            "membership_registry_projection_sha256", "universe_bindings"}:
        raise ExternalRecordUnionRejected("selection replay evidence changed")
    registry_digest = evidence["membership_registry_projection_sha256"]
    if (
            not isinstance(registry_digest, str) or
            len(registry_digest) != 64 or
            any(character not in "0123456789abcdef"
                for character in registry_digest)):
        raise ExternalRecordUnionRejected(
            "membership registry replay digest is malformed")
    bindings = evidence["universe_bindings"]
    if (
            not isinstance(bindings, list) or
            [row.get("source_id") for row in bindings
             if isinstance(row, dict)] != list(MEMBERSHIP_SOURCES) or
            any(not isinstance(row, dict) or set(row) != {
                "source_id", "schema", "universe_id", "universe_definition_id",
                "source_item_count", "source_record_count"}
                for row in bindings)):
        raise ExternalRecordUnionRejected(
            "selection universe bindings are incomplete or reordered")
    binding_by_source = {row["source_id"]: row for row in bindings}
    if len(binding_by_source) != len(MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected("selection repeats a source universe")
    for source_id in MEMBERSHIP_SOURCES:
        binding = binding_by_source[source_id]
        projection_body = projection_by_source[source_id]["body"]
        if any(
                not isinstance(binding[key], str) or not binding[key]
                for key in (
                    "schema", "universe_id", "universe_definition_id")):
            raise ExternalRecordUnionRejected(
                "selection contains an empty universe binding")
        if (
                not isinstance(binding["source_item_count"], int) or
                isinstance(binding["source_item_count"], bool) or
                binding["source_item_count"] < 0 or
                not isinstance(binding["source_record_count"], int) or
                isinstance(binding["source_record_count"], bool) or
                binding["source_record_count"] < 0):
            raise ExternalRecordUnionRejected(
                "selection contains an invalid universe count")
        if (
                binding["universe_definition_id"] !=
                projection_body["universe_definition_id"] or
                binding["source_record_count"] !=
                projection_body["enumeration"]["source_record_count"]):
            raise ExternalRecordUnionRejected(
                "selection replay evidence disagrees with membership core")

    if exact["envelope_id"] != _envelope_id(exact["selection_id"], body):
        raise ExternalRecordUnionRejected("selection envelope identity is stale")
    return exact


def replay_selection(
        selection, universes, *, source_registry, artifact_roots):
    """Reconstruct and exact-compare against the supplied registry-pinned inputs."""
    exact = validate_selection_envelope(selection)
    replayed = select_external_record_union(
        universes, source_registry=source_registry,
        artifact_roots=artifact_roots)
    if CI.canonical_bytes(exact) != CI.canonical_bytes(replayed):
        raise ExternalRecordUnionRejected(
            "selection envelope differs from exact replay")
    return exact


def select_external_record_union(
        universes, *, source_registry, artifact_roots):
    """Select exactly the pinned AnyonWiki, legacy-GHY, and Kac records.

    ``artifact_roots`` names the validation-derived artifact root belonging to
    each supplied source universe.  It is used only by the existing exact
    source-universe validator and is never persisted.
    """
    if isinstance(universes, (str, bytes)):
        raise ExternalRecordUnionRejected("source universes are not a sequence")
    try:
        requested = list(universes)
    except TypeError as exc:
        raise ExternalRecordUnionRejected(
            "source universes are not a finite sequence") from exc
    for document in requested:
        _reject_annex(document)
    if len(requested) != len(MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "record union requires exactly three source universes")

    registry = _copy_exact(source_registry)
    _validate_registry(registry)
    if not isinstance(artifact_roots, dict) or set(artifact_roots) != set(
            MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "artifact roots must name exactly the three membership sources")

    by_source = {}
    for supplied in requested:
        universe = _copy_exact(supplied)
        try:
            source_id = universe["body"]["source_id"]
        except (KeyError, TypeError) as exc:
            raise ExternalRecordUnionRejected(
                "source-universe identity is absent") from exc
        if source_id not in MEMBERSHIP_SOURCES:
            raise ExternalRecordUnionRejected(
                "source universe is outside the three-database union")
        if source_id in by_source:
            raise ExternalRecordUnionRejected(
                "record union repeats the %s source universe" % source_id)
        try:
            SOURCE.validate_source_universe(
                universe, artifact_root=artifact_roots[source_id],
                source_registry=registry)
        except (KeyError, TypeError, ValueError) as exc:
            raise ExternalRecordUnionRejected(
                "%s source universe failed exact validation" % source_id) from exc
        if universe["body"]["universe_role"] != "external_source":
            raise ExternalRecordUnionRejected(
                "%s is not an external source universe" % source_id)
        by_source[source_id] = universe
    if set(by_source) != set(MEMBERSHIP_SOURCES):
        raise ExternalRecordUnionRejected(
            "record union omitted or substituted an external database")

    projections = []
    bindings = []
    identities = []
    counts = {}
    for source_id in MEMBERSHIP_SOURCES:
        universe = by_source[source_id]
        projection = _build_membership_projection(universe)
        projections.append(projection)
        binding = {"source_id": source_id, **_registry_universe_binding(
            registry, universe)}
        bindings.append(binding)
        memberships = projection["body"]["record_memberships"]
        counts[source_id] = len(memberships)
        identities.extend({
            "source_id": source_id,
            "membership_projection_id": projection[
                "membership_projection_id"],
            "record_id": membership["record_id"],
        } for membership in memberships)

    core = {
        "selection_role": SELECTION_ROLE,
        "membership_sources": list(MEMBERSHIP_SOURCES),
        "membership_projections": projections,
        "record_identities": identities,
        "enumeration": {
            "source_count": len(MEMBERSHIP_SOURCES),
            "source_record_counts": counts,
            "total_record_count": len(identities),
            "deduplicated_before_accounting": False,
            "every_selected_record_identity_accounted_exactly_once": True,
        },
    }
    body = {
        "authority": AUTHORITY,
        "selection_core": core,
        "replay_evidence": {
            "membership_registry_projection_sha256": _sha256(
                CI.canonical_bytes(
                    _membership_registry_projection(registry))),
            "universe_bindings": bindings,
        },
        "claim_boundaries": _claim_boundaries(),
    }
    selection_id = _selection_core_id(core)
    return validate_selection_envelope({
        "schema": SCHEMA,
        "selection_id": selection_id,
        "envelope_id": _envelope_id(selection_id, body),
        "body": body,
    })
