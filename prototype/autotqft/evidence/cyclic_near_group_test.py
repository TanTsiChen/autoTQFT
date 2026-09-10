"""Whole cyclic matrix consumer and Python/native source-orbit qualification.

Run on a frozen checkout with a fresh external output root. The small Z3
controls are calibration, not discovery. No complete high-rank rerun is hidden
in this test. The old Julia orbit algorithm supplies the comparison values.
"""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.evidence import cyclic_near_group as EVIDENCE, exact_json as CI, files as FILES
from autotqft.identity.cyclic_near_group import canonical_source_orbit


REFERENCE_PROGRAM = r'''
repo, output = ARGS
include(joinpath(repo, "prototype/jl/src/Verify.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupCuntzCategory.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupInvariantTarget.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupCorollary5Equivalence.jl"))
C = CyclicNearGroupCuntzCategory
A = CyclicNearGroupInvariantArtifact
O = CyclicNearGroupCorollary5Equivalence
primary = C.z3_plus_3_invariants()
conjugate = C.z3_plus_3_invariants(conjugate_system=true)
indices = [1,3,2]
pulled = merge(primary, (pairing=primary.pairing[indices,indices],
    a=primary.a[indices], b=primary.b[indices], source_branch="automorphism-control"))
delta = (C.Q(1) + sqrt(C.Q(5))) / 2
trivial = (order=1, multiplicity=1, delta=delta, pairing=reshape([C.Q(1)],1,1),
    a=[C.Q(1)], b=[-inv(delta)], c=C.Q(1), source_branch="trivial-control")
for (name, invs, p) in [("primary",primary,1), ("pulled",pulled,1),
        ("conjugate",conjugate,2), ("trivial",trivial,0)]
    document = A.build_exact_invariant_artifact(invs; pairing_parameter=p,
        ansatz_key=name, producer_kind="deterministic_constructor",
        producer_ruleset="complete-matrix-calibration@v1")
    orbit = O.canonical_exact_invariant_orbit(document)
    encoded = Dict("canonical_tuple"=>orbit.canonical_tuple,
        "canonical_sha256"=>orbit.canonical_sha256,
        "automorphism_denominator"=>orbit.automorphism_denominator,
        "orbit_size"=>orbit.orbit_size)
    for (suffix,value) in [("source",document),("orbit",encoded)]
        open(joinpath(output,name*"."*suffix*".json"),"w") do io
            print(io,Verify.SpecIO.canonical_json(value))
        end
    end
end
'''


COMPLETENESS_PROGRAM = r'''
using JSON, Test
include(joinpath(ARGS[1], "prototype/jl/src/Verify.jl"))
document = JSON.parsefile(ARGS[2])
@test (length(document["N"]),length(document["F"]),length(document["R"])) == (19,263,0)
# An explicit zero is still a required coordinate, not sparse absence.
zero_key = first(k for (k,v) in document["F"] if v == Dict("rat"=>Any[0,1]))
missing = deepcopy(document)
delete!(missing["F"],zero_key)
empty_fusion = deepcopy(document)
empty!(empty_fusion["N"]); empty!(empty_fusion["F"])
mktempdir() do output
    for (name,changed) in (("missing-zero",missing),("empty-fusion",empty_fusion))
        path = joinpath(output,name*".json")
        open(path,"w") do io; print(io,Verify.SpecIO.canonical_json(changed)); end
        outcome = first(Verify.verify_fusion_category_v2(path))
        @test outcome != :PROVED
        name == "missing-zero" && @test outcome == :INPUT_INCOMPLETE
    end
end
println("COMPLETE_CYCLIC_INPUT_CONTROLS_PASS")
'''


def must_fail(callback):
    try:
        callback()
    except (ValueError, OSError, RuntimeError):
        return
    raise AssertionError("expected rejection")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument("--reference-repo", default=str(EVIDENCE.COMPLETION.PROTOTYPE.parent))
    args = parser.parse_args()
    root = Path(args.output).resolve()
    root.mkdir(exist_ok=False)
    env = dict(os.environ)
    subprocess.run(JuliaProcessRuntime.from_environment(env).command(
        "-e", REFERENCE_PROGRAM, args.reference_repo, root), env=env, check=True)
    orbits = {}
    for name in ("primary", "pulled", "conjugate", "trivial"):
        source = CI.loads_canonical_document((root / (name + ".source.json")).read_bytes())
        expected = CI.loads_canonical_document((root / (name + ".orbit.json")).read_bytes())
        orbits[name] = canonical_source_orbit(source)
        assert orbits[name] == expected
        source["body"]["b"].pop()
        must_fail(lambda: canonical_source_orbit(source))
    assert orbits["primary"] == orbits["pulled"]
    assert orbits["primary"]["canonical_tuple"] != orbits["conjugate"]["canonical_tuple"]
    for name in ("trivial", "primary", "conjugate"):
        result = EVIDENCE.run(root / (name + ".source.json"), root / name, environment=env)
        assert result["source_orbit"] == orbits[name]
        spec_raw = (root / name / "spec.json").read_bytes()
        spec = CI.loads_canonical_document(spec_raw)
        assert tuple(len(spec[key]) for key in ("N", "F", "R")) == (
            (5, 5, 0) if name == "trivial" else (19, 263, 0))
        generation = CI.loads_canonical_document((root / name / "generation.json").read_bytes())
        generation["general_matrix_pentagon_verifier_executed"] = True
        must_fail(lambda: EVIDENCE.COMPLETION.validate_generation(
            (root / name / "source.json").read_bytes(), spec_raw, generation))
        before = {p.relative_to(root / name): p.read_bytes()
                  for p in (root / name).rglob("*") if p.is_file()}
        with patch.object(EVIDENCE.COMPLETION, "complete", side_effect=AssertionError("reconstruction")), \
                patch.object(EVIDENCE.CLOSED, "execute_closed_presentation", side_effect=AssertionError("algebra")), \
                patch.object(EVIDENCE.CLOSED, "_implementation_snapshot", side_effect=AssertionError("current source")):
            assert EVIDENCE.reopen(root / name) == result
            retained = root / (name + "-retained")
            assert EVIDENCE.retain_completed(root / name, root / name / "verification", retained) == result
            assert before == {p.relative_to(retained): p.read_bytes()
                              for p in retained.rglob("*") if p.is_file()}
        assert before == {p.relative_to(root / name): p.read_bytes()
                          for p in (root / name).rglob("*") if p.is_file()}
        print("COMPLETE_MATRIX_AND_REOPEN_PASS", name, flush=True)
    subprocess.run(JuliaProcessRuntime.from_environment(env).command(
        "-e", COMPLETENESS_PROGRAM, EVIDENCE.COMPLETION.PROTOTYPE.parent,
        root / "primary" / "spec.json"), env=env, check=True)
    with tempfile.TemporaryDirectory(prefix="cyclic-retention-controls-") as temporary:
        temp = Path(temporary)
        for name in ("source.json", "spec.json", "generation.json", "IDENTITY.json"):
            target = temp / name
            shutil.copytree(root / "primary", target)
            with (target / name).open("ab") as handle:
                handle.write(b" ")
            must_fail(lambda: EVIDENCE.reopen(target))
        partial = temp / "partial"
        shutil.copytree(root / "primary", partial)
        (partial / "IDENTITY.json").unlink()
        must_fail(lambda: EVIDENCE.reopen(partial))
        wrong_proof = temp / "wrong-proof"
        shutil.copytree(root / "primary", wrong_proof)
        shutil.rmtree(wrong_proof / "verification")
        shutil.copytree(root / "conjugate" / "verification", wrong_proof / "verification")
        must_fail(lambda: EVIDENCE.reopen(wrong_proof))
        for name in ("source.json", "spec.json", "generation.json", "wrong-proof"):
            rejected = temp / ("reject-" + name)
            damaged = temp / name
            must_fail(lambda: EVIDENCE.retain_completed(damaged, damaged / "verification", rejected))
            assert not rejected.exists()
        absent = temp / "absent-proof"
        must_fail(lambda: EVIDENCE.retain_completed(root / "primary", absent, temp / "absent-result"))
        assert not (temp / "absent-result").exists()
        incomplete = temp / "incomplete-generation"
        incomplete.mkdir()
        for name in ("source.json", "spec.json"):
            shutil.copyfile(root / "primary" / name, incomplete / name)
        generation = CI.loads_canonical_document((root / "primary" / "generation.json").read_bytes())
        generation["complete_F_coordinate_emission"] = False
        FILES.write_bytes_new(incomplete / "generation.json", CI.canonical_bytes(generation))
        must_fail(lambda: EVIDENCE.retain_completed(
            incomplete, root / "primary" / "verification", temp / "incomplete-result"))
        assert not (temp / "incomplete-result").exists()
        partial_result = temp / "interrupted-retention"
        write_new = FILES.write_bytes_new
        def interrupt_identity(path, raw):
            if path.name == "IDENTITY.json":
                raise OSError("interrupted before terminal identity")
            return write_new(path, raw)
        with patch.object(FILES, "write_bytes_new", side_effect=interrupt_identity):
            must_fail(lambda: EVIDENCE.retain_completed(
                root / "primary", root / "primary" / "verification", partial_result))
        assert not (partial_result / "IDENTITY.json").exists()
        must_fail(lambda: EVIDENCE.reopen(partial_result))
        must_fail(lambda: EVIDENCE.retain_completed(
            root / "primary", root / "primary" / "verification", root / "primary"))
        with patch.object(EVIDENCE.COMPLETION, "complete", side_effect=RuntimeError("backend failure")):
            must_fail(lambda: EVIDENCE.run(root / "primary.source.json", temp / "failure", environment=env))
        assert not (temp / "failure" / "IDENTITY.json").exists()
        must_fail(lambda: EVIDENCE.run(root / "primary.source.json", root / "primary", environment=env))
        for raw in (b'{"a":1,"a":1}', b'{"a":1.2}', b'{ "a":1}', b'[]'):
            must_fail(lambda: CI.loads_canonical_document(raw))
        link = temp / "source-link"
        link.symlink_to(root / "primary.source.json")
        must_fail(lambda: FILES.read_regular(link))
    print("cyclic_near_group_test: full N/F, independent orbit differential, root-last and no-algebra retain/reopen PASS")


if __name__ == "__main__":
    main()
