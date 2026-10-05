"""Focused controls for typed one-closed-presentation receipt production."""

import copy
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import os
import pickle
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import closed_object as EXECUTOR
from autotqft.verification import local_batch as BATCH
from autotqft.completion import representations as REPRESENTATIONS
from autotqft.realization import category_input as CATEGORY_INPUT


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (OSError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("closed-object executor accepted " + label)


def _positive_kernel():
    return {
        "schema": EXECUTOR.KERNEL_SCHEMA,
        "scope": EXECUTOR.KERNEL_SCOPE,
        "categorical_profile": "braided_fusion_category",
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "braided": {"outcome": "PROVED", "detail": "braiding proved"},
        "outcome": "PROVED",
        "detail": "closed braided presentation proved",
    }


def _exercise_independent_math_and_proof(kind="scalar"):
    """Qualify selected mathematical reuse, not the whole research mainline."""
    # Fresh interpreters matter: an import guard in this test process would
    # miss dependencies already loaded by the ordinary consumer tests above.
    program = r'''
import importlib.abc
import subprocess
import sys
from unittest import mock

phase, kind, destination = sys.argv[1:]
blocked = ("autotqft.search", "autotqft.dshworker", "autotqft.realization",
           "autotqft.evidence.finite_symmetry")
if phase == "read":
    blocked += ("autotqft.completion",)

def forbidden(name):
    return any(name == prefix or name.startswith(prefix + ".") for prefix in blocked)

class WithoutResearchHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if forbidden(fullname):
            raise AssertionError("mathematical boundary imported " + fullname)

assert not any(forbidden(name) for name in sys.modules)
sys.meta_path.insert(0, WithoutResearchHost())
from autotqft.verification import closed_object as executor
from autotqft.evidence import exact_json as canonical
from autotqft.evidence import reference

profile = "fusion_category" if kind in ("subcategory-nf", "deligne-nf") else "braided_fusion_category"
sizes = {"scalar": (3, 1), "matrix": (4, 2), "pointed-v4": (4, 1),
         "pointed-z2-z4": (8, 1), "pointed-z3-z3": (9, 1), "bicharacter": (4, 1),
         "ty-v4": (5, 1), "ty-e3": (9, 1), "subcategory-scalar": (3, 1),
         "subcategory-matrix": (4, 2), "subcategory-nf": (4, 2), "a1": (2, 1),
         "deligne-scalar": (4, 1), "deligne-matrix": (4, 2),
         "deligne-nf": (4, 2), "deligne-selected": (4, 2)}
if phase == "produce":
    from autotqft.completion import representations, pointed, tambara_yamagami, subcategory, quantum_group
    if kind.startswith("deligne-"):
        from autotqft.completion import deligne
        factor = (pointed.V4.construct([1, 0], 0)["spec"] if kind == "deligne-scalar"
                  else representations.group_representation("a4"))
        unit = dict(schema="spec@v3", indexing="scalar@v1", labels=["u"], unit="u",
                    ring="Vec", cat="Vec", N=[["u", "u", "u", 1]], F={}, R={},
                    multiplicity_free=True, unrecognised=[])
        other = pointed.BICHARACTER.construct([[0, 0], [1, 0]])["spec"] if kind == "deligne-selected" else unit
        selected = [[a, other["unit"]] for a in factor["labels"]] if kind == "deligne-selected" else None
        spec = deligne.product_spec(factor, other, simple_pairs=selected, braided=profile != "fusion_category")
    elif kind in ("scalar", "matrix") or kind.startswith("subcategory-"):
        spec = (representations.group_representation("dihedral", 3)
                if kind in ("scalar", "subcategory-scalar")
                else representations.group_representation("a4"))
        if kind.startswith("subcategory-"):
            if profile == "fusion_category":
                spec["R"] = {}
            spec = subcategory.restrict_spec(spec, spec["labels"], braided=profile != "fusion_category")
    elif kind.startswith("pointed-"):
        operation = {"pointed-v4": pointed.V4, "pointed-z2-z4": pointed.Z2_Z4,
                     "pointed-z3-z3": pointed.Z3_Z3}[kind]
        spec = operation.construct([1, 1], 1)["spec"]
    elif kind == "bicharacter":
        spec = pointed.BICHARACTER.construct([[0, 0], [1, 0]])["spec"]
    elif kind.startswith("ty-"):
        group = tambara_yamagami.V4 if kind == "ty-v4" else tambara_yamagami.E3
        matrix = [[int(i == j) for i in range(group.dimension)] for j in range(group.dimension)]
        spec = tambara_yamagami.braided_elementary_two(
            group, matrix, 1, [1] * group.dimension, 1)["spec"]
    else:
        assert kind == "a1"
        spec = quantum_group.generate_a1(1)
    raw = canonical.canonical_bytes(spec)
    subject = reference.build("independent-complete-input", "spec@v3", raw)
    execution = executor.execute_closed_presentation(subject, raw, profile)
    assert execution.receipt["body"]["outcome"] == "PROVED"
    retained = executor.persist_closed_execution(execution, destination)
    assert retained.receipt == execution.receipt
    assert retained.artifact_bytes(subject["artifact_id"]) == raw
else:
    # A later reader has no constructor, research run or verifier execution.
    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("reader launched backend")), \
            mock.patch.object(executor, "execute_closed_presentation",
                              side_effect=AssertionError("reader reran verification")):
        retained = executor.reopen_closed_execution(destination)
    raw = retained.artifact_bytes(retained.receipt["body"]["subject"]["artifact_id"])
    spec = canonical.loads_exact_json(raw.decode("utf-8"))
    assert retained.receipt["body"]["outcome"] == "PROVED"
    assert retained.receipt["body"]["proposition_profile"] == (
        "fusion-category-validity@v1" if profile == "fusion_category" else
        "braided-fusion-category-validity@v1")
assert (len(spec["labels"]), max(row[3] for row in spec["N"])) == sizes[kind]
assert not any(forbidden(name) for name in sys.modules)
print(phase + ": " + kind + " independent complete proof PASS")
'''
    with tempfile.TemporaryDirectory(prefix="independent-complete-proof-") as temporary:
        destination = Path(temporary) / "proof"
        for phase in ("produce", "read"):
            before = ({p.name: p.read_bytes() for p in destination.iterdir()}
                      if phase == "read" else None)
            # This bounds a small regression control, not scientific execution.
            result = subprocess.run([sys.executable, "-B", "-c", program,
                                     phase, kind, str(destination)],
                                    capture_output=True, text=True, timeout=180)
            assert result.returncode == 0, result.stdout + result.stderr
            assert f"{phase}: {kind} independent complete proof PASS" in result.stdout
            if before is not None:
                assert before == {p.name: p.read_bytes() for p in destination.iterdir()}
    print("INDEPENDENT_MATH_AND_PROOF_" + kind.upper() + "_PASS")


def _exercise_python_scalar():
    scalar = EXECUTOR.SCALAR
    spec = REPRESENTATIONS.group_representation("dihedral", 3)
    raw = CI.canonical_bytes(spec)
    parsed = scalar.selected_presentation(raw)
    assert parsed is not None
    # Real primary production, complete retention and replay must not need an
    # unused Julia installation. This does not replace the independent C6 run.
    with mock.patch("subprocess.Popen", side_effect=AssertionError("Python primary launched a process")), \
            tempfile.TemporaryDirectory(prefix="python-primary-retention-") as temporary, \
            mock.patch.dict(os.environ, {}, clear=True):
        reference = REFERENCE.build("python-primary-input", "spec@v3", raw)
        execution = EXECUTOR.execute_closed_presentation(
            reference, raw, "braided_fusion_category", environment={})
        assert execution.receipt["body"]["outcome"] == "PROVED"
        runtime_id = execution.receipt["body"]["runtime_contract"]["artifact_id"]
        runtime = CI.loads_exact_json(execution.artifact_bytes(runtime_id).decode())
        assert runtime["body"]["julia_runtime"] is None
        destination = Path(temporary) / "complete"
        source = Path(temporary) / "input.json"
        source.write_bytes(raw)
        summary = StringIO()
        with redirect_stdout(summary):
            assert EXECUTOR.main(["verify", str(source), str(destination),
                                  "--profile", "braided_fusion_category"]) == 0
        observed = CI.loads_exact_json(summary.getvalue())
        assert observed["outcome"] == "PROVED" and observed["fresh_verification_executed"] is True
        assert observed["identity_executed"] is False and observed["release_authority"] is False
        source.unlink()
        original = {p.name: p.read_bytes() for p in destination.iterdir()}
        with mock.patch.object(EXECUTOR, "_implementation_snapshot",
                side_effect=AssertionError("recorded Python proof requested current sources")), \
                mock.patch.object(scalar, "check", side_effect=AssertionError("reader repeated verification")):
            recorded = EXECUTOR.reopen_closed_execution(destination)
            assert recorded.artifact_bytes(recorded.receipt["body"]["subject"]["artifact_id"]) == raw
            view = CATEGORY_INPUT.export_category_input(destination)
            assert view["complete_presentation"] == spec
            assert view["presentation_summary"]["completeness"] == "complete_N_F_R"
            replay = StringIO()
            with redirect_stdout(replay):
                assert EXECUTOR.main(["reopen", str(destination)]) == 0
            assert CI.loads_exact_json(replay.getvalue()) == dict(observed, fresh_verification_executed=False)
        assert original == {p.name: p.read_bytes() for p in destination.iterdir()}
        assert RECEIPT.recorded_kernel(execution.receipt, execution.artifact_bytes, schema=EXECUTOR.KERNEL_SCHEMA) == (
            RECEIPT.recorded_kernel(recorded.receipt, recorded.artifact_bytes, schema=EXECUTOR.KERNEL_SCHEMA))
        with mock.patch.object(EXECUTOR, "_run_python_kernel", side_effect=OSError("runtime unavailable")):
            try:
                EXECUTOR.execute_closed_presentation(reference, raw, "braided_fusion_category", environment={})
            except EXECUTOR.ClosedObjectUnavailable:
                pass
            else:
                raise AssertionError("operational failure became a mathematical verdict")
    def run(value):
        encoded = CI.canonical_bytes(value)
        return EXECUTOR._run_python_kernel(scalar.selected_presentation(encoded),
            "braided_fusion_category", environment={})[0]
    with mock.patch.object(BATCH.PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected Python math invoked native")), \
            mock.patch.object(scalar, "check", wraps=scalar.check) as fusion:
        kernel = run(spec)
        assert fusion.call_count == 1 and kernel["outcome"] == "PROVED"
        EXECUTOR.validate_closed_object_kernel(kernel, "braided_fusion_category", scalar_only=True)
        for table in ("F", "R"):
            broken = copy.deepcopy(spec)
            if table == "F":
                a = next(x for x in spec["labels"] if x != spec["unit"])
                key = "|".join((a,parsed["dual"][a],a,a,spec["unit"],spec["unit"]))
            else:
                key = next(iter(spec["R"]))
            broken[table][key] = {"rat": [0,1]}
            assert run(broken)["outcome"] == "DISPROVED"
            missing = copy.deepcopy(spec)
            del missing[table][key]
            assert scalar.selected_presentation(CI.canonical_bytes(missing)) is None
        dense = copy.deepcopy(spec)
        n = {(a,b,c):value for a,b,c,value in spec["N"]}
        dense["N"] = [[a,b,c,n.get((a,b,c),0)] for a in spec["labels"]
                      for b in spec["labels"] for c in spec["labels"]]
        assert run(dense) == kernel
        with mock.patch.object(scalar.NF, "Field", side_effect=scalar.NF.FieldConstructionError("injected")):
            assert run(spec)["outcome"] == "UNRESOLVED"
        with mock.patch.object(scalar, "check_stages", side_effect=ValueError("injected")):
            assert run(spec)["outcome"] == "IMPLEMENTATION_FAILURE"
        with mock.patch.object(scalar, "check_stages", side_effect=MemoryError("injected")):
            try:
                run(spec)
            except MemoryError:
                pass
            else:
                raise AssertionError("resource failure became a kernel verdict")
    assert CI.canonical_bytes(spec) == raw
    double = REPRESENTATIONS.quantum_double()
    parsed = scalar.selected_presentation(CI.canonical_bytes(double))
    assert parsed is not None
    with mock.patch("subprocess.Popen", side_effect=AssertionError("quadratic primary invoked native")):
        assert run(double)["outcome"] == "PROVED"
        for table in ("F", "R"):
            broken = copy.deepcopy(double)
            a = next(x for x in double["labels"] if x != double["unit"])
            key = ("|".join((a,parsed["dual"][a],a,a,double["unit"],double["unit"]))
                   if table == "F" else next(iter(double["R"])))
            broken[table][key] = {"rat": [0,1]}
            assert run(broken)["outcome"] == "DISPROVED"
            del broken[table][key]
            assert scalar.selected_presentation(CI.canonical_bytes(broken)) is None
    changed_phase = copy.deepcopy(double)
    changed_phase["R"][next(iter(changed_phase["R"]))] = scalar.NF.serialize(scalar.sympy.I)
    # Q(sqrt(-3), i) is inside the qualified Q(zeta_24) arithmetic domain.
    # Arithmetic selection is not scientific acceptance of the changed R.
    assert scalar.selected_presentation(CI.canonical_bytes(changed_phase)) is not None
    with mock.patch.object(BATCH.PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("admitted phase invoked native")):
        assert run(changed_phase)["outcome"] == "DISPROVED"
    outside = copy.deepcopy(double)
    outside["R"][next(iter(outside["R"]))] = scalar.NF.serialize(scalar.sympy.sqrt(5))
    assert scalar.selected_presentation(CI.canonical_bytes(outside)) is None
    with mock.patch.object(BATCH.PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected rational rank 7--9 math invoked native")):
        for order in (8, 10, 11, 12):
            rational = REPRESENTATIONS.group_representation("dihedral", order)
            parsed = scalar.selected_presentation(CI.canonical_bytes(rational))
            assert parsed is not None and run(rational)["outcome"] == "PROVED"
            for table in ("F", "R"):
                broken = copy.deepcopy(rational)
                a = next(x for x in rational["labels"] if x != rational["unit"])
                key = ("|".join((a,parsed["dual"][a],a,a,rational["unit"],rational["unit"]))
                       if table == "F" else next(iter(rational["R"])))
                broken[table][key] = {"rat": [0,1]}
                assert run(broken)["outcome"] == "DISPROVED"
                del broken[table][key]
                assert scalar.selected_presentation(CI.canonical_bytes(broken)) is None
    for invalid in (b"{}", b"not json", b'{} {"extra":true}', b"\xff"):
        assert scalar.selected_presentation(invalid) is None
    from autotqft.search import pointed_quadratic as Q
    with mock.patch.object(BATCH.PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected pointed math invoked native")):
        for constructor in (Q.V4, Q.Z2_Z4, Q.Z3_Z3):
            pointed = constructor.construct(constructor.all_parameters()[-1])["body"]["spec"]
            assert scalar.selected_presentation(CI.canonical_bytes(pointed)) is not None
            assert run(pointed)["outcome"] == "PROVED"
            for table in ("F", "R"):
                broken = copy.deepcopy(pointed)
                key = next(iter(broken[table]))
                broken[table][key] = scalar.NF.serialize(-scalar.NF.decode(broken[table][key]))
                assert scalar.selected_presentation(CI.canonical_bytes(broken)) is not None
                assert run(broken)["outcome"] == "DISPROVED"
        # A different exact field is native input, never a negative category.
        outside = copy.deepcopy(pointed)
        outside["R"][next(iter(outside["R"]))] = scalar.NF.serialize(
            scalar.sympy.exp(2 * scalar.sympy.pi * scalar.sympy.I / 5))
        assert scalar.selected_presentation(CI.canonical_bytes(outside)) is None
    print("PYTHON_SCALAR_COMPLETE_NEGATIVE_AND_FAILURE_CONTROLS_PASS")


def _exercise_progress_transport():
    with mock.patch.object(subprocess, "Popen") as launch:
        BATCH._launch_worker(["exact-worker", "campaign"], environment={})
    assert launch.call_args.kwargs["stdout"] is subprocess.PIPE
    assert launch.call_args.kwargs["stderr"] is None
    assert "prototype/jl/scientific_exact_verifier_progress.jl" in (
        BATCH._JULIA_SNAPSHOT_FILES)
    assert "prototype/jl/src/CanonicalIdentity.jl" in (
        BATCH._JULIA_SNAPSHOT_FILES)
    for paths in (BATCH._JULIA_SNAPSHOT_FILES, BATCH._COMPONENT_FILES):
        assert "prototype/jl/src/CoefficientFields.jl" in paths


def _exercise_retention(execution):
    implementation_id = execution.receipt["body"]["implementation"]["artifact_id"]
    implementation_raw = execution.artifact_bytes(implementation_id)
    EXECUTOR.loads_recorded_implementation(implementation_raw, scalar_only=False)
    with tempfile.TemporaryDirectory(prefix="closed-object-retention-") as temporary:
        destination = Path(temporary) / "complete"
        retained = EXECUTOR.persist_closed_execution(execution, destination)
        assert retained.receipt == execution.receipt
        assert retained.artifact_ids == execution.artifact_ids
        for artifact_id in execution.artifact_ids:
            assert retained.artifact_bytes(artifact_id) == execution.artifact_bytes(artifact_id)
        # Completed evidence is not attempt-resume state: a read must not
        # require the current source fingerprint or run a fresh kernel.
        with mock.patch.object(EXECUTOR, "_implementation_snapshot",
                side_effect=AssertionError("reopen requested current source")), \
                mock.patch.object(BATCH, "snapshot_implementation",
                side_effect=AssertionError("reopen requested current native source")), \
                mock.patch.object(subprocess, "Popen",
                side_effect=AssertionError("reopen reran category algebra")):
            assert EXECUTOR.reopen_closed_execution(destination).receipt == execution.receipt
        rejects(lambda: EXECUTOR.persist_closed_execution(execution, destination),
                "overwrite of completed evidence")
        for path in destination.iterdir():
            raw = path.read_bytes()
            path.write_bytes(raw[:-1])
            try:
                rejects(lambda: EXECUTOR.reopen_closed_execution(destination),
                        "truncated retained " + path.name)
            finally:
                path.write_bytes(raw)
        extra = destination / "unbound.bin"
        extra.write_bytes(b"unbound")
        independent = EXECUTOR.reopen_closed_execution(destination)
        assert independent.receipt == execution.receipt
        assert independent.artifact_ids == execution.artifact_ids
        assert "unbound.bin" not in independent.artifact_ids
        extra.unlink()
        source = destination / "RECEIPT.json"
        original = source.read_bytes()
        source.unlink()
        source.symlink_to(destination / next(p.name for p in destination.iterdir()))
        rejects(lambda: EXECUTOR.reopen_closed_execution(destination), "symlinked root record")
        source.unlink()
        source.write_bytes(original)
        interrupted = Path(temporary) / "interrupted"
        write = EXECUTOR.EVIDENCE_FILES.write_bytes_new

        def fail_root(path, raw):
            if Path(path).name == "RECEIPT.json":
                raise OSError("deliberate interruption before root publication")
            return write(path, raw)

        with mock.patch.object(EXECUTOR.EVIDENCE_FILES, "write_bytes_new", side_effect=fail_root):
            rejects(lambda: EXECUTOR.persist_closed_execution(execution, interrupted),
                    "interrupted root publication")
        assert not (interrupted / "RECEIPT.json").exists()
        rejects(lambda: EXECUTOR.reopen_closed_execution(interrupted), "incomplete retained closure")
        assert EXECUTOR.reopen_closed_execution(destination).receipt == execution.receipt

        body = execution.receipt["body"]
        wrong_trace = copy.deepcopy(body["execution_trace"][:2])
        forged_outcome = "DISPROVED" if wrong_trace[-1]["outcome"] != "DISPROVED" else "IMPLEMENTATION_FAILURE"
        wrong_trace[-1]["outcome"] = forged_outcome
        wrong_receipt = RECEIPT.build_primary(
            subject=body["subject"], proposition_profile=body["proposition_profile"],
            verification_route_profile=body["verification_route_profile"],
            runtime_contract=body["runtime_contract"], implementation=body["implementation"],
            component_closure=body["component_closure"], predicate_plan=body["predicate_plan"],
            execution_trace=wrong_trace, outcome=forged_outcome)
        artifacts = {key: execution.artifact_bytes(key) for key in execution.artifact_ids
                     if key != execution.receipt["receipt_id"]}
        artifacts[wrong_receipt["receipt_id"]] = CI.canonical_bytes(wrong_receipt)
        wrong = EXECUTOR.ClosedObjectExecution(CI.canonical_bytes(wrong_receipt), artifacts)
        rejects(lambda: EXECUTOR.persist_closed_execution(wrong, Path(temporary) / "wrong"),
                "reminted receipt contradicting its exact kernel")
        assert not (Path(temporary) / "wrong").exists()

        missing = dict(body, component_closure=[body["subject"]])
        wrong = RECEIPT.build_primary(**{key: missing[key] for key in (
            "subject", "proposition_profile", "verification_route_profile", "runtime_contract",
            "implementation", "component_closure", "predicate_plan", "execution_trace", "outcome")})
        rejects(lambda: EXECUTOR.resolve_recorded_execution(CI.canonical_bytes(wrong),
            lambda ref: execution.artifact_bytes(ref["artifact_id"])),
            "self-consistent receipt inventing an implementation component")


def _exercise_recorded_implementation():
    sources = {name: b"actual source" for name in
               ("src/a.jl", "src/b.py", "src/c.json", "schemas/d.json", "Project.toml")}
    for profile, dependent in (
            ("exact-spec-v3-scalar-or-multiplicity-closed-object@v1", False),
            ("exact-spec-v3-scalar-braided-closed-object@v1", False),
            ("exact-local-primary-batch@v1", False),
            ("exact-local-c1-c4-c5-persistent-worker@v1", False),
            ("exact-parent-bound-scalar-or-matrix-braided-child@v1", True)):
        document, raw, reference, closure = EXECUTOR.implementation_document(sources, profile)
        assert EXECUTOR.loads_recorded_implementation(raw, dependent=dependent) == document
        assert reference == REFERENCE.build(document["implementation_id"], document["schema"], raw)
        assert closure == document["body"]["components"] == []
        assert {name: text.encode() for name, text in document["body"]["sources"].items()} == sources
        changed = copy.deepcopy(document)
        changed["body"]["sources"]["src/a.jl"] += "changed"
        rejects(lambda: EXECUTOR.loads_recorded_implementation(CI.canonical_bytes(changed), dependent=dependent),
                "changed retained source")
    for name in ("/absolute.jl", "../parent.py", "src/../a.jl", "src//a.jl", "src\\\\a.jl", ""):
        rejects(lambda: EXECUTOR.loads_recorded_implementation(
            EXECUTOR.implementation_document({name: b"source"})[1]), "noncanonical source name")
    rejects(lambda: EXECUTOR.loads_recorded_implementation(
        EXECUTOR.implementation_document({})[1]), "empty source record")
    rejects(lambda: EXECUTOR.implementation_document(sources, "unknown@v1"), "unknown profile")
    # Original per-file records remain readable, without regenerating their
    # source IDs or requiring current producer metadata.
    body = {"implementation_profile": "exact-spec-v3-scalar-or-multiplicity-closed-object@v1",
            "components": [{"logical_name": "src/a.jl", "artifact":
                REFERENCE.build("old-component", "julia-source@v1", b"old source", media_type="text/plain")}]}
    document = {"schema": EXECUTOR.IMPLEMENTATION_SCHEMA, "body": body,
        "implementation_id": "closed-object-implementation-sha256-" + hashlib.sha256(
            CI.canonical_bytes(["autotqft-closed-object-implementation@v1", body])).hexdigest()}
    with mock.patch.object(EXECUTOR, "implementation_document", side_effect=AssertionError("current builder")):
        assert EXECUTOR.loads_recorded_implementation(CI.canonical_bytes(document)) == document


def _exercise_matrix_cli():
    with tempfile.TemporaryDirectory(prefix="closed-matrix-cli-") as temporary:
        root = Path(temporary)
        spec = root / "a4.spec.json"
        spec.write_bytes(CI.canonical_bytes(REPRESENTATIONS.group_representation("a4")))
        raw = spec.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        assert document["indexing"] == "multiplicity@v2"
        assert max(row[3] for row in document["N"]) == 2
        assert (len(document["N"]), len(document["F"]), len(document["R"])) == (19, 123, 15)
        command = [sys.executable, "-B", EXECUTOR.__file__]
        complete = subprocess.run(command + ["verify", str(spec), str(root / "verified")],
                                  check=True, capture_output=True)
        summary = CI.loads_exact_json(complete.stdout.decode("utf-8"))
        assert summary["outcome"] == "PROVED"
        assert summary["verification_route_profile"] == "exact-matrix-closed-object@v1"
        assert summary["fresh_verification_executed"] is True
        events = [CI.loads_exact_json(line[len("AUTOTQFT_PROGRESS "):])
                  for line in complete.stderr.decode("utf-8").splitlines()
                  if line.startswith("AUTOTQFT_PROGRESS ")]
        assert any(event["phase"] == "MATRIX_PENTAGON" and event["state"] == "RETURNED"
                   and event["unit_count"] == 1846 for event in events)
        replay = subprocess.run(command + ["reopen", str(root / "verified")],
                                check=True, capture_output=True)
        replayed = CI.loads_exact_json(replay.stdout.decode("utf-8"))
        assert replayed == dict(summary, fresh_verification_executed=False)
        assert not replay.stderr and spec.read_bytes() == raw
        assert EXECUTOR.reopen_closed_execution(root / "verified").receipt["body"][
            "proposition_profile"] == "fusion-category-validity@v1"
        braided = subprocess.run(command + ["verify", str(spec), str(root / "braided"),
            "--profile", "braided_fusion_category"], check=True, capture_output=True)
        assert CI.loads_exact_json(braided.stdout.decode("utf-8"))["outcome"] == "PROVED"
        braided_receipt = EXECUTOR.reopen_closed_execution(root / "braided").receipt
        assert braided_receipt["body"]["proposition_profile"] == "braided-fusion-category-validity@v1"
        assert braided_receipt["body"]["verification_route_profile"] == "exact-matrix-closed-object@v1"
        assert len(braided_receipt["body"]["execution_trace"]) == 3
        spec.unlink()
        # The actual consumer needs only the original proof, not a candidate,
        # Worker, constructor, source input, current implementation or backend.
        with mock.patch("subprocess.Popen", side_effect=AssertionError("matrix reader ran a process")), \
                mock.patch.object(EXECUTOR, "_implementation_snapshot", side_effect=AssertionError("reader required current code")):
            for name, completeness in (("verified", "complete_N_F"), ("braided", "complete_N_F_R")):
                archive = root / name
                original = {p.name: p.read_bytes() for p in archive.iterdir()}
                view = CATEGORY_INPUT.export_category_input(archive)
                assert view["complete_presentation"] == document
                assert view["presentation_summary"]["completeness"] == completeness
                assert original == {p.name: p.read_bytes() for p in archive.iterdir()}
        malformed = root / "malformed.json"
        malformed.write_bytes(b"{}")
        failure = subprocess.run(command + ["verify", str(malformed), str(root / "invalid")],
                                 check=False, capture_output=True)
        assert failure.returncode == 2
        invalid = EXECUTOR.reopen_closed_execution(root / "invalid")
        assert invalid.receipt["body"]["outcome"] == "INPUT_INVALID"
        rejects(lambda: CATEGORY_INPUT.export_category_input(root / "invalid"), "nonproof as a category")


def main():
    for kind in ("scalar", "pointed-v4", "bicharacter", "subcategory-scalar", "deligne-scalar"):
        _exercise_independent_math_and_proof(kind)
    _exercise_python_scalar()
    _exercise_progress_transport()
    _exercise_recorded_implementation()
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    document = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    document["cat"] = "typed-closed-object-z3-control"
    subject_raw = CI.canonical_bytes(document)
    subject = REFERENCE.build(
        "typed-closed-object-z3", "complete-exact-nfr-presentation@v1",
        subject_raw)

    kernel = _positive_kernel()
    EXECUTOR.validate_closed_object_kernel(
        kernel, "braided_fusion_category")
    crossed = copy.deepcopy(kernel)
    crossed["solver_invoked"] = True
    assert EXECUTOR.validate_closed_object_kernel(crossed, "braided_fusion_category") == crossed
    # Diagnostic self-declarations grant nothing; the complete trace still checks.
    continued = copy.deepcopy(kernel)
    continued["fusion"]["outcome"] = "DISPROVED"
    continued["outcome"] = "PROVED"
    rejects(
        lambda: EXECUTOR.validate_closed_object_kernel(
            continued, "braided_fusion_category"),
        "continued execution after fusion refutation")
    rejects(
        lambda: EXECUTOR.execute_closed_presentation(
            subject, subject_raw + b"\n", "braided_fusion_category"),
        "subject bytes outside their artifact reference")
    if os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        for kind in ("matrix", "pointed-z2-z4", "pointed-z3-z3", "ty-v4", "ty-e3",
                     "subcategory-matrix", "subcategory-nf", "a1", "deligne-matrix",
                     "deligne-nf", "deligne-selected"):
            _exercise_independent_math_and_proof(kind)
        execution = EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "braided_fusion_category")
        receipt = execution.receipt
        RECEIPT.validate_scoped(receipt)
        body = receipt["body"]
        assert body["verification_scope"] == "one_closed_presentation"
        assert body["verifier_role"] == "primary_exact"
        assert body["proposition_profile"] == (
            "braided-fusion-category-validity@v1")
        assert body["outcome"] == "PROVED"
        assert [
            row["cost_class"] for row in body["predicate_plan"]
        ] == [
            "C0_contract_bytes", "C4_global_coherence",
            "C5_child_profile"]
        assert body["parent_receipt_ids"] == []
        assert body["solver_invoked"] is False
        assert body["search_authority"] is False
        assert body["writer_authority"] is False
        kernel_reference, = [ref for ref in body["execution_trace"][-1]["evidence_artifacts"]
                             if ref["artifact_schema"] == EXECUTOR.KERNEL_SCHEMA]
        kernel_raw = execution.artifact_bytes(
            kernel_reference["artifact_id"])
        exact_kernel = CI.loads_exact_json(
            kernel_raw.decode("utf-8"))
        assert exact_kernel == dict(_positive_kernel(),
            contract={"outcome": "PROVED", "detail":
                      "exact spec@v3 bytes, indexing, and coefficient domains loaded"},
            fusion={"outcome": "PROVED", "detail": "all pentagon equations hold"},
            braided={"outcome": "PROVED", "detail": "both hexagon equations hold"},
            detail="both hexagon equations hold")
        _exercise_retention(execution)

        resolved = RECEIPT.SuppliedParents(
            body["proposition_profile"], [{
                "subject_reference": subject,
                "subject_bytes": subject_raw,
                "receipt": receipt,
            }])
        assert resolved.parent_receipt(
            subject["artifact_id"])["receipt_id"] == receipt["receipt_id"]
        for reference in (
                [body["subject"], body["runtime_contract"],
                 body["implementation"]] +
                body["component_closure"] +
                [kernel_reference]):
            raw = execution.artifact_bytes(reference["artifact_id"])
            assert REFERENCE.build(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) == reference
        rejects(
            lambda: pickle.dumps(execution),
            "a serializable execution capability")
        rejects(
            lambda: copy.copy(execution),
            "a copyable execution capability")

        narrow = EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "braided_fusion_category", scalar_only=True)
        assert narrow.artifact_bytes(kernel_reference["artifact_id"]) == kernel_raw
        with tempfile.TemporaryDirectory(prefix="closed-scalar-retention-") as temp:
            saved = EXECUTOR.persist_closed_execution(narrow, Path(temp) / "complete")
            assert saved.receipt == narrow.receipt
        rejects(lambda: EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "fusion_category", scalar_only=True),
            "fusion-only claim through a braided-only kernel")

        lower_execution = EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "fusion_category")
        lower_receipt = lower_execution.receipt
        assert lower_receipt["body"]["outcome"] == "PROVED"
        assert lower_receipt["body"]["proposition_profile"] == (
            "fusion-category-validity@v1")
        assert [
            row["cost_class"]
            for row in lower_receipt["body"]["predicate_plan"]
        ] == ["C0_contract_bytes", "C4_global_coherence"]
        _exercise_matrix_cli()
        exact_status = "exact scalar and genuine-matrix CLI/retention kernels"
    else:
        exact_status = "structural-only runtime-unavailable control"

    print(
        "solver_verifier_object_executor_test: exact subject binding, "
        "single-object C0/C4/C5 plan, real typed parent receipt, no solver/"
        "set/equivalence/identity/writer authority, and " + exact_status +
        " passed")


if __name__ == "__main__":
    main()
