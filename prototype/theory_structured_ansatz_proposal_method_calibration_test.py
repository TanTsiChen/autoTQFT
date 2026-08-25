#!/usr/bin/env python3
"""Cheap source-blind structured-proposal calibration input controls."""

from __future__ import annotations

import contextlib
import copy
import io
from pathlib import Path
import tempfile

import canonical_identity as CI
import db_schema as DBS
import literature_proposal_context as LITERATURE
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_structured_ansatz_proposal_method_calibration as CALIBRATION
import theory_structured_ansatz_proposal_method_experiment as EXPERIMENT


CONTEXT_PATH = (
    Path(__file__).resolve().parent / "literature" /
    "initial_theory_proposal_context_v1.json")


def _reject(action, label):
    try:
        action()
    except (CALIBRATION.StructuredProposalCalibrationRejected, ValueError):
        return
    raise AssertionError("structured proposal calibration accepted " + label)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert CALIBRATION.main([]) == 0
    assert stream.getvalue() == (
        "structured proposal calibration: UNRUN "
        "(materialize through the Python API in a fresh source root)\n")

    context, _raw = LITERATURE.load_context(CONTEXT_PATH)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-calibration-") as temporary:
        root = Path(temporary) / "source"
        root.mkdir()
        package = CALIBRATION.materialize(root, context)
        assert package["authority"] == (
            "untrusted_source_blind_calibration_inputs_no_verdict")
        assert not any(package["authorities"].values())
        assert package["formulae"] == {
            "context_free": "finite cyclic group multiplication",
            "literature_informed": "finite A1 truncated tensor rule",
            "f_or_r_coordinates_supplied": False,
            "external_database_rows_read": False,
        }
        control = package["context_free"]
        informed = package["literature_informed"]
        EXPERIMENT.validate_plan_pair(
            control["plan"], informed["plan"], context)
        assert control["attributions"] is None
        assert len(informed["attributions"]) == 2
        assert len(control["candidate_files"]) == 2
        assert len(informed["candidate_files"]) == 2
        assert "NO LITERATURE PROPOSAL CONTEXT PROVIDED" in (
            EXPERIMENT.render_action_prompt(control["plan"]))
        assert "a1-q6j-construction" in EXPERIMENT.render_action_prompt(
            informed["plan"], context=context)
        for arm in (control, informed):
            assert (root / arm["plan_file"]).read_bytes() == (
                CI.canonical_bytes(arm["plan"]))
        for relative, attribution in zip(
                informed["attribution_files"], informed["attributions"]):
            assert (root / relative).read_bytes() == (
                CI.canonical_bytes(attribution))
        assert {
            path.relative_to(root).as_posix()
            for path in root.rglob("*") if path.is_file()
        } == {
            "context-free-plan.json",
            "literature-informed-plan.json",
            "context_free/payload-01.json",
            "context_free/payload-02.json",
            "context_free/candidate-01.json",
            "context_free/candidate-02.json",
            "literature_informed/payload-01.json",
            "literature_informed/payload-02.json",
            "literature_informed/candidate-01.json",
            "literature_informed/candidate-02.json",
            "literature_informed/attribution-01.json",
            "literature_informed/attribution-02.json",
        }

        expected = {
            "context_free/candidate-01.json": (3, 9),
            "context_free/candidate-02.json": (4, 16),
            "literature_informed/candidate-01.json": (3, 10),
            "literature_informed/candidate-02.json": (4, 20),
        }
        (root / "derived").mkdir()
        for arm in (control, informed):
            for relative in arm["candidate_files"]:
                candidate = EXPERIMENT._load_candidate(str(root), relative)
                relative_path = Path(relative)
                output = "derived/%s-%s.json" % (
                    relative_path.parent.name, relative_path.stem)
                successor = EXACTIFIER.exactify_to_n_only_candidate(
                    candidate, root=str(root), output_file=output)
                raw = (root / output).read_bytes()
                spec = CI.loads_exact_json(raw.decode("utf-8"))
                assert CI.canonical_bytes(spec) == raw
                DBS.validate_spec_v3(spec)
                rank, n_count = expected[relative]
                assert len(spec["labels"]) == rank
                assert len(spec["N"]) == n_count
                assert spec["F"] == {} and spec["R"] == {}
                assert successor["body"]["payload"]["sha256"] == (
                    EXACTIFIER.hashlib.sha256(raw).hexdigest())

        # The informed attribution is candidate-specific and never needed by
        # the context-free plan or exactifier.
        first_informed = EXPERIMENT._load_candidate(
            str(root), informed["candidate_files"][0])
        LITERATURE.validate_attribution(
            informed["attributions"][0], context, first_informed,
            root=str(root))
        _reject(lambda: LITERATURE.validate_attribution(
            informed["attributions"][1], context, first_informed,
            root=str(root)), "cross-candidate attribution")

        nonempty = Path(temporary) / "nonempty"
        nonempty.mkdir()
        (nonempty / "old").write_text("untrusted", encoding="utf-8")
        _reject(lambda: CALIBRATION.materialize(nonempty, context),
                "a nonempty source root")
        remaining_entries = copy.deepcopy([
            row for row in context["body"]["entries"]
            if row["entry_id"] != "a1-q6j-construction"])
        for ordinal, row in enumerate(remaining_entries, 1):
            row["retrieval"]["ordinal"] = ordinal
        without_a1 = LITERATURE.build_context(
            context["body"]["purpose"], remaining_entries)
        missing_context_root = Path(temporary) / "missing-context"
        missing_context_root.mkdir()
        _reject(lambda: CALIBRATION.materialize(
            missing_context_root, without_a1),
            "a context without the selected A1 construction note")
        _reject(lambda: CALIBRATION._a1_ansatz(4),
                "an unreviewed A1 level")
        _reject(lambda: CALIBRATION._cyclic_ansatz(5),
                "an unreviewed cyclic order")

    print(
        "theory_structured_ansatz_proposal_method_calibration_test: PASS "
        "arms=2 candidates=4 exactified=4 f_or_r_supplied=false "
        "external_rows=false authority=false")


if __name__ == "__main__":
    main()
