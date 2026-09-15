"""Adversarial controls for the common category-v2 matrix-pair adapter.

The default controls exercise only the fail-closed Python boundary.  The
``--julia`` control additionally creates one semantically equivalent but
byte-distinct exact matrix parent and one rank-distinct pointed parent. It
requires fresh persisted replay before either terminal common pair can be
assembled, thereby exercising both ``EQUIVALENT`` and ``DISTINCT``.
"""

import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch

import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_matrix_pair_adapter as MATRIX_PAIR
import solver_verifier_contract as CONTRACT
from autotqft.verification import environment as ENV


HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
DECISION_DRIVER = os.path.join(HERE, "jl", "matrix_equivalence_driver.jl")


def rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid matrix-pair boundary accepted: " + label)


def _reference(name, artifact_schema="matrix-pair-adapter-test@v1"):
    raw = json.dumps(
        {"name": name}, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    return CONTRACT.artifact_reference(
        "matrix-pair-adapter-test-sha256-" + digest,
        artifact_schema,
        raw,
    )


def _assert_no_authority(document):
    body = document["canonical_identity"]["payload"]
    for field in CATEGORY_V2._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False


def structural_controls():
    candidate = _reference("candidate")
    reference = _reference("reference")
    candidate_validity = _reference("candidate-validity")
    reference_validity = _reference("reference-validity")
    support = _reference("nonterminal-support")

    # Selecting the cheaper proved-parent mode requires the complete pair
    # binding. Reject a half-specified mode before reading or running anything.
    with patch.object(MATRIX_PAIR, "_hash_path") as hashed, \
            patch.object(MATRIX_PAIR.subprocess, "run") as launched:
        for pair_path, pair_reference in (("pair.json", None), (None, support)):
            try:
                MATRIX_PAIR.replay_terminal_pair(
                    candidate_path="candidate.json", candidate_reference=candidate,
                    reference_path="reference.json", reference_reference=reference,
                    profile="fusion_category", result_path="result.json",
                    result_reference=support, julia_bin="julia", julia_project="jl",
                    proved_parent_pair_path=pair_path,
                    proved_parent_pair_reference=pair_reference)
            except MATRIX_PAIR.MatrixPairAdapterRejected as exc:
                assert "both pair path and reference" in str(exc)
            else:
                raise AssertionError("half-specified proved-parent mode accepted")
        hashed.assert_not_called()
        launched.assert_not_called()

    with patch.object(MATRIX_PAIR, "_hash_path") as hashed, \
            patch.object(MATRIX_PAIR.subprocess, "run") as launched:
        for extra in (
                dict(candidate_parent_receipt_raw=b"{}"),
                dict(reference_parent_receipt_raw=b"{}"),
                dict(proved_parent_pair_path="pair.json", proved_parent_pair_reference=support)):
            rejects(lambda: MATRIX_PAIR.replay_terminal_pair(
                candidate_path="candidate.json", candidate_reference=candidate,
                reference_path="reference.json", reference_reference=reference,
                profile="fusion_category", result_path="result.json",
                result_reference=support, julia_bin="julia", julia_project="jl", **extra),
                "incomplete positive-parent dependency")
        hashed.assert_not_called()
        launched.assert_not_called()

    indeterminate = MATRIX_PAIR.record_indeterminate_pair(
        candidate_reference=candidate,
        candidate_local_validity=candidate_validity,
        reference_reference=reference,
        reference_local_validity=reference_validity,
        profile="fusion_category",
        support_references=(support,),
        reason="the exact pair search established neither terminal proposition",
    )
    CATEGORY_V2.validate_pair_disposition(indeterminate)
    body = indeterminate["canonical_identity"]["payload"]
    assert body["disposition"] == "INDETERMINATE"
    assert body["indeterminate_blocks_required_terminal_use"] is True
    assert body["terminal_disposition_established_candidate"] is False
    assert body["nonterminal_support"] == [support]
    assert all(
        subject["category_identity"] is None
        and subject["membership"] is None
        and subject["stable_category_identity_available_candidate"] is False
        for subject in body["subjects"]
    )
    _assert_no_authority(indeterminate)

    rejects(
        lambda: MATRIX_PAIR.record_indeterminate_pair(
            candidate_reference=candidate,
            candidate_local_validity=candidate_validity,
            reference_reference=reference,
            reference_local_validity=reference_validity,
            profile="fusion_category",
            support_references=(),
            reason="unsupported absence of evidence",
        ),
        "an indeterminate pair without exact support",
    )
    rejects(
        lambda: MATRIX_PAIR.record_indeterminate_pair(
            candidate_reference=candidate,
            candidate_local_validity=candidate_validity,
            reference_reference=reference,
            reference_local_validity=reference_validity,
            profile="modular_category",
            support_references=(support,),
            reason="unknown profile",
        ),
        "an unsupported matrix profile",
    )
    rejects(
        lambda: MATRIX_PAIR.replay_terminal_pair(indeterminate),
        "a serialized or ordinary Python document as terminal authority",
    )
    for retired in ("observe_fresh_terminal_replay", "MatrixPairReplayObservation",
                    "MatrixProvedParentPairReplayObservation", "_MatrixPairReplayObservationBase",
                    "adapt_terminal_observation", "adapt_terminal_observation_with_positive_parents",
                    "adapt_proved_parent_terminal_observation_with_positive_parents"):
        assert not hasattr(MATRIX_PAIR, retired), retired

    print(
        "solver_verifier_category_v2_matrix_pair_adapter_test: "
        "nonterminal matrix results remain INDETERMINATE, no stable identity "
        "or authority is created, and terminal assembly requires a fresh "
        "native replay inside the single execution call"
    )


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, sort_keys=True, separators=(",", ":"))


def _z3_pointed_spec():
    labels = ("1", "g", "h")
    residue = {"1": 0, "g": 1, "h": 2}
    label = {0: "1", 1: "g", 2: "h"}

    def product(left, right):
        return label[(residue[left] + residue[right]) % 3]

    nonunit = ("g", "h")
    f_symbols = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                d = product(product(a, b), c)
                e = product(a, b)
                f = product(b, c)
                key = "|".join((a, b, c, d, e, f, "1", "1", "1", "1"))
                f_symbols[key] = {"rat": [1, 1]}
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "Z3_POINTED_MATRIX_ADAPTER_NEGATIVE_CONTROL",
        "cat": "rank-distinct-matrix-adapter-control",
        "labels": list(labels),
        "unit": "1",
        "N": [
            [a, b, product(a, b), 1]
            for a in labels for b in labels
        ],
        "F": f_symbols,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _run_decision(julia_bin, julia_project, candidate_path, reference_path,
                  result_path):
    completed = subprocess.run(
        [
            julia_bin,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + julia_project,
            DECISION_DRIVER,
            candidate_path,
            reference_path,
            "fusion_category",
            result_path,
        ],
        cwd=os.path.join(HERE, "jl"),
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if completed.returncode != 0:
        raise AssertionError("matrix proposal driver failed")


def julia_controls():
    julia_bin = os.environ.get("JULIA_BIN", "").strip()
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia_bin or not julia_project:
        raise SystemExit(
            "JULIA_BIN and JULIA_VERIFY_PROJECT must be set for --julia"
        )

    with tempfile.TemporaryDirectory(
        prefix="autotqft-category-v2-matrix-adapter-test-"
    ) as temporary:
        with open(FIXTURE, encoding="utf-8") as handle:
            reference_document = json.load(handle)
        reference_document["cat"] = "byte-distinct-equivalent-reference"
        reference_path = os.path.join(temporary, "reference.json")
        result_path = os.path.join(temporary, "result.json")
        _write_json(reference_path, reference_document)
        _run_decision(
            julia_bin, julia_project, FIXTURE, reference_path, result_path
        )

        candidate_reference = MATRIX_PAIR.reference_for_path(
            FIXTURE, "spec@v2", "matrix-spec-sha256-"
        )
        reference_reference = MATRIX_PAIR.reference_for_path(
            reference_path, "spec@v2", "matrix-spec-sha256-"
        )
        result_reference = MATRIX_PAIR.reference_for_path(
            result_path,
            MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            "matrix-pair-result-sha256-",
        )
        assert candidate_reference != reference_reference
        replay_options = dict(
            candidate_path=FIXTURE, candidate_reference=candidate_reference,
            reference_path=reference_path, reference_reference=reference_reference,
            profile="fusion_category", result_path=result_path,
            result_reference=result_reference, julia_bin=julia_bin,
            julia_project=julia_project)

        with open(result_path, encoding="utf-8") as handle:
            result_document = json.load(handle)
        assert result_document["outcome"] == "EQUIVALENT"
        assert result_document["proof_kind"] == (
            "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
        )

        original_run = MATRIX_PAIR.subprocess.run
        replay_launches = []
        original_candidate_id = candidate_reference["artifact_id"]
        forbidden = ENV.EXTERNAL_SOURCE_ENVIRONMENT | ENV.PRIOR_PRODUCT_ENVIRONMENT | ENV.theory_control_environment()

        def observed_run(argv, **kwargs):
            assert kwargs["stdout"] is subprocess.PIPE
            assert kwargs["stderr"] is None
            assert kwargs["check"] is False
            assert not (forbidden & kwargs["env"].keys())
            candidate_reference["artifact_id"] = "mutated-caller-owned-reference"
            replay_launches.append(tuple(argv))
            return original_run(argv, **kwargs)

        MATRIX_PAIR.subprocess.run = observed_run
        try:
            with patch.dict(os.environ, {key: "must-not-reach-c7" for key in forbidden}):
                adapted = MATRIX_PAIR.replay_terminal_pair(**replay_options)
        finally:
            MATRIX_PAIR.subprocess.run = original_run
        assert len(replay_launches) == 1
        assert replay_launches[0][-5:-1] == (
            FIXTURE, reference_path, "fusion_category", result_path)
        pair = adapted["pair_disposition"]
        CATEGORY_V2.validate_pair_disposition(pair)
        pair_body = pair["canonical_identity"]["payload"]
        assert pair_body["disposition"] == "EQUIVALENT"
        assert pair_body["decision_basis"] == "exact_equivalence_witness"
        assert pair_body["categorical_profile"] == "fusion_category"
        assert pair_body["terminal_disposition_established_candidate"] is True
        assert pair_body["nonterminal_support"] == []
        assert len(pair_body["terminal_evidence"]) == 2
        assert all(
            subject["category_identity"] is None
            and subject["membership"] is None
            and subject["stable_category_identity_available_candidate"] is False
            for subject in pair_body["subjects"]
        )
        assert original_candidate_id in {
            subject["presentation"]["artifact_id"]
            for subject in pair_body["subjects"]
        }
        candidate_reference["artifact_id"] = original_candidate_id
        _assert_no_authority(pair)
        for field in (
            "stable_category_identity_established",
            "released_authority",
            "current_view_authority",
            "writer_authority",
            "product_authority",
        ):
            assert adapted[field] is False

        receipt_reference, receipt_raw = adapted[
            "replay_receipt_assignment"
        ]
        assert receipt_reference["artifact_schema"] == MATRIX_PAIR.REPLAY_SCHEMA
        assert receipt_reference["byte_count"] == len(receipt_raw)
        assert receipt_reference["sha256"] == hashlib.sha256(
            receipt_raw
        ).hexdigest()
        receipt_document = json.loads(receipt_raw.decode("utf-8"))
        assert MATRIX_PAIR.loads_replay_receipt_artifact(receipt_raw) == receipt_document
        rejects(lambda: MATRIX_PAIR.loads_proved_parent_replay_receipt_artifact(
            receipt_raw), "standalone replay read as proved-parent evidence")
        assert receipt_document["replay_state"] == (
            "EXACT_TERMINAL_REPLAY_VALID"
        )
        assert receipt_document["proof_replay"][
            "implementation_independent"
        ] is False
        rejects(
            lambda: MATRIX_PAIR.replay_terminal_pair(receipt_document),
            "a persisted receipt used without a fresh native replay",
        )

        # Operational failures and inputs changed during the native boundary
        # cannot reach assembly, even with a previously valid replay in hand.
        with patch.object(MATRIX_PAIR, "_assemble_terminal_pair",
                          side_effect=AssertionError("unproved pair assembled")):
            for returncode in (1, 0):
                with patch.object(MATRIX_PAIR.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], returncode)):
                    rejects(lambda: MATRIX_PAIR.replay_terminal_pair(**replay_options),
                            "failed process or absent fresh receipt")
            for path in (reference_path, result_path):
                with open(path, "rb") as handle:
                    original_bytes = handle.read()

                def changed_input(*args):
                    with open(path, "wb") as handle:
                        handle.write(original_bytes + b"\n")
                    return receipt_raw

                try:
                    with patch.object(MATRIX_PAIR, "_run_fresh_replay_process",
                                      side_effect=changed_input):
                        rejects(lambda: MATRIX_PAIR.replay_terminal_pair(**replay_options),
                                "input changed during replay")
                finally:
                    with open(path, "wb") as handle:
                        handle.write(original_bytes)

        mutated_receipt = copy.deepcopy(receipt_document)
        mutated_receipt["authority"]["category_identity"] = True
        rejects(
            lambda: MATRIX_PAIR._validate_terminal_receipt(
                mutated_receipt,
                candidate_reference,
                reference_reference,
                result_reference,
                result_document,
                "fusion_category",
            ),
            "a replay receipt with category-identity authority",
        )
        mutated_replay_shape = copy.deepcopy(receipt_document)
        mutated_replay_shape["proof_replay"]["unreviewed_field"] = True
        rejects(
            lambda: MATRIX_PAIR._validate_terminal_receipt(
                mutated_replay_shape,
                candidate_reference,
                reference_reference,
                result_reference,
                result_document,
                "fusion_category",
            ),
            "a replay receipt with an expanded proof shape",
        )

        tampered_path = os.path.join(temporary, "tampered-result.json")
        tampered_result = copy.deepcopy(result_document)
        tampered_result["detail"] += " mutated"
        _write_json(tampered_path, tampered_result)
        rejects(
            lambda: MATRIX_PAIR.replay_terminal_pair(
                candidate_path=FIXTURE,
                candidate_reference=candidate_reference,
                reference_path=reference_path,
                reference_reference=reference_reference,
                profile="fusion_category",
                result_path=tampered_path,
                result_reference=result_reference,
                julia_bin=julia_bin,
                julia_project=julia_project,
            ),
            "result bytes that differ from their exact reference",
        )

        distinct_reference_path = os.path.join(temporary, "z3-reference.json")
        distinct_result_path = os.path.join(temporary, "distinct-result.json")
        _write_json(distinct_reference_path, _z3_pointed_spec())
        _run_decision(
            julia_bin, julia_project, FIXTURE, distinct_reference_path,
            distinct_result_path,
        )
        distinct_reference = MATRIX_PAIR.reference_for_path(
            distinct_reference_path, "spec@v3", "matrix-spec-sha256-"
        )
        distinct_result_reference = MATRIX_PAIR.reference_for_path(
            distinct_result_path,
            MATRIX_PAIR.PAIR_RESULT_SCHEMA,
            "matrix-pair-result-sha256-",
        )
        with open(distinct_result_path, encoding="utf-8") as handle:
            distinct_result = json.load(handle)
        assert distinct_result["outcome"] == "DISTINCT"
        assert distinct_result["proof_kind"] == (
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
        )
        distinct_adapted = MATRIX_PAIR.replay_terminal_pair(
            candidate_path=FIXTURE,
            candidate_reference=candidate_reference,
            reference_path=distinct_reference_path,
            reference_reference=distinct_reference,
            profile="fusion_category",
            result_path=distinct_result_path,
            result_reference=distinct_result_reference,
            julia_bin=julia_bin,
            julia_project=julia_project,
        )
        distinct_pair = distinct_adapted["pair_disposition"]
        CATEGORY_V2.validate_pair_disposition(distinct_pair)
        distinct_body = distinct_pair["canonical_identity"]["payload"]
        assert distinct_body["disposition"] == "DISTINCT"
        assert distinct_body["decision_basis"] == (
            "exact_distinctness_obstruction"
        )
        assert distinct_body["terminal_disposition_established_candidate"] \
            is True
        assert all(
            subject["category_identity"] is None
            and subject["membership"] is None
            and subject["stable_category_identity_available_candidate"] is False
            for subject in distinct_body["subjects"]
        )
        _assert_no_authority(distinct_pair)
        assert all(
            distinct_adapted[field] is False
            for field in (
                "stable_category_identity_established",
                "released_authority",
                "current_view_authority",
                "writer_authority",
                "product_authority",
            )
        )

    print(
        "solver_verifier_category_v2_matrix_pair_adapter_test: fresh Julia "
        "persisted replay produced terminal EQUIVALENT and DISTINCT "
        "unclassified pairs; receipt forgery, byte mutation, source-control "
        "leakage and bypass of fresh replay fail closed"
    )


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--julia",
        action="store_true",
        help="also exercise one fresh exact Julia proposal and persisted replay",
    )
    arguments = parser.parse_args(argv)
    structural_controls()
    if arguments.julia:
        julia_controls()


if __name__ == "__main__":
    main(sys.argv[1:])
