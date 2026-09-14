"""Complete F-only scientific controls for the shared scalar identity owner."""

import copy
import itertools
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence.matrix_artifact import F as F
from autotqft.evidence import matrix_artifact_test as FIX
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
from autotqft.evidence import exact_json as CI
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.identity import spine as SPINE


FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"


def rejects(action):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("invalid complete F-only identity accepted")


def pointed_spec(order, value, *, names=None, source_order=None):
    parent, _proposition = FIX._pointed_n(order, names=names, source_order=source_order)
    compact = FIX._compact_blob(parent, FIX._pointed_entries(order, value, names=names))
    logical = F.decode_blob(CI.canonical_bytes(compact))["logical_presentation"]
    dense = F.decode_blob(CI.canonical_bytes(FIX._dense_blob(compact)))["logical_presentation"]
    assert logical == dense
    assert FIX._scalar_spec(logical) == FIX._scalar_spec(dense)
    return FIX._scalar_spec(logical)


def fusion_cases():
    cases = {
        "rank-one": pointed_spec(1, lambda *_args: FIX._rat(1)),
        "z2": pointed_spec(2, lambda *_args: FIX._rat(1)),
        "z3-trivial": pointed_spec(3, lambda *_args: FIX._rat(1)),
        "z3-gauged": pointed_spec(3, lambda a, b, c: FIX._coboundary_value(3, a, b, c)),
        "z3-cocycle": pointed_spec(3, lambda a, b, c: FIX._zeta3(a * ((b + c) // 3))),
        "z3-relabeled": pointed_spec(
            3, lambda *_args: FIX._rat(1), names={0: "unit", 1: "right", 2: "left"},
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
        "F": {"|".join((a, b, c, product[product[a, b], c], product[a, b], product[b, c])): FIX._rat(1)
              for a in nonunit for b in nonunit for c in nonunit}}
    return cases


def verified_identity(name, spec):
    raw = CI.canonical_bytes(spec)
    reference = CONTRACT.artifact_reference(name, "complete-exact-nf-presentation@v1", raw)
    execution = OBJECT.execute_closed_presentation(reference, raw, "fusion_category")
    if execution.receipt["body"]["outcome"] != "PROVED":
        raise ValueError("complete N/F validity was not proved")
    subject = IDENTITY.compute_complete_scalar_fusion_identity(raw)
    with patch.object(SPINE, "_canonical_signature", wraps=SPINE._canonical_signature) as signatures:
        assert IDENTITY.validate_complete_scalar_fusion_identity(raw, subject) == subject
        assert signatures.call_count == 1
    return subject


def check_cli_progress(spec, subject):
    with tempfile.TemporaryDirectory(prefix="autotqft-f-identity-test-") as temporary:
        path = Path(temporary) / "complete.spec.json"
        path.write_bytes(CI.canonical_bytes(spec))
        result = subprocess.run(
            [os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
             "--project=" + os.environ["JULIA_VERIFY_PROJECT"], IDENTITY.JULIA_DRIVER,
             os.fspath(path), "fusion_category"], check=True, capture_output=True, text=True)
    assert CI.loads_exact_json(result.stdout) == subject
    events = [CI.loads_exact_json(line[len("AUTOTQFT_PROGRESS "):])
              for line in result.stderr.splitlines() if line.startswith("AUTOTQFT_PROGRESS ")]
    phases = {event["phase"] for event in events}
    assert phases == {"EXACT_SPEC_VALUE_RECONSTRUCTION", "SCALAR_COORDINATE_UNIVERSE",
                      "CANONICAL_ORBIT_CONTEXT", "F_CHARACTER_LATTICE", "SP2_ENVELOPE_MINT"}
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


def main():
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
    check_cli_progress(cases["z3-trivial"], subjects["z3-trivial"])

    bad = copy.deepcopy(cases["z3-trivial"])
    bad["F"][next(iter(bad["F"]))] = FIX._rat(2)
    original = IDENTITY._run_kernel
    def forbidden(*_args, **_kwargs):
        raise AssertionError("invalid input reached exact identity")
    IDENTITY._run_kernel = forbidden
    try:
        rejects(lambda: verified_identity("invalid-F", bad))
        for field, value in (("F", {}), ("R", {"o1|o1|o2": FIX._rat(1)}),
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
    print("complete_scalar_test: PASS eight complete F-only categories, full identities, invalid/incomplete inputs, exact lattice, progress")


if __name__ == "__main__":
    main()
