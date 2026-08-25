#!/usr/bin/env python3
"""Focused normal-return outcome and candidate-boundary controls."""

from __future__ import annotations

import contextlib
import copy
import io
import os
from pathlib import Path
import tempfile

import jsonschema

import theory_factorized_braided_candidate_outcome as OUTCOME
import theory_structured_ansatz_candidate_batch_test as FIXTURE


def _rejects(action, label):
    try:
        action()
    except OUTCOME.FactorizedBraidedCandidateOutcomeRejected:
        return
    raise AssertionError("factorized candidate outcome accepted " + label)


def _operations(events, disposition, *, fail=False, wrong_source=False):
    manifest = lambda digit: (
        "closed-artifact-closure-manifest-sha256-" + digit * 64)
    discovery = {
        "profile": "synthetic-factorized-braided@testing-only",
        "stage": disposition,
        "identity_result": {
            "schema": "synthetic-identity@testing-only",
            "artifact_id": "synthetic-identity-sha256-" + "9" * 64,
            "byte_count": 1,
            "sha256": "8" * 64,
            "outcome": (
                "EXACT_IDENTITY_ESTABLISHED"
                if disposition == "EXACT_BRAIDED_IDENTITY_RETURNED" else
                "UNRESOLVED"),
        },
    }
    c6 = {
        "manifest_id": manifest("1"),
        "public_durable_reopen_passed": True,
    }
    c7 = {
        "manifest_id": manifest("2"),
        "public_durable_reopen_passed": True,
    }
    archived = {
        "manifest_id": manifest("3"),
        "verified_category_member": {
            "artifact_id": "synthetic-category-member-sha256-" + "4" * 64,
        },
        "public_durable_reopen_passed": True,
    }

    def require_output(output, source, environment, *, repo):
        del environment, repo
        target = Path(output).absolute()
        assert target.parent != Path(source).absolute()
        if target.exists() or target.is_symlink():
            raise OUTCOME.FactorizedBraidedCandidateOutcomeRejected(
                "focused output is not fresh")
        return target

    def discovery_run(candidate, *, root, output_dir, repo, environment):
        del repo, environment
        events.append("discovery-run")
        assert Path(output_dir).parent == Path(root)
        Path(output_dir).mkdir()
        if fail:
            raise ValueError("synthetic interrupted discovery")
        row = OUTCOME.BATCH.build(
            root, [candidate],
            blocking_profile="braided_fusion_category")["body"][
                "candidates"][0]
        discovery["profile"] = OUTCOME.DISCOVERY.PROFILE
        discovery["source_candidate"] = {
            "schema": "theory-candidate@v1",
            "artifact_id": (
                "theory-candidate-sha256:" + "0" * 64
                if wrong_source else row["candidate_record_id"]),
            "byte_count": row["envelope_byte_count"],
            "sha256": row["envelope_sha256"],
        }
        return copy.deepcopy(discovery)

    def discovery_reopen(candidate, *, root, output_dir, repo):
        del candidate, repo
        events.append("discovery-reopen")
        assert Path(output_dir).parent == Path(root)
        assert Path(output_dir).is_dir()
        return copy.deepcopy(discovery)

    def c6_run(_discovery, _root, output, *, repo, environment):
        del repo, environment
        events.append("c6-run")
        Path(output).mkdir()
        return copy.deepcopy(c6)

    def c7_run(_discovery, _root, output, *, repo, environment):
        del repo, environment
        events.append("c7-run")
        Path(output).mkdir()
        return copy.deepcopy(c7)

    def c6_reopen(_discovery, _root, output, manifest_id, *, repo):
        del repo
        events.append("c6-reopen")
        assert Path(output).is_dir() and manifest_id == c6["manifest_id"]
        return copy.deepcopy(c6)

    def c7_reopen(_discovery, _root, output, manifest_id, *, repo):
        del repo
        events.append("c7-reopen")
        assert Path(output).is_dir() and manifest_id == c7["manifest_id"]
        return copy.deepcopy(c7)

    def archive_run(_discovery, _root, _c6, c6_id, _c7, c7_id,
                    output, *, repo):
        del repo
        events.append("archive-run")
        assert c6_id == c6["manifest_id"] and c7_id == c7["manifest_id"]
        Path(output).mkdir()
        return copy.deepcopy(archived)

    def archive_reopen(output, manifest_id):
        events.append("archive-reopen")
        assert Path(output).is_dir() and manifest_id == archived["manifest_id"]
        return copy.deepcopy(archived)

    return {
        "batch_build": OUTCOME.BATCH.build,
        "stage_input": OUTCOME.SINGLE._stage_candidate_input,
        "require_output": require_output,
        "discovery_run": discovery_run,
        "discovery_reopen": discovery_reopen,
        "c6_run": c6_run,
        "c6_reopen": c6_reopen,
        "c7_run": c7_run,
        "c7_reopen": c7_reopen,
        "archive_run": archive_run,
        "archive_reopen": archive_reopen,
        "mkdtemp": OUTCOME.tempfile.mkdtemp,
        "replace": OUTCOME.os.replace,
        "rmtree": OUTCOME.shutil.rmtree,
        "open_file": OUTCOME.SINGLE._PRODUCTION_OPEN,
        "open_fd": OUTCOME.SINGLE._PRODUCTION_OPEN_FD,
        "fsync": OUTCOME.SINGLE._PRODUCTION_FSYNC,
        "close": OUTCOME.SINGLE._PRODUCTION_CLOSE,
    }


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert OUTCOME.main([]) == 0
    assert stream.getvalue() == (
        "factorized braided candidate outcome: UNRUN "
        "(explicit --run-real required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-outcome-") as parent:
        root = Path(parent) / "source"
        root.mkdir()
        candidate = FIXTURE._candidate(str(root), 1)

        unresolved_events = []
        unresolved_output = Path(parent) / "unresolved"
        unresolved_operations = _operations(
            unresolved_events, "CAUSAL_BRAIDED_UNRESOLVED")
        unresolved = OUTCOME._execute(
            str(root), candidate, unresolved_output, OUTCOME.DISCOVERY.REPO,
            dict(os.environ), unresolved_operations,
            _test_token=OUTCOME._TEST_TOKEN)
        assert unresolved["disposition"] == "UNRESOLVED_NORMAL_RETURN"
        assert unresolved["verified_category_member"] is None
        assert set(path.name for path in unresolved_output.iterdir()) == {
            OUTCOME._INPUT, OUTCOME._SUMMARY_FILE, OUTCOME._OUTCOME_FILE}
        assert not any(event.startswith("c6") or event.startswith("c7") or
                       event.startswith("archive")
                       for event in unresolved_events)
        assert OUTCOME._reopen_core(
            root, candidate, unresolved_output, OUTCOME.DISCOVERY.REPO,
            unresolved_operations) == unresolved

        extra_input = unresolved_output / OUTCOME._INPUT / "EXTRA"
        extra_input.write_bytes(b"not part of the candidate snapshot\n")
        _rejects(lambda: OUTCOME._reopen_core(
            root, candidate, unresolved_output, OUTCOME.DISCOVERY.REPO,
            unresolved_operations), "an extra private input leaf")
        extra_input.unlink()

        linked_input = unresolved_output / OUTCOME._INPUT / "LINK"
        linked_input.symlink_to(OUTCOME._SUMMARY_FILE)
        _rejects(lambda: OUTCOME._reopen_core(
            root, candidate, unresolved_output, OUTCOME.DISCOVERY.REPO,
            unresolved_operations), "a private input symlink")
        linked_input.unlink()

        positive_events = []
        positive_output = Path(parent) / "positive"
        positive_operations = _operations(
            positive_events, "EXACT_BRAIDED_IDENTITY_RETURNED")
        positive = OUTCOME._execute(
            str(root), candidate, positive_output, OUTCOME.DISCOVERY.REPO,
            dict(os.environ), positive_operations,
            _test_token=OUTCOME._TEST_TOKEN)
        assert positive["disposition"] == "VERIFIED_POSITIVE_ARCHIVED"
        assert positive["verified_category_member"] is not None
        assert all(positive[field] is False for field in OUTCOME._FALSE_AUTHORITIES)
        assert {OUTCOME._C6, OUTCOME._C7, OUTCOME._ARCHIVE}.issubset(
            path.name for path in positive_output.iterdir())
        assert positive_events.count("c6-run") == 1
        assert positive_events.count("c7-run") == 1
        assert positive_events.count("archive-run") == 1

        outcome_document, _raw = OUTCOME._read_exact(
            positive_output / OUTCOME._OUTCOME_FILE)
        bool_ordinal = copy.deepcopy(outcome_document)
        bool_ordinal["body"]["candidate_ordinal"] = True
        try:
            OUTCOME._schema_validator().validate(bool_ordinal)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("candidate outcome accepted bool ordinal")

        summary_path = positive_output / OUTCOME._SUMMARY_FILE
        summary_raw = summary_path.read_bytes()
        summary_path.write_bytes(summary_raw + b" ")
        _rejects(lambda: OUTCOME._reopen_core(
            root, candidate, positive_output, OUTCOME.DISCOVERY.REPO,
            positive_operations), "a changed discovery summary")
        summary_path.write_bytes(summary_raw)

        fault_output = Path(parent) / "fault"
        _rejects(lambda: OUTCOME._execute(
            str(root), candidate, fault_output, OUTCOME.DISCOVERY.REPO,
            dict(os.environ), _operations(
                [], "CAUSAL_BRAIDED_UNRESOLVED", fail=True),
            _test_token=OUTCOME._TEST_TOKEN), "an interrupted candidate")
        assert not fault_output.exists()
        assert not tuple(Path(parent).glob(
            ".autotqft-factorized-candidate-outcome-*"))

        wrong_output = Path(parent) / "wrong-source"
        _rejects(lambda: OUTCOME._execute(
            str(root), candidate, wrong_output, OUTCOME.DISCOVERY.REPO,
            dict(os.environ), _operations(
                [], "CAUSAL_BRAIDED_UNRESOLVED", wrong_source=True),
            _test_token=OUTCOME._TEST_TOKEN),
            "a discovery result bound to another candidate")
        assert not wrong_output.exists()

    print(
        "theory_factorized_braided_candidate_outcome_test: PASS "
        "positive=1 unresolved=1 interrupted=0-complete "
        "unresolved_nonexistence=false authority=false")


if __name__ == "__main__":
    main()
