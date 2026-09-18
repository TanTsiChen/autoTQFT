#!/usr/bin/env python3
"""Whole occurrence-preserving identity transport, archive joins and old readers."""

import contextlib
import copy
from dataclasses import replace
import io
import os
from pathlib import Path
import subprocess
import tempfile
import types
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.identity import complete_scalar as SCALAR
from autotqft.verification import local_batch as VERIFIER, closed_object as OBJECT
from autotqft.completion import quantum_group as A1
import causal_discovery_positive_test as FIXTURE
import solver_verifier_causal_category_attempt as ATTEMPT
from autotqft.completion import scalar as PROPOSER
import solver_verifier_causal_survivor_identity as IDENTITY
from autotqft.evidence import reference as REFERENCE


def rejects(action, expected=(ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract whole identity consumer accepted input")


def check_transport():
    root = Path(__file__).resolve().parents[1] / "symmetry/a1_s1_category_crosspath_level_1_release_v1/evidence/category/R2_001"
    raws = [(root/name).read_bytes() for name in ("solved_R2_001_1_R1.json", "solved_R2_001_1_R2.json")]
    for i, raw in enumerate(raws):
        reference = REFERENCE.build("identity-batch-%d"%i, "spec@v3", raw)
        assert OBJECT.execute_closed_presentation(reference, raw, "braided_fusion_category").receipt["body"]["outcome"] == "PROVED"
    selected = [raws[0], raws[1], raws[0]]
    with patch.object(SCALAR, "_python_kernel", wraps=SCALAR._python_kernel) as kernels, \
         patch.object(SCALAR, "validate_braided_kernel", wraps=SCALAR.validate_braided_kernel) as validations, \
         patch("subprocess.Popen", side_effect=AssertionError("selected batch invoked native")):
        actual = SCALAR.compute_complete_scalar_braided_identity_batch(selected)
    assert kernels.call_count == validations.call_count == 3
    assert actual[0] == actual[2] and actual[0] != actual[1]
    events = []
    native_run = SCALAR._run_native
    requests = []
    def observed_native(arguments, environment, *, budget):
        requests.append(CI.loads_exact_json(Path(arguments[1]).read_text()))
        return native_run(arguments, environment, budget=budget)
    with patch.object(SCALAR, "_python_kernel", return_value=None), \
         patch.object(SCALAR, "_run_native", side_effect=observed_native):
        native = SCALAR.compute_complete_scalar_braided_identity_batch(
            selected, progress=lambda i, phase, state: events.append((i, phase, state)))
    assert native == actual and len(requests) == 1
    assert len(requests[0]["n_groups"]) == 1
    assert len(requests[0]["n_groups"][0]["items"]) == 3
    assert [event for event in events if event[1] == "IDENTITY_KERNEL"] == [
        (i, "IDENTITY_KERNEL", state) for state in ("STARTED", "RETURNED") for i in range(3)]
    assert all((i, "BRAIDED_SPINE_IDENTITY", "RETURNED") in events for i in range(3))

    # The same unlabelled ring with changed source coordinates is a separate
    # native group. Row ordering/explicit zero rows alone do not change N.
    spec = CI.loads_exact_json(raws[0].decode())
    reordered = dict(spec, N=list(reversed(spec["N"])))
    assert SCALAR._labelled_n(spec) == SCALAR._labelled_n(reordered)
    names = {label:"renamed-"+label for label in spec["labels"]}
    renamed = dict(spec, labels=[names[x] for x in reversed(spec["labels"])],
                   unit=names[spec["unit"]], N=[[names[a],names[b],names[c],n] for a,b,c,n in spec["N"]])
    for level in ("F", "R"):
        renamed[level] = {"|".join(names[x] for x in key.split("|")):value for key,value in spec[level].items()}
    assert SCALAR._labelled_n(spec) != SCALAR._labelled_n(renamed)
    requests.clear()
    with patch.object(SCALAR, "_python_kernel", return_value=None), \
         patch.object(SCALAR, "_run_native", side_effect=observed_native):
        relabelled = SCALAR.compute_complete_scalar_braided_identity_batch([raws[0], CI.canonical_bytes(renamed)])
    assert relabelled == [actual[0], actual[0]]
    assert len(requests) == 1 and len(requests[0]["n_groups"]) == 2

    # A genuine unselected coefficient field shares one process; selected
    # inputs keep their Python route, and every repeated occurrence is returned.
    outside = CI.canonical_bytes(A1.generate_primary(3)["spec"])
    reference = REFERENCE.build("identity-batch-a1-level-three", "spec@v3", outside)
    assert OBJECT.execute_closed_presentation(reference, outside, "braided_fusion_category").receipt["body"]["outcome"] == "PROVED"
    assert SCALAR._python_kernel(CI.loads_exact_json(outside.decode())) is None
    expected = SCALAR.compute_complete_scalar_braided_identity_kernel(outside)
    requests.clear()
    with patch.object(SCALAR, "_run_native", side_effect=observed_native):
        mixed = SCALAR.compute_complete_scalar_braided_identity_batch([raws[0], outside, outside, raws[1]])
    assert mixed == [actual[0], expected, expected, actual[1]]
    assert len(requests) == 1 and requests[0]["occurrence_ids"] == ["1", "2"]
    assert len(requests[0]["n_groups"]) == 1

    # Empty and malformed complete inputs never launch. Missing F rows cannot
    # pass through as a shorter system.
    with patch("subprocess.Popen", side_effect=AssertionError("empty/malformed batch launched")):
        assert SCALAR.compute_complete_scalar_braided_identity_batch([]) == []
        for bad in ((), ["text"], [b"{}"], [raws[0], b"{}"]):
            rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(bad))
        incomplete = copy.deepcopy(spec)
        incomplete["F"].pop(next(iter(incomplete["F"])))
        rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch([CI.canonical_bytes(incomplete)]))

    envelope = dict(schema="causal-survivor-scalar-identity-batch-kernel@v1-candidate",
        occurrence_ids=["0","1","2"], occurrence_count=3, result_count=3,
        results=[dict(occurrence_id=str(i), kernel=dict(kernel,
            schema=IDENTITY.KERNEL_SCHEMA, upstream_validity_receipts_consumed_by_python=True))
            for i,kernel in enumerate(actual)],
        diagnostics=dict(n_domain_count=1, orbit_context_construction_count=1,
            braided_identity_evaluation_count=3, one_process_for_complete_batch=True,
            n_context_reused_within_group=True, local_category_algebra_recomputed=False,
            pairwise_comparison_computed=False, catalogue_loaded=False))
    with patch.object(SCALAR, "_python_kernel", return_value=None):
        for change in ("order", "omitted", "diagnostics", "bool-count", "late-kernel", "upstream"):
            damaged = copy.deepcopy(envelope)
            if change == "order": damaged["results"].reverse()
            elif change == "omitted": damaged["results"].pop()
            elif change == "diagnostics": damaged["diagnostics"]["braided_identity_evaluation_count"] = 2
            elif change == "bool-count": damaged["diagnostics"]["n_domain_count"] = True
            elif change == "upstream": damaged["results"][-1]["kernel"]["upstream_validity_receipts_consumed_by_python"] = 1
            else: damaged["results"][-1]["kernel"]["joint_character_lattice_rank"] += 1
            with patch.object(SCALAR, "_run_native", return_value=damaged):
                rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(selected),
                        (SCALAR.CompleteScalarIdentityDisagreement,))
        with patch("subprocess.run", return_value=types.SimpleNamespace(
                returncode=7, stdout=CI.canonical_json(envelope), stderr=None)):
            rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(selected),
                    (SCALAR.CompleteScalarIdentityUnavailable,))
        with patch("subprocess.run", return_value=types.SimpleNamespace(returncode=0, stdout="not json")):
            rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(selected),
                    (SCALAR.CompleteScalarIdentityDisagreement,))
    for value in ("0", "-1", "NaN", "inf", "bad"):
        with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS":value}), \
             patch.object(SCALAR, "_python_kernel", side_effect=AssertionError("bad budget computed")), \
             patch("subprocess.Popen", side_effect=AssertionError("bad budget launched")):
            rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(selected),
                    (SCALAR.CompleteScalarIdentityUnavailable,))
    with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS":"0.01"}), \
         patch.object(SCALAR, "_python_kernel", side_effect=AssertionError("deadline computed in-process")), \
         patch("subprocess.run", side_effect=subprocess.TimeoutExpired("identity", .01)) as launches:
        rejects(lambda: SCALAR.compute_complete_scalar_braided_identity_batch(selected),
                (SCALAR.CompleteScalarIdentityUnavailable,))
        assert launches.call_count == 1 and launches.call_args.kwargs["timeout"] == .01
    print("COMPLETE_BATCH_TRANSPORT_PASS selected=3 native=3 mixed=4 relabelled=2 no_dedup=true", flush=True)


def check_archive_batch():
    n_raw = CI.canonical_bytes(FIXTURE._vec_z2())
    n_reference = REFERENCE.build("survivor-batch-vec-z2", "complete-exact-n-presentation@v1", n_raw)
    with tempfile.TemporaryDirectory(prefix="autotqft-survivor-batch-") as root:
        with PROPOSER.CausalProposalCampaignSession(session_nonce="survivor-batch") as proposer:
            fusion_attempt = ATTEMPT.supervise_scalar_fusion(n_reference, n_raw, base_directory=root,
                attempt_nonce="survivor-fusion", invocation_ordinal=1,
                proposal_session=proposer, source_mode="synthetic_regression")
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                fusion = next(x for x in fusion_attempt.verify_many(verifier_session=verifier)
                              if x.receipt["body"]["outcome"] == "PROVED")
                attempt = ATTEMPT.supervise_scalar_braiding(fusion, base_directory=root,
                    attempt_nonce="survivor-braiding", invocation_ordinal=2,
                    proposal_session=proposer, source_mode="synthetic_regression")
                children = [x for x in attempt.verify_many(parent_verification=fusion, verifier_session=verifier)
                            if x.receipt["body"]["outcome"] == "PROVED"]
            assert len(children) >= 2
            occurrences = [dict(occurrence_id=str(i), fusion_verification=fusion, braided_verification=child)
                           for i,child in enumerate((children[0], children[1], children[0]))]
            visible = io.StringIO()
            with patch.object(SCALAR, "validate_braided_kernel", wraps=SCALAR.validate_braided_kernel) as checks, \
                 patch.object(ATTEMPT, "_open_completed_attempt_state", wraps=ATTEMPT._open_completed_attempt_state) as archives, \
                 patch.object(IDENTITY, "_implementation_binding", wraps=IDENTITY._implementation_binding) as sources, \
                 patch.object(OBJECT, "execute_closed_presentation", side_effect=AssertionError("identity reran C4")), \
                 patch.object(VERIFIER, "execute_braided_child_presentation", side_effect=AssertionError("identity reran C5")), \
                 patch("subprocess.Popen", side_effect=AssertionError("selected occurrence batch launched")), \
                 contextlib.redirect_stderr(visible):
                results = IDENTITY.resolve_braided_survivor_identity_batch(occurrences)
            assert checks.call_count == 3 and sources.call_count == 1
            assert archives.call_count == 2  # One whole F and one whole R archive, not six.
            assert [r["occurrence_id"] for r in results] == ["0","1","2"]
            bodies = [r["result"]["body"] for r in results]
            assert bodies[0]["semantic_subject"] == bodies[2]["semantic_subject"] != bodies[1]["semantic_subject"]
            events = [CI.loads_exact_json(line.removeprefix(IDENTITY._PROGRESS_PREFIX))
                      for line in visible.getvalue().splitlines()]
            assert all(not any(event[k] for k in ("scientific_authority","execution_authority",
                                                 "resume_authority","standalone_authority")) for event in events)
            assert all(any(e["unit_id"] == str(i) and e["phase"] == "BRAIDED_SPINE_IDENTITY" and
                           e["state"] == "RETURNED" for e in events) for i in range(3))
            class BrokenSink:
                def write(self, _text): raise OSError("broken observer")
                def flush(self): raise OSError("broken observer")
            with contextlib.redirect_stderr(BrokenSink()):
                assert IDENTITY.resolve_braided_survivor_identity_batch(occurrences) == results

            # Fresh archive-parent linkage and operational exceptions remain.
            rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch([
                dict(occurrence_id="swapped", fusion_verification=children[0], braided_verification=fusion)]))
            with patch.object(ATTEMPT, "reopen_archive_qualified_verifications", side_effect=OSError("missing archive")):
                rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(occurrences),
                        (IDENTITY.CausalSurvivorIdentityUnavailable,))
            with patch.object(IDENTITY.N_ARTIFACT, "decode_blob", side_effect=MemoryError("resource limit")):
                rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(occurrences), (MemoryError,))

            # Sharing a checked archive never skips a later wrapper's joins.
            # A bad last occurrence must fail before any identity computation.
            with patch.object(SCALAR, "compute_complete_scalar_braided_identity_batch",
                              side_effect=AssertionError("partial occurrence batch computed")):
                for change in ({'_terminal_raw': b'{}'}, {'_selection_raw': b'{}'},
                               {'_route': 'unsupported'}, {'proposal_id': children[1].proposal_id},
                               {'execution': children[1].execution}):
                    bad = [*occurrences[:-1], dict(occurrences[-1],
                        braided_verification=replace(children[0], **change))]
                    rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(bad))

            # A separate call must physically reopen the complete archive,
            # including an unselected sibling, even after a successful call.
            state = ATTEMPT._open_completed_attempt_state(root, fusion_attempt.attempt_id,
                                                          fusion_attempt.terminal_manifest_id)
            sibling = next(p for p in fusion_attempt.proposal_ids if p != fusion.proposal_id)
            sibling_raw = state['batch_state']['batch'].artifact_bytes(sibling)
            paths = [p for p in Path(root).rglob('*') if p.is_file() and p.read_bytes() == sibling_raw]
            assert paths
            path = paths[0]
            path.write_bytes(sibling_raw + b'\n')
            try:
                with patch.object(SCALAR, "compute_complete_scalar_braided_identity_batch",
                                  side_effect=AssertionError("corrupt full archive computed")):
                    rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(occurrences))
            finally:
                path.write_bytes(sibling_raw)
            with contextlib.redirect_stderr(io.StringIO()):
                assert IDENTITY.resolve_braided_survivor_identity_batch(occurrences) == results

            # A completed reader consumes all original bytes without current
            # producer/source lookup. Late corruption never becomes a prefix.
            with patch.object(IDENTITY, "_implementation_binding", side_effect=AssertionError("reader asks for current source")), \
                 patch("subprocess.Popen", side_effect=AssertionError("reader reran science")):
                prepared = IDENTITY._reopen_batch_occurrences(occurrences)
                for row, occurrence in zip(results, prepared):
                    document = row["result"]
                    def validate(record):
                        return IDENTITY.validate_recorded_identity(
                            record, occurrence["fusion"]["proposal_raw"], occurrence["braided_raw"])
                    assert validate(document) == document
                    for change in ("authority", "subject", "lineage", "kernel"):
                        bad = copy.deepcopy(document)
                        if change == "authority": bad["body"]["novelty_authority"] = True
                        elif change == "subject": bad["body"]["semantic_subject"] = bad["body"]["fusion_semantic_parent"]
                        elif change == "lineage": bad["body"]["logical_f"] = bad["body"]["logical_n"]
                        else: bad["body"]["kernel"]["joint_character_lattice_rank"] += 1
                        bad["result_id"] = IDENTITY._result_id(bad["body"])
                        rejects(lambda: validate(bad))
                    # A different, completely valid same-N presentation must
                    # not replace this occurrence under its original archive
                    # references, even with fully reminted outer identities.
                    other = bodies[1] if row["occurrence_id"] != "1" else bodies[0]
                    bad = copy.deepcopy(document)
                    for key in ("logical_n", "logical_f", "logical_r", "kernel",
                                "fusion_semantic_parent", "semantic_subject"):
                        bad["body"][key] = copy.deepcopy(other[key])
                    bad["result_id"] = IDENTITY._result_id(bad["body"])
                    rejects(lambda: validate(bad))
                document = results[-1]["result"]
                for key,value in (("file","../outside.py"), ("file","/outside.py"),
                                  ("byte_length",True), ("byte_length",-1), ("sha256","x"*64)):
                    bad = copy.deepcopy(document)
                    bad["body"]["implementation"]["files"][0][key] = value
                    bad["result_id"] = IDENTITY._result_id(bad["body"])
                    rejects(lambda: validate(bad))
                for value in (False, 1, None):
                    bad = dict(document["body"]["kernel"], upstream_validity_receipts_consumed_by_python=value)
                    rejects(lambda: IDENTITY._validate_kernel(bad, document["body"]["logical_r"]))
            print("COMPLETE_ARCHIVE_BATCH_PASS occurrences=3 checks=3 original_reader=true", flush=True)


def check_ordering():
    compute = SCALAR.compute_complete_scalar_braided_identity_batch
    with patch.object(SCALAR, "compute_complete_scalar_braided_identity_batch",
                      side_effect=AssertionError("empty or invalid batch computed")), \
         patch.object(ATTEMPT, "_open_completed_attempt_state", side_effect=AssertionError("invalid shape opened")):
        assert IDENTITY.resolve_braided_survivor_identity_batch([]) == []
        for bad in ((), [{}], [dict(occurrence_id="x", fusion_verification=1, braided_verification=2)]*2):
            rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(bad))
    reopened = []
    def reopen(wrappers):
        reopened.extend(wrappers)
        return [dict(proposal_raw=b"checked-"+str(value).encode()) for value in wrappers]
    occurrences = [dict(occurrence_id=str(i), fusion_verification=i, braided_verification=i) for i in range(2)]
    def ordered(raws, _environment, *, progress):
        assert reopened == [0,0,1,1] and raws == [b"checked-0", b"checked-1"]
        raise MemoryError("ordering sentinel")
    with patch.object(ATTEMPT, "reopen_archive_qualified_verifications", side_effect=reopen), \
         patch.object(IDENTITY, "_checked_pair", return_value=dict(N={"id":"same", "payload":1})), \
         patch.object(SCALAR, "compute_complete_scalar_braided_identity_batch", side_effect=ordered):
        rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(occurrences), (MemoryError,))
    with patch.object(ATTEMPT, "reopen_archive_qualified_verifications", side_effect=reopen), \
         patch.object(IDENTITY, "_checked_pair", return_value=dict(N={"id":"same", "payload":1})), \
         patch.object(SCALAR, "compute_complete_scalar_braided_identity_batch", return_value=[{}]), \
         patch.object(IDENTITY, "_build_document", side_effect=AssertionError("partial batch was assembled")):
        rejects(lambda: IDENTITY.resolve_braided_survivor_identity_batch(occurrences))
    collision = [{"coordinates":{"N":{"id":"same","payload":i}}} for i in (1,2)]
    rejects(lambda: IDENTITY._batch_n_groups(collision), (CI.IdentityCollisionError,))


def main():
    check_ordering()
    check_transport()
    check_archive_batch()
    print("solver_verifier_causal_survivor_identity_batch_test: PASS full math/transport/archive/old-read controls")


if __name__ == "__main__":
    main()
