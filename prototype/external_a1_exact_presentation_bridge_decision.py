"""Approved braided-only decision for the two external A1 level-one rows.

This decision binds a reviewed theorem and all convention translations needed
to compare two exact source occurrences with the repository's verified A1
level-one presentation.  The decision is deliberately not a match receipt:
runtime authority begins only after a successor joins one frozen external
scope to one validated process-local A1 handoff.

The conclusion is braided-category equivalence only.  It says nothing about
ribbon or UMTC equivalence, the other Kac/GHY rows, source correctness,
novelty, admission, release, or a three-database disposition.
"""

import base64
from functools import lru_cache
import hashlib
import os
import zlib

import jsonschema

import canonical_identity as CI


SCHEMA = "external-a1-exact-presentation-bridge-decision@v1-candidate"
STATUS = "APPROVED_BRAIDED_ONLY"
AUTHORITY = (
    "approved_exact_two_occurrence_braided_theorem_bridge_decision_"
    "no_runtime_match_no_ribbon_no_disposition")
DECISION_PREFIX = "external-a1-bridge-decision-sha256:"
DECISION_TAG = b"autotqft-external-a1-bridge-decision@v1-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_a1_exact_presentation_bridge_decision_v1_candidate.schema.json")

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
        "frozen Kac affine-WZW query coordinate and GHY selection link",
    "sources/three_database_category_reference_policy_v1_candidate.json":
        "frozen occurrence-role policy before this exact bridge",
    "prototype/campaigns/symmetry_a1_s1_release_v1.json":
        "internal simply-connected positive-chiral A1 construction manifest",
}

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


class ExternalA1ExactPresentationBridgeRejected(ValueError):
    """The approved decision or one of its exact bindings is invalid."""


class ExternalA1ExactPresentationBridgeApprovalRequired(RuntimeError):
    """Compatibility alias for callers of the former pending decision."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge decision is not exact JSON") from exc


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
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge input path is not repository relative")
    root = os.path.realpath(repo)
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            not os.path.isdir(root) or direct != resolved or
            os.path.commonpath([root, resolved]) != root or
            os.path.islink(resolved) or not os.path.isfile(resolved)):
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge input is unavailable: " + relative)
    try:
        with open(resolved, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge input cannot be read: " + relative) from exc


def _load_repo_json(repo, relative):
    raw = _safe_repo_file(repo, relative)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge JSON input is invalid: " + relative) from exc
    return document, raw


def _input_bindings(repo):
    rows = []
    for relative, role in sorted(_INPUT_ROLES.items()):
        raw = _safe_repo_file(repo, relative)
        rows.append({
            "relative_path": relative,
            "role": role,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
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

    points = [
        point for point in query.get("query_points", [])
        if point.get("algebra_type") == "A" and
        point.get("lie_rank") == 1 and point.get("level") == 1
    ]
    if points != [{
            "algebra_type": "A",
            "level": 1,
            "lie_rank": 1,
            "selection_sources": ["baseline_v1", "ghy_listing_universe"],
    }]:
        raise ExternalA1ExactPresentationBridgeRejected(
            "frozen Kac query does not contain one exact A1 level-1 point")

    try:
        expansion = policy["body"]["record_id_expansion"]
        compressed = base64.b64decode(expansion["payload"], validate=True)
        raw_ids = zlib.decompress(compressed)
        record_ids = raw_ids.decode("utf-8").splitlines()
        target_ids = {
            "gannon_hoehn:listed-record:kmA1_1",
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1",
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
        raise ExternalA1ExactPresentationBridgeRejected(
            "three-database source bindings cannot be projected exactly") from exc
    if (
            expansion.get("encoding") != "zlib-base64-utf8-lines@v1" or
            len(compressed) != expansion.get("compressed_byte_count") or
            _sha256(compressed) != expansion.get("compressed_sha256") or
            len(raw_ids) != expansion.get("uncompressed_byte_count") or
            _sha256(raw_ids) != expansion.get("uncompressed_sha256") or
            len(record_ids) != expansion.get("record_count") or
            any(record_ids.count(record_id) != 1 for record_id in target_ids) or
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
        raise ExternalA1ExactPresentationBridgeRejected(
            "target A1 occurrences or their pre-decision roles changed")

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
        raise ExternalA1ExactPresentationBridgeRejected(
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
                "exact_category_mapping_authority",
                "equivalence_authority")) or
            ghy_legacy.get("schema") !=
                "ghy-legacy-native-claim-semantics@v1-candidate" or
            any(legacy_boundaries.get(field) is not False for field in (
                "category_reference_authority",
                "exact_category_mapping_authority",
                "equivalence_authority"))):
        raise ExternalA1ExactPresentationBridgeRejected(
            "source semantics unexpectedly grant an A1 category mapping")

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
            {point.get("level") for point in
             manifest.get("parameter_points", [])} != {1, 2, 3, 4}):
        raise ExternalA1ExactPresentationBridgeRejected(
            "internal A1 construction manifest changed its exact scope")

    return {
        "kac_query_family": "single_factor_affine_wzw",
        "kac_query_point": points[0],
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
        "internal_level_one_is_in_released_finite_manifest": True,
    }


def _source_occurrences():
    return [
        {
            "source_id": "gannon_hoehn",
            "record_id": "gannon_hoehn:listed-record:kmA1_1",
            "source_locator": "kmA1_1",
            "scope_occurrence_cardinality_required": 1,
            "role_before_decision": "CATEGORY_REFERENCE_OCCURRENCE",
            "role_after_decision": "CATEGORY_REFERENCE_OCCURRENCE",
            "common_mode_group": "kac-derived-a1-level-1",
        },
        {
            "source_id": "kac",
            "record_id": (
                "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1"),
            "source_locator": "A1_1",
            "scope_occurrence_cardinality_required": 1,
            "role_before_decision": "UNRESOLVED_REFERENCE_ROLE",
            "role_after_decision": (
                "CATEGORY_REFERENCE_OCCURRENCE_FOR_THIS_EXACT_BRIDGE_ONLY"),
            "common_mode_group": "kac-derived-a1-level-1",
        },
    ]


def _theorem_binding():
    # scientific-ref:Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15
    # scientific-ref:Schellekens_Kac_manual@version_7
    # scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007
    return {
        "direct_theorem_authority": {
            "reference_id": (
                "Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15"),
            "locator": "Theorem 2.11(c)",
            "specialization": {
                "lie_type": "A1",
                "level": 1,
                "l": 3,
                "q": "exp(+pi*i/3)",
            },
            "pdf_sha256": (
                "9745a0fae2453be2afc907742db7499b80aa06fa1286af47bb5608b8d1553e37"),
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
            "algebra_A_r_k_semantics": "untwisted_unextended_affine_algebra",
            "extension_operation": "Current",
            "extension_is_separate_from_A_r_k": True,
        },
        "ghy_coordinate_semantics": {
            "positive_chirality_locator": "kmA1_1",
            "conjugate_locator": "kmA1_1-",
            "frozen_source_binding": "selected_input_semantic_projection.ghy_frozen_source",
            "coordinates_are_common_mode_with_kac": True,
        },
        "bonderson_to_repository_translation": {
            "reference_id": "Bonderson_SU2k_q6j_FR@caltech_thesis_2007",
            "label_convention": "doubled_spins",
            "level": 1,
            "q_repository": "exp(pi*i/(k+2))=zeta^4",
            "exact_level_one_F": {
                "1|1|1|1|0|0": {"rat": [-1, 1]},
            },
            "exact_level_one_R_positive": {
                "1|1|0": {
                    "coeffs": [1, 0, 1],
                    "root_order": "real_imag_lex_exact@v1",
                    "root_index": 2,
                },
            },
            "positive_R_value": "+i",
            "reverse_R_value": "-i",
            "joint_fr_identity_separates_reverse_braiding": True,
        },
    }


def _required_application_hypotheses():
    return [
        "ONE_FROZEN_SCOPE_WITH_EACH_TARGET_OCCURRENCE_EXACTLY_ONCE",
        "ONE_VALIDATED_PROCESS_LOCAL_A1_HANDOFF",
        "EXACT_LEVEL_ONE_COMPLETE_N_F_R_BYTES",
        "EXACT_LEVEL_ONE_C6_C7_AND_CONSTRUCTION_MEMBERSHIP_CHAIN",
        "EXACT_LEVEL_ONE_ADR0042_JOINT_FR_IDENTITY",
        "OCCURRENCE_SPECIFIC_CONTENT_BOUND_THEOREM_RECEIPTS",
    ]


def _body(repo):
    return {
        "activation": "scientific-decision-approved",
        "authority": AUTHORITY,
        "status": STATUS,
        "decision_scope": {
            "source_occurrences": _source_occurrences(),
            "source_occurrence_count": 2,
            "source_occurrence_multiplicity_preserved": True,
            "kac_and_ghy_are_independent_scientific_evidence": False,
            "other_kac_occurrences_changed_by_this_decision": 0,
            "other_ghy_occurrences_changed_by_this_decision": 0,
            "source_locator_encodes_global_form": False,
            "internal_coordinate": {
                "root_datum": "A1",
                "global_form": "simply_connected_SU2",
                "chiral_orientation": "positive_standard_zeta",
                "level": 1,
            },
            "internal_simple_object_rank": 2,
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
            "source_subject": "unextended Rep_HL(V_sl2,1)",
            "wzw_realization": "simply-connected SU(2)_1",
            "wzw_realization_is_not_locator_encoded_global_form": True,
            "internal_subject": (
                "exact a1-wzw-q6j-fr@v1 level-1 complete N/F/R presentation "
                "with positive_standard_zeta braiding"),
            "equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "executed_conclusion": "EXACT_PRESENTATION_THEOREM_MATCH",
            "ribbon_equivalence_claimed": False,
            "umtc_equivalence_claimed": False,
            "family_wide_or_all_kac_claimed": False,
        },
        "approved_theorem_binding": _theorem_binding(),
        "required_runtime_application_hypotheses":
            _required_application_hypotheses(),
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
            "successor_joins_complete_internal_n_f_r_bytes": True,
            "successor_joins_c6_c7_construction_membership_and_identity": True,
            "successor_retains_source_occurrences_separately": True,
            "successor_post_handoff_c4_rerun": False,
            "successor_post_handoff_c5_rerun": False,
            "successor_post_handoff_julia_sp2_rerun": False,
            "successor_post_handoff_a1_construction_rerun": False,
            "successor_uses_rank_n_twist_c_as_equivalence": False,
            "successor_adds_open_literature_completion_gate": False,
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
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge decision schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_decision_candidate(document, *, repo=REPO):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge decision schema rejected the document") from exc
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != "autotqft-exact-json@v1" or
            exact["digest_algorithm"] != "sha256" or
            exact["decision_id"] != _decision_id(body) or
            body != _body(repo) or
            any(body[field] is not True for field in _TRUE_AUTHORITIES) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise ExternalA1ExactPresentationBridgeRejected(
            "external A1 bridge decision differs from its approved scope")
    return exact


def build_decision_candidate(*, repo=REPO):
    body = _body(repo)
    document = {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "decision_id": _decision_id(body),
        "body": body,
    }
    return validate_decision_candidate(document, repo=repo)


def require_approved_bridge(document, *, repo=REPO):
    """Return the exact approved decision; never mint a runtime match."""
    exact = validate_decision_candidate(document, repo=repo)
    if exact["body"]["status"] != STATUS:
        raise ExternalA1ExactPresentationBridgeApprovalRequired(
            "external A1 bridge is not approved")
    return exact
