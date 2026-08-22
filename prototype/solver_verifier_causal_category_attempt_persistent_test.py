#!/usr/bin/env python3
"""Request-causal archive controls for the persistent direct F/R proposer."""

import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER


class _ExitedProcess:
    def __init__(self, returncode):
        self.returncode = returncode

    def poll(self):
        return self.returncode


def _captured_worker_exit(returncode, stderr_raw, request_ordinal):
    with tempfile.TemporaryDirectory() as temporary:
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = _ExitedProcess(returncode)
        session._temporary = None
        session._closed = False
        session._poisoned = False
        session._request_ordinal = request_ordinal
        session._session_id = (
            "causal-proposal-campaign-session-sha256-" + "1" * 64)
        session._root = temporary
        session._stderr_path = os.path.join(temporary, "worker.stderr.log")
        session._telemetry = {"worker_poison_count": 0}
        with open(session._stderr_path, "wb") as handle:
            handle.write(stderr_raw)
        try:
            session._poison("focused pre-response worker exit")
        except PROPOSER.CausalProposalCampaignUnavailable as exc:
            assert session._poisoned
            assert session._process is None
            assert session._telemetry["worker_poison_count"] == 1
            return exc.worker_exit
    raise AssertionError("focused worker exit did not poison the session")


def _cheap_operational_exit_controls():
    exit_failure = _captured_worker_exit(7, b"focused exit stderr\n", 3)
    signal_failure = _captured_worker_exit(
        -9, b"focused signal stderr\n", 4)
    assert exit_failure["wait_status_kind"] == "EXIT_CODE"
    assert exit_failure["process_returncode"] == 7
    assert exit_failure["exit_code"] == 7
    assert exit_failure["signal_number"] is None
    assert signal_failure["wait_status_kind"] == "SIGNAL"
    assert signal_failure["process_returncode"] == -9
    assert signal_failure["exit_code"] is None
    assert signal_failure["signal_number"] == 9

    with tempfile.TemporaryDirectory() as temporary:
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = _ExitedProcess(7)
        session._request_ordinal = 5
        session._session_id = (
            "causal-proposal-campaign-session-sha256-" + "2" * 64)
        session._stderr_path = os.path.join(temporary, "missing.stderr.log")
        assert session._worker_exit_observation() is None

    with tempfile.TemporaryDirectory() as temporary:
        documents = []
        for index, failure in enumerate((exit_failure, signal_failure), 2):
            attempt_id = ATTEMPT._INTENT_PREFIX + str(index) * 64
            attempt_directory = ATTEMPT._new_attempt_directory(
                temporary, attempt_id)
            intent = {
                "attempt_id": attempt_id,
                "body": {
                    "invocation_ordinal": failure["request_ordinal"],
                    "producer_session_binding": {
                        "artifact_id": failure["producer_session_id"],
                    },
                },
            }
            document = ATTEMPT._publish_persistent_worker_exit_observation(
                intent, "focused-intent-manifest", failure,
                attempt_directory)
            assert ATTEMPT.load_persistent_worker_exit_observation(
                temporary, attempt_id) == document
            documents.append((attempt_id, document, failure))
            body = document["body"]
            assert body["stderr_artifact"]["byte_count"] == len(
                failure["stderr_raw"])
            assert body["request_identity_influence"] is False
            assert body["proposal_result_identity_influence"] is False
            assert body["batch_published"] is False
            assert body["terminal_published"] is False
            attempt_path = ATTEMPT._attempt_directory(temporary, attempt_id)
            assert not os.path.exists(os.path.join(attempt_path, "batch"))
            assert not os.path.exists(os.path.join(attempt_path, "terminal"))

        exit_body = documents[0][1]["body"]
        signal_body = documents[1][1]["body"]
        assert exit_body["wait_status_kind"] == "EXIT_CODE"
        assert exit_body["process_returncode"] == 7
        assert exit_body["exit_code"] == 7
        assert exit_body["signal_number"] is None
        assert signal_body["wait_status_kind"] == "SIGNAL"
        assert signal_body["process_returncode"] == -9
        assert signal_body["exit_code"] is None
        assert signal_body["signal_number"] == 9

        crossed = CI.loads_exact_json(CI.canonical_json(documents[1][1]))
        crossed["body"]["exit_code"] = 9
        try:
            ATTEMPT._validate_persistent_worker_exit_observation(
                crossed, signal_failure["stderr_raw"])
        except ATTEMPT.CausalCategoryAttemptRejected:
            pass
        else:
            raise AssertionError("signal observation accepted an exit code")

        attempt_id = documents[1][0]
        attempt_path = ATTEMPT._attempt_directory(temporary, attempt_id)
        with open(os.path.join(
                attempt_path, "operational", "worker.stderr.log"), "ab") as handle:
            handle.write(b"tamper")
        try:
            ATTEMPT.load_persistent_worker_exit_observation(
                temporary, attempt_id)
        except ATTEMPT.CausalCategoryAttemptRejected:
            pass
        else:
            raise AssertionError(
                "persistent worker stderr tamper reopened successfully")


def _layout(base, attempt_id):
    path = ATTEMPT._attempt_directory(base, attempt_id)
    return tuple(
        len(FIXTURE.root_files(os.path.join(path, name)))
        for name in ("intent", "batch", "terminal"))


def main():
    _cheap_operational_exit_controls()
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_category_attempt_persistent_test: "
            "runtime unavailable; no scientific verdict")
        return

    n_document = FIXTURE.rank_one_n("persistent-causal-attempt")
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "persistent-causal-attempt-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    original_intent = ATTEMPT._publish_intent
    original_archive = (
        ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge)
    original_terminal = ATTEMPT._publish_terminal
    original_execute = PROPOSER.CausalProposalCampaignSession.execute
    original_open = ATTEMPT._open_completed_attempt_state
    order = []
    completed_opens = []

    def traced_intent(*arguments, **keywords):
        result = original_intent(*arguments, **keywords)
        order.append("intent")
        return result

    def traced_execute(self, mode, raw, *, dispatch_observer=None):
        def observed():
            assert order and order[-1] == "intent"
            dispatch_observer()
            order.append("dispatch-" + mode)

        return original_execute(
            self, mode, raw, dispatch_observer=observed)

    def traced_archive(self, *arguments, **keywords):
        result = original_archive(self, *arguments, **keywords)
        order.append("batch")
        return result

    def traced_terminal(*arguments, **keywords):
        result = original_terminal(*arguments, **keywords)
        order.append("terminal")
        return result

    def traced_open(*arguments, **keywords):
        completed_opens.append(arguments[1:])
        return original_open(*arguments, **keywords)

    with tempfile.TemporaryDirectory() as temporary:
        ATTEMPT._publish_intent = traced_intent
        ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge = (
            traced_archive)
        ATTEMPT._publish_terminal = traced_terminal
        ATTEMPT._open_completed_attempt_state = traced_open
        PROPOSER.CausalProposalCampaignSession.execute = traced_execute
        proposer = None
        try:
            proposer = PROPOSER.CausalProposalCampaignSession(
                session_nonce="persistent-causal-rank-one")
            fusion = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=temporary,
                attempt_nonce="persistent-fusion-0001", invocation_ordinal=1,
                proposal_session=proposer,
                source_mode="synthetic_regression")
            assert order == ["intent", "dispatch-fusion", "batch", "terminal"]
            assert _layout(temporary, fusion.attempt_id) == (1, 1, 1)
            fusion_terminal = fusion.terminal["body"]
            assert fusion_terminal["invocation_topology_profile"] == (
                "persistent-worker-request@v1")
            assert fusion_terminal["process_boundary_outcome"] == (
                "PROCESS_REMAINS_SESSION_SCOPED")
            assert fusion_terminal["request_dispatch_observed_after_intent"]
            assert fusion_terminal["request_normal_return_observed"]
            assert fusion_terminal["producer_launch_observed"] is False
            assert fusion_terminal["producer_zero_exit_observed"] is False
            assert fusion_terminal[
                "producer_normal_return_causally_observed"] is False
            assert fusion_terminal[
                "persistent_worker_alive_after_response_observed"] is True
            assert fusion._initial_state["intent"]["body"][
                "selected_component_bytes_bound"] is False
            assert proposer.worker_alive

            order.clear()
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                parents = fusion.verify_many(verifier_session=verifier)
                assert len(parents) == 1
                parent = parents[0]
                assert parent.receipt["body"]["outcome"] == "PROVED"
                braided = ATTEMPT.supervise_scalar_braiding(
                    parent, base_directory=temporary,
                    attempt_nonce="persistent-braiding-0002",
                    invocation_ordinal=2, proposal_session=proposer,
                    source_mode="synthetic_regression")
                assert order == [
                    "intent", "dispatch-braiding", "batch", "terminal"]
                children = braided.verify_many(
                    parent_verification=parent, verifier_session=verifier)
                assert len(children) == 1
                assert children[0].receipt["body"]["outcome"] == "PROVED"
            assert proposer.telemetry["worker_process_started_count"] == 1
            assert proposer.telemetry["request_count"] == 2
            assert proposer.next_request_ordinal == 3
            # Each completed attempt is freshly loaded once when its terminal
            # becomes visible. The first verifier consumes that exact loaded
            # capability; the two additional opens are the independent F-parent
            # freshness checks at R proposal and R verification handoffs.
            assert len(completed_opens) == 4, completed_opens
        finally:
            ATTEMPT._publish_intent = original_intent
            ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge = (
                original_archive)
            ATTEMPT._publish_terminal = original_terminal
            ATTEMPT._open_completed_attempt_state = original_open
            PROPOSER.CausalProposalCampaignSession.execute = original_execute
            if proposer is not None:
                proposer.close()

    # A worker loss after durable dispatch intent but before a valid response
    # may leave that intent only.  It must not mint an empty batch, terminal,
    # or scientific negative result.
    with tempfile.TemporaryDirectory() as temporary:
        proposer = PROPOSER.CausalProposalCampaignSession(
            session_nonce="persistent-causal-failure")
        dispatched = []

        def die_after_intent(self, _mode, _raw, *, dispatch_observer=None):
            dispatch_observer()
            dispatched.append(True)
            self._process.kill()
            self._process.wait()
            self._poison("focused worker loss after durable intent")

        PROPOSER.CausalProposalCampaignSession.execute = die_after_intent
        try:
            try:
                ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="persistent-failure-0001",
                    invocation_ordinal=1, proposal_session=proposer,
                    source_mode="synthetic_regression")
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert dispatched == [True]
                assert _layout(temporary, exc.attempt_id) == (1, 0, 0)
                operational = (
                    ATTEMPT.load_persistent_worker_exit_observation(
                        temporary, exc.attempt_id))
                assert operational["body"]["wait_status_kind"] == "SIGNAL"
                assert operational["body"]["signal_number"] == 9
                assert operational["body"]["batch_published"] is False
                assert operational["body"]["terminal_published"] is False
            else:
                raise AssertionError(
                    "persistent worker loss acquired a terminal attempt")
        finally:
            PROPOSER.CausalProposalCampaignSession.execute = original_execute
            proposer.close()

    print(
        "solver_verifier_causal_category_attempt_persistent_test: one "
        "persistent proposer served request-causal F/R attempts; each exact "
        "intent preceded its dispatch and complete batch archive, terminals "
        "did not invent worker exit, dependent verification remained archive "
        "bound, and worker loss left a nonterminal intent plus an operational "
        "returncode-or-signal and exact stderr reference")


if __name__ == "__main__":
    main()
