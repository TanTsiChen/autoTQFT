"""Complete scalar identity, mathematical backends and ordered batch controls.

Use --native-double-identity for the separate, known-long forced Julia HNF
comparison on D(S3). Default checks still prove its full N/F/R, compute its
selected identity, and check gauge/relabeling behavior. The opt-in concerns
identity algorithm comparison, not category verification or a clipped input.
"""

import copy
from fractions import Fraction
import itertools
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from autotqft.verification import category as VERIFY
from autotqft.evidence import exact_json as CI
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.identity import spine as SPINE


FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"


def rejects(action, expected=(ValueError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("invalid complete F-only identity accepted")


def pointed_spec(order, value, *, names=None, source_order=None):
    """Write the full cyclic associator directly; this establishes no validity."""
    source_order = list(range(order)) if source_order is None else source_order
    names = {a: "o%d" % a for a in range(order)} if names is None else names
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "cyclic-test-input", "cat": "supplied-associator",
        "labels": [names[a] for a in source_order], "unit": names[0],
        "N": [[names[a], names[b], names[(a+b) % order], 1]
              for a in source_order for b in source_order],
        "F": {"|".join(names[x] for x in (a, b, c, (a+b+c) % order,
                                          (a+b) % order, (b+c) % order)): value(a, b, c)
              for a, b, c in itertools.product(range(1, order), repeat=3)},
        "R": {}, "unrecognised": [], "multiplicity_free": True}


def rat(value):
    q = Fraction(value)
    return {"rat": [q.numerator, q.denominator]}


def zeta3(exponent):
    exponent %= 3
    return rat(1) if exponent == 0 else {
        "coeffs": [1, 1, 1], "root_order": "real_imag_lex_exact@v1",
        "root_index": 2 if exponent == 1 else 1}


def coboundary_value(order, a, b, c):
    def cochain(x, y):
        return -1 if (x, y) == (1, 1) else 1
    return rat(cochain(a, b)*cochain((a+b) % order, c)*
               cochain(b, c)*cochain(a, (b+c) % order))


def fusion_cases():
    cases = {
        "rank-one": pointed_spec(1, lambda *_args: rat(1)),
        "z2": pointed_spec(2, lambda *_args: rat(1)),
        "z3-trivial": pointed_spec(3, lambda *_args: rat(1)),
        "z3-gauged": pointed_spec(3, lambda a, b, c: coboundary_value(3, a, b, c)),
        "z3-cocycle": pointed_spec(3, lambda a, b, c: zeta3(a * ((b + c) // 3))),
        "z3-relabeled": pointed_spec(
            3, lambda *_args: rat(1), names={0: "unit", 1: "right", 2: "left"},
            source_order=[2, 0, 1]),
    }
    zero = CI.loads_exact_json((FIXTURES / "fusion_category/r6_026_solver_counterexample.json").read_text())
    zero.update(schema="spec@v3", indexing="scalar@v1")
    cases["r6-zero-support"] = zero
    group = CI.loads_exact_json((FIXTURES / "vec_s3.json").read_text())
    labels, unit = group["basis_labels"], group["unit_label"]
    product = {(r["a"], r["b"]): r["c"] for r in group["fusion_coefficients"]}
    assert any(product[a, b] != product[b, a] for a in labels for b in labels)
    nonunit = [label for label in labels if label != unit]
    cases["vec-s3-noncommutative"] = {
        "schema": "spec@v3", "indexing": "scalar@v1", "ring": "Vec(S3)", "cat": "trivial-associator",
        "labels": labels, "unit": unit, "multiplicity_free": True, "unrecognised": [],
        "N": [[a, b, c, 1] for (a, b), c in product.items()], "R": {},
        "F": {"|".join((a, b, c, product[product[a, b], c], product[a, b], product[b, c])): rat(1)
              for a in nonunit for b in nonunit for c in nonunit}}
    return cases


def verified_identity(name, spec):
    raw = CI.canonical_bytes(spec)
    execution = VERIFY.verify(raw, braided=False)
    if execution.outcome != "PROVED":
        raise ValueError(name + ": complete N/F validity was not proved")
    subject = IDENTITY.compute_complete_scalar_fusion_identity(raw)
    if IDENTITY._python_kernel(spec, fusion_only=True) is not None:
        with patch.object(IDENTITY, "_python_kernel", return_value=None):
            assert IDENTITY.compute_complete_scalar_fusion_identity(raw) == subject
    with patch.object(SPINE, "_canonical_signature", wraps=SPINE._canonical_signature) as signatures:
        assert IDENTITY.validate_complete_scalar_fusion_identity(raw, subject) == subject
        assert signatures.call_count == 1
    return subject


def check_cli_progress(spec, subject):
    with tempfile.TemporaryDirectory(prefix="autotqft-f-identity-test-") as temporary:
        path = Path(temporary) / "complete.spec.json"
        path.write_bytes(CI.canonical_bytes(spec))
        result = subprocess.run(
            [sys.executable, "-B", "-c",
             "import os,pathlib,sys; from autotqft.identity import complete_scalar as I; "
             "from autotqft.evidence import exact_json as C; "
             "env=dict(os.environ); env.pop('PYTHONPATH',None); "
             "print(C.canonical_json(I.compute_complete_scalar_fusion_identity(pathlib.Path(sys.argv[1]).read_bytes(),env)))",
             os.fspath(path)], env={**os.environ, "AUTOTQFT_IDENTITY_WALL_SECONDS": "60"},
            check=True, capture_output=True, text=True)
    assert CI.loads_exact_json(result.stdout) == subject
    events = [CI.loads_exact_json(line[len("AUTOTQFT_PROGRESS "):])
              for line in result.stderr.splitlines() if line.startswith("AUTOTQFT_PROGRESS ")]
    phases = {event["phase"] for event in events}
    assert phases == {"EXACT_SPEC_VALUE_RECONSTRUCTION", "SCALAR_COORDINATE_UNIVERSE",
                      "CANONICAL_ORBIT_CONTEXT", "GAUGE_CHARACTER_CONTEXT",
                      "F_CHARACTER_LATTICE", "SP2_ENVELOPE_MINT"}
    for phase in phases:
        rows = [event for event in events if event["phase"] == phase]
        assert rows[0]["state"] == "STARTED" and rows[-1]["state"] == "RETURNED"
    assert all(not event["scientific_authority"] and not event["resume_authority"] for event in events)
    # Identity does not silently repeat the already-qualified coherence check.
    assert not any("PENTAGON" in phase or "HEXAGON" in phase for phase in phases)


def check_character_support():
    # Independent dense coordinate/incidence construction; do not share the
    # support join or its ordering with the production mathematical owner.
    inputs = list(fusion_cases().values())
    labels = ["1", "x", "y"]
    for bits in itertools.product((0, 1), repeat=8):
        rows = [["1", a, a, 1] for a in labels] + [[a, "1", a, 1] for a in labels[1:]]
        rows += [[a, a, "1", 1] for a in labels[1:]]
        rows += [[a, b, c, value] for (a, b, c), value in
                 zip(itertools.product(labels[1:], repeat=3), bits) if value]
        inputs.append(dict(labels=labels, unit="1", N=rows))
    for spec in inputs:
        ring = SPINE.mint_based_ring_identity(spec["labels"], spec["unit"], spec["N"])
        before = CI.canonical_bytes(ring)
        payload = ring["payload"]
        basis, unit = payload["labels"], payload["unit"]
        coefficients = {(a, b, c): value for a, b, c, value in payload["N"]}
        nonunit = [a for a in basis if a != unit]
        n = lambda a, b, c: coefficients.get((a, b, c), 0)
        fkeys = [(a,b,c,d,e,f) for a in nonunit for b in nonunit for c in nonunit
                 for d in basis for e in basis for f in basis
                 if n(a,b,e) and n(e,c,d) and n(b,c,f) and n(a,f,d)]
        rkeys = [(a,b,c) for a in nonunit for b in nonunit for c in basis if n(a,b,c)]
        vertices = list(rkeys)
        columns = vertices or [None]
        f_matrix = [[int(v == (a,b,e)) + int(v == (e,c,d)) - int(v == (b,c,f)) - int(v == (a,f,d))
                     for v in columns] for a,b,c,d,e,f in fkeys]
        r_matrix = [[int(v == (a,b,c)) - int(v == (b,a,c)) for v in columns] for a,b,c in rkeys]
        expected = fkeys, rkeys, vertices, f_matrix, f_matrix + r_matrix
        assert IDENTITY.canonical_ring_character_matrices(ring) == expected
        assert CI.canonical_bytes(ring) == before
    print("FULL_CHARACTER_SUPPORT_PASS", len(inputs), flush=True)


def main(*, native_double_identity=False):
    check_explicit_runtime_environment()
    check_semantic_encoding_inputs()
    check_configured_native_transport()
    check_native_preparation_lifetime()
    check_refinement_consumer()
    _check_shared_character_validation()
    check_character_support()
    cases = fusion_cases()
    subjects = {}
    for name, spec in cases.items():
        subjects[name] = verified_identity(name, spec)
        print("COMPLETE_F_IDENTITY_PASS case=" + name, flush=True)
    assert subjects["z3-trivial"] == subjects["z3-gauged"] == subjects["z3-relabeled"]
    assert subjects["z3-trivial"]["id"] != subjects["z3-cocycle"]["id"]
    signature = lambda name: CI.loads_exact_json(subjects[name]["payload"]["canonical_f_orbit_signature"])
    assert signature("rank-one")["support_pattern"] == []
    zero = signature("r6-zero-support")
    assert 0 in zero["support_pattern"]
    assert all(len(row) == sum(zero["support_pattern"]) for row in zero["saturated_kernel_basis"])
    check_fusion_batch_transport(cases, subjects)
    check_cli_progress(cases["z3-trivial"], subjects["z3-trivial"])

    bad = copy.deepcopy(cases["z3-trivial"])
    bad["F"][next(iter(bad["F"]))] = rat(2)
    original = IDENTITY._run_kernel
    def forbidden(*_args, **_kwargs):
        raise AssertionError("invalid input reached exact identity")
    IDENTITY._run_kernel = forbidden
    try:
        rejects(lambda: verified_identity("invalid-F", bad))
        for field, value in (("F", {}), ("R", {"o1|o1|o2": rat(1)}),
                             ("indexing", "matrix@v1"), ("multiplicity_free", False)):
            changed = copy.deepcopy(cases["z3-trivial"])
            changed[field] = value
            rejects(lambda: IDENTITY.compute_complete_scalar_fusion_identity(CI.canonical_bytes(changed)))
    finally:
        IDENTITY._run_kernel = original

    raw = CI.canonical_bytes(cases["z2"])
    changed = copy.deepcopy(subjects["z2"])
    changed["id"] = "SP2-sha256-" + "0" * 64
    rejects(lambda: IDENTITY.validate_complete_scalar_fusion_identity(raw, changed))
    rejects(lambda: IDENTITY.validate_complete_scalar_fusion_identity(raw, subjects["rank-one"]))
    for support, basis in (([True], [[1]]), ([1], [[2]]), ([1], [[1, 0]]), ([1], [])):
        changed_signature = signature("z2")
        changed_signature["support_pattern"] = support
        changed_signature["saturated_kernel_basis"] = basis
        spec = cases["z2"]
        reminted = SPINE.mint_spine_identity(
            "F", spec["labels"], spec["unit"], spec["N"],
            canonical_f_orbit_signature=CI.canonical_json(changed_signature))
        rejects(lambda: IDENTITY.validate_complete_scalar_fusion_identity(raw, reminted))
    check_phase_backend()
    check_rational_backend()
    check_eisenstein_backend(native_identity=native_double_identity)
    check_sixteenth_backend()
    check_twentyfourth_backend(native_identity=native_double_identity)
    check_ninth_field_backend()
    check_original_gauge_consumers()
    check_explicit_zero_n_batch()
    check_braided_batch_transport()
    print("complete_scalar_test: PASS eight complete F-only categories, full identities, "
          "invalid/incomplete inputs, exact lattice, progress; native_double_identity_comparison="
          + ("passed" if native_double_identity else "not_run"))


def check_configured_native_transport():
    environment = {"JULIA_BIN": "test-julia", "JULIA_VERIFY_PROJECT": "test-project"}
    command = ["test-julia", "-J", "qualified-package-image", "identity-driver", "subject.json"]
    returned = subprocess.CompletedProcess(command, 0, '{"transport":"only"}')
    with patch.object(IDENTITY.PROCESS, "configured_julia_command", return_value=command) as select, \
            patch.object(IDENTITY.PROCESS, "capture_process", return_value=returned) as execute:
        began = time.monotonic()
        assert IDENTITY._run_native(["subject.json"], environment, budget=7) == {"transport": "only"}
        deadline = select.call_args.kwargs["deadline"]
        assert began + 7 <= deadline <= time.monotonic() + 7
        select.assert_called_once_with(environment, IDENTITY.JULIA_DRIVER, "subject.json",
                                      repo=IDENTITY._REPO, deadline=deadline)
        prepared_command = [sys.executable, "-B", "-m", "autotqft.identity.complete_scalar",
                            "--prepare-native", CI.canonical_json({
                                "arguments": ["subject.json"], "command": command})]
        execute.assert_called_once_with(prepared_command, repo=IDENTITY._PROTOTYPE, environment=environment,
                                       deadline=deadline, text=True, stderr=None)
    for failure in (ValueError("configuration"), OSError("launch"),
                    TimeoutError("expired during resolution"),
                    subprocess.TimeoutExpired(command, 7)):
        with patch.object(IDENTITY.PROCESS, "configured_julia_command", side_effect=failure):
            rejects(lambda: IDENTITY._run_native([], environment, budget=7),
                    expected=IDENTITY.CompleteScalarIdentityUnavailable)

    # A real stalled resolver consumes the same deadline as the native call.
    # It must not return an unbounded fallback or reset the worker's budget.
    def stalled_resolution(environment, *arguments, repo, deadline=None):
        IDENTITY.PROCESS.capture_process(
            [sys.executable, "-c", "import time; time.sleep(5)"],
            repo=repo, environment=os.environ, deadline=deadline)
        raise AssertionError("stalled resolver escaped the identity deadline")
    began = time.monotonic()
    with patch.object(IDENTITY.PROCESS, "configured_julia_command", side_effect=stalled_resolution):
        rejects(lambda: IDENTITY._run_native([], environment, budget=0.1),
                IDENTITY.CompleteScalarIdentityUnavailable)
    assert time.monotonic() - began < 2


def check_native_preparation_lifetime():
    """The actual N preparation and exec share one bounded process identity."""
    capture = IDENTITY.PROCESS.capture_process
    with tempfile.TemporaryDirectory(prefix="autotqft-n-owner-lifetime-") as temporary:
        root = Path(temporary)
        path, marker = root / "subject.json", root / "preparation-pid"
        path.write_bytes(CI.canonical_bytes(fusion_cases()["z3-trivial"]))
        command = [sys.executable, "-c", "import os,json; print(json.dumps({'pid':os.getpid(),'cwd':os.getcwd()}))"]
        environment = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        for delay, budget in ((0, 10), (10, 2)):
            program = (
                "import os,sys,time; from pathlib import Path; "
                "from autotqft.identity import complete_scalar as I; "
                "original=I.SPINE.canonical_based_ring_context\n"
                "def context(*args):\n"
                " Path(sys.argv[2]).write_text(str(os.getpid()))\n"
                " time.sleep(float(sys.argv[3]))\n"
                " return original(*args)\n"
                "I.SPINE.canonical_based_ring_context=context\n"
                "request=I.CI.loads_exact_json(sys.argv[1])\n"
                "I._prepare_native(request['arguments'],request['command'])\n")
            def launch(prepared, **kwargs):
                assert prepared[1:5] == ["-B", "-m", "autotqft.identity.complete_scalar", "--prepare-native"]
                return capture([sys.executable, "-B", "-c", program, prepared[5],
                                os.fspath(marker), str(delay)], **kwargs)
            began = time.monotonic()
            with patch.object(IDENTITY.PROCESS, "configured_julia_command", return_value=command), \
                    patch.object(IDENTITY.PROCESS, "capture_process", side_effect=launch):
                operation = lambda: IDENTITY._run_native(
                    [os.fspath(path), "fusion_category"], environment, budget=budget)
                if delay:
                    rejects(operation, IDENTITY.CompleteScalarIdentityUnavailable)
                    assert time.monotonic() - began < 5
                    assert marker.is_file()  # The blocked stage was N, not interpreter startup.
                else:
                    result = operation()
                    assert result["pid"] == int(marker.read_text())
                    assert Path(result["cwd"]) == IDENTITY._REPO
            marker.unlink()
            (root / "canonical-layout.json").unlink()
    print("N_PREPARATION_LIFETIME_PASS exec_same_pid=true deadline=true", flush=True)


def check_refinement_consumer():
    path = FIXTURES / "scalar_refinement_z3.artifact.proposal.json"
    original_bytes = path.read_bytes()
    original = CI.loads_exact_json(original_bytes.decode("utf-8"))
    parent_raw = CI.canonical_bytes(original["parent_spec"])
    result = IDENTITY.compute_scalar_refinements(parent_raw)
    assert result["parents"] == {
        level: original["parent_identities"][level]["canonical_identity"]
        for level in ("fusion", "braided")}
    for kind, property_name in (("pivotal", "spherical"), ("balanced", "ribbon")):
        side, old = result[kind], original["raw_children"][kind]
        assert [[row[label] for label in result["labels"]] for row in side["coordinates"]] == [
            row["coordinates"] for row in old]
        assert side["groups"] == original["quotient_children"][kind]
        assert side[property_name] == [row[property_name] for row in old]
        assert side["point_count"] == original["completeness_identity"]["payload"][kind]["raw_child_count"]
        assert side["smith_invariants"] == original["completeness_identity"]["payload"][kind]["smith_invariants"]
    assert path.read_bytes() == original_bytes
    incomplete = copy.deepcopy(original["parent_spec"])
    incomplete["F"].pop(next(iter(incomplete["F"])))
    with patch.object(IDENTITY, "_run_native", side_effect=AssertionError("incomplete refinement launched")):
        rejects(lambda: IDENTITY.compute_scalar_refinements(CI.canonical_bytes(incomplete)))
    print("COMPLETE_REFINEMENT_CONSUMER_PASS original_values=true original_bytes=true", flush=True)


def check_original_gauge_consumers():
    """Original R3 gauge examples now use complete verification and SP2.

    Keep the independently written supplied-gauge witness check, not the old
    heuristic gauge solver. Comparison never promotes an N-only/modular match
    or an invalid/incomplete presentation to a complete-category identity.
    """
    import metamorphic_test as META
    import solver_verifier_causal_product_modular_projection_independent as MOD
    from autotqft.verification import scalar as FC
    from autotqft.backends import exact_algebraic as ALG

    def load(folder, name):
        return CI.loads_source_json((FIXTURES / folder / (name + ".json")).read_bytes())

    def complete(name, original, braided=True, expected="PROVED"):
        spec = {
            "schema": "spec@v3", "indexing": "scalar@v1", "ring": name, "cat": name,
            "labels": original["basis_labels"], "unit": original["unit_label"],
            "N": [[row[k] for k in ("a", "b", "c", "n")]
                  for row in original["fusion_coefficients"]],
            "F": {key: ALG.serialize(FC.exact_value(value))
                  for key, value in original["f_symbols"].items()},
            "R": ({key: ALG.serialize(FC.exact_value(value))
                   for key, value in original["r_symbols"].items()} if braided else {}),
            "multiplicity_free": True, "unrecognised": [],
        }
        raw = CI.canonical_bytes(spec)
        proof = VERIFY.verify(raw, braided=braided)
        assert proof.outcome == expected, (name, proof.checks)
        if expected != "PROVED":
            return None
        if braided:
            kernel = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, kernel)
            result = kernel["semantic_subject"]
        else:
            result = IDENTITY.compute_complete_scalar_fusion_identity(raw)
            IDENTITY.validate_complete_scalar_fusion_identity(raw, result)
        print("ORIGINAL_COMPLETE_IDENTITY_PASS", name, flush=True)
        return result

    f_fib = load("fusion_category", "fibonacci")
    fusion = complete("fusion-fibonacci", f_fib, braided=False)
    complete("invalid-fibonacci", load("fusion_category", "fibonacci_bad_F"),
             braided=False, expected="DISPROVED")
    originals = {name: load("braided", name)
                 for name in ("fibonacci", "ising", "semion", "toric_code")}
    subjects = {name: complete(name, spec) for name, spec in originals.items()}
    assert len({subject["id"] for subject in subjects.values()}) == 4
    assert fusion == SPINE.expected_f_parent_identity(subjects["fibonacci"])
    for name, gauge in (
            ("fibonacci", {("tau", "tau", "tau"): 3, ("tau", "tau", "1"): Fraction(1, 2)}),
            ("toric_code", {("e", "m", "f"): 2, ("m", "e", "f"): 3})):
        parent = originals[name]
        changed = META.apply_gauge(parent, gauge)
        # Independent cross-multiplied laws on every supplied coordinate,
        # separate from both the generator and the native orbit computation.
        def u(a, b, c):
            return 1 if parent["unit_label"] in (a, b) else gauge.get((a, b, c), 1)

        for table in ("f_symbols", "r_symbols"):
            assert set(changed[table]) == set(parent[table])
            for key, value in parent[table].items():
                if table == "f_symbols":
                    a, b, c, d, e, f = key.split("|")
                    numerator, denominator = u(a, b, e) * u(e, c, d), u(b, c, f) * u(a, f, d)
                else:
                    a, b, c = key.split("|")
                    numerator, denominator = u(a, b, c), u(b, a, c)
                assert numerator != 0 and denominator != 0
                assert ALG.zero_status(FC.exact_value(changed[table][key]) * denominator
                                       - FC.exact_value(value) * numerator) == "zero"
        assert (changed["f_symbols"], changed["r_symbols"]) != (
            parent["f_symbols"], parent["r_symbols"])
        assert complete(name + "-gauged", changed) == subjects[name]
        modular = MOD.project(META.canonical_spec(changed))
        assert modular["canonical_twists"] == MOD.project(META.canonical_spec(parent))["canonical_twists"]
    anti = copy.deepcopy(originals["semion"])
    anti["r_symbols"] = {"s|s|1": "-I"}
    opposite = complete("anti-semion", anti)
    assert opposite != subjects["semion"]
    assert SPINE.expected_f_parent_identity(opposite) == SPINE.expected_f_parent_identity(subjects["semion"])
    assert MOD.project(META.canonical_spec(originals["semion"]))["canonical_twists"] != MOD.project(
        META.canonical_spec(anti))["canonical_twists"]


def check_phase_backend():
    import sympy
    from autotqft.backends import exact_algebraic as ALG
    from autotqft.search import pointed_quadratic as Q

    cases = []
    for constructor in (Q.V4, Q.Z2_Z4, Q.Z3_Z3):
        parameters = constructor.all_parameters()
        for parameter in (parameters[0], parameters[-1]):
            cases.append(constructor.construct(parameter)["body"]["spec"])
    parent = cases[0]
    vertices = [tuple(key.split("|")) for key in parent["R"]]
    weights = {vertex: i + 1 for i, vertex in enumerate(vertices)}
    for order in (24, 5):
        value = lambda exponent: ALG.serialize(sympy.expand_complex(sympy.exp(
            2 * sympy.pi * sympy.I * sympy.Rational(exponent % order, order))))
        changed = copy.deepcopy(parent)
        for key in changed["F"]:
            a, b, c, d, e, f = key.split("|")
            changed["F"][key] = value(weights.get((a,b,e),0) + weights.get((e,c,d),0)
                                      - weights.get((b,c,f),0) - weights.get((a,f,d),0))
        for key in changed["R"]:
            a, b, c = key.split("|")
            changed["R"][key] = value(weights[a,b,c] - weights[b,a,c])
        cases.append(changed)
    parent_identity = None
    for index, spec in enumerate(cases):
        raw = CI.canonical_bytes(spec)
        proof = VERIFY.verify(raw, braided=True)
        assert proof.outcome == "PROVED"
        phase = IDENTITY._python_kernel(spec)
        assert (phase is None) == (index == len(cases)-1)
        with patch.object(IDENTITY, "_python_kernel", return_value=None):
            native = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
        if phase is not None:
            with patch.object(subprocess, "Popen", side_effect=AssertionError("phase profile ran native identity")):
                actual = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            assert CI.canonical_bytes(actual) == CI.canonical_bytes(phase) == CI.canonical_bytes(native)
            check_phase_relabeling(spec, native)
        if index == 0:
            parent_identity = native["semantic_subject"]
            check_kernel_boundary(raw, native)
            _check_complete_kernel_projection(raw, native)
        if index >= len(cases)-2:
            assert native["semantic_subject"] == parent_identity
        print("COMPLETE_PHASE_IDENTITY_PASS", index + 1, flush=True)
    assert IDENTITY._python_kernel(fusion_cases()["r6-zero-support"], fusion_only=True) is not None
    zero = copy.deepcopy(parent)
    zero["F"][next(iter(zero["F"]))] = rat(0)
    raw = CI.canonical_bytes(zero)
    assert VERIFY.verify(raw, braided=True).outcome != "PROVED"
    outside = copy.deepcopy(parent)
    outside["labels"] += ["outside-%d" % i for i in range(6)]
    assert IDENTITY._python_kernel(outside) is None
    raw = CI.canonical_bytes(parent)
    with patch.object(IDENTITY, "_python_kernel", side_effect=AssertionError("deadline entered an in-process kernel")), \
            patch.object(IDENTITY.PROCESS, "configured_julia_command", return_value=["identity"]), \
            patch.object(IDENTITY.PROCESS, "capture_process", side_effect=subprocess.TimeoutExpired("identity", 0.01)) as launched:
        began = time.monotonic()
        for budget in ("0.01", "not-a-number"):
            with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS": budget}):
                rejects(lambda: IDENTITY.compute_complete_scalar_braided_identity_kernel(raw))
        assert launched.call_count == 1
        assert began + .01 <= launched.call_args.kwargs["deadline"] <= time.monotonic() + .01


def check_kernel_boundary(raw, kernel):
    """The owning boundary still rejects changed envelopes and exact lattices."""
    for field in kernel:
        changed = copy.deepcopy(kernel)
        del changed[field]
        rejects(lambda: IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, changed))
    for owner in ("fusion_semantic_parent", "semantic_subject"):
        for field in kernel[owner]:
            changed = copy.deepcopy(kernel)
            del changed[owner][field]
            rejects(lambda: IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, changed))
    signature = kernel["semantic_subject"]["payload"]["canonical_joint_fr_orbit_signature"]
    document = CI.loads_exact_json(signature)
    spec = CI.loads_exact_json(raw.decode())
    ring = SPINE.mint_based_ring_identity(spec["labels"], spec["unit"], spec["N"])
    *_, matrix = IDENTITY.canonical_ring_character_matrices(ring)
    for row in ([False] * sum(document["support_pattern"]), [0], "invalid-row"):
        changed = copy.deepcopy(document)
        changed["saturated_kernel_basis"][0] = row
        rejects(lambda: IDENTITY.validate_lattice_signature(
            CI.canonical_json(changed), kernel["joint_coordinate_count"], matrix))


def check_phase_relabeling(spec, expected):
    names = {label: "renamed-%d" % i for i, label in enumerate(reversed(spec["labels"]))}
    changed = dict(spec, labels=[names[label] for label in reversed(spec["labels"])],
                   unit=names[spec["unit"]],
                   N=[[names[a], names[b], names[c], n] for a, b, c, n in reversed(spec["N"])])
    for level in ("F", "R"):
        changed[level] = {"|".join(names[label] for label in key.split("|")): value
                          for key, value in reversed(list(spec[level].items()))}
    with patch.object(subprocess, "Popen", side_effect=AssertionError("relabeling left phase backend")):
        assert IDENTITY.compute_complete_scalar_braided_identity_kernel(CI.canonical_bytes(changed)) == expected


def check_rational_backend():
    from autotqft.completion import representations as REP

    for order in (3, 4, 6, 8, 10, 11):
        parent = REP.group_representation("dihedral", order)
        assert any(value == rat(0) for value in parent["F"].values()) == (order != 4)
        weights = {tuple(key.split("|")): Fraction((-1 if i % 2 else 1) * (i % 3 + 1))
                   for i, key in enumerate(parent["R"])}
        weight = lambda *vertex: weights.get(vertex, Fraction(1))
        changed = copy.deepcopy(parent)
        for key, value in changed["F"].items():
            a, b, c, d, e, f = key.split("|")
            factor = weight(a,b,e) * weight(e,c,d) / (weight(b,c,f) * weight(a,f,d))
            result = Fraction(*value["rat"]) * factor
            changed["F"][key] = {"rat": [result.numerator, result.denominator]}
        for key, value in changed["R"].items():
            a, b, c = key.split("|")
            result = Fraction(*value["rat"]) * weight(a,b,c) / weight(b,a,c)
            changed["R"][key] = {"rat": [result.numerator, result.denominator]}
        expected = None
        for variant, spec in enumerate((parent, changed)):
            raw = CI.canonical_bytes(spec)
            proof = VERIFY.verify(raw, braided=True)
            assert proof.outcome == "PROVED"
            with patch.object(subprocess, "Popen", side_effect=AssertionError("rational SP2 launched native")):
                actual = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            with patch.object(IDENTITY, "_python_kernel", return_value=None):
                native = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            assert actual == native
            IDENTITY.validate_complete_scalar_braided_identity_kernel(raw, actual)
            check_phase_relabeling(spec, actual)
            if expected is not None:
                assert actual == expected
            expected = actual
            print("COMPLETE_RATIONAL_IDENTITY_PASS", order, variant, flush=True)
    assert IDENTITY._python_kernel(REP.group_representation("dihedral", 12)) is None


def check_eisenstein_backend(*, native_identity=False):
    from autotqft.completion import representations as REP
    from autotqft.backends import exact_algebraic as ALG
    import sympy

    parent = REP.quantum_double()
    assert any(value == rat(0) for value in parent["F"].values())
    from autotqft.backends import scalar_alphabets as ALPHABETS
    decoded = ALPHABETS.scalar_field_values(value for level in ("F", "R") for value in parent[level].values())
    z = 1 + sympy.sqrt(3)*sympy.I
    field = ALG.Field([*decoded.values(), z])
    coordinates = {key:field(value) for key,value in decoded.items()}
    vertex = next(tuple(key.split("|")) for key in parent["R"] if key.split("|")[0] != key.split("|")[1])
    scale = field(z)
    weight = lambda *v: scale if v == vertex else field.one
    changed, encoded = copy.deepcopy(parent), {}
    for level in ("F", "R"):
        for key, literal in parent[level].items():
            if level == "F":
                a,b,c,d,e,f = key.split("|")
                factor = weight(a,b,e)*weight(e,c,d)/(weight(b,c,f)*weight(a,f,d))
            else:
                a,b,c = key.split("|")
                factor = weight(a,b,c)/weight(b,a,c)
            value = coordinates[CI.canonical_json(literal)]*factor
            if value not in encoded:
                encoded[value] = ALG.serialize(field.K.to_sympy(value))
            changed[level][key] = encoded[value]
    assert changed != parent
    expected = None
    for ordinal, spec in enumerate((parent, changed)):
        raw = CI.canonical_bytes(spec)
        with patch("subprocess.Popen", side_effect=AssertionError("quadratic public execution invoked native")):
            proof = VERIFY.verify(raw, braided=True)
            assert proof.outcome == "PROVED"
            actual = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
        if native_identity:
            with patch.object(IDENTITY, "_python_kernel", return_value=None):
                native = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            assert actual == native
        if expected is not None:
            assert actual == expected
        expected = actual
        check_phase_relabeling(spec, actual)
        print("COMPLETE_EISENSTEIN_IDENTITY_PASS", ordinal,
              "native_identity_comparison=" + str(native_identity), flush=True)


def check_sixteenth_backend():
    """Complete existing A1(2), its gauge orbit and opposite braiding."""
    original = Path(__file__).resolve().parents[3] / "symmetry/a1_s1_levels_1_4_release_v1/members/level-0002/artifact.json"
    original_raw = original.read_bytes()
    parent = CI.loads_exact_json(original_raw.decode())["construction_replay_identity"]["payload"]["candidate"]["spec"]
    assert tuple(len(parent[k]) for k in ("N", "F", "R")) == (10, 14, 5)
    _check_eighth_degree_orbit(parent, ("1", "2", "1"), conjugate_distinct=True)
    assert original.read_bytes() == original_raw


def check_ninth_field_backend():
    """Full rank-nine TY; do not reopen the slower rational rank-nine route."""
    from autotqft.search.braided_ty import E3
    from autotqft.completion import representations as REP
    parent = E3.construct(E3.all_parameters()[0])["body"]["spec"]
    assert tuple(len(parent[k]) for k in ("N", "F", "R")) == (88, 722, 71)
    assert IDENTITY._python_kernel(parent) is None  # Native grouped-batch policy remains.
    assert IDENTITY._python_kernel(REP.group_representation("dihedral", 12)) is None
    assert IDENTITY._python_kernel(REP.group_representation("dihedral", 12), single_input=True) is None
    vertex = next(tuple(row[:3]) for row in parent["N"]
                  if row[0] != parent["unit"] and row[1] != parent["unit"])
    _check_eighth_degree_orbit(parent, vertex, conjugate_distinct=True)


def check_twentyfourth_backend(*, native_identity=False):
    """Complete normalized D(S3), its gauge orbit and conjugate braiding."""
    from autotqft.completion import representations as REP
    parent = REP.quantum_double(orthonormal=True)
    assert tuple(len(parent[k]) for k in ("N", "F", "R")) == (116,2623,101)
    vertex = next(tuple(key.split("|")) for key in parent["R"]
                  if key.split("|")[0] != key.split("|")[1])
    _check_eighth_degree_orbit(parent, vertex, conjugate_distinct=False,
                              native_identity=native_identity)


def _check_eighth_degree_orbit(parent, weight_vertex, *, conjugate_distinct,
                              native_identity=True):
    import sympy
    from autotqft.backends import exact_algebraic as ALG
    from autotqft.verification import scalar as SCALAR

    from autotqft.backends import scalar_alphabets as ALPHABETS
    decoded = ALPHABETS.scalar_field_values(v for table in ("F", "R") for v in parent[table].values())
    field = ALG.Field(decoded.values())
    assert field.degree == 8
    changed, opposite = copy.deepcopy(parent), copy.deepcopy(parent)
    weight = lambda a,b,c: field(2) if (a,b,c) == weight_vertex else field.one
    for table in ("F", "R"):
        for key,literal in parent[table].items():
            if table == "F":
                a,b,c,d,e,f = key.split("|")
                factor = weight(a,b,e)*weight(e,c,d)/(weight(b,c,f)*weight(a,f,d))
            else:
                a,b,c = key.split("|")
                factor = weight(a,b,c)/weight(b,a,c)
            value = decoded[CI.canonical_json(literal)]
            changed[table][key] = ALG.serialize(field.K.to_alg_num(field(value)*factor))
            opposite[table][key] = ALG.serialize(sympy.conjugate(value))
    assert changed != parent and opposite != parent
    identities = []
    for ordinal,spec in enumerate((parent, changed, opposite)):
        raw = CI.canonical_bytes(spec)
        with patch("subprocess.Popen", side_effect=AssertionError("selected field work invoked native")):
            proof = VERIFY.verify(raw, braided=True)
            assert proof.outcome == "PROVED"
            actual = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
        with patch.object(SCALAR, "select_checked_data", return_value=None):
            native_proof = VERIFY.verify(raw, braided=True)
        if native_identity:
            with patch.object(IDENTITY, "_python_kernel", return_value=None):
                native = IDENTITY.compute_complete_scalar_braided_identity_kernel(raw)
            assert actual == native
        assert proof.runtime["backend"] == "python"
        assert native_proof.runtime["backend"] == "julia"
        assert [(row["stage"], row["outcome"]) for row in proof.checks] == [
            (row["stage"], row["outcome"]) for row in native_proof.checks]
        identities.append(actual)
        print("COMPLETE_EIGHTH_DEGREE_IDENTITY_PASS", len(parent["labels"]), ordinal,
              "native_verification=True native_identity_comparison=" + str(native_identity),
              flush=True)
    assert identities[0] == identities[1]
    assert (identities[0] != identities[2]) is conjugate_distinct
    assert identities[0]["fusion_semantic_parent"] == identities[2]["fusion_semantic_parent"]
    check_phase_relabeling(parent, identities[0])
    fusion = copy.deepcopy(parent)
    fusion["R"] = {}
    raw = CI.canonical_bytes(fusion)
    proof = VERIFY.verify(raw, braided=False)
    assert proof.outcome == "PROVED"
    assert IDENTITY.compute_complete_scalar_fusion_identity(raw) == identities[0]["fusion_semantic_parent"]
    for table in ("F", "R"):
        bad = copy.deepcopy(parent)
        bad[table][next(iter(bad[table]))] = rat(0)
        raw = CI.canonical_bytes(bad)
        proof = VERIFY.verify(raw, braided=True)
        with patch.object(SCALAR, "select_checked_data", return_value=None):
            native = VERIFY.verify(raw, braided=True)
        assert proof.outcome == native.outcome == "DISPROVED"
        assert [(row["stage"], row["outcome"]) for row in proof.checks] == [
            (row["stage"], row["outcome"]) for row in native.checks]


def _must_raise_exact(action, expected):
    try:
        action()
    except expected as exc:
        if type(exc) is expected:
            return
        raise AssertionError("survivor identity raised a collapsed subtype")
    raise AssertionError("survivor identity did not raise " + expected.__name__)

def _check_shared_character_validation():
    # One exact primitive left kernel, proved without reconstructing a Smith
    # decomposition. These controls also cover the newly shared public seam.
    matrix = [[1, 0], [0, 1], [1, 1]]
    signature = {
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [1, 1, 1],
        "saturated_kernel_basis": [[1, 1, -1]],
        "invariant_vector": [{"rat": [1, 1]}],
    }
    validate = IDENTITY.validate_lattice_signature
    assert validate(CI.canonical_json(signature), 3, matrix) == signature
    for basis in ([[2, 2, -2]], [[1, 1, 1]], [[-1, -1, 1]], []):
        changed = copy.deepcopy(signature)
        changed["saturated_kernel_basis"] = basis
        _must_raise_exact(
            lambda: validate(CI.canonical_json(changed), 3, matrix),
            IDENTITY.CompleteScalarIdentityDisagreement)
    for value in ({"rat": [2, 2]}, {"rat": [1, 0]},
                  {"coeffs": [-1, 0, 1], "root_index": 1,
                   "root_order": "real_imag_lex_exact@v1"}):
        changed = copy.deepcopy(signature)
        changed["invariant_vector"] = [value]
        _must_raise_exact(
            lambda: validate(CI.canonical_json(changed), 3, matrix),
            IDENTITY.CompleteScalarIdentityDisagreement)
    for count, rows in ((True, matrix), (2, matrix), (3, matrix[:2]),
                        (3, matrix + [[0, 0]])):
        _must_raise_exact(
            lambda: validate(CI.canonical_json(signature), count, rows),
            IDENTITY.CompleteScalarIdentityDisagreement)

def _check_complete_kernel_projection(spec_raw, kernel):
    # Reading one complete kernel must validate the R identity and its exact
    # F projection, not parse the same large signatures at every join.
    with patch.object(IDENTITY.SPINE, "_canonical_signature",
                      wraps=IDENTITY.SPINE._canonical_signature) as signatures:
        assert IDENTITY.validate_complete_scalar_braided_identity_kernel(spec_raw, kernel) == kernel
        assert signatures.call_count == 2
    for field in ("semantic_subject", "fusion_semantic_parent"):
        for key, value in (("id", "SP2-sha256-" + "0" * 64),
                           ("namespace", "BR"), ("unexpected", False)):
            changed = copy.deepcopy(kernel)
            changed[field][key] = value
            _must_raise_exact(lambda: IDENTITY.validate_complete_scalar_braided_identity_kernel(
                spec_raw, changed), IDENTITY.CompleteScalarIdentityDisagreement)
        for key, value in (("level", "F" if field == "semantic_subject" else "R"),
                           ("canonical_f_orbit_signature", "{}"), ("unexpected", False)):
            changed = copy.deepcopy(kernel)
            identity = changed[field]
            payload = {**identity["payload"], key: value}
            changed[field] = CI.mint_identity(identity["domain"], identity["namespace"], payload)
            _must_raise_exact(lambda: IDENTITY.validate_complete_scalar_braided_identity_kernel(
                spec_raw, changed), IDENTITY.CompleteScalarIdentityDisagreement)


def check_explicit_runtime_environment():
    spec = pointed_spec(2, lambda *_args: rat(1))
    raw = CI.canonical_bytes(spec)
    expected = IDENTITY.compute_complete_scalar_fusion_identity(raw)
    explicit = dict(os.environ, JULIA_BIN="explicit-selected-runtime",
                    JULIA_VERIFY_PROJECT="explicit-selected-project")
    with patch.dict(os.environ, {"KB_DIR": "unrelated-products", "ANYONWIKI_DIR": "unrelated-external"}), \
            patch("subprocess.Popen", side_effect=AssertionError("Python identity launched native")):
        assert IDENTITY.compute_complete_scalar_fusion_identity(raw, environment=explicit) == expected
        selected = IDENTITY._identity_environment(explicit)
        assert selected["JULIA_BIN"] == explicit["JULIA_BIN"]
        assert selected["JULIA_VERIFY_PROJECT"] == explicit["JULIA_VERIFY_PROJECT"]
        assert not {"KB_DIR", "ANYONWIKI_DIR"} & selected.keys()
    print("IDENTITY_EXPLICIT_RUNTIME_ENVIRONMENT_PASS", flush=True)


def semantic_encoding_inputs(*, braided=True):
    """Same C2 data with dense zeros, explicit units and distinct Unicode labels."""
    spec = pointed_spec(2, lambda *_args: rat(1))
    if braided:
        spec["R"] = {"o1|o1|o0": rat(-1)}
    expanded = copy.deepcopy(spec)
    expanded["cat"] = "decomposed-e\u0301"
    labels = spec["labels"]
    expanded["N"] = [[labels[a], labels[b], labels[c], int((a+b) % 2 == c)]
                     for a, b, c in itertools.product(range(2), repeat=3)]
    for a, b, c in itertools.product(range(2), repeat=3):
        expanded["F"]["|".join(labels[x] for x in (a,b,c,(a+b+c)%2,(a+b)%2,(b+c)%2))] = rat(1)
    if braided:
        expanded["R"] = {"|".join(labels[x] for x in (a,b,(a+b)%2)):rat((-1)**(a*b))
                         for a,b in itertools.product(range(2), repeat=2)}
    names = {"o0": "unit", "o1": "e\u0301"}
    renamed = copy.deepcopy(expanded)
    renamed.update(labels=[names[a] for a in labels], unit=names[spec["unit"]],
        N=[[names[a],names[b],names[c],n] for a,b,c,n in expanded["N"]])
    for table in ("F", "R"):
        renamed[table] = {"|".join(names[a] for a in key.split("|")):value
                          for key,value in expanded[table].items()}
    return [spec, expanded, renamed]


def check_semantic_encoding_inputs():
    from autotqft.verification.category import verify
    for fusion_only in (False, True):
        raws = [CI.source_bytes(spec) for spec in semantic_encoding_inputs(braided=not fusion_only)]
        assert all(verify(raw, braided=not fusion_only).outcome == "PROVED" for raw in raws)
        expected = IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=fusion_only)
        assert expected[0] == expected[1] == expected[2]
        with patch.object(IDENTITY, "_python_kernel", return_value=None):
            assert IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=fusion_only) == expected
    print("SCALAR_SEMANTIC_ENCODINGS_PASS native_and_python profiles=2 inputs=6", flush=True)


def check_explicit_zero_n_batch():
    """Sparse and explicit-zero N share native context at both full profiles."""
    from itertools import product
    spec = CI.loads_source_json((FIXTURES / "scalar_refinement_z3_parent.spec.json").read_bytes())
    dense = copy.deepcopy(spec)
    entries = {tuple(row[:3]): row[3] for row in spec["N"]}
    dense["N"] = [[*key, entries.get(key, 0)] for key in product(spec["labels"], repeat=3)]
    for fusion_only in (False, True):
        inputs = [dict(row, R={}) if fusion_only else row for row in (spec, dense)]
        raws = [CI.canonical_bytes(row) for row in inputs]
        for raw in raws:
            assert VERIFY.verify(raw, braided=not fusion_only).outcome == "PROVED"
        expected = IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=fusion_only)
        assert expected[0] == expected[1]
        with patch.object(IDENTITY, "_python_kernel", return_value=None), \
             patch.object(IDENTITY, "_run_native", wraps=IDENTITY._run_native) as native:
            assert IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=fusion_only) == expected
        assert native.call_count == 1
    print("COMPLETE_EXPLICIT_ZERO_N_PASS profiles=2 positive_inputs=4", flush=True)


def check_fusion_batch_transport(cases, subjects):
    """Complete positive N/F inputs share the existing scalar batch owner."""
    selected = list(cases) + ["z3-trivial"]
    raws = [CI.canonical_bytes(cases[name]) for name in selected]
    expected = [subjects[name] for name in selected]
    with patch.object(VERIFY, "verify", side_effect=AssertionError("identity repeated verification")), \
            patch.object(VERIFY.SCALAR, "check_fusion_data",
                         side_effect=AssertionError("identity repeated pentagons")):
        actual = IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=True)
    assert actual == expected
    requests, observations = [], []
    native_run = IDENTITY._run_native
    def observe(arguments, environment, *, budget):
        assert arguments[-1] == "fusion_category"
        requests.append(CI.loads_exact_json(Path(arguments[1]).read_text()))
        result = native_run(arguments, environment, budget=budget)
        observations.append(result)
        return result
    with patch.object(IDENTITY, "_python_kernel", return_value=None), \
         patch.object(IDENTITY, "_run_native", side_effect=observe):
        assert IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=True) == expected
    assert len(requests) == len(observations) == 1
    assert len(requests[0]["occurrence_ids"]) == len(selected)
    assert len(requests[0]["n_groups"]) == len({IDENTITY._labelled_n(cases[name]) for name in selected})
    assert observations[0]["diagnostics"]["categorical_profile"] == "fusion_category"
    assert observations[0]["diagnostics"]["identity_evaluation_count"] == len(selected)

    # A braided parent can imply a fusion category, but forgetting R is an
    # explicit scientific projection, never an implicit batch fallback.
    braided = dict(cases["z2"], R={"o1|o1|o0": rat(1)})
    incomplete = copy.deepcopy(cases["z3-trivial"])
    incomplete["F"].pop(next(iter(incomplete["F"])))
    with patch("subprocess.Popen", side_effect=AssertionError("malformed F batch launched")):
        assert IDENTITY.compute_complete_scalar_identity_batch([], fusion_only=True) == []
        for bad in (braided, incomplete):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(
                [CI.canonical_bytes(bad)], fusion_only=True))
        for bad in (None, 1, "fusion_category"):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch([], fusion_only=bad))
    # An interrupted or substituted final native row yields no usable prefix.
    for damage in ("profile", "foreign-ring", "missing-last"):
        changed = copy.deepcopy(observations[0])
        if damage == "profile":
            changed["diagnostics"]["categorical_profile"] = "braided_fusion_category"
        elif damage == "foreign-ring":
            changed["results"][-1]["kernel"] = subjects["rank-one"]
        else:
            changed["results"].pop()
        with patch.object(IDENTITY, "_python_kernel", return_value=None), \
             patch.object(IDENTITY, "_run_native", return_value=changed):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(raws, fusion_only=True),
                    (IDENTITY.CompleteScalarIdentityDisagreement,))
    print("COMPLETE_F_BATCH_PASS inputs=%d no_dedup=true" % len(selected), flush=True)


def check_braided_batch_transport():
    from autotqft.completion import quantum_group as A1
    import types
    root = Path(__file__).resolve().parents[3] / "symmetry/a1_s1_category_crosspath_level_1_release_v1/evidence/category/R2_001"
    raws = [(root/name).read_bytes() for name in ("solved_R2_001_1_R1.json", "solved_R2_001_1_R2.json")]
    for i, raw in enumerate(raws):
        assert VERIFY.verify(raw, braided=True).outcome == "PROVED"
    selected = [raws[0], raws[1], raws[0]]
    with patch.object(IDENTITY, "_python_kernel", wraps=IDENTITY._python_kernel) as kernels, \
         patch.object(IDENTITY, "validate_braided_kernel", wraps=IDENTITY.validate_braided_kernel) as validations, \
         patch("subprocess.Popen", side_effect=AssertionError("selected batch invoked native")):
        actual = IDENTITY.compute_complete_scalar_identity_batch(selected)
    assert kernels.call_count == validations.call_count == 3
    assert actual[0] == actual[2] and actual[0] != actual[1]
    events = []
    native_run = IDENTITY._run_native
    requests = []
    def observed_native(arguments, environment, *, budget):
        requests.append(CI.loads_exact_json(Path(arguments[1]).read_text()))
        return native_run(arguments, environment, budget=budget)
    with patch.object(IDENTITY, "_python_kernel", return_value=None), \
         patch.object(IDENTITY, "_run_native", side_effect=observed_native):
        native = IDENTITY.compute_complete_scalar_identity_batch(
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
    assert IDENTITY._labelled_n(spec) == IDENTITY._labelled_n(reordered)
    names = {label:"renamed-"+label for label in spec["labels"]}
    renamed = dict(spec, labels=[names[x] for x in reversed(spec["labels"])],
                   unit=names[spec["unit"]], N=[[names[a],names[b],names[c],n] for a,b,c,n in spec["N"]])
    for level in ("F", "R"):
        renamed[level] = {"|".join(names[x] for x in key.split("|")):value for key,value in spec[level].items()}
    assert IDENTITY._labelled_n(spec) != IDENTITY._labelled_n(renamed)
    requests.clear()
    with patch.object(IDENTITY, "_python_kernel", return_value=None), \
         patch.object(IDENTITY, "_run_native", side_effect=observed_native):
        relabelled = IDENTITY.compute_complete_scalar_identity_batch([raws[0], CI.canonical_bytes(renamed)])
    assert relabelled == [actual[0], actual[0]]
    assert len(requests) == 1 and len(requests[0]["n_groups"]) == 2

    # A genuine unselected coefficient field shares one process; selected
    # inputs keep their Python route, and every repeated occurrence is returned.
    outside = CI.canonical_bytes(A1.generate_a1(3))
    assert VERIFY.verify(outside, braided=True).outcome == "PROVED"
    assert IDENTITY._python_kernel(CI.loads_exact_json(outside.decode())) is None
    expected = IDENTITY.compute_complete_scalar_braided_identity_kernel(outside)
    requests.clear()
    with patch.object(IDENTITY, "_run_native", side_effect=observed_native):
        mixed = IDENTITY.compute_complete_scalar_identity_batch([raws[0], outside, outside, raws[1]])
    assert mixed == [actual[0], expected, expected, actual[1]]
    assert len(requests) == 1 and requests[0]["occurrence_ids"] == ["1", "2"]
    assert len(requests[0]["n_groups"]) == 1

    # Empty and malformed complete inputs never launch. Missing F rows cannot
    # pass through as a shorter system.
    with patch("subprocess.Popen", side_effect=AssertionError("empty/malformed batch launched")):
        assert IDENTITY.compute_complete_scalar_identity_batch([]) == []
        for bad in ((), ["text"], [b"{}"], [raws[0], b"{}"]):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(bad))
        incomplete = copy.deepcopy(spec)
        incomplete["F"].pop(next(iter(incomplete["F"])))
        rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch([CI.canonical_bytes(incomplete)]))

    envelope = dict(schema="causal-survivor-scalar-identity-batch-kernel@v1-candidate",
        occurrence_ids=["0","1","2"], occurrence_count=3, result_count=3,
        results=[dict(occurrence_id=str(i), kernel=kernel) for i,kernel in enumerate(actual)],
        diagnostics=dict(n_domain_count=1, orbit_context_construction_count=1,
            categorical_profile="braided_fusion_category", identity_evaluation_count=3,
            one_process_for_complete_batch=True,
            n_context_reused_within_group=True, local_category_algebra_recomputed=False,
            pairwise_comparison_computed=False, catalogue_loaded=False))
    with patch.object(IDENTITY, "_python_kernel", return_value=None):
        for change in ("order", "omitted", "diagnostics", "bool-count", "late-kernel", "foreign-schema"):
            damaged = copy.deepcopy(envelope)
            if change == "order": damaged["results"].reverse()
            elif change == "omitted": damaged["results"].pop()
            elif change == "diagnostics": damaged["diagnostics"]["identity_evaluation_count"] = 2
            elif change == "bool-count": damaged["diagnostics"]["n_domain_count"] = True
            elif change == "foreign-schema": damaged["results"][-1]["kernel"]["schema"] = "foreign-kernel"
            else: damaged["results"][-1]["kernel"]["joint_character_lattice_rank"] += 1
            with patch.object(IDENTITY, "_run_native", return_value=damaged):
                rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(selected),
                        (IDENTITY.CompleteScalarIdentityDisagreement,))
        with patch.object(IDENTITY.PROCESS, "capture_process", return_value=types.SimpleNamespace(
                returncode=7, stdout=CI.canonical_json(envelope), stderr=None)):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(selected),
                    (IDENTITY.CompleteScalarIdentityUnavailable,))
        with patch.object(IDENTITY.PROCESS, "capture_process", return_value=types.SimpleNamespace(returncode=0, stdout="not json")):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(selected),
                    (IDENTITY.CompleteScalarIdentityDisagreement,))
    for value in ("0", "-1", "NaN", "inf", "bad"):
        with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS":value}), \
             patch.object(IDENTITY, "_python_kernel", side_effect=AssertionError("bad budget computed")), \
             patch("subprocess.Popen", side_effect=AssertionError("bad budget launched")):
            rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(selected),
                    (IDENTITY.CompleteScalarIdentityUnavailable,))
    with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS":"0.01"}), \
         patch.object(IDENTITY, "_python_kernel", side_effect=AssertionError("deadline computed in-process")), \
         patch.object(IDENTITY.PROCESS, "configured_julia_command", return_value=["identity"]), \
         patch.object(IDENTITY.PROCESS, "capture_process", side_effect=subprocess.TimeoutExpired("identity", .01)) as launches:
        began = time.monotonic()
        rejects(lambda: IDENTITY.compute_complete_scalar_identity_batch(selected),
                (IDENTITY.CompleteScalarIdentityUnavailable,))
        assert launches.call_count == 1
        assert began + .01 <= launches.call_args.kwargs["deadline"] <= time.monotonic() + .01
    print("COMPLETE_BATCH_TRANSPORT_PASS selected=3 native=3 mixed=4 relabelled=2 no_dedup=true", flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-double-identity", action="store_true",
                        help="also run the known-long forced native D(S3) HNF comparison")
    args = parser.parse_args()
    main(native_double_identity=args.native_double_identity)
