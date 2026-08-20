"""Authority-free causal package for the released A1 levels 1--4 family.

This adapter joins four completed source-blind A1 constructor attempts to the
already released finite-manifest evidence.  It binds every exact N/F/R
proposal and origin, the independent formula/general-verifier family replay,
and the released level-one category-coordinate cross-path.  It does not rerun
the constructor, category verifier, spine identity, equivalence, quotient, or
cross-path calculation.

The top-level envelope follows the causal category-family handoff pattern:
content-addressed exact references, complete member accounting, objects first
and one root last, and explicit authority ceilings.  The mathematical family
semantics remain symmetry-specific rather than being misrepresented as one
scalar F solution domain with per-parent R enumeration.

The package object store and its four attempt archives deliberately share one
caller-selected archive root.  Fresh load resolves the retained relative
attempt locators there and fails closed if any colocated attempt archive is
absent; this package is not a standalone copy of each attempt closure.
"""

import hashlib
import json
import os

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as CAMPAIGN


SCHEMA = "scientific-causal-a1-finite-family-package@v1-candidate"
PACKAGE_PROFILE = "a1-simply-connected-positive-levels-1-4@v1"
AUTHORITY = (
    "durable_complete_a1_causal_family_evidence_index_no_new_mathematical_"
    "replay_no_identity_no_admission_no_release_no_writer")
PACKAGE_PREFIX = "causal-a1-finite-family-package-sha256-"
PACKAGE_TAG = "autotqft-causal-a1-finite-family-package@v1"

_OBJECT_DIRECTORY = "causal-symmetry-family-objects"
_PACKAGE_DIRECTORY = "causal-symmetry-family-packages"
_LEVELS = (1, 2, 3, 4)

_TRUE_FIELDS = (
    "finite_family_manifest_bound",
    "manifest_parameter_set_exhausted_exactly_once",
    "all_member_attempt_terminals_bound",
    "every_returned_presentation_dispositioned",
    "every_presentation_has_complete_origin_owner_set",
    "complete_exact_n_f_r_presentations_bound",
    "independent_formula_and_general_verifier_evidence_bound",
    "historical_release_identity_evidence_bytes_bound",
    "family_parameter_coverage_evidence_bound",
    "level_1_category_crosspath_evidence_bound",
    "source_blind_attempts_required",
    "all_release_evidence_occurrences_accounted",
    "every_package_role_object_indexed",
)

_FALSE_FIELDS = (
    "constructor_reinvoked_during_packaging",
    "category_algebra_recomputed_during_packaging",
    "independent_family_replay_recomputed_during_packaging",
    "category_crosspath_recomputed_during_packaging",
    "equivalence_recomputed_during_packaging",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "category_rank_census_authority",
    "unbounded_family_census_authority",
    "scientific_authority",
)

_BODY_FIELDS = {
    "activation", "authority", "package_profile", "source_lane",
    "family_coordinates", "parameter_points",
    "family_manifest_identity", "family_replay",
    "family_release_occurrences", "level_1_category_crosspath_release",
    "level_1_category_crosspath_replay",
    "crosspath_release_occurrences", "members", "artifact_index",
    "artifact_index_sha256", "family_count", "member_count",
    "braided_presentation_count", "origin_occurrence_count",
    "family_release_file_count", "crosspath_release_file_count",
    *_TRUE_FIELDS, *_FALSE_FIELDS,
}

_MEMBER_FIELDS = {
    "level", "attempt_id", "terminal_manifest_id", "attempt_terminal",
    "presentation", "selection_qualification", "origin_artifacts",
    "family_member_artifact", "family_member_identity",
    "construction_replay_identity", "fusion_nonzero_row_count",
    "complete_f_key_count", "complete_r_key_count",
    "level_1_crosspath_replay",
}

_OCCURRENCE_FIELDS = {"release_set", "role", "artifact"}

_FAMILY_RELEASE_ROLES = {
    "family_replay.json", "run.json",
    *("members/level-%04d/%s.json" % (level, name)
      for level in _LEVELS
      for name in (
          "artifact", "family_manifest_identity",
          "family_member_identity", "construction_replay_identity")),
}

_CROSSPATH_RELEASE_ROLES = {
    "release.json", "promotion_attestation.json", "evidence/run.json",
    "evidence/crosspath_replay.json", "evidence/category_replay.json",
    "evidence/category/run_summary.json",
    "evidence/category/R2_001.json",
    "evidence/category/R2_001/ring_result.json",
    "evidence/category/R2_001/atlas_R2_001_1.json",
    "evidence/category/R2_001/atlas_R2_001_2.json",
    "evidence/category/R2_001/f_completeness/leaf_000001_vdim.json",
    "evidence/category/R2_001/hex_completeness/hex_1.json",
    "evidence/category/R2_001/hex_completeness/hex_2.json",
    *("evidence/category/R2_001/solved_R2_001_%d_R%d.json" % (f, r)
      for f in (1, 2) for r in (1, 2)),
}


class CausalA1FamilyPackageRejected(ValueError):
    """The A1 family package, evidence, or physical archive failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _package_id(body):
    return PACKAGE_PREFIX + _sha256(CI.canonical_bytes([
        PACKAGE_TAG, SCHEMA, body]))


def _reference(reference, *, schema=None, label="artifact"):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise CausalA1FamilyPackageRejected(
            label + " has the wrong artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _reference(reference, label=label)
    if not isinstance(raw, bytes):
        raise CausalA1FamilyPackageRejected(label + " is not exact bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            label + " cannot be reconstructed") from exc
    if expected != reference:
        raise CausalA1FamilyPackageRejected(
            label + " bytes differ from their exact reference")


def _canonical_references(values, label):
    if not isinstance(values, list):
        raise CausalA1FamilyPackageRejected(label + " is not a list")
    for reference in values:
        _reference(reference, label=label)
    if (
            values != sorted(values, key=lambda row: row["artifact_id"]) or
            len(values) != len({row["artifact_id"] for row in values})):
        raise CausalA1FamilyPackageRejected(
            label + " is not a sorted unique reference set")
    return values


def _validate_occurrences(values, release_set):
    if not isinstance(values, list) or not values:
        raise CausalA1FamilyPackageRejected(
            release_set + " evidence occurrence set is empty")
    roles = []
    for row in values:
        if (
                not isinstance(row, dict) or
                set(row) != _OCCURRENCE_FIELDS or
                row["release_set"] != release_set or
                not isinstance(row["role"], str) or not row["role"] or
                row["role"].startswith("/") or ".." in row["role"].split("/")):
            raise CausalA1FamilyPackageRejected(
                release_set + " evidence occurrence changed shape")
        _reference(row["artifact"], label=release_set + " evidence")
        roles.append(row["role"])
    if (
            values != sorted(values, key=lambda row: row["role"]) or
            len(roles) != len(set(roles))):
        raise CausalA1FamilyPackageRejected(
            release_set + " evidence roles are not canonical and unique")
    return values


def _validate_member(row):
    if not isinstance(row, dict) or set(row) != _MEMBER_FIELDS:
        raise CausalA1FamilyPackageRejected(
            "A1 family member row changed fields")
    level = row["level"]
    if level not in _LEVELS:
        raise CausalA1FamilyPackageRejected(
            "A1 family member is outside levels 1--4")
    if (
            not isinstance(row["attempt_id"], str) or
            not row["attempt_id"].startswith(
                ATTEMPT._INTENT_PREFIX) or
            not isinstance(row["terminal_manifest_id"], str) or
            not row["terminal_manifest_id"]):
        raise CausalA1FamilyPackageRejected(
            "A1 family member has an invalid attempt locator")
    _reference(row["attempt_terminal"], schema=ATTEMPT.TERMINAL_SCHEMA,
               label="A1 member attempt terminal")
    _reference(row["presentation"],
               schema=ADAPTER.BRAIDED_PRESENTATION_PROFILE,
               label="A1 complete N/F/R presentation")
    _reference(row["selection_qualification"],
               schema=BATCH_ARCHIVE.SELECTION_SCHEMA,
               label="A1 archive selection")
    origins = _canonical_references(
        row["origin_artifacts"], "A1 proposal origins")
    if not origins or any(
            origin["artifact_schema"] != ADAPTER.ORIGIN_SCHEMA
            for origin in origins):
        raise CausalA1FamilyPackageRejected(
            "A1 presentation lacks its exact origin owner set")
    for field in (
            "family_member_artifact", "family_member_identity",
            "construction_replay_identity"):
        _reference(row[field], label="A1 " + field)
    if (
            row["family_member_artifact"]["artifact_schema"] !=
                A1.ARTIFACT_SCHEMA or
            row["family_member_identity"]["artifact_schema"] !=
                "canonical-identity@v1" or
            row["construction_replay_identity"]["artifact_schema"] !=
                "canonical-identity@v1"):
        raise CausalA1FamilyPackageRejected(
            "A1 member evidence changed profile")
    for field in (
            "fusion_nonzero_row_count", "complete_f_key_count",
            "complete_r_key_count"):
        value = row[field]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise CausalA1FamilyPackageRejected(
                "A1 member coordinate count is invalid")
    crosspath = row["level_1_crosspath_replay"]
    if level == 1:
        _reference(
            crosspath, schema="symmetry-category-crosspath-replay@v1",
            label="A1 level-one category cross-path")
    elif crosspath is not None:
        raise CausalA1FamilyPackageRejected(
            "unreviewed A1 level acquired a category cross-path")
    return row


def _artifact_index_digest(index):
    return _sha256(CI.canonical_bytes([
        "autotqft-causal-a1-family-artifact-index@v1", index]))


def validate_package(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            "A1 family package is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "package_id", "body"} or
            exact["schema"] != SCHEMA or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _BODY_FIELDS or
            exact["package_id"] != _package_id(exact["body"])):
        raise CausalA1FamilyPackageRejected(
            "A1 family package identity or fields changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["package_profile"] != PACKAGE_PROFILE or
            body["source_lane"] != "symmetry_coordinates" or
            body["family_coordinates"] != {
                "root_datum": "A1",
                "global_form": "simply_connected_SU2",
                "chiral_orientation": "positive_standard_zeta",
                "parameter": "positive_integer_level"} or
            body["parameter_points"] != [
                {"level": level} for level in _LEVELS] or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalA1FamilyPackageRejected(
            "A1 family package crossed its fixed claim boundary")
    _reference(
        body["family_manifest_identity"], schema="canonical-identity@v1",
        label="A1 family manifest identity")
    _reference(
        body["family_replay"], schema=CAMPAIGN.REPLAY_SCHEMA,
        label="A1 family replay")
    _reference(
        body["level_1_category_crosspath_release"],
        schema="symmetry-category-crosspath-release@v1",
        label="A1 level-one cross-path release")
    _reference(
        body["level_1_category_crosspath_replay"],
        schema="symmetry-category-crosspath-replay@v1",
        label="A1 level-one cross-path replay")
    family_occurrences = _validate_occurrences(
        body["family_release_occurrences"], "a1_levels_1_4_release")
    cross_occurrences = _validate_occurrences(
        body["crosspath_release_occurrences"],
        "a1_level_1_category_crosspath_release")
    if (
            {row["role"] for row in family_occurrences} !=
                _FAMILY_RELEASE_ROLES or
            {row["role"] for row in cross_occurrences} !=
                _CROSSPATH_RELEASE_ROLES):
        raise CausalA1FamilyPackageRejected(
            "A1 package does not retain the complete released evidence sets")
    family_by_role = {
        row["role"]: row["artifact"] for row in family_occurrences}
    cross_by_role = {
        row["role"]: row["artifact"] for row in cross_occurrences}
    if (
            body["family_manifest_identity"] != family_by_role[
                "members/level-0001/family_manifest_identity.json"] or
            body["family_replay"] != family_by_role["family_replay.json"] or
            body["level_1_category_crosspath_release"] !=
                cross_by_role["release.json"] or
            body["level_1_category_crosspath_replay"] !=
                cross_by_role["evidence/crosspath_replay.json"]):
        raise CausalA1FamilyPackageRejected(
            "A1 package roots differ from their released-evidence roles")
    members = body["members"]
    if not isinstance(members, list):
        raise CausalA1FamilyPackageRejected("A1 members are not a list")
    for member in members:
        _validate_member(member)
        prefix = "members/level-%04d/" % member["level"]
        if (
                member["family_member_artifact"] !=
                    family_by_role[prefix + "artifact.json"] or
                member["family_member_identity"] !=
                    family_by_role[prefix + "family_member_identity.json"] or
                member["construction_replay_identity"] != family_by_role[
                    prefix + "construction_replay_identity.json"]):
            raise CausalA1FamilyPackageRejected(
                "A1 member differs from its released evidence roles")
    if (
            [row["level"] for row in members] != list(_LEVELS) or
            len({row["attempt_id"] for row in members}) != len(_LEVELS)):
        raise CausalA1FamilyPackageRejected(
            "A1 package does not account for levels 1--4 exactly once")
    index = _canonical_references(
        body["artifact_index"], "A1 package artifact index")
    index_by_id = {row["artifact_id"]: row for row in index}
    required = [
        body["family_manifest_identity"], body["family_replay"],
        body["level_1_category_crosspath_release"],
        body["level_1_category_crosspath_replay"],
        *(row["artifact"] for row in family_occurrences),
        *(row["artifact"] for row in cross_occurrences),
    ]
    for member in members:
        required.extend((
            member["attempt_terminal"], member["presentation"],
            member["selection_qualification"],
            member["family_member_artifact"],
            member["family_member_identity"],
            member["construction_replay_identity"],
            *member["origin_artifacts"]))
    required_by_id = {}
    for reference in required:
        artifact_id = reference["artifact_id"]
        prior = required_by_id.get(artifact_id)
        if prior is not None and prior != reference:
            raise CausalA1FamilyPackageRejected(
                "one A1 evidence identity has inconsistent references")
        required_by_id[artifact_id] = reference
    if index_by_id != required_by_id:
        raise CausalA1FamilyPackageRejected(
            "A1 artifact index differs from its complete exact role set")
    if (
            body["artifact_index_sha256"] !=
                _artifact_index_digest(index) or
            body["family_count"] != 1 or
            body["member_count"] != len(_LEVELS) or
            body["braided_presentation_count"] != len(_LEVELS) or
            body["origin_occurrence_count"] != sum(
                len(row["origin_artifacts"]) for row in members) or
            body["family_release_file_count"] != len(family_occurrences) or
            body["crosspath_release_file_count"] != len(cross_occurrences)):
        raise CausalA1FamilyPackageRejected(
            "A1 package accounting changed")
    return exact


def _exact_json_file(path, label, *, require_canonical=True):
    try:
        if os.path.islink(path):
            raise CausalA1FamilyPackageRejected(label + " is a symlink")
        with open(path, "rb") as handle:
            raw = handle.read()
        text = raw.decode("utf-8")
        if require_canonical:
            document = CI.loads_exact_json(text)
        else:
            def reject_duplicates(pairs):
                value = {}
                for key, item in pairs:
                    if key in value:
                        raise ValueError("duplicate JSON object key")
                    value[key] = item
                return value

            document = json.loads(
                text, object_pairs_hook=reject_duplicates,
                parse_constant=lambda value: (_ for _ in ()).throw(
                    ValueError("non-finite JSON number: " + value)))
    except CausalA1FamilyPackageRejected:
        raise
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            label + " is not exact JSON") from exc
    if require_canonical and CI.canonical_bytes(document) != raw:
        raise CausalA1FamilyPackageRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _evidence_reference(release_set, role, document, raw):
    schema = document.get("schema") if isinstance(document, dict) else None
    if not isinstance(schema, str) or not schema:
        raise CausalA1FamilyPackageRejected(
            release_set + " evidence lacks a document profile")
    if schema == "canonical-identity@v1":
        artifact_id = document.get("id")
        if not isinstance(artifact_id, str):
            raise CausalA1FamilyPackageRejected(
                release_set + " identity evidence lacks its identity")
    else:
        artifact_id = (
            "a1-release-evidence-sha256-" +
            _sha256(CI.canonical_bytes([
                "autotqft-a1-release-evidence@v1", release_set, role,
                schema, len(raw), _sha256(raw)])))
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _release_files(root):
    root = os.path.realpath(os.path.abspath(root))
    if not os.path.isdir(root):
        raise CausalA1FamilyPackageRejected(
            "A1 released evidence directory is unavailable")
    values = []
    for directory, subdirectories, filenames in os.walk(root):
        subdirectories.sort()
        filenames.sort()
        if any(os.path.islink(os.path.join(directory, name))
               for name in subdirectories + filenames):
            raise CausalA1FamilyPackageRejected(
                "A1 released evidence contains a symlink")
        for name in filenames:
            path = os.path.join(directory, name)
            role = os.path.relpath(path, root).replace(os.sep, "/")
            values.append((role, path))
    return root, tuple(sorted(values))


def _load_release_set(root, release_set, *, require_canonical=True):
    root, files = _release_files(root)
    occurrences = []
    assignments = []
    documents = {}
    references = {}
    for role, path in files:
        document, raw = _exact_json_file(
            path, release_set + " " + role,
            require_canonical=require_canonical)
        reference = _evidence_reference(
            release_set, role, document, raw)
        occurrences.append({
            "release_set": release_set,
            "role": role,
            "artifact": reference,
        })
        assignments.append((reference, raw))
        documents[role] = document
        references[role] = reference
    return {
        "root": root,
        "occurrences": occurrences,
        "assignments": assignments,
        "documents": documents,
        "references": references,
    }


def _validate_family_release(state):
    try:
        run, artifacts, replay = CAMPAIGN.load_evidence(
            state["root"], fresh_validate_members=False)
    except (OSError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            "A1 released family byte/accounting evidence is invalid") from exc
    if (
            [point["level"] for point in run["parameter_points"]] !=
                list(_LEVELS) or
            replay != state["documents"].get("family_replay.json") or
            run != state["documents"].get("run.json") or
            len(artifacts) != len(_LEVELS)):
        raise CausalA1FamilyPackageRejected(
            "A1 released family does not bind levels 1--4 exactly once")
    family = replay["family_replay"]
    independent = family["independent_replay"]
    if (
            family.get("schema") != A1.FAMILY_REPLAY_SCHEMA or
            family.get("construction_ruleset") != A1.RULESET or
            family.get("data_profile") != A1.DATA_PROFILE or
            family.get("family_cover_grade") != A1.FAMILY_COVER_GRADE or
            family.get("parameter_points") != [
                {"level": level} for level in _LEVELS] or
            independent.get("replayed_levels") != list(_LEVELS) or
            any(independent.get(field) is not True for field in (
                "formula_reconstruction_passed", "pentagon_passed",
                "both_hexagons_passed",
                "fresh_general_verifier_replay_passed")) or
            family.get("checks") != {
                "manifest_parameter_set_exhausted_exactly_once": True,
                "all_member_artifacts_exactly_regenerated": True,
                "all_member_formula_and_general_verifier_replays_passed": True,
                "all_members_match_one_unique_released_l0_leaf": True,
                "all_members_use_ordinary_exact_scalar_spine_identity": True,
                "external_source_input_used": False,
                "category_rank_census_claimed": False,
                "unlisted_family_parameter_claimed": False,
            }):
        raise CausalA1FamilyPackageRejected(
            "A1 family replay changed its exact scientific boundary")
    return run, artifacts, replay


def _tree_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _validate_crosspath_release(state):
    documents = state["documents"]
    if "release.json" not in documents:
        raise CausalA1FamilyPackageRejected(
            "A1 level-one cross-path lacks its release root")
    release = documents["release.json"]
    actual_rows = []
    for occurrence, (_reference, raw) in zip(
            state["occurrences"], state["assignments"]):
        role = occurrence["role"]
        if role != "release.json":
            actual_rows.append({"file": role, "sha256": _sha256(raw)})
    if (
            release.get("schema") !=
                "symmetry-category-crosspath-release@v1" or
            release.get("claim_grade") !=
                "FULL_CATEGORY_CROSSPATH_REPLAYED" or
            release.get("artifacts") != actual_rows or
            release.get("artifact_set_sha256") != _tree_digest(actual_rows) or
            release.get("checks") != {
                "release_written_only_after_fresh_reproduction": True,
                "release_file_written_last": True,
                "immutable_no_overwrite_writer": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            }):
        raise CausalA1FamilyPackageRejected(
            "A1 level-one cross-path release accounting changed")
    attestation = documents.get("promotion_attestation.json")
    comparison = documents.get("evidence/crosspath_replay.json")
    if (
            not isinstance(attestation, dict) or
            attestation.get("schema") !=
                "symmetry-category-crosspath-promotion@v1" or
            attestation.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"] or
            not isinstance(comparison, dict) or
            comparison.get("schema") !=
                "symmetry-category-crosspath-replay@v1" or
            comparison.get("claim_grade") !=
                "FULL_CATEGORY_CROSSPATH_REPLAYED" or
            comparison.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"] or
            comparison.get("unique_exact_joint_f_r_match_pair_ordinal") != 4 or
            comparison.get("checks") != {
                "category_input_was_N_only": True,
                "category_solve_frozen_before_symmetry_release_read": True,
                "category_global_f_coverage_replayed": True,
                "category_global_f_quotient_replayed": True,
                "category_all_hexagon_solution_sets_replayed": True,
                "category_joint_f_r_quotient_replayed": True,
                "all_category_presentations_freshly_verified": True,
                "symmetry_formula_and_general_verifier_replayed": True,
                "based_ring_identity_equal": True,
                "exact_joint_f_r_identity_match_unique": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            }):
        raise CausalA1FamilyPackageRejected(
            "A1 level-one cross-path scientific evidence changed")
    return release, comparison


def _put_assignment(values, reference, raw):
    prior = values.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        raise CI.IdentityCollisionError(
            "A1 package has unequal bytes at one artifact identity")
    values[reference["artifact_id"]] = (reference, raw)


def _attempt_member(attempt, level, family_state, family_replay,
                    crosspath_reference):
    if type(attempt) is not ATTEMPT.CompletedCausalSymmetryAttempt:
        raise CausalA1FamilyPackageRejected(
            "A1 package requires completed causal attempt capabilities")
    state = ATTEMPT._open_completed_attempt_state(
        attempt._base_directory, attempt.attempt_id,
        attempt.terminal_manifest_id)
    terminal = state["terminal"]
    if terminal["body"]["coordinates"]["level"] != level:
        raise CausalA1FamilyPackageRejected(
            "A1 attempt level differs from family manifest order")
    proposal_rows = state["batch_state"]["v2_bundle"]["body"]["proposals"]
    if len(proposal_rows) != 1:
        raise CausalA1FamilyPackageRejected(
            "A1 member attempt did not return exactly one proposal")
    proposal = proposal_rows[0]
    presentation = proposal["proposal_artifact"]
    presentation_raw = state["batch_state"]["resolver"][
        presentation["artifact_id"]]
    selection = BATCH_ARCHIVE._qualification_from_state(
        state["batch_state"], presentation["artifact_id"])
    selection_raw = CI.canonical_bytes(selection)
    selection_reference = CONTRACT.artifact_reference(
        selection["qualification_id"], BATCH_ARCHIVE.SELECTION_SCHEMA,
        selection_raw)
    origins = selection["body"]["selected_origin_artifacts"]

    role_prefix = "members/level-%04d/" % level
    roles = family_state["references"]
    documents = family_state["documents"]
    artifact = documents[role_prefix + "artifact.json"]
    member_identity = documents[role_prefix + "family_member_identity.json"]
    construction = documents[
        role_prefix + "construction_replay_identity.json"]
    candidate = construction["payload"]["candidate"]
    spec = CI.loads_exact_json(presentation_raw.decode("utf-8"))
    if (
            artifact["family_member_identity"] != member_identity or
            artifact["construction_replay_identity"] != construction or
            candidate["coordinates"]["level"] != level or
            CI.canonical_bytes(candidate["spec"]) != presentation_raw or
            spec["F"] == {} or spec["R"] == {} or
            len(spec["F"]) != family_replay["family_replay"][
                "independent_replay"]["F_key_counts"][level - 1] or
            len(spec["R"]) != family_replay["family_replay"][
                "independent_replay"]["R_key_counts"][level - 1]):
        raise CausalA1FamilyPackageRejected(
            "A1 attempt proposal differs from released complete N/F/R evidence")
    assignments = {}
    terminal_reference = ATTEMPT.terminal_reference(terminal)
    _put_assignment(assignments, terminal_reference, state["terminal_raw"])
    _put_assignment(assignments, presentation, presentation_raw)
    _put_assignment(assignments, selection_reference, selection_raw)
    for origin in origins:
        raw = state["batch_state"]["resolver"][origin["artifact_id"]]
        _put_assignment(assignments, origin, raw)
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if (
                document["body"]["lane"] != "symmetry_coordinates" or
                document["body"]["source_mode"] !=
                    "source_blind_discovery" or
                document["body"]["proposal_artifact"] != presentation or
                document["body"]["raw_origin_id"] !=
                    "a1-wzw-q6j-fr/level-%04d" % level):
            raise CausalA1FamilyPackageRejected(
                "A1 attempt origin changed lane, owner, or parameter")
    member = {
        "level": level,
        "attempt_id": attempt.attempt_id,
        "terminal_manifest_id": attempt.terminal_manifest_id,
        "attempt_terminal": terminal_reference,
        "presentation": presentation,
        "selection_qualification": selection_reference,
        "origin_artifacts": _copy_exact(origins),
        "family_member_artifact": roles[role_prefix + "artifact.json"],
        "family_member_identity": roles[
            role_prefix + "family_member_identity.json"],
        "construction_replay_identity": roles[
            role_prefix + "construction_replay_identity.json"],
        "fusion_nonzero_row_count": len(spec["N"]),
        "complete_f_key_count": len(spec["F"]),
        "complete_r_key_count": len(spec["R"]),
        "level_1_crosspath_replay": (
            crosspath_reference if level == 1 else None),
    }
    return member, assignments


def build_levels_1_4_package(
        attempts, *, family_release_directory,
        crosspath_release_directory):
    """Build one exact package and its complete byte assignments.

    This function performs byte/accounting joins only.  Every supplied
    attempt is freshly reopened, but no scientific computation is replayed.
    """
    if not isinstance(attempts, (list, tuple)) or len(attempts) != len(_LEVELS):
        raise CausalA1FamilyPackageRejected(
            "A1 package requires four ordered completed attempts")
    family_state = _load_release_set(
        family_release_directory, "a1_levels_1_4_release")
    _run, _artifacts, family_replay = _validate_family_release(family_state)
    crosspath_state = _load_release_set(
        crosspath_release_directory,
        "a1_level_1_category_crosspath_release",
        require_canonical=False)
    crosspath_release, crosspath_replay = _validate_crosspath_release(
        crosspath_state)
    family_manifest = family_replay["family_replay"][
        "family_manifest_identity"]
    family_manifest_reference = family_state["references"][
        "members/level-0001/family_manifest_identity.json"]
    if family_manifest_reference["artifact_id"] != family_manifest["id"]:
        raise CausalA1FamilyPackageRejected(
            "A1 family manifest reference changed identity")
    crosspath_reference = crosspath_state["references"][
        "evidence/crosspath_replay.json"]

    all_assignments = {}
    for state in (family_state, crosspath_state):
        for reference, raw in state["assignments"]:
            _put_assignment(all_assignments, reference, raw)
    members = []
    for level, attempt in zip(_LEVELS, attempts):
        member, assignments = _attempt_member(
            attempt, level, family_state, family_replay,
            crosspath_reference)
        members.append(member)
        for reference, raw in assignments.values():
            _put_assignment(all_assignments, reference, raw)

    family_member = family_replay["family_replay"]["members"][0]
    symmetry_phase = crosspath_replay["symmetry_phase"]
    if (
            symmetry_phase["level"] != 1 or
            symmetry_phase["family_member_identity_id"] !=
                family_member["family_member_identity_id"] or
            symmetry_phase["construction_replay_identity_id"] !=
                family_member["construction_replay_identity_id"] or
            symmetry_phase["ordinary_spine_integration"] !=
                family_member["ordinary_spine_integration"] or
            symmetry_phase["based_ring_identity"] !=
                family_member["based_ring_identity"]):
        raise CausalA1FamilyPackageRejected(
            "A1 level-one cross-path differs from family replay identity")

    artifact_index = [
        all_assignments[key][0] for key in sorted(all_assignments)]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "package_profile": PACKAGE_PROFILE,
        "source_lane": "symmetry_coordinates",
        "family_coordinates": {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "parameter": "positive_integer_level",
        },
        "parameter_points": [{"level": level} for level in _LEVELS],
        "family_manifest_identity": family_manifest_reference,
        "family_replay": family_state["references"]["family_replay.json"],
        "family_release_occurrences": family_state["occurrences"],
        "level_1_category_crosspath_release":
            crosspath_state["references"]["release.json"],
        "level_1_category_crosspath_replay": crosspath_reference,
        "crosspath_release_occurrences": crosspath_state["occurrences"],
        "members": members,
        "artifact_index": artifact_index,
        "artifact_index_sha256": _artifact_index_digest(artifact_index),
        "family_count": 1,
        "member_count": len(members),
        "braided_presentation_count": len(members),
        "origin_occurrence_count": sum(
            len(row["origin_artifacts"]) for row in members),
        "family_release_file_count": len(family_state["occurrences"]),
        "crosspath_release_file_count": len(
            crosspath_state["occurrences"]),
        "finite_family_manifest_bound": True,
        "manifest_parameter_set_exhausted_exactly_once": True,
        "all_member_attempt_terminals_bound": True,
        "every_returned_presentation_dispositioned": True,
        "every_presentation_has_complete_origin_owner_set": True,
        "complete_exact_n_f_r_presentations_bound": True,
        "independent_formula_and_general_verifier_evidence_bound": True,
        "historical_release_identity_evidence_bytes_bound": True,
        "family_parameter_coverage_evidence_bound": True,
        "level_1_category_crosspath_evidence_bound": True,
        "source_blind_attempts_required": True,
        "all_release_evidence_occurrences_accounted": True,
        "every_package_role_object_indexed": True,
        "constructor_reinvoked_during_packaging": False,
        "category_algebra_recomputed_during_packaging": False,
        "independent_family_replay_recomputed_during_packaging": False,
        "category_crosspath_recomputed_during_packaging": False,
        "equivalence_recomputed_during_packaging": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
        "genesis_authority": False,
        "category_rank_census_authority": False,
        "unbounded_family_census_authority": False,
        "scientific_authority": False,
    }
    document = validate_package({
        "schema": SCHEMA,
        "package_id": _package_id(body),
        "body": body,
    })
    return document, tuple(
        all_assignments[key] for key in sorted(all_assignments))


def _validated_assignments(document, assignments):
    document = validate_package(document)
    if not isinstance(assignments, (list, tuple)):
        raise CausalA1FamilyPackageRejected(
            "A1 package assignments are not an exact sequence")
    expected = {
        row["artifact_id"]: row for row in document["body"]["artifact_index"]}
    resolved = {}
    for assignment in assignments:
        if not isinstance(assignment, (tuple, list)) or len(assignment) != 2:
            raise CausalA1FamilyPackageRejected(
                "A1 package assignment changed shape")
        reference, raw = assignment
        _reference_matches_raw(reference, raw, "A1 package object")
        if expected.get(reference["artifact_id"]) != reference:
            raise CausalA1FamilyPackageRejected(
                "A1 package assignment is outside the artifact index")
        if reference["artifact_id"] in resolved:
            raise CausalA1FamilyPackageRejected(
                "A1 package assignments repeat one identity")
        resolved[reference["artifact_id"]] = raw
    if set(resolved) != set(expected):
        raise CausalA1FamilyPackageRejected(
            "A1 package assignments do not cover the artifact index")
    _validate_resolved_evidence(document, resolved)
    return document, expected, resolved


def _document_for_reference(resolver, reference, label):
    try:
        raw = resolver[reference["artifact_id"]]
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1FamilyPackageRejected(label + " is not canonical")
    return document


def _validate_resolved_evidence(document, resolver):
    body = document["body"]
    family_occurrences = {
        row["role"]: (
            row["artifact"], resolver[row["artifact"]["artifact_id"]])
        for row in body["family_release_occurrences"]}
    cross_occurrences = {
        row["role"]: (
            row["artifact"], resolver[row["artifact"]["artifact_id"]])
        for row in body["crosspath_release_occurrences"]}
    family_replay = _document_for_reference(
        resolver, body["family_replay"], "A1 family replay")
    manifest = _document_for_reference(
        resolver, body["family_manifest_identity"],
        "A1 family manifest identity")
    if (
            family_replay["family_replay"]["family_manifest_identity"] !=
                manifest or
            family_replay["family_replay"]["parameter_points"] !=
                body["parameter_points"] or
            family_replay.get("checks") != CAMPAIGN.REPLAY_CHECKS):
        raise CausalA1FamilyPackageRejected(
            "A1 family replay differs from package manifest")
    family = family_replay["family_replay"]
    independent = family.get("independent_replay", {})
    if (
            family.get("schema") != A1.FAMILY_REPLAY_SCHEMA or
            family.get("construction_ruleset") != A1.RULESET or
            family.get("data_profile") != A1.DATA_PROFILE or
            family.get("family_cover_grade") != A1.FAMILY_COVER_GRADE or
            independent.get("replayed_levels") != list(_LEVELS) or
            independent.get("F_key_counts") != [1, 14, 71, 238] or
            independent.get("R_key_counts") != [1, 5, 13, 26] or
            any(independent.get(field) is not True for field in (
                "formula_reconstruction_passed", "pentagon_passed",
                "both_hexagons_passed",
                "fresh_general_verifier_replay_passed")) or
            family.get("checks") != {
                "manifest_parameter_set_exhausted_exactly_once": True,
                "all_member_artifacts_exactly_regenerated": True,
                "all_member_formula_and_general_verifier_replays_passed": True,
                "all_members_match_one_unique_released_l0_leaf": True,
                "all_members_use_ordinary_exact_scalar_spine_identity": True,
                "external_source_input_used": False,
                "category_rank_census_claimed": False,
                "unlisted_family_parameter_claimed": False,
            }):
        raise CausalA1FamilyPackageRejected(
            "A1 independent family evidence changed its scientific boundary")
    run = _document_for_reference(
        resolver, family_occurrences["run.json"][0], "A1 family run")
    if family_replay.get("run") != run:
        raise CausalA1FamilyPackageRejected(
            "A1 family replay differs from its run evidence")
    persisted = family_replay.get("persisted_members")
    if (
            not isinstance(persisted, list) or
            [row.get("level") for row in persisted] != list(_LEVELS)):
        raise CausalA1FamilyPackageRejected(
            "A1 persisted family-member accounting is incomplete")
    family_artifacts = []
    for row in persisted:
        level = row["level"]
        prefix = "members/level-%04d/" % level
        artifact_reference, artifact_raw = family_occurrences[
            prefix + "artifact.json"]
        artifact = _document_for_reference(
            resolver, artifact_reference, "A1 released member artifact")
        if (
                row.get("artifact") != prefix + "artifact.json" or
                row.get("artifact_sha256") != _sha256(artifact_raw) or
                artifact["family_member_identity"] !=
                    _document_for_reference(
                        resolver,
                        family_occurrences[
                            prefix + "family_member_identity.json"][0],
                        "A1 released member identity") or
                artifact["construction_replay_identity"] !=
                    _document_for_reference(
                        resolver,
                        family_occurrences[
                            prefix + "construction_replay_identity.json"][0],
                        "A1 released construction identity") or
                artifact["family_manifest_identity"] != manifest):
            raise CausalA1FamilyPackageRejected(
                "A1 released member artifact/identity binding changed")
        identity_rows = row.get("identity_artifacts")
        if (
                not isinstance(identity_rows, list) or
                {item.get("role") for item in identity_rows} != {
                    "family_manifest_identity", "family_member_identity",
                    "construction_replay_identity"}):
            raise CausalA1FamilyPackageRejected(
                "A1 released member identity occurrence set changed")
        expected_identities = {
            "family_manifest_identity": artifact["family_manifest_identity"],
            "family_member_identity": artifact["family_member_identity"],
            "construction_replay_identity":
                artifact["construction_replay_identity"],
        }
        for identity_row in identity_rows:
            role = identity_row["role"]
            evidence_role = prefix + role + ".json"
            reference, raw = family_occurrences[evidence_role]
            identity = _document_for_reference(
                resolver, reference, "A1 released identity occurrence")
            if (
                    identity_row.get("file") != evidence_role or
                    identity_row.get("sha256") != _sha256(raw) or
                    identity_row.get("identity_id") != identity["id"] or
                    identity != expected_identities[role]):
                raise CausalA1FamilyPackageRejected(
                    "A1 released identity digest or role changed")
        family_artifacts.append(artifact)
    if family_replay["family_replay"].get("artifact_set_sha256") != _sha256(
            b"\n".join(CI.canonical_bytes(item)
                       for item in family_artifacts)):
        raise CausalA1FamilyPackageRejected(
            "A1 released family artifact-set digest changed")
    crosspath = _document_for_reference(
        resolver, body["level_1_category_crosspath_replay"],
        "A1 cross-path replay")
    release = _document_for_reference(
        resolver, body["level_1_category_crosspath_release"],
        "A1 cross-path release")
    if crosspath["scientific_projection_sha256"] != (
            release["scientific_projection_sha256"]):
        raise CausalA1FamilyPackageRejected(
            "A1 cross-path root and replay disagree")
    cross_rows = [
        {"file": role, "sha256": _sha256(raw)}
        for role, (_reference_value, raw) in sorted(cross_occurrences.items())
        if role != "release.json"]
    attestation_reference, attestation_raw = cross_occurrences[
        "promotion_attestation.json"]
    attestation = _document_for_reference(
        resolver, attestation_reference, "A1 cross-path attestation")
    if (
            release.get("artifacts") != cross_rows or
            release.get("artifact_set_sha256") != _tree_digest(cross_rows) or
            release.get("promotion_attestation_sha256") !=
                _sha256(attestation_raw) or
            attestation.get("scientific_projection_sha256") !=
                release["scientific_projection_sha256"]):
        raise CausalA1FamilyPackageRejected(
            "A1 cross-path complete release evidence changed")
    if (
            release.get("claim_grade") !=
                "FULL_CATEGORY_CROSSPATH_REPLAYED" or
            release.get("checks") != {
                "release_written_only_after_fresh_reproduction": True,
                "release_file_written_last": True,
                "immutable_no_overwrite_writer": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            } or
            crosspath.get("claim_grade") !=
                "FULL_CATEGORY_CROSSPATH_REPLAYED" or
            crosspath.get("unique_exact_joint_f_r_match_pair_ordinal") != 4 or
            crosspath.get("checks") != {
                "category_input_was_N_only": True,
                "category_solve_frozen_before_symmetry_release_read": True,
                "category_global_f_coverage_replayed": True,
                "category_global_f_quotient_replayed": True,
                "category_all_hexagon_solution_sets_replayed": True,
                "category_joint_f_r_quotient_replayed": True,
                "all_category_presentations_freshly_verified": True,
                "symmetry_formula_and_general_verifier_replayed": True,
                "based_ring_identity_equal": True,
                "exact_joint_f_r_identity_match_unique": True,
                "external_source_input_used": False,
                "product_ingest_performed": False,
            }):
        raise CausalA1FamilyPackageRejected(
            "A1 cross-path changed its scientific claim boundary")
    family_level_one = family["members"][0]
    symmetry_phase = crosspath.get("symmetry_phase", {})
    if (
            family_level_one.get("level") != 1 or
            symmetry_phase.get("level") != 1 or
            symmetry_phase.get("family_member_identity_id") !=
                family_level_one.get("family_member_identity_id") or
            symmetry_phase.get("construction_replay_identity_id") !=
                family_level_one.get("construction_replay_identity_id") or
            symmetry_phase.get("ordinary_spine_integration") !=
                family_level_one.get("ordinary_spine_integration") or
            symmetry_phase.get("based_ring_identity") !=
                family_level_one.get("based_ring_identity")):
        raise CausalA1FamilyPackageRejected(
            "A1 level-one cross-path differs from family identity evidence")
    for member in body["members"]:
        spec = _document_for_reference(
            resolver, member["presentation"], "A1 N/F/R presentation")
        construction = _document_for_reference(
            resolver, member["construction_replay_identity"],
            "A1 construction replay identity")
        candidate = construction["payload"]["candidate"]
        if (
                candidate["coordinates"]["level"] != member["level"] or
                candidate["spec"] != spec or
                len(spec["N"]) != member["fusion_nonzero_row_count"] or
                len(spec["F"]) != member["complete_f_key_count"] or
                len(spec["R"]) != member["complete_r_key_count"]):
            raise CausalA1FamilyPackageRejected(
                "A1 member presentation differs from bound N/F/R evidence")


def _validate_attempt_archives(document, archive_directory, resolver):
    for member in document["body"]["members"]:
        try:
            state = ATTEMPT._open_completed_attempt_state(
                archive_directory, member["attempt_id"],
                member["terminal_manifest_id"])
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise CausalA1FamilyPackageRejected(
                "one A1 causal attempt could not be freshly reopened") from exc
        terminal_ref = ATTEMPT.terminal_reference(state["terminal"])
        proposals = state["batch_state"]["v2_bundle"]["body"]["proposals"]
        if len(proposals) != 1:
            raise CausalA1FamilyPackageRejected(
                "one A1 attempt changed its proposal count")
        proposal = proposals[0]
        qualification = BATCH_ARCHIVE._qualification_from_state(
            state["batch_state"], proposal["proposal_artifact"]["artifact_id"])
        qualification_raw = CI.canonical_bytes(qualification)
        qualification_ref = CONTRACT.artifact_reference(
            qualification["qualification_id"], BATCH_ARCHIVE.SELECTION_SCHEMA,
            qualification_raw)
        if (
                terminal_ref != member["attempt_terminal"] or
                proposal["proposal_artifact"] != member["presentation"] or
                qualification_ref != member["selection_qualification"] or
                qualification["body"]["selected_origin_artifacts"] !=
                    member["origin_artifacts"] or
                resolver[terminal_ref["artifact_id"]] !=
                    state["terminal_raw"] or
                resolver[proposal["proposal_artifact"]["artifact_id"]] !=
                    state["batch_state"]["resolver"][
                        proposal["proposal_artifact"]["artifact_id"]] or
                resolver[qualification_ref["artifact_id"]] !=
                    qualification_raw):
            raise CausalA1FamilyPackageRejected(
                "A1 package differs from its physical attempt archive")
        for origin in member["origin_artifacts"]:
            if resolver[origin["artifact_id"]] != state["batch_state"][
                    "resolver"][origin["artifact_id"]]:
                raise CausalA1FamilyPackageRejected(
                    "A1 package origin differs from its attempt archive")


def _object_path(archive_directory, artifact_id):
    return os.path.join(
        archive_directory, _OBJECT_DIRECTORY,
        ARCHIVE._layout_name("causal-symmetry-family-artifact",
                             artifact_id, ".bin"))


def _package_path(archive_directory, package_id):
    return os.path.join(
        archive_directory, _PACKAGE_DIRECTORY,
        ARCHIVE._layout_name("causal-symmetry-family-package",
                             package_id, ".json"))


class ResolvedCausalA1FamilyPackage:
    """Immutable process-local view of one freshly reopened A1 package."""

    __slots__ = ("_document_raw", "_artifact_bytes", "_sealed")

    def __init__(self, document, artifact_bytes):
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_artifact_bytes", dict(artifact_bytes))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("resolved A1 family packages are immutable")

    def __reduce__(self):
        raise TypeError("resolved A1 family packages are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved A1 family packages are process-local")

    @property
    def document(self):
        return validate_package(CI.loads_exact_json(
            self._document_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1FamilyPackageRejected(
                "artifact is outside the resolved A1 package") from exc

    @property
    def scientific_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False


def publish_package(document, assignments, archive_directory,
                    quarantine_directory=None):
    """Publish every exact object first, then one package root."""
    document, references, resolver = _validated_assignments(
        document, assignments)
    archive_directory = ARCHIVE._ensure_directory(archive_directory)
    object_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, _OBJECT_DIRECTORY))
    package_directory = ARCHIVE._ensure_directory(os.path.join(
        archive_directory, _PACKAGE_DIRECTORY))
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(archive_directory),
            os.path.basename(archive_directory) + "-quarantine")
    _validate_attempt_archives(document, archive_directory, resolver)
    published = 0
    idempotent = 0
    for artifact_id in sorted(resolver):
        created = ARCHIVE._publish_exact(
            _object_path(archive_directory, artifact_id), resolver[artifact_id],
            kind="artifact", address=artifact_id,
            quarantine_directory=os.path.abspath(quarantine_directory))
        if created:
            published += 1
        else:
            idempotent += 1
    ARCHIVE._fsync_directory(object_directory)
    raw = CI.canonical_bytes(document)
    created = ARCHIVE._publish_exact(
        _package_path(archive_directory, document["package_id"]), raw,
        kind="manifest",
        address=document["package_id"],
        quarantine_directory=os.path.abspath(quarantine_directory))
    ARCHIVE._fsync_directory(package_directory)
    ARCHIVE._fsync_directory(archive_directory)
    resolved = load_package(archive_directory, document["package_id"])
    if resolved.document != document:
        raise CausalA1FamilyPackageRejected(
            "published A1 package differs from fresh physical replay")
    return {
        "package_id": document["package_id"],
        "artifact_count": len(references),
        "objects_published": published,
        "objects_idempotent": idempotent,
        "root_publication": "PUBLISHED" if created else "IDEMPOTENT",
        "physical_package_replayed": True,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def load_package(archive_directory, package_id):
    if (
            not isinstance(package_id, str) or
            not package_id.startswith(PACKAGE_PREFIX)):
        raise CausalA1FamilyPackageRejected(
            "A1 family package address is invalid")
    archive_directory = os.path.abspath(archive_directory)
    try:
        raw = ARCHIVE._read_regular(
            _package_path(archive_directory, package_id),
            "A1 family package")
        document = validate_package(CI.loads_exact_json(raw.decode("utf-8")))
    except CausalA1FamilyPackageRejected:
        raise
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalA1FamilyPackageRejected(
            "A1 family package root is unavailable or invalid") from exc
    if CI.canonical_bytes(document) != raw or document["package_id"] != package_id:
        raise CausalA1FamilyPackageRejected(
            "A1 family package root changed exact bytes")
    resolver = {}
    for reference in document["body"]["artifact_index"]:
        try:
            object_raw = ARCHIVE._read_regular(
                _object_path(archive_directory, reference["artifact_id"]),
                "A1 family package object")
        except OSError as exc:
            raise CausalA1FamilyPackageRejected(
                "A1 family package object is absent") from exc
        _reference_matches_raw(reference, object_raw, "A1 package object")
        resolver[reference["artifact_id"]] = object_raw
    _validate_resolved_evidence(document, resolver)
    _validate_attempt_archives(document, archive_directory, resolver)
    return ResolvedCausalA1FamilyPackage(document, resolver)
