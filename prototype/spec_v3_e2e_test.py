"""Complete Ising solver -> exact checker -> public F-identity regression.

This environment-dependent suite launches the Manifest-pinned exact kernels.
It is separate from the ordinary development gate. Run it when the complete
solver/spec/identity boundary changes, through the repository environment:

    "$AUTOTQFT_PYTHON" prototype/spec_v3_e2e_test.py
"""

import os
from pathlib import Path
import tempfile
from unittest import mock

from autotqft.evidence import category_contract as db_schema
from autotqft.completion import scalar as PROPOSAL

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import independent_scalar_c6 as C6
from autotqft.backends.category_execution import CategoryVerificationSession


HERE = os.path.dirname(os.path.abspath(__file__))


def _emit_solved(directory):
    """Exercise the current N-only solver and whole ordinary F verifier."""
    ring = CI.loads_exact_json(Path(HERE, "fixtures", "ising.json").read_text())
    labels = {"1": "1", "psi": "p", "sigma": "s"}
    spec = dict(schema="spec@v3", indexing="scalar@v1", labels=["1", "p", "s"],
                unit="1", ring="R3_V3E2E", cat="", F={}, R={},
                N=sorted([[labels[row[key]] for key in ("a", "b", "c")] + [row["n"]]
                         for row in ring["fusion_coefficients"]]),
                unrecognised=[], multiplicity_free=True)
    raw = CI.canonical_bytes(spec)
    reference = REFERENCE.build("ising-N-only", "complete-exact-n-presentation@v1", raw)
    batch = PROPOSAL.propose_scalar_fusion(reference, raw)
    assert batch.bundle["execution_outcome"] == "COMPLETED"
    assert batch.bundle["materialization_accounting"]["raw_engine_candidates_seen"] == 4
    items = [batch.proposal(proposal_id) for proposal_id in batch.proposal_ids]
    with CategoryVerificationSession() as verifier:
        proofs = verifier.verify_many([raw for _, raw in items], braided=False)
    assert len(items) == len(proofs) == 4
    assert all(proof.outcome == "PROVED" for proof in proofs)
    documents = [CI.loads_exact_json(raw.decode()) for _,raw in items]
    for index, document in enumerate(sorted(documents, key=lambda row: CI.canonical_json(row["F"])), 1):
        document["cat"] = "cat_%d" % index
        FILES.write_bytes_new(Path(directory, "solved_%d.json" % index), CI.canonical_bytes(document))
    print("spec_v3_e2e emit: four whole solver tables ordinarily verified", flush=True)


def _emitted_files(directory):
    return sorted(
        name for name in os.listdir(directory)
        if name.startswith("solved_") and name.endswith(".json"))


def _c6_reject(call):
    try:
        call()
    except C6.IndependentScalarC6Rejected:
        return
    raise AssertionError("independent C6 accepted inconsistent scientific input/accounting")


def check_independent_bindings():
    """Cheap public-boundary controls; no mock grants a scientific verdict."""
    spec = POINTED.construct(POINTED.all_parameters()[0])["body"]["spec"]
    reference = REFERENCE.build("complete-v4-control", "spec@v3", CI.canonical_bytes(spec))
    fusion = [{"presentation": reference, "spec": spec}]
    braided = [{"presentation": reference, "parent_fusion_presentation": reference,
                "spec": spec}]
    request = C6.build_input("input-boundary-control", fusion, braided)
    assert isinstance(request, bytes)
    document = CI.loads_exact_json(request.decode("utf-8"))
    for changed in (dict(spec, ring="unrelated description", cat="unrelated description"),
                    {k: v for k, v in spec.items() if k not in {"ring", "cat"}},
                    dict(spec, N=list(reversed(spec["N"])) + [["0", "0", "e1", 0]])):
        changed_ref = REFERENCE.build("equivalent-N-F-input", "spec@v3", CI.canonical_bytes(changed))
        equivalent = CI.loads_canonical_document(C6.build_input("input-boundary-control", fusion,
            [dict(braided[0], spec=changed, presentation=changed_ref)]))
        transported = equivalent["braided_presentations"][0]["transport"]
        assert transported == document["braided_presentations"][0]["transport"]
        assert "ring" not in transported and "cat" not in transported
    with mock.patch("subprocess.Popen", side_effect=AssertionError(
            "inconsistent C6 input reached the native process")) as process:
        stale = dict(reference, sha256="0" * 64)
        _c6_reject(lambda: C6.build_input(
            "control", [dict(fusion[0], presentation=stale)], []))
        _c6_reject(lambda: C6.build_input(
            "control", fusion, [dict(braided[0], presentation=stale)]))
        _c6_reject(lambda: C6.build_input(
            "control", fusion, [dict(braided[0], parent_fusion_presentation=stale)]))
        _c6_reject(lambda: C6.build_input("control", fusion + fusion, braided))
        _c6_reject(lambda: C6.build_input("control", fusion, braided + braided))
        _c6_reject(lambda: C6.build_input("control", [], []))
        _c6_reject(lambda: C6.build_input("", fusion, []))
        _c6_reject(lambda: C6.matrix_transport(dict(spec, R={}), include_r=True))
        changed = CI.copy_exact(spec)
        f_key = next(key for key in changed["F"] if spec["unit"] not in key.split("|")[:3])
        changed["F"][f_key] = {"rat": [2, 1]}
        changed_reference = REFERENCE.build("different-f", "spec@v3", CI.canonical_bytes(changed))
        _c6_reject(lambda: C6.build_input("control", fusion, [dict(
            braided[0], presentation=changed_reference, spec=changed)]))

        # There is no separately mutable document/reference at execution.
        # Reject malformed requests, not harmless JSON whitespace.
        for malformed in (
                request.decode(), bytearray(request), {"raw": request},
                b"\xff", b"{", b"[]", b"{}", b'{"x":1,"x":2}', b'{"x":0.5}',
                CI.canonical_bytes(dict(document, schema="other@v1"))):
            _c6_reject(lambda: C6.run_kernel(malformed, {}, {}))
        for exact_request in (request, request + b"\n"):
            try:
                C6.run_kernel(exact_request, {}, {})
            except C6.IndependentScalarC6Unavailable:
                pass  # Valid input; absent runtime is not a mathematical failure.
            else:
                raise AssertionError("independent C6 ran without an exact runtime")
        process.assert_not_called()
    # Later caller mutations cannot change the one input used for execution
    # and result binding. No sidecar digest is needed to freeze bytes.
    spec["F"][next(iter(spec["F"]))] = {"rat": [2, 1]}
    reference["artifact_id"] = "mutated-after-build"
    assert request == CI.canonical_bytes(document)
    environment = {"JULIA_BIN": "julia", "JULIA_VERIFY_PROJECT": "unused-control"}
    for failure in (OSError("missing runtime"), mock.Mock(returncode=1),
                    mock.Mock(returncode=0)):
        with mock.patch.object(C6.subprocess, "run", side_effect=(
                failure if isinstance(failure, OSError) else None), return_value=failure):
            try:
                C6.run_kernel(request, {}, environment)
            except C6.IndependentScalarC6Unavailable:
                pass  # Start failure, failed child and missing output stay operational.
            else:
                raise AssertionError("independent C6 accepted an absent native result")
    print("independent C6 exact input/binding/completeness controls PASS", flush=True)


def main():
    check_independent_bindings()
    # Neither the complete solve nor identity may consult an external source
    # or an existing KB. Source-blind execution is not a novelty claim.
    with mock.patch.dict(
            os.environ, VERIFY_ENVIRONMENT.scrub_source_blind(), clear=True):
        with tempfile.TemporaryDirectory() as temporary:
            first = os.path.join(temporary, "first")
            second = os.path.join(temporary, "second")
            os.makedirs(first)
            os.makedirs(second)

            # Both independent producer processes solve every emitted table;
            # the current ordinary verifier checks each complete returned batch.
            # Repeated execution establishes reproducibility, not independent
            # algorithmic assurance or generic rank-three coverage.
            _emit_solved(first)
            _emit_solved(second)
            names = _emitted_files(first)
            assert len(names) == 4
            assert names == _emitted_files(second)
            subjects = []
            fusion = []
            saw_nonrational = False
            for name in names:
                path = os.path.join(first, name)
                with open(path, "rb") as handle:
                    raw = handle.read()
                with open(os.path.join(second, name), "rb") as handle:
                    assert raw == handle.read()
                spec = db_schema.load_scalar_spec(path)
                assert CI.canonical_bytes(spec) == raw
                assert spec["schema"] == "spec@v3"
                assert spec["R"] == {}
                saw_nonrational |= any(
                    "coeffs" in value for value in spec["F"].values())
                assert all(
                    "re" not in value and "im" not in value
                    for value in spec["F"].values())

                # The producer has just proved the complete F equations. Use
                # the live identity owner directly: no fake debug KB entries,
                # gate bypass, or compatibility-spine mint is involved.
                subject = IDENTITY.compute_complete_scalar_fusion_identity(raw)
                assert IDENTITY.validate_complete_scalar_fusion_identity(
                    raw, subject) == subject
                with open(path, "rb") as handle:
                    assert raw == handle.read()
                subjects.append(subject["id"])
                fusion.append({
                    "presentation": REFERENCE.build(name, "spec@v3", raw),
                    "spec": spec,
                })
                print("spec_v3_e2e identity: %s %s" % (name, subject["id"]), flush=True)
            assert saw_nonrational
            assert len(set(subjects)) == 2, subjects

            # Preserve the independent F assurance formerly hidden inside KB
            # preflight, using its current whole-batch scientific owner.
            aliases = [dict(row, presentation=REFERENCE.build(
                "duplicate-" + row["presentation"]["artifact_id"], "spec@v3",
                CI.canonical_bytes(row["spec"]))) for row in fusion]
            independent_input = C6.build_input(
                "ising-four-f-tables", fusion + aliases, [])
            input_document = CI.loads_exact_json(independent_input.decode("utf-8"))
            clean = C6.scrubbed_environment()
            runtime = C6.observe_runtime(clean)
            kernel, raw = C6.run_kernel(independent_input, runtime, clean)
            assert raw == CI.canonical_bytes(kernel)
            assert kernel["fusion_execution_count"] == 4
            assert len(kernel["fusion_results"]) == 8
            assert kernel["braided_kernel_execution_count"] == 0
            assert all(row["fusion"]["outcome"] == "PROVED"
                       for row in kernel["fusion_results"])
            # Same N with different F stays distinct; aliases keep every
            # original result. Recorded per-occurrence kernels still reopen.
            C6.validate_kernel(dict(kernel, fusion_execution_count=8),
                               input_document)
            for count in (0, 3, 5, 7, 9):
                _c6_reject(lambda: C6.validate_kernel(
                    dict(kernel, fusion_execution_count=count),
                    input_document))
            changed = CI.copy_exact(kernel)
            changed["fusion_results"][0]["fusion"]["outcome"] = "DISPROVED"
            _c6_reject(lambda: C6.validate_kernel(
                changed, input_document))
            for field in ("fusion_execution_count", "braided_presentation_count",
                          "braided_attempt_count", "braided_kernel_execution_count"):
                for value in (float(kernel[field]), bool(kernel[field]), -1):
                    changed = dict(kernel, **{field: value})
                    _c6_reject(lambda: C6.validate_kernel(
                        changed, input_document))
            assert raw == CI.canonical_bytes(kernel)

    print(
        "spec_v3_e2e_test: two complete byte-identical Ising emissions, "
        "four ordinary/independent-verified F tables and two public fusion identities pass")


if __name__ == "__main__":
    main()
