#!/usr/bin/env python3
"""Real A1 levels 1--4 C7-to-exact-positive-overlay integration control."""

import argparse
import os
import sys
import tempfile
import time

import atlas_assembly as ASSEMBLY
import canonical_identity as CI
import external_a1_exact_presentation_theorem_match as THEOREM_MATCH
import external_a1_levels_2_4_exact_presentation_theorem_match as \
    LEVELS_THEOREM_MATCH
import rank2_three_database_exact_positive_overlay as EXACT_POSITIVE_OVERLAY
import rank3_level2_historical_three_database_exact_positive_overlay as \
    HISTORICAL_OVERLAY
import solver_verifier_bounded_rank3_historical_three_database_action_executor \
    as HISTORICAL_ACTION
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_c6_assurance as C6_ASSURANCE
import solver_verifier_causal_symmetry_a1_construction_membership as SOURCE
import solver_verifier_causal_symmetry_a1_independent_c6 as INDEPENDENT_C6
import solver_verifier_causal_symmetry_a1_independent_c6_runner as C6_RUNNER
import solver_verifier_causal_symmetry_a1_independent_c7 as C7
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_causal_symmetry_a1_verified_category_adapter as HANDOFF
import solver_verifier_causal_category_attempt as CATEGORY_ATTEMPT
import solver_verifier_causal_family_admission as ADMISSION
import solver_verifier_causal_family_release_package as RELEASE_PACKAGE
import solver_verifier_causal_family_release_qualification as RELEASE_QUALIFICATION
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_complete_based_ring_isomorphism as FIBRE
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_own_canon_scalar_reference as REFERENCE
import solver_verifier_scalar_braiding_quotient as BRAIDING_QUOTIENT
import solver_verifier_scalar_fusion_quotient as FUSION_QUOTIENT


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
LEVELS = (1, 2, 3, 4)
REFERENCE_SCOPE_ENV = "AUTOTQFT_A1_THEOREM_REFERENCE_SCOPE"
BASE_ACTION_DOSSIER_ENV = (
    "AUTOTQFT_RANK2_THREE_DATABASE_ACTION_DOSSIER")
CANDIDATE_RESULT_ENV = "AUTOTQFT_RANK2_CANDIDATE_RESULT"
HISTORICAL_ACTION_DOSSIER_ENV = (
    "AUTOTQFT_RANK3_HISTORICAL_THREE_DATABASE_ACTION_DOSSIER")
HISTORICAL_CANDIDATE_RESULT_ENV = (
    "AUTOTQFT_RANK3_HISTORICAL_CANDIDATE_RESULT")
HISTORICAL_REFERENCE_SCOPE_ENV = (
    "AUTOTQFT_RANK3_HISTORICAL_THREE_DATABASE_REFERENCE_SCOPE")
INPUT_PATH_ENVIRONMENTS = (
    REFERENCE_SCOPE_ENV, BASE_ACTION_DOSSIER_ENV, CANDIDATE_RESULT_ENV,
    HISTORICAL_ACTION_DOSSIER_ENV, HISTORICAL_CANDIDATE_RESULT_ENV,
    HISTORICAL_REFERENCE_SCOPE_ENV)
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_FAMILY_RELEASE = os.path.realpath(FAMILY_RELEASE)
_PRODUCTION_CROSSPATH_RELEASE = os.path.realpath(CROSSPATH_RELEASE)
_PRODUCTION_INPUT_PATH_ENVIRONMENTS = INPUT_PATH_ENVIRONMENTS

_PRODUCTION_ATTEMPT_SUPERVISE = ATTEMPT.supervise_a1_member
_PRODUCTION_PACKAGE_BUILD = PACKAGE.build_levels_1_4_package
_PRODUCTION_PACKAGE_PUBLISH = PACKAGE.publish_package
_PRODUCTION_PACKAGE_LOAD = PACKAGE.load_package
_PRODUCTION_SOURCE_EXECUTE = SOURCE.execute_construction_membership
_PRODUCTION_PRIMARY_EXECUTE = PRIMARY.execute_primary_qualification
_PRODUCTION_INDEPENDENT_C6_EXECUTE = INDEPENDENT_C6.execute_independent_c6
_PRODUCTION_C6_ASSURANCE_EXECUTE = C6_ASSURANCE.execute_c6_assurance
_PRODUCTION_C7_EXECUTE = C7.execute_independent_c7
_PRODUCTION_C7_VALIDATE_EXECUTION = C7.validate_execution
_PRODUCTION_C7_REPLAY = C7.C7.replay_category_identity
_PRODUCTION_C7_VALIDATE_MEMBER = C7.validate_member
_PRODUCTION_C7_LOADS_CANONICAL = C7._loads_canonical
_PRODUCTION_C7_VALIDATE_CLOSURE = C7._validate_execution_closure
_PRODUCTION_C7_RESULT_REFERENCE = C7.result_reference
_PRODUCTION_HANDOFF_COMPILE = HANDOFF.compile_verified_category_handoff
_PRODUCTION_HANDOFF_VALIDATE = HANDOFF.validate_execution
_PRODUCTION_HANDOFF_RESULT_REFERENCE = HANDOFF.result_reference
_PRODUCTION_LEVEL1_THEOREM_APPLY = (
    THEOREM_MATCH.apply_exact_presentation_theorem)
_PRODUCTION_LEVEL1_THEOREM_VALIDATE = THEOREM_MATCH.validate_execution
_PRODUCTION_LEVEL1_THEOREM_GUARD = (
    THEOREM_MATCH._require_production_callpoints)
_PRODUCTION_RANK2_OVERLAY_APPLY = (
    EXACT_POSITIVE_OVERLAY.apply_sparse_exact_positive_overlay)
_PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION = (
    EXACT_POSITIVE_OVERLAY.validate_execution)
_PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT = (
    EXACT_POSITIVE_OVERLAY.validate_result)
_PRODUCTION_RANK2_OVERLAY_SHA256 = EXACT_POSITIVE_OVERLAY._sha256
_PRODUCTION_RANK2_OVERLAY_GUARD = (
    EXACT_POSITIVE_OVERLAY._require_production_callpoints)
_PRODUCTION_LEVELS_THEOREM_APPLY = (
    LEVELS_THEOREM_MATCH.apply_exact_presentation_theorem)
_PRODUCTION_LEVELS_THEOREM_VALIDATE = (
    LEVELS_THEOREM_MATCH.validate_execution)
_PRODUCTION_LEVELS_THEOREM_GUARD = (
    LEVELS_THEOREM_MATCH._require_production_callpoints)
_PRODUCTION_HISTORICAL_OVERLAY_APPLY = (
    HISTORICAL_OVERLAY.apply_sparse_exact_positive_overlay)
_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION = (
    HISTORICAL_OVERLAY.validate_execution)
_PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT = (
    HISTORICAL_OVERLAY.execution_document)
_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT = (
    HISTORICAL_OVERLAY.validate_result)
_PRODUCTION_HISTORICAL_OVERLAY_SHA256 = HISTORICAL_OVERLAY._sha256
_PRODUCTION_HISTORICAL_OVERLAY_GUARD = (
    HISTORICAL_OVERLAY._require_production_callpoints)
_PRODUCTION_COMMON_VALIDATE_MEMBER = COMMON.validate_member
_PRODUCTION_CI_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_ATTEMPT_SUPERVISE,
    _PRODUCTION_PACKAGE_BUILD,
    _PRODUCTION_PACKAGE_PUBLISH,
    _PRODUCTION_PACKAGE_LOAD,
    _PRODUCTION_SOURCE_EXECUTE,
    _PRODUCTION_PRIMARY_EXECUTE,
    _PRODUCTION_INDEPENDENT_C6_EXECUTE,
    _PRODUCTION_C6_ASSURANCE_EXECUTE,
    _PRODUCTION_C7_EXECUTE,
    _PRODUCTION_C7_VALIDATE_EXECUTION,
    _PRODUCTION_C7_REPLAY,
    _PRODUCTION_C7_VALIDATE_MEMBER,
    _PRODUCTION_C7_LOADS_CANONICAL,
    _PRODUCTION_C7_VALIDATE_CLOSURE,
    _PRODUCTION_C7_RESULT_REFERENCE,
    _PRODUCTION_HANDOFF_COMPILE,
    _PRODUCTION_HANDOFF_VALIDATE,
    _PRODUCTION_HANDOFF_RESULT_REFERENCE,
    _PRODUCTION_LEVEL1_THEOREM_APPLY,
    _PRODUCTION_LEVEL1_THEOREM_VALIDATE,
    _PRODUCTION_LEVEL1_THEOREM_GUARD,
    _PRODUCTION_RANK2_OVERLAY_APPLY,
    _PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION,
    _PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT,
    _PRODUCTION_RANK2_OVERLAY_SHA256,
    _PRODUCTION_RANK2_OVERLAY_GUARD,
    _PRODUCTION_LEVELS_THEOREM_APPLY,
    _PRODUCTION_LEVELS_THEOREM_VALIDATE,
    _PRODUCTION_LEVELS_THEOREM_GUARD,
    _PRODUCTION_HISTORICAL_OVERLAY_APPLY,
    _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION,
    _PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT,
    _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT,
    _PRODUCTION_HISTORICAL_OVERLAY_SHA256,
    _PRODUCTION_HISTORICAL_OVERLAY_GUARD,
    _PRODUCTION_COMMON_VALIDATE_MEMBER,
    _PRODUCTION_CI_LOADS_EXACT_JSON,
    _PRODUCTION_CI_CANONICAL_BYTES,
)
_PRODUCTION_EXTERNAL_CALLPOINT_CODES = tuple(
    getattr(callpoint, "__code__", None)
    for callpoint in _PRODUCTION_EXTERNAL_CALLPOINTS)
_CONNECTED_MODULES = (
    ATTEMPT, PACKAGE, SOURCE, PRIMARY, INDEPENDENT_C6, C6_ASSURANCE, C7,
    C7.C7, HANDOFF, THEOREM_MATCH, EXACT_POSITIVE_OVERLAY,
    LEVELS_THEOREM_MATCH, HISTORICAL_OVERLAY, HISTORICAL_ACTION, SURVIVOR,
    FIBRE, FIBRE.INDEPENDENT, COMMON, CI)
_PRODUCTION_REPOSITORY_ROOT = os.path.realpath(REPO)
_PRODUCTION_MODULE_FILES = tuple(
    os.path.realpath(module.__file__) for module in _CONNECTED_MODULES)
_PRODUCTION_DECLARED_REPOSITORY_ROOTS = tuple(
    (module, os.path.realpath(module.REPO))
    for module in _CONNECTED_MODULES if hasattr(module, "REPO"))
_PRODUCTION_FORBIDDEN_CALLPOINTS = (
    ("historical action execution", HISTORICAL_ACTION.run),
    ("historical action execution core", HISTORICAL_ACTION._run_core),
    ("historical action durable validation",
     HISTORICAL_ACTION.validate_dossier),
    ("historical action durable validation core",
     HISTORICAL_ACTION._validate_dossier_core),
    ("complete-N fibre enumeration", FIBRE.enumerate_complete_fibre),
    ("complete-N fibre validation", FIBRE.validate_result),
    ("complete-N fibre durable replay", FIBRE.replay_result),
    ("independent complete-N reconstruction", FIBRE.INDEPENDENT.reconstruct),
    ("independent complete-N validation", FIBRE.INDEPENDENT.validate_result),
    ("Julia singleton SP2 kernel", SURVIVOR._run_kernel),
    ("Julia batch SP2 kernel", SURVIVOR._run_kernel_batch),
    ("Python SP2 kernel validation", SURVIVOR._validate_kernel),
    ("singleton survivor identity",
     SURVIVOR.resolve_braided_survivor_identity),
    ("batch survivor identity",
     SURVIVOR.resolve_braided_survivor_identity_batch),
    ("immediate survivor identity validation",
     SURVIVOR.validate_immediate_result),
    ("immediate batch survivor identity validation",
     SURVIVOR.validate_immediate_batch_result),
)
_PRODUCTION_FORBIDDEN_CALL_CODES = tuple(
    (callpoint.__code__, label)
    for label, callpoint in _PRODUCTION_FORBIDDEN_CALLPOINTS)


def _forbidden_category_algebra(*_args, **_kwargs):
    raise AssertionError(
        "A1 independent C7 attempted to rerun construction/C4/C5/C6 algebra")


def _forbidden_post_c7_stage(*_args, **_kwargs):
    raise AssertionError(
        "A1 lane-neutral handoff entered algebra or a downstream authority "
        "stage after C7")


def _post_c7_forbidden_call_codes(
        _expected=_PRODUCTION_FORBIDDEN_CALL_CODES):
    """Return exact production code objects that must remain unentered."""
    return dict(_expected)


def _rejects(action, label):
    try:
        action()
    except C7.CausalA1IndependentC7Rejected:
        return
    raise AssertionError("A1 independent C7 accepted " + label)


def _argument_parser():
    parser = argparse.ArgumentParser(description=(
        "run the real A1 levels-1-through-4 independent-C7, lane-neutral "
        "handoff, braided-only theorem application, and content-bound "
        "rank-2 and historical-rank-3 three-database exact-positive "
        "overlays"))
    environment_scope = os.environ.get(REFERENCE_SCOPE_ENV) or None
    environment_dossier = os.environ.get(BASE_ACTION_DOSSIER_ENV) or None
    environment_candidate = os.environ.get(CANDIDATE_RESULT_ENV) or None
    environment_historical_dossier = os.environ.get(
        HISTORICAL_ACTION_DOSSIER_ENV) or None
    environment_historical_candidate = os.environ.get(
        HISTORICAL_CANDIDATE_RESULT_ENV) or None
    environment_historical_scope = os.environ.get(
        HISTORICAL_REFERENCE_SCOPE_ENV) or None
    parser.add_argument(
        "--run-real-connected-overlay", action="store_true",
        help=(
            "explicitly run the real C7-to-rank2-and-historical-rank3-"
            "overlay connected chain"))
    parser.add_argument(
        "--reference-scope", default=environment_scope,
        required=environment_scope is None,
        help=(
            "frozen 3,848-occurrence three-database reference-scope artifact; "
            "defaults to %s" % REFERENCE_SCOPE_ENV))
    parser.add_argument(
        "--base-action-dossier", default=environment_dossier,
        required=environment_dossier is None,
        help=(
            "exact-pinned rank2 by three-database action dossier; defaults "
            "to %s" % BASE_ACTION_DOSSIER_ENV))
    parser.add_argument(
        "--candidate-result", default=environment_candidate,
        required=environment_candidate is None,
        help=(
            "exact-pinned bounded-rank2 candidate result; defaults to %s" %
            CANDIDATE_RESULT_ENV))
    parser.add_argument(
        "--historical-base-action-dossier",
        default=environment_historical_dossier,
        required=environment_historical_dossier is None,
        help=(
            "exact-pinned historical rank3 three-database action dossier; "
            "defaults to %s" % HISTORICAL_ACTION_DOSSIER_ENV))
    parser.add_argument(
        "--historical-candidate-result",
        default=environment_historical_candidate,
        required=environment_historical_candidate is None,
        help=(
            "exact-pinned historical bounded-rank3 candidate result; "
            "defaults to %s" % HISTORICAL_CANDIDATE_RESULT_ENV))
    parser.add_argument(
        "--historical-reference-scope",
        default=environment_historical_scope,
        required=environment_historical_scope is None,
        help=(
            "exact-pinned reference scope joined by the historical rank3 "
            "dossier; defaults to %s" % HISTORICAL_REFERENCE_SCOPE_ENV))
    return parser


def _source_blind_construction_environment(
        _input_environments=_PRODUCTION_INPUT_PATH_ENVIRONMENTS):
    poison_environment = {
        "AUTOTQFT_EXTERNAL_DB_ROOT": "/forbidden/external-root",
        "ANYONWIKI_DIR": "/forbidden/anyonwiki",
        "GANNONHOEHN_DIR": "/forbidden/gannon-hoehn",
        "KAC_ARCHIVE": "/forbidden/kac-archive",
        "KAC_BIN": "/forbidden/kac-bin",
        "KAC_SOURCE_CAPTURE": "/forbidden/kac-source",
        "KAC_VALIDATION_DERIVED": "/forbidden/kac-derived",
        "KB_DIR": "/forbidden/prior-product",
    }
    environment = dict(os.environ)
    for variable in _input_environments:
        environment.pop(variable, None)
    environment.update(poison_environment)
    if any(variable in environment for variable in _input_environments):
        raise AssertionError(
            "connected comparison paths entered source-blind construction")
    return environment


class ConnectedC7OverlayIntegrationRejected(AssertionError):
    """The connected integration harness lost its frozen execution chain."""


_PRODUCTION_FORBIDDEN_CATEGORY_ALGEBRA = _forbidden_category_algebra
_PRODUCTION_FORBIDDEN_POST_C7_STAGE = _forbidden_post_c7_stage
_PRODUCTION_POST_C7_FORBIDDEN_CODES = _post_c7_forbidden_call_codes
_PRODUCTION_REJECTS = _rejects
_PRODUCTION_ARGUMENT_PARSER = _argument_parser
_PRODUCTION_SOURCE_BLIND_ENVIRONMENT = (
    _source_blind_construction_environment)
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_FORBIDDEN_CATEGORY_ALGEBRA,
    _PRODUCTION_FORBIDDEN_POST_C7_STAGE,
    _PRODUCTION_POST_C7_FORBIDDEN_CODES,
    _PRODUCTION_REJECTS,
    _PRODUCTION_ARGUMENT_PARSER,
    _PRODUCTION_SOURCE_BLIND_ENVIRONMENT,
)
_PRODUCTION_INTERNAL_CALLPOINT_CODES = tuple(
    callpoint.__code__ for callpoint in _PRODUCTION_INTERNAL_CALLPOINTS)


def _require_callpoints_core(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _external_codes_expected=_PRODUCTION_EXTERNAL_CALLPOINT_CODES,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _internal_codes_expected=_PRODUCTION_INTERNAL_CALLPOINT_CODES,
        _modules_expected=_CONNECTED_MODULES,
        _module_files_expected=_PRODUCTION_MODULE_FILES,
        _declared_roots_expected=_PRODUCTION_DECLARED_REPOSITORY_ROOTS,
        _forbidden_expected=_PRODUCTION_FORBIDDEN_CALLPOINTS,
        _forbidden_codes_expected=_PRODUCTION_FORBIDDEN_CALL_CODES,
        _levels_expected=_PRODUCTION_LEVELS,
        _family_release_expected=_PRODUCTION_FAMILY_RELEASE,
        _crosspath_release_expected=_PRODUCTION_CROSSPATH_RELEASE,
        _input_environments_expected=_PRODUCTION_INPUT_PATH_ENVIRONMENTS,
        _repository_root_expected=_PRODUCTION_REPOSITORY_ROOT):
    external_current = (
        ATTEMPT.supervise_a1_member,
        PACKAGE.build_levels_1_4_package,
        PACKAGE.publish_package,
        PACKAGE.load_package,
        SOURCE.execute_construction_membership,
        PRIMARY.execute_primary_qualification,
        INDEPENDENT_C6.execute_independent_c6,
        C6_ASSURANCE.execute_c6_assurance,
        C7.execute_independent_c7,
        C7.validate_execution,
        C7.C7.replay_category_identity,
        C7.validate_member,
        C7._loads_canonical,
        C7._validate_execution_closure,
        C7.result_reference,
        HANDOFF.compile_verified_category_handoff,
        HANDOFF.validate_execution,
        HANDOFF.result_reference,
        THEOREM_MATCH.apply_exact_presentation_theorem,
        THEOREM_MATCH.validate_execution,
        THEOREM_MATCH._require_production_callpoints,
        EXACT_POSITIVE_OVERLAY.apply_sparse_exact_positive_overlay,
        EXACT_POSITIVE_OVERLAY.validate_execution,
        EXACT_POSITIVE_OVERLAY.validate_result,
        EXACT_POSITIVE_OVERLAY._sha256,
        EXACT_POSITIVE_OVERLAY._require_production_callpoints,
        LEVELS_THEOREM_MATCH.apply_exact_presentation_theorem,
        LEVELS_THEOREM_MATCH.validate_execution,
        LEVELS_THEOREM_MATCH._require_production_callpoints,
        HISTORICAL_OVERLAY.apply_sparse_exact_positive_overlay,
        HISTORICAL_OVERLAY.validate_execution,
        HISTORICAL_OVERLAY.execution_document,
        HISTORICAL_OVERLAY.validate_result,
        HISTORICAL_OVERLAY._sha256,
        HISTORICAL_OVERLAY._require_production_callpoints,
        COMMON.validate_member,
        CI.loads_exact_json,
        CI.canonical_bytes,
    )
    external_aliases = (
        _PRODUCTION_ATTEMPT_SUPERVISE,
        _PRODUCTION_PACKAGE_BUILD,
        _PRODUCTION_PACKAGE_PUBLISH,
        _PRODUCTION_PACKAGE_LOAD,
        _PRODUCTION_SOURCE_EXECUTE,
        _PRODUCTION_PRIMARY_EXECUTE,
        _PRODUCTION_INDEPENDENT_C6_EXECUTE,
        _PRODUCTION_C6_ASSURANCE_EXECUTE,
        _PRODUCTION_C7_EXECUTE,
        _PRODUCTION_C7_VALIDATE_EXECUTION,
        _PRODUCTION_C7_REPLAY,
        _PRODUCTION_C7_VALIDATE_MEMBER,
        _PRODUCTION_C7_LOADS_CANONICAL,
        _PRODUCTION_C7_VALIDATE_CLOSURE,
        _PRODUCTION_C7_RESULT_REFERENCE,
        _PRODUCTION_HANDOFF_COMPILE,
        _PRODUCTION_HANDOFF_VALIDATE,
        _PRODUCTION_HANDOFF_RESULT_REFERENCE,
        _PRODUCTION_LEVEL1_THEOREM_APPLY,
        _PRODUCTION_LEVEL1_THEOREM_VALIDATE,
        _PRODUCTION_LEVEL1_THEOREM_GUARD,
        _PRODUCTION_RANK2_OVERLAY_APPLY,
        _PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION,
        _PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT,
        _PRODUCTION_RANK2_OVERLAY_SHA256,
        _PRODUCTION_RANK2_OVERLAY_GUARD,
        _PRODUCTION_LEVELS_THEOREM_APPLY,
        _PRODUCTION_LEVELS_THEOREM_VALIDATE,
        _PRODUCTION_LEVELS_THEOREM_GUARD,
        _PRODUCTION_HISTORICAL_OVERLAY_APPLY,
        _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION,
        _PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT,
        _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT,
        _PRODUCTION_HISTORICAL_OVERLAY_SHA256,
        _PRODUCTION_HISTORICAL_OVERLAY_GUARD,
        _PRODUCTION_COMMON_VALIDATE_MEMBER,
        _PRODUCTION_CI_LOADS_EXACT_JSON,
        _PRODUCTION_CI_CANONICAL_BYTES,
    )
    internal_current = (
        _forbidden_category_algebra, _forbidden_post_c7_stage,
        _post_c7_forbidden_call_codes, _rejects, _argument_parser,
        _source_blind_construction_environment)
    internal_aliases = (
        _PRODUCTION_FORBIDDEN_CATEGORY_ALGEBRA,
        _PRODUCTION_FORBIDDEN_POST_C7_STAGE,
        _PRODUCTION_POST_C7_FORBIDDEN_CODES, _PRODUCTION_REJECTS,
        _PRODUCTION_ARGUMENT_PARSER, _PRODUCTION_SOURCE_BLIND_ENVIRONMENT)
    forbidden_current = (
        ("historical action execution", HISTORICAL_ACTION.run),
        ("historical action execution core", HISTORICAL_ACTION._run_core),
        ("historical action durable validation",
         HISTORICAL_ACTION.validate_dossier),
        ("historical action durable validation core",
         HISTORICAL_ACTION._validate_dossier_core),
        ("complete-N fibre enumeration", FIBRE.enumerate_complete_fibre),
        ("complete-N fibre validation", FIBRE.validate_result),
        ("complete-N fibre durable replay", FIBRE.replay_result),
        ("independent complete-N reconstruction",
         FIBRE.INDEPENDENT.reconstruct),
        ("independent complete-N validation",
         FIBRE.INDEPENDENT.validate_result),
        ("Julia singleton SP2 kernel", SURVIVOR._run_kernel),
        ("Julia batch SP2 kernel", SURVIVOR._run_kernel_batch),
        ("Python SP2 kernel validation", SURVIVOR._validate_kernel),
        ("singleton survivor identity",
         SURVIVOR.resolve_braided_survivor_identity),
        ("batch survivor identity",
         SURVIVOR.resolve_braided_survivor_identity_batch),
        ("immediate survivor identity validation",
         SURVIVOR.validate_immediate_result),
        ("immediate batch survivor identity validation",
         SURVIVOR.validate_immediate_batch_result),
    )
    module_files = tuple(
        os.path.realpath(module.__file__) for module in _CONNECTED_MODULES)
    declared_roots = tuple(
        (module, os.path.realpath(module.REPO))
        for module in _CONNECTED_MODULES if hasattr(module, "REPO"))
    current_input_environments = (
        REFERENCE_SCOPE_ENV, BASE_ACTION_DOSSIER_ENV, CANDIDATE_RESULT_ENV,
        HISTORICAL_ACTION_DOSSIER_ENV, HISTORICAL_CANDIDATE_RESULT_ENV,
        HISTORICAL_REFERENCE_SCOPE_ENV)
    if (
            os.path.realpath(REPO) != _repository_root_expected or
            os.path.realpath(HERE) !=
                os.path.join(_repository_root_expected, "prototype") or
            LEVELS != _levels_expected or
            _PRODUCTION_LEVELS != _levels_expected or
            os.path.realpath(FAMILY_RELEASE) != _family_release_expected or
            _PRODUCTION_FAMILY_RELEASE != _family_release_expected or
            os.path.realpath(CROSSPATH_RELEASE) !=
                _crosspath_release_expected or
            _PRODUCTION_CROSSPATH_RELEASE != _crosspath_release_expected or
            current_input_environments != _input_environments_expected or
            INPUT_PATH_ENVIRONMENTS != _input_environments_expected or
            _PRODUCTION_INPUT_PATH_ENVIRONMENTS !=
                _input_environments_expected or
            _CONNECTED_MODULES != _modules_expected or
            module_files != _module_files_expected or
            any(os.path.dirname(path) != os.path.realpath(HERE)
                for path in module_files) or
            declared_roots != _declared_roots_expected or
            _PRODUCTION_REPOSITORY_ROOT != _repository_root_expected or
            _PRODUCTION_MODULE_FILES != _module_files_expected or
            _PRODUCTION_DECLARED_REPOSITORY_ROOTS !=
                _declared_roots_expected or
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            _PRODUCTION_EXTERNAL_CALLPOINTS != _external_expected or
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            tuple(getattr(callpoint, "__code__", None)
                  for callpoint in external_current) !=
                _external_codes_expected or
            _PRODUCTION_EXTERNAL_CALLPOINT_CODES !=
                _external_codes_expected or
            internal_current != _internal_expected or
            internal_aliases != _internal_expected or
            _PRODUCTION_INTERNAL_CALLPOINTS != _internal_expected or
            tuple(callpoint.__code__ for callpoint in internal_current) !=
                _internal_codes_expected or
            _PRODUCTION_INTERNAL_CALLPOINT_CODES !=
                _internal_codes_expected or
            forbidden_current != _forbidden_expected or
            _PRODUCTION_FORBIDDEN_CALLPOINTS != _forbidden_expected or
            tuple((callpoint.__code__, label)
                  for label, callpoint in forbidden_current) !=
                _forbidden_codes_expected or
            _PRODUCTION_FORBIDDEN_CALL_CODES != _forbidden_codes_expected):
        raise ConnectedC7OverlayIntegrationRejected(
            "connected integration execution closure changed")
    _PRODUCTION_LEVEL1_THEOREM_GUARD()
    _PRODUCTION_RANK2_OVERLAY_GUARD()
    _PRODUCTION_LEVELS_THEOREM_GUARD()
    _PRODUCTION_HISTORICAL_OVERLAY_GUARD()


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise ConnectedC7OverlayIntegrationRejected(
                "connected integration guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _main_core(argv=None):
    parser = _PRODUCTION_ARGUMENT_PARSER()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_connected_overlay:
        parser.error(
            "--run-real-connected-overlay is required; default is no run")
    started = time.monotonic()
    environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT()
    stages = {}
    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-symmetry-a1-independent-c7-") as temporary:
        stage = time.monotonic()
        attempts = [
            _PRODUCTION_ATTEMPT_SUPERVISE(
                level,
                base_directory=temporary,
                attempt_nonce="real-a1-independent-c7-level-%d" % level,
                invocation_ordinal=level,
                environment=environment)
            for level in _PRODUCTION_LEVELS]
        stages["construction"] = time.monotonic() - stage

        stage = time.monotonic()
        package, assignments = _PRODUCTION_PACKAGE_BUILD(
            attempts,
            family_release_directory=_PRODUCTION_FAMILY_RELEASE,
            crosspath_release_directory=_PRODUCTION_CROSSPATH_RELEASE)
        _PRODUCTION_PACKAGE_PUBLISH(package, assignments, temporary)
        resolved = _PRODUCTION_PACKAGE_LOAD(
            temporary, package["package_id"])
        construction = _PRODUCTION_SOURCE_EXECUTE(
            resolved, environment=environment)
        primary = _PRODUCTION_PRIMARY_EXECUTE(
            construction, environment=environment)
        independent_c6 = _PRODUCTION_INDEPENDENT_C6_EXECUTE(
            primary, environment=environment)
        c6 = _PRODUCTION_C6_ASSURANCE_EXECUTE(primary, independent_c6)
        stages["through_c6"] = time.monotonic() - stage

        poisoned = (
            (C6_ASSURANCE, "_validate_execution_closure"),
            (PRIMARY, "_validate_execution_closure"),
            (PRIMARY, "_ordinary_spine_integration_bound"),
            (PRIMARY.A1, "independent_replay"),
            (PRIMARY.LOCAL, "_run_kernel"),
            (PRIMARY.LOCAL, "execute_fusion_parent"),
            (PRIMARY.LOCAL, "execute_braided_child"),
            (INDEPENDENT_C6, "_validate_execution_closure"),
            (INDEPENDENT_C6.N_REPLAY, "replay"),
            (C6_RUNNER, "run_kernel"),
        )
        originals = [getattr(owner, name) for owner, name in poisoned]
        original_replay = _PRODUCTION_C7_REPLAY
        replay_calls = []

        def counted_replay(logical, subject, *, level, **kwargs):
            replay_calls.append((level, subject["id"]))
            return original_replay(
                logical, subject, level=level, **kwargs)

        try:
            for owner, name in poisoned:
                setattr(owner, name, _PRODUCTION_FORBIDDEN_CATEGORY_ALGEBRA)
            C7.C7.replay_category_identity = counted_replay
            stage = time.monotonic()
            execution = _PRODUCTION_C7_EXECUTE(
                c6, environment=environment)
            result = _PRODUCTION_C7_VALIDATE_EXECUTION(execution)
            stages["independent_c7"] = time.monotonic() - stage
        finally:
            C7.C7.replay_category_identity = original_replay
            for (owner, name), original in zip(poisoned, originals):
                setattr(owner, name, original)

        # C7 is complete.  The lane-neutral handoff may replay exact identity,
        # membership, and artifact-reference byte joins only; it must not
        # restart category construction/algebra or enter later product-
        # authority stages.  These are direct production entrypoint sentinels,
        # not a claim against arbitrary hostile Python mutation.
        post_c7_poisoned = (
            (ATTEMPT, "supervise_a1_member"),
            (SOURCE, "execute_construction_membership"),
            (PRIMARY, "execute_primary_qualification"),
            (PRIMARY.LOCAL, "_run_kernel"),
            (PRIMARY.LOCAL, "execute_fusion_parent"),
            (PRIMARY.LOCAL, "execute_braided_child"),
            (INDEPENDENT_C6, "execute_independent_c6"),
            (C6_RUNNER, "run_kernel"),
            (C6_ASSURANCE, "execute_c6_assurance"),
            (C7, "execute_independent_c7"),
            (C7.C7, "replay_category_identity"),
            (CATEGORY_ATTEMPT, "supervise_scalar_fusion"),
            (CATEGORY_ATTEMPT, "supervise_scalar_braiding"),
            (CATEGORY_ATTEMPT.ADAPTER, "_run_category_driver"),
            (CATEGORY_ATTEMPT.ADAPTER, "_run_category_atlas_driver"),
            (CATEGORY_ATTEMPT.ADAPTER.OBJECT,
             "execute_closed_presentation"),
            (CATEGORY_ATTEMPT.ADAPTER.CHILD,
             "execute_braided_child_presentation"),
            (FUSION_QUOTIENT, "_run_kernel"),
            (FUSION_QUOTIENT, "execute_scalar_fusion_global_quotient"),
            (BRAIDING_QUOTIENT, "_run_kernel"),
            (BRAIDING_QUOTIENT, "execute_scalar_braiding_global_quotient"),
            (REFERENCE, "build_reference_identity"),
            (REFERENCE, "compare_survivor_to_reference"),
            (ADMISSION, "execute_family_candidate_admission"),
            (RELEASE_QUALIFICATION,
             "execute_family_release_basis_qualification"),
            (RELEASE_PACKAGE, "build_package"),
            (RELEASE_PACKAGE, "publish_package"),
            (ASSEMBLY, "mint_guarded_writer_proposal"),
        )
        post_c7_originals = [
            getattr(owner, name) for owner, name in post_c7_poisoned]
        forbidden_call_codes = _PRODUCTION_POST_C7_FORBIDDEN_CODES()
        previous_profile = sys.getprofile()

        def forbid_post_c7_call(frame, event, argument):
            if event == "call" and frame.f_code in forbidden_call_codes:
                raise AssertionError(
                    "post-C7 route entered " +
                    forbidden_call_codes[frame.f_code])
            if previous_profile is not None:
                previous_profile(frame, event, argument)

        try:
            for owner, name in post_c7_poisoned:
                setattr(owner, name, _PRODUCTION_FORBIDDEN_POST_C7_STAGE)
            sys.setprofile(forbid_post_c7_call)
            stage = time.monotonic()
            handoff_execution = _PRODUCTION_HANDOFF_COMPILE(
                execution)
            handoff_result = _PRODUCTION_HANDOFF_VALIDATE(handoff_execution)
            stages["lane_neutral_handoff"] = time.monotonic() - stage
            stage = time.monotonic()
            theorem_execution = (
                _PRODUCTION_LEVEL1_THEOREM_APPLY(
                    arguments.reference_scope, handoff_execution, repo=REPO))
            assert _PRODUCTION_LEVEL1_THEOREM_VALIDATE(theorem_execution) is (
                theorem_execution)
            theorem_control = theorem_execution.result
            stages["braided_theorem_match"] = time.monotonic() - stage
            stage = time.monotonic()
            overlay_execution = (
                _PRODUCTION_RANK2_OVERLAY_APPLY(
                    base_dossier_path=arguments.base_action_dossier,
                    candidate_result_path=arguments.candidate_result,
                    reference_scope_path=arguments.reference_scope,
                    theorem_execution=theorem_execution,
                    repo=REPO))
            assert _PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION(
                overlay_execution) is overlay_execution
            overlay_control = overlay_execution.result
            stages["rank2_three_database_exact_positive_overlay"] = (
                time.monotonic() - stage)
            stage = time.monotonic()
            levels_theorem_execution = (
                _PRODUCTION_LEVELS_THEOREM_APPLY(
                    arguments.historical_reference_scope,
                    handoff_execution, repo=REPO))
            assert _PRODUCTION_LEVELS_THEOREM_VALIDATE(
                levels_theorem_execution) is levels_theorem_execution
            levels_theorem_control = levels_theorem_execution.result
            stages["levels_2_4_braided_theorem_match"] = (
                time.monotonic() - stage)
            stage = time.monotonic()
            historical_overlay_execution = (
                _PRODUCTION_HISTORICAL_OVERLAY_APPLY(
                    base_action_dossier_path=(
                        arguments.historical_base_action_dossier),
                    candidate_result_path=(
                        arguments.historical_candidate_result),
                    reference_scope_path=(
                        arguments.historical_reference_scope),
                    theorem_execution=levels_theorem_execution,
                    repo=REPO))
            assert _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION(
                historical_overlay_execution) is historical_overlay_execution
            historical_overlay_control = (
                _PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT(
                    historical_overlay_execution))
            assert _PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT(
                historical_overlay_control) == historical_overlay_control
            stages["historical_rank3_level2_exact_positive_overlay"] = (
                time.monotonic() - stage)
        finally:
            sys.setprofile(previous_profile)
            for (owner, name), original in zip(
                    post_c7_poisoned, post_c7_originals):
                setattr(owner, name, original)

    body = result["body"]
    assert body["levels"] == [1, 2, 3, 4]
    assert body["ranks"] == [2, 3, 4, 5]
    assert body["member_count"] == 4
    assert body["unordered_pair_count"] == 6
    assert body["identity_class_count"] == 4
    assert len(replay_calls) == 8
    assert [level for level, _subject in replay_calls] == [
        "F", "R", "F", "R", "F", "R", "F", "R"]
    assert len({subject for _level, subject in replay_calls}) == 8
    assert all(body[field] is True for field in C7._RESULT_TRUE_FIELDS)
    assert all(body[field] is False for field in C7._FALSE_FIELDS)
    assert all(
        row["outcome"] == "PROVED_NON_EQUIVALENT" and
        row["obstruction"] == "simple_object_cardinality_mismatch" and
        row["left_rank"] != row["right_rank"]
        for row in body["pairwise_non_equivalence"])
    assert [row["member_levels"] for row in body["identity_classes"]] == [
        [1], [2], [3], [4]]

    for row in body["members"]:
        raw = execution.artifact_bytes(row["member"]["artifact_id"])
        member = _PRODUCTION_C7_VALIDATE_MEMBER(
            _PRODUCTION_C7_LOADS_CANONICAL(
            raw, "integration A1 independent C7 member"))
        mbody = member["body"]
        assert mbody["level"] == row["level"]
        assert mbody["rank"] == row["rank"]
        assert mbody["independent_r_sp2_identity"] == row[
            "category_identity"]
        assert all(mbody[field] is True for field in C7._MEMBER_TRUE_FIELDS)
        assert all(mbody[field] is False for field in C7._FALSE_FIELDS)
        if row["level"] == 1:
            assert mbody["level_1_crosspath_pair_ordinal"] == 4
            assert mbody["level_1_crosspath_exact_intersection"] is True
        else:
            assert mbody["level_1_category_crosspath"] is None
            assert mbody["level_1_crosspath_pair_ordinal"] is None
            assert mbody["level_1_crosspath_exact_intersection"] is False

    artifacts = {
        artifact_id: execution.artifact_bytes(artifact_id)
        for artifact_id in execution.artifact_ids}
    source_ids = execution.source_c6_artifact_ids
    changed = dict(artifacts)
    changed[source_ids[0]] = b"{}"
    _PRODUCTION_REJECTS(
        lambda: _PRODUCTION_C7_VALIDATE_CLOSURE(
            result, changed, source_ids),
        "mutated exact source-C6 bytes")

    changed = dict(artifacts)
    component_id = result["body"]["generated_artifact_index"][0][
        "artifact_id"]
    changed.pop(component_id)
    _PRODUCTION_REJECTS(
        lambda: _PRODUCTION_C7_VALIDATE_CLOSURE(
            result, changed, source_ids),
        "a missing generated component")

    first_member_ref = result["body"]["members"][0]["member"]
    first_member = _PRODUCTION_C7_LOADS_CANONICAL(
        artifacts[first_member_ref["artifact_id"]],
        "integration A1 independent C7 first member")
    changed = dict(artifacts)
    runtime_id = first_member["body"]["independent_f_runtime"][
        "artifact_id"]
    changed[runtime_id] = b"{}"
    _PRODUCTION_REJECTS(
        lambda: _PRODUCTION_C7_VALIDATE_CLOSURE(
            result, changed, source_ids),
        "mutated exact independent-C7 runtime bytes")

    changed = dict(artifacts)
    math_id = first_member["body"]["independent_r_math"]["artifact_id"]
    changed[math_id] = b"{}"
    _PRODUCTION_REJECTS(
        lambda: _PRODUCTION_C7_VALIDATE_CLOSURE(
            result, changed, source_ids),
        "mutated exact independent-C7 math bytes")

    changed = dict(artifacts)
    changed["a1-independent-c7-unaccounted-artifact"] = b""
    _PRODUCTION_REJECTS(
        lambda: _PRODUCTION_C7_VALIDATE_CLOSURE(
            result, changed, source_ids),
        "an expanded artifact inventory")

    handoff_body = handoff_result["body"]
    assert handoff_body["source_c7_result"] == (
        _PRODUCTION_C7_RESULT_REFERENCE(result))
    assert handoff_body["levels"] == [1, 2, 3, 4]
    assert handoff_body["ranks"] == [2, 3, 4, 5]
    assert handoff_body["member_count"] == 4
    assert handoff_body["generated_artifact_count"] == 20
    assert len(handoff_body["generated_artifact_index"]) == 20
    assert len(handoff_execution.artifact_ids) == 21
    assert all(handoff_body[field] is False for field in HANDOFF._FALSE_FIELDS)
    assert handoff_body["members"][0][
        "level_1_crosspath_support"] is not None
    assert all(row["level_1_crosspath_support"] is None
               for row in handoff_body["members"][1:])

    r_roots = set()
    memberships = set()
    generated_ids = {
        reference["artifact_id"]
        for reference in handoff_body["generated_artifact_index"]}
    for row, c7_row in zip(handoff_body["members"], body["members"]):
        assert row["source_c7_member"] == c7_row["member"]
        assert row["based_ring_identity"] == c7_row["based_ring_identity"]
        member_reference = row["verified_category_member"]
        member = _PRODUCTION_COMMON_VALIDATE_MEMBER(
            _PRODUCTION_CI_LOADS_EXACT_JSON(
            handoff_execution.artifact_bytes(
                member_reference["artifact_id"]).decode("utf-8")))
        member_body = member["body"]
        assert member_body["category_level"] == "R"
        assert member_body["source_lane"] == "symmetry_coordinates"
        assert member_body["category_algebra_not_recomputed"] is True
        assert all(member_body[field] is False for field in COMMON._FALSE_FIELDS)
        assert member_reference["artifact_id"] in generated_ids
        r_roots.add(member_reference["artifact_id"])
        for field in ("fusion_membership", "braided_membership"):
            reference = row[field]
            assert reference["artifact_id"] in generated_ids
            memberships.add(reference["artifact_id"])
    assert len(r_roots) == 4
    assert len(memberships) == 8

    assert type(theorem_execution) is (
        THEOREM_MATCH.ExternalA1ExactPresentationTheoremMatchExecution)
    assert theorem_execution._sealed is True
    assert theorem_execution.authority == THEOREM_MATCH.AUTHORITY
    assert theorem_execution.match_status == THEOREM_MATCH.MATCH_STATUS
    theorem_body = theorem_control["body"]
    assert theorem_body["authority"] == THEOREM_MATCH.SERIALIZED_AUTHORITY
    assert theorem_body["activation"] == "nonproduction-focused-control"
    assert theorem_body["status"] == THEOREM_MATCH.CONTROL_STATUS
    assert theorem_body["production_capabilities_consumed"] is False
    assert all(theorem_body[field] is False
               for field in THEOREM_MATCH._MATCH_AUTHORITIES)
    assert all(theorem_body[field] is False
               for field in THEOREM_MATCH._FALSE_AUTHORITIES)
    assert theorem_body["candidate_occurrence_joined"] is False
    assert theorem_body["candidate_dossier_reference"] is None
    assert theorem_body["candidate_join_p0_successor"] == (
        "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED")
    assert theorem_body["validated_a1_handoff"]["result"] == (
        _PRODUCTION_HANDOFF_RESULT_REFERENCE(handoff_result))
    theorem_endpoint = theorem_body["validated_a1_handoff"]["endpoint"]
    level_one_handoff = handoff_body["members"][0]
    assert theorem_endpoint["level"] == 1
    assert theorem_endpoint["rank"] == 2
    for theorem_field, handoff_field in (
            ("source_c7_member", "source_c7_member"),
            ("source_c6_member", "source_c6_member"),
            ("source_construction_membership",
             "source_construction_membership"),
            ("braided_membership", "braided_membership"),
            ("braided_mathematical_category_identity",
             "braided_mathematical_category_identity")):
        assert theorem_endpoint[theorem_field] == level_one_handoff[handoff_field]
    theorem_receipts = theorem_body["match_receipts"]
    assert [
        (
            row["source_occurrence"]["source_id"],
            row["source_occurrence"]["record_id"],
            row["source_occurrence"]["source_locator"],
        )
        for row in theorem_receipts
    ] == [
        (
            "gannon_hoehn",
            "gannon_hoehn:listed-record:kmA1_1",
            "kmA1_1",
        ),
        (
            "kac",
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1",
            "A1_1",
        ),
    ]
    assert [row["receipt_ordinal"] for row in theorem_receipts] == [0, 1]
    assert all(
        row["status"] == THEOREM_MATCH.CONTROL_STATUS and
        row["common_mode_group"] == THEOREM_MATCH.COMMON_MODE_GROUP and
        row["independent_scientific_corroboration"] is False and
        row["ribbon_equivalence_claimed"] is False and
        row["umtc_equivalence_claimed"] is False
        for row in theorem_receipts)

    assert type(overlay_execution) is (
        EXACT_POSITIVE_OVERLAY.
        Rank2ThreeDatabaseExactPositiveOverlayExecution)
    assert overlay_execution._sealed is True
    assert overlay_execution.authority == (
        EXACT_POSITIVE_OVERLAY.CAPABILITY_AUTHORITY)
    assert overlay_execution.exact_positive_match_count == 2
    assert overlay_execution.three_database_unmatched is False
    assert _PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT(overlay_control) == (
        overlay_control)
    overlay_body = overlay_control["body"]
    assert overlay_body["activation"] == (
        "nonproduction-sparse-overlay-control")
    assert overlay_body["authority"] == (
        EXACT_POSITIVE_OVERLAY.SERIALIZED_AUTHORITY)
    assert overlay_body["status"] == (
        EXACT_POSITIVE_OVERLAY.SERIALIZED_STATUS)
    assert all(overlay_body[field] is False
               for field in EXACT_POSITIVE_OVERLAY.
               _SERIALIZED_FALSE_AUTHORITIES)
    assert overlay_body["base_action_dossier"] == {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": EXACT_POSITIVE_OVERLAY._EXPECTED_DOSSIER[
            "artifact_id"],
        "artifact_schema": EXACT_POSITIVE_OVERLAY._EXPECTED_DOSSIER[
            "schema"],
        "media_type": "application/json",
        "byte_count": EXACT_POSITIVE_OVERLAY._EXPECTED_DOSSIER[
            "byte_count"],
        "sha256": EXACT_POSITIVE_OVERLAY._EXPECTED_DOSSIER["sha256"],
    }
    assert overlay_body["candidate_result"] == {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": EXACT_POSITIVE_OVERLAY._EXPECTED_CANDIDATE[
            "artifact_id"],
        "artifact_schema": EXACT_POSITIVE_OVERLAY._EXPECTED_CANDIDATE[
            "schema"],
        "media_type": "application/json",
        "byte_count": EXACT_POSITIVE_OVERLAY._EXPECTED_CANDIDATE[
            "byte_count"],
        "sha256": EXACT_POSITIVE_OVERLAY._EXPECTED_CANDIDATE["sha256"],
    }
    assert overlay_body["reference_scope"] == {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": EXACT_POSITIVE_OVERLAY._EXPECTED_SCOPE["artifact_id"],
        "artifact_schema": EXACT_POSITIVE_OVERLAY._EXPECTED_SCOPE["schema"],
        "media_type": "application/json",
        "byte_count": EXACT_POSITIVE_OVERLAY._EXPECTED_SCOPE["byte_count"],
        "sha256": EXACT_POSITIVE_OVERLAY._EXPECTED_SCOPE["sha256"],
    }
    assert overlay_body["theorem_application_control"] == {
        "schema": theorem_control["schema"],
        "result_id": theorem_control["result_id"],
        "canonical_sha256": _PRODUCTION_RANK2_OVERLAY_SHA256(
            _PRODUCTION_CI_CANONICAL_BYTES(theorem_control)),
        "sealed_execution_required_for_match_authority": True,
        "sealed_execution_authority": THEOREM_MATCH.AUTHORITY,
        "sealed_execution_match_status": THEOREM_MATCH.MATCH_STATUS,
        "receipt_count": 2,
    }
    assert overlay_body["candidate_occurrence"] == {
        "candidate_occurrence_ordinal": 3,
        "survivor_locator": {
            "braiding_attempt_ordinal": 1,
            "child_receipt_id": (
                "verification-receipt-sha256-"
                "c78454f2e1727820a49ea8d8e3dea0d4a80ebd4ae524a51b144e09f404a4ed96"),
            "child_verification_ordinal": 2,
            "cohort_ordinal": 2,
            "parent_receipt_id": (
                "verification-receipt-sha256-"
                "218f2f418cf68aeb430fcf5adf384debbd3a81fbe6aa34c7a145bd62436fdf43"),
            "parent_verification_ordinal": 1,
            "ring_id": "R2_001",
            "survivor_ordinal": 3,
        },
        "survivor_identity_result_id": (
            "causal-survivor-identity-sha256:"
            "baa07febe7d6f6a1f93de43ad5e5b9fde040acfd6bc125ae600f32c810dd910a"),
        "occurrence_canonical_sha256": (
            "11f22b49eb5051fdea0e5d849e6a82245eea31ea617b7554f8aa8361a966bfdd"),
        "semantic_subject_id": EXACT_POSITIVE_OVERLAY._TARGET_SP2_ID,
        "semantic_subject_canonical_sha256": (
            "6383176253ca1826dc45d0205dc764b4ad4ab19712db62d990506ff71db96b11"),
    }
    target_identity = theorem_endpoint[
        "braided_mathematical_category_identity"]
    assert overlay_body[
        "target_braided_mathematical_category_identity"] == {
            "id": target_identity["id"],
            "canonical_sha256": _PRODUCTION_RANK2_OVERLAY_SHA256(
                _PRODUCTION_CI_CANONICAL_BYTES(target_identity)),
            "complete_scalar_sp2_payload_sha256": (
                _PRODUCTION_RANK2_OVERLAY_SHA256(
                    _PRODUCTION_CI_CANONICAL_BYTES(
                    target_identity["payload"][
                        "complete_scalar_sp2_payload"]))),
        }
    overrides = overlay_body["sparse_pair_overrides"]
    assert [(row["candidate_occurrence_ordinal"],
             row["reference_occurrence_ordinal"], row["source_id"])
            for row in overrides] == [
        (3, 2917, "gannon_hoehn"),
        (3, 3447, "kac"),
    ]
    assert all(row["overlay_disposition"] ==
               "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"
               for row in overrides)
    assert all(row["common_mode_group"] ==
               THEOREM_MATCH.COMMON_MODE_GROUP for row in overrides)
    theorem_receipts_by_ordinal = {
        row["receipt_ordinal"]: row for row in theorem_receipts}
    for row in overrides:
        binding = row["theorem_receipt"]
        receipt = theorem_receipts_by_ordinal[
            binding["theorem_receipt_ordinal"]]
        assert binding == {
            "theorem_receipt_ordinal": receipt["receipt_ordinal"],
            "theorem_receipt_canonical_sha256": (
                _PRODUCTION_RANK2_OVERLAY_SHA256(
                    _PRODUCTION_CI_CANONICAL_BYTES(receipt))),
            "approved_decision_id": receipt["approved_decision_id"],
            "approved_theorem_binding_sha256": receipt[
                "approved_theorem_binding_sha256"],
        }
        assert row["source_id"] == receipt[
            "source_occurrence"]["source_id"]
        assert row["reference_occurrence_ordinal"] == receipt[
            "source_occurrence"]["occurrence_ordinal"]
        assert row["source_occurrence_canonical_sha256"] == (
            _PRODUCTION_RANK2_OVERLAY_SHA256(
                _PRODUCTION_CI_CANONICAL_BYTES(
                    receipt["source_occurrence"])))
    assert overlay_body["sparse_pair_override_count"] == 2
    assert overlay_body["independent_scientific_corroboration_count"] == 0
    base_counts = overlay_body["base_disposition_occurrence_pair_counts"]
    overlaid_counts = overlay_body[
        "overlay_disposition_occurrence_pair_counts"]
    assert base_counts["UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 67
    assert overlaid_counts[
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 66
    assert overlaid_counts[
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == (
            base_counts["UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] - 1)
    assert base_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] == 3834
    assert overlaid_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] == 3833
    assert overlaid_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] == (
        base_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] - 1)
    assert overlaid_counts[
        "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"] == 2
    for disposition, count in base_counts.items():
        if disposition not in {
                "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
                "UNRESOLVED_KAC_REFERENCE_ROLE"}:
            assert overlaid_counts[disposition] == count
    assert overlay_body["cartesian_occurrence_pair_count"] == 34632
    assert overlay_body["unmodified_occurrence_pair_count"] == 34630
    assert sum(overlaid_counts.values()) == 34632
    assert overlay_body["candidate_occurrence_three_database_fold"] == {
        "candidate_occurrence_ordinal": 3,
        "anyonwiki": "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY",
        "gannon_hoehn": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
        "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
        "three_database_unmatched": False,
        "scope_is_one_candidate_occurrence_only": True,
    }
    assert overlay_body["execution_topology"] == {
        "base_action_dossier_exact_reopen_count": 1,
        "candidate_result_exact_reopen_count": 1,
        "reference_scope_exact_reopen_count": 1,
        "sealed_theorem_execution_validation_count": 1,
        "complete_n_fibre_replay_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
        "candidate_sp2_algebra_execution_count": 0,
        "expanded_cartesian_pairs_materialized": False,
        "telemetry_verdict_authority": False,
    }

    assert type(levels_theorem_execution) is (
        LEVELS_THEOREM_MATCH.
        ExternalA1LevelsTwoThroughFourTheoremMatchExecution)
    assert levels_theorem_execution._sealed is True
    assert levels_theorem_execution.authority == LEVELS_THEOREM_MATCH.AUTHORITY
    assert levels_theorem_execution.match_status == (
        LEVELS_THEOREM_MATCH.MATCH_STATUS)
    assert levels_theorem_execution.matched_levels == (2, 3, 4)
    levels_theorem_body = levels_theorem_control["body"]
    assert levels_theorem_body["authority"] == (
        LEVELS_THEOREM_MATCH.SERIALIZED_AUTHORITY)
    assert levels_theorem_body["status"] == (
        LEVELS_THEOREM_MATCH.CONTROL_STATUS)
    assert levels_theorem_body["production_capabilities_consumed"] is False
    assert levels_theorem_body["matched_levels"] == [2, 3, 4]
    assert levels_theorem_body["match_receipt_count"] == 6
    assert all(levels_theorem_body[field] is False
               for field in LEVELS_THEOREM_MATCH._MATCH_AUTHORITIES)
    assert all(levels_theorem_body[field] is False
               for field in LEVELS_THEOREM_MATCH._FALSE_AUTHORITIES)
    levels_endpoints = levels_theorem_body[
        "validated_a1_handoff"]["endpoints"]
    assert [(row["level"], row["rank"], row["q_repository"])
            for row in levels_endpoints] == [
        (2, 3, "exp(+pi*i/4)"),
        (3, 4, "exp(+pi*i/5)"),
        (4, 5, "exp(+pi*i/6)"),
    ]
    levels_receipts = levels_theorem_body["match_receipts"]
    assert [
        (row["level"], row["source_occurrence"]["source_id"],
         row["source_occurrence"]["source_locator"],
         row["source_occurrence"]["occurrence_ordinal"])
        for row in levels_receipts
    ] == [
        (2, "gannon_hoehn", "kmA1_2", 2928),
        (2, "kac", "A1_2", 3458),
        (3, "gannon_hoehn", "kmA1_3", 2939),
        (3, "kac", "A1_3", 3469),
        (4, "gannon_hoehn", "kmA1_4", 2941),
        (4, "kac", "A1_4", 3471),
    ]
    assert [row["common_mode_group"] for row in levels_receipts] == [
        "kac-derived-a1-level-2", "kac-derived-a1-level-2",
        "kac-derived-a1-level-3", "kac-derived-a1-level-3",
        "kac-derived-a1-level-4", "kac-derived-a1-level-4",
    ]
    assert all(row["independent_scientific_corroboration"] is False
               for row in levels_receipts)
    assert levels_theorem_body["topology"] == {
        "frozen_scope_reopen_or_focused_validation_count": 1,
        "a1_handoff_validation_or_focused_result_validation_count": 1,
        "theorem_application_receipt_count": 6,
        "post_handoff_candidate_c4_execution_count": 0,
        "post_handoff_candidate_c5_execution_count": 0,
        "post_handoff_candidate_julia_sp2_execution_count": 0,
        "post_handoff_a1_construction_execution_count": 0,
    }

    assert type(historical_overlay_execution) is (
        HISTORICAL_OVERLAY.Rank3Level2HistoricalOverlayExecution)
    assert historical_overlay_execution._seal is not None
    assert historical_overlay_execution.authority == (
        HISTORICAL_OVERLAY.CAPABILITY_AUTHORITY)
    assert historical_overlay_execution.exact_positive_match_count == 4
    assert historical_overlay_execution.three_database_unmatched is False
    historical_overlay_body = historical_overlay_control["body"]
    assert historical_overlay_body["activation"] == (
        "nonproduction-historical-overlay-control")
    assert historical_overlay_body["authority"] == (
        HISTORICAL_OVERLAY.SERIALIZED_AUTHORITY)
    assert historical_overlay_body["status"] == (
        HISTORICAL_OVERLAY.SERIALIZED_STATUS)
    assert all(historical_overlay_body[field] is False
               for field in HISTORICAL_OVERLAY._FALSE_AUTHORITIES)
    for field, pin in (
            ("base_action_dossier", HISTORICAL_OVERLAY._EXPECTED_DOSSIER),
            ("candidate_result", HISTORICAL_OVERLAY._EXPECTED_CANDIDATE),
            ("reference_scope", HISTORICAL_OVERLAY._EXPECTED_SCOPE)):
        assert historical_overlay_body[field] == {
            "schema": "scientific-artifact-reference@v1",
            "artifact_id": pin["artifact_id"],
            "artifact_schema": pin["schema"],
            "media_type": "application/json",
            "byte_count": pin["byte_count"],
            "sha256": pin["sha256"],
        }
    level_two_endpoint = levels_endpoints[0]
    historical_target_identity_id = historical_overlay_body[
        "target_braided_mathematical_category_identity"]["id"]
    assert historical_target_identity_id == level_two_endpoint[
        "braided_mathematical_category_identity"]["id"]
    assert historical_target_identity_id == HISTORICAL_OVERLAY._TARGET_BRAIDED_ID
    assert historical_overlay_body["theorem_application_control"] == {
        "schema": levels_theorem_control["schema"],
        "result_id": levels_theorem_control["result_id"],
        "canonical_sha256": _PRODUCTION_HISTORICAL_OVERLAY_SHA256(
            _PRODUCTION_CI_CANONICAL_BYTES(levels_theorem_control)),
        "sealed_execution_required_for_match_authority": True,
        "matched_level": 2,
        "source_receipt_count": 2,
    }
    historical_candidates = historical_overlay_body["candidate_occurrences"]
    assert [row["candidate_occurrence_ordinal"]
            for row in historical_candidates] == [3, 8]
    expected_candidates = {
        row["candidate_occurrence_ordinal"]: row
        for row in HISTORICAL_OVERLAY._TARGET_CANDIDATES}
    for row in historical_candidates:
        ordinal = row["candidate_occurrence_ordinal"]
        expected = expected_candidates[ordinal]
        assert row["survivor_locator"] == expected["survivor_locator"]
        assert row["survivor_identity_result_id"] == expected[
            "survivor_identity_result_id"]
        assert row["occurrence_canonical_sha256"] == (
            HISTORICAL_OVERLAY._CANDIDATE_OCCURRENCE_HASHES[ordinal])
        assert row["semantic_subject_id"] == (
            HISTORICAL_OVERLAY._TARGET_SP2_ID)

    historical_overrides = historical_overlay_body["sparse_pair_overrides"]
    assert [(row["candidate_occurrence_ordinal"],
             row["reference_occurrence_ordinal"], row["source_id"])
            for row in historical_overrides] == [
        (3, 2928, "gannon_hoehn"),
        (3, 3458, "kac"),
        (8, 2928, "gannon_hoehn"),
        (8, 3458, "kac"),
    ]
    assert all(row["overlay_disposition"] ==
               "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"
               for row in historical_overrides)
    assert all(row["common_mode_group"] ==
               HISTORICAL_OVERLAY._COMMON_MODE_GROUP
               for row in historical_overrides)
    level_two_receipts = {
        row["source_occurrence"]["occurrence_ordinal"]: row
        for row in levels_receipts if row["level"] == 2}
    for row in historical_overrides:
        reference_ordinal = row["reference_occurrence_ordinal"]
        receipt = level_two_receipts[reference_ordinal]
        binding = row["theorem_receipt"]
        assert binding["receipt_ordinal"] == receipt["receipt_ordinal"]
        assert binding["canonical_sha256"] == (
            _PRODUCTION_HISTORICAL_OVERLAY_SHA256(
                _PRODUCTION_CI_CANONICAL_BYTES(receipt)))
        assert binding["approved_decision_id"] == receipt[
            "approved_decision_id"]
        assert binding["approved_theorem_binding_sha256"] == receipt[
            "approved_theorem_binding_sha256"]
    assert historical_overlay_body["sparse_pair_override_count"] == 4
    assert historical_overlay_body[
        "independent_scientific_corroboration_count"] == 0
    historical_base_counts = historical_overlay_body[
        "base_disposition_occurrence_pair_counts"]
    historical_overlay_counts = historical_overlay_body[
        "overlay_disposition_occurrence_pair_counts"]
    assert historical_base_counts == HISTORICAL_OVERLAY._BASE_COUNTS
    assert historical_overlay_counts == HISTORICAL_OVERLAY._OVERLAY_COUNTS
    assert historical_base_counts[
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 1240
    assert historical_overlay_counts[
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 1238
    assert historical_base_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] == 13206
    assert historical_overlay_counts[
        "UNRESOLVED_KAC_REFERENCE_ROLE"] == 13204
    assert historical_overlay_counts[
        "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"] == 4
    assert historical_overlay_body["cartesian_occurrence_pair_count"] == 119288
    assert historical_overlay_body["unmodified_occurrence_pair_count"] == (
        119284)
    assert sum(historical_overlay_counts.values()) == 119288
    historical_folds = historical_overlay_body[
        "candidate_occurrence_three_database_folds"]
    assert [row["candidate_occurrence_ordinal"]
            for row in historical_folds] == [3, 8]
    assert all(
        row["anyonwiki"] ==
            "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY" and
        row["gannon_hoehn"] ==
            "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM" and
        row["kac"] ==
            "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM" and
        row["three_database_unmatched"] is False
        for row in historical_folds)
    assert historical_overlay_body["execution_topology"] == {
        "base_action_dossier_exact_read_count": 1,
        "candidate_result_exact_read_count": 1,
        "reference_scope_overlay_exact_read_count": 1,
        "sealed_theorem_execution_validation_count": 1,
        "sealed_theorem_causal_parent_replay_count": 1,
        "historical_action_dossier_structural_validation_count": 1,
        "historical_action_executor_execution_count": 0,
        "historical_action_full_durable_replay_count": 0,
        "complete_n_fibre_replay_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
        "candidate_sp2_algebra_execution_count": 0,
        "expanded_cartesian_pairs_materialized": False,
        "telemetry_verdict_authority": False,
    }
    assert historical_overlay_body["claim_boundaries"] == {
        "match_equivalence_notion": (
            "braided fusion category equivalence under "
            "equivalence@v1-joint-fr-gauge@2"),
        "candidate_selected_by_rank_or_n": False,
        "reference_selected_by_handwritten_ordinal": False,
        "two_source_occurrences_are_common_mode": True,
        "ribbon_or_umtc_match_claimed": False,
        "three_database_unmatched_for_target_occurrences": False,
        "other_candidate_occurrences_disposed": False,
        "novelty_or_admission_side_effect": False,
        "theorem_validation_replays_its_scope_and_a1_parents": True,
    }

    elapsed = time.monotonic() - started
    print(
        "solver_verifier_causal_symmetry_a1_independent_c7_integration_test: "
        "real levels 1--4 exact C6 receipts fed eight complete independent "
        "relabel/gauge C7 replays; four SP2 identities, all six rank-obstructed "
        "pairs, the unique level-one full-category cross-path intersection, "
        "source/component/runtime/inventory mutation denials, poisoned "
        "construction/C4/C5/C6 algebra; the same real C7 capability then "
        "produced four lane-neutral R roots, eight F/R memberships, and 20 "
        "generated artifacts with level-one-only cross-path support, then "
        "joined the exact positive-chiral level-one endpoint to the two "
        "common-mode A1_1/kmA1_1 source occurrences in one sealed "
        "braided-only theorem-match capability while the serialized result "
        "remained a nonauthoritative control, then content-bound the frozen "
        "rank-2 candidate occurrence 3 and its exact action dossier/scope to "
        "those two theorem receipts in one sealed sparse overlay, preserving "
        "all 34,632 occurrence pairs with two exact matches and no candidate "
        "fibre/C4/C5/Julia-SP2 replay while THREE_DATABASE_UNMATCHED was "
        "false; that same handoff then produced the sealed levels-2--4 "
        "theorem capability and content-bound historical rank-3 occurrences "
        "3 and 8 to GHY 2928 and Kac 3458 in four common-mode braided exact "
        "matches, preserving all 119,288 occurrence pairs with 119,284 "
        "unmodified and both target THREE_DATABASE_UNMATCHED folds false; "
        "the historical action executor, durable validator, complete-N "
        "fibre, and survivor-identity/SP2 algebra entrypoints remained "
        "unentered; "
        "post-C7 algebra, quotient, own-canon reference, admission, release, "
        "and writer entrypoints were forbidden and all unrelated downstream "
        "authority ceilings remained false; passed in %.2fs; stages=%s" % (
            elapsed,
            ",".join("%s=%.2f" % item for item in stages.items())))


_PRODUCTION_MAIN_CORE = _main_core


def _make_public_main(core, guard):
    def public(argv=None):
        if (
                main is not public or
                _PRODUCTION_PUBLIC_MAIN is not public or
                _main_core is not core or
                _PRODUCTION_MAIN_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise ConnectedC7OverlayIntegrationRejected(
                "connected integration public main binding changed")
        guard()
        return core(argv)
    return public


main = _make_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_GUARD)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
