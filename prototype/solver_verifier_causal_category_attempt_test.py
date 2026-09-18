#!/usr/bin/env python3
"""Focused ordering, failure, and real-runtime controls for causal attempts."""

from autotqft.completion import contract as COMPLETION
import copy
from dataclasses import replace
import os
import pickle
import tempfile
from types import SimpleNamespace
from unittest.mock import Mock, patch

from autotqft.evidence import exact_json as CI
import solver_verifier_causal_category_attempt as ATTEMPT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import local_batch as LOCAL
from autotqft.completion import scalar as ADAPTER
from solver_verifier_contract_test import mint_document_body


class SimulatedCrash(RuntimeError):
    pass


def reject(action, label, expected=(TypeError, ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("causal attempt accepted " + label)


def rank_one_n(cat="causal-attempt-n-only"):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_CAUSAL_CATEGORY_ATTEMPT",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def scalar_output(outcome="COMPLETED", duplicate=True):
    rows = []
    if outcome == "COMPLETED":
        rows.append({
            "origin_id": "causal/fusion-main/point-000001",
            "spec": rank_one_n(),
        })
        if duplicate:
            rows.append({
                "origin_id": "causal/fusion-main/point-000002",
                "spec": rank_one_n(),
            })
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": "fusion",
        "execution_outcome": outcome,
        "detail": "focused causal category attempt producer return",
        "raw_engine_candidates_seen": len(rows),
        "complete_presentations": copy.deepcopy(rows),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def root_files(path):
    roots = os.path.join(path, "roots")
    if not os.path.isdir(roots):
        return []
    return sorted(name for name in os.listdir(roots) if not name.startswith("."))


def attempt_layout(base, attempt_id):
    path = ATTEMPT._attempt_directory(base, attempt_id)
    return (
        root_files(os.path.join(path, "intent")),
        root_files(os.path.join(path, "batch")),
        root_files(os.path.join(path, "terminal")),
    )


def scientific_receipt_signature(verification):
    """Compare mathematical stage disposition, not execution identities."""
    body = verification.receipt["body"]
    return (
        body["outcome"],
        tuple(
            (row["predicate_id"], row["cost_class"], row["proposition"])
            for row in body["predicate_plan"]),
        tuple(
            (row["predicate_id"], row["outcome"])
            for row in body["execution_trace"]),
    )


def exact_kernel_bytes(execution):
    schemas = {LOCAL.OBJECT.KERNEL_SCHEMA, LOCAL.CHILD_KERNEL_SCHEMA}
    return frozenset(execution.artifact_bytes(reference["artifact_id"])
        for row in execution.receipt["body"]["execution_trace"]
        for reference in row["evidence_artifacts"]
        if reference["artifact_schema"] in schemas)


def counted_local_batch(action):
    batch = ATTEMPT.LOCAL_BATCH
    counts = {"snapshot": 0, "write": 0, "runtime": 0, "launch": 0}
    originals = (
        batch._implementation_snapshot,
        batch._write_snapshot,
        batch.RUNTIME.observe,
        batch._launch_kernel_process,
    )

    def snapshot(*arguments, **keywords):
        counts["snapshot"] += 1
        return originals[0](*arguments, **keywords)

    def write(*arguments, **keywords):
        counts["write"] += 1
        return originals[1](*arguments, **keywords)

    def runtime(*arguments, **keywords):
        counts["runtime"] += 1
        return originals[2](*arguments, **keywords)

    def launch(*arguments, **keywords):
        counts["launch"] += 1
        return originals[3](*arguments, **keywords)

    (batch._implementation_snapshot, batch._write_snapshot,
     batch.RUNTIME.observe, batch._launch_kernel_process) = (
        snapshot, write, runtime, launch)
    try:
        result = action()
    finally:
        (batch._implementation_snapshot, batch._write_snapshot,
         batch.RUNTIME.observe, batch._launch_kernel_process) = originals
    return result, counts


def run_synthetic(base, nonce, output, *, ordinal=1, input_spec=None):
    original = ADAPTER.run_category_driver

    def driver(mode, _raw, _environment, *, launch_observer=None):
        assert mode == "fusion"
        assert callable(launch_observer)
        launch_observer()
        return copy.deepcopy(output)

    ADAPTER.run_category_driver = driver
    try:
        n_raw = CI.canonical_bytes(rank_one_n() if input_spec is None else input_spec)
        n_reference = REFERENCE.build(
            "causal-attempt-rank-one-n",
            "complete-exact-n-presentation@v1", n_raw)
        return ATTEMPT.supervise_scalar_fusion(
            n_reference, n_raw, base_directory=base,
            attempt_nonce=nonce, invocation_ordinal=ordinal,
            source_mode="synthetic_regression", environment={})
    finally:
        ADAPTER.run_category_driver = original


def check_recorded_verifications(attempt, verifications, role, base):
    raw, summary = ATTEMPT.summarize_verified_attempt(
        attempt, iter(verifications), role)
    with patch.object(ATTEMPT, "_open_completed_attempt_state",
                      wraps=ATTEMPT._open_completed_attempt_state) as opened:
        state, reopened = ATTEMPT.reopen_recorded_verifications(summary, base, role)
    assert opened.call_count == 1 and reopened == raw
    assert state["terminal_raw"] == CI.canonical_bytes(attempt.terminal)
    assert len(summary["verification_rows"]) == len(attempt.proposal_ids)
    reject(lambda: ATTEMPT.summarize_verified_attempt(attempt, [], role),
           "an omitted verified member")
    reject(lambda: ATTEMPT.summarize_verified_attempt(attempt, [object()], role),
           "a non-verification record")
    for field, value in (("role", "wrong"), ("verification_rows", []),
                         ("proposal_ids", []),
                         ("all_archived_proposals_locally_verified", False)):
        changed = copy.deepcopy(summary)
        changed[field] = value
        reject(lambda: ATTEMPT.reopen_recorded_verifications(changed, base, role),
               "changed recorded " + field)
    changed = copy.deepcopy(summary)
    body = changed["verification_rows"][0]["receipt"]["body"]
    body["verification_route_profile"] = "unrelated-exact-route@v1"
    body["reuse_key"] = RECEIPT.reuse_key(body)
    changed["verification_rows"][0]["receipt"] = mint_document_body(RECEIPT.SCHEMA, body)
    RECEIPT.validate_scoped(changed["verification_rows"][0]["receipt"])
    reject(lambda: ATTEMPT.reopen_recorded_verifications(changed, base, role),
           "structurally valid receipt from an unrelated verification route")
    for archive_role in ("intent", "batch", "terminal"):
        directory = os.path.join(ATTEMPT._attempt_directory(base, attempt.attempt_id),
                                 archive_role, "objects")
        target = os.path.join(directory, sorted(os.listdir(directory))[0])
        saved = os.path.join(base, "absent-record-object")
        os.replace(target, saved)
        try:
            reject(lambda: ATTEMPT.reopen_recorded_verifications(summary, base, role),
                   "record with missing " + archive_role,
                   expected=(ATTEMPT.CausalCategoryAttemptRejected,))
        finally:
            os.replace(saved, target)
    return summary


def check_braided_search():
    """Preserve ordered existence search, complete batches and nonterminals."""
    from autotqft.verification import environment as ENVIRONMENT
    import causal_discovery_positive_test as FIXTURE

    raw = CI.canonical_bytes(FIXTURE._vec_z2())
    reference = REFERENCE.build(
        "direct-braided-search-input", "complete-exact-n-presentation@v1", raw)
    forbidden = ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT | ENVIRONMENT.PRIOR_PRODUCT_ENVIRONMENT
    hostile = dict(os.environ, **{name: "forbidden-answer-key" for name in forbidden})
    with tempfile.TemporaryDirectory() as root:
        def search(stem):
            return ATTEMPT.find_braided_positive(reference, raw,
                base_directory=os.path.join(root, stem), attempt_nonce=stem,
                environment=hostile)

        # Control-only doubles: no mathematical result is qualified here.
        negative = SimpleNamespace(receipt={"body": {"outcome": "DISPROVED"}})
        parents = [SimpleNamespace(receipt={"body": {"outcome": "PROVED"}})
                   for _ in range(3)]
        positive = SimpleNamespace(receipt={"body": {"outcome": "PROVED"}})
        fusion = SimpleNamespace(verify_many=Mock(return_value=(negative, *parents)))
        children = [SimpleNamespace(verify_many=Mock(return_value=rows))
                    for rows in ((negative,), (negative, positive, negative))]
        with patch.object(ATTEMPT.ADAPTER, 'CausalProposalCampaignSession') as proposer, \
                patch.object(ATTEMPT.LOCAL_CAMPAIGN, 'LocalVerificationCampaignSession') as verifier, \
                patch.object(ATTEMPT, 'supervise_scalar_fusion', return_value=fusion) as f, \
                patch.object(ATTEMPT, 'supervise_scalar_braiding', side_effect=children) as r:
            result = search('ordered')
            assert result['selected'] == (parents[1], positive)
            assert result['fusion_verifications'] == (negative, *parents)
            assert [x['parent_verification_ordinal'] for x in result['braiding_attempts']] == [2, 3]
            assert [len(x['verifications']) for x in result['braiding_attempts']] == [1, 3]
            assert [call.args[0] for call in r.call_args_list] == parents[:2]
            for call in [f.call_args, *r.call_args_list]:
                assert not forbidden.intersection(call.kwargs['environment'])
            assert proposer.return_value.__exit__.call_count == 1
            verifier.assert_not_called()
            # No returned F witnesses is not an empty-locus theorem.
            fusion.verify_many.return_value = ()
            r.reset_mock()
            empty = search('empty')
            assert empty['selected'] is None and empty['braiding_attempts'] == []
            r.assert_not_called()
            failure = ATTEMPT.CausalCategoryAttemptNonterminal('interrupted', 'intent', 'manifest')
            f.side_effect = failure
            reject(lambda: search('nonterminal'), 'interruption as a search result',
                   (ATTEMPT.CausalCategoryAttemptNonterminal,))
            assert failure.scientific_verdict is None
            assert proposer.return_value.__exit__.call_count == 3
            verifier.assert_not_called()

        if not (os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT')):
            return
        launches = []
        original = ATTEMPT.ADAPTER._launch_worker
        def launch(*args, **kwargs):
            assert not forbidden.intersection(kwargs['environment'])
            launches.append(True)
            return original(*args, **kwargs)
        with patch.object(ATTEMPT.ADAPTER, '_launch_worker', side_effect=launch), \
                patch.object(ATTEMPT.LOCAL_CAMPAIGN, '_launch_worker',
                             side_effect=AssertionError('selected Python search started a verifier worker')), \
                patch.object(ATTEMPT.LOCAL_BATCH, '_launch_kernel_process',
                             side_effect=AssertionError('selected Python search started a native batch')):
            result = search('real')
        assert len(launches) == 1
        parent, child = result['selected']
        assert parent.receipt['body']['outcome'] == child.receipt['body']['outcome'] == 'PROVED'
        assert child.receipt['body']['parent_receipt_ids'] == [parent.receipt['receipt_id']]
        assert len(result['fusion_verifications']) == 2
        assert len(result['braiding_attempts']) == 1
        assert len(result['braiding_attempts'][0]['verifications']) == 2
        batches = [(result['fusion_attempt'], result['fusion_verifications'], 'fusion')]
        batches += [(x['attempt'], x['verifications'], 'braiding') for x in result['braiding_attempts']]
        with patch('subprocess.Popen', side_effect=AssertionError('old read ran mathematics')):
            for attempt, verifications, role in batches:
                raws, summary = ATTEMPT.summarize_verified_attempt(attempt, verifications, role)
                ATTEMPT.validate_verification_summary(summary, role)
                _, reopened = ATTEMPT.reopen_recorded_verifications(summary, os.path.join(root, 'real'), role)
                assert raws == reopened
                for mutation in ('omit', 'reorder', 'duplicate', 'role'):
                    changed = copy.deepcopy(summary)
                    rows = changed['verification_rows']
                    if mutation == 'omit':
                        rows.pop()
                    elif mutation == 'reorder':
                        rows.reverse()
                    elif mutation == 'duplicate':
                        changed['proposal_ids'][1] = changed['proposal_ids'][0]
                    else:
                        changed['role'] = 'not-a-verification-role'
                    reject(lambda: ATTEMPT.validate_verification_summary(changed, role), mutation)
                bad = copy.deepcopy(summary)
                bad['verification_rows'][0]['selection_qualification'] = {}
                reject(lambda: ATTEMPT.reopen_recorded_verifications(bad, os.path.join(root, 'real'), role),
                       'altered archived membership')
        reject(lambda: search('real'), 'reuse of completed search output')

        execute = ATTEMPT.ADAPTER.CausalProposalCampaignSession.execute
        def interrupt(self, mode, raw, *, dispatch_observer=None, progress_observer=None):
            if mode == 'fusion':
                return execute(self, mode, raw, dispatch_observer=dispatch_observer,
                               progress_observer=progress_observer)
            self._request_ordinal += 1
            dispatch_observer()
            self._poison('synthetic dependent R interruption after intent')
        with patch.object(ATTEMPT.ADAPTER.CausalProposalCampaignSession, 'execute', interrupt):
            try:
                search('interrupted')
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert exc.scientific_verdict is None
                intent, batch, terminal = attempt_layout(os.path.join(root, 'interrupted'), exc.attempt_id)
                assert intent and not batch and not terminal
            else:
                raise AssertionError('R interruption was promoted to a completed search')
    print('DIRECT_BRAIDED_SEARCH_PASS ordered_whole_batches_parent_binding_nonterminal_original_reads')


def main():
    for function, args in ((ATTEMPT.supervise_scalar_fusion, (None, b"")),
                           (ATTEMPT.supervise_scalar_braiding, (object(),))):
        for full_domain, session in ((None, None), (1, None), ("true", None), (True, object())):
            reject(lambda: function(*args, base_directory="unused", attempt_nonce="guard",
                invocation_ordinal=1, full_domain=full_domain, proposal_session=session),
                "invalid finite-domain selection/topology", (ATTEMPT.CausalCategoryAttemptRejected,))
    check_braided_search()
    # A locator may outlive any of its physical roots, even before first use.
    # Never let a cached initial state or a copied locator bypass the
    # three-root join.  No verifier may launch on these corrupted attempts.
    with tempfile.TemporaryDirectory() as temporary:
        original = run_synthetic(
            temporary, "first-use-freshness", scalar_output())
        # Generic closure profiles check exact bytes and dependencies; an
        # attempt reader additionally binds the document's own root identity.
        for role, registry, reader in (
                ("intent", ATTEMPT._intent_registry(), ATTEMPT._validate_loaded_intent_closure),
                ("batch", ATTEMPT.BATCH_ARCHIVE.compile_normal_return_batch_archive_profile_registry_candidate(),
                 ATTEMPT.BATCH_ARCHIVE._state_from_loaded_closure),
                ("terminal", ATTEMPT._terminal_registry(), None)):
            manifest_id = (original.terminal_manifest_id if role == "terminal" else
                           original.terminal["body"][role + "_archive_manifest_id"])
            loaded = ATTEMPT.CLOSURE.load_archive(os.path.join(
                ATTEMPT._attempt_directory(temporary, original.attempt_id), role), manifest_id, registry)
            root_id, = loaded.root_ids
            reference = loaded.artifact_reference(root_id)
            alias = REFERENCE.build("alias-" + root_id, reference["artifact_schema"],
                                    loaded.artifact_bytes(root_id))
            assignments = [(loaded.artifact_reference(key), loaded.artifact_bytes(key))
                           for key in loaded.artifact_ids if key not in (root_id, registry.reference["artifact_id"])]
            renamed, _ = ATTEMPT.CLOSURE.build_and_resolve_closure(
                [alias], [*assignments, (alias, loaded.artifact_bytes(root_id))], registry)
            if reader is not None:
                reject(lambda: reader(renamed), role + " root identity alias", expected=(ValueError,))
            else:
                load = ATTEMPT.CLOSURE.load_archive
                with patch.object(ATTEMPT.CLOSURE, "load_archive", side_effect=lambda path, *args, **kwargs:
                                  renamed if os.path.basename(path) == "terminal" else load(path, *args, **kwargs)):
                    reject(lambda: ATTEMPT.load_completed_attempt(
                        temporary, original.attempt_id, renamed.manifest_id),
                        "terminal root identity alias", expected=(ATTEMPT.CausalCategoryAttemptRejected,))
        operations = (
            lambda handle: handle.reopen_intent(),
            lambda handle: handle.reopen_proposal_batch(),
            lambda handle: handle.qualify_many(),
            lambda handle: handle.verify_one(handle.proposal_ids[0]),
            lambda handle: handle.verify_many(),
        )

        def forbidden_verifier(*_args, **_kwargs):
            raise AssertionError("invalid physical attempt reached a verifier")

        with patch.object(LOCAL.OBJECT, "execute_closed_presentation", forbidden_verifier), \
                patch.object(LOCAL, "execute_braided_child_presentation", forbidden_verifier), \
                patch.object(ATTEMPT.LOCAL_BATCH, "execute_primary_batch", forbidden_verifier), \
                patch.object(ATTEMPT.LOCAL_BATCH, "execute_braided_child_batch", forbidden_verifier):
            for role in ("intent", "batch", "terminal"):
                directory = os.path.join(
                    ATTEMPT._attempt_directory(temporary, original.attempt_id),
                    role, "objects")
                target = os.path.join(directory, sorted(os.listdir(directory))[0])
                saved = os.path.join(temporary, "temporarily-absent-object")
                for operation in operations:
                    handle = ATTEMPT.load_completed_attempt(
                        temporary, original.attempt_id, original.terminal_manifest_id)
                    copied = pickle.loads(pickle.dumps(handle))
                    os.replace(target, saved)
                    try:
                        reject(lambda: operation(handle),
                            "first use after " + role + " object loss",
                            expected=(ATTEMPT.CausalCategoryAttemptRejected,))
                        reject(lambda: operation(copied),
                            "copied locator after " + role + " object loss",
                            expected=(ATTEMPT.CausalCategoryAttemptRejected,))
                    finally:
                        os.replace(saved, target)

    # A complete invocation publishes intent, batch, then terminal; no
    # verifier is available during this proposal-only transaction.
    with tempfile.TemporaryDirectory() as temporary:
        order = []
        original_intent = ATTEMPT._publish_intent
        original_driver = ADAPTER.run_category_driver
        original_archive = ATTEMPT.BATCH_ARCHIVE.archive_batch
        original_terminal = ATTEMPT._publish_terminal
        original_object = LOCAL.OBJECT.execute_closed_presentation
        original_child = LOCAL.execute_braided_child_presentation
        original_validate = ADAPTER.validate_category_output
        checked_return = Mock(wraps=original_validate)

        def traced_intent(*args, **kwargs):
            result = original_intent(*args, **kwargs)
            order.append("intent")
            return result

        def traced_driver(mode, _raw, _environment, *, launch_observer=None):
            assert mode == "fusion"
            launch_observer()
            order.append("launch")
            return scalar_output()

        def traced_archive(*args, **kwargs):
            assert checked_return.call_count == 1
            result = original_archive(*args, **kwargs)
            order.append("batch")
            return result

        def traced_terminal(*args, **kwargs):
            result = original_terminal(*args, **kwargs)
            order.append("terminal")
            return result

        def verifier_forbidden(*_args, **_kwargs):
            raise AssertionError("verifier ran before causal terminal handoff")

        ATTEMPT._publish_intent = traced_intent
        ADAPTER.run_category_driver = traced_driver
        ATTEMPT.BATCH_ARCHIVE.archive_batch = (
            traced_archive)
        ATTEMPT._publish_terminal = traced_terminal
        LOCAL.OBJECT.execute_closed_presentation = verifier_forbidden
        LOCAL.execute_braided_child_presentation = verifier_forbidden
        ADAPTER.validate_category_output = checked_return
        try:
            n_raw = CI.canonical_bytes(rank_one_n())
            n_reference = REFERENCE.build(
                "causal-attempt-rank-one-n",
                "complete-exact-n-presentation@v1", n_raw)
            completed = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=temporary,
                attempt_nonce="success-0001", invocation_ordinal=1,
                source_mode="synthetic_regression", environment={})
        finally:
            ATTEMPT._publish_intent = original_intent
            ADAPTER.run_category_driver = original_driver
            ATTEMPT.BATCH_ARCHIVE.archive_batch = (
                original_archive)
            ATTEMPT._publish_terminal = original_terminal
            LOCAL.OBJECT.execute_closed_presentation = original_object
            LOCAL.execute_braided_child_presentation = original_child
            ADAPTER.validate_category_output = original_validate

        assert order == ["intent", "launch", "batch", "terminal"]
        assert tuple(len(values) for values in attempt_layout(
            temporary, completed.attempt_id)) == (1, 1, 1)
        terminal = completed.terminal
        body = terminal["body"]
        assert body["producer_normal_return_causally_observed"] is True
        assert body["complete_batch_archived_before_terminal"] is True
        assert body["fresh_batch_archive_replayed_before_terminal"] is True
        assert body["category_verifier_invoked_before_terminal"] is False
        assert completed.causal_invocation_provenance_authority is False
        assert completed.scientific_authority is False
        assert completed.release_authority is False
        assert completed.writer_authority is False
        assert completed.product_authority is False
        assert len(completed.proposal_ids) == 1
        qualifications = completed.qualify_many()
        assert len(qualifications) == 1
        assert qualifications[0]["body"]["selected_origin_count"] == 2
        assert qualifications[0]["body"][
            "producer_normal_return_causally_established"] is False
        def forbidden_reopen_work(*_arguments, **_keywords):
            raise AssertionError(
                "proposal-batch reopen launched producer or verifier work")

        original_producer = ADAPTER.run_category_driver
        original_verifier = ATTEMPT.LOCAL_BATCH.execute_primary_batch
        try:
            ADAPTER.run_category_driver = forbidden_reopen_work
            ATTEMPT.LOCAL_BATCH.execute_primary_batch = forbidden_reopen_work
            reopened_batch = completed.reopen_proposal_batch()
        finally:
            ADAPTER.run_category_driver = original_producer
            ATTEMPT.LOCAL_BATCH.execute_primary_batch = original_verifier
        assert type(reopened_batch) is COMPLETION.MaterializedProposalBatch
        assert reopened_batch.proposal_ids == completed.proposal_ids
        assert completed.scientific_authority is False
        reject(
            lambda: ATTEMPT.reopen_completed_attempt_proposal_batch(object()),
            "a forged completed-attempt proposal batch")
        # This complete rational N/F input uses the qualified Python checker;
        # archive coalescing must not retain an unused native batch launch.
        with patch("subprocess.Popen", side_effect=AssertionError(
                "selected archived N/F launched a native verifier")):
            coalesced_batch, counts = counted_local_batch(
                lambda: completed.verify_many())
            assert len(coalesced_batch) == 1
            assert coalesced_batch[0].qualification["body"][
                "selected_origin_count"] == 2
            assert coalesced_batch[0].receipt["body"]["outcome"] == "PROVED"
            assert counts == {
                "snapshot": 0, "write": 0, "runtime": 1, "launch": 0}, counts
        copied = pickle.loads(pickle.dumps(completed))
        assert copied.terminal == completed.terminal
        assert copied.reopen_intent() == completed.reopen_intent()
        reject(lambda: replace(copied, _terminal_raw=b"{}").qualify_many(),
               "copied locator with altered terminal")
        reject(lambda: setattr(copied, "attempt_id", "altered"), "mutable locator",
               expected=(AttributeError,))

        with patch.object(ATTEMPT.BATCH_ARCHIVE, "replay_normal_return",
                wraps=ATTEMPT.BATCH_ARCHIVE.replay_normal_return) as replay, \
                patch.object(ATTEMPT.CLOSURE, "load_archive",
                wraps=ATTEMPT.CLOSURE.load_archive) as load:
            reopened = ATTEMPT.load_completed_attempt(
                temporary, completed.attempt_id, completed.terminal_manifest_id)
            assert replay.call_count == 1
            assert load.call_count == 3
        assert reopened.terminal == completed.terminal
        assert reopened.proposal_ids == completed.proposal_ids
        assert reopened.reopen_proposal_batch().bundle == reopened_batch.bundle

        # An exact retry must carry a new nonce/attempt identity.  Reusing the
        # same identity is rejected before a second producer launch.
        calls = {"producer": 0}
        original_driver = ADAPTER.run_category_driver

        def should_not_launch(*_args, **_kwargs):
            calls["producer"] += 1
            raise AssertionError("duplicate attempt identity launched producer")

        ADAPTER.run_category_driver = should_not_launch
        try:
            reject(
                lambda: ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="success-0001", invocation_ordinal=1,
                    source_mode="synthetic_regression", environment={}),
                "a reused attempt nonce/identity")
        finally:
            ADAPTER.run_category_driver = original_driver
        assert calls["producer"] == 0

        # The terminal loader must fail closed if the independently archived
        # batch object set becomes corrupt or unavailable.
        batch_objects = os.path.join(
            ATTEMPT._attempt_directory(temporary, completed.attempt_id),
            "batch", "objects")
        object_path = os.path.join(batch_objects, sorted(os.listdir(batch_objects))[0])
        with open(object_path, "r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        reject(
            lambda: ATTEMPT.load_completed_attempt(
                temporary, completed.attempt_id,
                completed.terminal_manifest_id),
            "a corrupt batch archive")
        reject(
            lambda: completed.reopen_proposal_batch(),
            "a corrupt completed-attempt proposal batch")

    # A typed non-normal producer outcome retains only the prelaunch intent.
    for outcome in ("UNSUPPORTED", "IMPLEMENTATION_FAILURE"):
        with tempfile.TemporaryDirectory() as temporary:
            try:
                run_synthetic(
                    temporary, "nonnormal-" + outcome.lower(),
                    scalar_output(outcome, duplicate=False))
            except ATTEMPT.CausalCategoryAttemptNoNormalReturn as exc:
                assert exc.scientific_verdict is None
                assert exc.release_authority is False
                assert attempt_layout(temporary, exc.attempt_id) == ([
                    *attempt_layout(temporary, exc.attempt_id)[0]], [], [])
                assert len(attempt_layout(temporary, exc.attempt_id)[0]) == 1
            else:
                raise AssertionError(outcome + " became a normal-return root")

    # A process failure after launch is NONTERMINAL and cannot publish batch
    # or terminal roots.
    with tempfile.TemporaryDirectory() as temporary:
        original = ADAPTER.run_category_driver

        def process_failure(_mode, _raw, _environment, *, launch_observer=None):
            launch_observer()
            raise SimulatedCrash("producer process interrupted")

        ADAPTER.run_category_driver = process_failure
        try:
            n_raw = CI.canonical_bytes(rank_one_n())
            n_reference = REFERENCE.build(
                "causal-attempt-rank-one-n",
                "complete-exact-n-presentation@v1", n_raw)
            try:
                ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="process-stop-0001", invocation_ordinal=1,
                    source_mode="synthetic_regression", environment={})
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert tuple(len(values) for values in attempt_layout(
                    temporary, exc.attempt_id)) == (1, 0, 0)
            else:
                raise AssertionError("process interruption became terminal")
        finally:
            ADAPTER.run_category_driver = original

    # A failure before the batch root leaves no selection-eligible root.
    with tempfile.TemporaryDirectory() as temporary:
        original_driver = ADAPTER.run_category_driver
        original_archive = ATTEMPT.BATCH_ARCHIVE.archive_batch

        def driver(mode, _raw, _environment, *, launch_observer=None):
            assert mode == "fusion"
            launch_observer()
            return scalar_output(duplicate=False)

        def batch_failure(_self, *_args, **_kwargs):
            raise SimulatedCrash("before batch root")

        ADAPTER.run_category_driver = driver
        ATTEMPT.BATCH_ARCHIVE.archive_batch = (
            batch_failure)
        try:
            n_raw = CI.canonical_bytes(rank_one_n())
            n_reference = REFERENCE.build(
                "causal-attempt-rank-one-n",
                "complete-exact-n-presentation@v1", n_raw)
            try:
                ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="batch-stop-0001", invocation_ordinal=1,
                    source_mode="synthetic_regression", environment={})
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert tuple(len(values) for values in attempt_layout(
                    temporary, exc.attempt_id)) == (1, 0, 0)
            else:
                raise AssertionError("pre-batch-root stop became terminal")
        finally:
            ADAPTER.run_category_driver = original_driver
            ATTEMPT.BATCH_ARCHIVE.archive_batch = (
                original_archive)

    # A failure after the batch root but before terminal retains the proposal
    # batch but does not close the outer causal attempt.
    with tempfile.TemporaryDirectory() as temporary:
        original_driver = ADAPTER.run_category_driver
        original_terminal = ATTEMPT._publish_terminal

        def driver(mode, _raw, _environment, *, launch_observer=None):
            assert mode == "fusion"
            launch_observer()
            return scalar_output(duplicate=False)

        def terminal_failure(*_args, **_kwargs):
            raise SimulatedCrash("before terminal root")

        ADAPTER.run_category_driver = driver
        ATTEMPT._publish_terminal = terminal_failure
        try:
            n_raw = CI.canonical_bytes(rank_one_n())
            n_reference = REFERENCE.build(
                "causal-attempt-rank-one-n",
                "complete-exact-n-presentation@v1", n_raw)
            try:
                ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="terminal-stop-0001", invocation_ordinal=1,
                    source_mode="synthetic_regression", environment={})
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert tuple(len(values) for values in attempt_layout(
                    temporary, exc.attempt_id)) == (1, 1, 0)
            else:
                raise AssertionError("pre-terminal-root stop became terminal")
        finally:
            ADAPTER.run_category_driver = original_driver
            ATTEMPT._publish_terminal = original_terminal

    # Finally exercise an actual Julia producer process when the permanent
    # runtime is configured; this is the causal observation, not a mocked
    # producer-shaped byte test.
    if os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"):
        with tempfile.TemporaryDirectory() as temporary:
            n_raw = CI.canonical_bytes(rank_one_n("real-runtime-n-only"))
            n_reference = REFERENCE.build(
                "causal-attempt-real-rank-one-n",
                "complete-exact-n-presentation@v1", n_raw)
            real = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=temporary,
                attempt_nonce="real-runtime-0001", invocation_ordinal=1,
                source_mode="synthetic_regression")
            assert tuple(len(values) for values in attempt_layout(
                temporary, real.attempt_id)) == (1, 1, 1)
            assert real.terminal["body"][
                "producer_normal_return_causally_observed"] is True
            assert len(real.qualify_many()) == len(real.proposal_ids) == 1
            fusion_verification = real.verify_one(real.proposal_ids[0])
            assert isinstance(
                fusion_verification,
                ATTEMPT.ArchiveQualifiedProposalVerification)
            assert fusion_verification.verification_after_complete_archive_observed
            assert fusion_verification.receipt["body"]["outcome"] == "PROVED"
            check_recorded_verifications(
                real, [fusion_verification], "fusion", temporary)
            f_reference = fusion_verification.receipt["body"]["subject"]
            foreign_output = scalar_output()
            for row in foreign_output["complete_presentations"]:
                row["spec"] = CI.loads_exact_json(fusion_verification.execution.artifact_bytes(
                    f_reference["artifact_id"]).decode("utf-8"))
            foreign = run_synthetic(temporary, "foreign-record-owner", foreign_output,
                                    input_spec=rank_one_n("real-runtime-n-only"))
            assert foreign.proposal_ids == real.proposal_ids
            reject(lambda: ATTEMPT.summarize_verified_attempt(
                foreign, [fusion_verification], "fusion"),
                "verification from another attempt with identical proposal bytes")
            f_oracle = LOCAL.OBJECT.execute_closed_presentation(
                f_reference, fusion_verification.execution.artifact_bytes(
                    f_reference["artifact_id"]), "fusion_category")
            assert exact_kernel_bytes(f_oracle) == exact_kernel_bytes(
                fusion_verification.execution)
            assert [
                row["cost_class"]
                for row in fusion_verification.receipt["body"]["predicate_plan"]
            ] == ["C0_contract_bytes", "C4_global_coherence"]
            assert fusion_verification.archive_observation_authority is False
            assert fusion_verification.scientific_authority is False
            opened = []
            original_open = ATTEMPT._open_completed_attempt_state
            index_builds = []
            original_selection_indexes = ATTEMPT.BATCH_ARCHIVE._selection_indexes

            def counted_open(*arguments, **keywords):
                opened.append(arguments)
                return original_open(*arguments, **keywords)

            def counted_selection_indexes(*arguments, **keywords):
                index_builds.append(arguments)
                return original_selection_indexes(*arguments, **keywords)

            ATTEMPT._open_completed_attempt_state = counted_open
            ATTEMPT.BATCH_ARCHIVE._selection_indexes = (
                counted_selection_indexes)
            try:
                fusion_batch = real.verify_many()
            finally:
                ATTEMPT._open_completed_attempt_state = original_open
                ATTEMPT.BATCH_ARCHIVE._selection_indexes = (
                    original_selection_indexes)
            assert len(opened) == 1
            assert len(index_builds) == 1
            assert len(fusion_batch) == 1
            assert fusion_batch[0].proposal_id == fusion_verification.proposal_id
            assert fusion_batch[0].qualification == fusion_verification.qualification
            assert scientific_receipt_signature(
                fusion_batch[0]) == scientific_receipt_signature(
                    fusion_verification)
            assert fusion_batch[0].receipt["body"][
                "verification_route_profile"] == (
                    "exact-scalar-closed-object@v1")
            assert real.verify_many([]) == ()

            def forbidden_open(*_arguments, **_keywords):
                raise AssertionError(
                    "cheap multi-verification rejection opened an archive")

            ATTEMPT._open_completed_attempt_state = forbidden_open
            try:
                reject(
                    lambda: real.verify_many([
                        real.proposal_ids[0], real.proposal_ids[0]]),
                    "a repeated multi-verification proposal")
                reject(
                    lambda: real.verify_many(iter(real.proposal_ids)),
                    "a caller-controlled multi-verification iterator")
            finally:
                ATTEMPT._open_completed_attempt_state = original_open
            reject(
                lambda: real.verify_many(["proposal-outside-archive"]),
                "an out-of-archive multi-verification proposal")
            reject(
                lambda: pickle.dumps(fusion_verification),
                "serializable archive-qualified verification")
            reject(
                lambda: ATTEMPT.supervise_scalar_braiding(
                    fusion_verification.execution,
                    base_directory=temporary,
                    attempt_nonce="naked-parent-0001",
                    invocation_ordinal=2,
                    source_mode="synthetic_regression"),
                "a naked in-memory F execution as an R parent")

            braided = ATTEMPT.supervise_scalar_braiding(
                fusion_verification, base_directory=temporary,
                attempt_nonce="real-runtime-r-0001", invocation_ordinal=2,
                source_mode="synthetic_regression")
            assert tuple(len(values) for values in attempt_layout(
                temporary, braided.attempt_id)) == (1, 1, 1)
            assert len(braided.proposal_ids) == 1
            reject(
                lambda: ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                    braided, fusion_verification),
                "a direct one-child R search promoted to family exhaustion")
            braided_state = ATTEMPT._open_completed_attempt_state(
                temporary, braided.attempt_id,
                braided.terminal_manifest_id)
            parent_binding = braided_state["intent"]["body"][
                "upstream_parent_binding"]
            assert parent_binding["parent_attempt_id"] == real.attempt_id
            assert parent_binding["parent_presentation"] == (
                fusion_verification.receipt["body"]["subject"])
            assert parent_binding["positive_parent_receipt"] == (
                RECEIPT.document_reference(fusion_verification.receipt, primary_only=False))
            reject(
                lambda: braided.verify_one(
                    braided.proposal_ids[0],
                    parent_verification=fusion_verification.execution),
                "a naked in-memory F execution at the R verifier handoff")
            braided_verification = braided.verify_one(
                braided.proposal_ids[0],
                parent_verification=fusion_verification)
            braided_receipt = braided_verification.receipt
            assert braided_receipt["body"]["outcome"] == "PROVED"
            check_recorded_verifications(
                braided, [braided_verification], "braiding", temporary)
            r_reference = braided_receipt["body"]["subject"]
            r_oracle = LOCAL.execute_braided_child_presentation(
                fusion_verification.execution, r_reference,
                braided_verification.execution.artifact_bytes(
                    r_reference["artifact_id"]))
            assert exact_kernel_bytes(r_oracle) == exact_kernel_bytes(
                braided_verification.execution)
            assert scientific_receipt_signature(f_oracle) == scientific_receipt_signature(
                fusion_verification)
            assert scientific_receipt_signature(r_oracle) == scientific_receipt_signature(
                braided_verification)
            assert braided_receipt["body"]["parent_receipt_ids"] == [
                fusion_verification.receipt["receipt_id"]]
            assert [
                row["cost_class"]
                for row in braided_receipt["body"]["predicate_plan"]
            ] == [
                "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
            assert all(
                row["cost_class"] != "C4_global_coherence"
                for row in braided_receipt["body"]["predicate_plan"])
            braided_batch = braided.verify_many(
                parent_verification=fusion_verification)
            assert len(braided_batch) == 1
            assert scientific_receipt_signature(
                braided_batch[0]) == scientific_receipt_signature(
                    braided_verification)
            assert braided_batch[0].receipt["body"][
                "verification_route_profile"] == (
                    "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1")
            assert braided_batch[0].receipt["body"]["fresh_process"] is False

            class ForgedVerification(
                    ATTEMPT.ArchiveQualifiedProposalVerification):
                pass

            forged = object.__new__(ForgedVerification)
            reject(
                lambda: ATTEMPT.supervise_scalar_braiding(
                    forged, base_directory=temporary,
                    attempt_nonce="forged-subclass-0001",
                    invocation_ordinal=3,
                    source_mode="synthetic_regression"),
                "an archive-qualified verification subclass")

            original_qualification_raw = fusion_verification._qualification_raw
            object.__setattr__(
                fusion_verification, "_qualification_raw",
                original_qualification_raw + b" ")
            try:
                reject(
                    lambda: ATTEMPT.supervise_scalar_braiding(
                        fusion_verification, base_directory=temporary,
                        attempt_nonce="mutated-parent-0001",
                        invocation_ordinal=3,
                        source_mode="synthetic_regression"),
                    "a mutated upstream selection qualification")
            finally:
                object.__setattr__(
                    fusion_verification, "_qualification_raw",
                    original_qualification_raw)

            parent_batch_objects = os.path.join(
                ATTEMPT._attempt_directory(temporary, real.attempt_id),
                "batch", "objects")
            parent_object_path = os.path.join(
                parent_batch_objects,
                sorted(os.listdir(parent_batch_objects))[0])
            with open(parent_object_path, "r+b") as handle:
                first = handle.read(1)
                handle.seek(0)
                handle.write(b"X" if first != b"X" else b"Y")
                handle.flush()
                os.fsync(handle.fileno())
            reject(
                lambda: ATTEMPT.supervise_scalar_braiding(
                    fusion_verification, base_directory=temporary,
                    attempt_nonce="corrupt-parent-0001",
                    invocation_ordinal=3,
                    source_mode="synthetic_regression"),
                "a corrupt upstream F batch archive")

    print(
        "solver_verifier_causal_category_attempt_test: prelaunch intent is "
        "published before one observed producer launch; COMPLETED normal "
        "returns are archived whole before a terminal root and fresh reopen, "
        "one immutable reload can feed one subject-accounted exact local "
        "verification batch, "
        "duplicate origins survive coalescing, non-normal/process/batch/terminal "
        "stops remain NONTERMINAL, retry identities cannot be reused, corrupt "
        "archives fail closed, and no causality/scientific/release/writer/product "
        "authority is granted; when configured, a real Julia rank-one "
        "F->archive->verify->R->archive->dependent-verify chain preserves "
        "old-oracle scientific stage outcomes, never replays C4 inside the "
        "dependent child, and keeps an exact terminal/selection/presentation/"
        "receipt parent binding")


if __name__ == "__main__":
    main()
