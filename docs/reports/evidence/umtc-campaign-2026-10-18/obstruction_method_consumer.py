"""Qualify an actual partial-F research consumer, not a new obstruction theorem.

Usage: obstruction_method_consumer.py ORIGINAL_ARCHIVES FRESH_RESULT_JSON
Read the originals through the independent audit; stage only selected values
and equation coordinates. Never give the method stored equations or weights.
All worker staging and source copies are disposable; originals remain read-only.
"""
from copy import deepcopy
import inspect
import json
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
from unittest.mock import patch

from autotqft.completion import pentagon
from autotqft.dshworker import Worker
from autotqft.evidence import files as FILES

import obstruction_audit as AUDIT
import obstruction_method as METHOD


def selected_input(problem):
    Q = problem.Q
    used = sorted({i for value in problem.F.values() for mask in value
                   for i in range(len(Q.roots)) if mask & (1 << i)})
    local = {old: new for new, old in enumerate(used)}
    encoded = []
    for key, value in sorted(problem.F.items()):
        terms = [dict(coefficient=Q.enc(c),
                      positive_root_ids=[local[i] for i in used if mask & (1 << i)])
                 for mask, c in sorted(value.items())]
        # Bind the smaller representation to the original normalized values.
        assert Q.expression(terms, [Q.roots[i] for i in used]) == value
        encoded.append(dict(coordinate=list(key), value=terms))
    return dict(labels=list(range(len(problem.N))),
                N=[[a, b, c, n] for a, plane in enumerate(problem.N)
                   for b, row in enumerate(plane) for c, n in enumerate(row) if n],
                positive_roots=[dict(radicand=Q.enc(Q.roots[i])) for i in used],
                F=encoded,
                equations=[{k: v for k, v in row.items() if k != "index"}
                           for row in problem.contexts])


def check_certificate(problem, data, report, *, released=frozenset()):
    """Independent contractions and original F; no public-tool or method calls."""
    Q = problem.Q
    AUDIT.require(report["status"] == "fixed_partial_F_inconsistent", "not an obstruction")
    AUDIT.require(data["labels"] == list(range(len(problem.N))) and
                  data["N"] == [[a, b, c, n] for a, plane in enumerate(problem.N)
                                for b, row in enumerate(plane) for c, n in enumerate(row) if n],
                  "different fusion data")
    AUDIT.require(data["equations"] == [{k: v for k, v in c.items() if k != "index"}
                                      for c in problem.contexts], "different equation scope")
    roots = [Q.dec(r["radicand"]) for r in data["positive_roots"]]
    for row in data["F"]:
        key = tuple(row["coordinate"])
        AUDIT.require(Q.expression(row["value"], roots) == problem.F[key],
                      "input differs from original partial F")
    AUDIT.require({tuple(row["coordinate"]) for row in data["F"]} == set(problem.F),
                  "different fixed F scope")
    weights = [Q.expression(value, roots) for value in report["weights"]]
    AUDIT.require(len(weights) == len(problem.contexts), "wrong certificate length")
    rows = [AUDIT.equation(Q, AUDIT.contractions(problem.N, c), problem.F, released)
            for c in problem.contexts]
    combined = AUDIT.combination(Q, rows, weights)
    AUDIT.require(set(combined) == {()}, "certificate leaves unknown terms")
    residual = combined[()]
    AUDIT.require(residual == Q.expression(report["residual"], roots), "wrong residual")
    interval = Q.nonzero_monomial(residual)
    mask, coefficient = next(iter(residual.items()))
    norm = coefficient * Q.conjugate(coefficient) * Q.square(mask)
    AUDIT.require(norm == Q.dec(report["squared_norm"]), "wrong squared norm")
    return dict(all_original_contractions_replayed=True, nonzero_interval=interval)


def frozen_source():
    # Reuse just the already qualified mathematical implementation. In particular
    # no original-file reader, certificate, expected rank or campaign code runs.
    return (Path(METHOD.__file__).read_text(encoding="utf-8") + "\n\n" +
            inspect.getsource(AUDIT.require) + "\n\n" + inspect.getsource(AUDIT.Radicals))


def run(archives, result_path):
    if result_path.exists():
        raise ValueError("use a fresh result path")
    started = time.monotonic()
    archive_files = [archives / f"member-{i}.tar.gz" for i in (13, 14, 19)]
    def file_state(path):
        st = path.stat()
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns
    original_stats = {p: file_state(p) for p in archive_files}
    problem = AUDIT.load_problem(archives)
    data = selected_input(problem)
    assert len(data["F"]) == 34 and len(data["positive_roots"]) == 12
    direct = METHOD.analyze(data, tools=pentagon, radical_type=AUDIT.Radicals)
    independent = check_certificate(problem, data, direct)
    assert (direct["coefficient_rank"], direct["augmented_rank"]) == (4, 5)
    controls = {}
    for i in range(len(data["equations"])):
        dropped = deepcopy(data)
        del dropped["equations"][i]
        result = METHOD.analyze(dropped, tools=pentagon, radical_type=AUDIT.Radicals)
        assert result["status"] == "consistent_selected_equations", result
        controls[f"drop_equation_{i}"] = result["status"]

    # Select one fixed coefficient whose release introduces a genuine product
    # of unknowns. Selection uses independent contractions, not method internals.
    released_key = next(key for key in sorted(problem.F)
                        if any(len(m) > 1 for terms in problem.contractions
                               for m in AUDIT.equation(problem.Q, terms, problem.F, {key})))
    released = deepcopy(data)
    released["F"] = [row for row in released["F"] if tuple(row["coordinate"]) != released_key]
    nonlinear = METHOD.analyze(released, tools=pentagon, radical_type=AUDIT.Radicals)
    assert nonlinear["status"] == "nonlinear_not_decided", nonlinear
    controls["released_fixed_value"] = dict(coordinate=released_key, status=nonlinear["status"])
    altered = deepcopy(direct)
    altered["weights"][0] = []
    wrong_norm = deepcopy(direct)
    wrong_norm["squared_norm"] = [[0, 1]]
    for name, report, options in (
            ("changed_weight", altered, {}), ("changed_norm", wrong_norm, {}),
            ("original_certificate_after_release", direct, {"released": {released_key}})):
        try:
            check_certificate(problem, data, report, **options)
        except ValueError:
            controls[name] = "rejected_by_independent_checker"
        else:
            raise AssertionError(f"independent checker accepted {name}")
    print("fresh elimination and independent certificate/adverse checks pass", flush=True)

    statement = dict(
        subject="Selected-pentagon obstruction for a supplied partial F table",
        assumptions=["Q(zeta35) coefficients and certified positive square roots",
                     "Source-row F convention; specified supplied values held fixed"],
        theorem_dependencies=[],
        input_domain=dict(description="Selected integer-labelled matrix pentagons",
                          parameter_schema={"type": "object"}),
        output_profile="untrusted-research-report",
        intended_benefit="Reusable scoped research; no category or ring-exclusion authority")
    source = frozen_source()
    direct_json = json.loads(json.dumps(direct))
    with tempfile.TemporaryDirectory(prefix="partial-f-method-") as temporary:
        producer = Worker(Path(temporary) / "producer", "method-development")
        receiver = Worker(Path(temporary) / "receiver", "method-development")
        try:
            def call(worker, verb, params):
                result = worker.dispatch("method-development." + verb, params)
                worker.checkpoint()
                return result

            call(producer, "propose_method", dict(
                name="partial-obstruction", statement=statement, python_source=source,
                rationale="Regenerate contractions and derive an exact inconsistency certificate."))
            (producer.run_root / "data").mkdir()
            input_count = 0

            def staged_attempt(value):
                nonlocal input_count
                input_count += 1
                selected = {"input_path": f"data/partial-{input_count}.json"}
                FILES.write_bytes_new(producer.run_root / selected["input_path"],
                                      json.dumps(value).encode("utf-8"))
                attempt = call(producer, "run_method", dict(
                    name="partial-obstruction", slots=1, parameters=[{}],
                    input_files={"partial.json": selected}))
                assert attempt["candidates"] == [], attempt
                returned, = attempt["experiments"]
                if returned["classification"] != "research_report":
                    return selected, returned, None
                feedback = call(producer, "feedback", dict(
                    name="partial-obstruction", report_reference=returned["reference"]))
                return selected, returned, feedback["experiments"][0]["report"]["data"]

            method_started = time.monotonic()
            original_input, original_row, actual = staged_attempt(data)
            assert actual == direct_json, original_row
            check_certificate(problem, data, actual)
            confined_seconds = time.monotonic() - method_started
            for name, value, wanted in (
                    ("consistent_subset", dropped, "consistent_selected_equations"),
                    ("nonlinear_release", released, "nonlinear_not_decided")):
                _, row, result = staged_attempt(value)
                assert result is not None and result["status"] == wanted, row
                controls["confined_" + name] = result["status"]
            invalid = deepcopy(data)
            invalid["F"][0]["value"][0]["coefficient"][0][0] = 0.5
            _, row, result = staged_attempt(invalid)
            assert result is None and row["classification"] == "implementation_failure", row
            controls["confined_inexact_input"] = row["classification"]

            producer_bytes = {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                selection = dict(method_root="producer", name="partial-obstruction", version=1)
                read = call(receiver, "read_method", dict(
                    selection, report_reference=original_row["reference"]))
                assert read["experiments"][0]["report"]["data"] == actual
                reused = call(receiver, "apply_method", dict(
                    selection, slots=1, parameters=[{}],
                    input_files={"partial.json": dict(original_input, method_root="producer")}))
                assert reused["candidates"] == [], reused
                reused_row, = reused["experiments"]
                assert reused_row["classification"] == "research_report", reused_row
                feedback = call(receiver, "feedback", dict(
                    selection, report_reference=reused_row["reference"]))
                reused_report = feedback["experiments"][0]["report"]["data"]
                assert reused_report == actual
                check_certificate(problem, data, reused_report)
            assert all(p.read_bytes() == raw for p, raw in producer_bytes.items())
            assert not producer.ledger["candidates"] and not receiver.ledger["candidates"]
        finally:
            receiver.close()
            producer.close()
    assert not Path(temporary).exists()
    assert all(file_state(p) == before for p, before in original_stats.items())
    result = dict(
        scope="Actual untrusted method/feedback/reuse qualification of a known partial-F obstruction",
        rank=len(problem.N), maximum_multiplicity=max(n for plane in problem.N for row in plane for n in row),
        selected_input_bytes=len(json.dumps(data, separators=(",", ":")).encode()),
        original_archive_files_read=len(archive_files), original_archives_unchanged=True,
        selected_positive_roots=len(data["positive_roots"]), selected_fixed_F=len(data["F"]),
        excluded_method_inputs=["archived equations", "elimination weights", "ranks", "verdict",
                                "complete table", "original campaign workflow"],
        issue="406: ordinary selected mathematical file intake",
        method_source_bytes=len(source.encode()), independently_checked_certificate=direct,
        independence="Separate full contraction implementation; audited radical arithmetic is shared",
        independent_check=independent, controls=controls,
        actual_feedback_and_frozen_reuse="identical report; no candidate or category minted",
        confined_input_and_method_seconds=confined_seconds,
        total_seconds=time.monotonic() - started,
        parent_maxrss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                            (1 if sys.platform == "darwin" else 1024),
        temporary_material="all inputs, method copies, reports and worker roots disposed",
        model_invocations=0, new_category=False, new_theorem=False, trusted_tool_adoption=False)
    with result_path.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items()
                      if k != "independently_checked_certificate"}, indent=2), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
