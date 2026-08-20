#!/usr/bin/env python3
"""Focused controls for causal A1 primary qualification stages 1--2."""

import copy
import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_causal_symmetry_a1_construction_membership as SOURCE
import solver_verifier_causal_symmetry_a1_construction_membership_test as FIXTURE
import solver_verifier_causal_symmetry_a1_package as PACKAGE
import solver_verifier_causal_symmetry_a1_primary_qualification as QUALIFY
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILY_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")
CROSSPATH_RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
LEVELS = (1, 2, 3, 4)
EXPECTED_PHYSICAL_COUNTS = (
    (4, 1, 1), (10, 14, 5), (20, 71, 13), (35, 238, 26))
EXPECTED_LOGICAL_COUNTS = (
    (8, 8, 4), (27, 36, 10), (64, 120, 20), (125, 329, 35))
_VALID_RUNTIME_BODY = None


def _exact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


FAMILY_REPLAY = _exact(os.path.join(FAMILY_RELEASE, "family_replay.json"))
SPINE_BY_LEVEL = {
    row["level"]: row["ordinary_spine_integration"]
    for row in FAMILY_REPLAY["family_replay"]["members"]
}


def _reject(action, label, expected=(TypeError, ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("primary qualification accepted " + label)


def _reference(artifact_id, schema, raw, media_type="application/json"):
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _fake_runtime(kind):
    if _VALID_RUNTIME_BODY is None:
        raise AssertionError("valid focused runtime fixture was not initialized")
    context = {
        "f": "single_closed_presentation_primary_process",
        "r": "braided_child_from_fusion_parent_process",
    }.get(kind, kind)
    document = {
        "schema": QUALIFY.RUNTIME.SCHEMA,
        "attestation_id": "",
        "observation_context": context,
        "body": copy.deepcopy(_VALID_RUNTIME_BODY),
    }
    document["attestation_id"] = QUALIFY.RUNTIME._attestation_id(
        context, document["body"])
    raw = CI.canonical_bytes(document)
    return document, raw, _reference(
        document["attestation_id"], QUALIFY.RUNTIME.SCHEMA, raw)


def _fake_execution(subject, subject_raw, *, braided, parent=None):
    kind = "r" if braided else "f"
    _runtime, runtime_raw, runtime_reference = _fake_runtime(kind)
    (
        _implementation, implementation_raw, implementation_reference,
        component_closure, component_sources,
    ) = QUALIFY.LOCAL._implementation_snapshot()
    if braided:
        parent_evidence = QUALIFY.LOCAL.validate_execution(parent)
        parent_receipt = parent.receipt
        kernel = {
            "schema": QUALIFY.LOCAL.R_KERNEL_SCHEMA,
            "scope": QUALIFY.LOCAL.R_KERNEL_SCOPE,
            "parent_nf_binding": QUALIFY.LOCAL._byte_binding(
                parent_evidence["subject_raw"]),
            "child_nfr_binding": QUALIFY.LOCAL._byte_binding(subject_raw),
            "parent_receipt_binding": QUALIFY.LOCAL._byte_binding(
                parent_evidence["receipt_raw"]),
            "parent_f_kernel_binding": QUALIFY.LOCAL._byte_binding(
                parent_evidence["kernel_raw"]),
            "runtime_binding": QUALIFY.LOCAL._byte_binding(runtime_raw),
            "implementation_binding": QUALIFY.LOCAL._byte_binding(
                implementation_raw),
            "indexing": "scalar@v1",
            "contract": {"outcome": "PROVED", "detail": "focused exact"},
            "parent_binding": {
                "outcome": "PROVED", "detail": "focused exact"},
            "braided": {"outcome": "PROVED", "detail": "focused exact"},
            "outcome": "PROVED",
            "detail": "focused exact braided child",
            "parent_fusion_receipt_consumed": True,
            "parent_fusion_kernel_consumed": True,
            "fusion_validity_recomputed": False,
            "pentagon_replayed": False,
            "braided_child_predicate_evaluated": True,
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "heuristic_pruning_used": False,
            "solution_family_exhaustion_computed": False,
            "equivalence_computed": False,
            "global_quotient_computed": False,
            "category_identity_computed": False,
            "writer_invoked": False,
        }
        QUALIFY.LOCAL.validate_braided_kernel(
            kernel,
            parent_reference=parent_evidence["subject_reference"],
            parent_raw=parent_evidence["subject_raw"],
            child_reference=subject,
            child_raw=subject_raw,
            parent_receipt_reference=parent_evidence["receipt_reference"],
            parent_receipt_raw=parent_evidence["receipt_raw"],
            parent_kernel_reference=parent_evidence["kernel_reference"],
            parent_kernel_raw=parent_evidence["kernel_raw"],
            runtime_reference=runtime_reference,
            runtime_raw=runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw)
        kernel_reference, kernel_raw = QUALIFY.LOCAL._kernel_reference(
            kernel, QUALIFY.LOCAL.R_KERNEL_SCHEMA,
            "test-primary-qualification-kernel-r-sha256-")
        plan = [copy.deepcopy(row) for row in QUALIFY._BRAIDED_PREDICATE_PLAN]
        parent_reference = CONTRACT.document_reference(parent_receipt)
        contract_evidence = sorted(
            [
                subject, parent_receipt["body"]["subject"],
                parent_reference, parent_evidence["kernel_reference"],
                runtime_reference, implementation_reference, kernel_reference,
            ],
            key=lambda reference: reference["artifact_id"])
        trace = [
            {
                "predicate_id": "parent_receipt_contract",
                "outcome": "PROVED",
                "evidence_artifacts": contract_evidence,
            },
            {
                "predicate_id": "parent_nf_binding",
                "outcome": "PROVED",
                "evidence_artifacts": [kernel_reference],
            },
            {
                "predicate_id": "braided_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [kernel_reference],
            },
        ]
        receipt = CONTRACT.build_dependent_object_receipt(
            subject=subject,
            proposition_profile="braided-fusion-category-validity@v1",
            verification_route_profile=
                QUALIFY.LOCAL.R_VERIFICATION_ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=[parent_receipt["receipt_id"]],
            predicate_plan=plan, execution_trace=trace,
            outcome="PROVED", fresh_process=True)
        artifacts = {
            artifact_id: parent.artifact_bytes(artifact_id)
            for artifact_id in parent.artifact_ids}
    else:
        kernel = {
            "schema": QUALIFY.LOCAL.F_KERNEL_SCHEMA,
            "scope": QUALIFY.LOCAL.F_KERNEL_SCOPE,
            "subject_binding": QUALIFY.LOCAL._byte_binding(subject_raw),
            "runtime_binding": QUALIFY.LOCAL._byte_binding(runtime_raw),
            "implementation_binding": QUALIFY.LOCAL._byte_binding(
                implementation_raw),
            "indexing": "scalar@v1",
            "contract": {"outcome": "PROVED", "detail": "focused exact"},
            "fusion": {"outcome": "PROVED", "detail": "focused exact"},
            "outcome": "PROVED",
            "detail": "focused exact fusion object",
            "fusion_predicate_evaluated": True,
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "heuristic_pruning_used": False,
            "solution_family_exhaustion_computed": False,
            "equivalence_computed": False,
            "global_quotient_computed": False,
            "category_identity_computed": False,
            "writer_invoked": False,
        }
        QUALIFY.LOCAL.validate_fusion_kernel(
            kernel,
            subject_reference=subject,
            subject_raw=subject_raw,
            runtime_reference=runtime_reference,
            runtime_raw=runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw)
        kernel_reference, kernel_raw = QUALIFY.LOCAL._kernel_reference(
            kernel, QUALIFY.LOCAL.F_KERNEL_SCHEMA,
            "test-primary-qualification-kernel-f-sha256-")
        plan = [copy.deepcopy(row) for row in QUALIFY._FUSION_PREDICATE_PLAN]
        trace = [
            {
                "predicate_id": "contract",
                "outcome": "PROVED",
                "evidence_artifacts": sorted(
                    [
                        subject, runtime_reference,
                        implementation_reference, kernel_reference,
                    ],
                    key=lambda reference: reference["artifact_id"]),
            },
            {
                "predicate_id": "fusion_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [kernel_reference],
            },
        ]
        receipt = CONTRACT.build_primary_object_receipt(
            subject=subject,
            proposition_profile="fusion-category-validity@v1",
            verification_route_profile=
                QUALIFY.LOCAL.F_VERIFICATION_ROUTE_PROFILE,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            predicate_plan=plan, execution_trace=trace, outcome="PROVED")
        artifacts = {}
    artifacts.update({
        subject["artifact_id"]: subject_raw,
        runtime_reference["artifact_id"]: runtime_raw,
        implementation_reference["artifact_id"]: implementation_raw,
        kernel_reference["artifact_id"]: kernel_raw,
    })
    for row in _implementation["body"]["components"]:
        artifacts[row["artifact"]["artifact_id"]] = component_sources[
            row["logical_name"]]
    receipt_raw = CI.canonical_bytes(receipt)
    artifacts[receipt["receipt_id"]] = receipt_raw
    execution = QUALIFY.LOCAL.SymmetryPrimaryLocalValidityExecution(
        "R" if braided else "F", receipt_raw, artifacts,
        _token=QUALIFY.LOCAL._CAPABILITY_TOKEN)
    QUALIFY.LOCAL.validate_execution(execution)
    return execution


def _build_source(environment):
    generated = []
    replayed = []

    def generate(level, *, environment=None, launch_observer=None):
        assert callable(launch_observer)
        launch_observer()
        generated.append(level)
        return copy.deepcopy(FIXTURE._primary(level))

    def replay(artifacts, rejected=None, *, environment=None):
        assert len(artifacts) == 1 and rejected is None
        candidate = artifacts[0][
            "construction_replay_identity"]["payload"]["candidate"]
        level = candidate["coordinates"]["level"]
        spec = candidate["spec"]
        replayed.append(level)
        return {
            "schema": SOURCE.A1.INDEPENDENT_SCHEMA,
            "construction_ruleset": SOURCE.A1.RULESET,
            "admission_grade": SOURCE.A1.ADMISSION_GRADE,
            "replayed_levels": [level],
            "F_key_counts": [len(spec["F"])],
            "R_key_counts": [len(spec["R"])],
            "modular_classes": ["MTC_pseudounitary"],
            "formula_reconstruction_passed": True,
            "pentagon_passed": True,
            "both_hexagons_passed": True,
            "fresh_general_verifier_replay_passed": True,
        }

    ADAPTER.A1.generate_primary = generate
    SOURCE.A1.independent_replay = replay
    with tempfile.TemporaryDirectory() as temporary:
        attempts = [
            ATTEMPT.supervise_a1_member(
                level, base_directory=temporary,
                attempt_nonce="a1-primary-qualification-level-%d" % level,
                invocation_ordinal=level, environment=environment)
            for level in LEVELS]
        package, assignments = PACKAGE.build_levels_1_4_package(
            attempts, family_release_directory=FAMILY_RELEASE,
            crosspath_release_directory=CROSSPATH_RELEASE)
        PACKAGE.publish_package(package, assignments, temporary)
        resolved = PACKAGE.load_package(temporary, package["package_id"])
        execution = SOURCE.execute_construction_membership(
            resolved, environment=environment)
    assert generated == list(LEVELS)
    assert replayed == list(LEVELS)
    return execution


def main():
    global _VALID_RUNTIME_BODY
    originals = {
        "generate": ADAPTER.A1.generate_primary,
        "source_replay": SOURCE.A1.independent_replay,
        "source_observe": SOURCE.RUNTIME.observe,
        "qualify_observe": QUALIFY.RUNTIME.observe,
        "julia_runtime": QUALIFY.A1._julia_runtime,
        "fusion": QUALIFY.LOCAL.execute_fusion_parent,
        "child": QUALIFY.LOCAL.execute_braided_child,
        "spine": QUALIFY._ordinary_spine_integration_bound,
    }
    runtime_fixture = originals["qualify_observe"](
        QUALIFY._runtime_environment(dict(os.environ)),
        observation_context="candidate_equivalence_fresh_replay_process",
        operational_timeout_seconds=None, repo=REPO)
    _VALID_RUNTIME_BODY = copy.deepcopy(runtime_fixture["body"])
    poison = {
        "AUTOTQFT_EXTERNAL_DB_ROOT": "/poison/external-root",
        "ANYONWIKI_DIR": "/poison/anyonwiki",
        "GANNONHOEHN_DIR": "/poison/ghy",
        "KAC_ARCHIVE": "/poison/kac-archive",
        "KAC_BIN": "/poison/kac-bin",
        "KAC_SOURCE_CAPTURE": "/poison/kac-source",
        "KAC_VALIDATION_DERIVED": "/poison/kac-derived",
        "KB_DIR": "/poison/prior-product",
    }
    environment = dict(os.environ)
    environment.update(poison)
    observations = []
    fusion_subjects = []
    child_subjects = []
    spine_levels = []

    def julia_runtime():
        return "/test-only/julia", os.path.join(REPO, "prototype", "jl")

    def observe(environment, *, observation_context,
                operational_timeout_seconds, repo):
        assert observation_context in {
            "first_positive_fresh_replay_process",
            "candidate_equivalence_fresh_replay_process",
        }
        assert operational_timeout_seconds is None and repo == REPO
        assert all(name not in environment for name in poison)
        observations.append(observation_context)
        document, _raw, _reference = _fake_runtime(observation_context)
        document["observation_context"] = observation_context
        return document

    def fusion_execute(subject, raw, *, environment=None):
        assert all(name not in environment for name in poison)
        spec = CI.loads_exact_json(raw.decode("utf-8"))
        assert spec["R"] == {}
        fusion_subjects.append(subject["artifact_id"])
        return _fake_execution(subject, raw, braided=False)

    def child_execute(parent, subject, raw, *, environment=None):
        assert all(name not in environment for name in poison)
        child_subjects.append(subject["artifact_id"])
        return _fake_execution(
            subject, raw, braided=True, parent=parent)

    def spine(
            spec, implementation_sources, local_validity_dependency, *,
            environment=None):
        assert all(name not in environment for name in poison)
        assert (
            "prototype/jl/symmetry_a1_primary_sp2_bound.jl" in
            implementation_sources)
        level = len(spec["labels"]) - 1
        spine_levels.append(level)
        legacy = SPINE_BY_LEVEL[level]
        result = {
            field: copy.deepcopy(legacy[field])
            for field in (
                "fusion_equivalence_ruleset",
                "braided_equivalence_ruleset",
                "canonical_f_orbit_signature",
                "canonical_joint_fr_orbit_signature",
                "f_spine_identity", "r_spine_identity")
        }
        raw = CI.canonical_bytes(spec)
        result.update({
            "schema": QUALIFY.PRIMARY_SP2_SCHEMA,
            "subject_binding": {
                "artifact_schema": ADAPTER.BRAIDED_PRESENTATION_PROFILE,
                "byte_count": len(raw),
                "sha256": QUALIFY._sha256(raw),
            },
            "local_validity_dependency": copy.deepcopy(
                local_validity_dependency),
            "identity_computation_only": True,
            "fusion_validity_recomputed": False,
            "braided_validity_recomputed": False,
            "pentagon_replayed": False,
            "hexagon_replayed": False,
            "category_identity_authority": False,
            "independent_c7_authority": False,
            "release_authority": False,
        })
        return result

    QUALIFY.A1._julia_runtime = julia_runtime
    SOURCE.RUNTIME.observe = observe
    QUALIFY.RUNTIME.observe = observe
    try:
        source_execution = _build_source(environment)
        QUALIFY.LOCAL.execute_fusion_parent = fusion_execute
        QUALIFY.LOCAL.execute_braided_child = child_execute
        QUALIFY._ordinary_spine_integration_bound = spine
        execution = QUALIFY.execute_primary_qualification(
            source_execution, environment=environment)
        result = execution.result
        body = result["body"]
        assert body["levels"] == list(LEVELS)
        assert body["ranks"] == [2, 3, 4, 5]
        assert body["member_count"] == 4
        assert fusion_subjects == [
            row["body"]["fusion_projection"]["artifact_id"]
            for row in (
                QUALIFY.validate_qualification(CI.loads_exact_json(
                    execution.artifact_bytes(member["qualification"][
                        "artifact_id"]).decode("utf-8")))
                for member in body["members"])]
        assert child_subjects == [
            row["physical_presentation"]["artifact_id"]
            for row in body["members"]]
        assert spine_levels == list(LEVELS)
        assert len({row["based_ring_identity"]["artifact_id"]
                    for row in body["members"]}) == 4
        assert len({row["primary_f_sp2_identity"]["artifact_id"]
                    for row in body["members"]}) == 4
        assert len({row["primary_r_sp2_identity"]["artifact_id"]
                    for row in body["members"]}) == 4
        assert all(body[field] is True for field in QUALIFY._TRUE_FIELDS)
        assert all(body[field] is False for field in QUALIFY._FALSE_FIELDS)

        f_kernel_ids = []
        r_kernel_ids = []
        for index, row in enumerate(body["members"]):
            qualification = QUALIFY.validate_qualification(
                CI.loads_exact_json(execution.artifact_bytes(
                    row["qualification"]["artifact_id"]).decode("utf-8")))
            qbody = qualification["body"]
            transport = QUALIFY.validate_transport(CI.loads_exact_json(
                execution.artifact_bytes(qbody["logical_transport"][
                    "artifact_id"]).decode("utf-8")))
            counts = transport["body"]["coordinate_counts"]
            assert tuple(counts[key] for key in (
                "physical_n_nonzero_rows",
                "physical_f_nonunit_coordinates",
                "physical_r_nonunit_coordinates")) == (
                    EXPECTED_PHYSICAL_COUNTS[index])
            assert tuple(counts[key] for key in (
                "logical_n_dense_coordinates",
                "logical_f_all_admissible_coordinates",
                "logical_r_all_admissible_coordinates")) == (
                    EXPECTED_LOGICAL_COUNTS[index])
            f_receipt = CONTRACT.loads_exact_document(
                execution.artifact_bytes(row[
                    "primary_fusion_validity_receipt"]["artifact_id"]))
            r_receipt = CONTRACT.loads_exact_document(
                execution.artifact_bytes(row[
                    "primary_braided_validity_receipt"]["artifact_id"]))
            assert f_receipt["body"]["verifier_role"] == "primary_exact"
            assert r_receipt["body"]["verifier_role"] == "dependent_exact"
            assert r_receipt["body"]["parent_receipt_ids"] == [
                f_receipt["receipt_id"]]
            f_kernel_ids.append(QUALIFY.LOCAL._one_typed_kernel_reference(
                f_receipt, QUALIFY.LOCAL.F_KERNEL_SCHEMA)["artifact_id"])
            r_kernel_ids.append(QUALIFY.LOCAL._one_typed_kernel_reference(
                r_receipt, QUALIFY.LOCAL.R_KERNEL_SCHEMA)["artifact_id"])
            assert qbody["primary_sp2_identity_established"] is True
            assert qbody["independent_c6_assurance_established"] is False
            assert qbody["independent_c7_assurance_established"] is False
            assert qbody["category_identity_authority"] is False
        assert len(set(f_kernel_ids)) == 4
        assert len(set(r_kernel_ids)) == 4

        first = body["members"][0]
        f_receipt = CONTRACT.loads_exact_document(execution.artifact_bytes(
            first["primary_fusion_validity_receipt"]["artifact_id"]))
        r_receipt = CONTRACT.loads_exact_document(execution.artifact_bytes(
            first["primary_braided_validity_receipt"]["artifact_id"]))

        # A generic dependent receipt is insufficient: this layer requires
        # the exact parent-NF predicate rather than trusting a route label.
        omitted_parent_plan = [
            copy.deepcopy(QUALIFY._BRAIDED_PREDICATE_PLAN[0]),
            {
                "predicate_id": "braided_coherence",
                "cost_class": "C5_child_profile",
                "depends_on": ["parent_receipt_contract"],
                "proposition":
                    "exact-braided-fusion-category-child-validity@v1",
            },
        ]
        omitted_parent_trace = [
            {
                "predicate_id": row["predicate_id"],
                "outcome": "PROVED",
                "evidence_artifacts": copy.deepcopy(
                    r_receipt["body"]["execution_trace"][
                        0 if index == 0 else 2]["evidence_artifacts"]),
            }
            for index, row in enumerate(omitted_parent_plan)
        ]
        omitted_parent_receipt = CONTRACT.build_dependent_object_receipt(
            subject=r_receipt["body"]["subject"],
            proposition_profile=r_receipt["body"]["proposition_profile"],
            verification_route_profile=r_receipt["body"][
                "verification_route_profile"],
            runtime_contract=r_receipt["body"]["runtime_contract"],
            implementation=r_receipt["body"]["implementation"],
            component_closure=r_receipt["body"]["component_closure"],
            parent_receipt_ids=[f_receipt["receipt_id"]],
            predicate_plan=omitted_parent_plan,
            execution_trace=omitted_parent_trace, outcome="PROVED",
            fresh_process=True)
        _reject(
            lambda: QUALIFY._validate_positive_receipt(
                omitted_parent_receipt,
                first["physical_presentation"], braided=True,
                parent_id=f_receipt["receipt_id"]),
            "a dependent receipt omitting parent_nf_binding")

        complete_store = {
            artifact_id: execution.artifact_bytes(artifact_id)
            for artifact_id in execution.artifact_ids}

        second = body["members"][1]
        second_qualification = QUALIFY.validate_qualification(
            CI.loads_exact_json(execution.artifact_bytes(
                second["qualification"]["artifact_id"]).decode("utf-8")))
        second_nf = second_qualification["body"]["fusion_projection"]
        second_f_receipt = CONTRACT.loads_exact_document(
            execution.artifact_bytes(second[
                "primary_fusion_validity_receipt"]["artifact_id"]))
        second_r_receipt = CONTRACT.loads_exact_document(
            execution.artifact_bytes(second[
                "primary_braided_validity_receipt"]["artifact_id"]))
        first_f_kernel_reference = QUALIFY.LOCAL._one_typed_kernel_reference(
            f_receipt, QUALIFY.LOCAL.F_KERNEL_SCHEMA)
        first_r_kernel_reference = QUALIFY.LOCAL._one_typed_kernel_reference(
            r_receipt, QUALIFY.LOCAL.R_KERNEL_SCHEMA)
        second_f_kernel_reference = QUALIFY.LOCAL._one_typed_kernel_reference(
            second_f_receipt, QUALIFY.LOCAL.F_KERNEL_SCHEMA)
        swapped_f_receipt = CONTRACT.build_primary_object_receipt(
            subject=second_nf,
            proposition_profile=second_f_receipt["body"][
                "proposition_profile"],
            verification_route_profile=second_f_receipt["body"][
                "verification_route_profile"],
            runtime_contract=second_f_receipt["body"]["runtime_contract"],
            implementation=second_f_receipt["body"]["implementation"],
            component_closure=second_f_receipt["body"]["component_closure"],
            predicate_plan=second_f_receipt["body"]["predicate_plan"],
            execution_trace=[
                {
                    "predicate_id": "contract",
                    "outcome": "PROVED",
                    "evidence_artifacts": sorted(
                        [
                            second_nf,
                            second_f_receipt["body"]["runtime_contract"],
                            second_f_receipt["body"]["implementation"],
                            first_f_kernel_reference,
                        ],
                        key=lambda reference: reference["artifact_id"]),
                },
                {
                    "predicate_id": "fusion_coherence",
                    "outcome": "PROVED",
                    "evidence_artifacts": [first_f_kernel_reference],
                },
            ],
            outcome="PROVED")
        CONTRACT.validate_verification_receipt(swapped_f_receipt)
        _reject(
            lambda: QUALIFY._validate_receipt_evidence_closure(
                complete_store, swapped_f_receipt, second_nf,
                braided=False),
            "a level-1 F kernel reminted for the level-2 NF subject")

        second_parent_reference = CONTRACT.document_reference(
            second_f_receipt)
        swapped_r_receipt = CONTRACT.build_dependent_object_receipt(
            subject=second["physical_presentation"],
            proposition_profile=second_r_receipt["body"][
                "proposition_profile"],
            verification_route_profile=second_r_receipt["body"][
                "verification_route_profile"],
            runtime_contract=second_r_receipt["body"]["runtime_contract"],
            implementation=second_r_receipt["body"]["implementation"],
            component_closure=second_r_receipt["body"]["component_closure"],
            parent_receipt_ids=[second_f_receipt["receipt_id"]],
            predicate_plan=second_r_receipt["body"]["predicate_plan"],
            execution_trace=[
                {
                    "predicate_id": "parent_receipt_contract",
                    "outcome": "PROVED",
                    "evidence_artifacts": sorted(
                        [
                            second_nf, second["physical_presentation"],
                            second_parent_reference,
                            second_f_kernel_reference,
                            second_r_receipt["body"]["runtime_contract"],
                            second_r_receipt["body"]["implementation"],
                            first_r_kernel_reference,
                        ],
                        key=lambda reference: reference["artifact_id"]),
                },
                {
                    "predicate_id": "parent_nf_binding",
                    "outcome": "PROVED",
                    "evidence_artifacts": [first_r_kernel_reference],
                },
                {
                    "predicate_id": "braided_coherence",
                    "outcome": "PROVED",
                    "evidence_artifacts": [first_r_kernel_reference],
                },
            ],
            outcome="PROVED", fresh_process=True)
        CONTRACT.validate_verification_receipt(swapped_r_receipt)
        _reject(
            lambda: QUALIFY._validate_receipt_evidence_closure(
                complete_store, swapped_r_receipt,
                second["physical_presentation"], braided=True,
                parent_receipt=second_f_receipt),
            "a level-1 R kernel reminted for the level-2 parent and child")

        first_qualification = CI.loads_exact_json(execution.artifact_bytes(
            first["qualification"]["artifact_id"]).decode("utf-8"))
        first_sp2 = CI.loads_exact_json(execution.artifact_bytes(
            first_qualification["body"]["primary_sp2_integration"][
                "artifact_id"]).decode("utf-8"))
        first_spec = CI.loads_exact_json(execution.artifact_bytes(
            first["physical_presentation"]["artifact_id"]).decode("utf-8"))
        first_ring = CI.loads_exact_json(execution.artifact_bytes(
            first["based_ring_identity"]["artifact_id"]).decode("utf-8"))
        wrong_sp2_binding = copy.deepcopy(first_sp2)
        wrong_sp2_binding["subject_binding"]["sha256"] = "0" * 64
        first_dependency = first_sp2["local_validity_dependency"]
        _reject(
            lambda: QUALIFY._validate_primary_sp2(
                wrong_sp2_binding, first_spec, first_ring, first_dependency),
            "an SP2 result assigned to different subject bytes")
        replayed_pentagon = copy.deepcopy(first_sp2)
        replayed_pentagon["pentagon_replayed"] = True
        _reject(
            lambda: QUALIFY._validate_primary_sp2(
                replayed_pentagon, first_spec, first_ring,
                first_dependency),
            "an SP2 stage that changed into a duplicate pentagon replay")
        swapped_dependency = copy.deepcopy(first_dependency)
        swapped_dependency["braided_validity_receipt"] = copy.deepcopy(
            first_dependency["fusion_validity_receipt"])
        _reject(
            lambda: QUALIFY._validate_primary_sp2(
                first_sp2, first_spec, first_ring, swapped_dependency),
            "an SP2 identity reassigned to another local-validity dependency")

        f_implementation = CI.loads_exact_json(execution.artifact_bytes(
            f_receipt["body"]["implementation"]["artifact_id"]).decode(
                "utf-8"))
        _reject(
            lambda: QUALIFY._validate_component_rows(
                complete_store,
                f_implementation["body"]["components"][:-1],
                "incomplete focused subject-bound implementation",
                expected_names=QUALIFY.LOCAL._COMPONENT_FILES),
            "an implementation omitting one selected component")

        source_result = CI.loads_exact_json(execution.artifact_bytes(body[
            "source_construction_membership_result"]["artifact_id"]).decode(
                "utf-8"))
        package = CI.loads_exact_json(execution.artifact_bytes(
            body["source_package"]["artifact_id"]).decode("utf-8"))
        source_row = source_result["body"]["members"][0]
        source_membership = CI.loads_exact_json(execution.artifact_bytes(
            source_row["construction_membership"]["artifact_id"]).decode(
                "utf-8"))
        crossed_membership = copy.deepcopy(source_membership["body"])
        crossed_membership["proposal_origins"] = copy.deepcopy(
            package["body"]["members"][1]["origin_artifacts"])
        _reject(
            lambda: QUALIFY._validate_package_member_ownership(
                crossed_membership, source_row, package["body"],
                package["body"]["members"][0]),
            "cross-member proposal-origin ownership")

        r_kernel_reference = next(
            reference
            for trace in r_receipt["body"]["execution_trace"]
            for reference in trace["evidence_artifacts"]
            if reference["artifact_schema"] == QUALIFY.LOCAL.R_KERNEL_SCHEMA)
        invalid_kernel = CI.loads_exact_json(complete_store[
            r_kernel_reference["artifact_id"]].decode("utf-8"))
        invalid_kernel["parent_fusion_receipt_consumed"] = False
        invalid_kernel_raw = CI.canonical_bytes(invalid_kernel)
        invalid_kernel_reference = _reference(
            "test-primary-qualification-invalid-r-kernel",
            QUALIFY.LOCAL.R_KERNEL_SCHEMA, invalid_kernel_raw)
        invalid_kernel_trace = copy.deepcopy(
            r_receipt["body"]["execution_trace"])
        for trace in invalid_kernel_trace:
            trace["evidence_artifacts"] = sorted(
                [
                    invalid_kernel_reference
                    if reference == r_kernel_reference else reference
                    for reference in trace["evidence_artifacts"]
                ],
                key=lambda reference: reference["artifact_id"])
        invalid_kernel_receipt = CONTRACT.build_dependent_object_receipt(
            subject=r_receipt["body"]["subject"],
            proposition_profile=r_receipt["body"]["proposition_profile"],
            verification_route_profile=r_receipt["body"][
                "verification_route_profile"],
            runtime_contract=r_receipt["body"]["runtime_contract"],
            implementation=r_receipt["body"]["implementation"],
            component_closure=r_receipt["body"]["component_closure"],
            parent_receipt_ids=[f_receipt["receipt_id"]],
            predicate_plan=r_receipt["body"]["predicate_plan"],
            execution_trace=invalid_kernel_trace, outcome="PROVED",
            fresh_process=True)
        invalid_kernel_store = dict(complete_store)
        invalid_kernel_store[
            invalid_kernel_reference["artifact_id"]] = invalid_kernel_raw
        _reject(
            lambda: QUALIFY._validate_receipt_evidence_closure(
                invalid_kernel_store, invalid_kernel_receipt,
                first["physical_presentation"], braided=True,
                parent_receipt=f_receipt),
            "an exactly referenced but invalid subject-bound R kernel")

        invalid_runtime = {
            "schema": QUALIFY.RUNTIME.SCHEMA,
            "attestation_id": "test-invalid-recorded-runtime",
            "observation_context":
                "single_closed_presentation_primary_process",
            "body": {},
        }
        invalid_runtime_raw = CI.canonical_bytes(invalid_runtime)
        invalid_runtime_reference = _reference(
            invalid_runtime["attestation_id"], QUALIFY.RUNTIME.SCHEMA,
            invalid_runtime_raw)
        invalid_runtime_trace = copy.deepcopy(
            f_receipt["body"]["execution_trace"])
        for trace in invalid_runtime_trace:
            trace["evidence_artifacts"] = sorted(
                [
                    invalid_runtime_reference
                    if reference == f_receipt["body"]["runtime_contract"]
                    else reference
                    for reference in trace["evidence_artifacts"]
                ],
                key=lambda reference: reference["artifact_id"])
        invalid_runtime_receipt = CONTRACT.build_primary_object_receipt(
            subject=f_receipt["body"]["subject"],
            proposition_profile=f_receipt["body"]["proposition_profile"],
            verification_route_profile=f_receipt["body"][
                "verification_route_profile"],
            runtime_contract=invalid_runtime_reference,
            implementation=f_receipt["body"]["implementation"],
            component_closure=f_receipt["body"]["component_closure"],
            predicate_plan=f_receipt["body"]["predicate_plan"],
            execution_trace=invalid_runtime_trace,
            outcome="PROVED")
        invalid_runtime_store = dict(complete_store)
        invalid_runtime_store[
            invalid_runtime_reference["artifact_id"]] = invalid_runtime_raw
        _reject(
            lambda: QUALIFY._validate_receipt_evidence_closure(
                invalid_runtime_store, invalid_runtime_receipt,
                f_receipt["body"]["subject"], braided=False),
            "an exactly referenced but invalid runtime attestation")

        # A missing non-unit coordinate cannot be presented as a lossless
        # complete transport.
        source_first = body["members"][1]["physical_presentation"]
        incomplete = CI.loads_exact_json(execution.artifact_bytes(
            source_first["artifact_id"]).decode("utf-8"))
        incomplete["F"].pop(next(iter(incomplete["F"])))
        _reject(
            lambda: QUALIFY._logical_coordinates(incomplete),
            "a missing F coordinate")

        # The R child is tied to this exact F receipt, not merely to a
        # presentation with matching mathematical values.
        _reject(
            lambda: QUALIFY._validate_positive_receipt(
                r_receipt, first["physical_presentation"], braided=True,
                parent_id="wrong-fusion-parent-receipt"),
            "a wrong F-receipt parent")

        changed = copy.deepcopy(result)
        changed["body"]["members"][0]["level"] = 2
        changed["result_id"] = QUALIFY._content_id(
            QUALIFY.RESULT_PREFIX, QUALIFY.RESULT_TAG, changed["body"])
        _reject(
            lambda: QUALIFY.validate_result(changed),
            "a member assigned to the wrong level")

        runtime_id = body["primary_qualification_runtime"]["artifact_id"]
        missing_runtime = {
            artifact_id: execution.artifact_bytes(artifact_id)
            for artifact_id in execution.artifact_ids
            if artifact_id != runtime_id}
        _reject(
            lambda: QUALIFY.CausalA1PrimaryQualificationExecution(
                result, missing_runtime,
                _factory_token=QUALIFY._EXECUTION_FACTORY_TOKEN),
            "a missing runtime artifact")

        implementation = CI.loads_exact_json(execution.artifact_bytes(
            body["primary_qualification_implementation"][
                "artifact_id"]).decode("utf-8"))
        component_id = implementation["body"]["components"][0][
            "artifact"]["artifact_id"]
        changed_component = {
            artifact_id: execution.artifact_bytes(artifact_id)
            for artifact_id in execution.artifact_ids}
        changed_component[component_id] += b"\nchanged"
        _reject(
            lambda: QUALIFY.CausalA1PrimaryQualificationExecution(
                result, changed_component,
                _factory_token=QUALIFY._EXECUTION_FACTORY_TOKEN),
            "changed implementation-component bytes")

        package_only_artifact = package["body"]["artifact_index"][0][
            "artifact_id"]
        incomplete_source_closure = dict(complete_store)
        incomplete_source_closure.pop(package_only_artifact)
        _reject(
            lambda: QUALIFY.CausalA1PrimaryQualificationExecution(
                result, incomplete_source_closure,
                _factory_token=QUALIFY._EXECUTION_FACTORY_TOKEN),
            "an incomplete upstream source-package closure")

        poison_bytes = [value.encode("utf-8") for value in poison.values()]
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            assert all(value not in raw for value in poison_bytes), artifact_id
    finally:
        ADAPTER.A1.generate_primary = originals["generate"]
        SOURCE.A1.independent_replay = originals["source_replay"]
        SOURCE.RUNTIME.observe = originals["source_observe"]
        QUALIFY.RUNTIME.observe = originals["qualify_observe"]
        QUALIFY.A1._julia_runtime = originals["julia_runtime"]
        QUALIFY.LOCAL.execute_fusion_parent = originals["fusion"]
        QUALIFY.LOCAL.execute_braided_child = originals["child"]
        QUALIFY._ordinary_spine_integration_bound = originals["spine"]

    assert observations == [
        "first_positive_fresh_replay_process",
        "candidate_equivalence_fresh_replay_process",
    ]
    print(
        "solver_verifier_causal_symmetry_a1_primary_qualification_test: "
        "four distinct ranks/based rings, complete typed N/F/R transport, "
        "four distinct subject-bound F/R kernels, cross-level kernel-swap "
        "denials, fresh F plus no-pentagon dependent R, receipt-bound "
        "identity-only SP2 remint, "
        "missing-coordinate/wrong-parent/wrong-level/runtime/component "
        "denials, poisoned-source firewall, and all C6/C7/admission/release/"
        "writer/product authority ceilings passed")


if __name__ == "__main__":
    main()
