"""Freeze the finite three-database reference denominator and routing plan.

The production freeze path replays the complete registry-pinned record union,
joins every occurrence to the frozen category-reference policy, and rederives
the three policy selector sets from live source evidence.  Only after those
checks does it persist one occurrence-preserving 3,848-row scope.

The rank and source-coordinate N indices are routing caches.  In particular,
different source-coordinate N keys do not prove distinctness: an exact
unit-fixing relabeling fibre must be completed by a later reviewed executor.
This module runs no candidate C4, C5, or Julia SP2 work and grants no exact
positive, unmatched, novelty, admission, release, writer, or product authority.
"""

from collections import Counter, defaultdict
import hashlib
import os
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import external_record_native_claim_profile_anyonwiki as ANYONWIKI_NATIVE
import external_record_union_selector as UNION
import source_universe as SOURCE
import three_database_category_reference_policy as POLICY


SCHEMA = "three-database-reference-scope@v1-candidate"
ACTION_PLAN_SCHEMA = "three-database-rank-n-action-plan@v1-candidate"
SCOPE_FILE = "three_database_reference_scope.json"
AUTHORITY = (
    "frozen_live_replayed_three_database_reference_scope_and_rank_n_routing_"
    "plan_no_exact_positive_no_unmatched_no_novelty_no_admission_no_release_"
    "no_writer_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "three_database_reference_scope_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/schemas/three_database_reference_scope_v1_candidate.schema.json",
    "prototype/three_database_category_reference_policy.py",
    "prototype/external_record_union_selector.py",
    "prototype/source_universe.py",
    "prototype/external_record_native_claim_profile.py",
    "prototype/external_record_native_claim_profile_anyonwiki.py",
)
_SOURCE_ORDER = tuple(UNION.MEMBERSHIP_SOURCES)
_SOURCE_COUNTS = {"anyonwiki": 2745, "gannon_hoehn": 677, "kac": 426}
_TOTAL_RECORD_COUNT = 3848
_SELECTOR_NAMES = (
    "anyonwiki_fc_positive_record_ids",
    "ghy_no_exact_comparison_record_ids",
    "kac_full_n_record_ids",
)
_SELECTOR_DERIVATIONS = {
    "anyonwiki_fc_positive_record_ids": (
        "live_anyonwiki_native_profile_fc_positive_assertion@v1"),
    "ghy_no_exact_comparison_record_ids": (
        "live_source_universe_exact_invariant_mapping_unavailable@v1"),
    "kac_full_n_record_ids": (
        "live_bound_exact_invariant_profile_contains_fusion_tensor@v1"),
}
_FALSE_AUTHORITIES = (
    "standalone_source_replay_authority",
    "source_authentication_authority",
    "source_universe_completeness_authority",
    "native_profile_completeness_authority",
    "native_profile_reproduction_authority",
    "category_equivalence_authority",
    "exact_positive_reference_authority",
    "three_database_unmatched_verdict_authority",
    "novelty_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
_GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks")

_PRODUCTION_POLICY_LOAD = POLICY.load_policy
_PRODUCTION_POLICY_EXPAND = POLICY.expand_record_assignments
_PRODUCTION_POLICY_JOIN = POLICY.validate_against_union_selection_envelope
_PRODUCTION_UNION_REPLAY = UNION.replay_selection
_PRODUCTION_UNION_SELECT = UNION.select_external_record_union
_PRODUCTION_INVARIANT_VALIDATE = SOURCE.validate_exact_reference_invariants
_PRODUCTION_NATIVE_PROFILE_VALIDATE = NATIVE.validate_profile
_PRODUCTION_ANYONWIKI_SESSION_TYPE = ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession
_PRODUCTION_ANYONWIKI_BUILD = (
    ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession.build)
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_POLICY_LOAD,
    _PRODUCTION_POLICY_EXPAND,
    _PRODUCTION_POLICY_JOIN,
    _PRODUCTION_UNION_REPLAY,
    _PRODUCTION_UNION_SELECT,
    _PRODUCTION_INVARIANT_VALIDATE,
    _PRODUCTION_NATIVE_PROFILE_VALIDATE,
    _PRODUCTION_ANYONWIKI_SESSION_TYPE,
    _PRODUCTION_ANYONWIKI_BUILD,
)

_SCOPE_FACTORY = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()


class ThreeDatabaseReferenceScopeRejected(ValueError):
    """The finite denominator, source join, or artifact is malformed."""


class ThreeDatabaseReferenceScopeUnavailable(RuntimeError):
    """Required exact source, schema, artifact, or output is unavailable."""


class ThreeDatabaseReferenceScopeDisagreement(RuntimeError):
    """Independently completed exact source/policy projections disagree."""


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "three-database reference input is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _domain_digest(domain, value):
    return _sha256(b"autoTQFT\0" + domain + b"\0" + _canonical_bytes(value))


def _has_full_hash_id(value, prefix):
    if not isinstance(value, str) or not value.startswith(prefix):
        return False
    suffix = value[len(prefix):]
    return len(suffix) == 64 and all(
        character in "0123456789abcdef" for character in suffix)


def _scope_id(body):
    return "three-database-reference-scope-sha256:" + _domain_digest(
        b"three-database-reference-scope@v1-candidate", body)


def _occurrence_projection_sha256(rows):
    return _domain_digest(
        b"three-database-reference-occurrence-projection@v1", rows)


def _record_id_set_sha256(values):
    return _domain_digest(
        b"three-database-reference-selector-record-ids@v1", values)


def _source_coordinate_n_key(fusion_tensor):
    return "source-coordinate-n-sha256:" + _domain_digest(
        b"source-coordinate-fusion-tensor-routing-key@v1", fusion_tensor)


def _action_plan_id(body):
    return "three-database-rank-n-action-plan-sha256:" + _domain_digest(
        b"three-database-rank-n-action-plan@v1-candidate", body)


def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "three-database reference-scope schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _require_repository(repo):
    roots = (
        os.path.realpath(REPO), os.path.realpath(POLICY.REPO),
        os.path.realpath(SOURCE.REPO),
        os.path.realpath(ANYONWIKI_NATIVE._REPO))
    if (
            not isinstance(repo, str) or not repo or
            any(os.path.realpath(repo) != root for root in roots)):
        raise ThreeDatabaseReferenceScopeRejected(
            "reference scope repository differs from imported production bytes")
    return roots[0]


def _implementation_binding(repo):
    root = _require_repository(repo)
    files = []
    for relative in _IMPLEMENTATION_FILES:
        path = os.path.abspath(os.path.join(root, *relative.split("/")))
        if (
                os.path.commonpath([root, path]) != root or
                os.path.islink(path) or os.path.realpath(path) != path or
                not os.path.isfile(path)):
            raise ThreeDatabaseReferenceScopeUnavailable(
                "reference-scope implementation bytes are unavailable")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise ThreeDatabaseReferenceScopeUnavailable(
                "reference-scope implementation bytes are unavailable") from exc
        files.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "three-database-reference-scope@candidate-v1",
        "files": files,
        "complete_transitive_component_closure_claimed": False,
    }


def _safe_bound_artifact(mapping, artifact_root):
    binding = mapping["artifact"]
    relative = binding["file"]
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ThreeDatabaseReferenceScopeRejected(
            "exact-invariant artifact path is not safe")
    root = os.path.realpath(artifact_root)
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            not os.path.isdir(root) or direct != resolved or
            os.path.commonpath([root, resolved]) != root or
            os.path.islink(resolved) or not os.path.isfile(resolved)):
        raise ThreeDatabaseReferenceScopeUnavailable(
            "exact-invariant artifact is unavailable below its root")
    try:
        with open(resolved, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "exact-invariant artifact cannot be read as exact JSON") from exc
    if (
            len(raw) != binding["byte_length"] or
            _sha256(raw) != binding["sha256"] or
            binding["schema"] != SOURCE.INVARIANT_SCHEMA or
            binding["artifact_layer"] != "validation_derived" or
            binding["source_assertion"] is not False):
        raise ThreeDatabaseReferenceScopeDisagreement(
            "exact-invariant artifact differs from its universe binding")
    try:
        _PRODUCTION_INVARIANT_VALIDATE(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "exact-invariant artifact failed production validation") from exc
    return document


def _invariant_evidence(source_id, record, artifact_root):
    mappings = [
        row for row in record["comparison_mappings"]
        if row["mapping_kind"] == "exact_necessary_invariants"]
    if len(mappings) != 1:
        raise ThreeDatabaseReferenceScopeRejected(
            "source record does not have exactly one exact-invariant mapping")
    mapping = mappings[0]
    if mapping["state"] == "UNAVAILABLE":
        return {
            "state": "UNAVAILABLE",
            "mapping_id": mapping["mapping_id"],
            "unavailable_reason": mapping["reason"],
            "artifact_binding": None,
            "profile_id": None,
            "rank": None,
            "fusion_tensor_state": "UNAVAILABLE",
            "source_coordinate_n_key": None,
        }
    if mapping["state"] != "AVAILABLE":
        raise ThreeDatabaseReferenceScopeRejected(
            "source record has an unknown exact-invariant mapping state")
    document = _safe_bound_artifact(mapping, artifact_root)
    body = document["body"]
    if (
            body["source_id"] != source_id or
            body["source_record_id"] != record["record_id"] or
            body["mapping_id"] != mapping["mapping_id"]):
        raise ThreeDatabaseReferenceScopeDisagreement(
            "exact-invariant artifact is bound to another source occurrence")
    invariants = body["invariants"]
    fusion = invariants.get("fusion_tensor")
    return {
        "state": "AVAILABLE",
        "mapping_id": mapping["mapping_id"],
        "unavailable_reason": None,
        "artifact_binding": _copy_exact(mapping["artifact"]),
        "profile_id": document["profile_id"],
        "rank": invariants["rank"],
        "fusion_tensor_state": (
            "COMPLETE_SOURCE_COORDINATE_N" if fusion is not None else
            "UNAVAILABLE"),
        "source_coordinate_n_key": (
            _source_coordinate_n_key(fusion) if fusion is not None else None),
    }


def _anyonwiki_fc_positive(candidate, record_id):
    try:
        profile = candidate.profile
        _PRODUCTION_NATIVE_PROFILE_VALIDATE(profile)
        if profile["body"]["source_occurrence"][
                "source_local_occurrence_id"] != record_id:
            raise ThreeDatabaseReferenceScopeDisagreement(
                "AnyonWiki native profile is bound to another record")
        items = [
            item for item in profile["body"]["items"]
            if item["native_item_key"] == "ring-categorifiability-status:fc"]
        if len(items) != 1:
            raise ThreeDatabaseReferenceScopeRejected(
                "AnyonWiki native profile lacks one exact FC item")
        item = items[0]
        if item["item_kind"] != "SCIENTIFIC_ASSERTION":
            return False
        reference = item["assertion"]["assertion_payload"]
        raw = candidate.artifact_bytes(reference["artifact_id"])
        if (
                len(raw) != reference["byte_count"] or
                _sha256(raw) != reference["sha256"] or
                reference["artifact_schema"] !=
                    ANYONWIKI_NATIVE.ASSERTION_PAYLOAD_SCHEMA):
            raise ThreeDatabaseReferenceScopeDisagreement(
                "AnyonWiki FC assertion payload differs from its reference")
        payload = CI.loads_exact_json(raw.decode("utf-8"))
    except ThreeDatabaseReferenceScopeRejected:
        raise
    except (AttributeError, KeyError, TypeError, UnicodeDecodeError,
            ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "AnyonWiki FC native profile is malformed") from exc
    expected = {
        "schema": ANYONWIKI_NATIVE.ASSERTION_PAYLOAD_SCHEMA,
        "claim_kind": "independent_structure_positive_existence_over_complex",
        "based_ring_source_key": record_id.rsplit(":", 1)[-1],
        "structure_profile": "fusion-category@v1",
        "source_boolean": True,
        "source_token": "T",
        "source_polarity": "SOURCE_POSITIVE_EXISTENTIAL_AT_LEAST_ONE",
        "same_witness_as_other_columns_asserted": False,
    }
    return payload == expected


def _policy_selector_sets(assignments):
    return {
        "anyonwiki_fc_positive_record_ids": sorted(
            row["record_id"] for row in assignments
            if row["reference_role"] ==
                "EXISTENTIAL_CATEGORY_REFERENCE_FIBRE"),
        "ghy_no_exact_comparison_record_ids": sorted(
            row["record_id"] for row in assignments
            if row["source_id"] == "gannon_hoehn" and
            row["comparison_capability"] == "NO_EXACT_COMPARISON"),
        "kac_full_n_record_ids": sorted(
            row["record_id"] for row in assignments
            if row["source_id"] == "kac" and
            row["comparison_capability"] ==
                "EXACT_RANK_AND_N_NECESSARY_ONLY"),
    }


def _selector_evidence(derived):
    return [{
        "selector_name": name,
        "derivation": _SELECTOR_DERIVATIONS[name],
        "record_count": len(derived[name]),
        "record_ids_sha256": _record_id_set_sha256(derived[name]),
    } for name in _SELECTOR_NAMES]


def _live_projection(
        selection, universes, *, source_registry, artifact_roots,
        anyonwiki_root):
    if not isinstance(artifact_roots, dict) or set(artifact_roots) != set(
            _SOURCE_ORDER):
        raise ThreeDatabaseReferenceScopeRejected(
            "artifact roots must name exactly the three reference sources")
    if any(
            not isinstance(artifact_roots[source_id], str) or
            not artifact_roots[source_id] or
            not os.path.isdir(os.path.realpath(artifact_roots[source_id]))
            for source_id in _SOURCE_ORDER):
        raise ThreeDatabaseReferenceScopeUnavailable(
            "one or more exact-invariant artifact roots are unavailable")
    if isinstance(universes, (str, bytes)):
        raise ThreeDatabaseReferenceScopeRejected(
            "source universes are not an explicit finite sequence")
    try:
        exact_universes = [_copy_exact(row) for row in list(universes)]
        exact_selection = _PRODUCTION_UNION_REPLAY(
            selection, exact_universes, source_registry=source_registry,
            artifact_roots=artifact_roots)
        policy = _PRODUCTION_POLICY_LOAD()
        _PRODUCTION_POLICY_JOIN(policy, exact_selection)
        assignments = _PRODUCTION_POLICY_EXPAND(policy)
    except POLICY.ThreeDatabaseReferencePolicyRejected as exc:
        raise ThreeDatabaseReferenceScopeDisagreement(str(exc)) from exc
    except UNION.ExternalRecordUnionRejected as exc:
        raise ThreeDatabaseReferenceScopeDisagreement(str(exc)) from exc
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "live three-source replay inputs are unavailable") from exc
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "live three-source replay failed") from exc

    by_source = {row["body"]["source_id"]: row for row in exact_universes}
    if set(by_source) != set(_SOURCE_ORDER) or len(by_source) != len(
            exact_universes):
        raise ThreeDatabaseReferenceScopeRejected(
            "live source universes are incomplete or repeated")

    records_by_source = {
        source_id: {
            record["record_id"]: record
            for record in by_source[source_id]["body"]["records"]
        }
        for source_id in _SOURCE_ORDER
    }
    invariant_by_key = {}
    derived = {name: [] for name in _SELECTOR_NAMES}
    for assignment in assignments:
        source_id = assignment["source_id"]
        record_id = assignment["record_id"]
        try:
            record = records_by_source[source_id][record_id]
        except KeyError as exc:
            raise ThreeDatabaseReferenceScopeDisagreement(
                "policy occurrence is absent from its live source universe") from exc
        evidence = _invariant_evidence(
            source_id, record, artifact_roots[source_id])
        invariant_by_key[(source_id, record_id)] = evidence
        if (
                source_id == "gannon_hoehn" and
                evidence["state"] == "UNAVAILABLE"):
            derived["ghy_no_exact_comparison_record_ids"].append(record_id)
        if (
                source_id == "kac" and
                evidence["fusion_tensor_state"] ==
                    "COMPLETE_SOURCE_COORDINATE_N"):
            derived["kac_full_n_record_ids"].append(record_id)

    ring_ids = [
        row["record_id"] for row in assignments
        if row["source_id"] == "anyonwiki" and
        row["channel"] == "based_ring"]
    try:
        session = _PRODUCTION_ANYONWIKI_SESSION_TYPE(
            by_source["anyonwiki"], root=anyonwiki_root,
            artifact_root=artifact_roots["anyonwiki"],
            source_registry=source_registry)
        derived["anyonwiki_fc_positive_record_ids"] = []
        for record_id in ring_ids:
            candidate = session.build(record_id)
            if _anyonwiki_fc_positive(candidate, record_id):
                derived["anyonwiki_fc_positive_record_ids"].append(record_id)
    except ANYONWIKI_NATIVE.AnyonWikiNativeClaimOperationalUnavailable as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "AnyonWiki native selector inputs are unavailable") from exc
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "AnyonWiki native selector bytes are unavailable") from exc
    except (ANYONWIKI_NATIVE.AnyonWikiNativeClaimRejected,
            TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "AnyonWiki native selector replay failed") from exc
    for name in _SELECTOR_NAMES:
        derived[name] = sorted(derived[name])
    expected = _policy_selector_sets(assignments)
    if derived != expected:
        raise ThreeDatabaseReferenceScopeDisagreement(
            "live native selector derivation differs from frozen policy")

    selection_core = exact_selection["body"]["selection_core"]
    membership_by_key = {}
    locator_by_key = {}
    for projection in selection_core["membership_projections"]:
        source_id = projection["body"]["source_id"]
        projection_id = projection["membership_projection_id"]
        for membership in projection["body"]["record_memberships"]:
            key = (source_id, membership["record_id"])
            membership_by_key[key] = projection_id
            locator_by_key[key] = membership["source_locator"]
    return {
        "policy": policy,
        "selection": exact_selection,
        "assignments": assignments,
        "membership_by_key": membership_by_key,
        "locator_by_key": locator_by_key,
        "invariant_by_key": invariant_by_key,
        "selector_sets": derived,
        "universe_bindings": _copy_exact(
            exact_selection["body"]["replay_evidence"]["universe_bindings"]),
    }


def _reference_action(assignment, invariant):
    if assignment["reference_role"] == "UNRESOLVED_REFERENCE_ROLE":
        return "UNRESOLVED_KAC_REFERENCE_ROLE"
    if assignment["novelty_applicability"] == "NOT_APPLICABLE":
        return "NOT_APPLICABLE_NONCATEGORY_RECORD"
    if assignment["comparison_capability"] == "NO_EXACT_COMPARISON":
        return "UNRESOLVED_NO_EXACT_COMPARISON"
    if invariant["rank"] is None:
        return "UNRESOLVED_REFERENCE_EXACT_RANK_UNAVAILABLE"
    if invariant["fusion_tensor_state"] == "COMPLETE_SOURCE_COORDINATE_N":
        return "AWAIT_CANDIDATE_RANK_THEN_COMPLETE_UNIT_FIXING_N_FIBRE"
    return "AWAIT_CANDIDATE_RANK"


def _records(projection):
    selectors = projection["selector_sets"]
    selector_membership = {
        record_id: []
        for record_id in (row["record_id"] for row in projection["assignments"])
    }
    for name in _SELECTOR_NAMES:
        for record_id in selectors[name]:
            selector_membership[record_id].append(name)
    rows = []
    for ordinal, assignment in enumerate(projection["assignments"]):
        key = (assignment["source_id"], assignment["record_id"])
        invariant = projection["invariant_by_key"][key]
        rows.append({
            "occurrence_ordinal": ordinal,
            "source_id": assignment["source_id"],
            "membership_projection_id": projection["membership_by_key"][key],
            "record_id": assignment["record_id"],
            "source_locator": projection["locator_by_key"][key],
            "channel": assignment["channel"],
            "reference_role": assignment["reference_role"],
            "novelty_applicability": assignment["novelty_applicability"],
            "comparison_capability": assignment["comparison_capability"],
            "native_selector_memberships": sorted(
                selector_membership[assignment["record_id"]]),
            "exact_invariant_evidence": _copy_exact(invariant),
            "reference_action": _reference_action(assignment, invariant),
        })
    return rows


def _routing_index(records):
    ranks = defaultdict(list)
    n_keys = defaultdict(list)
    unavailable = []
    for row in records:
        evidence = row["exact_invariant_evidence"]
        if evidence["rank"] is None:
            unavailable.append(row["occurrence_ordinal"])
            continue
        ranks[evidence["rank"]].append(row["occurrence_ordinal"])
        if evidence["source_coordinate_n_key"] is not None:
            n_keys[(evidence["rank"], evidence[
                "source_coordinate_n_key"])].append(row["occurrence_ordinal"])
    return {
        "rank_buckets": [{
            "rank": rank,
            "occurrence_ordinals": ordinals,
        } for rank, ordinals in sorted(ranks.items())],
        "source_coordinate_n_routing_buckets": [{
            "rank": rank,
            "source_coordinate_n_key": key,
            "occurrence_ordinals": ordinals,
        } for (rank, key), ordinals in sorted(n_keys.items())],
        "exact_rank_unavailable_occurrence_ordinals": unavailable,
        "different_source_coordinate_n_key_is_exclusion": False,
        "n_key_is_category_identity": False,
    }


def _summary(records):
    return {
        "source_record_counts": dict(sorted(Counter(
            row["source_id"] for row in records).items())),
        "reference_role_counts": dict(sorted(Counter(
            row["reference_role"] for row in records).items())),
        "novelty_applicability_counts": dict(sorted(Counter(
            row["novelty_applicability"] for row in records).items())),
        "comparison_capability_counts": dict(sorted(Counter(
            row["comparison_capability"] for row in records).items())),
        "reference_action_counts": dict(sorted(Counter(
            row["reference_action"] for row in records).items())),
        "external_union_record_count": len(records),
        "occurrence_projection_sha256": _occurrence_projection_sha256(records),
        "deduplicated_before_accounting": False,
        "every_external_record_occurrence_retained": (
            len(records) == len({
                (row["source_id"], row["membership_projection_id"],
                 row["record_id"])
                for row in records})),
    }


def _body(projection, repo):
    records = _records(projection)
    policy = projection["policy"]
    selection = projection["selection"]
    return {
        "authority": AUTHORITY,
        "implementation": _implementation_binding(repo),
        "policy_binding": {
            "schema": policy["schema"],
            "policy_id": policy["policy_id"],
            "canonical_sha256": _sha256(_canonical_bytes(policy)),
        },
        "live_union_replay_binding": {
            "selection_schema": selection["schema"],
            "selection_id": selection["selection_id"],
            "envelope_id": selection["envelope_id"],
            "selection_envelope": _copy_exact(selection),
            "universe_bindings": projection["universe_bindings"],
            "live_replay_completed_before_persistence": True,
        },
        "native_selector_evidence": _selector_evidence(
            projection["selector_sets"]),
        "reference_occurrences": records,
        "rank_n_routing_index": _routing_index(records),
        "action_semantics": {
            "exact_positive_allowed": False,
            "immediate_terminal_condition": "EXACT_RANK_MISMATCH_ONLY",
            "same_rank_with_complete_reference_n": (
                "COMPLETE_UNIT_FIXING_N_FIBRE_REQUIRED"),
            "complete_unit_fixing_n_fibre_empty": (
                "NECESSARY_EXCLUSION_TERMINAL_ELIGIBLE"),
            "complete_unit_fixing_n_fibre_nonempty": (
                "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED"),
            "same_rank_same_source_coordinate_n_key": "UNRESOLVED",
            "same_rank_different_source_coordinate_n_key": "UNRESOLVED",
            "same_rank_rank_only": "COMPATIBLE_RANK_FIBRE_UNRESOLVED",
            "reference_exact_data_unavailable": "UNRESOLVED",
            "kac_reference_role": "UNRESOLVED_BLOCKING",
        },
        "summary": _summary(records),
        "scope_built_once": True,
        "occurrence_multiplicity_preserved": True,
        "per_candidate_scope_rebuild": False,
        "candidate_c4_rerun": False,
        "candidate_c5_rerun": False,
        "candidate_julia_sp2_rerun": False,
        "persistent_artifact_emitted": True,
        **{field: False for field in _FALSE_AUTHORITIES},
    }


def _document(projection, repo):
    body = _body(projection, repo)
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "scope_id": _scope_id(body),
        "body": body,
    }


def _validate_invariant_evidence(evidence):
    required = {
        "state", "mapping_id", "unavailable_reason", "artifact_binding",
        "profile_id", "rank", "fusion_tensor_state",
        "source_coordinate_n_key"}
    if not isinstance(evidence, dict) or set(evidence) != required:
        raise ThreeDatabaseReferenceScopeRejected(
            "reference invariant evidence shape changed")
    if evidence["state"] == "UNAVAILABLE":
        expected = {
            "artifact_binding": None, "profile_id": None, "rank": None,
            "fusion_tensor_state": "UNAVAILABLE",
            "source_coordinate_n_key": None}
        if (
                not isinstance(evidence["unavailable_reason"], str) or
                not evidence["unavailable_reason"] or
                any(evidence[key] != value for key, value in expected.items())):
            raise ThreeDatabaseReferenceScopeRejected(
                "unavailable invariant evidence is inconsistent")
        return
    if evidence["state"] != "AVAILABLE":
        raise ThreeDatabaseReferenceScopeRejected(
            "reference invariant evidence has an unknown state")
    if (
            evidence["unavailable_reason"] is not None or
            isinstance(evidence["rank"], bool) or
            not isinstance(evidence["rank"], int) or evidence["rank"] < 1 or
            not _has_full_hash_id(
                evidence["profile_id"],
                "exact-reference-invariants-sha256:") or
            not isinstance(evidence["artifact_binding"], dict)):
        raise ThreeDatabaseReferenceScopeRejected(
            "available invariant evidence is incomplete")
    binding = evidence["artifact_binding"]
    if (
            set(binding) != {
                "file", "byte_length", "sha256", "schema",
                "artifact_layer", "source_assertion"} or
            not isinstance(binding["file"], str) or not binding["file"] or
            os.path.isabs(binding["file"]) or "\\" in binding["file"] or
            any(part in ("", ".", "..") for part in binding["file"].split("/")) or
            isinstance(binding["byte_length"], bool) or
            not isinstance(binding["byte_length"], int) or
            binding["byte_length"] < 1 or
            not isinstance(binding["sha256"], str) or
            len(binding["sha256"]) != 64 or
            any(character not in "0123456789abcdef"
                for character in binding["sha256"]) or
            binding["schema"] != SOURCE.INVARIANT_SCHEMA or
            binding["artifact_layer"] != "validation_derived" or
            binding["source_assertion"] is not False):
        raise ThreeDatabaseReferenceScopeRejected(
            "available invariant artifact binding is malformed")
    if evidence["fusion_tensor_state"] == "COMPLETE_SOURCE_COORDINATE_N":
        if not _has_full_hash_id(
                evidence["source_coordinate_n_key"],
                "source-coordinate-n-sha256:"):
            raise ThreeDatabaseReferenceScopeRejected(
                "complete source N lacks its routing key")
    elif (
            evidence["fusion_tensor_state"] != "UNAVAILABLE" or
            evidence["source_coordinate_n_key"] is not None):
        raise ThreeDatabaseReferenceScopeRejected(
            "reference fusion-tensor state is inconsistent")


def _validate_live_replay_binding(binding):
    if not isinstance(binding, dict) or set(binding) != {
            "selection_schema", "selection_id", "envelope_id",
            "selection_envelope", "universe_bindings",
            "live_replay_completed_before_persistence"}:
        raise ThreeDatabaseReferenceScopeRejected(
            "live union replay binding shape changed")
    if (
            binding["selection_schema"] != UNION.SCHEMA or
            not _has_full_hash_id(
                binding["selection_id"],
                "external-record-union-selection-sha256:") or
            not _has_full_hash_id(
                binding["envelope_id"],
                "external-record-union-selection-envelope-sha256:") or
            binding["live_replay_completed_before_persistence"] is not True):
        raise ThreeDatabaseReferenceScopeRejected(
            "live union replay binding metadata changed")
    rows = binding["universe_bindings"]
    if (
            not isinstance(rows, list) or
            [row.get("source_id") for row in rows if isinstance(row, dict)] !=
                list(_SOURCE_ORDER)):
        raise ThreeDatabaseReferenceScopeRejected(
            "live union replay universe bindings are incomplete or reordered")
    for row in rows:
        if (
                set(row) != {
                    "source_id", "schema", "universe_id",
                    "universe_definition_id", "source_item_count",
                    "source_record_count"} or
                row["schema"] != SOURCE.UNIVERSE_SCHEMA or
                not _has_full_hash_id(
                    row["universe_id"], "source-local-universe-sha256:") or
                not isinstance(row["universe_definition_id"], str) or
                not row["universe_definition_id"] or
                isinstance(row["source_item_count"], bool) or
                not isinstance(row["source_item_count"], int) or
                row["source_item_count"] < 0 or
                row["source_record_count"] != _SOURCE_COUNTS[row["source_id"]]):
            raise ThreeDatabaseReferenceScopeRejected(
                "live union replay universe binding is malformed")
    try:
        selection = UNION.validate_selection_envelope(
            binding["selection_envelope"])
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "persisted union-selection validator is unavailable") from exc
    except (TypeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted union selection envelope is invalid") from exc
    if (
            selection["schema"] != binding["selection_schema"] or
            selection["selection_id"] != binding["selection_id"] or
            selection["envelope_id"] != binding["envelope_id"] or
            selection["body"]["replay_evidence"]["universe_bindings"] !=
                rows):
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted union selection differs from its scope binding")
    return selection


def _policy_universe_bindings(policy):
    try:
        rows = policy["body"]["bindings"]["source_registry"][
            "projection"]["universes"]
        return [{
            "source_id": row["source_id"],
            "schema": row["schema"],
            "universe_id": row["universe_id"],
            "universe_definition_id": row["universe_definition_id"],
            "source_item_count": row["source_item_count"],
            "source_record_count": row["source_record_count"],
        } for row in rows]
    except (KeyError, TypeError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "frozen policy lacks exact source-universe bindings") from exc


def _validate_assignment_evidence(assignment, evidence):
    source_id = assignment["source_id"]
    capability = assignment["comparison_capability"]
    complete_n = (
        evidence["fusion_tensor_state"] == "COMPLETE_SOURCE_COORDINATE_N")
    if capability == "NO_EXACT_COMPARISON":
        if evidence["state"] != "UNAVAILABLE":
            raise ThreeDatabaseReferenceScopeRejected(
                "no-exact-comparison policy row exposes exact evidence")
        return
    if source_id == "anyonwiki":
        if evidence["state"] != "AVAILABLE" or not complete_n:
            raise ThreeDatabaseReferenceScopeRejected(
                "AnyonWiki policy row lost its complete exact N evidence")
        return
    if source_id == "gannon_hoehn":
        if evidence["state"] != "AVAILABLE" or complete_n:
            raise ThreeDatabaseReferenceScopeRejected(
                "GHY rank-only policy row changed exact capability")
        return
    if capability == "EXACT_RANK_AND_N_NECESSARY_ONLY":
        if evidence["state"] != "AVAILABLE" or not complete_n:
            raise ThreeDatabaseReferenceScopeRejected(
                "Kac full-N selector row lost complete exact N evidence")
    elif complete_n:
        raise ThreeDatabaseReferenceScopeRejected(
            "Kac rank-only selector row unexpectedly exposes complete N")


def validate_reference_scope(document, *, repo=REPO):
    """Validate persisted content and current code/policy bindings only.

    This intentionally does not claim a live source replay.  Only the public
    freeze path performs that replay before writing the create-new artifact.
    """
    _require_production_callpoints()
    _require_repository(repo)
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "three-database reference-scope schema rejected the document") from exc
    body = exact["body"]
    if (
            exact["scope_id"] != _scope_id(body) or
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation_binding(repo) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES) or
            body["scope_built_once"] is not True or
            body["occurrence_multiplicity_preserved"] is not True or
            body["per_candidate_scope_rebuild"] is not False or
            body["candidate_c4_rerun"] is not False or
            body["candidate_c5_rerun"] is not False or
            body["candidate_julia_sp2_rerun"] is not False or
            body["persistent_artifact_emitted"] is not True):
        raise ThreeDatabaseReferenceScopeRejected(
            "three-database reference scope crossed its authority boundary")
    try:
        policy = _PRODUCTION_POLICY_LOAD()
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "current three-database policy is unavailable") from exc
    except POLICY.ThreeDatabaseReferencePolicyRejected as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "current three-database policy is invalid") from exc
    if body["policy_binding"] != {
            "schema": policy["schema"],
            "policy_id": policy["policy_id"],
            "canonical_sha256": _sha256(_canonical_bytes(policy))}:
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted scope differs from the current frozen policy")
    selection = _validate_live_replay_binding(
        body["live_union_replay_binding"])
    if body["live_union_replay_binding"]["universe_bindings"] != (
            _policy_universe_bindings(policy)):
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted live replay differs from policy source-universe pins")
    try:
        _PRODUCTION_POLICY_JOIN(policy, selection)
        assignments = _PRODUCTION_POLICY_EXPAND(policy)
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "persisted policy/union validators are unavailable") from exc
    except POLICY.ThreeDatabaseReferencePolicyRejected as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted union selection differs from frozen policy") from exc
    records = body["reference_occurrences"]
    if len(records) != _TOTAL_RECORD_COUNT:
        raise ThreeDatabaseReferenceScopeRejected(
            "three-database occurrence count changed")
    expected_assignment = {
        (row["source_id"], row["record_id"]): row for row in assignments}
    keys = []
    selector_sets = {name: [] for name in _SELECTOR_NAMES}
    for ordinal, row in enumerate(records):
        if row["occurrence_ordinal"] != ordinal:
            raise ThreeDatabaseReferenceScopeRejected(
                "three-database occurrence order changed")
        key = (row["source_id"], row["record_id"])
        keys.append((row["source_id"], row["membership_projection_id"],
                     row["record_id"]))
        try:
            assignment = expected_assignment[key]
        except KeyError as exc:
            raise ThreeDatabaseReferenceScopeRejected(
                "persisted occurrence is outside the frozen policy") from exc
        for field in (
                "source_id", "record_id", "channel", "reference_role",
                "novelty_applicability", "comparison_capability"):
            if row[field] != assignment[field]:
                raise ThreeDatabaseReferenceScopeRejected(
                    "persisted occurrence differs from its policy assignment")
        memberships = row["native_selector_memberships"]
        if (
                memberships != sorted(memberships) or
                len(memberships) != len(set(memberships)) or
                any(name not in _SELECTOR_NAMES for name in memberships)):
            raise ThreeDatabaseReferenceScopeRejected(
                "native selector memberships are malformed")
        for name in memberships:
            selector_sets[name].append(row["record_id"])
        _validate_invariant_evidence(row["exact_invariant_evidence"])
        _validate_assignment_evidence(
            assignment, row["exact_invariant_evidence"])
        if row["reference_action"] != _reference_action(
                assignment, row["exact_invariant_evidence"]):
            raise ThreeDatabaseReferenceScopeRejected(
                "reference action differs from exact policy/evidence state")
    expected_keys = [
        (row["source_id"], row["record_id"]) for row in assignments]
    if (
            [(source, record) for source, _projection, record in keys] !=
                expected_keys or len(keys) != len(set(keys))):
        raise ThreeDatabaseReferenceScopeRejected(
            "external occurrences were dropped, reordered, or duplicated")
    selection_rows = []
    for projection in selection["body"]["selection_core"][
            "membership_projections"]:
        source_id = projection["body"]["source_id"]
        projection_id = projection["membership_projection_id"]
        selection_rows.extend((
            source_id, projection_id, row["record_id"], row["source_locator"])
            for row in projection["body"]["record_memberships"])
    occurrence_rows = [
        (row["source_id"], row["membership_projection_id"], row["record_id"],
         row["source_locator"])
        for row in records]
    if occurrence_rows != selection_rows:
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted occurrences differ from the union membership projection")
    if body["native_selector_evidence"] != _selector_evidence(selector_sets):
        raise ThreeDatabaseReferenceScopeRejected(
            "native selector evidence differs from occurrence memberships")
    if selector_sets != _policy_selector_sets(assignments):
        raise ThreeDatabaseReferenceScopeRejected(
            "persisted selector memberships differ from frozen policy")
    if body["rank_n_routing_index"] != _routing_index(records):
        raise ThreeDatabaseReferenceScopeRejected(
            "rank/N routing index differs from occurrence evidence")
    if body["summary"] != _summary(records) or not body["summary"][
            "every_external_record_occurrence_retained"]:
        raise ThreeDatabaseReferenceScopeRejected(
            "three-database scope summary is stale")
    expected_semantics = {
        "exact_positive_allowed": False,
        "immediate_terminal_condition": "EXACT_RANK_MISMATCH_ONLY",
        "same_rank_with_complete_reference_n":
            "COMPLETE_UNIT_FIXING_N_FIBRE_REQUIRED",
        "complete_unit_fixing_n_fibre_empty":
            "NECESSARY_EXCLUSION_TERMINAL_ELIGIBLE",
        "complete_unit_fixing_n_fibre_nonempty":
            "COMPATIBLE_EXACT_N_FIBRE_UNRESOLVED",
        "same_rank_same_source_coordinate_n_key": "UNRESOLVED",
        "same_rank_different_source_coordinate_n_key": "UNRESOLVED",
        "same_rank_rank_only": "COMPATIBLE_RANK_FIBRE_UNRESOLVED",
        "reference_exact_data_unavailable": "UNRESOLVED",
        "kac_reference_role": "UNRESOLVED_BLOCKING",
    }
    if body["action_semantics"] != expected_semantics:
        raise ThreeDatabaseReferenceScopeRejected(
            "rank/N action semantics changed")
    return exact


class FrozenThreeDatabaseReferenceScope:
    """Immutable process-local routing view over one validated artifact."""

    __slots__ = ("_raw", "_rank", "_n", "_scope_id", "_action_rows")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _SCOPE_FACTORY:
            raise ThreeDatabaseReferenceScopeRejected(
                "reference scope lacks its exact factory capability")
        raw = _canonical_bytes(document)
        rank = {
            row["rank"]: tuple(row["occurrence_ordinals"])
            for row in document["body"]["rank_n_routing_index"]["rank_buckets"]
        }
        n_index = {
            (row["rank"], row["source_coordinate_n_key"]):
                tuple(row["occurrence_ordinals"])
            for row in document["body"]["rank_n_routing_index"][
                "source_coordinate_n_routing_buckets"]
        }
        action_rows = tuple((
            row["occurrence_ordinal"], row["reference_role"],
            row["novelty_applicability"], row["comparison_capability"],
            row["exact_invariant_evidence"]["rank"],
            row["exact_invariant_evidence"]["fusion_tensor_state"])
            for row in document["body"]["reference_occurrences"])
        object.__setattr__(self, "_raw", raw)
        object.__setattr__(self, "_rank", MappingProxyType(rank))
        object.__setattr__(self, "_n", MappingProxyType(n_index))
        object.__setattr__(self, "_scope_id", document["scope_id"])
        object.__setattr__(self, "_action_rows", action_rows)

    def __setattr__(self, _name, _value):
        raise AttributeError("reference scopes are immutable")

    def __reduce__(self):
        raise TypeError("reopened reference scopes are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("reopened reference scopes are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def raw_bytes(self):
        return bytes(self._raw)

    def rank_occurrence_ordinals(self, rank):
        if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
            raise ThreeDatabaseReferenceScopeRejected(
                "candidate exact rank must be a positive integer")
        return self._rank.get(rank, ())

    def source_coordinate_n_routing_ordinals(self, rank, n_key):
        """Return a routing bucket; equality or absence is never a verdict."""
        if (
                isinstance(rank, bool) or not isinstance(rank, int) or rank < 1 or
                not _has_full_hash_id(
                    n_key, "source-coordinate-n-sha256:")):
            raise ThreeDatabaseReferenceScopeRejected(
                "source-coordinate N routing request is malformed")
        return self._n.get((rank, n_key), ())

    def plan_candidate_exact_rank(self, rank):
        """Route all occurrences after a caller supplies one exact rank.

        The returned plan is not a scientific verdict.  Its only terminal-
        eligible bucket is exact rank mismatch; same-rank exact N rows still
        require a complete unit-fixing relabeling-fibre executor.
        """
        return _rank_n_action_plan(self._scope_id, self._action_rows, rank)


def _rank_n_action_plan(scope_id, action_rows, candidate_exact_rank):
    if (
            isinstance(candidate_exact_rank, bool) or
            not isinstance(candidate_exact_rank, int) or
            candidate_exact_rank < 1):
        raise ThreeDatabaseReferenceScopeRejected(
            "candidate exact rank must be a positive integer")
    buckets = {
        "exact_rank_mismatch_terminal_eligible_occurrence_ordinals": [],
        "complete_unit_fixing_n_fibre_required_occurrence_ordinals": [],
        "compatible_rank_fibre_unresolved_occurrence_ordinals": [],
        "reference_exact_rank_unavailable_occurrence_ordinals": [],
        "no_exact_comparison_unresolved_occurrence_ordinals": [],
        "kac_reference_role_unresolved_occurrence_ordinals": [],
        "noncategory_not_applicable_occurrence_ordinals": [],
    }
    for (
            ordinal, reference_role, novelty_applicability,
            comparison_capability, reference_rank,
            fusion_tensor_state) in action_rows:
        if reference_role == "UNRESOLVED_REFERENCE_ROLE":
            key = "kac_reference_role_unresolved_occurrence_ordinals"
        elif novelty_applicability == "NOT_APPLICABLE":
            key = "noncategory_not_applicable_occurrence_ordinals"
        elif comparison_capability == "NO_EXACT_COMPARISON":
            key = "no_exact_comparison_unresolved_occurrence_ordinals"
        elif reference_rank is None:
            key = "reference_exact_rank_unavailable_occurrence_ordinals"
        elif reference_rank != candidate_exact_rank:
            key = (
                "exact_rank_mismatch_terminal_eligible_occurrence_ordinals")
        elif fusion_tensor_state == "COMPLETE_SOURCE_COORDINATE_N":
            key = (
                "complete_unit_fixing_n_fibre_required_occurrence_ordinals")
        else:
            key = "compatible_rank_fibre_unresolved_occurrence_ordinals"
        buckets[key].append(ordinal)
    if sum(len(values) for values in buckets.values()) != _TOTAL_RECORD_COUNT:
        raise AssertionError("rank/N action plan did not partition the scope")
    body = {
        "authority": (
            "rank_n_routing_plan_only_no_scientific_verdict_no_exact_"
            "positive_no_unmatched_no_admission_no_release"),
        "scope_id": scope_id,
        "candidate_exact_rank": candidate_exact_rank,
        "candidate_exact_rank_provenance_bound": False,
        "occurrence_actions": buckets,
        "occurrence_count": _TOTAL_RECORD_COUNT,
        "exact_positive_allowed": False,
        "rank_mismatch_is_only_immediate_terminal_eligible_action": True,
        "different_source_coordinate_n_key_is_exclusion": False,
        "complete_unit_fixing_n_fibre_empty_receipt_required_for_n_exclusion":
            True,
        "scientific_verdict_authority": False,
        "three_database_unmatched_verdict_authority": False,
        "admission_authority": False,
        "release_authority": False,
    }
    return {
        "schema": ACTION_PLAN_SCHEMA,
        "plan_id": _action_plan_id(body),
        "body": body,
    }


def validate_rank_n_action_plan(plan, scope):
    """Exact-compare a plan to one reopened scope and its supplied rank."""
    if type(scope) is not FrozenThreeDatabaseReferenceScope:
        raise ThreeDatabaseReferenceScopeRejected(
            "rank/N action plan lacks an exact reopened scope")
    exact = _copy_exact(plan)
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "plan_id", "body"} or
            exact["schema"] != ACTION_PLAN_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise ThreeDatabaseReferenceScopeRejected(
            "rank/N action-plan envelope changed")
    rank = exact["body"].get("candidate_exact_rank")
    expected = scope.plan_candidate_exact_rank(rank)
    if exact != expected:
        raise ThreeDatabaseReferenceScopeRejected(
            "rank/N action plan differs from its frozen scope")
    return exact


def _load_exact(path):
    if os.path.islink(path) or (
            os.path.lexists(path) and not os.path.isfile(path)):
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope artifact is not a regular file")
    if not os.path.exists(path):
        raise ThreeDatabaseReferenceScopeUnavailable(
            "reference-scope artifact is unavailable")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "reference-scope artifact is unavailable") from exc
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope artifact could not be reopened") from exc
    if _canonical_bytes(document) != raw:
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope artifact is not canonical exact JSON")
    return document, raw


def reopen_reference_scope(path, *, repo=REPO):
    """Reopen persisted routing evidence without pretending to replay sources."""
    _require_production_callpoints()
    _require_repository(repo)
    document, raw = _load_exact(os.path.realpath(path))
    exact = validate_reference_scope(document, repo=repo)
    scope = FrozenThreeDatabaseReferenceScope(
        exact, _factory_token=_SCOPE_FACTORY)
    if scope.raw_bytes != raw:
        raise ThreeDatabaseReferenceScopeRejected(
            "reopened reference-scope bytes changed")
    return scope


def _within(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _guard_new_file(path, repo):
    if not isinstance(path, str) or not path:
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope output path is absent")
    direct = os.path.abspath(path)
    resolved_parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(resolved_parent, os.path.basename(direct))
    repo_direct = os.path.abspath(repo)
    repo_resolved = _require_repository(repo)
    for relative in _GUARDED_REPOSITORY_ROOTS:
        if (
                _within(os.path.abspath(os.path.join(repo_direct, relative)),
                        direct) or
                _within(os.path.realpath(os.path.join(repo_resolved, relative)),
                        resolved)):
            raise ThreeDatabaseReferenceScopeRejected(
                "reference-scope output cannot enter scientific state")
    if (
            not os.path.isdir(resolved_parent) or
            os.path.lexists(direct) or os.path.lexists(resolved)):
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope output must be a new file in a real directory")
    return resolved


_PRODUCTION_LIVE_PROJECTION = _live_projection
_PRODUCTION_DOCUMENT = _document
_PRODUCTION_VALIDATE_SCOPE = validate_reference_scope
_PRODUCTION_LOAD_EXACT = _load_exact
_PRODUCTION_REOPEN_SCOPE = reopen_reference_scope
_PRODUCTION_GUARD_NEW_FILE = _guard_new_file
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_LIVE_PROJECTION,
    _PRODUCTION_DOCUMENT,
    _PRODUCTION_VALIDATE_SCOPE,
    _PRODUCTION_LOAD_EXACT,
    _PRODUCTION_REOPEN_SCOPE,
    _PRODUCTION_GUARD_NEW_FILE,
)


def _require_production_callpoints(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS):
    external_current = (
        POLICY.load_policy,
        POLICY.expand_record_assignments,
        POLICY.validate_against_union_selection_envelope,
        UNION.replay_selection,
        UNION.select_external_record_union,
        SOURCE.validate_exact_reference_invariants,
        NATIVE.validate_profile,
        ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession,
        ANYONWIKI_NATIVE.AnyonWikiNativeClaimSession.build,
    )
    external_aliases = (
        _PRODUCTION_POLICY_LOAD,
        _PRODUCTION_POLICY_EXPAND,
        _PRODUCTION_POLICY_JOIN,
        _PRODUCTION_UNION_REPLAY,
        _PRODUCTION_UNION_SELECT,
        _PRODUCTION_INVARIANT_VALIDATE,
        _PRODUCTION_NATIVE_PROFILE_VALIDATE,
        _PRODUCTION_ANYONWIKI_SESSION_TYPE,
        _PRODUCTION_ANYONWIKI_BUILD,
    )
    internal_current = (
        _live_projection,
        _document,
        validate_reference_scope,
        _load_exact,
        reopen_reference_scope,
        _guard_new_file,
    )
    internal_aliases = (
        _PRODUCTION_LIVE_PROJECTION,
        _PRODUCTION_DOCUMENT,
        _PRODUCTION_VALIDATE_SCOPE,
        _PRODUCTION_LOAD_EXACT,
        _PRODUCTION_REOPEN_SCOPE,
        _PRODUCTION_GUARD_NEW_FILE,
    )
    if (
            external_current != _external_expected or
            external_aliases != _external_expected or
            internal_current != _internal_expected or
            internal_aliases != _internal_expected):
        raise ThreeDatabaseReferenceScopeRejected(
            "public reference-scope production callpoint binding changed")


def freeze_reference_scope(
        selection, universes, *, source_registry, artifact_roots,
        anyonwiki_root, output_path, repo=REPO):
    """Replay all live inputs, then create and reopen one frozen scope."""
    _require_production_callpoints()
    root = _require_repository(repo)
    path = _PRODUCTION_GUARD_NEW_FILE(output_path, root)
    projection = _PRODUCTION_LIVE_PROJECTION(
        selection, universes, source_registry=source_registry,
        artifact_roots=artifact_roots, anyonwiki_root=anyonwiki_root)
    document = _PRODUCTION_DOCUMENT(projection, root)
    _PRODUCTION_VALIDATE_SCOPE(document, repo=root)
    try:
        with open(path, "xb") as handle:
            handle.write(_canonical_bytes(document))
    except OSError as exc:
        raise ThreeDatabaseReferenceScopeUnavailable(
            "reference-scope artifact could not be written") from exc
    frozen = _PRODUCTION_REOPEN_SCOPE(path, repo=root)
    if frozen.raw_bytes != _canonical_bytes(document):
        raise ThreeDatabaseReferenceScopeRejected(
            "reference-scope artifact changed at persistence")
    return frozen


def _nonproduction_document_from_projection(projection, *, repo=REPO, _token=None):
    """Private focused-test seam; public freeze never accepts injected calls."""
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise ThreeDatabaseReferenceScopeRejected(
            "injected scope projection lacks its private test capability")
    return _document(projection, _require_repository(repo))
