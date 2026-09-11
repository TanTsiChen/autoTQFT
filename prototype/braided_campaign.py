"""Historical strict braided calibration readers and shared A1 checks.

The fixed sixteen-ring campaign launcher and final-report producer are retired.
Its original manifest, partial attempts and exact producing revisions remain
historical evidence, not a completed category census. Current arbitrary N-only
search uses the existing ring/cohort executors; no replacement launcher lives
here. These retained readers preserve the complete calibration denominator,
strict parent-only result checks, source firewall and independent A1 replay.
"""
import collections
import glob
import hashlib
import json
import os
import re
import subprocess

import category_l0_canon as L0_CANON
import db_schema
import kb_validity


MANIFEST_SCHEMA = "braided-multfree-campaign-manifest@v1"
JOINT_EQUIVALENCE_RULESET = "equivalence@v1-joint-fr-gauge@2"
EXACT_VALUE_CONTRACT = "spec@v3-real_imag_lex_exact@v1"
F_POINT_COUNT_MODEL = (
    "scheme_length_plus_trace_form_distinct_points_char0@v1")
F_COVERAGE_CONTRACT = (
    "full_ideal_child_chart_atlas_or_rank_one_trivial_theorem")
OUTPUT_AUTHORITY = (
    "fusion_and_braided_parents_only_no_refinement_children")
F_PARENT_ROW_REQUIRED_FIELDS = frozenset({
    "k", "spec", "verdict", "detail",
})
F_PARENT_ROW_ALLOWED_FIELDS = (
    F_PARENT_ROW_REQUIRED_FIELDS | {"chart_leaf", "gauge_class"})
PARENT_PROFILE_DATA_FIELDS = frozenset({
    "rank", "twist_h", "twist_h_exact", "twist_h_by_label_exact",
    "gauss", "gauss_phase_exact", "central_charge_mod_8_exact",
    "pseudo_unitary", "unitarizability",
    "spherical_structure", "spherical_structure_origin",
    "ribbon_structure", "ribbon_structure_origin",
    "muger_center_kind", "muger_center_simple_labels",
    "global_dimension", "fp_global_dimension", "lower_rung",
})
BRAIDED_PARENT_ROW_REQUIRED_FIELDS = frozenset({
    "f_k", "k", "spec", "verdict", "detail", "seconds",
    "braided_gauge_class", "braided_equivalence_orbit",
})
BRAIDED_PARENT_ROW_ALLOWED_FIELDS = (
    BRAIDED_PARENT_ROW_REQUIRED_FIELDS | PARENT_PROFILE_DATA_FIELDS)

SHA256 = re.compile(r"^[0-9a-f]{64}$")
OWN_CANON_RING = re.compile(r"^R([1-9][0-9]*)_([0-9]{3})$")
SOLVED_ENTRY = re.compile(
    r"^SOLVED:(R[1-9][0-9]*_[0-9]{3})/([1-9][0-9]*)(?:/R([1-9][0-9]*))?$")

# This is a compatibility routing vocabulary for freezing the historical
# debug-KB scope only.  It grants no category validity, identity, admission or
# product authority.  Unknown/future strings fail closed instead of silently
# entering the finite campaign denominator.  The first six tags are the
# current ring_result@v2 language boundary; the remaining tags are the exact
# legacy spellings present in the frozen own-canon snapshot.
HISTORICAL_BRAIDED_SCOPE_TYPES = frozenset(
    db_schema.CURRENT_BRAIDED_TERMINAL_VERDICTS | {
        "UMTC", "MTC_nonunitary", "premodular_nonunitary", "fusion",
    })

# Frozen v1 spelling retained only so the historical manifest remains
# byte-compatible.  It is not a truthful current-product selector; the loader
# interprets it solely as the legacy debug calibration universe described by
# ``_legacy_debug_calibration_snapshot``.
_LEGACY_TARGET_SELECTOR_TOKEN = (
    "current_valid_own_canon_SOLVED_fusion_parent_rings")


def _historical_braided_scope_routing(entry):
    classification = entry.get("classification") or {}
    type_tag = classification.get("type")
    profile = classification.get("profile")
    if type_tag not in HISTORICAL_BRAIDED_SCOPE_TYPES:
        return False
    if profile not in {"braided@v1", "modular@v1"}:
        return False
    obj = (entry.get("payload") or {}).get("object") or {}
    if type_tag == "fusion":
        # The only historical braided-child use is the rank-one trivial
        # category, whose scalar R-coordinate set is empty.  A general fusion
        # tag is not a positive braiding verdict.
        return obj.get("rank") == 1 and obj.get("R") == {}
    return True

EXTERNAL_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
})

# Every production-side Julia control is removed before this profile is
# installed.  Thus a contributor's ambient shell cannot silently change the
# campaign algorithm or its scientific request.
SOLVER_CONTROL_ENVIRONMENT = frozenset({
    "AUTOTQFT_C4_BOUNDED_GB",
    "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET",
    "AUTOTQFT_C4_CANDIDATE_SEARCH",
    "AUTOTQFT_C4_CANDIDATE_WINDOW",
    "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS",
    "AUTOTQFT_C4_CERTIFICATE_FIRST",
    "AUTOTQFT_C4_EXACT_GB",
    "AUTOTQFT_C4_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_EXACT_PREFIX_PROBE",
    "AUTOTQFT_C4_GAUGE_BASIS",
    "AUTOTQFT_C4_GAUGE_COMPLEMENT",
    "AUTOTQFT_C4_GENERATOR_CORE",
    "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD",
    "AUTOTQFT_C4_SLICE_DEGREE_BOUNDS",
    "AUTOTQFT_C4_STRATA_COVER",
    "AUTOTQFT_C4_STRATA_DEGREE_BOUNDS",
    "AUTOTQFT_C4_STRATA_GAUGE",
    "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET",
    "AUTOTQFT_C4_TORIC_FULL_DETERMINANT",
    "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES",
    "AUTOTQFT_C4_UNBOUNDED_FALLBACK",
    "AUTOTQFT_C4_WITNESS_SMAX",
    "AUTOTQFT_F_COVERAGE_ROUTE",
    "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS",
    "AUTOTQFT_GLOBAL_F_COMPLETENESS",
    "AUTOTQFT_GLOBAL_F_COVERAGE",
    "AUTOTQFT_MSOLVE_DRYRUN",
    "AUTOTQFT_NOCAT_AUDIT",
    "AUTOTQFT_PENTAGON_ENGINE",
    "AUTOTQFT_PENTAGON_PRESOLVE",
    "AUTOTQFT_PRESOLVE_BUDGET",
    "AUTOTQFT_PRESOLVE_COMPONENTS",
    "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS",
    "AUTOTQFT_PRESOLVE_MAX_POPS",
    "AUTOTQFT_PRESOLVE_STATS_ONLY",
    "AUTOTQFT_PRESOLVE_UNITS",
})

THREAD_CONTROL_ENVIRONMENT = frozenset({
    "JULIA_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
})

FROZEN_SOLVER_ENVIRONMENT = {
    "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
    "AUTOTQFT_GLOBAL_F_COMPLETENESS": "1",
    "AUTOTQFT_F_COVERAGE_ROUTE": "full_ideal_atlas",
    "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
    "AUTOTQFT_NOCAT_AUDIT": "0",
    "AUTOTQFT_PENTAGON_ENGINE": "singular",
    "AUTOTQFT_PENTAGON_PRESOLVE": "1",
    # Zero disables these proposer-only stops; the exact general path remains
    # the scientific authority in every case.
    "AUTOTQFT_PRESOLVE_BUDGET": "0",
    "AUTOTQFT_PRESOLVE_MAX_POPS": "0",
    "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS": "0",
    "AUTOTQFT_PRESOLVE_UNITS": "1",
    "AUTOTQFT_PRESOLVE_COMPONENTS": "0",
    "AUTOTQFT_PRESOLVE_STATS_ONLY": "0",
    # A finite witness ladder may propose a replayable identity, but its miss
    # must not define the campaign result.  Force the complete exact fallback
    # rather than inheriting Solve.jl's conservative interactive default.
    "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
}

RESOURCE_POLICY = {
    "time_is_hard_constraint": False,
    "memory_is_hard_constraint": False,
    "resource_exit": "UNRESOLVED",
    "retry_may_raise_or_disable_operational_stops": True,
    "closure_requires_zero_current_resource_exits": True,
    "resource_telemetry_is_advisory": True,
}

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
KB = os.path.join(REPO, "kb")


def _canonical_bytes(value):
    # This is the repository's existing payload/spec identity convention
    # (`production_specs.emit`), not a second campaign-
    # local serialization.
    return json.dumps(value, sort_keys=True).encode()


def _content_sha256(value):
    return hashlib.sha256(_canonical_bytes(value)).hexdigest()


def _file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _ring_sort_key(ring):
    match = OWN_CANON_RING.fullmatch(ring)
    if match is None:
        raise ValueError("not an own-canon ring ID: %r" % ring)
    return int(match.group(1)), int(match.group(2))


def _fusion_tensor_object(spec):
    return {
        "rank": len(spec["labels"]),
        "labels": list(spec["labels"]),
        "unit": spec["unit"],
        "N": sorted(spec["N"]),
    }


def _fusion_tensor_payload_sha256(spec):
    return _content_sha256({
        "object_schema": "umtc-v1",
        "object": _fusion_tensor_object(spec),
    })


def _load_canon_state(repo):
    manifest, documents = L0_CANON.load_canon(repo)
    rows = {
        row["categorical_rank"]: row
        for row in manifest["rank_files"]
    }
    if set(rows) != set(documents):
        raise ValueError("released own-canon rank universe is inconsistent")
    return manifest, documents, rows


def _canon_spec(repo, ring, *, canon_state=None):
    match = OWN_CANON_RING.fullmatch(ring)
    if match is None:
        raise ValueError("campaign target is not an own-canon ring: %r" % ring)
    categorical_rank = int(match.group(1))
    canon_position = int(match.group(2))
    _manifest, documents, rows = (
        _load_canon_state(repo) if canon_state is None else canon_state)
    if categorical_rank not in documents or categorical_rank not in rows:
        raise ValueError("%s is outside the released own canon" % ring)
    canon = documents[categorical_rank]
    canon_row = rows[categorical_rank]
    records = canon["replay"]["rings"]
    if (
            canon["rank"] != categorical_rank or
            canon["count"] != canon_row["count"] or
            canon["count"] != len(records) or
            not 1 <= canon_position <= len(records)):
        raise ValueError("%s released own-canon list is malformed" % ring)
    record = records[canon_position - 1]
    fusion_rows = [
        [str(left), str(right), str(output), int(multiplicity)]
        for left, right, output, multiplicity in record["N"]
    ]
    labels = sorted(
        {label for row in fusion_rows for label in row[:3]}, key=int)
    spec = {
        "schema": db_schema.SPEC_V3,
        "indexing": "scalar@v1",
        "ring": ring,
        "cat": "",
        "labels": labels,
        "unit": "1",
        "N": fusion_rows,
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in fusion_rows),
    }
    db_schema.validate_scalar_spec(spec)
    if len(labels) != categorical_rank or not spec["multiplicity_free"]:
        raise ValueError(
            "%s is not a multiplicity-free rank-%d target" %
            (ring, categorical_rank))
    return canon_row, record, spec


def _entry_fusion_tensor_payload_sha256(entry):
    obj = entry.get("payload", {}).get("object", {})
    required = {"rank", "labels", "unit", "N"}
    if not required <= set(obj):
        raise ValueError("%s lacks a complete fusion tensor" % entry.get("id"))
    return _fusion_tensor_payload_sha256({
        "labels": obj["labels"],
        "unit": obj["unit"],
        "N": obj["N"],
    })


def _legacy_debug_calibration_snapshot(
        repo=REPO, kb_dir=KB, *, canon_state=None):
    """Return a typed historical own-canon reconciliation snapshot.

    ``NOT_ESTABLISHED`` rows may be retained as historical assertions, but
    they gain no category validity, admission, current-view or product
    authority.  Named ``FR_*`` slice entries are outside this selector.
    """
    canon_state = (
        _load_canon_state(repo) if canon_state is None else canon_state)
    folded_validity = kb_validity.current_validity(kb=kb_dir, repo=repo)
    parent_entries = {}
    child_entries = []
    entries_by_ring = collections.defaultdict(
        lambda: {"fusion_parents": [], "braided_children": []})
    object_paths = sorted(glob.glob(
        os.path.join(kb_dir, "objects", "SOLVED__*.json")))
    for path in object_paths:
        entry = json.load(open(path))
        match = SOLVED_ENTRY.fullmatch(str(entry.get("id", "")))
        if match is None:
            continue
        evidence_state = kb_validity.status_for_entry(
            entry, kb=kb_dir, repo=repo,
            folded=folded_validity)
        if evidence_state == "INVALIDATED":
            continue
        if evidence_state not in {"NOT_ESTABLISHED", "VALID"}:
            raise ValueError(
                "%s has a nonterminal historical evidence disposition" %
                entry.get("id"))
        if (not SHA256.fullmatch(str(entry.get("payload_sha256", ""))) or
                _content_sha256(entry.get("payload")) !=
                entry["payload_sha256"]):
            raise ValueError(
                "%s payload bytes do not match payload_sha256" % entry["id"])
        ring = match.group(1)
        expected_fusion_tensor_sha256 = _fusion_tensor_payload_sha256(
            _canon_spec(repo, ring, canon_state=canon_state)[2])
        if (_entry_fusion_tensor_payload_sha256(entry) !=
                expected_fusion_tensor_sha256):
            raise ValueError(
                "%s fusion tensor differs from its own canon" % entry["id"])
        if match.group(3) is None:
            if (entry.get("classification", {}).get("type") !=
                    "pentagon_PROVED"):
                raise ValueError(
                    "%s is not a proved fusion parent" % entry["id"])
            parent_entries[entry["id"]] = entry
            entries_by_ring[ring]["fusion_parents"].append(entry)
        else:
            if not _historical_braided_scope_routing(entry):
                raise ValueError(
                    "%s has no registered historical braided-scope routing" %
                    entry["id"])
            child_entries.append(entry)
            entries_by_ring[ring]["braided_children"].append(entry)

    if not parent_entries:
        raise ValueError(
            "frozen historical own-canon fusion-parent snapshot is empty")
    for child in child_entries:
        parent_id = child.get("parent_id")
        parent = parent_entries.get(parent_id)
        if parent is None:
            raise ValueError(
                "%s lacks its frozen historical own-canon fusion parent" %
                child["id"])
        if child.get("parent_payload_sha256") != parent.get("payload_sha256"):
            raise ValueError(
                "%s parent payload binding is stale" % child["id"])

    target_rings = sorted(entries_by_ring, key=_ring_sort_key)
    for ring in target_rings:
        if not entries_by_ring[ring]["fusion_parents"]:
            raise ValueError(
                "%s has children but no current fusion parent" % ring)
    parent_identity_rows = sorted(
        ({
            "id": entry["id"],
            "payload_sha256": entry["payload_sha256"],
        } for entry in parent_entries.values()),
        key=lambda row: row["id"])
    child_identity_rows = sorted(
        ({
            "id": entry["id"],
            "payload_sha256": entry["payload_sha256"],
        } for entry in child_entries),
        key=lambda row: row["id"])
    return {
        "target_rings": target_rings,
        "entries_by_ring": entries_by_ring,
        "fusion_parent_count": len(parent_identity_rows),
        "fusion_parent_identity_sha256":
            _content_sha256(parent_identity_rows),
        "braided_child_count": len(child_identity_rows),
        "braided_child_identity_sha256":
            _content_sha256(child_identity_rows),
    }


def load_manifest(path, repo=REPO, kb_dir=KB, *, canon_state=None):
    canon_state = (
        _load_canon_state(repo) if canon_state is None else canon_state)
    doc = json.load(open(path))
    required_top_level = {
        "schema", "id", "claim", "scope", "scientific_contract",
        "resource_policy", "historical_product_snapshot", "targets",
    }
    if (set(doc) != required_top_level or
            doc.get("schema") != MANIFEST_SCHEMA or
            not isinstance(doc.get("id"), str) or not doc["id"] or
            not isinstance(doc.get("claim"), str) or not doc["claim"]):
        raise ValueError("strict braided campaign manifest shape is invalid")
    scope = doc["scope"]
    expected_scope = {
        "target_selector": _LEGACY_TARGET_SELECTOR_TOKEN,
        "multiplicity_free": True,
        "named_FR_slice_included": False,
        "finite_rank_window_exhaustion_claim": False,
        "external_database_input_used": False,
        "external_union_evaluated": False,
    }
    if scope != expected_scope:
        raise ValueError(
            "strict braided campaign scope is not the frozen legacy "
            "calibration scope")
    expected_scientific_contract = {
        "input": "N_only_spec@v3_scalar_from_category-l0-canon@v1",
        "exact_value_contract": EXACT_VALUE_CONTRACT,
        "f_coverage": F_COVERAGE_CONTRACT,
        "f_point_count_model": F_POINT_COUNT_MODEL,
        "f_completeness": "exact_AutN_semidirect_Gauge_quotient",
        "braided_completeness":
            "all_raw_hexagon_solutions_and_terminal_pair_accounting",
        "joint_equivalence_ruleset": JOINT_EQUIVALENCE_RULESET,
        "independent_replay": "braided-result-replay@v1",
        "output_authority": OUTPUT_AUTHORITY,
    }
    if doc["scientific_contract"] != expected_scientific_contract:
        raise ValueError(
            "strict braided campaign scientific contract is not current")
    if doc["resource_policy"] != RESOURCE_POLICY:
        raise ValueError(
            "strict braided campaign resource semantics are not current")

    snapshot = _legacy_debug_calibration_snapshot(
        repo=repo, kb_dir=kb_dir, canon_state=canon_state)
    declared_snapshot = doc["historical_product_snapshot"]
    required_snapshot_keys = {
        "fusion_parent_count", "fusion_parent_identity_sha256",
        "braided_child_count", "braided_child_identity_sha256",
        "identity_digest_contract",
        "historical_counts_are_solver_expectations",
    }
    if (set(declared_snapshot) != required_snapshot_keys or
            declared_snapshot.get("identity_digest_contract") !=
            "sorted_id_payload_sha256_rows_json_sort_keys@v1" or
            declared_snapshot.get(
                "historical_counts_are_solver_expectations") is not False or
            declared_snapshot.get("fusion_parent_count") !=
            snapshot["fusion_parent_count"] or
            declared_snapshot.get("fusion_parent_identity_sha256") !=
            snapshot["fusion_parent_identity_sha256"] or
            declared_snapshot.get("braided_child_count") !=
            snapshot["braided_child_count"] or
            declared_snapshot.get("braided_child_identity_sha256") !=
            snapshot["braided_child_identity_sha256"]):
        raise ValueError(
            "campaign historical calibration snapshot differs from the "
            "debug KB")

    targets = doc["targets"]
    if not isinstance(targets, list) or not targets:
        raise ValueError("strict braided campaign target set is empty")
    target_rings = [row.get("ring") for row in targets]
    if (target_rings != sorted(target_rings, key=_ring_sort_key) or
            len(target_rings) != len(set(target_rings)) or
            target_rings != snapshot["target_rings"]):
        raise ValueError(
            "campaign targets are not the exact frozen calibration-parent "
            "ring set")
    required_target_keys = {
        "ring", "categorical_rank", "canon_position",
        "spec", "canon_list_sha256",
        "fusion_tensor_payload_sha256", "spec_content_sha256",
        "historical_fusion_parent_count",
        "historical_braided_child_count",
    }
    for target_ordinal, row in enumerate(targets, start=1):
        ring = row["ring"]
        categorical_rank, canon_position = _ring_sort_key(ring)
        canon_row, _record, spec = _canon_spec(
            repo, ring, canon_state=canon_state)
        expected_spec_name = "%04d_%s.json" % (target_ordinal, ring)
        ring_entries = snapshot["entries_by_ring"][ring]
        if (set(row) != required_target_keys or
                row.get("categorical_rank") != categorical_rank or
                row.get("canon_position") != canon_position or
                row.get("spec") != expected_spec_name or
                os.path.basename(row["spec"]) != row["spec"] or
                row.get("canon_list_sha256") !=
                canon_row["accepted_ring_list_sha256"] or
                row.get("fusion_tensor_payload_sha256") !=
                _fusion_tensor_payload_sha256(spec) or
                row.get("spec_content_sha256") !=
                _content_sha256(spec) or
                row.get("historical_fusion_parent_count") !=
                len(ring_entries["fusion_parents"]) or
                row.get("historical_braided_child_count") !=
                len(ring_entries["braided_children"])):
            raise ValueError(
                "%s target identity differs from the frozen calibration" %
                ring)
    return doc


def resolve_specs(manifest_path, spec_dir, repo=REPO, kb_dir=KB):
    """Resolve one exact, duplicate-free N-only spec for every target."""
    manifest = load_manifest(manifest_path, repo=repo, kb_dir=kb_dir)
    expected_names = [target["spec"] for target in manifest["targets"]]
    supplied_names = sorted(
        os.path.basename(path)
        for path in glob.glob(os.path.join(spec_dir, "*.json")))
    if set(supplied_names) != set(expected_names):
        raise ValueError(
            "spec directory is not an exact campaign partition")
    paths = []
    for target in manifest["targets"]:
        path = os.path.join(spec_dir, target["spec"])
        spec = db_schema.load_scalar_spec(path)
        if (spec["ring"] != target["ring"] or
                spec.get("F") or spec.get("R") or
                spec.get("cat") != "" or
                spec.get("multiplicity_free") is not True or
                _content_sha256(spec) != target["spec_content_sha256"] or
                _fusion_tensor_payload_sha256(spec) !=
                target["fusion_tensor_payload_sha256"]):
            raise ValueError(
                "%s is not the manifest-bound N-only spec" % target["spec"])
        paths.append(os.path.abspath(path))
    return paths


def algorithm_environment(
        base_environment=None, code_snapshot=None,
        threads_per_worker=1):
    if (not isinstance(threads_per_worker, int) or
            isinstance(threads_per_worker, bool) or
            threads_per_worker <= 0):
        raise ValueError("threads_per_worker must be a positive integer")
    child_environment = dict(
        os.environ if base_environment is None else base_environment)
    for name in (
            EXTERNAL_SOURCE_ENVIRONMENT |
            SOLVER_CONTROL_ENVIRONMENT |
            THREAD_CONTROL_ENVIRONMENT):
        child_environment.pop(name, None)
    child_environment.update(FROZEN_SOLVER_ENVIRONMENT)
    thread_count_text = str(threads_per_worker)
    for name in THREAD_CONTROL_ENVIRONMENT:
        child_environment[name] = thread_count_text
    if code_snapshot is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", str(code_snapshot)):
            raise ValueError("code snapshot must be a full Git commit")
        child_environment["AUTOTQFT_CODE_SNAPSHOT"] = code_snapshot
    return child_environment


def _all_true(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, dict):
        return bool(value) and all(_all_true(item) for item in value.values())
    if isinstance(value, list):
        return bool(value) and all(_all_true(item) for item in value)
    return False


def _validate_parent_only_result_shape(result):
    """Reject any strict artifact that exceeds the parent-only authority.

    Parent-relative classifier diagnostics such as the distinguished
    pseudo-unitary spherical/ribbon structure remain annotations on an F/R
    parent. They are not categorical-refinement child rows. A future child
    schema therefore cannot enter this campaign through an open row property.
    """
    if result.get("output_authority") != OUTPUT_AUTHORITY:
        raise ValueError(
            "strict braided artifact does not bind parent-only authority")
    for ordinal, row in enumerate(result.get("f_classes", []), start=1):
        fields = frozenset(row)
        if (not F_PARENT_ROW_REQUIRED_FIELDS <= fields or
                not fields <= F_PARENT_ROW_ALLOWED_FIELDS):
            raise ValueError(
                "strict F-parent row %d has invalid parent fields "
                "(missing=%s extra=%s)" %
                (
                    ordinal,
                    sorted(F_PARENT_ROW_REQUIRED_FIELDS - fields),
                    sorted(fields - F_PARENT_ROW_ALLOWED_FIELDS),
                ))
    for ordinal, row in enumerate(result.get("braidings", []), start=1):
        fields = frozenset(row)
        if (not BRAIDED_PARENT_ROW_REQUIRED_FIELDS <= fields or
                not fields <= BRAIDED_PARENT_ROW_ALLOWED_FIELDS):
            raise ValueError(
                "strict braided-parent row %d has invalid parent fields "
                "(missing=%s extra=%s)" %
                (
                    ordinal,
                    sorted(BRAIDED_PARENT_ROW_REQUIRED_FIELDS - fields),
                    sorted(fields - BRAIDED_PARENT_ROW_ALLOWED_FIELDS),
                ))
    return True


def _replay_result(result_path, code_snapshot, threads_per_worker, repo=REPO):
    julia = os.environ.get("JULIA_BIN", "julia")
    project = os.environ.get(
        "JULIA_VERIFY_PROJECT", os.path.join(repo, "prototype", "jl"))
    replay_script = os.path.join(
        repo, "prototype", "jl", "braided_result_replay.jl")
    replay_environment = algorithm_environment(
        code_snapshot=code_snapshot,
        threads_per_worker=threads_per_worker)
    replay_environment.pop("OUT", None)
    run = subprocess.run(
        [
            julia,
            "--project=%s" % project,
            replay_script,
            os.path.abspath(result_path),
        ],
        cwd=repo, env=replay_environment,
        capture_output=True, text=True, check=False)
    if run.returncode != 0:
        detail = (run.stderr or run.stdout).strip().splitlines()
        raise ValueError(
            "independent braided replay failed for %s: %s" %
            (os.path.basename(os.path.dirname(result_path)),
             detail[-1] if detail else "no replay output"))
    try:
        replay = json.loads(run.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(
            "independent braided replay did not emit one JSON document") from error
    if (replay.get("schema") != "braided-result-replay@v1" or
            replay.get("replayed") is not True or
            replay.get("ring_result_sha256") !=
            _file_sha256(result_path) or
            not _all_true(replay.get("checks", {}))):
        raise ValueError(
            "independent braided replay is incomplete for %s" %
            os.path.basename(os.path.dirname(result_path)))
    return replay


def _validate_run_summary(summary, manifest, launch_identity):
    expected_spec_names = [
        target["spec"] for target in manifest["targets"]]
    expected_rings = [
        target["ring"] for target in manifest["targets"]]
    rows = summary.get("rows")
    if (summary.get("schema") != "ring_pipeline_run@v1" or
            summary.get("n_specs") != len(expected_spec_names) or
            not isinstance(rows, list) or
            [row.get("spec") for row in rows] != expected_spec_names or
            [row.get("ring") for row in rows] != expected_rings or
            any(row.get("status") not in ("OK", "SKIP(OK)") for row in rows)):
        raise ValueError(
            "run summary is not the exact terminal campaign partition")
    recomputed_counts = dict(collections.Counter(
        row["status"] for row in rows))
    if summary.get("counts") != recomputed_counts:
        raise ValueError("run summary status counts are inconsistent")
    controls = launch_identity["operational_controls"]
    if (summary.get("jobs") != controls["ring_worker_count"] or
            summary.get("jobs_requested") != controls["ring_worker_count"] or
            summary.get("budget_seconds") !=
            controls["operational_wall_time_seconds_per_ring"] or
            summary.get(
                "aggregate_worker_tree_memory_envelope_gb") !=
            controls["aggregate_worker_tree_memory_envelope_gb"] or
            summary.get("global_f_coverage_requested") is not True or
            summary.get("global_f_completeness_requested") is not True or
            summary.get("f_coverage_route") != "full_ideal_atlas" or
            summary.get(
                "global_braided_completeness_requested") is not True or
            summary.get("ingest") is not False):
        raise ValueError(
            "run summary does not bind the strict no-ingest execution contract")
    return rows
