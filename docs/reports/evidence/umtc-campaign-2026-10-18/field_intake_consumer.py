"""Whole-consumer control for field_intake_probe.jl's generated inputs.

Use the selected source's configured Python/PYTHONPATH and exact runtime.
Without --common-field, compare independent literals with/without an auxiliary
field witness. With it, compare that existing witness route with public common-
field input on the implementation under test. No prototype dictionary is used
as a public input. Ordinary staging is always removed.
"""
import argparse
import gc
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import threading
from unittest.mock import patch

from autotqft.backends.category_execution import verify_record
from autotqft.evidence.category_record import retain, reopen
from autotqft.realization.category_input import read_category_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_directory", type=Path)
    parser.add_argument("--common-field", action="store_true",
        help="Compare maintained common-field intake with canonical plus the same supplied field")
    parser.add_argument("--canonical-file", type=Path,
        help="Read an existing original input without copying it into the probe directory")
    parser.add_argument("--routes", nargs="+", choices=("canonical", "witness", "field", "field-witness"))
    parser.add_argument("--seconds", type=float, default=120,
        help="Per-call experiment allowance, not a mathematical rejection bound")
    parser.add_argument("--read-repeats", type=int, default=1)
    args = parser.parse_args()
    if args.read_repeats < 1 or args.seconds <= 0:
        parser.error("positive read-repeats and seconds are required")
    trials = []
    routes = args.routes or (("witness", "field", "field", "witness") if args.common_field else (
        "canonical", "witness", "witness", "canonical"))
    for route in routes:
        gc.collect()
        start = time.monotonic()
        print("START actual_consumer " + route, file=sys.stderr, flush=True)
        phase_starts, phase_elapsed, phase_results = {}, {}, {}
        def progress(line):
            text = line.decode("utf-8", errors="replace") if isinstance(line, bytes) else line
            print(text.rstrip(), file=sys.stderr, flush=True)
            try:
                event = json.loads(line)
                phase = event["phase"]
                phase_starts.setdefault(phase, time.monotonic()-start)
                if event["state"] == "RETURNED":
                    phase_elapsed[phase] = event["elapsed_nanoseconds"] / 1e9
                    phase_results[phase] = event
            except (ValueError, KeyError):
                pass  # Operational text has no effect on the exact result.
        source = (args.input_directory / "production-field-control.json" if route in ("field", "field-witness")
                  else args.canonical_file or args.input_directory / "canonical-control.json")
        raw = source.read_bytes()
        coordinates = ((args.input_directory / "canonical-coordinates.json").read_bytes()
                       if route in ("witness", "field-witness") else None)
        stop, memory = threading.Event(), []
        sampler_popen = subprocess.Popen
        def sample():
            while not stop.is_set():
                # Only this read-only observer may launch while ordinary cold
                # consumers are prohibited from starting any subprocess.
                with sampler_popen(["ps", "-axo", "pid=,ppid=,rss="],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
                    stdout, _ = process.communicate(timeout=2)
                processes = [tuple(map(int,row.split())) for row in stdout.splitlines()]
                selected = {os.getpid()}
                while True:
                    expanded = selected | {pid for pid,parent,_ in processes if parent in selected}
                    if expanded == selected:
                        break
                    selected = expanded
                memory.append(sum(rss*1024 for pid,_,rss in processes if pid in selected))
                stop.wait(.2)
        observer = threading.Thread(target=sample)
        observer.start()
        try:
            record = verify_record(raw, braided=True, coefficient_coordinates=coordinates,
                                   deadline=time.monotonic() + args.seconds, progress=progress)
            verification_seconds = time.monotonic() - start
            if record.outcome != "PROVED":
                raise AssertionError(record.checks)
            with tempfile.TemporaryDirectory(prefix="field-consumer-") as directory:
                path = Path(directory) / "CATEGORY.json"
                retention_start = time.monotonic()
                retain(record, path)
                retention_seconds = time.monotonic() - retention_start
                reads = []
                with patch.object(subprocess, "Popen", side_effect=AssertionError("cold reader ran algebra")):
                    for _ in range(args.read_repeats):
                        read_start = time.monotonic()
                        cold = reopen(path)
                        view, _ = read_category_input(directory)
                        reads.append(time.monotonic() - read_start)
                        if cold.input_bytes != raw or cold.witnesses != (
                                {"coefficient_coordinates": coordinates} if coordinates is not None else {}):
                            raise AssertionError("original mathematical input or witness changed")
                if source.read_bytes() != raw:
                    raise AssertionError("original input file changed")
                trial = dict(route=route, seconds=time.monotonic()-start,
                             verification_seconds=verification_seconds,
                             retention_seconds=retention_seconds, read_seconds=reads,
                             input_bytes=len(raw), auxiliary_bytes=len(coordinates or b""),
                             record_bytes=path.stat().st_size, outcome=cold.outcome,
                             phase_starts=phase_starts, phase_elapsed=phase_elapsed,
                             phase_results=phase_results,
                             checks=cold.checks, view_keys=sorted(view))
            if Path(directory).exists():
                raise AssertionError("public control left temporary evidence")
        finally:
            stop.set()
            observer.join()
        trial["peak_sampled_tree_rss"] = max(memory, default=None)
        trials.append(trial)
        print(json.dumps(trial), flush=True)
        del record, cold, view, raw, coordinates
    print(json.dumps(dict(trials=trials, public_direct_field_intake_qualified=any(
        trial["route"] in ("field", "field-witness") for trial in trials))), flush=True)


if __name__ == "__main__":
    main()
