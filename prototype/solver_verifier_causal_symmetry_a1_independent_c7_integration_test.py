#!/usr/bin/env python3
"""Real A1 levels 1--4 C7-to-theorem-match integration control."""

import argparse
import os
import tempfile
import time

import atlas_assembly as ASSEMBLY
import canonical_identity as CI
import external_a1_exact_presentation_theorem_match as THEOREM_MATCH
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


def _forbidden_category_algebra(*_args, **_kwargs):
    raise AssertionError(
        "A1 independent C7 attempted to rerun construction/C4/C5/C6 algebra")


def _forbidden_post_c7_stage(*_args, **_kwargs):
    raise AssertionError(
        "A1 lane-neutral handoff entered algebra or a downstream authority "
        "stage after C7")


def _rejects(action, label):
    try:
        action()
    except C7.CausalA1IndependentC7Rejected:
        return
    raise AssertionError("A1 independent C7 accepted " + label)


def _argument_parser():
    parser = argparse.ArgumentParser(description=(
        "run the real A1 levels-1-through-4 independent-C7, lane-neutral "
        "handoff, and braided-only theorem application"))
    environment_scope = os.environ.get(REFERENCE_SCOPE_ENV) or None
    parser.add_argument(
        "--reference-scope", default=environment_scope,
        required=environment_scope is None,
        help=(
            "frozen 3,848-occurrence three-database reference-scope artifact; "
            "defaults to %s" % REFERENCE_SCOPE_ENV))
    return parser


def main(argv=None):
    arguments = _argument_parser().parse_args(argv)
    started = time.monotonic()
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
    environment.pop(REFERENCE_SCOPE_ENV, None)
    environment.update(poison_environment)
    assert REFERENCE_SCOPE_ENV not in environment
    stages = {}
    with tempfile.TemporaryDirectory(
            prefix="autotqft-real-symmetry-a1-independent-c7-") as temporary:
        stage = time.monotonic()
        attempts = [
            ATTEMPT.supervise_a1_member(
                level,
                base_directory=temporary,
                attempt_nonce="real-a1-independent-c7-level-%d" % level,
                invocation_ordinal=level,
                environment=environment)
            for level in LEVELS]
        stages["construction"] = time.monotonic() - stage

        stage = time.monotonic()
        package, assignments = PACKAGE.build_levels_1_4_package(
            attempts,
            family_release_directory=FAMILY_RELEASE,
            crosspath_release_directory=CROSSPATH_RELEASE)
        PACKAGE.publish_package(package, assignments, temporary)
        resolved = PACKAGE.load_package(temporary, package["package_id"])
        construction = SOURCE.execute_construction_membership(
            resolved, environment=environment)
        primary = PRIMARY.execute_primary_qualification(
            construction, environment=environment)
        independent_c6 = INDEPENDENT_C6.execute_independent_c6(
            primary, environment=environment)
        c6 = C6_ASSURANCE.execute_c6_assurance(primary, independent_c6)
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
        original_replay = C7.C7.replay_category_identity
        replay_calls = []

        def counted_replay(logical, subject, *, level, **kwargs):
            replay_calls.append((level, subject["id"]))
            return original_replay(
                logical, subject, level=level, **kwargs)

        try:
            for owner, name in poisoned:
                setattr(owner, name, _forbidden_category_algebra)
            C7.C7.replay_category_identity = counted_replay
            stage = time.monotonic()
            execution = C7.execute_independent_c7(
                c6, environment=environment)
            result = C7.validate_execution(execution)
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
        try:
            for owner, name in post_c7_poisoned:
                setattr(owner, name, _forbidden_post_c7_stage)
            stage = time.monotonic()
            handoff_execution = HANDOFF.compile_verified_category_handoff(
                execution)
            handoff_result = HANDOFF.validate_execution(handoff_execution)
            stages["lane_neutral_handoff"] = time.monotonic() - stage
            stage = time.monotonic()
            theorem_execution = (
                THEOREM_MATCH.apply_exact_presentation_theorem(
                    arguments.reference_scope, handoff_execution, repo=REPO))
            assert THEOREM_MATCH.validate_execution(theorem_execution) is (
                theorem_execution)
            theorem_control = theorem_execution.result
            stages["braided_theorem_match"] = time.monotonic() - stage
        finally:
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
        member = C7.validate_member(C7._loads_canonical(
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
    _rejects(
        lambda: C7._validate_execution_closure(result, changed, source_ids),
        "mutated exact source-C6 bytes")

    changed = dict(artifacts)
    component_id = result["body"]["generated_artifact_index"][0][
        "artifact_id"]
    changed.pop(component_id)
    _rejects(
        lambda: C7._validate_execution_closure(result, changed, source_ids),
        "a missing generated component")

    first_member_ref = result["body"]["members"][0]["member"]
    first_member = C7._loads_canonical(
        artifacts[first_member_ref["artifact_id"]],
        "integration A1 independent C7 first member")
    changed = dict(artifacts)
    runtime_id = first_member["body"]["independent_f_runtime"][
        "artifact_id"]
    changed[runtime_id] = b"{}"
    _rejects(
        lambda: C7._validate_execution_closure(result, changed, source_ids),
        "mutated exact independent-C7 runtime bytes")

    changed = dict(artifacts)
    math_id = first_member["body"]["independent_r_math"]["artifact_id"]
    changed[math_id] = b"{}"
    _rejects(
        lambda: C7._validate_execution_closure(result, changed, source_ids),
        "mutated exact independent-C7 math bytes")

    changed = dict(artifacts)
    changed["a1-independent-c7-unaccounted-artifact"] = b""
    _rejects(
        lambda: C7._validate_execution_closure(result, changed, source_ids),
        "an expanded artifact inventory")

    handoff_body = handoff_result["body"]
    assert handoff_body["source_c7_result"] == C7.result_reference(result)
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
        member = COMMON.validate_member(CI.loads_exact_json(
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
        HANDOFF.result_reference(handoff_result))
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
        "remained a nonauthoritative control; "
        "post-C7 algebra, quotient, own-canon reference, admission, release, "
        "and writer entrypoints were forbidden and all unrelated downstream "
        "authority ceilings remained false; passed in %.2fs; stages=%s" % (
            elapsed,
            ",".join("%s=%.2f" % item for item in stages.items())))


if __name__ == "__main__":
    raise SystemExit(main())
