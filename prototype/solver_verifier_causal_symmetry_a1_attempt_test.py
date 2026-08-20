#!/usr/bin/env python3
"""Focused causal/source-blind controls for the A1 attempt adapter."""

import copy
import os
import sys
import tempfile

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_attempt as ATTEMPT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RELEASE = os.path.join(
    REPO, "symmetry", "a1_s1_levels_1_4_release_v1")


def _exact(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def _primary(level):
    replay = _exact(os.path.join(
        RELEASE, "members", "level-%04d" % level,
        "construction_replay_identity.json"))
    candidate = replay["payload"]["candidate"]
    return {
        "schema": ADAPTER.A1.PRIMARY_SCHEMA,
        "level": level,
        "standard_zeta": candidate["standard_zeta"],
        "qfactorial_index_max": candidate["qfactorial_index_max"],
        "spec": candidate["spec"],
        "coverage": candidate["coverage"],
        "producer_checks": candidate["producer_checks"],
    }


def _reject(action, label, expected=(TypeError, ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("A1 causal attempt accepted " + label)


def main():
    launch_observations = []
    assert ADAPTER.A1._run_json(
        [sys.executable, "-c", 'print("{\\\"ok\\\":true}")'],
        environment={},
        launch_observer=lambda: launch_observations.append("launched"),
    ) == {"ok": True}
    assert launch_observations == ["launched"]

    original_generate = ADAPTER.A1.generate_primary
    original_verify = ADAPTER.OBJECT.execute_closed_presentation
    seen = []

    def generate(level, *, environment=None, launch_observer=None):
        assert callable(launch_observer)
        assert all(
            name not in environment
            for name in ADAPTER.A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT)
        launch_observer()
        seen.append(level)
        return copy.deepcopy(_primary(level))

    def verifier_forbidden(*_args, **_kwargs):
        raise AssertionError("category algebra ran inside the A1 attempt")

    ADAPTER.A1.generate_primary = generate
    ADAPTER.OBJECT.execute_closed_presentation = verifier_forbidden
    try:
        with tempfile.TemporaryDirectory() as temporary:
            environment = {
                "ANYONWIKI_DIR": "/forbidden/anyonwiki",
                "GANNONHOEHN_DIR": "/forbidden/ghy",
                "KAC_ARCHIVE": "/forbidden/kac",
                "KB_DIR": "/forbidden/prior-product",
                "UNRELATED_EXACT_RUNTIME_INPUT": "retained",
            }
            completed = ATTEMPT.supervise_a1_member(
                1, base_directory=temporary,
                attempt_nonce="a1-level-1-success", invocation_ordinal=1,
                environment=environment)
            assert seen == [1]
            assert len(completed.proposal_ids) == 1
            terminal = completed.terminal
            assert terminal["body"]["coordinates"]["level"] == 1
            assert terminal["body"][
                "category_verifier_invoked_before_terminal"] is False
            assert terminal["body"][
                "family_replay_invoked_before_terminal"] is False
            assert terminal["body"]["direct_output_count"] == 1
            assert all(getattr(completed, field) is False for field in (
                "scientific_authority", "release_authority",
                "writer_authority", "product_authority"))
            loaded = ATTEMPT.load_completed_attempt(
                temporary, completed.attempt_id,
                completed.terminal_manifest_id)
            assert loaded.proposal_ids == completed.proposal_ids
            qualifications = loaded.qualify_many()
            assert len(qualifications) == 1
            body = qualifications[0]["body"]
            assert body["selected_origin_count"] == 1
            origin_ref = body["selected_origin_artifacts"][0]
            state = ATTEMPT._open_completed_attempt_state(
                temporary, completed.attempt_id,
                completed.terminal_manifest_id)
            origin = CI.loads_exact_json(
                state["batch_state"]["resolver"][origin_ref["artifact_id"]]
                .decode("utf-8"))
            assert origin["body"]["lane"] == "symmetry_coordinates"
            assert origin["body"]["source_mode"] == (
                "source_blind_discovery")
            assert origin["body"]["raw_origin_id"] == (
                "a1-wzw-q6j-fr/level-0001")

            changed = copy.deepcopy(terminal)
            changed["body"]["writer_authority"] = True
            changed["terminal_id"] = ATTEMPT._document_id(
                ATTEMPT._TERMINAL_PREFIX, ATTEMPT._TERMINAL_TAG,
                ATTEMPT.TERMINAL_SCHEMA, changed["body"])
            _reject(lambda: ATTEMPT.validate_terminal(changed),
                    "writer authority")

            _reject(
                lambda: ATTEMPT.supervise_a1_member(
                    1, base_directory=temporary,
                    attempt_nonce="nonblind", invocation_ordinal=2,
                    source_mode="external_validation"),
                "non-source-blind mode")

        with tempfile.TemporaryDirectory() as temporary:
            def fail_after_launch(
                    _level, *, environment=None, launch_observer=None):
                launch_observer()
                raise ValueError("synthetic constructor interruption")

            ADAPTER.A1.generate_primary = fail_after_launch
            try:
                ATTEMPT.supervise_a1_member(
                    2, base_directory=temporary,
                    attempt_nonce="a1-level-2-interrupted",
                    invocation_ordinal=1, environment={})
            except ATTEMPT.CausalSymmetryAttemptNonterminal as exc:
                path = ATTEMPT._attempt_directory(
                    temporary, exc.attempt_id)
                assert ATTEMPT._archive_root_files(
                    os.path.join(path, "intent"))
                assert not ATTEMPT._archive_root_files(
                    os.path.join(path, "terminal"))
                assert exc.scientific_verdict is None
            else:
                raise AssertionError(
                    "interrupted A1 constructor became terminal")
    finally:
        ADAPTER.A1.generate_primary = original_generate
        ADAPTER.OBJECT.execute_closed_presentation = original_verify

    print(
        "solver_verifier_causal_symmetry_a1_attempt_test: prelaunch intent, "
        "source firewall, one complete N/F/R normal return, exact proposal/"
        "origin archive, terminal ordering, interruption nonverdict, no "
        "category algebra, and all authority ceilings passed")


if __name__ == "__main__":
    main()
