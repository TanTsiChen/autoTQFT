"""Adversarial and exact-kernel controls for the parent-receipt C7 path."""

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.identity import presentation_pair as EXECUTOR
from autotqft.verification import closed_object as OBJECT


HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("pair-equivalence executor accepted " + label)


def _reference(identity, raw, schema="complete-exact-nfr-presentation@v1"):
    return REFERENCE.build(identity, schema, raw)


def _positive_receipt(subject, suffix, profile, *, route="exact-scalar-closed-object@v1",
                      outcome="PROVED", parent_receipt_ids=None):
    runtime = _reference(
        "runtime-" + suffix, b"runtime:" + suffix.encode("ascii"),
        "runtime-contract@v1")
    implementation = _reference(
        "implementation-" + suffix,
        b"implementation:" + suffix.encode("ascii"),
        "validator-implementation@v1")
    component = _reference(
        "component-" + suffix, b"component:" + suffix.encode("ascii"),
        "validator-component@v1")
    evidence = _reference(
        "evidence-" + suffix, b"evidence:" + suffix.encode("ascii"),
        "exact-predicate-evidence@v1")
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-contract-and-indexing@v1",
        },
        {
            "predicate_id": "based_ring",
            "cost_class": "C1_based_ring",
            "depends_on": ["contract"],
            "proposition": "exact-based-ring-validity@v1",
        },
        {
            "predicate_id": "local_blocks",
            "cost_class": "C3_local_blocks",
            "depends_on": ["based_ring"],
            "proposition": "complete-exact-coordinate-blocks@v1",
        },
        {
            "predicate_id": "pentagon",
            "cost_class": "C4_global_coherence",
            "depends_on": ["local_blocks"],
            "proposition": "exact-pentagon-coherence@v1",
        },
        {
            "predicate_id": "braiding",
            "cost_class": "C5_child_profile",
            "depends_on": ["pentagon"],
            "proposition": "exact-hexagon-coherence@v1",
        },
    ]
    trace = [{
        "predicate_id": item["predicate_id"],
        "outcome": "PROVED",
        "evidence_artifacts": [evidence],
    } for item in plan]
    if outcome != "PROVED":
        trace = [dict(trace[0], outcome=outcome)]
    builder = (RECEIPT.build_primary if parent_receipt_ids is None else
               RECEIPT.build_dependent_object_receipt)
    dependencies = {} if parent_receipt_ids is None else dict(parent_receipt_ids=parent_receipt_ids)
    return builder(
        subject=subject,
        proposition_profile=profile,
        verification_route_profile=route,
        runtime_contract=runtime,
        implementation=implementation,
        component_closure=[component],
        predicate_plan=plan,
        execution_trace=trace,
        outcome=outcome, **dependencies)


def _family(raw_a, raw_b, profile="braided-fusion-category-validity@v1", *,
            prefix="z3", schema="complete-exact-nfr-presentation@v1",
            route="exact-scalar-closed-object@v1"):
    subject_a = _reference(prefix + "-presentation-a", raw_a, schema)
    subject_b = _reference(prefix + "-presentation-b", raw_b, schema)
    receipt_a = _positive_receipt(subject_a, prefix + "-a", profile, route=route)
    receipt_b = _positive_receipt(subject_b, prefix + "-b", profile, route=route)
    resolved = RECEIPT.SuppliedParents(profile, [
        {
            "subject_reference": subject_b,
            "subject_bytes": raw_b,
            "receipt": receipt_b,
        },
        {
            "subject_reference": subject_a,
            "subject_bytes": raw_a,
            "receipt": receipt_a,
        },
    ])
    return resolved.manifest_document(), resolved, (receipt_a, receipt_b)


def supplied_parent_controls():
    """Complete finite membership is a dependency, never C8 exhaustion."""
    profile = "braided-fusion-category-validity@v1"
    raw_a, raw_b = b'{"object":"a"}', b'{"object":"b"}'
    subject_a, subject_b = _reference("parent-a", raw_a), _reference("parent-b", raw_b)
    receipt_a = _positive_receipt(subject_a, "a", profile)
    receipt_b = _positive_receipt(subject_b, "b", profile)
    rows = [dict(subject_reference=subject_b, subject_bytes=raw_b, receipt=receipt_b),
            dict(subject_reference=subject_a, subject_bytes=raw_a, receipt=receipt_a)]
    parents = RECEIPT.SuppliedParents(profile, rows)
    document = parents.manifest_document()
    raw = CI.canonical_bytes(document)
    assert parents.member_ids == ("parent-a", "parent-b")
    assert parents.member_proposition_profile == profile
    assert parents.subject_bytes("parent-a") == raw_a
    assert parents.parent_receipt("parent-a") == receipt_a
    assert parents.manifest_reference() == REFERENCE.build(
        document["manifest_id"], RECEIPT.FAMILY_SCHEMA, raw)
    assert RECEIPT.loads_supplied_parent_manifest(raw) == document
    assert document["body"]["member_set_semantics"] == (
        "exactly_the_supplied_frozen_members_no_solution_domain_claim")
    assert document["body"]["scientific_verdict"] == "NONE"
    for field in ("solution_family_exhaustion_authority", "exact_equivalence_authority",
                  "global_quotient_authority", "category_identity_authority",
                  "admission_authority", "writer_authority", "product_authority"):
        assert document["body"][field] is False
    changed = parents.manifest_document()
    changed["body"]["members"].clear()
    rows[0]["receipt"]["body"]["outcome"] = "UNRESOLVED"
    rows[1]["subject_reference"]["artifact_id"] = "mutated-input"
    assert CI.canonical_bytes(parents.manifest_document()) == raw
    assert parents.parent_receipt("parent-b")["body"]["outcome"] == "PROVED"
    row = dict(subject_reference=document["body"]["members"][0]["subject"],
               subject_bytes=raw_a, receipt=parents.parent_receipt("parent-a"))
    duplicate = _reference("different-id-same-bytes", raw_a)
    for members, label in (
            ([], "empty membership"),
            ([row, row], "repeated subject and receipt"),
            ([row, dict(subject_reference=duplicate, subject_bytes=raw_a,
                        receipt=_positive_receipt(duplicate, "copy", profile))], "byte-identical members"),
            ([dict(row, subject_bytes=raw_b)], "changed subject bytes"),
            ([dict(row, subject_bytes=bytearray(raw_a))], "mutable subject bytes"),
            ([{key:value for key,value in row.items() if key != "receipt"}], "missing parent proof"),
            ([dict(row, ambient="unselected")], "ambient input"),
            ([dict(row, receipt=rows[0]["receipt"])], "non-positive or detached parent"),
            ([dict(row, receipt=_positive_receipt(row["subject_reference"], "unresolved", profile,
                                                outcome="UNRESOLVED"))], "valid unresolved parent"),
            ([dict(row, receipt=parents.parent_receipt("parent-b"))], "positive proof for another subject")):
        rejects(lambda: RECEIPT.SuppliedParents(profile, members), label)
    rejects(lambda: RECEIPT.SuppliedParents("fusion-category-validity@v1", [row]),
            "another parent proposition")
    rejects(lambda: RECEIPT.loads_supplied_parent_manifest(raw + b"\n"), "noncanonical manifest")
    for mutation, label in (
            (lambda body: body.__setitem__("solution_family_exhaustion_authority", True), "C8 authority"),
            (lambda body: body["members"].reverse(), "noncanonical membership"),
            (lambda body: body["members"].append(body["members"][0]), "duplicated membership"),
            (lambda body: body["members"][0].__setitem__("parent_receipt_id",
                         body["members"][1]["parent_receipt_id"]), "wrong receipt binding")):
        changed = copy.deepcopy(document)
        mutation(changed["body"])
        changed["manifest_id"] = RECEIPT._family_id(changed["body"])
        rejects(lambda: RECEIPT.loads_supplied_parent_manifest(CI.canonical_bytes(changed)), label)
    print("supplied_parent_controls: exact one-pass positive parents, complete finite membership, "
          "immutable reads and no C8/equivalence/identity authority passed", flush=True)


def _remint_pair(pair, mutation):
    body = copy.deepcopy(pair["body"])
    mutation(body)
    return {
        "schema": EXECUTOR.PAIR_SCHEMA,
        "canonicalizer": EXECUTOR.PAIR_CANONICALIZER,
        "digest_algorithm": EXECUTOR.PAIR_DIGEST_ALGORITHM,
        "pair_id": EXECUTOR._pair_id(body),
        "body": body,
    }


def exercise_evidence_assembly(execution, resolved):
    """Original exact evidence is ordinary data, not an execution capability."""
    record, artifacts = execution
    assert set(record) == {"pair", "kernel", "runtime"}
    pair = EXECUTOR.loads_exact_presentation_pair(artifacts[record["pair"]["artifact_id"]])
    options = {name: (record[key], artifacts[record[key]["artifact_id"]])
               for name, key in (("kernel_artifact", "kernel"), ("runtime", "runtime"))}
    rebuilt = EXECUTOR.assemble_pair_evidence(resolved, pair, **options)
    assert rebuilt == execution
    expected = [*record.values(), *[ref for member in pair["body"]["members"]
                                   for ref in (member["subject"], member["parent_receipt"])]]
    assert set(artifacts) == {ref["artifact_id"] for ref in expected}
    assert len(artifacts) == 7
    for reference in expected:
        assert REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
            artifacts[reference["artifact_id"]], media_type=reference["media_type"]) == reference
    for field in options:
        damaged = dict(options)
        damaged[field] = (options[field][0], options[field][1] + b" ")
        rejects(lambda: EXECUTOR.assemble_pair_evidence(resolved, pair, **damaged),
                "mismatched " + field + " bytes")
    copied = copy.deepcopy(execution)
    copied[0]["kernel"]["sha256"] = "0" * 64
    assert rebuilt == execution and copied != execution


def pair_contract_controls():
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    original = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "pointed-z3-parent-receipt-control-a"
    second["cat"] = "pointed-z3-parent-receipt-control-b"
    raw_a = CI.canonical_bytes(first)
    raw_b = CI.canonical_bytes(second)
    family, resolved, parents = _family(raw_a, raw_b)

    pair = EXECUTOR.build_exact_presentation_pair(
        resolved, "z3-presentation-b", "z3-presentation-a",
        "braided_fusion_category")
    EXECUTOR.validate_exact_presentation_pair(pair)
    pair_raw = CI.canonical_bytes(pair)
    assert EXECUTOR.loads_exact_presentation_pair(pair_raw) == pair
    assert [
        row["subject"]["artifact_id"]
        for row in pair["body"]["members"]
    ] == ["z3-presentation-a", "z3-presentation-b"]
    assert "frozen_parent_family" not in pair["body"]
    third = copy.deepcopy(original)
    third["cat"] = "pointed-z3-unrelated-parent-control"
    third_raw = CI.canonical_bytes(third)
    third_ref = _reference("z3-presentation-c", third_raw)
    third_receipt = _positive_receipt(third_ref, "z3-c", resolved.member_proposition_profile)
    ambient = RECEIPT.SuppliedParents(resolved.member_proposition_profile,
        [dict(subject_reference=p["body"]["subject"], receipt=p,
              subject_bytes=resolved.subject_bytes(p["body"]["subject"]["artifact_id"]))
         for p in parents] + [dict(subject_reference=third_ref, subject_bytes=third_raw,
                                  receipt=third_receipt)])
    with mock.patch.object(RECEIPT.SuppliedParents, "manifest_document",
            side_effect=AssertionError("C7 read an ambient member denominator")):
        assert EXECUTOR.build_exact_presentation_pair(ambient, "z3-presentation-a",
            "z3-presentation-b", "braided_fusion_category") == pair
    assert pair["body"]["scientific_verdict"] == "NONE"
    for field in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority"):
        assert pair["body"][field] is False

    rejects(
        lambda: EXECUTOR.loads_exact_presentation_pair(pair_raw + b"\n"),
        "noncanonical persisted pair bytes")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            resolved, "z3-presentation-a", "z3-presentation-a",
            "braided_fusion_category"),
        "a self-pair")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            resolved, "z3-presentation-a", "ambient-presentation",
            "braided_fusion_category"),
        "an ambient family member")
    rejects(
        lambda: EXECUTOR.validate_exact_presentation_pair(_remint_pair(
            pair,
            lambda body: body.__setitem__(
                "global_quotient_authority", True))),
        "global quotient authority")
    rejects(
        lambda: EXECUTOR.validate_exact_presentation_pair(_remint_pair(
            pair, lambda body: body["members"].reverse())),
        "noncanonical pair order")

    _fusion_family, fusion_resolved, _fusion_parents = _family(
        raw_a, raw_b, profile="fusion-category-validity@v1")
    rejects(
        lambda: EXECUTOR.build_exact_presentation_pair(
            fusion_resolved, "z3-presentation-a", "z3-presentation-b",
            "braided_fusion_category"),
        "fusion-only parents as braided parents")

    dependent = [_positive_receipt(parent["body"]["subject"], "dependent-" + str(i),
        resolved.member_proposition_profile, parent_receipt_ids=[_fusion_parents[i]["receipt_id"]])
        for i, parent in enumerate(parents)]
    for selected in (dependent, [parents[0], dependent[1]]):
        members = [dict(subject_reference=p["body"]["subject"], receipt=p,
            subject_bytes=resolved.subject_bytes(p["body"]["subject"]["artifact_id"]))
            for p in selected]
        scoped = RECEIPT.SuppliedParents(resolved.member_proposition_profile, members)
        scoped_pair = EXECUTOR.build_exact_presentation_pair(scoped, *scoped.member_ids,
            "braided_fusion_category")
        assert EXECUTOR.loads_exact_presentation_pair(CI.canonical_bytes(scoped_pair)) == scoped_pair
        assert [row["parent_receipt"] for row in scoped_pair["body"]["members"]] == [
            RECEIPT.document_reference(p, primary_only=False) for p in selected]
    rejects(lambda: RECEIPT.document_reference(dependent[0]), "dependent proof at a primary-only boundary")
    unresolved = _positive_receipt(dependent[0]["body"]["subject"], "unresolved-child",
        resolved.member_proposition_profile, outcome="UNRESOLVED",
        parent_receipt_ids=[_fusion_parents[0]["receipt_id"]])
    rejects(lambda: RECEIPT.SuppliedParents(resolved.member_proposition_profile,
        [dict(members[0], receipt=unresolved), members[1]]), "unresolved dependent parent")

    print("presentation_pair_test: canonical frozen pair, profile-strength boundary, "
          "exact parent dependencies and no ambient-family authority passed")


def _exercise_progress_transport():
    observed = {}
    original_run = EXECUTOR.subprocess.run

    class Completed:
        returncode = 7

    def fake_run(argv, **kwargs):
        observed["argv"] = tuple(argv)
        observed["kwargs"] = dict(kwargs)
        observed["staged"] = sorted(p.name for p in Path(kwargs["cwd"]).iterdir())
        return Completed()

    try:
        EXECUTOR.subprocess.run = fake_run
        kernel = EXECUTOR._matrix_run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            operational_timeout_seconds=17,
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            })
    finally:
        EXECUTOR.subprocess.run = original_run

    assert kernel["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["kwargs"]["stdout"] is EXECUTOR.subprocess.DEVNULL
    assert observed["kwargs"]["stderr"] is None
    assert observed["kwargs"]["check"] is False
    assert 0 < observed["kwargs"]["timeout"] <= 17
    assert observed["argv"][-1].endswith("proved-parent-pair.json")
    assert observed["staged"] == ["candidate.spec.json", "proved-parent-pair.json", "reference.spec.json", "runtime.json"]
    assert os.path.join(EXECUTOR._REPO, EXECUTOR._MATRIX_DRIVER) in observed["argv"]

    try:
        EXECUTOR.subprocess.run = fake_run
        experimental = EXECUTOR._matrix_run_kernel(
            b"{}", b"{}", "fusion_category", {}, b"{}",
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            },
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    finally:
        EXECUTOR.subprocess.run = original_run
    assert experimental["proof_kind"] == "RUNTIME_FAILURE"
    assert observed["argv"][-1] == (
        EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert experimental["evidence"] == {
        "nondefault_coefficient_home_experiment": True,
        "coefficient_home_construction_requested":
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT,
        "coefficient_home_construction_observed": "NOT_REACHED",
        "default_coefficient_home_route_changed": False,
    }


def matrix_controls():
    _exercise_progress_transport()

    def execute_with_environment_controls(parents, *, inherited):
        poisoned = dict(os.environ, KB_DIR="forbidden-prior-products",
                        ANYONWIKI_DIR="forbidden-external-source",
                        AUTOTQFT_C4_CANDIDATE_WINDOW="forbidden-search-window",
                        AUTOTQFT_REPLAY_DEBUG="0")
        original = poisoned.copy()
        expected = EXECUTOR.VERIFY_ENVIRONMENT.scrub_source_blind(poisoned)
        with mock.patch.dict(os.environ, poisoned, clear=True), \
                mock.patch.object(EXECUTOR.RUNTIME, "observe", wraps=EXECUTOR.RUNTIME.observe) as observed, \
                mock.patch.object(EXECUTOR, "_matrix_run_kernel", wraps=EXECUTOR._matrix_run_kernel) as executed:
            result = EXECUTOR.execute_exact_matrix_presentation_pair(
                parents, "a4-matrix-presentation-b", "a4-matrix-presentation-a",
                "fusion_category", environment=None if inherited else poisoned)
        assert observed.call_count == executed.call_count == 1
        assert observed.call_args.args[0] == executed.call_args.kwargs["environment"] == expected
        assert not {"KB_DIR", "ANYONWIKI_DIR", "AUTOTQFT_C4_CANDIDATE_WINDOW"} & expected.keys()
        assert expected["AUTOTQFT_REPLAY_DEBUG"] == "0"
        assert poisoned == original
        return result

    fixture = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
    classification_fixture = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    original = json.load(open(fixture, encoding="utf-8"))
    first = copy.deepcopy(original)
    second = copy.deepcopy(original)
    first["cat"] = "a4-matrix-receipt-control-a"
    second["cat"] = "a4-matrix-receipt-control-b"
    raw_a = json.dumps(
        first, sort_keys=True, separators=(",", ":")).encode("utf-8")
    raw_b = json.dumps(
        second, sort_keys=True, separators=(",", ":")).encode("utf-8")
    _, resolved, parents = _family(raw_a, raw_b, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v3", route="exact-matrix-closed-object@v1")

    execution = execute_with_environment_controls(resolved, inherited=False)
    exercise_evidence_assembly(execution, resolved)
    record, artifacts = execution
    pair = EXECUTOR.loads_exact_presentation_pair(artifacts[record["pair"]["artifact_id"]])
    assert sorted(row["parent_receipt_id"] for row in pair["body"]["members"]) == sorted(
        parent["receipt_id"] for parent in parents)
    kernel = CI.loads_canonical_document(artifacts[record["kernel"]["artifact_id"]])
    assert kernel["outcome"] == "EQUIVALENT"
    assert kernel["proof_kind"] == (
        "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH")
    assert kernel["evidence"]["proved_parent_receipt_mode"] is True
    assert kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert kernel["evidence"][
        "scientific_process_runtime_attested"] is True
    assert kernel["evidence"]["global_quotient_claimed"] is False

    classification = json.load(open(classification_fixture, encoding="utf-8"))
    twisted = next(
        row["representative_spec"] for row in classification["classes"]
        if "nontrivial" in row["class_id"])
    twisted_raw = json.dumps(
        twisted, sort_keys=True, separators=(",", ":")).encode("utf-8")
    _, distinct_resolved, distinct_parents = _family(raw_a, twisted_raw, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v3", route="exact-matrix-closed-object@v1")
    distinct_execution = execute_with_environment_controls(distinct_resolved, inherited=True)
    exercise_evidence_assembly(distinct_execution, distinct_resolved)
    distinct_record, distinct_artifacts = distinct_execution
    distinct_pair = EXECUTOR.loads_exact_presentation_pair(distinct_artifacts[distinct_record["pair"]["artifact_id"]])
    assert sorted(row["parent_receipt_id"] for row in distinct_pair["body"]["members"]) == sorted(
        parent["receipt_id"] for parent in distinct_parents)
    distinct_kernel = CI.loads_canonical_document(distinct_artifacts[distinct_record["kernel"]["artifact_id"]])
    assert distinct_kernel["outcome"] == "DISTINCT"
    assert distinct_kernel["proof_kind"] == (
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION")
    assert distinct_kernel["evidence"][
        "based_ring_isomorphism_search_exhausted"] is True
    assert len(distinct_kernel["evidence"][
        "unit_ideal_certificates"]) == 2
    assert distinct_kernel["evidence"][
        "repeated_object_verification_skipped"] is True
    assert distinct_kernel["evidence"]["global_quotient_claimed"] is False

    relative_execution = EXECUTOR.execute_exact_matrix_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category",
        coefficient_home_experiment=(
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT))
    exercise_evidence_assembly(relative_execution, distinct_resolved)
    relative_record, relative_artifacts = relative_execution
    relative_kernel = CI.loads_canonical_document(relative_artifacts[relative_record["kernel"]["artifact_id"]])
    assert relative_kernel["outcome"] == distinct_kernel["outcome"]
    assert relative_kernel["proof_kind"] == distinct_kernel["proof_kind"]
    assert relative_kernel["evidence"][
        "nondefault_coefficient_home_experiment"] is True
    assert relative_kernel["evidence"][
        "coefficient_home_construction_requested"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "coefficient_home_construction_observed"] == (
            EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)
    assert relative_kernel["evidence"][
        "default_coefficient_home_route_changed"] is False

    relative_pair = EXECUTOR.build_exact_presentation_pair(
        distinct_resolved,
        "a4-matrix-presentation-a",
        "a4-matrix-presentation-b",
        "fusion_category")
    relative_ordered_ids = [
        row["subject"]["artifact_id"]
        for row in relative_pair["body"]["members"]]
    relative_candidate_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[0])
    relative_reference_raw = distinct_resolved.subject_bytes(
        relative_ordered_ids[1])
    EXECUTOR.validate_matrix_kernel(
        relative_kernel, relative_pair,
        relative_candidate_raw, relative_reference_raw)
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            relative_kernel, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=None),
        "an experimental kernel as a default-route result")
    partial_experiment = copy.deepcopy(relative_kernel)
    del partial_experiment["evidence"][
        "default_coefficient_home_route_changed"]
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            partial_experiment, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "partial coefficient-home experiment evidence")
    wrong_observation = copy.deepcopy(relative_kernel)
    wrong_observation["evidence"][
        "coefficient_home_construction_observed"] = "unknown-route"
    rejects(
        lambda: EXECUTOR.validate_matrix_kernel(
            wrong_observation, relative_pair,
            relative_candidate_raw, relative_reference_raw,
            coefficient_home_experiment=(
                EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)),
        "an unregistered observed coefficient-home route")
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            distinct_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "fusion_category",
            coefficient_home_experiment="unknown-route"),
        "an unregistered coefficient-home experiment")

    _, fusion_resolved, _ = _family(raw_a, raw_b, "fusion-category-validity@v1",
        prefix="a4-matrix", schema="spec@v3", route="exact-matrix-closed-object@v1")
    rejects(
        lambda: EXECUTOR.execute_exact_matrix_presentation_pair(
            fusion_resolved,
            "a4-matrix-presentation-a",
            "a4-matrix-presentation-b",
            "braided_fusion_category"),
        "fusion-only parents as braided parents")

    print(
        "matrix pair controls: exact frozen "
        "matrix parents, in-process runtime attestation, original C7 evidence, "
        "complete equivalent and all-isomorphism unit-ideal decisions, no "
        "repeated local validity, and no quotient/identity/writer authority "
        "passed")


def braided_parent_controls():
    """Actual complete F -> dependent R proofs -> braided matrix C7 and replay."""
    from autotqft.verification import local_batch as CHILD

    fusion = dict(schema="spec@v3", indexing="multiplicity@v2", ring="Z2_BRAIDED_PAIR_CONTROL",
        cat="z2-braided-pair-fusion", labels=["1", "s"], unit="1",
        N=[["1", "1", "1", 1], ["1", "s", "s", 1], ["s", "1", "s", 1], ["s", "s", "1", 1]],
        F={"s|s|s|s|1|1|1|1|1|1": {"rat": [1, 1]}}, R={}, unrecognised=[], multiplicity_free=True)
    fusion_raw = CI.canonical_bytes(fusion)
    parent = OBJECT.execute_closed_presentation(
        _reference(fusion["cat"], fusion_raw, "complete-exact-nf-presentation@v1"),
        fusion_raw, "fusion_category")
    assert parent.receipt["body"]["outcome"] == "PROVED"
    items = []
    for name, sign in (("a", 1), ("b", 1), ("c", -1), ("bad", 2)):
        child = dict(fusion, cat="z2-braided-pair-" + name,
                     R={"s|s|1|1|1": {"rat": [sign, 1]}})
        raw = CI.canonical_bytes(child)
        items.append((_reference(child["cat"], raw), raw))
    children = CHILD.execute_braided_child_batch(parent, items)
    assert [p.receipt["body"]["outcome"] for p in children] == [
        "PROVED", "PROVED", "PROVED", "DISPROVED"]
    assert all(p.receipt["body"]["verifier_role"] == "dependent_exact" and
        p.receipt["body"]["parent_receipt_ids"] == [parent.receipt["receipt_id"]] for p in children)
    members = [dict(subject_reference=ref, subject_bytes=raw, receipt=p.receipt)
               for (ref, raw), p in zip(items, children)]
    profile = "braided-fusion-category-validity@v1"
    rejects(lambda: RECEIPT.SuppliedParents(profile, members), "disproved braided parent")
    resolved = RECEIPT.SuppliedParents(profile, members[:3])
    for index, outcome, experiment in (
            (index, outcome, experiment)
            for index, outcome in ((1, "EQUIVALENT"), (2, "DISTINCT"))
            for experiment in (None, EXECUTOR.RELATIVE_COEFFICIENT_HOME_EXPERIMENT)):
        execution = EXECUTOR.execute_exact_matrix_presentation_pair(resolved,
            items[0][0]["artifact_id"], items[index][0]["artifact_id"], "braided_fusion_category",
            coefficient_home_experiment=experiment)
        exercise_evidence_assembly(execution, resolved)
        record, artifacts = execution
        pair_raw, kernel_raw = (artifacts[record[key]["artifact_id"]] for key in ("pair", "kernel"))
        pair = EXECUTOR.loads_exact_presentation_pair(pair_raw)
        kernel = EXECUTOR.loads_pair_result_artifact(kernel_raw)
        assert kernel["outcome"] == outcome
        if experiment is not None:
            assert kernel["evidence"]["coefficient_home_construction_requested"] == experiment
            assert kernel["evidence"]["coefficient_home_construction_observed"] == "NOT_REACHED"
        keys = [row["subject"]["artifact_id"] for row in pair["body"]["members"]]
        parents = {key: proof.artifact_bytes(key) for proof in (parent, *children)
                   for key in proof.artifact_ids}
        if outcome == "DISTINCT":
            assert kernel["proof_kind"] == "EXACT_SELF_BRAIDING_TRACE_EXCLUSION"
            execution_input_controls(execution, parents)
        retained, evidence = EXECUTOR.replay_matrix_pair_execution(execution, parents,
            julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"])
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("retained pair ran a process")):
            opened = EXECUTOR.read_matrix_pair_evidence(retained, evidence)
            assert opened["replay"]["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] is None
            if outcome == "DISTINCT":
                assert recorded_matrix_controls(retained, evidence) == 15
        assert {key:evidence[key] for key in parents} == parents
        assert opened["result"]["outcome"] == opened["replay"]["replayed_pair_outcome"] == outcome
    print("BRAIDED_DEPENDENT_PAIR_PASS complete_fusion=1 positive_children=3 disproved_children=1 "
          "equivalent_pairs=2 distinct_pairs=2 persisted_replays=4", flush=True)




def replay_boundary_controls():
    """Synthetic receipt/transport controls; actual native mathematics is separate."""
    subjects = (b'{"schema":"spec@v3","object":"a"}', b'{"schema":"spec@v3","object":"b"}')
    _, family, parents = _family(*subjects, "fusion-category-validity@v1", schema="spec@v3")
    pair = EXECUTOR.build_exact_presentation_pair(family, *family.member_ids, "fusion_category")
    pair_raw = CI.canonical_bytes(pair)
    parent_raws = tuple(CI.canonical_bytes(parent) for parent in parents)
    result = dict(schema=EXECUTOR.MATRIX_KERNEL_SCHEMA, ruleset=EXECUTOR.MATRIX_KERNEL_RULESET,
        claim_scope=EXECUTOR.MATRIX_KERNEL_SCOPE, categorical_profile="fusion_category",
        outcome="EQUIVALENT", proof_kind="EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH", detail="control",
        evidence=dict(witness_search_route="DIRECT_EXACT_WITNESS_REPLAY", based_ring_isomorphism_count=1,
                      target_to_source_labels={"x":"y"}),
        subjects=dict(schema="matrix-equivalence-subject-pair@proposal-v1", **{
            role: EXECUTOR._replay_binding(member["subject"], role)
            for role, member in zip(("candidate", "reference"), pair["body"]["members"])}))
    result_raw = CI.canonical_bytes(result)
    native = dict(replay_state="EXACT_TERMINAL_REPLAY_VALID", detail="", proof_replay=dict(
        proof_replay_kind="DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
        unit_fixing_based_ring_isomorphism_count_recomputed=1, implementation_independent=False,
        witness_checker_ruleset="equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"))
    call = lambda raw=result_raw, values=subjects: EXECUTOR.replay_proved_pair(
        pair_raw, values, raw, parent_raws, julia_bin="unused", julia_project="unused")
    bad_inputs = []
    for field, value in (("schema", "wrong"), ("ruleset", "wrong"), ("claim_scope", "wrong"),
                         ("categorical_profile", "braided_fusion_category")):
        bad_inputs.append(CI.canonical_bytes({**result, field:value}))
    for outcome in ("INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"):
        bad_inputs.append(CI.canonical_bytes({**result, "outcome":outcome, "proof_kind":"NO_PROOF"}))
    changed = copy.deepcopy(result)
    changed["subjects"]["candidate"]["sha256"] = "0"*64
    bad_inputs.append(CI.canonical_bytes(changed))
    # Each shadow precedes the original valid member: a last-wins JSON parser
    # would erase it, including at the nested subject and gauge-map boundaries.
    for needle, replacement in (
            (b'"outcome":', b'"outcome":"SHADOW","outcome":'),
            (b'"sha256":', b'"sha256":"SHADOW","sha256":'),
            (b'"target_to_source_labels":{', b'"target_to_source_labels":{"x":"SHADOW",')):
        assert needle in result_raw
        bad_inputs.append(result_raw.replace(needle, replacement, 1))
    with mock.patch.object(subprocess, "run", side_effect=AssertionError("bad input reached native replay")):
        for raw in bad_inputs:
            rejects(lambda: call(raw), "rebound, nonterminal or duplicate-key replay input")
        rejects(lambda: call(values=(subjects[0], subjects[1]+b" ")), "replaced exact subject")

    staged = []
    def returned_kernel(value, *, changed_input=False, returncode=0):
        def run(command, **_kwargs):
            output = Path(command[-1])
            staged.append(output.parent)
            assert {path.name for path in output.parent.iterdir()} == {"candidate.json", "reference.json", "result.json"}
            output.write_bytes(CI.canonical_bytes(value))
            if changed_input:
                path = output.parent/"candidate.json"
                path.write_bytes(path.read_bytes()+b" ")
            return subprocess.CompletedProcess(command, returncode, "")
        return run
    with mock.patch.object(subprocess, "run", side_effect=returned_kernel(native)):
        actual = call()
    receipt = actual["receipt"]
    assert receipt["replayed_pair_outcome"] == result["outcome"]
    assert receipt["replayed_pair_proof_kind"] == result["proof_kind"]
    assert all(value is False for value in receipt["authority"].values())
    assert receipt["bindings"]["proved_parent_pair"]["sha256"] == hashlib.sha256(pair_raw).hexdigest()
    assert receipt["bindings"]["serialized_result"]["sha256"] == hashlib.sha256(result_raw).hexdigest()
    for role, raw in zip(("candidate", "reference"), subjects):
        assert receipt["bindings"][role]["sha256"] == hashlib.sha256(raw).hexdigest()
    assert EXECUTOR.loads_proved_parent_replay_receipt_artifact(actual["replay_receipt_assignment"][1]) == receipt
    witness_only = copy.deepcopy(native)
    witness_only["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] = None
    with mock.patch.object(subprocess, "run", side_effect=returned_kernel(witness_only)):
        assert call()["receipt"]["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] is None
    supplied_result = copy.deepcopy(result)
    supplied_result["evidence"].update(witness_search_route="SUPPLIED_EXACT_WITNESS_REPLAY",
                                       based_ring_isomorphism_count=None)
    supplied_native = copy.deepcopy(witness_only)
    supplied_native["proof_replay"]["supplied_witness_only"] = True
    with mock.patch.object(subprocess, "run", side_effect=returned_kernel(supplied_native)):
        assert call(CI.canonical_bytes(supplied_result))["receipt"]["proof_replay"]["supplied_witness_only"] is True
        supplied_result["evidence"]["based_ring_isomorphism_count"] = 1
        rejects(lambda: call(CI.canonical_bytes(supplied_result)), "contradictory supplied-witness accounting")
    bad_kernels = [None, {**native, "replay_state":"REPLAY_REJECTED"}, {**native, "authority":True}]
    for field, value in (("implementation_independent", True),
                         ("unit_fixing_based_ring_isomorphism_count_recomputed", True),
                         ("proved_parent_receipt_mode", True), ("proof_replay_kind", "UNPROVED")):
        bad_kernels.append({**native, "proof_replay":{**native["proof_replay"], field:value}})
    for kernel in bad_kernels:
        with mock.patch.object(subprocess, "run", side_effect=returned_kernel(kernel)):
            rejects(call, "unproved or overclaiming native return")
    rejected = dict(replay_state="REPLAY_REJECTED", proof_replay={},
                    detail="serialized target-basis gauge is malformed")
    with mock.patch.object(subprocess, "run", side_effect=returned_kernel(rejected)):
        try:
            call()
        except EXECUTOR.MatrixPairEquivalenceRejected as exc:
            assert rejected["detail"] in str(exc), str(exc)
        else:
            raise AssertionError("failed native replay became a proved pair")
    for options in (dict(changed_input=True), dict(returncode=1)):
        with mock.patch.object(subprocess, "run", side_effect=returned_kernel(native, **options)):
            rejects(call, "changed staged input or failed native process")
    assert all(not path.exists() for path in staged)
    print("MATRIX_REPLAY_BOUNDARY_PASS inputs=12 typed_map_counts=true staged_cleanup=all", flush=True)


def _actual_pair(parents, indexes):
    members = [dict(subject_reference=p.receipt["body"]["subject"],
        subject_bytes=p.artifact_bytes(p.receipt["body"]["subject"]["artifact_id"]),
        receipt=p.receipt) for p in parents]
    resolved = RECEIPT.SuppliedParents("fusion-category-validity@v1", members)
    selected = RECEIPT.SuppliedParents("fusion-category-validity@v1", [members[i] for i in indexes])
    keys = selected.member_ids
    assert EXECUTOR.build_exact_presentation_pair(resolved, *keys, "fusion_category") == (
        EXECUTOR.build_exact_presentation_pair(selected, *keys, "fusion_category"))
    execution = EXECUTOR.execute_exact_matrix_presentation_pair(resolved, *keys, "fusion_category")
    exercise_evidence_assembly(execution, selected)
    for member in members:
        if member["subject_reference"]["artifact_id"] not in keys:
            assert member["subject_reference"]["artifact_id"] not in execution[1]
            assert member["receipt"]["receipt_id"] not in execution[1]
    artifacts = {}
    for parent in parents:
        for key in parent.artifact_ids:
            raw = parent.artifact_bytes(key)
            assert artifacts.setdefault(key, raw) == raw
    return execution, artifacts


def execution_input_controls(execution, parent_artifacts):
    """Changed execution data must fail before the native certificate replay."""
    record, produced = execution
    bad = [(None, "non-execution"), (({k:v for k,v in record.items() if k != "runtime"}, produced),
                                   "missing runtime reference")]
    for field in ("pair", "kernel", "runtime"):
        changed = copy.deepcopy(record)
        changed[field]["sha256"] = "0" * 64
        bad.append(((changed, produced), "changed " + field + " reference"))
    for field in ("kernel", "runtime"):
        changed = copy.deepcopy(record)
        changed[field]["artifact_schema"] = "unqualified-profile"
        bad.append(((changed, produced), "wrong " + field + " profile"))
    missing = dict(produced)
    missing.pop(record["runtime"]["artifact_id"])
    bad.append(((record, missing), "missing runtime bytes"))
    key = next(iter(parent_artifacts))
    bad.append(((record, {**produced, key:parent_artifacts[key] + b" "}), "conflicting parent bytes"))
    kernel = CI.loads_canonical_document(produced[record["kernel"]["artifact_id"]])
    for mutation in (
            lambda k: k.update(outcome="INDETERMINATE", proof_kind="RUNTIME_FAILURE", evidence={}),
            lambda k: k["subjects"]["candidate"].__setitem__("sha256", "0" * 64),
            lambda k: k["evidence"].__setitem__("frozen_pair_id", "unrelated-pair")):
        changed = copy.deepcopy(kernel)
        mutation(changed)
        ref, raw = EXECUTOR._matrix_kernel_reference(changed)
        bad.append((({**record, "kernel":ref}, {**produced, ref["artifact_id"]:raw}),
                    "nonterminal or differently bound kernel"))
    with mock.patch.object(EXECUTOR, "replay_proved_pair",
            side_effect=AssertionError("invalid execution reached native certificate replay")):
        for changed, label in bad:
            rejects(lambda: EXECUTOR.replay_matrix_pair_execution(changed, parent_artifacts,
                julia_bin="unused", julia_project="unused"), label)
    assert len(bad) == 12


def _contradictory_parent(execution):
    receipt = execution.receipt
    old = next(r for r in RECEIPT.artifact_references(receipt).values() if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
    kernel = CI.loads_canonical_document(execution.artifact_bytes(old["artifact_id"]))
    kernel["outcome"] = kernel["fusion"]["outcome"] = "DISPROVED"
    ref, raw = OBJECT.kernel_reference(kernel)
    for row in receipt["body"]["execution_trace"]:
        row["evidence_artifacts"] = [ref if r == old else r for r in row["evidence_artifacts"]]
    body = receipt["body"]
    forged = RECEIPT.build_primary(**{k:body[k] for k in (
        "subject", "proposition_profile", "verification_route_profile", "runtime_contract",
        "implementation", "component_closure", "predicate_plan", "execution_trace", "outcome")})
    artifacts = {key:execution.artifact_bytes(key) for key in execution.artifact_ids}
    artifacts[ref["artifact_id"]] = raw
    artifacts[forged["receipt_id"]] = CI.canonical_bytes(forged)
    return dict(subject=forged["body"]["subject"], parent_receipt=RECEIPT.document_reference(forged)), artifacts


def recorded_matrix_controls(record, artifacts):
    """Hash-consistent but semantically false result/replay joins must fail."""
    original = EXECUTOR.read_matrix_pair_evidence(record, artifacts)
    cases = [
        ("result", ("subjects", "candidate", "sha256"), "0"*64),
        ("result", ("subjects", "reference", "sha256"), "0"*64),
        ("replay", ("proposal_terminal_replay_valid",), False),
        ("replay", ("proof_replay", "implementation_independent"), True),
        ("replay", ("proof_replay", "repeated_object_verification_skipped"), 1),
        ("replay", ("proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), True),
        ("replay", ("proof_replay", "closed_object_proposition_consumed_from_parent_receipts"), "not-proved"),
        ("replay", ("authority", "category_identity"), True),
    ]
    cases.extend(("replay", ("bindings", key, "sha256"), "0"*64)
        for key in ("candidate", "reference", "serialized_result", "proved_parent_pair"))
    if original["replay"]["proof_replay"].get("supplied_witness_only") is True:
        cases.extend([
            ("result", ("evidence", "based_ring_isomorphism_count"), 1),
            ("result", ("evidence", "witness_search_route"), "DIRECT_EXACT_WITNESS_REPLAY"),
            ("replay", ("proof_replay", "supplied_witness_only"), False),
            ("replay", ("proof_replay", "supplied_witness_only"), 1),
        ])
    with mock.patch.object(subprocess, "run", side_effect=AssertionError("recorded read ran algebra")), \
            mock.patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
        for kind, path, value in cases:
            document = copy.deepcopy(original[kind])
            target = document
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            raw = CI.canonical_bytes(document)
            ref = REFERENCE.build("matrix-join-negative-"+hashlib.sha256(raw).hexdigest(),
                record[kind]["artifact_schema"], raw)
            changed = {**record, kind:ref}
            changed_artifacts = {**artifacts, ref["artifact_id"]:raw}
            if kind == "result":
                # Keep the byte join consistent, so rejection must inspect
                # the changed proposition rather than a stale result digest.
                replay = copy.deepcopy(original["replay"])
                replay["bindings"]["serialized_result"] = EXECUTOR._replay_binding(ref, "serialized_pair_result")
                replay_raw = CI.canonical_bytes(replay)
                replay_ref = REFERENCE.build("matrix-join-rebound-"+hashlib.sha256(replay_raw).hexdigest(),
                    record["replay"]["artifact_schema"], replay_raw)
                changed["replay"] = replay_ref
                changed_artifacts[replay_ref["artifact_id"]] = replay_raw
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence(changed, changed_artifacts), "changed exact pair/replay proposition")
        rejects(lambda: EXECUTOR.read_matrix_pair_evidence({k:v for k,v in record.items() if k != "result"}, artifacts), "missing pair result")
        # Pair claims still bind their actual endpoints and positive profile.
        for mutation in (
                lambda body: body["members"][0].__setitem__("subject", body["members"][1]["subject"]),
                lambda body: body.__setitem__("member_proposition_profile",
                    "fusion-category-validity@v1" if body["member_proposition_profile"] == "braided-fusion-category-validity@v1"
                    else "braided-fusion-category-validity@v1")):
            pair = _remint_pair(original["pair"], mutation)
            pair_raw = CI.canonical_bytes(pair)
            pair_ref = REFERENCE.build(pair["pair_id"], EXECUTOR.PAIR_SCHEMA, pair_raw)
            changed_artifacts = {**artifacts, pair["pair_id"]:pair_raw}
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence({**record, "pair":pair_ref}, changed_artifacts), "changed pair premise")
    return len(cases)+3


def selected_partition_controls():
    """Real complete C4 parents -> C7 -> exact replay -> finite selected view."""
    certificate = CI.loads_exact_json((Path(HERE)/"fixtures/a4_neargroup_classification_certificate.json").read_text())
    base = certificate["classes"][0]["representative_spec"]
    left, right = copy.deepcopy(base), copy.deepcopy(base)
    left["cat"], right["cat"] = "a4-z5-survivor-pair-control-left", "a4-z5-survivor-pair-control-right"
    third = dict(schema="spec@v3", indexing="multiplicity@v2", ring="Z2_MATRIX_RANK_DISTINCT_CONTROL",
        cat="z2-matrix-rank-distinct-control", labels=["1", "s"], unit="1",
        N=[["1","1","1",1],["1","s","s",1],["s","1","s",1],["s","s","1",1]],
        F={"s|s|s|s|1|1|1|1|1|1":{"rat":[1,1]}}, R={}, unrecognised=[], multiplicity_free=True)
    with tempfile.TemporaryDirectory(prefix="matrix-selected-partition-") as temporary:
        parents = []
        for index, spec in enumerate((left, right, third)):
            raw = CI.canonical_bytes(spec)
            ref = REFERENCE.build("cyclic-near-group-complete-nf-sha256-"+hashlib.sha256(raw).hexdigest(),
                "complete-exact-nf-presentation@v1", raw)
            execution = OBJECT.execute_closed_presentation(ref, raw, "fusion_category")
            assert execution.receipt["body"]["outcome"] == "PROVED"
            root = Path(temporary)/str(index)
            OBJECT.persist_closed_execution(execution, root)
            parents.append(OBJECT.reopen_closed_execution(root))
        records, artifacts, original_results = [], {}, []
        for indexes in ((0,1),(0,2)):
            execution, raw = _actual_pair(parents, indexes)
            execution_input_controls(execution, raw)
            with mock.patch.object(OBJECT, "execute_closed_presentation", side_effect=AssertionError("C7 repeated C4")):
                record, complete = EXECUTOR.replay_matrix_pair_execution(execution, raw,
                    julia_bin=os.environ["JULIA_BIN"], julia_project=os.environ["JULIA_VERIFY_PROJECT"])
            opened = EXECUTOR.read_matrix_pair_evidence(record, complete)
            assert opened["result"]["outcome"] == ("EQUIVALENT" if indexes == (0,1) else "DISTINCT")
            assert opened["result"]["proof_kind"] == ("EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
                if indexes == (0,1) else "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
            assert recorded_matrix_controls(record, complete) == 15
            records.append(record)
            original_results.append(opened["result"])
            for key, value in complete.items():
                assert artifacts.setdefault(key,value) == value
        scope = [dict(subject=p.receipt["body"]["subject"],
            parent_receipt=RECEIPT.document_reference(p.receipt)) for p in parents]
        with mock.patch.object(subprocess, "run", side_effect=AssertionError("partition read ran algebra")), \
                mock.patch.object(OBJECT, "_implementation_snapshot", side_effect=AssertionError("current-source lock")):
            with mock.patch.object(OBJECT, "resolve_recorded_execution", wraps=OBJECT.resolve_recorded_execution) as reopened:
                view = EXECUTOR.plan_matrix_partition(scope, records, artifacts)
            assert reopened.call_count == 3
            assert view["plan"]["status"] == "COMPLETE" and view["selected_scope_only"] is True
            assert sorted(map(len,view["plan"]["classes"])) == [1,2]
            assert view["plan"]["selected_member_count"] == 3
            assert view["plan"]["terminal_input_pair_count"] == len(view["plan"]["required_pairs"]) == 2
            assert EXECUTOR.plan_matrix_partition(reversed(scope), reversed(records), artifacts) == view
            assert EXECUTOR.plan_matrix_partition(scope, records[:1], artifacts)["plan"]["status"] == "PAIR_REQUIRED"
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope[:2], records, artifacts), "pair outside scope")
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope+scope[:1], records, artifacts), "duplicate parent")
            rejects(lambda: EXECUTOR.plan_matrix_partition(scope, records+records[:1], artifacts), "duplicate pair")
            unsupported = copy.deepcopy(scope[0])
            unsupported["subject"]["artifact_schema"] = "spec@v2"
            with mock.patch.object(OBJECT, "resolve_recorded_execution", side_effect=AssertionError("unqualified profile crossed intake")):
                rejects(lambda: EXECUTOR.plan_matrix_partition([unsupported], [], artifacts), "unqualified selected subject domain")
            malformed, wrong_artifacts = _contradictory_parent(parents[0])
            rejects(lambda: EXECUTOR.plan_matrix_partition([malformed], [], wrong_artifacts), "positive receipt contradicts full parent proof")
            missing = dict(artifacts)
            kernel = next(r for r in RECEIPT.artifact_references(parents[2].receipt).values() if r["artifact_schema"] == OBJECT.KERNEL_SCHEMA)
            missing.pop(kernel["artifact_id"])
            try:
                EXECUTOR.plan_matrix_partition(scope, records[:1], missing)
            except (ValueError, KeyError):
                pass
            else:
                raise AssertionError("unselected pair endpoint escaped complete scope validation")
        # The original scientific records, not an extra identity envelope,
        # are sufficient to reproduce the exact finite view.
        packed = CI.canonical_bytes(dict(records=records, view=view))
        saved = CI.loads_canonical_document(packed)
        assert CI.canonical_bytes(EXECUTOR.plan_matrix_partition(scope, saved["records"], artifacts)) == CI.canonical_bytes(saved["view"])
    print("COMPLETE_MATRIX_SELECTED_PARTITION_PASS parents=3 classes=2 terminal_pairs=2 semantic_negatives=30", flush=True)
    return dict(presentations=[left,right,third], pair_results=original_results, view=view)


def main():
    supplied_parent_controls()
    pair_contract_controls()
    replay_boundary_controls()
    braided_parent_controls()
    matrix_controls()


if __name__ == "__main__":
    if sys.argv[1:] == ["--selected-partition"]:
        selected_partition_controls()
    elif sys.argv[1:]:
        raise SystemExit("usage: presentation_pair_test.py [--selected-partition]")
    else:
        main()
