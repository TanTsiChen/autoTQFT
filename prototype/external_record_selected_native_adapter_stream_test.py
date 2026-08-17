"""Focused adversarial controls for the selected native-adapter stream.

The small synthetic run is not external-source evidence and its replay doubles
are not independent scientific implementations.  Its purpose is to exercise
streaming order, joins, accounting, authority ceilings, compact receipt
finalization, and the GHY-annex exclusion without external I/O.  The exact
2,745 + 677 + 426 snapshot quantifier belongs only to the real full harness.
"""

import copy
import hashlib
import os
import tempfile

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import external_record_selected_native_adapter_stream as STREAM
import external_record_union_selector as SELECTOR
import source_universe as SOURCE


FOCUSED_SOURCE_RECORD_COUNTS = {
    "anyonwiki": 2,
    "gannon_hoehn": 3,
    "kac": 2,
}


def _expect_rejected(callable_, text):
    try:
        callable_()
    except STREAM.ExternalRecordSelectedNativeAdapterStreamRejected as exc:
        assert text in str(exc), (text, str(exc))
    else:
        raise AssertionError("selected native-adapter stream failed open: " + text)


def _registry_without_replays():
    return {
        "schema": "sources-manifest@v3",
        "source_roles": {
            "external_database_membership_sources": [
                "anyonwiki", "gannon_hoehn", "kac"],
        },
        "sources": {
            "anyonwiki": {
                "public_membership_snapshot": {
                    "identity": "synthetic-anyonwiki-membership@v1",
                    "sha256": "a" * 64,
                },
            },
            "gannon_hoehn": {
                "tree_root_contract": {
                    "id": "synthetic-ghy-legacy-capture-root@v1",
                },
                "tree_sha256": "b" * 64,
            },
            "kac": {
                "source_capture_snapshot": {
                    "schema": "SyntheticKacSourceCapture@v1",
                    "sha256": "c" * 64,
                },
            },
        },
    }


def _record_identity(source_id, index):
    if source_id == "anyonwiki":
        return (
            "anyonwiki:synthetic-record:%04d" % index,
            "synthetic-anyon/%04d" % index,
        )
    if source_id == "gannon_hoehn":
        return (
            "gannon_hoehn:synthetic-record:%04d" % index,
            "synthetic-ghy-%04d" % index,
        )
    level = index + 1
    return (
        "KAC:synthetic-query-v1:A:1:%04d" % level,
        "A1_%d" % level,
    )


def _universe(source_id, count, artifact_root, registry):
    shared_item_id = source_id + ":synthetic-shared-source-item"
    records = []
    for index in range(count):
        record_id, locator = _record_identity(source_id, index)
        records.append({
            "record_id": record_id,
            "record_kind": "source_metadata_record",
            "source_locator": locator,
            "raw_item_ids": [shared_item_id],
            "source_identity_assertions": [],
            "source_diagnostics": [],
            "parent_record_ids": [],
            "parse_state": "SOURCE_PRESENT_PARSED",
            "comparison_mappings": [{
                "mapping_id": record_id + ":unavailable-exact-presentation",
                "mapping_kind": "exact_presentation",
                "state": "UNAVAILABLE",
                "reason": "EXACT_RECONSTRUCTION_UNAVAILABLE",
            }],
        })
    records.sort(key=lambda row: row["record_id"])
    source_items = [{
        "item_id": shared_item_id,
        "relative_path": "synthetic-shared-source.raw",
        "byte_length": 1,
        "sha256": "d" * 64,
        "classification": "record_payload",
        "record_ids": [row["record_id"] for row in records],
    }]
    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": source_id,
        "universe_role": "external_source",
        "snapshot": SOURCE.source_snapshot_from_registry(source_id, registry),
        "universe_definition_id": "synthetic-%s-universe-v1" % source_id,
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": 1,
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": source_items,
        "records": records,
    }
    return SOURCE.seal_source_universe(
        body, artifact_root=artifact_root, source_registry=registry)


def _fixture(root):
    registry = _registry_without_replays()
    roots = {
        source_id: os.path.join(root, source_id)
        for source_id in SELECTOR.MEMBERSHIP_SOURCES
    }
    for path in roots.values():
        os.makedirs(path)
    universes = []
    for source_id in SELECTOR.MEMBERSHIP_SOURCES:
        universe = _universe(
            source_id, FOCUSED_SOURCE_RECORD_COUNTS[source_id],
            roots[source_id], registry)
        universes.append(universe)
        enumeration = universe["body"]["enumeration"]
        registry["sources"][source_id]["source_universe_replay"] = {
            "schema": universe["schema"],
            "universe_id": universe["universe_id"],
            "universe_definition_id": universe["body"][
                "universe_definition_id"],
            "source_item_count": enumeration["source_item_count"],
            "source_record_count": enumeration["source_record_count"],
            "universe_enumeration_complete": True,
            "independent_replay_complete": True,
        }
    selection = SELECTOR.select_external_record_union(
        universes, source_registry=registry, artifact_roots=roots)
    return registry, roots, universes, selection


def _artifact(artifacts, schema, raw, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    assert prior is None or prior == raw
    artifacts[reference["artifact_id"]] = raw
    return reference


def _ghy_occurrence_id(record_id):
    digest = hashlib.sha256(CI.canonical_bytes([
        "synthetic-ghy-legacy-occurrence@v1", record_id,
    ])).hexdigest()
    return "gannon_hoehn:legacy-record-sha256-" + digest


class _Candidate:
    __slots__ = ("_raw", "_closure", "_extra_closure_artifact")

    def __init__(self, profile, closure, *, extra_closure_artifact=False):
        self._raw = CI.canonical_bytes(profile)
        self._closure = dict(closure)
        self._extra_closure_artifact = extra_closure_artifact
        NATIVE.loads_exact_profile(self._raw)
        NATIVE.validate_artifact_closure(profile, self._closure)

    @property
    def profile_raw(self):
        return bytes(self._raw)

    def artifact_closure(self):
        closure = {
            key: bytes(value) for key, value in self._closure.items()
        }
        if self._extra_closure_artifact:
            raw = CI.canonical_bytes({
                "schema": "synthetic-unreferenced-closure-artifact@v1",
            })
            reference = NATIVE.artifact_reference(
                "synthetic-unreferenced-closure-artifact@v1", raw)
            closure[reference["artifact_id"]] = raw
        return closure


def _candidate(
        source_id, universe, record, *, wrong_record=False,
        extra_closure_artifact=False):
    record_id = record["record_id"]
    artifacts = {}
    snapshot = _artifact(
        artifacts, "synthetic-source-snapshot@v1",
        CI.canonical_bytes(universe["body"]["snapshot"]))
    if source_id == "anyonwiki":
        local_id = record_id
        locator = NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + record_id.replace(":", "/"))
        source_record_body = dict(record)
        if wrong_record:
            source_record_body["source_locator"] += "-wrong"
        source_record_schema = "source-local-record@v1"
    elif source_id == "gannon_hoehn":
        local_id = _ghy_occurrence_id(record_id)
        locator = NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "legacy-listing-locator/" + record["source_locator"])
        source_record_body = {
            "schema": "ghy-native-legacy-successor-record@v1-candidate",
            "legacy_record_id": record_id,
            "legacy_record_kind": record["record_kind"],
            "legacy_parse_state": record["parse_state"],
            "legacy_record": record,
            "source_locator": record["source_locator"],
            "source_local_occurrence_id": local_id,
            "legacy_raw_item_ids": record["raw_item_ids"],
            "listing_anchors": [],
            "endpoint_receipts": [],
            "successor_record_kind": "GHY_LISTED_MTC_ENDPOINT_RECORD",
            "endpoint_availability_state": "SOURCE_PRESENT",
        }
        source_record_schema = source_record_body["schema"]
    else:
        local_id = "kac:" + record_id.split(":", 1)[1]
        locator = NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + "/".join(local_id.split(":")[1:]))
        level = int(record_id.rsplit(":", 1)[1])
        source_record_body = {
            "source_record_id": record_id,
            "query": {
                "algebra_type": "A",
                "lie_rank": 1,
                "level": level,
            },
            "capture_depth": "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW",
            "observations": {},
        }
        source_record_schema = "kac-source-record@v1-candidate"
    source_record = _artifact(
        artifacts, source_record_schema,
        CI.canonical_bytes(source_record_body))
    occurrence = NATIVE.build_source_occurrence(
        source_id, local_id, locator, snapshot, source_record)
    bindings = {}
    for role in (
            "parse_envelope", "source_schema", "source_adapter",
            "semantic_profile"):
        binding_body = {
            "schema": "synthetic-%s-binding@v1" % role,
            "role": role,
        }
        if role == "parse_envelope":
            binding_body["semantic_scope"] = "synthetic-focused-control"
        raw = CI.canonical_bytes(binding_body)
        bindings[role] = _artifact(
            artifacts, "synthetic-%s-binding@v1" % role, raw)
    shared_raw = b"same raw field bytes across every selected record\n"
    raw_reference = _artifact(
        artifacts, "synthetic-shared-raw-field@v1", shared_raw,
        media_type="text/plain")
    field_key = (
        "construction/pinned-source-query-links"
        if source_id == "kac" else "field/value")
    item_key = (
        "construction:pinned-source-query-links"
        if source_id == "kac" else "field:value")
    raw_field = NATIVE.build_raw_field(
        occurrence, bindings, field_key, record["raw_item_ids"][0],
        NATIVE.build_field_locator(
            "source-specific-logical-key@v1", field_key),
        raw_reference)
    item = NATIVE.build_non_assertion_item(
        occurrence, bindings, item_key, "SOURCE_METADATA_NONASSERTION",
        [field_key], [raw_field["raw_field_id"]],
        detail_profile="synthetic-source-metadata@v1-candidate")
    profile = NATIVE.build_profile(
        source_occurrence=occurrence, bindings=bindings,
        raw_fields=[raw_field], items=[item],
        adapter_declared_native_item_keys=[item_key],
        adapter_declared_raw_field_occurrence_keys=[field_key],
        adapter_declared_source_field_occurrence_keys=[field_key])
    return _Candidate(
        profile, artifacts,
        extra_closure_artifact=extra_closure_artifact)


def _legacy_projection():
    return {
        "schema": "ghy-native-legacy-successor-projection@v1-candidate",
        "body": {
            "source_id": "gannon_hoehn",
            "temporal_scope": "legacy_capture_only",
            "claim_boundaries": {
                "source_correctness_authority": False,
                "mapping_authority": False,
                "writer_authority": False,
                "product_authority": False,
            },
        },
    }


class _Primary:
    def __init__(self, source_id, universe, log, *, wrong_first=False,
                 extra_closure_first=False, projection=None):
        self._source_id = source_id
        self._universe = universe
        self._records = {
            row["record_id"]: row for row in universe["body"]["records"]
        }
        self._log = log
        self._wrong_first = wrong_first
        self._extra_closure_first = extra_closure_first
        self._first_id = tuple(sorted(self._records))[0]
        self.projection = projection

    def supported_record_ids(self):
        return tuple(sorted(self._records))

    def build(self, record_id):
        self._log.append((self._source_id, record_id))
        return _candidate(
            self._source_id, self._universe, self._records[record_id],
            wrong_record=self._wrong_first and record_id == self._first_id,
            extra_closure_artifact=(
                self._extra_closure_first and record_id == self._first_id))

    def build_current_global(self):
        raise AssertionError("GHY current-support global API was reached")

    def build_current_membership(self, _source_locator):
        raise AssertionError("GHY current-support membership API was reached")

    def current_membership_locators(self):
        raise AssertionError("GHY current-support locator API was reached")


class _AnyonIndependent:
    def __init__(
            self, log, *, grant_key=None, wrong_semantic_scope=False,
            bool_count=False):
        self._log = log
        self._grant_key = grant_key
        self._wrong_semantic_scope = wrong_semantic_scope
        self._bool_count = bool_count

    def replay(self, profile_raw, closure):
        profile = NATIVE.loads_exact_profile(profile_raw)
        NATIVE.validate_artifact_closure(profile, closure)
        body = profile["body"]
        self._log.append((
            "anyonwiki", body["source_occurrence"][
                "source_local_occurrence_id"]))
        accounting = body["item_accounting"]
        summary = {
            "source_id": "anyonwiki",
            "source_local_occurrence_id": body["source_occurrence"][
                "source_local_occurrence_id"],
            "semantic_scope": (
                "synthetic-wrong-scope" if self._wrong_semantic_scope else
                "synthetic-focused-control"),
            "assertion_item_count": accounting["assertion_item_count"],
            "non_assertion_item_count": accounting[
                "non_assertion_item_count"],
            "raw_field_count": (
                True if self._bool_count else accounting["raw_field_count"]),
            "category_reference_role_granted": False,
            "novelty_role_granted": False,
            "writer_authority_granted": False,
            "product_authority_granted": False,
        }
        if self._grant_key is not None:
            summary[self._grant_key] = True
        return summary


class _GHYIndependent:
    def __init__(self, ids, log, projection, *, fail_mid_replay=False):
        self._ids = ids
        self._log = log
        self.projection = projection
        self._fail_record_id = ids[len(ids) // 2] if fail_mid_replay else None

    def supported_record_ids(self):
        return self._ids

    def replay(self, record_id, candidate):
        if record_id == self._fail_record_id:
            raise RuntimeError("synthetic mid-ordinal independent failure")
        profile = NATIVE.loads_exact_profile(candidate.profile_raw)
        NATIVE.validate_artifact_closure(
            profile, candidate.artifact_closure())
        self._log.append(("gannon_hoehn", record_id))
        return profile

    def replay_current_global(self, _candidate):
        raise AssertionError("GHY current-support global replay was reached")

    def replay_current_membership(self, _source_locator, _candidate):
        raise AssertionError("GHY current-support membership replay was reached")


class _KacIndependent:
    def __init__(
            self, log, *, wrong_counts=False, wrong_capture_depth=False,
            grant_authority=False, bool_count=False):
        self._log = log
        self._wrong_counts = wrong_counts
        self._wrong_capture_depth = wrong_capture_depth
        self._grant_authority = grant_authority
        self._bool_count = bool_count

    def replay(self, profile_raw, closure):
        profile = NATIVE.loads_exact_profile(profile_raw)
        NATIVE.validate_artifact_closure(profile, closure)
        body = profile["body"]
        local_id = body["source_occurrence"]["source_local_occurrence_id"]
        record_id = "KAC:" + local_id.split(":", 1)[1]
        self._log.append(("kac", record_id))
        return {
            "source_id": "kac",
            "source_record_id": record_id,
            "capture_depth": (
                "FULL_S_AND_FUSION_REQUESTED"
                if self._wrong_capture_depth else
                "METADATA_ONLY_OUTSIDE_FULL_DATA_WINDOW"),
            "observation_count": 0,
            "observation_field_occurrence_count": 0,
            "construction_metadata_occurrence_count": (
                True if self._bool_count else 1),
            "native_item_count": len(body["items"]) + (
                1 if self._wrong_counts else 0),
            "raw_field_count": body["item_accounting"]["raw_field_count"],
            "assertion_count": body["item_accounting"][
                "assertion_item_count"],
            "non_assertion_count": body["item_accounting"][
                "non_assertion_item_count"],
            "all_source_field_occurrences_accounted_once": True,
            "all_present_raw_occurrences_assigned_once": True,
            "finite_projection_is_capability_boundary": False,
            "source_correctness_authority_granted": self._grant_authority,
            "exact_s_reconstruction_authority_granted": False,
            "category_mapping_or_equivalence_authority_granted": False,
            "external_error_authority_granted": False,
            "native_profile_reproduction_authority_granted": False,
            "release_authority_granted": False,
            "writer_authority_granted": False,
            "product_authority_granted": False,
            "external_union_authority_granted": False,
        }


def _sessions(universes, build_log, replay_log, *, wrong_anyon=False,
              extra_closure_first=False, anyon_grant_key=None,
              wrong_semantic_scope=False, anyon_bool_count=False,
              wrong_kac_counts=False,
              wrong_kac_capture_depth=False, wrong_kac_authority=False,
              kac_bool_count=False, fail_mid_replay=False,
              ghy_projection=None):
    by_source = {
        universe["body"]["source_id"]: universe for universe in universes
    }
    projection = ghy_projection or _legacy_projection()
    primary = {
        source_id: _Primary(
            source_id, by_source[source_id], build_log,
            wrong_first=wrong_anyon and source_id == "anyonwiki",
            extra_closure_first=(
                extra_closure_first and source_id == "anyonwiki"),
            projection=(projection if source_id == "gannon_hoehn" else None))
        for source_id in SELECTOR.MEMBERSHIP_SOURCES
    }
    independent = {
        "anyonwiki": _AnyonIndependent(
            replay_log, grant_key=anyon_grant_key,
            wrong_semantic_scope=wrong_semantic_scope,
            bool_count=anyon_bool_count),
        "gannon_hoehn": _GHYIndependent(
            primary["gannon_hoehn"].supported_record_ids(), replay_log,
            projection, fail_mid_replay=fail_mid_replay),
        "kac": _KacIndependent(
            replay_log, wrong_counts=wrong_kac_counts,
            wrong_capture_depth=wrong_kac_capture_depth,
            grant_authority=wrong_kac_authority,
            bool_count=kac_bool_count),
    }
    return primary, independent


def main():
    with tempfile.TemporaryDirectory() as root:
        registry, roots, universes, selection = _fixture(root)
        build_log = []
        replay_log = []
        primary, independent = _sessions(
            universes, build_log, replay_log)
        compact_receipts = []
        closure_validation_count = 0
        original_validate_closure = NATIVE.validate_artifact_closure
        original_finalize = STREAM._finalize_compact_receipts

        def count_closure_validation(*args, **kwargs):
            nonlocal closure_validation_count
            closure_validation_count += 1
            return original_validate_closure(*args, **kwargs)

        def capture_finalize(receipts, *args, **kwargs):
            compact_receipts.extend(copy.deepcopy(receipts))
            return original_finalize(receipts, *args, **kwargs)

        NATIVE.validate_artifact_closure = count_closure_validation
        STREAM._finalize_compact_receipts = capture_finalize
        try:
            result = STREAM.stream_selected_native_adapters(
                selection, universes, source_registry=registry,
                artifact_roots=roots, primary_sessions=primary,
                independent_sessions=independent)
        finally:
            STREAM._finalize_compact_receipts = original_finalize
            NATIVE.validate_artifact_closure = original_validate_closure
        expected_order = [
            (row["source_id"], row["record_id"])
            for row in selection["body"]["selection_core"][
                "record_identities"]
        ]
        assert build_log == expected_order
        assert replay_log == expected_order
        assert closure_validation_count == 2 * len(expected_order)
        assert len(compact_receipts) == len(expected_order)
        assert result["source_record_counts"] == (
            FOCUSED_SOURCE_RECORD_COUNTS)
        assert result["total_record_count"] == sum(
            FOCUSED_SOURCE_RECORD_COUNTS.values())
        assert not any(result["authority_grants"].values())
        assert result["execution_contract"][
            "compact_identity_receipts_retained_until_finalize"] is True
        assert result["execution_contract"][
            "full_profile_or_closure_batch_retained"] is False
        assert result["execution_contract"][
            "shared_artifact_raw_item_or_equal_bytes_deduplicated"] is False

        # Finalization is an exact ordinal comparison over the full compact
        # receipt vector, not an aggregate-hash-only success condition.
        (
            core, projection_by_id, membership_by_projection, _expected_ids,
        ) = STREAM._selection_membership_tables(selection)

        def finalize(receipts):
            return original_finalize(
                receipts, core, projection_by_id, membership_by_projection)

        adjacent_swap = copy.deepcopy(compact_receipts)
        adjacent_swap[0], adjacent_swap[1] = (
            adjacent_swap[1], adjacent_swap[0])
        _expect_rejected(
            lambda: finalize(adjacent_swap), "exact selector ordinal")

        middle_omit = copy.deepcopy(compact_receipts)
        middle_omit.pop(len(middle_omit) // 2)
        _expect_rejected(
            lambda: finalize(middle_omit), "every selector ordinal")

        duplicate = copy.deepcopy(compact_receipts)
        middle = len(duplicate) // 2
        duplicate[middle] = copy.deepcopy(duplicate[middle - 1])
        _expect_rejected(
            lambda: finalize(duplicate), "exact selector ordinal")

        for key, label in (
                ("source_occurrence_id", "source occurrence"),
                ("profile_id", "profile"),
                ("raw_field_ids", "raw field"),
                ("item_ids", "native item")):
            reused_logical_ids = copy.deepcopy(compact_receipts)
            reused_logical_ids[1][key] = copy.deepcopy(
                reused_logical_ids[0][key])
            _expect_rejected(
                lambda receipts=reused_logical_ids: finalize(receipts),
                label + " identity is reused")

        # The replay envelope is independently bound in addition to the
        # membership-core selection ID.  A consistently reminted envelope over
        # forged replay evidence must fail against the supplied universes.
        forged = copy.deepcopy(selection)
        forged["body"]["replay_evidence"][
            "membership_registry_projection_sha256"] = "0" * 64
        forged["envelope_id"] = SELECTOR._envelope_id(
            forged["selection_id"], forged["body"])
        assert SELECTOR.validate_selection_envelope(forged) == forged
        primary, independent = _sessions(universes, [], [])
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            forged, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent), "selector failed exact replay")

        # Primary support is exact ordered selector-domain equality.  A
        # session cannot silently reorder an otherwise identical ID set.
        support_build_log = []
        primary, independent = _sessions(
            universes, support_build_log, [])
        anyon_ids = primary["anyonwiki"].supported_record_ids()
        primary["anyonwiki"].supported_record_ids = (
            lambda: tuple(reversed(anyon_ids)))
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "native support differs from selector membership")
        assert support_build_log == []

        # Exact selector/native binding fails on the first ordinal and returns
        # no partial summary.
        primary, independent = _sessions(
            universes, [], [], wrong_anyon=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent), "AnyonWiki native occurrence")

        # A changed closure is independently rejected after primary
        # construction validated the original complete closure.
        primary, independent = _sessions(
            universes, [], [], extra_closure_first=True)
        try:
            STREAM.stream_selected_native_adapters(
                selection, universes, source_registry=registry,
                artifact_roots=roots, primary_sessions=primary,
                independent_sessions=independent)
        except NATIVE.NativeClaimProfileRejected:
            pass
        else:
            raise AssertionError(
                "unreferenced closure artifact passed independent replay")

        # A mid-stream independent exception never reaches finalization and
        # therefore cannot produce a smaller result labelled complete.
        failed_build_log = []
        finalize_calls = 0
        primary, independent = _sessions(
            universes, failed_build_log, [], fail_mid_replay=True)

        def forbidden_finalize(*args, **kwargs):
            nonlocal finalize_calls
            finalize_calls += 1
            return original_finalize(*args, **kwargs)

        STREAM._finalize_compact_receipts = forbidden_finalize
        try:
            try:
                STREAM.stream_selected_native_adapters(
                    selection, universes, source_registry=registry,
                    artifact_roots=roots, primary_sessions=primary,
                    independent_sessions=independent)
            except RuntimeError as exc:
                assert "mid-ordinal independent failure" in str(exc)
            else:
                raise AssertionError(
                    "mid-ordinal independent failure returned a summary")
        finally:
            STREAM._finalize_compact_receipts = original_finalize
        assert len(failed_build_log) > 1
        assert finalize_calls == 0

        # All four AnyonWiki role/authority grants are individually false;
        # role names without the word "authority" cannot evade the ceiling.
        for grant_key in STREAM._ANYON_FALSE_GRANT_KEYS:
            primary, independent = _sessions(
                universes, [], [], anyon_grant_key=grant_key)
            _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
                selection, universes, source_registry=registry,
                artifact_roots=roots, primary_sessions=primary,
                independent_sessions=independent),
                "AnyonWiki independent replay summary")

        # Python bool is a subclass of int; exact count joins must reject it.
        primary, independent = _sessions(
            universes, [], [], anyon_bool_count=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "strict nonnegative integer")

        # The AnyonWiki semantic scope is joined to the exact parse-envelope
        # artifact rather than trusted from the replay summary.
        primary, independent = _sessions(
            universes, [], [], wrong_semantic_scope=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "AnyonWiki independent accounting differs from primary")

        # Independent Kac terminal counts are joined to the primary profile,
        # not accepted merely because the source record ID matches.
        primary, independent = _sessions(
            universes, [], [], wrong_kac_counts=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "Kac independent accounting differs from primary")

        # Kac capture metadata is joined to the exact source record, and its
        # counts are strict integers rather than bool-compatible numerics.
        primary, independent = _sessions(
            universes, [], [], wrong_kac_capture_depth=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "Kac independent accounting differs from primary")
        primary, independent = _sessions(
            universes, [], [], kac_bool_count=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "strict nonnegative integer")

        # One Kac replay authority bit cannot be promoted to true.
        primary, independent = _sessions(
            universes, [], [], wrong_kac_authority=True)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent),
            "Kac independent replay summary")

        # A current-support-shaped GHY session is rejected before any build;
        # no current-global or current-membership API is reachable.
        annex_projection = _legacy_projection()
        annex_projection["body"]["annex_role"] = "VALIDATION_SUPPORT_ANNEX"
        annex_projection["body"]["temporal_scope"] = "current_support"
        primary, independent = _sessions(
            universes, [], [], ghy_projection=annex_projection)
        _expect_rejected(lambda: STREAM.stream_selected_native_adapters(
            selection, universes, source_registry=registry,
            artifact_roots=roots, primary_sessions=primary,
            independent_sessions=independent), "not the no-authority legacy lane")

        # The local terminal checker independently rejects one duplicated raw
        # leaf even before a source-specific replay is attempted.
        first_universe = universes[0]
        first_record = first_universe["body"]["records"][0]
        candidate = _candidate("anyonwiki", first_universe, first_record)
        profile = NATIVE.loads_exact_profile(candidate.profile_raw)
        duplicated = copy.deepcopy(profile)
        duplicated["body"]["items"][0]["raw_field_ids"].append(
            duplicated["body"]["raw_fields"][0]["raw_field_id"])
        _expect_rejected(
            lambda: STREAM._assert_raw_terminal_accounting(duplicated),
            "exactly-once terminal partition")

    print(
        "external_record_selected_native_adapter_stream_test=PASS "
        "all synthetic selector ordinals streamed; selector/envelope/native "
        "joins, authority ceilings, raw terminals, compact finalize, and "
        "GHY annex exclusion fail closed")


if __name__ == "__main__":
    main()
