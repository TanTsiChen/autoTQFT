"""Verify complete candidate data; the search itself has no verdict authority."""
import argparse
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

from autotqft.backends.category_execution import verify_record
from autotqft.evidence import category, category_record as RECORD, exact_json as JSON


def main(nf_path, candidates_path, output, *, coefficient_coordinates=None, fusion_parent=None):
    output.mkdir()
    started = time.monotonic()
    def event(phase, **fields):
        print(json.dumps(dict(phase=phase, seconds=time.monotonic()-started, **fields)), flush=True)
    def progress(raw):
        sys.stdout.write(raw.decode("utf-8", errors="backslashreplace"))
        sys.stdout.flush()
    def retain(record, name):
        root = output / name
        root.mkdir()
        RECORD.retain(record, root / RECORD.FILE)

    nf_raw = nf_path.read_bytes()
    nf = JSON.loads_source_json(nf_raw)
    assert not nf["R"]
    coordinates = None if coefficient_coordinates is None else coefficient_coordinates.read_bytes()
    proposed = json.loads(candidates_path.read_bytes())
    rows, generator = proposed["candidates"], proposed["generator"]
    inputs = [JSON.canonical_bytes(dict(nf, R=row)) for row in rows]
    bad = dict(rows[0])
    # Nonzero, exact, correctly shaped, but wrong braiding (not missing input).
    key = min(k for k in bad if k.split("|")[:2] == [generator, generator])
    bad[key] = {"rat": [2, 1]}
    inputs.append(JSON.canonical_bytes(dict(nf, R=bad)))
    if fusion_parent is None:
        event("complete_NF_start", bytes=len(nf_raw))
        parent = verify_record(nf_raw, braided=False, progress=progress, new_session=False,
                               coefficient_coordinates=coordinates)
        event("complete_NF_end", outcome=parent.outcome, checks=parent.checks)
    else:
        parent = RECORD.reopen(fusion_parent)
        assert parent.scope == "NF" and JSON.loads_source_json(parent.input_bytes) == nf
        event("original_NF_reopened", outcome=parent.outcome)
    assert parent.outcome == "PROVED", parent.checks
    retain(parent, "NF")
    event("all_R_checks_start", candidates=len(rows), adverse_controls=1)
    children = []
    for ordinal, raw in enumerate(inputs):
        name = f"NFR-{ordinal+1}" if ordinal < len(rows) else "wrong-R"
        event("complete_R_start", name=name)
        record = verify_record(raw, braided=True, fusion_parent=parent, progress=progress,
                               new_session=False, coefficient_coordinates=coordinates)
        children.append(record)
        retain(record, name)
        event("complete_R_end", name=name, outcome=record.outcome, checks=record.checks)
    assert [r.outcome for r in children] == ["PROVED"]*len(rows) + ["DISPROVED"]
    summaries = []
    with patch("subprocess.Popen", side_effect=AssertionError("cold reading cannot execute algebra")):
        for path, original in [(output/"NF", parent)] + [
                (output/(f"NFR-{i+1}" if i < len(rows) else "wrong-R"), row)
                for i,row in enumerate(children)]:
            cold = RECORD.reopen(path / RECORD.FILE)
            assert cold.raw == original.raw
            assert cold.input_bytes == original.input_bytes
            if cold.scope == "NFR":
                assert cold.fusion_parent.raw == parent.raw
                assert cold.witnesses == ({} if coordinates is None else
                                          {"coefficient_coordinates": coordinates})
            if cold.outcome == "PROVED":
                view = category.read(path)
                assert JSON.loads_source_json(view["complete_spec_raw"]) == JSON.loads_source_json(cold.input_bytes)
            summaries.append(dict(file=path.name, scope=cold.scope, outcome=cold.outcome,
                                  bytes=(path / RECORD.FILE).stat().st_size, checks=cold.checks))
    assert nf_path.read_bytes() == nf_raw
    summary = dict(records=summaries, cold_reads_without_execution=True,
                   original_NF_unchanged=True, reused_complete_NF=fusion_parent is not None,
                   supplied_coordinates=coordinates is not None,
                   elapsed_seconds=time.monotonic()-started)
    with (output/"summary.json").open("x") as stream:
        json.dump(summary, stream, indent=2)
    event("receiving_complete", records=len(summaries), elapsed_seconds=summary["elapsed_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nf_path", type=Path)
    parser.add_argument("candidates_path", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--coefficient-coordinates", type=Path)
    parser.add_argument("--fusion-parent", type=Path)
    main(**vars(parser.parse_args()))
