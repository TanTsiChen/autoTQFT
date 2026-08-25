#!/usr/bin/env python3
"""Focused controls for the 39-row rank-eight structured-ansatz package."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_rank8_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_verified_positive_workload_accounting_candidate_test as FIXTURE
import category_l0_rank8_remaining_structured_ansatz_batch_candidate as PACKAGE
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_structured_ansatz_candidate_batch as BATCH


def _rejects(action, label):
    try:
        action()
    except PACKAGE.Rank8RemainingStructuredAnsatzBatchRejected:
        return
    raise AssertionError("rank8 ansatz package accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert PACKAGE.main([]) == 0
    assert stream.getvalue() == (
        "rank8 remaining structured-ansatz batch: UNRUN (Python API only)\n")

    pointed = FIXTURE._pointed()
    group = FIXTURE._group()
    accounting = ACCOUNT.build(pointed, group)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-ansatz-parent-") as parent:
        output = Path(parent) / "package"
        summary = PACKAGE.run(accounting, pointed, group, output)
        assert summary["candidate_count"] == 39
        assert summary["workload_ordinals"] == [
            ordinal for ordinal in range(1, 46)
            if ordinal not in {1, 2, 3, 11, 12, 17}]
        assert summary["public_durable_reopen_passed"] is True
        assert all(summary[field] is False for field in PACKAGE._FALSE_AUTHORITIES)
        assert PACKAGE.reopen(output, accounting, pointed, group) == summary

        package = CI.loads_exact_json(
            (output / PACKAGE._PACKAGE_FILE).read_text(encoding="utf-8"))
        batch_raw = (output / PACKAGE._BATCH_FILE).read_bytes()
        batch = BATCH.loads(batch_raw, root=str(output))
        assert package["body"]["candidate_count"] == 39
        assert batch["body"]["candidate_count"] == 39
        assert [row["candidate_ordinal"] for row in
                package["body"]["candidates"]] == list(range(1, 40))
        assert package["body"]["category_solver_invoked"] is False
        assert package["body"]["category_verifier_invoked"] is False
        assert package["body"]["verified_yield_measured"] is False
        bool_count = copy.deepcopy(package)
        bool_count["body"]["candidate_count"] = True
        try:
            PACKAGE._schema_validator().validate(bool_count)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("rank8 ansatz package accepted bool count")

        workload, _raw, selected = PACKAGE._rows(accounting, pointed, group)
        assert workload["body"]["totals"]["realization_work_item_count"] == 45
        for row, candidate in zip(
                selected, package["body"]["candidates"], strict=True):
            payload = CI.loads_exact_json(
                (output / candidate["ansatz_file"]).read_text(encoding="utf-8"))
            exactified = EXACTIFIER._compile_spec(payload)
            assert exactified["labels"] == row["solver_spec"]["labels"]
            assert exactified["unit"] == row["solver_spec"]["unit"]
            assert exactified["N"] == row["solver_spec"]["N"]
            assert exactified["F"] == row["solver_spec"]["F"] == {}
            assert exactified["R"] == row["solver_spec"]["R"] == {}
            assert candidate["exactified_spec_sha256"] == PACKAGE._sha256(
                CI.canonical_bytes(exactified))
            assert candidate["n_tensor_transport_exact"] is True

        _rejects(lambda: PACKAGE.run(accounting, pointed, group, output),
                 "an existing output root")
        extra = output / "unexpected"
        extra.write_bytes(b"x")
        _rejects(lambda: PACKAGE.reopen(output, accounting, pointed, group),
                 "an extra package leaf")
        extra.unlink()

        first_payload = output / package["body"]["candidates"][0]["ansatz_file"]
        original = first_payload.read_bytes()
        first_payload.write_bytes(original + b" ")
        _rejects(lambda: PACKAGE.reopen(output, accounting, pointed, group),
                 "a changed ansatz payload")
        first_payload.write_bytes(original)

        changed = copy.deepcopy(accounting)
        changed["body"]["remaining_rows"][0]["ring_ordinal"] += 1
        _rejects(lambda: PACKAGE.reopen(output, changed, pointed, group),
                 "a changed accounting row")

        link = output / package["body"]["candidates"][0]["envelope_file"]
        raw = link.read_bytes()
        link.unlink()
        link.symlink_to(output / package["body"]["candidates"][1]["envelope_file"])
        _rejects(lambda: PACKAGE.reopen(output, accounting, pointed, group),
                 "a nested envelope symlink")
        link.unlink()
        link.write_bytes(raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-ansatz-under-repo-",
            dir=str(PACKAGE._ROOT)) as parent:
        target = Path(parent) / "package"
        _rejects(lambda: PACKAGE.run(
            accounting, pointed, group, target), "an output inside the repo")
        assert not target.exists()

    print(
        "category_l0_rank8_remaining_structured_ansatz_batch_candidate_test: "
        "PASS input=45 excluded=6 candidates=39 exactify=39 "
        "solver=0 verifier=0 yield=unmeasured authority=false")


if __name__ == "__main__":
    main()
