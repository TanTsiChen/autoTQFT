"""Exact post-freeze bridge from the source-blind category/A1 cross-path.

The category producer has already frozen and independently replayed every F
and joint F/R result before the symmetry release is read.  This module does
not invoke that solver again.  It translates the durable cross-path bytes into
an exact no-producer transport boundary, then lets the existing closed-object
verifier consume those exact transported bytes.  It must not manufacture a
solver normal return, raw-engine accounting, or producer origin for historical
data that is only being transported.

The historical proposal contract requires the route-local ``cat`` string to
equal its parent's string.  The full category solver instead assigns a
different catalogue label to each materialized result.  The bridge therefore
records an explicit transport projection that changes only ``cat`` to the
unchanged N-only parent's value.  Every mathematical coordinate and contract
field -- including N, F, R, labels, unit, indexing, and multiplicity -- must
remain byte-equal as a parsed exact value.  Both source and transported bytes
are retained and content addressed.

This fixed scalar/A1 candidate grants no release, census, equivalence,
admission, writer, product, or scientific authority.  Its purpose is to close
the missing durable interface, not to replace the cross-path completeness
proof or broaden its one-instance scope.  Its source inventory binds the
promoted release tree and campaign manifest, not the transitive L0,
solver/runtime, package, or trust closure required by a final release.
"""

import copy
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import db_schema
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_transport_batch as TRANSPORT
import symmetry_a1_s1_crosspath as CROSSPATH


HANDOFF_SCHEMA = "scalar-a1-source-blind-postfreeze-handoff@v1-candidate"
HANDOFF_BODY_SCHEMA = "scalar-a1-source-blind-postfreeze-handoff-body@v1"
HANDOFF_AUTHORITY = (
    "exact_postfreeze_transport_no_release_no_census_no_writer")
HANDOFF_PREFIX = "scalar-a1-postfreeze-handoff-sha256-"
TRANSPORT_VERIFICATION_SCHEMA = (
    "scalar-a1-postfreeze-transport-verification-summary@v1-candidate")
TRANSPORT_VERIFICATION_AUTHORITY = (
    "exact_transport_receipt_summary_no_producer_no_cr1_no_release_no_writer")
TRANSPORT_VERIFICATION_PREFIX = (
    "scalar-a1-postfreeze-transport-verification-sha256-")
SOURCE_PREFIX = "scalar-a1-postfreeze-source-sha256-"
N_INPUT_PREFIX = "scalar-a1-postfreeze-n-input-sha256-"
SOURCE_MODE = "source_blind_production"

_SCIENCE_FIELDS = frozenset({
    "schema", "indexing", "ring", "labels", "unit", "N", "F", "R",
    "unrecognised", "multiplicity_free",
})
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "released_authority",
    "writer_authority",
    "product_authority",
)
_CHECKS = {
    "source_blind_category_release_freshly_replayed": True,
    "category_results_frozen_before_symmetry_selection": True,
    "all_f_and_joint_fr_siblings_retained": True,
    "transport_changes_only_route_local_cat": True,
    "all_mathematical_coordinate_fields_unchanged": True,
    "a1_proposal_frozen_after_category_replay": True,
    "unique_postfreeze_joint_fr_intersection_retained": True,
    "category_solver_invoked_by_bridge": False,
    "category_producer_normal_return_claimed_by_bridge": False,
    "product_ingest_performed": False,
}


class ScalarA1PostfreezeBridgeRejected(ValueError):
    """The fixed source-blind post-freeze handoff failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _exact_equal(left, right):
    """Compare JSON values without Python's ``True == 1`` coercion."""
    try:
        return CI.canonical_bytes(left) == CI.canonical_bytes(right)
    except (TypeError, ValueError):
        return False


def _is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _exact_spec(raw, label):
    if not isinstance(raw, bytes):
        raise ScalarA1PostfreezeBridgeRejected(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        db_schema.validate_spec_v3(document)
    except (
            UnicodeDecodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " is not exact spec@v3") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " is not canonical exact JSON")
    return document


def _finite_json(raw, label):
    if not isinstance(raw, bytes):
        raise ScalarA1PostfreezeBridgeRejected(label + " is not exact bytes")
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=CROSSPATH._unique_json_object,
            parse_constant=CROSSPATH._reject_json_constant)
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " is not duplicate-free finite JSON") from exc


def _validate_promoted_manifest(raw):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "cross-path manifest is not exact JSON") from exc
    required = {
        "schema", "id", "claim", "category_target", "symmetry_target",
        "scientific_contract", "phase_contract", "resource_policy",
        "claim_boundaries",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != CROSSPATH.MANIFEST_SCHEMA or
            document.get("id") != "a1-s1-category-crosspath-level-1-v1" or
            not isinstance(document.get("claim"), str) or
            not document["claim"] or
            not _exact_equal(document.get("category_target"), {
                "ring": "R2_001",
                "categorical_rank": 2,
                "canon_position": 1,
                "canon_manifest": CROSSPATH.L0_CANON.MANIFEST_RELATIVE,
                "canon_rank_file": "rings/rings_rank2.json",
                "accepted_ring_list_sha256":
                    "f418cb42698c9a2fbbb6947a59ab11a069068284ee209a8ab692c520186fbee3",
                "based_ring_identity_id":
                    "BR2-sha256-194b1a4bb1e91895d8fd02dcf1069f0bb603090cd31ae7226490557d230f7b49",
            }) or
            not _exact_equal(document.get("symmetry_target"), {
                "family_release": "symmetry/a1_s1_levels_1_4_release_v1",
                "level": 1,
            }) or
            not _exact_equal(
                document.get("scientific_contract"),
                CROSSPATH.EXPECTED_SCIENTIFIC_CONTRACT) or
            not _exact_equal(
                document.get("phase_contract"),
                CROSSPATH.EXPECTED_PHASE_CONTRACT) or
            not _exact_equal(
                document.get("resource_policy"),
                CROSSPATH.BRAIDED.RESOURCE_POLICY) or
            not _exact_equal(
                document.get("claim_boundaries"),
                CROSSPATH.EXPECTED_CLAIM_BOUNDARIES)):
        raise ScalarA1PostfreezeBridgeRejected(
            "cross-path manifest changed scientific meaning")
    return document


def _source_reference(relative_path, raw):
    if (
            not isinstance(relative_path, str) or
            CROSSPATH._SAFE_RELATIVE.fullmatch(relative_path) is None):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source path is not repository relative")
    digest = _sha256(CI.canonical_bytes([
        "autotqft-scalar-a1-postfreeze-source@v1",
        relative_path,
        len(raw),
        _sha256(raw),
    ]))
    return CONTRACT.artifact_reference(
        SOURCE_PREFIX + digest, "json-document-source@v1", raw)


def _n_input_reference(raw):
    _exact_spec(raw, "post-freeze N-only input")
    return CONTRACT.artifact_reference(
        N_INPUT_PREFIX + _sha256(raw),
        "complete-exact-n-presentation@v1", raw)


def _transport_reference(raw, presentation_profile):
    try:
        return TRANSPORT.transported_presentation_reference(
            raw, presentation_profile)
    except (TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport reference is invalid") from exc


def _put(assignments, reference, raw):
    CONTRACT._validate_artifact_reference(reference)
    if not isinstance(raw, bytes):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze assignment is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze assignment differs from its exact reference")
    prior = assignments.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        raise CI.IdentityCollisionError(
            "post-freeze artifact address has unequal exact bytes")
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def _transport_spec(source_raw, parent_raw, mode):
    source = _exact_spec(source_raw, "post-freeze source presentation")
    parent = _exact_spec(parent_raw, "post-freeze transport parent")
    if mode not in {"fusion", "braiding"}:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport has an unknown mode")
    if (
            source["schema"] != parent["schema"] or
            source["indexing"] != parent["indexing"] or
            source["ring"] != parent["ring"] or
            source["labels"] != parent["labels"] or
            source["unit"] != parent["unit"] or
            source["N"] != parent["N"] or
            source["unrecognised"] != parent["unrecognised"] or
            source["multiplicity_free"] != parent["multiplicity_free"]):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport changed its exact N parent")
    if mode == "fusion":
        if parent["F"] or parent["R"] or source["R"]:
            raise ScalarA1PostfreezeBridgeRejected(
                "fusion transport has the wrong N/F/R levels")
    elif source["F"] != parent["F"] or parent["R"]:
        raise ScalarA1PostfreezeBridgeRejected(
            "braiding transport changed its exact F parent")

    transported = copy.deepcopy(source)
    transported["cat"] = parent["cat"]
    transported_raw = CI.canonical_bytes(transported)
    _exact_spec(transported_raw, "post-freeze transported presentation")
    if any(
            not _exact_equal(transported[field], source[field])
            for field in _SCIENCE_FIELDS):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport changed a mathematical coordinate field")
    changed = sorted(
        key for key in source
        if not _exact_equal(source[key], transported[key]))
    if changed != ["cat"]:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport did not change exactly route-local cat")
    return transported, transported_raw


def _transport_batch_record(batch):
    if type(batch) is not TRANSPORT.ResolvedTransportBatch:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport record requires an exact transport batch")
    batch = batch.fresh_resolve()
    document = batch.batch
    raw = CI.canonical_bytes(document)
    batch_reference = CONTRACT.artifact_reference(
        document["batch_id"], TRANSPORT.BATCH_SCHEMA, raw)
    rows = [batch.artifact_reference(artifact_id)
            for artifact_id in batch.artifact_ids]
    return {
        "batch": batch_reference,
        "artifact_index": rows,
        "artifact_count": len(rows),
        "artifact_accounting_sha256": _sha256(CI.canonical_bytes(rows)),
    }, {
        artifact_id: (
            batch.artifact_reference(artifact_id),
            batch.artifact_bytes(artifact_id))
        for artifact_id in batch.artifact_ids
    }


def _transport_batch_from_record(record, assignments, label):
    required = {
        "batch", "artifact_index", "artifact_count",
        "artifact_accounting_sha256",
    }
    if not isinstance(record, dict) or set(record) != required:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " transport-batch record changed shape")
    rows = record["artifact_index"]
    if (
            rows != sorted(rows, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in rows}) != len(rows) or
            record["artifact_count"] != len(rows) or
            record["artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(rows)) or
            record["batch"] not in rows):
        raise ScalarA1PostfreezeBridgeRejected(
            label + " transport-batch artifact accounting changed")
    exact_rows = []
    for reference in rows:
        pair = assignments.get(reference["artifact_id"])
        if pair is None or pair[0] != reference:
            raise ScalarA1PostfreezeBridgeRejected(
                label + " transport-batch artifact is absent")
        exact_rows.append(pair)
    batch_pair = assignments.get(record["batch"]["artifact_id"])
    if batch_pair is None or batch_pair[0] != record["batch"]:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " transport-batch root is absent")
    try:
        return TRANSPORT.reopen_transport_batch(batch_pair[1], exact_rows)
    except (TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " transport batch failed exact replay") from exc


def _batch_record(batch):
    archive = CR1._collect_batch(batch)
    rows = [
        pair[0] for _artifact_id, pair in sorted(
            archive["assignments"].items())]
    return {
        "request": archive["request_reference"],
        "bundle": archive["bundle_reference"],
        "artifact_index": rows,
        "artifact_count": len(rows),
        "artifact_accounting_sha256": _sha256(CI.canonical_bytes(rows)),
    }, archive["assignments"]


def _batch_from_record(record, assignments, label):
    required = {
        "request", "bundle", "artifact_index", "artifact_count",
        "artifact_accounting_sha256",
    }
    if not isinstance(record, dict) or set(record) != required:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " batch record changed shape")
    rows = record["artifact_index"]
    if (
            rows != sorted(rows, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in rows}) != len(rows) or
            record["artifact_count"] != len(rows) or
            record["artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(rows))):
        raise ScalarA1PostfreezeBridgeRejected(
            label + " batch artifact accounting changed")
    artifact_bytes = {}
    for reference in rows:
        pair = assignments.get(reference["artifact_id"])
        if pair is None or pair[0] != reference:
            raise ScalarA1PostfreezeBridgeRejected(
                label + " batch artifact is absent from the handoff")
        artifact_bytes[reference["artifact_id"]] = pair[1]
    request = record["request"]
    bundle = record["bundle"]
    if request["artifact_id"] not in artifact_bytes or (
            bundle["artifact_id"] not in artifact_bytes):
        raise ScalarA1PostfreezeBridgeRejected(
            label + " batch roots are outside its artifact index")
    batch = PROPOSAL.ResolvedProposalBatch(
        artifact_bytes[request["artifact_id"]],
        artifact_bytes[bundle["artifact_id"]], artifact_bytes,
        "reopened exact post-freeze handoff")
    CR1._collect_batch(batch)
    return batch


def _source_tree(repo, release):
    release_root = os.path.join(repo, *CROSSPATH.RELEASE_ROOT_RELATIVE.split("/"))
    rows = list(release["artifacts"]) + [{
        "file": CROSSPATH.RELEASE_FILE,
        "sha256": _sha256(CROSSPATH._file_bytes(
            os.path.join(release_root, CROSSPATH.RELEASE_FILE),
            "cross-path release root")),
    }]
    rows.sort(key=lambda row: row["file"])
    bindings = []
    assignments = {}
    by_path = {}
    for row in rows:
        relative = row["file"]
        raw = CROSSPATH._file_bytes(
            os.path.join(release_root, *relative.split("/")),
            "cross-path source artifact")
        if _sha256(raw) != row["sha256"]:
            raise ScalarA1PostfreezeBridgeRejected(
                "cross-path source tree changed after validation")
        repository_relative = CROSSPATH.RELEASE_ROOT_RELATIVE + "/" + relative
        reference = _source_reference(repository_relative, raw)
        _put(assignments, reference, raw)
        binding = {"path": repository_relative, "artifact": reference}
        bindings.append(binding)
        by_path[relative] = (reference, raw)
    manifest_raw = CROSSPATH._file_bytes(
        CROSSPATH._repo_path(repo, CROSSPATH.MANIFEST_RELATIVE),
        "cross-path release manifest")
    if release["manifest"] != {
            "file": CROSSPATH.MANIFEST_RELATIVE,
            "sha256": _sha256(manifest_raw)}:
        raise ScalarA1PostfreezeBridgeRejected(
            "cross-path release manifest changed after validation")
    manifest_reference = _source_reference(
        CROSSPATH.MANIFEST_RELATIVE, manifest_raw)
    _put(assignments, manifest_reference, manifest_raw)
    bindings.append({
        "path": CROSSPATH.MANIFEST_RELATIVE,
        "artifact": manifest_reference,
    })
    bindings.sort(key=lambda row: row["path"])
    by_path[CROSSPATH.MANIFEST_RELATIVE] = (
        manifest_reference, manifest_raw)
    return bindings, assignments, by_path


def _f_orbit(result, f_k):
    matches = [
        ordinal for ordinal, members in enumerate(
            result["f_completeness"]["quotient"]["orbits"], 1)
        if f_k in members]
    if len(matches) != 1:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze F result lacks one exact quotient orbit")
    return matches[0]


def freeze_promoted_postfreeze_handoff(*, repo=CROSSPATH.REPO, environment=None):
    """Replay the durable source tree and freeze its exact bridge bytes."""
    release, comparison = CROSSPATH.validate_promoted_release(repo=repo)
    release_root = os.path.join(repo, *CROSSPATH.RELEASE_ROOT_RELATIVE.split("/"))
    evidence_root = os.path.join(release_root, release["evidence_root"])
    _manifest, _run, n_spec, result, _replay = CROSSPATH._load_category_phase(
        evidence_root, fresh_replay=False, allow_comparison=True, repo=repo)
    bindings, assignments, sources = _source_tree(repo, release)

    ring = result["ring"]
    n_relative = "evidence/category/" + ring + ".json"
    n_source_reference, n_raw = sources[n_relative]
    if _exact_spec(n_raw, "cross-path N input") != n_spec:
        raise ScalarA1PostfreezeBridgeRejected(
            "cross-path N source changed after replay")
    n_reference = _n_input_reference(n_raw)
    _put(assignments, n_reference, n_raw)

    f_rows = []
    f_raw_by_k = {}
    for row in result["f_classes"]:
        f_k = row["k"]
        relative = "evidence/category/" + ring + "/" + row["spec"]
        source_reference, source_raw = sources[relative]
        _transported, transport_raw = _transport_spec(
            source_raw, n_raw, "fusion")
        transport_reference = _transport_reference(
            transport_raw, PROPOSAL.FUSION_PRESENTATION_PROFILE)
        _put(assignments, transport_reference, transport_raw)
        f_rows.append({
            "f_k": f_k,
            "source_artifact": source_reference,
            "transport_artifact": transport_reference,
            "transport_raw": transport_raw,
            "source_cat": _exact_spec(source_raw, "source F")["cat"],
            "transport_cat": n_spec["cat"],
            "changed_fields": ["cat"],
            "terminal_verdict": row["verdict"],
            "f_equivalence_orbit": _f_orbit(result, f_k),
        })
        f_raw_by_k[f_k] = transport_raw
    f_rows.sort(key=lambda row: row["f_k"])
    fusion_batch = TRANSPORT.build_transport_batch(
        "fusion", n_reference, n_raw, [{
            "source_artifact": row["source_artifact"],
            "source_raw": assignments[
                row["source_artifact"]["artifact_id"]][1],
            "transport_artifact": row["transport_artifact"],
            "transport_raw": row["transport_raw"],
            "source_coordinate": {"f_k": row["f_k"]},
        } for row in f_rows])
    fusion_record, fusion_assignments = _transport_batch_record(fusion_batch)
    for reference, raw in fusion_assignments.values():
        _put(assignments, reference, raw)

    comparison_by_pair = {
        row["pair_ordinal"]: row for row in comparison["category_presentations"]}
    r_rows = []
    for row in result["braidings"]:
        pair_matches = [
            candidate for candidate in comparison_by_pair.values()
            if candidate["f_k"] == row["f_k"] and
                candidate["r_k"] == row["k"]]
        if len(pair_matches) != 1:
            raise ScalarA1PostfreezeBridgeRejected(
                "cross-path R result lacks one comparison row")
        pair_row = pair_matches[0]
        relative = "evidence/" + pair_row["spec"]
        source_reference, source_raw = sources[relative]
        _transported, transport_raw = _transport_spec(
            source_raw, f_raw_by_k[row["f_k"]], "braiding")
        transport_reference = _transport_reference(
            transport_raw, PROPOSAL.BRAIDED_PRESENTATION_PROFILE)
        _put(assignments, transport_reference, transport_raw)
        r_rows.append({
            "pair_ordinal": pair_row["pair_ordinal"],
            "f_k": row["f_k"],
            "r_k": row["k"],
            "source_artifact": source_reference,
            "transport_artifact": transport_reference,
            "transport_raw": transport_raw,
            "source_cat": _exact_spec(source_raw, "source R")["cat"],
            "transport_cat": n_spec["cat"],
            "changed_fields": ["cat"],
            "terminal_verdict": row["verdict"],
            "joint_fr_equivalence_orbit":
                row["braided_equivalence_orbit"],
            "selected_intersection": pair_row[
                "exact_joint_f_r_identity_match"],
        })
    r_rows.sort(key=lambda row: row["pair_ordinal"])

    # This constructor runs only after the durable category tree has replayed.
    a1_batch = PROPOSAL.propose_a1_symmetry_category(
        1, environment=environment, source_mode=SOURCE_MODE)
    a1_record, a1_assignments = _batch_record(a1_batch)
    for reference, raw in a1_assignments.values():
        _put(assignments, reference, raw)
    if len(a1_batch.proposal_ids) != 1:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze A1 constructor did not freeze exactly one proposal")
    a1_reference, a1_raw = a1_batch.proposal(a1_batch.proposal_ids[0])

    selected_rows = [row for row in r_rows if row["selected_intersection"]]
    if len(selected_rows) != 1:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff lacks one unique joint F/R intersection")
    selected = selected_rows[0]
    selected_raw = assignments[
        selected["transport_artifact"]["artifact_id"]][1]
    category_spine = PROPOSAL.A1.ordinary_spine_integration(
        _exact_spec(selected_raw, "selected category transport"))
    a1_spine = PROPOSAL.A1.ordinary_spine_integration(
        _exact_spec(a1_raw, "post-freeze A1 proposal"))
    if not CI.compare_identity_for_write(
            category_spine["r_spine_identity"],
            a1_spine["r_spine_identity"]):
        raise ScalarA1PostfreezeBridgeRejected(
            "transported category and A1 proposal have different joint F/R identities")

    source_release_reference = sources[CROSSPATH.RELEASE_FILE][0]
    source_manifest_reference = sources[CROSSPATH.MANIFEST_RELATIVE][0]
    result_reference = sources[
        "evidence/category/" + ring + "/ring_result.json"][0]
    category_replay_reference = sources[
        "evidence/" + CROSSPATH.CATEGORY_REPLAY_FILE][0]
    comparison_reference = sources[
        "evidence/" + CROSSPATH.COMPARISON_FILE][0]
    body = {
        "schema": HANDOFF_BODY_SCHEMA,
        "activation": "transport-plus-constructor-proposal-only",
        "authority": HANDOFF_AUTHORITY,
        "source_release_root": CROSSPATH.RELEASE_ROOT_RELATIVE,
        "source_release": source_release_reference,
        "source_manifest": source_manifest_reference,
        "source_artifacts": bindings,
        "source_artifact_count": len(bindings),
        "source_artifact_accounting_sha256": _sha256(
            CI.canonical_bytes(bindings)),
        "category_result_source": result_reference,
        "category_replay_source": category_replay_reference,
        "comparison_source": comparison_reference,
        "n_input": {
            "source_artifact": n_source_reference,
            "transport_artifact": n_reference,
        },
        "fusion_presentations": [
            {key: _copy_exact(value) for key, value in row.items()
             if key != "transport_raw"}
            for row in f_rows],
        "braided_presentations": [
            {key: _copy_exact(value) for key, value in row.items()
             if key != "transport_raw"}
            for row in r_rows],
        "fusion_transport_batch": fusion_record,
        "a1_batch": a1_record,
        "a1_proposal": a1_reference,
        "category_completeness": {
            "f_raw_solution_count":
                comparison["category_phase"]["f_raw_solution_count"],
            "f_equivalence_orbit_count":
                comparison["category_phase"]["f_equivalence_orbit_count"],
            "joint_f_r_raw_solution_count":
                comparison["category_phase"]["braided_raw_solution_count"],
            "joint_f_r_equivalence_orbit_count": comparison[
                "category_phase"]["joint_f_r_equivalence_orbit_count"],
            "global_f_completeness_certified": comparison[
                "category_phase"]["global_f_completeness_certified"],
            "global_braided_completeness_certified": comparison[
                "category_phase"]["global_braided_completeness_certified"],
        },
        "selected_intersection": {
            "pair_ordinal": selected["pair_ordinal"],
            "f_k": selected["f_k"],
            "r_k": selected["r_k"],
            "category_presentation": selected["transport_artifact"],
            "a1_presentation": a1_reference,
            "identity_profile":
                "collision_safe_exact_joint_F_R_spine_identity",
        },
        "checks": _copy_exact(_CHECKS),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": HANDOFF_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "handoff_id": HANDOFF_PREFIX + _sha256(CI.canonical_bytes([
            "autotqft-scalar-a1-postfreeze-handoff@v1", body])),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["handoff_id"], HANDOFF_SCHEMA, raw)
    _put(assignments, reference, raw)
    frozen = {
        "document": document,
        "raw": raw,
        "reference": reference,
        "assignments": tuple(
            assignments[artifact_id]
            for artifact_id in sorted(assignments)),
    }
    open_postfreeze_handoff(raw, frozen["assignments"])
    return frozen


def _assignment_map(assignments):
    result = {}
    for row in assignments:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze handoff assignment has the wrong shape")
        reference = row[0]
        artifact_id = reference.get("artifact_id") if isinstance(
            reference, dict) else None
        if artifact_id in result:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze handoff repeats an assignment identity")
        _put(result, row[0], row[1])
    return result


def _validate_transport_rows(
        body, assignments, source_by_path, result, comparison, *,
        source_prefix=None):
    n_reference = body["n_input"]["transport_artifact"]
    n_pair = assignments.get(n_reference["artifact_id"])
    if n_pair is None or n_pair[0] != n_reference:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze N transport is absent")
    n_raw = n_pair[1]
    ring = result["ring"]
    if source_prefix is None:
        source_prefix = CROSSPATH.RELEASE_ROOT_RELATIVE + "/evidence/"
    if (
            not isinstance(source_prefix, str) or not source_prefix or
            not source_prefix.endswith("/") or
            CROSSPATH._SAFE_RELATIVE.fullmatch(source_prefix[:-1]) is None):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport source prefix is unsafe")
    f_fields = {
        "f_k", "source_artifact", "transport_artifact", "source_cat",
        "transport_cat", "changed_fields", "terminal_verdict",
        "f_equivalence_orbit",
    }
    f_rows = body["fusion_presentations"]
    result_f_by_k = {row["k"]: row for row in result["f_classes"]}
    if (
            not isinstance(f_rows, list) or
            any(not isinstance(row, dict) or set(row) != f_fields
                for row in f_rows) or
            any(not _is_positive_int(row["f_k"]) for row in f_rows) or
            f_rows != sorted(f_rows, key=lambda row: row["f_k"]) or
            len(result_f_by_k) != len(result["f_classes"]) or
            {row["f_k"] for row in f_rows} != set(result_f_by_k)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze F row universe differs from the exact result")
    f_raw_by_k = {}
    expected_f_ids = set()
    for row in f_rows:
        source = assignments.get(row["source_artifact"]["artifact_id"])
        transported = assignments.get(row["transport_artifact"]["artifact_id"])
        if source is None or transported is None or (
                source[0] != row["source_artifact"] or
                transported[0] != row["transport_artifact"]):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze F source or transport is absent")
        result_row = result_f_by_k[row["f_k"]]
        expected_source_path = (
            source_prefix + "category/" + ring + "/" +
            result_row["spec"])
        _document, expected_raw = _transport_spec(source[1], n_raw, "fusion")
        if (
                source_by_path.get(expected_source_path) != source[0] or
                expected_raw != transported[1] or
                not _exact_equal(row["changed_fields"], ["cat"]) or
                row["source_cat"] != _exact_spec(source[1], "source F")["cat"] or
                row["transport_cat"] != _exact_spec(n_raw, "N input")["cat"] or
                row["terminal_verdict"] != result_row["verdict"] or
                not _exact_equal(
                    row["f_equivalence_orbit"],
                    _f_orbit(result, row["f_k"])) or
                row["transport_artifact"] != _transport_reference(
                    transported[1], PROPOSAL.FUSION_PRESENTATION_PROFILE)):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze F transport record changed")
        if row["f_k"] in f_raw_by_k:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze F index is repeated")
        f_raw_by_k[row["f_k"]] = transported[1]
        expected_f_ids.add(row["transport_artifact"]["artifact_id"])

    r_fields = {
        "pair_ordinal", "f_k", "r_k", "source_artifact",
        "transport_artifact", "source_cat", "transport_cat",
        "changed_fields", "terminal_verdict",
        "joint_fr_equivalence_orbit", "selected_intersection",
    }
    r_rows = body["braided_presentations"]
    result_r_by_pair = {
        ordinal: row for ordinal, row in enumerate(result["braidings"], 1)}
    comparison_by_pair = {
        row["pair_ordinal"]: row
        for row in comparison["category_presentations"]}
    if (
            not isinstance(r_rows, list) or
            any(not isinstance(row, dict) or set(row) != r_fields
                for row in r_rows) or
            any(not all(_is_positive_int(row[field]) for field in (
                "pair_ordinal", "f_k", "r_k")) for row in r_rows) or
            r_rows != sorted(r_rows, key=lambda row: row["pair_ordinal"]) or
            len(comparison_by_pair) != len(comparison["category_presentations"]) or
            {row["pair_ordinal"] for row in r_rows} != set(result_r_by_pair) or
            set(result_r_by_pair) != set(comparison_by_pair)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze joint F/R row universe differs from its sources")
    selected = []
    pair_ordinals = set()
    for row in r_rows:
        source = assignments.get(row["source_artifact"]["artifact_id"])
        transported = assignments.get(row["transport_artifact"]["artifact_id"])
        if source is None or transported is None or row["f_k"] not in f_raw_by_k:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze R source, transport, or F parent is absent")
        result_row = result_r_by_pair[row["pair_ordinal"]]
        comparison_row = comparison_by_pair[row["pair_ordinal"]]
        expected_source_path = (
            source_prefix + comparison_row["spec"])
        _document, expected_raw = _transport_spec(
            source[1], f_raw_by_k[row["f_k"]], "braiding")
        if (
                source[0] != row["source_artifact"] or
                transported[0] != row["transport_artifact"] or
                source_by_path.get(expected_source_path) != source[0] or
                _sha256(source[1]) != comparison_row["spec_sha256"] or
                expected_raw != transported[1] or
                not _exact_equal(row["changed_fields"], ["cat"]) or
                row["source_cat"] !=
                    _exact_spec(source[1], "source R")["cat"] or
                row["transport_cat"] !=
                    _exact_spec(f_raw_by_k[row["f_k"]], "F parent")["cat"] or
                not _exact_equal(row["f_k"], result_row["f_k"]) or
                not _exact_equal(row["f_k"], comparison_row["f_k"]) or
                not _exact_equal(row["r_k"], result_row["k"]) or
                not _exact_equal(row["r_k"], comparison_row["r_k"]) or
                row["terminal_verdict"] != result_row["verdict"] or
                row["terminal_verdict"] !=
                    comparison_row["terminal_verdict"] or
                not _exact_equal(
                    row["joint_fr_equivalence_orbit"],
                    result_row["braided_equivalence_orbit"]) or
                not _exact_equal(
                    row["joint_fr_equivalence_orbit"],
                    comparison_row["braided_equivalence_orbit"]) or
                row["selected_intersection"] is not
                    comparison_row["exact_joint_f_r_identity_match"] or
                row["transport_artifact"] != _transport_reference(
                    transported[1], PROPOSAL.BRAIDED_PRESENTATION_PROFILE)):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze R transport record changed")
        if row["pair_ordinal"] in pair_ordinals:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze joint F/R pair is repeated")
        pair_ordinals.add(row["pair_ordinal"])
        if row["selected_intersection"]:
            selected.append(row)
    if len(selected) != 1:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze transport lacks one selected intersection")
    fusion_batch = _transport_batch_from_record(
        body["fusion_transport_batch"], assignments, "fusion")
    if set(fusion_batch.presentation_ids) != expected_f_ids:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze fusion transport batch differs from all frozen F "
            "transports")
    return n_raw, f_raw_by_k, selected[0], fusion_batch


def loads_postfreeze_handoff(raw):
    """Validate one exact handoff envelope without resolving dependencies."""
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff bytes are not canonical")
    if not isinstance(document, dict) or set(document) != {
            "schema", "canonicalizer", "digest_algorithm", "handoff_id",
            "body"}:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff envelope changed")
    body = document["body"]
    required = {
        "schema", "activation", "authority", "source_release_root",
        "source_release", "source_manifest", "source_artifacts",
        "source_artifact_count", "source_artifact_accounting_sha256",
        "category_result_source", "category_replay_source",
        "comparison_source", "n_input",
        "fusion_presentations", "braided_presentations",
        "fusion_transport_batch",
        "a1_batch", "a1_proposal", "category_completeness",
        "selected_intersection", "checks", *_FALSE_AUTHORITY_FIELDS,
    }
    expected_id = HANDOFF_PREFIX + _sha256(CI.canonical_bytes([
        "autotqft-scalar-a1-postfreeze-handoff@v1", body]))
    if (
            set(body) != required or
            document["schema"] != HANDOFF_SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            document["handoff_id"] != expected_id or
            body["schema"] != HANDOFF_BODY_SCHEMA or
            body["activation"] !=
                "transport-plus-constructor-proposal-only" or
            body["authority"] != HANDOFF_AUTHORITY or
            body["source_release_root"] != CROSSPATH.RELEASE_ROOT_RELATIVE or
            not _exact_equal(body["checks"], _CHECKS) or
            any(body[field] is not False for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff crossed its fixed no-authority boundary")
    source_rows = body["source_artifacts"]
    if (
            not isinstance(source_rows, list) or not source_rows or
            any(not isinstance(row, dict) or set(row) != {"path", "artifact"}
                for row in source_rows) or
            source_rows != sorted(source_rows, key=lambda row: row["path"]) or
            len({row["path"] for row in source_rows}) != len(source_rows) or
            body["source_artifact_count"] != len(source_rows) or
            body["source_artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(source_rows))):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source-tree accounting changed")
    for row in source_rows:
        if (not isinstance(row["path"], str) or
                CROSSPATH._SAFE_RELATIVE.fullmatch(row["path"]) is None):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze source path is not repository relative")
        try:
            CONTRACT._validate_artifact_reference(row["artifact"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze source row has an invalid reference") from exc
        if row["artifact"]["artifact_schema"] != "json-document-source@v1":
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze source row changed profile")
    return document


def open_postfreeze_handoff(raw, assignment_rows):
    """Reopen a handoff exclusively from exact bytes and assignments."""
    document = loads_postfreeze_handoff(raw)
    body = document["body"]

    assignments = _assignment_map(assignment_rows)
    handoff_reference = CONTRACT.artifact_reference(
        document["handoff_id"], HANDOFF_SCHEMA, raw)
    if assignments.get(document["handoff_id"]) != (handoff_reference, raw):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff does not bind its own exact bytes")
    source_rows = body["source_artifacts"]
    if (
            source_rows != sorted(source_rows, key=lambda row: row["path"]) or
            len({row["path"] for row in source_rows}) != len(source_rows) or
            body["source_artifact_count"] != len(source_rows) or
            body["source_artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(source_rows))):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source-tree accounting changed")
    source_ids = set()
    source_by_path = {}
    for row in source_rows:
        reference = row["artifact"]
        pair = assignments.get(reference["artifact_id"])
        if (
                pair is None or pair[0] != reference or
                reference != _source_reference(row["path"], pair[1])):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze source binding changed")
        source_ids.add(reference["artifact_id"])
        source_by_path[row["path"]] = reference
    expected_release_path = (
        CROSSPATH.RELEASE_ROOT_RELATIVE + "/" + CROSSPATH.RELEASE_FILE)
    if (
            body["source_release"] != source_by_path.get(expected_release_path) or
            body["source_manifest"] !=
                source_by_path.get(CROSSPATH.MANIFEST_RELATIVE)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze release root or manifest names another source")
    release_raw = assignments[body["source_release"]["artifact_id"]][1]
    try:
        release = CI.loads_exact_json(release_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source release is not exact JSON") from exc
    if not isinstance(release, dict):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source release is not an object")
    release_required = {
        "schema", "claim_grade", "code_snapshot", "manifest",
        "evidence_root", "scientific_projection_sha256",
        "promotion_attestation_sha256", "artifact_set_sha256", "artifacts",
        "checks",
    }
    release_artifacts = release.get("artifacts", [])
    manifest_raw = assignments[body["source_manifest"]["artifact_id"]][1]
    _validate_promoted_manifest(manifest_raw)
    if (
            CI.canonical_bytes(release) != release_raw or
            not isinstance(release, dict) or set(release) != release_required or
            release.get("schema") != CROSSPATH.RELEASE_SCHEMA or
            release.get("claim_grade") != CROSSPATH.CLAIM_GRADE or
            release.get("evidence_root") != "evidence" or
            not _exact_equal(release.get("manifest"), {
                "file": CROSSPATH.MANIFEST_RELATIVE,
                "sha256": _sha256(manifest_raw),
            }) or
            not _exact_equal(release.get("checks"), {
                "release_written_only_after_fresh_reproduction": True,
                "release_file_written_last": True,
                "immutable_no_overwrite_writer": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            }) or
            not isinstance(release_artifacts, list) or
            any(
                not isinstance(row, dict) or set(row) != {"file", "sha256"} or
                not isinstance(row.get("file"), str) or
                CROSSPATH._SAFE_RELATIVE.fullmatch(row["file"]) is None or
                not isinstance(row.get("sha256"), str) or
                CROSSPATH._SHA256.fullmatch(row["sha256"]) is None
                for row in release_artifacts) or
            release_artifacts != sorted(
                release_artifacts, key=lambda row: row["file"]) or
            release.get("artifact_set_sha256") !=
                CROSSPATH._tree_digest(release_artifacts)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source release envelope changed")
    expected_source_paths = {
        expected_release_path, CROSSPATH.MANIFEST_RELATIVE} | {
        CROSSPATH.RELEASE_ROOT_RELATIVE + "/" + row["file"]
        for row in release_artifacts}
    if set(source_by_path) != expected_source_paths:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff omitted or added a release-tree artifact")
    release_rows = {row["file"]: row for row in release_artifacts}
    if len(release_rows) != len(release_artifacts):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze source release repeats an artifact path")
    for relative, row in release_rows.items():
        reference = source_by_path[
            CROSSPATH.RELEASE_ROOT_RELATIVE + "/" + relative]
        if assignments[reference["artifact_id"]][0] != reference or (
                _sha256(assignments[reference["artifact_id"]][1]) !=
                row["sha256"]):
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze source release digest accounting changed")
    for reference in (
            body["source_release"], body["source_manifest"],
            body["category_result_source"], body["category_replay_source"],
            body["comparison_source"], body["n_input"]["source_artifact"]):
        if reference["artifact_id"] not in source_ids:
            raise ScalarA1PostfreezeBridgeRejected(
                "post-freeze named source is outside the source tree")

    attestation_path = (
        CROSSPATH.RELEASE_ROOT_RELATIVE + "/" + CROSSPATH.PROMOTION_FILE)
    attestation_reference = source_by_path.get(attestation_path)
    if attestation_reference is None:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze promotion attestation is absent")
    attestation_raw = assignments[attestation_reference["artifact_id"]][1]
    try:
        attestation = CI.loads_exact_json(attestation_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze promotion attestation is not exact JSON") from exc
    if (
            CI.canonical_bytes(attestation) != attestation_raw or
            not isinstance(attestation, dict) or
            set(attestation) != {
                "schema", "code_snapshot",
                "source_evidence_artifact_set_sha256",
                "fresh_evidence_artifact_set_sha256",
                "scientific_projection_sha256", "checks"} or
            attestation.get("schema") != CROSSPATH.PROMOTION_SCHEMA or
            attestation.get("code_snapshot") != release["code_snapshot"] or
            attestation.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"] or
            not _exact_equal(attestation.get("checks"), {
                "fresh_category_solver_rerun_before_promotion": True,
                "fresh_independent_category_replay_passed": True,
                "fresh_symmetry_replay_passed": True,
                "source_and_fresh_scientific_projections_equal": True,
                "operational_timing_or_memory_not_used_as_scientific_input":
                    True,
                "product_ingest_performed": False,
            }) or
            _sha256(attestation_raw) !=
                release["promotion_attestation_sha256"]):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze promotion attestation changed")

    result_raw = assignments[
        body["category_result_source"]["artifact_id"]][1]
    result = _finite_json(result_raw, "post-freeze category result")
    n_raw = assignments[body["n_input"]["source_artifact"]["artifact_id"]][1]
    n_document = _exact_spec(n_raw, "post-freeze source N input")
    try:
        CROSSPATH._validate_strict_result(
            result, n_document, release["code_snapshot"])
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze category result lost strict F/R coverage") from exc
    comparison_raw = assignments[
        body["comparison_source"]["artifact_id"]][1]
    try:
        comparison = CI.loads_exact_json(comparison_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze comparison source is not exact JSON") from exc
    if (
            CI.canonical_bytes(comparison) != comparison_raw or
            not isinstance(comparison, dict) or
            comparison.get("schema") != CROSSPATH.COMPARISON_SCHEMA or
            not isinstance(comparison.get("category_presentations"), list)):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze comparison source changed shape")
    ring = result["ring"]
    release_prefix = CROSSPATH.RELEASE_ROOT_RELATIVE + "/"
    expected_named_paths = {
        "category_result_source": (
            release_prefix + "evidence/category/" + ring +
            "/ring_result.json"),
        "category_replay_source": (
            release_prefix + "evidence/" + CROSSPATH.CATEGORY_REPLAY_FILE),
        "comparison_source": (
            release_prefix + "evidence/" + CROSSPATH.COMPARISON_FILE),
    }
    if (
            body["n_input"]["source_artifact"] != source_by_path.get(
                release_prefix + "evidence/category/" + ring + ".json") or
            any(body[field] != source_by_path.get(path)
                for field, path in expected_named_paths.items())):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze named scientific source changed its exact path")

    completeness = body["category_completeness"]
    if not _exact_equal(completeness, {
            "f_raw_solution_count": len(body["fusion_presentations"]),
            "f_equivalence_orbit_count": len(body["fusion_presentations"]),
            "joint_f_r_raw_solution_count":
                len(body["braided_presentations"]),
            "joint_f_r_equivalence_orbit_count":
                len(body["braided_presentations"]),
            "global_f_completeness_certified": True,
            "global_braided_completeness_certified": True,
            }):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze category completeness projection changed")
    n_raw, f_raw_by_k, selected, fusion_batch = _validate_transport_rows(
        body, assignments, source_by_path, result, comparison)
    a1_batch = _batch_from_record(body["a1_batch"], assignments, "A1")
    if a1_batch.proposal_ids != (body["a1_proposal"]["artifact_id"],):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze A1 batch changed its unique proposal")
    a1_reference, a1_raw = a1_batch.proposal(a1_batch.proposal_ids[0])
    if a1_reference != body["a1_proposal"]:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze A1 proposal reference changed")
    selection = body["selected_intersection"]
    if not _exact_equal(selection, {
            "pair_ordinal": selected["pair_ordinal"],
            "f_k": selected["f_k"],
            "r_k": selected["r_k"],
            "category_presentation": selected["transport_artifact"],
            "a1_presentation": a1_reference,
            "identity_profile":
                "collision_safe_exact_joint_F_R_spine_identity",
            }):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze selected intersection changed")

    phase = comparison.get("category_phase", {})
    expected_completeness = {
        "f_raw_solution_count": phase.get("f_raw_solution_count"),
        "f_equivalence_orbit_count": phase.get("f_equivalence_orbit_count"),
        "joint_f_r_raw_solution_count": phase.get(
            "braided_raw_solution_count"),
        "joint_f_r_equivalence_orbit_count": phase.get(
            "joint_f_r_equivalence_orbit_count"),
        "global_f_completeness_certified": phase.get(
            "global_f_completeness_certified"),
        "global_braided_completeness_certified": phase.get(
            "global_braided_completeness_certified"),
    }
    comparison_matches = [
        row for row in comparison.get("category_presentations", [])
        if row.get("pair_ordinal") == selection["pair_ordinal"] and
            row.get("f_k") == selection["f_k"] and
            row.get("r_k") == selection["r_k"] and
            row.get("exact_joint_f_r_identity_match") is True]
    if (
            CI.canonical_bytes(comparison) != comparison_raw or
            comparison.get("schema") != CROSSPATH.COMPARISON_SCHEMA or
            comparison.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"] or
            not _exact_equal(
                body["category_completeness"], expected_completeness) or
            not _exact_equal(
                comparison.get("unique_exact_joint_f_r_match_pair_ordinal"),
                selection["pair_ordinal"]) or
            len(comparison_matches) != 1):
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze handoff differs from its exact comparison source")

    expected_assignment_ids = set(source_ids)
    expected_assignment_ids.add(document["handoff_id"])
    expected_assignment_ids.add(body["n_input"]["transport_artifact"]["artifact_id"])
    expected_assignment_ids.update(
        row["transport_artifact"]["artifact_id"]
        for row in body["fusion_presentations"])
    expected_assignment_ids.update(
        row["transport_artifact"]["artifact_id"]
        for row in body["braided_presentations"])
    expected_assignment_ids.update(
        row["artifact_id"]
        for row in body["fusion_transport_batch"]["artifact_index"])
    expected_assignment_ids.update(
        row["artifact_id"] for row in body["a1_batch"]["artifact_index"])
    if set(assignments) != expected_assignment_ids:
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze exact assignment universe differs from the handoff")
    selected_raw = assignments[
        selected["transport_artifact"]["artifact_id"]][1]
    category_spine = PROPOSAL.A1.ordinary_spine_integration(
        _exact_spec(selected_raw, "selected transported category"))
    a1_spine = PROPOSAL.A1.ordinary_spine_integration(
        _exact_spec(a1_raw, "reopened A1 proposal"))
    if not CI.compare_identity_for_write(
            category_spine["r_spine_identity"],
            a1_spine["r_spine_identity"]):
        raise ScalarA1PostfreezeBridgeRejected(
            "reopened handoff changed the selected joint F/R identity")
    return {
        "document": document,
        "assignments": assignments,
        "n_raw": n_raw,
        "f_raw_by_k": f_raw_by_k,
        "selected": selected,
        "fusion_transport_batch": fusion_batch,
        "a1_batch": a1_batch,
    }


def _transport_batch_reference(batch):
    if type(batch) is not TRANSPORT.ResolvedTransportBatch:
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary received another batch type")
    batch = batch.fresh_resolve()
    document = batch.batch
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["batch_id"], TRANSPORT.BATCH_SCHEMA, raw)
    if batch.artifact_reference(document["batch_id"]) != reference or (
            batch.artifact_bytes(document["batch_id"]) != raw):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary batch root changed")
    return reference


def _proved_receipt_reference(execution, label):
    try:
        receipt = execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
        reference = CONTRACT.document_reference(receipt)
        raw = execution.artifact_bytes(reference["artifact_id"])
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " has no exact verification receipt") from exc
    if (
            receipt["body"]["outcome"] != "PROVED" or
            raw != CI.canonical_bytes(receipt)):
        raise ScalarA1PostfreezeBridgeRejected(
            label + " is not one exact positive verification receipt")
    return receipt, reference


def _require_reference_profile(reference, profiles, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " reference is invalid") from exc
    if reference["artifact_schema"] not in profiles:
        raise ScalarA1PostfreezeBridgeRejected(
            label + " reference changed profile")
    return reference


def loads_transport_verification_summary(raw):
    """Load the complete typed scalar sibling-receipt summary."""
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary bytes are not canonical")
    required = {
        "schema", "canonicalizer", "digest_algorithm", "summary_id", "body"}
    body_fields = {
        "activation", "authority", "handoff", "fusion_transport_batch",
        "fusion_receipts", "braiding_transport_batches",
        "braiding_receipts", "selected_pair_ordinal", "selected_f_k",
        "selected_r_k", "all_declared_siblings_verified",
        "producer_invocation_claimed", "producer_normal_return_claimed",
        "raw_engine_candidate_accounting_claimed",
        "proposal_cr1_integration_claimed", "scientific_authority",
        "category_identity_authority", "equivalence_authority",
        "admission_authority", "released_authority", "writer_authority",
        "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != TRANSPORT_VERIFICATION_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != body_fields):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary changed shape")
    body = document["body"]
    if (
            body["activation"] != "transport-verification-only" or
            body["authority"] != TRANSPORT_VERIFICATION_AUTHORITY or
            body["all_declared_siblings_verified"] is not True or
            any(body[field] is not False for field in (
                "producer_invocation_claimed",
                "producer_normal_return_claimed",
                "raw_engine_candidate_accounting_claimed",
                "proposal_cr1_integration_claimed",
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "released_authority", "writer_authority",
                "product_authority"))):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary crossed its authority")
    _require_reference_profile(
        body["handoff"], {HANDOFF_SCHEMA}, "transport handoff")
    _require_reference_profile(
        body["fusion_transport_batch"], {TRANSPORT.BATCH_SCHEMA},
        "fusion transport batch")

    fusion_rows = body["fusion_receipts"]
    batch_rows = body["braiding_transport_batches"]
    braiding_rows = body["braiding_receipts"]
    if (
            not isinstance(fusion_rows, list) or not fusion_rows or
            not isinstance(batch_rows, list) or not batch_rows or
            not isinstance(braiding_rows, list) or not braiding_rows or
            any(not isinstance(row, dict) or
                set(row) != {"f_k", "presentation", "receipt"}
                for row in fusion_rows) or
            any(not isinstance(row, dict) or set(row) != {"f_k", "batch"}
                for row in batch_rows) or
            any(not isinstance(row, dict) or set(row) != {
                "pair_ordinal", "f_k", "presentation", "receipt"}
                for row in braiding_rows)):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification sibling rows changed shape")
    if (
            fusion_rows != sorted(fusion_rows, key=lambda row: row["f_k"]) or
            batch_rows != sorted(batch_rows, key=lambda row: row["f_k"]) or
            braiding_rows != sorted(
                braiding_rows, key=lambda row: row["pair_ordinal"]) or
            any(not _is_positive_int(row["f_k"]) for row in fusion_rows) or
            any(not _is_positive_int(row["f_k"]) for row in batch_rows) or
            any(not _is_positive_int(row["f_k"]) or
                not _is_positive_int(row["pair_ordinal"])
                for row in braiding_rows)):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification sibling order or ordinal changed")
    fusion_keys = [row["f_k"] for row in fusion_rows]
    batch_keys = [row["f_k"] for row in batch_rows]
    pair_keys = [row["pair_ordinal"] for row in braiding_rows]
    if (
            len(fusion_keys) != len(set(fusion_keys)) or
            len(batch_keys) != len(set(batch_keys)) or
            len(pair_keys) != len(set(pair_keys)) or
            batch_keys != fusion_keys or
            any(row["f_k"] not in set(fusion_keys)
                for row in braiding_rows)):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification sibling universe changed")
    for row in fusion_rows:
        _require_reference_profile(
            row["presentation"], {PROPOSAL.FUSION_PRESENTATION_PROFILE},
            "verified F presentation")
        _require_reference_profile(
            row["receipt"], {CONTRACT.RECEIPT_SCHEMA},
            "verified F receipt")
    for row in batch_rows:
        _require_reference_profile(
            row["batch"], {TRANSPORT.BATCH_SCHEMA},
            "braiding transport batch")
    for row in braiding_rows:
        _require_reference_profile(
            row["presentation"], {PROPOSAL.BRAIDED_PRESENTATION_PROFILE},
            "verified F/R presentation")
        _require_reference_profile(
            row["receipt"], {CONTRACT.RECEIPT_SCHEMA},
            "verified F/R receipt")
    selected = [
        row for row in braiding_rows
        if row["pair_ordinal"] == body["selected_pair_ordinal"] and
            row["f_k"] == body["selected_f_k"]]
    if (
            not _is_positive_int(body["selected_pair_ordinal"]) or
            not _is_positive_int(body["selected_f_k"]) or
            not _is_positive_int(body["selected_r_k"]) or
            len(selected) != 1):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification selected pair changed")
    expected_id = TRANSPORT_VERIFICATION_PREFIX + _sha256(
        CI.canonical_bytes([
            "autotqft-scalar-a1-postfreeze-transport-verification@v1",
            body,
        ]))
    if document["summary_id"] != expected_id:
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary identity changed")
    return document


def transport_verification_summary_reference(document):
    """Return the compact reference of a validated summary."""
    raw = CI.canonical_bytes(document)
    exact = loads_transport_verification_summary(raw)
    return CONTRACT.artifact_reference(
        exact["summary_id"], TRANSPORT_VERIFICATION_SCHEMA, raw)


def _transport_verification_summary(
        handoff_raw, fusion_batch, fusion_executions, braiding_batches,
        braiding_executions, selected):
    """Bind all candidate receipts while explicitly denying proposal causality."""
    handoff = CI.loads_exact_json(handoff_raw.decode("utf-8"))
    handoff_reference = CONTRACT.artifact_reference(
        handoff["handoff_id"], HANDOFF_SCHEMA, handoff_raw)
    fusion_batch_reference = _transport_batch_reference(fusion_batch)
    fusion_rows = []
    fusion_receipts = {}
    for f_k, execution in sorted(fusion_executions.items()):
        if not _is_positive_int(f_k):
            raise ScalarA1PostfreezeBridgeRejected(
                "transport verification summary has an invalid F ordinal")
        receipt, reference = _proved_receipt_reference(
            execution, "transported F sibling")
        fusion_receipts[f_k] = receipt
        fusion_rows.append({
            "f_k": f_k,
            "presentation": receipt["body"]["subject"],
            "receipt": reference,
        })
    braiding_batch_rows = []
    for f_k, batch in sorted(braiding_batches.items()):
        if f_k not in fusion_receipts:
            raise ScalarA1PostfreezeBridgeRejected(
                "R transport batch lacks its verified F parent")
        batch_document = batch.batch
        expected_parent_receipt = CONTRACT.document_reference(
            fusion_receipts[f_k])
        if batch_document["body"]["parent_receipt"] != expected_parent_receipt:
            raise ScalarA1PostfreezeBridgeRejected(
                "R transport batch changed its exact F parent receipt")
        braiding_batch_rows.append({
            "f_k": f_k,
            "batch": _transport_batch_reference(batch),
        })
    braiding_rows = []
    for pair_ordinal, execution in sorted(braiding_executions.items()):
        if not _is_positive_int(pair_ordinal):
            raise ScalarA1PostfreezeBridgeRejected(
                "transport verification summary has an invalid pair ordinal")
        receipt, reference = _proved_receipt_reference(
            execution, "transported F/R sibling")
        parent_ids = receipt["body"]["parent_receipt_ids"]
        matching_f = [
            f_k for f_k, parent in fusion_receipts.items()
            if parent_ids == [parent["receipt_id"]]
        ]
        if len(matching_f) != 1:
            raise ScalarA1PostfreezeBridgeRejected(
                "transported F/R receipt lacks one exact F parent")
        braiding_rows.append({
            "pair_ordinal": pair_ordinal,
            "f_k": matching_f[0],
            "presentation": receipt["body"]["subject"],
            "receipt": reference,
        })
    selected_f_rows = [
        row for row in fusion_rows if row["f_k"] == selected["f_k"]]
    selected_r_rows = [
        row for row in braiding_rows
        if row["pair_ordinal"] == selected["pair_ordinal"] and
            row["f_k"] == selected["f_k"]]
    selected_parent = braiding_batches[selected["f_k"]].batch["body"][
        "parent_presentation"]
    if (
            len(selected_f_rows) != 1 or len(selected_r_rows) != 1 or
            selected_f_rows[0]["presentation"] != selected_parent or
            selected_r_rows[0]["presentation"] !=
                selected["transport_artifact"]):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary changed the selected pair")
    handoff_body = handoff["body"]
    expected_f = {
        row["f_k"]: row["transport_artifact"]
        for row in handoff_body["fusion_presentations"]}
    expected_r = {
        row["pair_ordinal"]: (row["f_k"], row["transport_artifact"])
        for row in handoff_body["braided_presentations"]}
    if (
            fusion_batch_reference !=
                handoff_body["fusion_transport_batch"]["batch"] or
            {row["f_k"]: row["presentation"] for row in fusion_rows} !=
                expected_f or
            {row["pair_ordinal"]: (row["f_k"], row["presentation"])
             for row in braiding_rows} != expected_r or
            {row["f_k"] for row in braiding_batch_rows} != set(expected_f) or
            len(fusion_rows) != len(expected_f) or
            len(braiding_rows) != len(expected_r)):
        raise ScalarA1PostfreezeBridgeRejected(
            "transport verification summary omitted or added a declared "
            "sibling")
    body = {
        "activation": "transport-verification-only",
        "authority": TRANSPORT_VERIFICATION_AUTHORITY,
        "handoff": handoff_reference,
        "fusion_transport_batch": fusion_batch_reference,
        "fusion_receipts": fusion_rows,
        "braiding_transport_batches": braiding_batch_rows,
        "braiding_receipts": braiding_rows,
        "selected_pair_ordinal": selected["pair_ordinal"],
        "selected_f_k": selected["f_k"],
        "selected_r_k": selected["r_k"],
        "all_declared_siblings_verified": True,
        "producer_invocation_claimed": False,
        "producer_normal_return_claimed": False,
        "raw_engine_candidate_accounting_claimed": False,
        "proposal_cr1_integration_claimed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": TRANSPORT_VERIFICATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "summary_id": TRANSPORT_VERIFICATION_PREFIX + _sha256(
            CI.canonical_bytes([
                "autotqft-scalar-a1-postfreeze-transport-verification@v1",
                body,
            ])),
        "body": body,
    }
    summary_raw = CI.canonical_bytes(document)
    loads_transport_verification_summary(summary_raw)
    return {
        "document": document,
        "raw": summary_raw,
        "reference": CONTRACT.artifact_reference(
            document["summary_id"], TRANSPORT_VERIFICATION_SCHEMA,
            summary_raw),
    }


def verify_postfreeze_handoff(raw, assignment_rows, *, environment=None):
    """Verify every transported sibling without inventing producer provenance."""
    opened = open_postfreeze_handoff(raw, assignment_rows)
    body = opened["document"]["body"]
    assignments = opened["assignments"]
    clean_environment = PROPOSAL._scrubbed_environment(environment)
    fusion_executions = {}
    for row in body["fusion_presentations"]:
        proposal_id = row["transport_artifact"]["artifact_id"]
        execution = TRANSPORT.verify_one_presentation(
            opened["fusion_transport_batch"], proposal_id,
            environment=clean_environment)
        if execution.receipt["body"]["outcome"] != "PROVED":
            raise ScalarA1PostfreezeBridgeRejected(
                "one transported F sibling did not verify")
        fusion_executions[row["f_k"]] = execution

    braiding_transport_batches = {}
    braiding_executions = {}
    for f_row in body["fusion_presentations"]:
        f_k = f_row["f_k"]
        parent_execution = fusion_executions[f_k]
        parent_reference, parent_raw = opened[
            "fusion_transport_batch"].presentation(
            f_row["transport_artifact"]["artifact_id"])
        receipt_reference = CONTRACT.document_reference(
            parent_execution.receipt)
        receipt_raw = parent_execution.artifact_bytes(
            receipt_reference["artifact_id"])
        rows = []
        source_rows = []
        for row in body["braided_presentations"]:
            if row["f_k"] != f_k:
                continue
            rows.append(row)
            source_rows.append({
                "source_artifact": row["source_artifact"],
                "source_raw": assignments[
                    row["source_artifact"]["artifact_id"]][1],
                "transport_artifact": row["transport_artifact"],
                "transport_raw": assignments[
                    row["transport_artifact"]["artifact_id"]][1],
                "source_coordinate": {
                    "pair_ordinal": row["pair_ordinal"],
                    "f_k": row["f_k"],
                    "r_k": row["r_k"],
                },
            })
        try:
            batch = TRANSPORT.build_transport_batch(
                "braiding", parent_reference, parent_raw, source_rows,
                parent_receipt=(receipt_reference, receipt_raw))
        except (TypeError, ValueError) as exc:
            raise ScalarA1PostfreezeBridgeRejected(
                "one post-freeze R transport family failed exact replay") from exc
        braiding_transport_batches[f_k] = batch
        for row in rows:
            proposal_id = row["transport_artifact"]["artifact_id"]
            execution = TRANSPORT.verify_one_presentation(
                batch, proposal_id, parent_execution=parent_execution,
                environment=clean_environment)
            if execution.receipt["body"]["outcome"] != "PROVED":
                raise ScalarA1PostfreezeBridgeRejected(
                    "one transported joint F/R sibling did not verify")
            braiding_executions[row["pair_ordinal"]] = execution

    a1_execution = PROPOSAL.verify_one_proposal(
        opened["a1_batch"], body["a1_proposal"]["artifact_id"],
        environment=clean_environment)
    if a1_execution.receipt["body"]["outcome"] != "PROVED":
        raise ScalarA1PostfreezeBridgeRejected(
            "post-freeze A1 proposal did not verify")

    selected = opened["selected"]
    a1_closure = CR1.close_a1_symmetry_receipt(
        opened["a1_batch"], a1_execution)
    verification_summary = _transport_verification_summary(
        raw, opened["fusion_transport_batch"], fusion_executions,
        braiding_transport_batches, braiding_executions, selected)
    return {
        "scalar_transport_verification_summary": verification_summary,
        "a1_closure": a1_closure,
        "fusion_transport_batch": opened["fusion_transport_batch"],
        "fusion_executions": fusion_executions,
        "braiding_transport_batches": braiding_transport_batches,
        "braiding_executions": braiding_executions,
        "a1_batch": opened["a1_batch"],
        "a1_execution": a1_execution,
        "selected_pair_ordinal": selected["pair_ordinal"],
        "all_f_sibling_receipts_proved":
            len(fusion_executions) == len(body["fusion_presentations"]),
        "all_joint_fr_sibling_receipts_proved":
            len(braiding_executions) == len(body["braided_presentations"]),
        "category_solver_invoked_by_bridge": False,
        "category_producer_normal_return_claimed_by_bridge": False,
        "scalar_proposal_cr1_integrated": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
