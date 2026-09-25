#!/usr/bin/env python3
"""Complete scalar request/batch ordering, parent joins and exact verification."""

from autotqft.completion import contract as COMPLETION
import copy
from dataclasses import replace
import os
import pickle
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from autotqft.evidence import exact_json as CI
from autotqft.search import scalar_attempt as ATTEMPT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import local_batch as LOCAL
from autotqft.verification import closed_object as OBJECT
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
        "mode": "fusion",
        "execution_outcome": outcome,
        "detail": "focused causal category attempt producer return",
        "raw_engine_candidates_seen": len(rows),
        "complete_presentations": copy.deepcopy(rows),
    }


def root_files(path):
    roots = os.path.join(path, "roots")
    return sorted(os.listdir(roots)) if os.path.isdir(roots) else []


def attempt_layout(base, attempt_id):
    path = ATTEMPT._attempt_directory(base, attempt_id)
    return ([ATTEMPT.RECORD_FILE] if os.path.isfile(os.path.join(path, ATTEMPT.RECORD_FILE)) else [],
            root_files(os.path.join(path, "batch")))


def retained_paths(base, attempt):
    path = ATTEMPT._attempt_directory(base, attempt.attempt_id)
    objects = os.path.join(path, "batch", "objects")
    return [os.path.join(path, ATTEMPT.RECORD_FILE),
            *[os.path.join(objects, name) for name in sorted(os.listdir(objects))]]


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
    schemas = {OBJECT.KERNEL_SCHEMA, OBJECT.CHILD_KERNEL_SCHEMA}
    return frozenset(execution.artifact_bytes(reference["artifact_id"])
        for row in execution.receipt["body"]["execution_trace"]
        for reference in row["evidence_artifacts"]
        if reference["artifact_schema"] in schemas)


def counted_local_batch(action):
    batch = ATTEMPT.LOCAL_BATCH
    counts = {"snapshot": 0, "write": 0, "runtime": 0, "launch": 0}
    originals = (
        batch.snapshot_implementation,
        batch._write_snapshot,
        batch.RUNTIME.observe,
        batch._launch_worker,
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

    (batch.snapshot_implementation, batch._write_snapshot,
     batch.RUNTIME.observe, batch._launch_worker) = (
        snapshot, write, runtime, launch)
    try:
        result = action()
    finally:
        (batch.snapshot_implementation, batch._write_snapshot,
         batch.RUNTIME.observe, batch._launch_worker) = originals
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
    raw, summary = ATTEMPT.summarize_verified_attempt(attempt, iter(verifications), role)
    with patch.object(ATTEMPT, "_open_completed_attempt_state",
                      wraps=ATTEMPT._open_completed_attempt_state) as opened:
        state, reopened = ATTEMPT.reopen_recorded_verifications(summary, base, role)
    assert opened.call_count == 1 and reopened == raw
    assert state["record_raw"] == CI.canonical_bytes(attempt.record)
    assert len(summary["receipts"]) == len(attempt.proposal_ids)
    assert set(summary) == {"attempt_record_reference", "proposal_bundle", "receipts"}
    for rows in ([], [object()]):
        reject(lambda: ATTEMPT.summarize_verified_attempt(attempt, rows, role),
               "omitted or non-verification member")
    for field, value in (("receipts", []), ("attempt_record_reference", {}),
                         ("proposal_bundle", {})):
        changed = copy.deepcopy(summary)
        changed[field] = value
        reject(lambda: ATTEMPT.reopen_recorded_verifications(changed, base, role),
               "changed recorded " + field)
    changed = copy.deepcopy(summary)
    body = changed["receipts"][0]["body"]
    body["verification_route_profile"] = "unrelated-exact-route@v1"
    changed["receipts"][0] = mint_document_body(RECEIPT.SCHEMA, body)
    RECEIPT.validate_scoped(changed["receipts"][0])
    reject(lambda: ATTEMPT.reopen_recorded_verifications(changed, base, role),
           "valid receipt from unrelated route")
    for target in retained_paths(base, attempt):
        saved = os.path.join(base, "absent-record-object")
        os.replace(target, saved)
        try:
            reject(lambda: ATTEMPT.reopen_recorded_verifications(summary, base, role),
                   "record with missing bytes", (ATTEMPT.ScalarAttemptRejected,))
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
        negative = SimpleNamespace(proposal_id="negative",
                                   receipt={"body": {"outcome": "DISPROVED"}})
        other_negative = SimpleNamespace(proposal_id="other-negative",
                                         receipt=negative.receipt)
        parents = [SimpleNamespace(proposal_id="parent-%s" % i,
                   receipt={"body": {"outcome": "PROVED"}}) for i in range(3)]
        positive = SimpleNamespace(proposal_id="positive",
                                   receipt={"body": {"outcome": "PROVED"}})
        other_positive = SimpleNamespace(proposal_id="other-positive", receipt=positive.receipt)

        def attempt(rows, occurrences=None):
            return SimpleNamespace(verify_many=Mock(return_value=tuple(rows)),
                reopen_proposal_batch=Mock(return_value=SimpleNamespace(materializations=[
                    {"proposal_artifact": {"artifact_id": row.proposal_id}}
                    for row in (rows if occurrences is None else occurrences)])))

        fusion = attempt((negative, *parents))
        children = [attempt(rows) for rows in
                    ((negative,), (negative, positive, other_negative))]
        with patch.object(ATTEMPT.ADAPTER, 'CausalProposalCampaignSession') as proposer, \
                patch.object(ATTEMPT.LOCAL_BATCH, 'LocalVerificationCampaignSession') as verifier, \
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
            # Rename opaque addresses and reverse inventory order without
            # changing solver order. Duplicate occurrences neither reorder
            # unique candidates nor launch a repeated parent search.
            for ordinal, names in enumerate((('a', 'b', 'c'), ('z', 'y', 'x'))):
                for parent, name in zip(parents, names):
                    parent.proposal_id = name
                order = tuple(sorted(parents, key=lambda row: row.proposal_id))
                f.return_value = attempt(order, (parents[0], parents[0], parents[2], parents[1]))
                positive.proposal_id, other_positive.proposal_id = names[:2]
                child_order = tuple(sorted((negative, positive, other_positive),
                                           key=lambda row: row.proposal_id))
                complete_children = attempt(child_order,
                    (other_positive, other_positive, negative, positive))
                r.reset_mock()
                r.side_effect = [complete_children]
                reordered = search("permuted-%s" % ordinal)
                assert reordered["fusion_verifications"] == tuple(order)
                assert reordered["selected"] == (parents[0], other_positive)
                branch, = reordered["braiding_attempts"]
                assert branch["parent_verification_ordinal"] == order.index(parents[0]) + 1
                assert branch["verifications"] == child_order
                assert r.call_args.args[0] is parents[0] and r.call_count == 1
                f.return_value.verify_many.assert_called_once()
                complete_children.verify_many.assert_called_once()
            # Exhaustion of returned proposals is still not a coverage proof.
            f.return_value = attempt(order, (parents[0], parents[0], parents[2], parents[1]))
            r.reset_mock()
            r.side_effect = [attempt((negative,)) for _ in parents]
            none = search('no-braiding')
            assert none['selected'] is None and len(none['braiding_attempts']) == 3
            assert [call.args[0] for call in r.call_args_list] == [parents[0], parents[2], parents[1]]
            # No returned F witnesses is not an empty-locus theorem.
            f.return_value = attempt(())
            r.reset_mock()
            empty = search('empty')
            assert empty['selected'] is None and empty['braiding_attempts'] == []
            r.assert_not_called()
            failure = ATTEMPT.ScalarAttemptNonterminal('interrupted', 'attempt')
            f.side_effect = failure
            reject(lambda: search('nonterminal'), 'interruption as a search result',
                   (ATTEMPT.ScalarAttemptNonterminal,))
            assert failure.scientific_verdict is None
            assert proposer.return_value.__exit__.call_count == 6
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
                patch.object(ATTEMPT.LOCAL_BATCH, '_launch_worker',
                             side_effect=AssertionError('selected Python search started a verifier worker')):
            result = search('real')
        assert len(launches) == 1
        parent, child = result['selected']
        assert parent.receipt['body']['outcome'] == child.receipt['body']['outcome'] == 'PROVED'
        assert child.receipt['body']['parent_receipt_ids'] == [parent.receipt['receipt_id']]
        assert len(result['fusion_verifications']) == 2
        assert len(result['braiding_attempts']) == 1
        assert len(result['braiding_attempts'][0]['verifications']) == 2
        # The real selected F and R are each the first proved solver occurrence,
        # independently of their archive-address inventory positions.
        for current, verified, selected in (
                (result['fusion_attempt'], result['fusion_verifications'], parent),
                (result['braiding_attempts'][0]['attempt'],
                 result['braiding_attempts'][0]['verifications'], child)):
            by_id = {row.proposal_id: row for row in verified}
            first = next(by_id[row['proposal_artifact']['artifact_id']]
                         for row in current.reopen_proposal_batch().materializations
                         if by_id[row['proposal_artifact']['artifact_id']].receipt['body']['outcome'] == 'PROVED')
            assert selected is first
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
                    rows = changed['receipts']
                    if mutation == 'omit':
                        rows.pop()
                    elif mutation == 'reorder':
                        rows.reverse()
                    elif mutation == 'duplicate':
                        rows[1] = copy.deepcopy(rows[0])
                    else:
                        body = rows[0]['body']
                        body['proposition_profile'] = 'wrong-role@v1'
                        rows[0] = mint_document_body(RECEIPT.SCHEMA, body)
                    reject(lambda: ATTEMPT.reopen_recorded_verifications(
                        changed, os.path.join(root, 'real'), role), mutation)
                bad = copy.deepcopy(summary)
                body = bad['receipts'][0]['body']
                body['subject'] = REFERENCE.build('another-proposal', body['subject']['artifact_schema'], b'{}')
                bad['receipts'][0] = mint_document_body(RECEIPT.SCHEMA, body)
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
            except ATTEMPT.ScalarAttemptNonterminal as exc:
                assert exc.scientific_verdict is None
                record, batch = attempt_layout(os.path.join(root, 'interrupted'), exc.attempt_id)
                assert record and not batch
            else:
                raise AssertionError('R interruption was promoted to a completed search')
    print('DIRECT_BRAIDED_SEARCH_PASS ordered_whole_batches_parent_binding_nonterminal_original_reads')


def check_python():
    for function, args in ((ATTEMPT.supervise_scalar_fusion, (None, b"")),
                           (ATTEMPT.supervise_scalar_braiding, (object(),))):
        for full_domain, session in ((None, None), (1, None), ("true", None), (True, object())):
            reject(lambda: function(*args, base_directory="unused", attempt_nonce="guard",
                invocation_ordinal=1, full_domain=full_domain, proposal_session=session),
                "invalid finite-domain topology", (ATTEMPT.ScalarAttemptRejected,))
    with tempfile.TemporaryDirectory() as base:
        order = []
        write = ATTEMPT.EVIDENCE_FILES.write_bytes_new
        archive = ATTEMPT.BATCH_ARCHIVE.archive_batch
        def traced_write(path, raw):
            result = write(path, raw)
            if os.path.basename(path) == ATTEMPT.RECORD_FILE:
                order.append("request")
            return result
        def driver(mode, raw, environment, *, launch_observer):
            assert order == ["request"]
            launch_observer()
            order.append("launch")
            return scalar_output()
        def traced_archive(*args, **kwargs):
            assert order == ["request", "launch"]
            result = archive(*args, **kwargs)
            order.append("batch")
            return result
        raw = CI.canonical_bytes(rank_one_n())
        reference = REFERENCE.build("causal-attempt-rank-one-n", "complete-exact-n-presentation@v1", raw)
        with patch.object(ATTEMPT.EVIDENCE_FILES, "write_bytes_new", traced_write), \
                patch.object(ADAPTER, "run_category_driver", driver), \
                patch.object(ATTEMPT.BATCH_ARCHIVE, "archive_batch", traced_archive), \
                patch.object(LOCAL, "execute_primary_batch", side_effect=AssertionError("early verifier")), \
                patch.object(LOCAL, "execute_braided_child_batch", side_effect=AssertionError("early child")):
            attempt = ATTEMPT.supervise_scalar_fusion(reference, raw, base_directory=base,
                attempt_nonce="success", invocation_ordinal=1, source_mode="synthetic_regression",
                environment={})
        assert order == ["request", "launch", "batch"]
        assert tuple(map(len, attempt_layout(base, attempt.attempt_id))) == (1, 1)
        assert set(os.listdir(ATTEMPT._attempt_directory(base, attempt.attempt_id))) == {"request.json", "batch"}
        assert all(getattr(attempt, name) is False for name in (
            "scientific_authority", "causal_invocation_provenance_authority",
            "release_authority", "writer_authority", "product_authority"))
        assert len(attempt.proposal_ids) == 1
        selection, = attempt.select_many()
        assert len(selection["origin_ids"]) == 2 and set(selection) == {"origin_ids", "proposal_artifact"}
        with patch("subprocess.Popen", side_effect=AssertionError("rational F started native verifier")):
            results, counts = counted_local_batch(attempt.verify_many)
        assert len(results) == 1 and results[0].receipt["body"]["outcome"] == "PROVED"
        assert counts == {"snapshot": 0, "write": 0, "runtime": 1, "launch": 0}, counts
        check_recorded_verifications(attempt, results, "fusion", base)
        # Native failure cannot manufacture a verification or invalidate the
        # independently completed producer archive. It remains the retry input.
        def frozen_attempt():
            return {os.path.relpath(os.path.join(root, name), base):
                    Path(root, name).read_bytes()
                    for root, _directories, names in os.walk(base) for name in names}
        before_failure = frozen_attempt()
        with patch.object(LOCAL.SCALAR, "selected_presentation", return_value=None), \
                patch.object(LOCAL, "LocalVerificationCampaignSession",
                    side_effect=LOCAL.LocalVerificationCampaignUnavailable("worker unavailable")):
            reject(attempt.verify_many, "a failed worker as an archived proof",
                   (LOCAL.LocalVerificationCampaignUnavailable,))
        assert frozen_attempt() == before_failure
        assert set(attempt.select_many()[0]) == {"origin_ids", "proposal_artifact"}
        parent = results[0]
        def braided_driver(mode, raw, environment, *, launch_observer):
            assert mode == "braiding"
            launch_observer()
            output = scalar_output(duplicate=False)
            output["mode"] = mode
            output["complete_presentations"][0]["origin_id"] = "causal/braiding-main/point-000001"
            return output
        with patch.object(ADAPTER, "run_category_driver", braided_driver), \
                patch("subprocess.Popen", side_effect=AssertionError("synthetic parent join launched native")):
            braided = ATTEMPT.supervise_scalar_braiding(parent, base_directory=base,
                attempt_nonce="dependent", invocation_ordinal=2,
                source_mode="synthetic_regression", environment={})
            children = braided.verify_many(parent_verification=parent)
        assert len(children) == 1 and children[0].receipt["body"]["outcome"] == "PROVED"
        assert children[0].receipt["body"]["parent_receipt_ids"] == [parent.receipt["receipt_id"]]
        check_recorded_verifications(braided, children, "braiding", base)
        for key in ("record", "bundle", "receipt", "binding"):
            record = copy.deepcopy(braided.record)
            record["body"]["parent"][key] = {}
            record["attempt_id"] = ATTEMPT._record_id(record["body"])
            reject(lambda: ATTEMPT.validate_record(record), "replaced parent " + key)
        wrong = copy.deepcopy(braided.record)
        wrong["body"]["parent"]["record"]["body"]["parent"] = {}
        wrong["attempt_id"] = ATTEMPT._record_id(wrong["body"])
        reject(lambda: ATTEMPT.validate_record(wrong), "recursive non-F parent")
        copied = pickle.loads(pickle.dumps(attempt))
        assert copied.reopen_record() == attempt.record
        reject(lambda: replace(copied, _record_raw=b"{}").select_many(), "altered request locator")
        reject(lambda: replace(copied, _bundle_reference_raw=b"{}").select_many(), "altered bundle locator")
        reject(lambda: replace(copied, proposal_ids=()).select_many(), "omitted locator proposals")
        reject(lambda: setattr(copied, "attempt_id", "altered"), "mutable locator", (AttributeError,))
        with patch.object(ADAPTER, "snapshot_proposer_sources", side_effect=AssertionError("current code read")), \
                patch("subprocess.Popen", side_effect=AssertionError("completed read ran algebra")), \
                patch.object(ATTEMPT.BATCH_ARCHIVE, "load_archive_state",
                             wraps=ATTEMPT.BATCH_ARCHIVE.load_archive_state) as opened:
            reread = ATTEMPT.load_completed_attempt(base, attempt.attempt_id, attempt.batch_manifest_id)
        assert opened.call_count == 1 and reread.record == attempt.record
        assert reread.reopen_proposal_batch().proposal_ids == attempt.proposal_ids

        for field, value in (("invocation_ordinal", True), ("invocation_ordinal", 0),
                             ("attempt_nonce", ""), ("retry_of_attempt_id", "not-an-attempt"),
                             ("parent", {})):
            record = copy.deepcopy(attempt.record)
            record["body"][field] = value
            record["attempt_id"] = ATTEMPT._record_id(record["body"])
            reject(lambda: ATTEMPT.validate_record(record), "reminted invalid " + field)
        with patch.object(ADAPTER, "run_category_driver", side_effect=AssertionError("duplicate launch")) as launch:
            reject(lambda: ATTEMPT.supervise_scalar_fusion(reference, raw, base_directory=base,
                attempt_nonce="success", invocation_ordinal=1, source_mode="synthetic_regression", environment={}),
                "reused attempt", (FileExistsError,))
            launch.assert_not_called()

        operations = (lambda a: a.reopen_record(), lambda a: a.reopen_proposal_batch(),
                      lambda a: a.select_many(), lambda a: a.verify_one(a.proposal_ids[0]),
                      lambda a: a.verify_many())
        with patch.object(LOCAL, "execute_primary_batch", side_effect=AssertionError("corrupt input verified")):
            for target in retained_paths(base, attempt):
                saved = os.path.join(base, "missing")
                os.replace(target, saved)
                try:
                    for handle in (attempt, copied):
                        for operation in operations:
                            reject(lambda: operation(handle), "missing request/batch bytes",
                                   (ATTEMPT.ScalarAttemptRejected,))
                finally:
                    os.replace(saved, target)
        # Mismatched but independently valid request context does not satisfy
        # the locator, and damaged physical bytes fail before any verifier.
        target = retained_paths(base, attempt)[0]
        with open(target, "rb") as handle:
            original = handle.read()
        changed = copy.deepcopy(attempt.record)
        changed["body"]["attempt_nonce"] = "replacement"
        changed["attempt_id"] = ATTEMPT._record_id(changed["body"])
        for damaged in (CI.canonical_bytes(changed), original + b" "):
            with open(target, "wb") as handle:
                handle.write(damaged)
            reject(attempt.select_many, "substituted request")
        with open(target, "wb") as handle:
            handle.write(original)

    for outcome in ("UNSUPPORTED", "IMPLEMENTATION_FAILURE"):
        with tempfile.TemporaryDirectory() as base:
            try:
                run_synthetic(base, outcome.lower(), scalar_output(outcome, duplicate=False))
            except ATTEMPT.ScalarAttemptNoNormalReturn as exc:
                assert exc.scientific_verdict is None and not exc.release_authority
                assert tuple(map(len, attempt_layout(base, exc.attempt_id))) == (1, 0)
            else:
                raise AssertionError("non-normal return became complete")
    for failure in ("no_launch", "double_launch", "process", "invalid_return", "batch"):
        with tempfile.TemporaryDirectory() as base:
            def driver(mode, raw, environment, *, launch_observer):
                if failure != "no_launch":
                    launch_observer()
                if failure == "double_launch":
                    launch_observer()
                if failure == "process":
                    raise SimulatedCrash("producer interrupted")
                return {} if failure == "invalid_return" else scalar_output()
            with patch.object(ADAPTER, "run_category_driver", driver), \
                    patch.object(ATTEMPT.BATCH_ARCHIVE, "archive_batch",
                                 side_effect=SimulatedCrash("before complete batch")) as archive:
                try:
                    ATTEMPT.supervise_scalar_fusion(reference, raw, base_directory=base,
                        attempt_nonce=failure, invocation_ordinal=1,
                        source_mode="synthetic_regression", environment={})
                except ATTEMPT.ScalarAttemptNonterminal as exc:
                    assert exc.scientific_verdict is None
                    assert tuple(map(len, attempt_layout(base, exc.attempt_id))) == (1, 0)
                    assert archive.call_count == (1 if failure == "batch" else 0)
                else:
                    raise AssertionError("failed invocation became complete")
    with tempfile.TemporaryDirectory() as base:
        output = scalar_output()
        output["complete_presentations"] = []
        output["raw_engine_candidates_seen"] = 0
        empty = run_synthetic(base, "empty-return", output)
        assert empty.proposal_ids == () and empty.verify_many() == ()
        assert "search_exhaustion_authority" not in empty.reopen_proposal_batch().bundle
    print("SCALAR_ATTEMPT_PYTHON_PASS exact_request_complete_batch_order_failure_freshness")


def main():
    check_python()
    check_braided_search()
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
                temporary, real.attempt_id)) == (1, 1)
            assert real.record["body"]["producer_session"] is None
            assert len(real.select_many()) == len(real.proposal_ids) == 1
            fusion_verification = real.verify_one(real.proposal_ids[0])
            assert isinstance(
                fusion_verification,
                ATTEMPT.ArchivedScalarVerification)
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
            original_selection_indexes = ATTEMPT.BATCH_ARCHIVE.select

            def counted_open(*arguments, **keywords):
                opened.append(arguments)
                return original_open(*arguments, **keywords)

            def counted_selection_indexes(*arguments, **keywords):
                index_builds.append(arguments)
                return original_selection_indexes(*arguments, **keywords)

            ATTEMPT._open_completed_attempt_state = counted_open
            ATTEMPT.BATCH_ARCHIVE.select = (
                counted_selection_indexes)
            try:
                fusion_batch = real.verify_many()
            finally:
                ATTEMPT._open_completed_attempt_state = original_open
                ATTEMPT.BATCH_ARCHIVE.select = (
                    original_selection_indexes)
            assert len(opened) == 1
            assert len(index_builds) == 1
            assert len(fusion_batch) == 1
            assert fusion_batch[0].proposal_id == fusion_verification.proposal_id
            assert fusion_batch[0].selection == fusion_verification.selection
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
                temporary, braided.attempt_id)) == (1, 1)
            assert len(braided.proposal_ids) == 1
            reject(
                lambda: ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                    braided, fusion_verification),
                "a direct one-child R search promoted to family exhaustion")
            braided_state = ATTEMPT._open_completed_attempt_state(
                temporary, braided.attempt_id,
                braided.batch_manifest_id)
            parent_binding = braided_state["record"]["body"]["parent"]["binding"]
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
                    ATTEMPT.ArchivedScalarVerification):
                pass

            forged = object.__new__(ForgedVerification)
            reject(
                lambda: ATTEMPT.supervise_scalar_braiding(
                    forged, base_directory=temporary,
                    attempt_nonce="forged-subclass-0001",
                    invocation_ordinal=3,
                    source_mode="synthetic_regression"),
                "an archive-qualified verification subclass")

            original_selection_raw = fusion_verification._selection_raw
            object.__setattr__(
                fusion_verification, "_selection_raw",
                original_selection_raw + b" ")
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
                    fusion_verification, "_selection_raw",
                    original_selection_raw)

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

    print("SCALAR_ATTEMPT_PASS complete_F_R_original_parent_whole_batches_exact_kernels")


if __name__ == "__main__":
    main()
