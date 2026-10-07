"""Complete scalar worker returns, native diagnostics and operational failures."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
import causal_discovery_positive_test as FIXTURE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.completion import scalar as ADAPTER


def _complete_c2(*, explicit_units=False, braided=False):
    spec = FIXTURE._vec_z2()
    spec.pop("ring", None)
    spec.pop("cat", None)
    spec["F"] = {"x|x|x|x|1|1": {"rat": [1, 1]}}
    spec["R"] = {"x|x|1": {"rat": [1, 1]}} if braided else {}
    if explicit_units:
        for a in spec["labels"]:
            for b in spec["labels"]:
                for c in spec["labels"]:
                    if "1" not in (a, b, c):
                        continue
                    e = "1" if a == b else "x"
                    f = "1" if b == c else "x"
                    d = "1" if e == c else "x"
                    spec["F"]["|".join((a, b, c, d, e, f))] = {"rat": [1, 1]}
    return spec


class ScalarCompletionBoundaryTest(unittest.TestCase):
    def test_same_gauge_encodings_preserve_original_data(self):
        from autotqft.verification.category import verify
        for parent_units in (False, True):
            for child_units in (False, True):
                with self.subTest(parent_units=parent_units, child_units=child_units):
                    parent = _complete_c2(explicit_units=parent_units)
                    child = _complete_c2(explicit_units=child_units, braided=True)
                    child["N"] = list(reversed(child["N"])) + [["x", "x", "x", 0]]
                    child["cat"] = "description, not parent identity"
                    before = copy.deepcopy((parent, child))
                    self.assertIs(ADAPTER.validate_presentation(child, "braiding", parent), child)
                    result = verify(CI.source_bytes(child), braided=True, fusion_input=CI.source_bytes(parent))
                    self.assertEqual(result.outcome, "PROVED", result.checks)
                    self.assertEqual((parent, child), before)

    def test_changed_or_invalid_coordinates_are_not_encoding_changes(self):
        parent = _complete_c2(explicit_units=True)
        for side in ("parent", "child"):
            for change in ("wrong_unit", "outside_unit", "wrong_f", "missing_f", "changed_n"):
                with self.subTest(side=side, change=change):
                    original, child = copy.deepcopy(parent), _complete_c2(explicit_units=True, braided=True)
                    spec = original if side == "parent" else child
                    if change == "wrong_unit":
                        spec["F"]["1|x|x|1|x|1"] = {"rat": [-1, 1]}
                    elif change == "outside_unit":
                        spec["F"]["1|x|x|1|1|1"] = {"rat": [1, 1]}
                    elif change == "wrong_f":
                        spec["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
                    elif change == "missing_f":
                        spec["F"].pop("x|x|x|x|1|1")
                    else:
                        spec["N"].append(["x", "x", "x", 1])
                    with self.assertRaises(ValueError):
                        ADAPTER.validate_presentation(child, "braiding", original)

    def test_full_return_and_cold_archive_use_the_same_coordinate_check(self):
        from autotqft.evidence import scalar_batch as ARCHIVE
        from autotqft.verification import category as VERIFY
        raw = CI.source_bytes(_complete_c2(explicit_units=True))
        reference = REFERENCE.build("explicit-unit-parent", ADAPTER.FUSION_PRESENTATION_PROFILE, raw)
        prepared = ADAPTER.prepare_scalar_braiding(reference, raw, environment={})
        self.assertEqual(prepared["request"]["input_artifacts"], [reference])
        child = _complete_c2(braided=True)
        output = dict(schema=ADAPTER.CATEGORY_OUTPUT_SCHEMA, mode="braiding", execution_outcome="COMPLETED",
                      detail="same mathematical parent", raw_engine_candidates_seen=1,
                      complete_presentations=[dict(origin_id="unit-control", spec=child)])
        batch = ADAPTER.complete_scalar_return(prepared, output)
        with tempfile.TemporaryDirectory() as root:
            state = ARCHIVE.archive_batch(batch, root)
            with patch.object(ADAPTER, "run_category_driver", side_effect=AssertionError("read constructed")) as solve, \
                    patch.object(VERIFY, "verify", side_effect=AssertionError("read verified")) as verify:
                reopened = ARCHIVE.load_archive_state(root, state["manifest_id"])["batch"]
                self.assertEqual(reopened.artifact_bytes(reference["artifact_id"]), raw)
                self.assertEqual(CI.loads_source_json(reopened.proposal(reopened.proposal_ids[0])[1], "child"), child)
                solve.assert_not_called()
                verify.assert_not_called()

    def test_complete_nf_input_is_not_a_positive_proof(self):
        from autotqft.verification.category import verify
        # A complete but false associator is still a possible solver input.
        # Passing preparation or retaining a returned batch proves nothing.
        parent = _complete_c2()
        parent["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
        raw = CI.source_bytes(parent)
        reference = REFERENCE.build("unproved-nf", ADAPTER.FUSION_PRESENTATION_PROFILE, raw)
        self.assertEqual(verify(raw, braided=False).outcome, "DISPROVED")
        for full_domain in (False, True):
            prepared = ADAPTER.prepare_scalar_braiding(reference, raw, full_domain=full_domain, environment={})
            self.assertEqual(prepared["driver_input_raw"], raw)
            self.assertEqual(prepared["retained_input_bytes"], [(reference, raw)])

    def test_incomplete_or_wrong_kind_nf_is_refused_before_solving(self):
        for change in ("missing_f", "wrong_unit", "supplied_r", "reference"):
            parent = _complete_c2(explicit_units=True)
            if change == "missing_f":
                parent["F"].pop("x|x|x|x|1|1")
            elif change == "wrong_unit":
                parent["F"]["1|x|x|1|x|1"] = {"rat": [-1, 1]}
            elif change == "supplied_r":
                parent["R"]["x|x|1"] = {"rat": [1, 1]}
            raw = CI.source_bytes(parent)
            reference = REFERENCE.build("invalid-nf", ADAPTER.FUSION_PRESENTATION_PROFILE, raw)
            if change == "reference":
                raw += b"\n"
            with self.subTest(change=change), self.assertRaises(ValueError):
                ADAPTER.prepare_scalar_braiding(reference, raw, environment={})

    def test_raw_completion_does_not_import_archived_proof_or_research_owners(self):
        code = r'''
import importlib.abc, sys
excluded = ('autotqft.verification.closed_object', 'autotqft.verification.local_batch',
            'autotqft.verification.scalar_coverage', 'autotqft.search', 'autotqft.dshworker')
class Excluded(importlib.abc.MetaPathFinder):
    def find_spec(self, name, *args):
        if any(name == prefix or name.startswith(prefix + '.') for prefix in excluded):
            raise AssertionError('raw completion imported ' + name)
sys.meta_path.insert(0, Excluded())
from autotqft.completion import scalar
from autotqft.evidence import scalar_batch, exact_json, reference
import json, tempfile
parent, child = json.loads(sys.argv[1])
raw = json.dumps(parent, indent=2).encode() + b'\n'
ref = reference.build('raw-nf', scalar.FUSION_PRESENTATION_PROFILE, raw)
prepared = scalar.prepare_scalar_braiding(ref, raw, environment={})
assert prepared['request']['input_artifacts'] == [ref]
output = dict(schema=scalar.CATEGORY_OUTPUT_SCHEMA, mode='braiding', execution_outcome='COMPLETED',
    detail='untrusted return', raw_engine_candidates_seen=1,
    complete_presentations=[dict(origin_id='raw-control', spec=child)])
batch = scalar.complete_scalar_return(prepared, output)
with tempfile.TemporaryDirectory() as root:
    state = scalar_batch.archive_batch(batch, root)
    reopened = scalar_batch.load_archive_state(root, state['manifest_id'])['batch']
    assert reopened.artifact_bytes(ref['artifact_id']) == raw
assert not any(name == prefix or name.startswith(prefix + '.') for name in sys.modules for prefix in excluded)
'''
        result = subprocess.run([sys.executable, "-B", "-c", code,
            json.dumps([_complete_c2(explicit_units=True), _complete_c2(braided=True)])],
            capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


class ScalarCompletionNativeBoundaryTest(unittest.TestCase):
    def test_raw_completion_to_independent_proof_and_cold_read(self):
        self.assertTrue(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"))
        # A fresh process keeps the old proof/research owners unavailable during
        # real N -> F -> R execution, not just during an import-only probe.
        code = r'''
import importlib.abc, json, os, pathlib, sys, tempfile
from unittest.mock import patch
excluded = ('autotqft.verification.closed_object', 'autotqft.verification.local_batch',
            'autotqft.verification.scalar_coverage', 'autotqft.search', 'autotqft.dshworker')
class Excluded(importlib.abc.MetaPathFinder):
    def find_spec(self, name, *args):
        if any(name == prefix or name.startswith(prefix + '.') for prefix in excluded):
            raise AssertionError('raw research imported ' + name)
sys.meta_path.insert(0, Excluded())
from autotqft.completion import scalar
from autotqft.backends.category_execution import CategoryVerificationSession
from autotqft.evidence import category_record as RECORD
from autotqft.evidence import scalar_batch as ARCHIVE, reference as REFERENCE
spec = json.loads(sys.argv[1])
n = dict(spec, F={}, R={})
raw = lambda value: json.dumps(value, ensure_ascii=True, indent=2).encode() + b'\n'
with scalar.CausalProposalCampaignSession(session_nonce='direct-math-control', environment=os.environ) as solver, \
        CategoryVerificationSession() as verifier, tempfile.TemporaryDirectory() as output:
    fusion = solver.execute('fusion', raw(n), progress_observer=lambda event: print(event['event_kind'], flush=True))
    assert fusion['complete_presentations']
    count = 0
    for item in fusion['complete_presentations']:
        parent = item['spec']
        # Keep the generated nonunit F; vary only the certified unit encoding.
        parent['F'].update({key: value for key, value in spec['F'].items() if '1' in key.split('|')[:3]})
        parent_proof, = verifier.verify_many([raw(parent)], braided=False)
        assert parent_proof.outcome == 'PROVED', parent_proof.body['checks']
        parent_raw = raw(parent)
        parent_ref = REFERENCE.build('parent-' + str(count), scalar.FUSION_PRESENTATION_PROFILE, parent_raw)
        prepared = scalar.prepare_scalar_braiding(parent_ref, parent_raw, environment=os.environ)
        children = solver.execute(prepared['mode'], prepared['driver_input_raw'],
            progress_observer=lambda event: print(event['event_kind'], flush=True))
        assert children['complete_presentations']
        inputs = []
        for row in children['complete_presentations']:
            child = row['spec']
            # Exercise the output-boundary variation independently of whether
            # this native version chose to retain explicit units on output.
            child['F'] = {key: value for key, value in child['F'].items() if '1' not in key.split('|')[:3]}
            scalar.validate_presentation(child, 'braiding', parent)
            inputs.append(raw(child))
        batch = scalar.complete_scalar_return(prepared, children)
        archive = pathlib.Path(output) / ('return-' + str(count))
        state = ARCHIVE.archive_batch(batch, archive)
        reopened = ARCHIVE.load_archive_state(archive, state['manifest_id'])['batch']
        assert reopened.request['input_artifacts'] == [parent_ref]
        assert len(reopened.proposal_ids) == len(inputs)
        inputs = [reopened.proposal(key)[1] for key in reopened.proposal_ids]
        records = verifier.verify_many(inputs, braided=True, fusion_parent=parent_proof)
        for original, record in zip(inputs, records):
            assert record.outcome == 'PROVED', record.body['checks']
            path = pathlib.Path(output) / str(count)
            RECORD.retain(record, path)
            with patch.object(CategoryVerificationSession, 'verify_many', side_effect=AssertionError('cold read verified')) as verify, \
                    patch.object(scalar.CausalProposalCampaignSession, 'execute', side_effect=AssertionError('cold read solved')) as solve:
                reopened = RECORD.reopen(path)
                assert reopened.input_bytes == original
                assert reopened.fusion_parent.raw == parent_proof.raw
                verify.assert_not_called()
                solve.assert_not_called()
            count += 1
    assert count > 0
    print('complete original NF/NFR products:', count, flush=True)
assert not any(name == prefix or name.startswith(prefix + '.') for name in sys.modules for prefix in excluded)
'''
        completed = ADAPTER.BACKEND.capture_process(
            [sys.executable, "-B", "-c", code, json.dumps(_complete_c2(explicit_units=True))],
            repo=os.getcwd(), environment=os.environ, deadline=time.monotonic() + 180,
            observe_stderr_line=lambda line: sys.stderr.buffer.write(line))
        sys.stdout.write(completed.stdout.decode())
        self.assertEqual(completed.returncode, 0, completed.stderr.decode(errors="replace"))


def _must_fail(action, expected):
    try:
        action()
    except expected:
        return
    raise AssertionError("persistent proposer accepted an off-contract action")


def supplied_data_request_controls():
    """Supplied F or F/R cannot satisfy an N-only completion request."""
    spec = FIXTURE._vec_z2()
    spec["F"] = {"x|x|x|x|1|1": {"rat": [-1, 1]}}
    for r_values in ({}, {"x|x|1": {
            "coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
            "root_index": 2}}):
        spec["R"] = r_values
        raw = CI.canonical_bytes(spec)
        assert ADAPTER.exact_scalar_input(raw, "supplied exact data") == spec
        reference = REFERENCE.build(
            "supplied-not-n-only", "complete-exact-n-presentation@v1", raw)
        with patch("subprocess.Popen", side_effect=AssertionError(
                "invalid N-only request launched algebra")):
            for options in ({}, {"full_domain": True}, {"empty_domain": True},
                            {"full_domain": True, "coverage_method": "main_slice"}):
                _must_fail(lambda: ADAPTER.propose_scalar_fusion(
                    reference, raw, environment={}, **options),
                    ADAPTER.ProposalAdapterRejected)
    n_raw = CI.canonical_bytes(FIXTURE._vec_z2())
    n_ref = REFERENCE.build("method-selection", "complete-exact-n-presentation@v1", n_raw)
    with patch("subprocess.Popen", side_effect=AssertionError("bad method launched algebra")):
        for method in (None, True, 1, [], {}, "", "auto", "main_slice"):
            _must_fail(lambda: ADAPTER.propose_scalar_fusion(
                n_ref, n_raw, coverage_method=method), ADAPTER.ProposalAdapterRejected)
        for method in (None, True, 1, [], {}, "", "auto"):
            _must_fail(lambda: ADAPTER.propose_scalar_fusion(
                n_ref, n_raw, full_domain=True, coverage_method=method), ADAPTER.ProposalAdapterRejected)
    print("scalar_completion: supplied F/F-R and invalid finite-domain method selections rejected",
          flush=True)


def _remint_snapshot(document):
    """Rebind deliberately changed synthetic metadata, never an archived DB."""
    rows = [[r["logical_name"], r["byte_count"], r["sha256"]]
            for r in document["components"]]
    digest = ADAPTER._sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))
    document["implementation_snapshot_sha256"] = digest
    document["session_id"] = "causal-proposal-campaign-session-sha256-" + (
        ADAPTER._sha256(CI.canonical_bytes([
            "autotqft-causal-proposal-campaign-session@v1",
            document["session_profile"], document["session_nonce"], digest])))
    return document


def _native_stdio_controls(n_raw, parent_raw, fusion, braiding, environment):
    """Exercise real native buffers through the actual driver, not fake pipes."""
    instrumented = r'''
include(popfirst!(ARGS))
function propose(mode::String, input_path::String, output_directory::Nothing)
    name = basename(input_path)
    if name == "failure"
        ccall(:printf, Cint, (Cstring,), "NATIVE_FAILURE_TAIL")
        error("deliberate native diagnostic failure")
    end
    if name == "interrupt"
        ccall(:printf, Cint, (Cstring,), "NATIVE_INTERRUPT_TAIL")
        throw(InterruptException())
    end
    result = invoke(propose, Tuple{Any,Any,Any}, mode, input_path, output_directory)
    if name == "short"
        S = Solve.Singular
        ring, (x, y, z) = S.polynomial_ring(S.QQ, ["x", "y", "z"]; ordering=:degrevlex)
        ideal = S.Ideal(ring, [x*y-z, x^2-y, y^2-x])
        plain = S.with_prot(() -> S.std(ideal), false)
        Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
        observed = Solve._c4_observed_std(ideal, (_...) -> nothing)
        @assert [plain[i] for i in 1:S.ngens(plain)] ==
                [observed[i] for i in 1:S.ngens(observed)]
    end
    payload = (name == "long" ? repeat("x", 2^21) : "") * "NATIVE_REQUEST_TAIL"
    ccall(:printf, Cint, (Cstring,), payload)
    result
end
main()
Base.Libc.flush_cstdio()
'''
    command = ADAPTER.category_driver_command(
        environment, "-e", instrumented, ADAPTER.CATEGORY_DRIVER)
    with tempfile.TemporaryDirectory(prefix="proposal-native-stdio-") as temporary:
        root = Path(temporary).resolve()
        for name, raw in (("short", n_raw), ("long", parent_raw),
                          ("failure", n_raw), ("interrupt", n_raw)):
            (root / name).write_bytes(raw)

        def request(mode, name):
            return CI.canonical_bytes([mode, str(root / name)]) + b"\n"

        def run(arguments, commands=b""):
            # The actual pipe must retain the entire native burst as well as
            # the C-buffered tail; a temporary file would hide short writes.
            return subprocess.run(command + arguments, input=commands, env=environment,
                                  capture_output=True, timeout=180, check=False)

        completed = run(["--session", str(root)],
                        request("fusion", "short") + request("braiding", "long"))
        assert completed.returncode == 0, completed.stderr[-4000:]
        assert completed.stdout == (
            b'"ready"\n' + CI.canonical_bytes(fusion) + b"\n" +
            CI.canonical_bytes(braiding) + b"\n"), completed.stdout[-4000:]
        assert completed.stderr.count(b"NATIVE_REQUEST_TAIL") == 2, completed.stderr[-4000:]
        assert b"x" * (2**21) + b"NATIVE_REQUEST_TAIL" in completed.stderr
        assert set(p.name for p in root.iterdir()) == {"short", "long", "failure", "interrupt"}

        failed = run(["--session", str(root)],
                     request("fusion", "short") + request("fusion", "failure"))
        assert failed.returncode != 0
        assert failed.stdout == (
            b'"ready"\n' + CI.canonical_bytes(fusion) + b"\n")
        assert b"NATIVE_FAILURE_TAIL" in failed.stderr

        interrupted = run(["--session", str(root)], request("fusion", "interrupt"))
        assert interrupted.returncode != 0
        assert interrupted.stdout == b'"ready"\n'
        assert b"NATIVE_INTERRUPT_TAIL" in interrupted.stderr
        assert set(p.name for p in root.iterdir()) == {"short", "long", "failure", "interrupt"}
    print("native stdout controls: real basis, complete F/R, 2MiB buffered diagnostics, "
          "failure and interrupt preserve the single result protocol", flush=True)


def main():
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ScalarCompletionBoundaryTest))
    if not result.wasSuccessful():
        raise AssertionError("scalar completion boundary controls failed")
    supplied_data_request_controls()
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "scalar_completion_test: runtime "
            "unavailable; no scientific verdict")
        return

    n_document = FIXTURE._vec_z2()
    n_raw = CI.canonical_bytes(n_document)
    hostile = dict(os.environ)
    for name in VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT:
        hostile[name] = os.path.join("/forbidden-external-answer", name)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(hostile)

    one_shot_started = time.perf_counter_ns()
    one_shot_f = ADAPTER.run_category_driver(
        "fusion", n_raw, scientific_environment)
    ADAPTER.validate_category_output(one_shot_f, "fusion", n_document)
    assert one_shot_f["complete_presentations"]
    parent = one_shot_f["complete_presentations"][0]["spec"]
    parent_raw = CI.canonical_bytes(parent)
    one_shot_r = ADAPTER.run_category_driver(
        "braiding", parent_raw, scientific_environment)
    ADAPTER.validate_category_output(one_shot_r, "braiding", parent)
    one_shot_elapsed = time.perf_counter_ns() - one_shot_started
    _native_stdio_controls(n_raw, parent_raw, one_shot_f, one_shot_r, scientific_environment)
    unsupported_one_shot = ADAPTER.run_category_driver(
        "fusion", parent_raw, scientific_environment)

    launches = []
    original_launch = ADAPTER._launch_worker

    def observed_launch(arguments, *, environment):
        launches.append(tuple(arguments))
        return original_launch(arguments, environment=environment)

    ADAPTER._launch_worker = observed_launch
    persistent_started = time.perf_counter_ns()
    session = None
    dispatches = []
    try:
        session = ADAPTER.CausalProposalCampaignSession(
            session_nonce="focused-vec-z2-f-to-r",
            environment=hostile)
        assert not (
            VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT & set(session._environment))
        assert ADAPTER.loads_snapshot_manifest(
            session.snapshot_manifest_raw) == session.snapshot_manifest
        assert session.snapshot_manifest["session_id"] == session.session_id
        component_names = [
            row["logical_name"]
            for row in session.snapshot_manifest["components"]]
        assert component_names == list(
            ADAPTER._SESSION_COMPONENT_FILES)
        assert all(
            name in component_names for name in
            ADAPTER._CONTROLLER_SNAPSHOT_FILES)
        historical = copy.deepcopy(session.snapshot_manifest)
        historical["components"][2]["logical_name"] = (
            "prototype/retired_proposal_owner.py")
        _remint_snapshot(historical)
        historical_raw = CI.canonical_bytes(historical)
        assert ADAPTER.loads_snapshot_manifest(historical_raw) == historical
        for changed in (historical, _remint_snapshot(dict(
                copy.deepcopy(historical), components=historical["components"][:-1]))):
            _must_fail(lambda: ADAPTER.validate_snapshot_manifest(
                changed, expected_components=ADAPTER._SESSION_COMPONENT_FILES),
                ADAPTER.CausalProposalCampaignRejected)
        for name in ("", ".", "../outside.py", "/absolute.py", "a//b.py", "a\\b.py"):
            changed = copy.deepcopy(historical)
            changed["components"][0]["logical_name"] = name
            _must_fail(lambda: ADAPTER.validate_snapshot_manifest(
                _remint_snapshot(changed)), ADAPTER.CausalProposalCampaignRejected)
        changed = copy.deepcopy(historical)
        changed["components"].append(copy.deepcopy(changed["components"][0]))
        _must_fail(lambda: ADAPTER.validate_snapshot_manifest(
            _remint_snapshot(changed)), ADAPTER.CausalProposalCampaignRejected)
        assert CI.canonical_bytes(historical) == historical_raw
        changed_snapshot = copy.deepcopy(session.snapshot_manifest)
        changed_snapshot["components"][0]["sha256"] = "0" * 64
        _must_fail(
            lambda: ADAPTER.validate_snapshot_manifest(
                changed_snapshot),
            ADAPTER.CausalProposalCampaignRejected)
        persistent_f = session.execute(
            "fusion", n_raw,
            dispatch_observer=lambda: dispatches.append("fusion"))
        persistent_r = session.execute(
            "braiding", parent_raw,
            dispatch_observer=lambda: dispatches.append("braiding"))
        persistent_elapsed = time.perf_counter_ns() - persistent_started
        assert CI.canonical_bytes(persistent_f) == CI.canonical_bytes(one_shot_f)
        assert CI.canonical_bytes(persistent_r) == CI.canonical_bytes(one_shot_r)

        # A valid exact presentation supplied to the wrong proposer mode is a
        # typed unsupported request, not a worker failure.  The persistent
        # route must match the disposable worker and remain live afterward.
        unsupported_persistent = session.execute(
            "fusion", parent_raw,
            dispatch_observer=lambda: dispatches.append(
                "unsupported-fusion"))
        assert unsupported_one_shot["execution_outcome"] == "UNSUPPORTED"
        assert CI.canonical_bytes(unsupported_persistent) == CI.canonical_bytes(
            unsupported_one_shot)
        telemetry = session.telemetry
        assert len(launches) == 1
        assert dispatches == ["fusion", "braiding", "unsupported-fusion"]
        assert telemetry["worker_process_launch_attempt_count"] == 1
        assert telemetry["worker_process_started_count"] == 1
        assert telemetry["worker_restart_count"] == 0
        assert telemetry["request_count"] == 3
        assert telemetry["fusion_request_count"] == 2
        assert telemetry["braiding_request_count"] == 1
        assert not list(Path(session._root).glob("request-*"))
        for mode in sorted(ADAPTER.COVERAGE_MODES | {"fusion_empty"}):
            events = []
            output, witnesses = session.execute(mode, n_raw, progress_observer=events.append)
            assert output["execution_outcome"] == "COMPLETED"
            assert sorted(CI.canonical_bytes(row["spec"]) for row in output["complete_presentations"]) == sorted(
                CI.canonical_bytes(row["spec"]) for row in persistent_f["complete_presentations"])
            assert events[0]["event_kind"] == "REQUEST_DISPATCHED"
            assert events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
            assert any(event["event_kind"] == "WORKER_PROGRESS" for event in events)
            if mode in ADAPTER.COVERAGE_MODES:
                assert output["coverage_candidate_payload"] is not None and witnesses
                assert all(name.startswith("f_completeness/") for name in witnesses)
            else:
                assert output["empty_locus_proof"] is None and not witnesses
            assert not list(Path(session._root).glob("request-*"))
        assert session.telemetry["request_count"] == 6
        _must_fail(lambda: session.execute("not-a-mode", n_raw),
                   ADAPTER.CausalProposalCampaignRejected)

        # An unexpected worker death is operational and poisons the session;
        # it is never converted into an empty proposal or scientific result.
        session._process.kill()
        session._process.wait()
        _must_fail(
            lambda: session.execute("fusion", n_raw),
            ADAPTER.CausalProposalCampaignUnavailable)
        assert session.telemetry["worker_poison_count"] == 1
        _must_fail(
            lambda: session.execute("fusion", n_raw),
            ADAPTER.CausalProposalCampaignUnavailable)
    finally:
        ADAPTER._launch_worker = original_launch
        if session is not None:
            session.close()

    print(
        "scalar_completion_test: disposable/persistent F/R outputs agree; "
        "all family modes retain complete witnesses, external sources stayed scrubbed, "
        "and worker failure remained operational; observed disposable_ns=%d "
        "persistent_ns=%d" % (one_shot_elapsed, persistent_elapsed))


if __name__ == "__main__":
    main()
