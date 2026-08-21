"""Approved braided-only bridge decision for A1 levels two through four.

The decision is an explicit six-occurrence scientific policy artifact.  It
binds three theorem specializations, the frozen GHY/Kac source coordinates,
their common-mode relation, and the exact internal positive-chiral A1
endpoints.  It is not a match receipt: runtime authority requires a sealed
successor application over one frozen external scope and one validated
process-local A1 handoff.

The authority ceiling is braided fusion category equivalence.  In particular,
this file does not grant ribbon/UMTC, candidate, database-disposition,
novelty, admission, release, writer, or product authority.
"""

import base64
from functools import lru_cache
import hashlib
import os
import zlib

import jsonschema

import canonical_identity as CI


SCHEMA = (
    "external-a1-levels-2-4-exact-presentation-bridge-decision@v1-candidate")
STATUS = "APPROVED_BRAIDED_ONLY"
AUTHORITY = (
    "approved_exact_six_occurrence_three_level_braided_theorem_bridge_"
    "decision_no_runtime_match_no_ribbon_no_disposition")
DECISION_PREFIX = "external-a1-levels-2-4-bridge-decision-sha256:"
DECISION_TAG = (
    b"autotqft-external-a1-levels-2-4-bridge-decision@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_a1_levels_2_4_exact_presentation_bridge_decision_"
    "v1_candidate.schema.json")

_INPUT_ROLES = {
    "sources/manifest.json":
        "frozen source capture and universe identities",
    "sources/ghy_online_query_manifest_v1.json":
        "frozen GHY official-listing universe definition",
    "sources/kac_native_claim_semantics_v1_candidate.json":
        "current Kac no-mapping source-semantics boundary",
    "sources/ghy_native_claim_semantics_v1_candidate.json":
        "current GHY no-mapping support-semantics boundary",
    "sources/ghy_legacy_native_claim_semantics_v1_candidate.json":
        "current GHY legacy occurrence-semantics boundary",
    "sources/kac_query_manifest_v2.json":
        "frozen Kac affine-WZW coordinates and GHY selection link",
    "sources/three_database_category_reference_policy_v1_candidate.json":
        "frozen occurrence-role policy before this exact bridge",
    "prototype/campaigns/symmetry_a1_s1_release_v1.json":
        "internal simply-connected positive-chiral A1 construction manifest",
}

_LEVEL_TABLE = (
    {
        "level": 2,
        "rank": 3,
        "l": 4,
        "q": "exp(+pi*i/4)",
        "ghy_record_id": "gannon_hoehn:listed-record:kmA1_2",
        "ghy_positive_locator": "kmA1_2",
        "ghy_reverse_locator": "kmA1_2-",
        "ghy_scope_occurrence_ordinal": 2928,
        "kac_record_id": (
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:2"),
        "kac_locator": "A1_2",
        "kac_scope_occurrence_ordinal": 3458,
        "common_mode_group": "kac-derived-a1-level-2",
        "expected_internal_sp2_r_identity": (
            "SP2-sha256-e02520e26de569f9cc34d66f3ceff1d3e389924ab71f9a78191f6c0f763f468e"),
        "expected_internal_braided_category_identity": (
            "CRI2-sha256-5389b17c2bc71c3d1727d697cbc800542a21d2eaac3ecabbf4569c6a6e3e10a5"),
        "expected_internal_complete_n_f_r_sha256": (
            "969cbe026f33ff0328476cd2c28dd723892859484489f8c3341f0a4113f74b15"),
    },
    {
        "level": 3,
        "rank": 4,
        "l": 5,
        "q": "exp(+pi*i/5)",
        "ghy_record_id": "gannon_hoehn:listed-record:kmA1_3",
        "ghy_positive_locator": "kmA1_3",
        "ghy_reverse_locator": "kmA1_3-",
        "ghy_scope_occurrence_ordinal": 2939,
        "kac_record_id": (
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:3"),
        "kac_locator": "A1_3",
        "kac_scope_occurrence_ordinal": 3469,
        "common_mode_group": "kac-derived-a1-level-3",
        "expected_internal_sp2_r_identity": (
            "SP2-sha256-c9cbcc5fea146c8425371fe48d2b92e1a6ba312e67a40978b5fdca88e5376f47"),
        "expected_internal_braided_category_identity": (
            "CRI2-sha256-81dd4c9163c804e53d01911c267de49d05f5537ce57e5be082f0f340ef8cad58"),
        "expected_internal_complete_n_f_r_sha256": (
            "13e6c47d7a0f2090baa235ea6c8d39b53f66722a5a39d148da3a5e0c87c8eaac"),
    },
    {
        "level": 4,
        "rank": 5,
        "l": 6,
        "q": "exp(+pi*i/6)",
        "ghy_record_id": "gannon_hoehn:listed-record:kmA1_4",
        "ghy_positive_locator": "kmA1_4",
        "ghy_reverse_locator": "kmA1_4-",
        "ghy_scope_occurrence_ordinal": 2941,
        "kac_record_id": (
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:4"),
        "kac_locator": "A1_4",
        "kac_scope_occurrence_ordinal": 3471,
        "common_mode_group": "kac-derived-a1-level-4",
        "expected_internal_sp2_r_identity": (
            "SP2-sha256-87c8ae923a746a3d9c9acd1a3c417740a5b76ddb631899b96a151481aac3dbc1"),
        "expected_internal_braided_category_identity": (
            "CRI2-sha256-cab27c76216b0fef1e667dfdcd42bdce863f7fdd1b7c87a5d54e64f8b9686bdb"),
        "expected_internal_complete_n_f_r_sha256": (
            "ae0f4c6603734d4a2e5cffe309d801ee6b48e9b7b1b439a2eafb1922ce4a195d"),
    },
)

_TRUE_AUTHORITIES = (
    "braided_bridge_scientific_approval_authority",
    "source_coordinate_semantics_authority",
    "category_reference_role_change_authority",
    "exact_presentation_capability_authority",
)

_FALSE_AUTHORITIES = (
    "source_correctness_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_known_match_authority",
    "ribbon_equivalence_authority",
    "umtc_equivalence_authority",
    "candidate_occurrence_join_authority",
    "three_database_disposition_authority",
    "three_database_unmatched_verdict_authority",
    "external_error_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "scientific_authority",
)


class ExternalA1LevelsTwoThroughFourBridgeRejected(ValueError):
    """The successor decision or one of its exact bindings is invalid."""


class ExternalA1LevelsTwoThroughFourBridgeApprovalRequired(RuntimeError):
    """The successor bridge lacks its explicit scientific approval."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge decision is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _decision_id(body):
    return DECISION_PREFIX + _sha256(
        DECISION_TAG + b"\0" + CI.canonical_bytes(body))


def _safe_repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge input path is not repository relative")
    root = os.path.realpath(repo)
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            not os.path.isdir(root) or direct != resolved or
            os.path.commonpath([root, resolved]) != root or
            os.path.islink(resolved) or not os.path.isfile(resolved)):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge input is unavailable: " + relative)
    try:
        with open(resolved, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge input cannot be read: " + relative) from exc


def _load_repo_json(repo, relative):
    raw = _safe_repo_file(repo, relative)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge JSON is invalid: " + relative) from exc
    return document, raw


def _input_bindings(repo):
    return [
        {
            "relative_path": relative,
            "role": role,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        }
        for relative, role in sorted(_INPUT_ROLES.items())
        for raw in (_safe_repo_file(repo, relative),)
    ]


def _source_occurrences():
    rows = []
    for level in _LEVEL_TABLE:
        rows.extend((
            {
                "level": level["level"],
                "source_id": "gannon_hoehn",
                "record_id": level["ghy_record_id"],
                "source_locator": level["ghy_positive_locator"],
                "scope_occurrence_ordinal":
                    level["ghy_scope_occurrence_ordinal"],
                "scope_occurrence_cardinality_required": 1,
                "role_before_decision": "CATEGORY_REFERENCE_OCCURRENCE",
                "role_after_decision": "CATEGORY_REFERENCE_OCCURRENCE",
                "common_mode_group": level["common_mode_group"],
            },
            {
                "level": level["level"],
                "source_id": "kac",
                "record_id": level["kac_record_id"],
                "source_locator": level["kac_locator"],
                "scope_occurrence_ordinal":
                    level["kac_scope_occurrence_ordinal"],
                "scope_occurrence_cardinality_required": 1,
                "role_before_decision": "UNRESOLVED_REFERENCE_ROLE",
                "role_after_decision": (
                    "CATEGORY_REFERENCE_OCCURRENCE_FOR_THIS_EXACT_BRIDGE_ONLY"),
                "common_mode_group": level["common_mode_group"],
            },
        ))
    return rows


def _semantic_projection(repo):
    source_manifest, _ = _load_repo_json(repo, "sources/manifest.json")
    ghy_query, ghy_query_raw = _load_repo_json(
        repo, "sources/ghy_online_query_manifest_v1.json")
    kac_semantics, _ = _load_repo_json(
        repo, "sources/kac_native_claim_semantics_v1_candidate.json")
    ghy_semantics, _ = _load_repo_json(
        repo, "sources/ghy_native_claim_semantics_v1_candidate.json")
    ghy_legacy, _ = _load_repo_json(
        repo, "sources/ghy_legacy_native_claim_semantics_v1_candidate.json")
    query, _ = _load_repo_json(repo, "sources/kac_query_manifest_v2.json")
    policy, _ = _load_repo_json(
        repo,
        "sources/three_database_category_reference_policy_v1_candidate.json")
    manifest, _ = _load_repo_json(
        repo, "prototype/campaigns/symmetry_a1_s1_release_v1.json")

    expected_points = [
        {
            "algebra_type": "A",
            "level": level,
            "lie_rank": 1,
            "selection_sources": ["baseline_v1", "ghy_listing_universe"],
        }
        for level in (2, 3, 4)
    ]
    points = [
        point for point in query.get("query_points", [])
        if point.get("algebra_type") == "A" and
        point.get("lie_rank") == 1 and point.get("level") in {2, 3, 4}
    ]
    if points != expected_points:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "frozen Kac query lacks the exact ordered A1 levels 2--4")

    try:
        expansion = policy["body"]["record_id_expansion"]
        compressed = base64.b64decode(expansion["payload"], validate=True)
        raw_ids = zlib.decompress(compressed)
        record_ids = raw_ids.decode("utf-8").splitlines()
        expected_ordinals = {
            row["record_id"]: row["scope_occurrence_ordinal"]
            for row in _source_occurrences()
        }
        role_rows = {
            row["source_id"]: row
            for row in policy["body"]["rules"]["reference_role_rules"]
            if row["source_id"] in {"gannon_hoehn", "kac"}
        }
        ghy_manifest = source_manifest["sources"]["gannon_hoehn"]
        ghy_capture = ghy_manifest["online_capture_snapshot"]
        ghy_universe = ghy_manifest["source_universe_replay"]
    except (KeyError, TypeError, UnicodeDecodeError, ValueError,
            zlib.error) as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "three-database source bindings cannot be projected") from exc
    if (
            expansion.get("encoding") != "zlib-base64-utf8-lines@v1" or
            len(compressed) != expansion.get("compressed_byte_count") or
            _sha256(compressed) != expansion.get("compressed_sha256") or
            len(raw_ids) != expansion.get("uncompressed_byte_count") or
            _sha256(raw_ids) != expansion.get("uncompressed_sha256") or
            len(record_ids) != expansion.get("record_count") or
            any(record_ids.count(record_id) != 1
                for record_id in expected_ordinals) or
            any(record_ids[ordinal] != record_id
                for record_id, ordinal in expected_ordinals.items()) or
            role_rows != {
                "gannon_hoehn": {
                    "source_id": "gannon_hoehn",
                    "channel": "legacy_listed_mtc",
                    "selector": "ALL_CHANNEL_RECORDS",
                    "reference_role": "CATEGORY_REFERENCE_OCCURRENCE",
                    "novelty_applicability": "REQUIRED",
                },
                "kac": {
                    "source_id": "kac",
                    "channel": "finite_kac_query",
                    "selector": "ALL_CHANNEL_RECORDS",
                    "reference_role": "UNRESOLVED_REFERENCE_ROLE",
                    "novelty_applicability": "UNRESOLVED_BLOCKING",
                },
            }):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "target A1 occurrences, ordinals, or pre-decision roles changed")

    expected_ghy_query = {
        "schema": "ghy-online-query-manifest@v1",
        "id": "gannon-hoehn-online-listing-universe-v1",
        "source_id": "gannon_hoehn",
        "base_url": "https://www.math.ksu.edu/~gerald/voas/mtc/",
    }
    if (
            any(ghy_query.get(key) != value
                for key, value in expected_ghy_query.items()) or
            _sha256(ghy_query_raw) !=
                "917f75052f7494989b7869af60b9b4221fc673bcaa65211b96977fd004bbebb1" or
            ghy_manifest.get("tree_sha256") !=
                "788c8744b1b71ae13e50dc1af393797e9fe3e416493b5c4de01aafd2e4e3faca" or
            ghy_capture.get("capture_document_sha256") !=
                "d795f1a8c2cdbec3ab427221ab335c54d01f5756626ccad89ffb23ab0056ed18" or
            ghy_capture.get("capture_id") !=
                "ghy-online-capture-sha256:e5b8bd553dc2c3db59a9754c81e6b8ab4a940dceaa52b25b2948ea8b39fb8069" or
            ghy_universe.get("universe_id") !=
                "source-local-universe-sha256:9a61e03dd2eeb21de8658dee1cdb8b2940b2225931c12483f8a541012688cdad"):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "frozen GHY source reference or hash changed")

    kac_boundaries = kac_semantics.get("authority_boundaries", {})
    ghy_boundaries = ghy_semantics.get("claim_boundaries", {})
    legacy_boundaries = ghy_legacy.get("claim_boundaries", {})
    if (
            kac_semantics.get("schema") !=
                "kac-native-claim-semantics@v1-candidate" or
            kac_semantics.get("source_scope", {}).get(
                "query_family_source_value") != "single_factor_affine_wzw" or
            any(kac_boundaries.get(field) is not False for field in (
                "exact_category_mapping_authority",
                "category_equivalence_authority")) or
            ghy_semantics.get("schema") !=
                "ghy-native-claim-semantics@v1-candidate" or
            any(ghy_boundaries.get(field) is not False for field in (
                "category_reference_authority",
                "exact_category_mapping_authority", "equivalence_authority")) or
            ghy_legacy.get("schema") !=
                "ghy-legacy-native-claim-semantics@v1-candidate" or
            any(legacy_boundaries.get(field) is not False for field in (
                "category_reference_authority",
                "exact_category_mapping_authority", "equivalence_authority"))):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "native source semantics unexpectedly grant category mapping")

    expected_coordinate = {
        "root_datum": "A1",
        "global_form": "simply_connected_SU2",
        "chiral_orientation": "positive_standard_zeta",
        "parameter": "positive_integer_level",
    }
    if (
            manifest.get("schema") != "symmetry-family-manifest@v1" or
            manifest.get("id") !=
                "a1-simply-connected-positive-q6j-fr-release-v1" or
            manifest.get("coordinate_system") != expected_coordinate or
            manifest.get("construction_ruleset") != "a1-wzw-q6j-fr@v1" or
            manifest.get("data_profile") != "COMPLETE_EXACT_N_F_R" or
            [point.get("level") for point in
             manifest.get("parameter_points", [])] != [1, 2, 3, 4]):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "internal A1 construction manifest changed its exact scope")

    return {
        "kac_query_family": "single_factor_affine_wzw",
        "kac_query_points": expected_points,
        "target_policy_occurrence_ordinals": [
            {
                "record_id": record_id,
                "occurrence_ordinal": ordinal,
            }
            for record_id, ordinal in sorted(
                expected_ordinals.items(), key=lambda item: item[1])
        ],
        "target_policy_record_ids_present_exactly_once": True,
        "ghy_role_before_decision": "CATEGORY_REFERENCE_OCCURRENCE",
        "kac_role_before_decision": "UNRESOLVED_REFERENCE_ROLE",
        "native_source_files_grant_no_exact_mapping_or_equivalence": True,
        "ghy_frozen_source": {
            "query_manifest_sha256": _sha256(ghy_query_raw),
            "capture_document_sha256": ghy_capture["capture_document_sha256"],
            "capture_id": ghy_capture["capture_id"],
            "capture_tree_sha256": ghy_manifest["tree_sha256"],
            "universe_id": ghy_universe["universe_id"],
        },
        "internal_manifest_id": manifest["id"],
        "internal_coordinate_system": expected_coordinate,
        "internal_construction_ruleset": manifest["construction_ruleset"],
        "internal_data_profile": manifest["data_profile"],
        "internal_levels_two_through_four_are_in_finite_manifest": True,
    }


def _theorem_binding():
    # scientific-ref:Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15
    # scientific-ref:Schellekens_Kac_manual@version_7
    # scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007
    return {
        "direct_theorem_authority": {
            "reference_id": (
                "Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15"),
            "locator": "Theorem 2.11(c)",
            "lie_type": "A1",
            "root_length_factor_d": 1,
            "dual_coxeter_number": 2,
            "shifted_level_formula": "l=d*(h_dual+k)=k+2",
            "specializations": [
                {
                    "level": row["level"],
                    "l": row["l"],
                    "q": row["q"],
                }
                for row in _LEVEL_TABLE
            ],
            "pdf_sha256": (
                "9745a0fae2453be2afc907742db7499b80aa06fa1286af47bb5608b8d1553e37"),
            "source_theorem_is_ribbon_braided": True,
            "repository_authority_ceiling": "BRAIDED_FUSION_CATEGORY_ONLY",
            "authority_role": "direct_braided_equivalence_theorem",
        },
        "lineage_only": [
            {
                "reference_id": (
                    "Finkelberg_fusion_category_equivalence@doi_10.1007/BF02247887"),
                "role": "historical_theorem_lineage_not_direct_authority",
            },
            {
                "reference_id": (
                    "Finkelberg_equivalence_erratum@doi_10.1007/s00039-013-0230-y"),
                "role": "historical_erratum_lineage_not_direct_authority",
            },
        ],
        "kac_coordinate_semantics": {
            "reference_id": "Schellekens_Kac_manual@version_7",
            "manual_sha256": (
                "c0d67370aa53d4a71ffe580b86930a4038c7a35f322466575df4768ead29061f"),
            "approved_exact_locators": ["A1_2", "A1_3", "A1_4"],
            "algebra_A_r_k_semantics": "untwisted_unextended_affine_algebra",
            "extension_operation": "Current",
            "extension_is_separate_from_A_r_k": True,
            "locator_encodes_global_form": False,
            "locator_encodes_chirality": False,
        },
        "ghy_coordinate_semantics": {
            "approved_positive_and_reverse_locators": [
                {
                    "level": row["level"],
                    "positive_chirality_locator":
                        row["ghy_positive_locator"],
                    "reverse_or_conjugate_locator":
                        row["ghy_reverse_locator"],
                    "reverse_locator_is_separate_scope_occurrence": False,
                }
                for row in _LEVEL_TABLE
            ],
            "positive_source_subject": "unextended Rep_HL(V_sl2,k)",
            "frozen_source_binding": (
                "selected_input_semantic_projection.ghy_frozen_source"),
            "coordinates_are_common_mode_with_kac": True,
            "rank_n_twist_c_are_not_equivalence_proof": True,
        },
        "bonderson_to_repository_translation": {
            "reference_id": "Bonderson_SU2k_q6j_FR@caltech_thesis_2007",
            "label_convention": "doubled_spins",
            "levels": [2, 3, 4],
            "source_formula_scope": "SU(2)_k fusion, quantum-6j F, and R",
            "repository_constructor": "a1-wzw-q6j-fr@v1",
            "q_bonderson": "exp(2*pi*i/(k+2))",
            "q_repository": "exp(pi*i/(k+2))=zeta^4",
            "zeta_repository": "exp(2*pi*i/(8*(k+2)))",
            "positive_q_matches_theorem_specializations": True,
            "complete_n_f_r_endpoint_join_required": True,
            "raw_matrix_equality_across_gauges_claimed": False,
            "joint_fr_identity_separates_reverse_braiding": True,
        },
    }


def _body(repo):
    level_rows = [
        {
            "level": row["level"],
            "rank": row["rank"],
            "l": row["l"],
            "q": row["q"],
            "common_mode_group": row["common_mode_group"],
            "expected_internal_sp2_r_identity":
                row["expected_internal_sp2_r_identity"],
            "expected_internal_braided_category_identity":
                row["expected_internal_braided_category_identity"],
            "expected_internal_complete_n_f_r_sha256":
                row["expected_internal_complete_n_f_r_sha256"],
        }
        for row in _LEVEL_TABLE
    ]
    return {
        "activation": "scientific-decision-approved",
        "authority": AUTHORITY,
        "status": STATUS,
        "decision_scope": {
            "levels": [2, 3, 4],
            "ranks": [3, 4, 5],
            "level_specializations": level_rows,
            "source_occurrences": _source_occurrences(),
            "source_occurrence_count": 6,
            "source_occurrence_multiplicity_preserved": True,
            "kac_and_ghy_are_independent_scientific_evidence": False,
            "common_mode_group_count": 3,
            "other_kac_occurrences_changed_by_this_decision": 0,
            "other_ghy_occurrences_changed_by_this_decision": 0,
            "source_locator_encodes_global_form_or_chirality": False,
            "internal_coordinate": {
                "root_datum": "A1",
                "global_form": "simply_connected_SU2",
                "chiral_orientation": "positive_standard_zeta",
                "levels": [2, 3, 4],
            },
            "internal_categorical_profile": "braided-fusion-category@v1",
            "internal_equivalence_ruleset":
                "equivalence@v1-joint-fr-gauge@2",
            "internal_handoff_profile":
                "scientific-causal-a1-verified-category-handoff@v1-candidate",
            "internal_member_profile":
                "scientific-lane-neutral-verified-category-member@v1-candidate",
        },
        "approved_mathematical_statement": {
            "approval_state": "APPROVED_BRAIDED_ONLY",
            "source_subjects": [
                "unextended Rep_HL(V_sl2,%d)" % level
                for level in (2, 3, 4)
            ],
            "wzw_realizations": [
                "simply-connected SU(2)_%d" % level
                for level in (2, 3, 4)
            ],
            "wzw_realization_is_not_locator_encoded_global_form": True,
            "internal_subject": (
                "exact a1-wzw-q6j-fr@v1 levels 2--4 complete N/F/R "
                "presentations with positive_standard_zeta braiding"),
            "equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "executed_conclusion": "EXACT_PRESENTATION_THEOREM_MATCH",
            "ribbon_equivalence_claimed": False,
            "umtc_equivalence_claimed": False,
            "family_wide_or_all_kac_claimed": False,
        },
        "approved_theorem_binding": _theorem_binding(),
        "required_runtime_application_hypotheses": [
            "ONE_FROZEN_SCOPE_WITH_EACH_OF_SIX_TARGET_OCCURRENCES_EXACTLY_ONCE",
            "ONE_VALIDATED_PROCESS_LOCAL_FOUR_LEVEL_A1_HANDOFF",
            "EXACT_LEVELS_2_4_COMPLETE_N_F_R_BYTES",
            "EXACT_LEVELS_2_4_C6_C7_AND_CONSTRUCTION_MEMBERSHIP_CHAINS",
            "EXACT_LEVELS_2_4_ADR0042_JOINT_FR_IDENTITIES",
            "OCCURRENCE_SPECIFIC_CONTENT_BOUND_THEOREM_RECEIPTS",
        ],
        "approval_blockers": [],
        "non_equivalence_evidence": [
            "SOURCE_LOCATOR_OR_FAMILY_NAME",
            "EQUAL_CATEGORICAL_RANK",
            "EQUAL_OR_ISOMORPHIC_FUSION_TENSOR",
            "EQUAL_TWIST_OR_CONFORMAL_WEIGHT_DATA",
            "EQUAL_CENTRAL_CHARGE_DATA",
            "EQUAL_MODULAR_S_OR_T_DATA",
            "KAC_AND_GHY_COMMON_MODE_DUPLICATION",
        ],
        "execution_contract": {
            "successor_reopens_frozen_three_database_scope_once": True,
            "successor_validates_process_local_a1_handoff_once": True,
            "successor_emits_exactly_six_occurrence_receipts": True,
            "successor_joins_complete_internal_n_f_r_bytes": True,
            "successor_joins_c6_c7_construction_membership_and_identity": True,
            "successor_retains_source_occurrences_separately": True,
            "successor_post_handoff_c4_rerun": False,
            "successor_post_handoff_c5_rerun": False,
            "successor_post_handoff_julia_sp2_rerun": False,
            "successor_post_handoff_a1_construction_rerun": False,
            "successor_uses_rank_n_twist_c_as_equivalence": False,
            "successor_adds_open_literature_completion_gate": False,
            "successor_has_candidate_join_or_database_fold": False,
            "successor_has_admission_or_novelty_side_effect": False,
        },
        "selected_input_bindings": _input_bindings(repo),
        "selected_input_semantic_projection": _semantic_projection(repo),
        **{field: True for field in _TRUE_AUTHORITIES},
        **{field: False for field in _FALSE_AUTHORITIES},
    }


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_decision_candidate(document, *, repo=REPO):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge schema rejected the document") from exc
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != "autotqft-exact-json@v1" or
            exact["digest_algorithm"] != "sha256" or
            exact["decision_id"] != _decision_id(body) or
            body != _body(repo) or
            any(body[field] is not True for field in _TRUE_AUTHORITIES) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise ExternalA1LevelsTwoThroughFourBridgeRejected(
            "A1 levels 2--4 bridge differs from its approved exact scope")
    return exact


def build_decision_candidate(*, repo=REPO):
    body = _body(repo)
    return validate_decision_candidate({
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "decision_id": _decision_id(body),
        "body": body,
    }, repo=repo)


def require_approved_bridge(document, *, repo=REPO):
    """Return the exact decision; never mint a runtime match."""
    exact = validate_decision_candidate(document, repo=repo)
    if exact["body"]["status"] != STATUS:
        raise ExternalA1LevelsTwoThroughFourBridgeApprovalRequired(
            "A1 levels 2--4 bridge is not approved")
    return exact
