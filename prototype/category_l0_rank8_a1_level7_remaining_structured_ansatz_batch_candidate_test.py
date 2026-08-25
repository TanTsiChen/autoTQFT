#!/usr/bin/env python3
"""Focused controls for the rank-eight 38-row ansatz package."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_candidate as PACKAGE
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate_test as FIXTURE


def _rejects(action, label):
    try:
        action()
    except PACKAGE.Rank8A1Level7RemainingAnsatzBatchRejected:
        return
    raise AssertionError("rank8 38-row ansatz package accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert PACKAGE.main([]) == 0
    assert stream.getvalue() == (
        "rank8 A1 level7 remaining ansatz batch: UNRUN (Python API only)\n")

    pointed = FIXTURE.BASE_FIXTURE._pointed()
    group = FIXTURE.BASE_FIXTURE._group()
    a1 = FIXTURE._a1()
    accounting = ACCOUNT.build(pointed, group, a1)
    expected_ordinals = [
        ordinal for ordinal in range(1, 46)
        if ordinal not in {1, 2, 3, 11, 12, 17, 31}]
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-a1-ansatz-parent-") as parent:
        output = Path(parent) / "package"
        summary = PACKAGE.run(accounting, pointed, group, a1, output)
        assert summary["candidate_count"] == 38
        assert summary["workload_ordinals"] == expected_ordinals
        assert summary["public_durable_reopen_passed"] is True
        assert all(summary[field] is False for field in PACKAGE._FALSE_AUTHORITIES)
        assert PACKAGE.reopen(output, accounting, pointed, group, a1) == summary

        package = CI.loads_exact_json(
            (output / PACKAGE.BASE._PACKAGE_FILE).read_text(encoding="utf-8"))
        batch_raw = (output / PACKAGE.BASE._BATCH_FILE).read_bytes()
        batch = PACKAGE.BASE.BATCH.loads(batch_raw, root=str(output))
        assert package["body"]["candidate_count"] == 38
        assert package["body"]["excluded_verified_positive_count"] == 7
        assert batch["body"]["candidate_count"] == 38
        assert [row["candidate_ordinal"] for row in
                package["body"]["candidates"]] == list(range(1, 39))
        assert [row["workload_ordinal"] for row in
                package["body"]["candidates"]] == expected_ordinals
        assert package["body"]["category_solver_invoked"] is False
        assert package["body"]["category_verifier_invoked"] is False
        assert package["body"]["verified_yield_measured"] is False
        assert all(value is False
                   for value in package["body"]["authorities"].values())
        assert len(package["body"]["implementation"]["source_bindings"]) == 10

        changed = copy.deepcopy(package)
        changed["body"]["candidate_count"] = True
        try:
            PACKAGE._validator().validate(changed)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError("rank8 38-row package accepted bool count")

        workload, _raw, selected = PACKAGE._rows(
            accounting, pointed, group, a1)
        assert workload["body"]["totals"]["realization_work_item_count"] == 45
        for row, candidate in zip(
                selected, package["body"]["candidates"], strict=True):
            payload = CI.loads_exact_json(
                (output / candidate["ansatz_file"]).read_text(encoding="utf-8"))
            exactified = PACKAGE.BASE.EXACTIFIER._compile_spec(payload)
            assert exactified["labels"] == row["solver_spec"]["labels"]
            assert exactified["unit"] == row["solver_spec"]["unit"]
            assert exactified["N"] == row["solver_spec"]["N"]
            assert exactified["F"] == row["solver_spec"]["F"] == {}
            assert exactified["R"] == row["solver_spec"]["R"] == {}
            assert candidate["n_tensor_transport_exact"] is True

        _rejects(
            lambda: PACKAGE.run(accounting, pointed, group, a1, output),
            "an existing output root")
        extra = output / "unexpected"
        extra.write_bytes(b"x")
        _rejects(
            lambda: PACKAGE.reopen(output, accounting, pointed, group, a1),
            "an extra package leaf")
        extra.unlink()

        first = output / package["body"]["candidates"][0]["ansatz_file"]
        original = first.read_bytes()
        first.write_bytes(original + b" ")
        _rejects(
            lambda: PACKAGE.reopen(output, accounting, pointed, group, a1),
            "a changed payload")
        first.write_bytes(original)

        changed_accounting = copy.deepcopy(accounting)
        changed_accounting["body"]["remaining_rows"][0]["ring_ordinal"] += 1
        _rejects(
            lambda: PACKAGE.reopen(
                output, changed_accounting, pointed, group, a1),
            "a changed accounting row")

        link = output / package["body"]["candidates"][0]["envelope_file"]
        raw = link.read_bytes()
        link.unlink()
        link.symlink_to(
            output / package["body"]["candidates"][1]["envelope_file"])
        _rejects(
            lambda: PACKAGE.reopen(output, accounting, pointed, group, a1),
            "a nested envelope symlink")
        link.unlink()
        link.write_bytes(raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank8-a1-ansatz-under-repo-",
            dir=str(PACKAGE._ROOT)) as parent:
        target = Path(parent) / "package"
        _rejects(
            lambda: PACKAGE.run(accounting, pointed, group, a1, target),
            "an output inside the repository")
        assert not target.exists()

    print(
        "category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_"
        "candidate_test: PASS input=45 excluded=7 candidates=38 exactify=38 "
        "solver=0 verifier=0 yield=unmeasured authority=false")


if __name__ == "__main__":
    main()
