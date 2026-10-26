"""Verify complete candidate data; the search itself has no verdict authority."""
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

from autotqft.backends.category_execution import CategoryVerificationSession
from autotqft.evidence import category, category_record as RECORD, exact_json as JSON


def main(nf_path, candidates_path, output):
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
    proposed = json.loads(candidates_path.read_bytes())
    rows, generator = proposed["candidates"], proposed["generator"]
    inputs = [JSON.canonical_bytes(dict(nf, R=row)) for row in rows]
    bad = dict(rows[0])
    # Nonzero, exact, correctly shaped, but wrong braiding (not missing input).
    key = min(k for k in bad if k.split("|")[:2] == [generator, generator])
    bad[key] = {"rat": [2, 1]}
    inputs.append(JSON.canonical_bytes(dict(nf, R=bad)))
    with CategoryVerificationSession(new_session=False) as session:
        event("complete_NF_start", bytes=len(nf_raw))
        parent, = session.verify_many([nf_raw], braided=False, progress=progress)
        retain(parent, "NF")
        event("complete_NF_end", outcome=parent.outcome, checks=parent.checks)
        assert parent.outcome == "PROVED", parent.checks
        event("all_R_checks_start", candidates=len(rows), adverse_controls=1)
        children = session.verify_many(inputs, braided=True, fusion_parent=parent, progress=progress)
        for ordinal, record in enumerate(children):
            name = f"NFR-{ordinal+1}" if ordinal < len(rows) else "wrong-R"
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
            if cold.outcome == "PROVED":
                view = category.read(path)
                assert JSON.loads_source_json(view["complete_spec_raw"]) == JSON.loads_source_json(cold.input_bytes)
            summaries.append(dict(file=path.name, scope=cold.scope, outcome=cold.outcome,
                                  bytes=(path / RECORD.FILE).stat().st_size, checks=cold.checks))
    assert nf_path.read_bytes() == nf_raw
    summary = dict(records=summaries, cold_reads_without_execution=True,
                   original_NF_unchanged=True, elapsed_seconds=time.monotonic()-started)
    with (output/"summary.json").open("x") as stream:
        json.dump(summary, stream, indent=2)
    event("receiving_complete", records=len(summaries), elapsed_seconds=summary["elapsed_seconds"])


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
