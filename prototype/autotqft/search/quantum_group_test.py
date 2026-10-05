#!/usr/bin/env python3
"""Declared quantum-group inputs and complete SO(5)2 mathematical controls."""

import copy
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
from collections import Counter
from unittest.mock import Mock, patch

from autotqft.search import execution as EXECUTION
from autotqft.evidence import finite_symmetry_test as ARCHIVE
from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.evidence import finite_symmetry as EVIDENCE
from autotqft.search import candidate as CANDIDATE
from autotqft.completion import quantum_group as MATERIALIZER
from autotqft.backends import julia_process as JULIA
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.verification import closed_object as CLOSED, environment as ENV
from autotqft.verification import scalar_spec as SPEC
from . import quantum_group as QUANTUM_GROUP

METAPLECTIC = QUANTUM_GROUP.SO5


def _racah_index_controls():
    """Check the exact factorial rearrangement, including every allowed zero.

    This integer check is independent of the producer's algebraic arithmetic;
    the original formula replay below checks actual values and coherence.
    """
    coordinates, keys = 0, set()
    for level in range(1, 13):
        outputs = {(a, b): range(abs(a-b), min(a+b, 2*level-a-b)+1, 2)
                   for a in range(level+1) for b in range(level+1)}
        for a in range(1, level+1):
            for b in range(1, level+1):
                for c in range(1, level+1):
                    for e in outputs[a, b]:
                        for d in outputs[e, c]:
                            for f in outputs[b, c]:
                                if d not in outputs[a, f]:
                                    continue
                                triangles = ((a,b,e), (a,d,f), (b,c,f), (e,c,d))
                                alpha = sorted(sum(t)//2 for t in triangles)
                                beta = sorted(((a+b+c+d)//2, (a+e+c+f)//2,
                                               (b+e+d+f)//2))
                                numerator = [sum(t)//2-x for t in triangles for x in t]
                                assert Counter(numerator) == Counter(y-x for x in alpha for y in beta)
                                assert min(numerator) >= 0 and max(alpha)+1 <= level+1
                                keys.add((level, tuple(alpha), tuple(beta)))
                                coordinates += 1
    assert len(keys) < coordinates
    print("A1_RACAH_REARRANGEMENT PASS coordinates=%d keys=%d" %
          (coordinates, len(keys)), flush=True)



def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("quantum-group contract accepted " + label)


def _construct_output(constructor, parameter, spec):
    """Exercise native-return intake without repeating exact construction."""
    process = Mock(returncode=0)
    process.communicate.return_value = CI.canonical_bytes(spec), b""
    with patch.object(MATERIALIZER.subprocess, "Popen", return_value=process):
        return constructor.construct(parameter)


def _write_source(root, parameter):
    parameter_file = "metaplectic-parameter.json"
    candidate_file = "metaplectic-candidate.json"
    (root / parameter_file).write_bytes(CI.canonical_bytes(parameter))
    candidate = CANDIDATE.build_parameter_candidate(
        root, parameter_file, METAPLECTIC.PARAMETER_SCHEMA,
        "symmetry_coordinate", "deterministic_constructor",
        "fixed-odd-metaplectic-formula-feasibility@v1")
    (root / candidate_file).write_bytes(CI.canonical_bytes(candidate))
    return candidate_file


def _a1_controls():
    """Preserve whole mathematics and original reads, not old S1 wrappers."""
    from autotqft.search import rings as RELEASE

    _racah_index_controls()

    repo = Path(__file__).resolve().parents[3]
    release = repo / "symmetry/a1_s1_levels_1_4_release_v1"
    cross_root = repo / "symmetry/a1_s1_category_crosspath_level_1_release_v1/evidence"
    originals = {p: p.read_bytes() for root in (release, cross_root)
                 for p in root.rglob("*") if p.is_file()}
    family = CI.loads_exact_json(originals[release / "family_replay.json"].decode())["family_replay"]
    canon, documents = RELEASE.load_canon(str(repo))
    ranks = {row["categorical_rank"]: row for row in canon["rank_files"]}
    rings = {rank: RELEASE.validate_l0_replay(document["replay"])
        for rank, document in documents.items()}
    observed, specs, identities = [], [], []

    def formula(level, spec, root):
        path = root / "spec.json"
        path.write_bytes(CI.canonical_bytes(spec))
        return subprocess.run(JULIA.configured_julia_command(os.environ,
            repo / "prototype/jl/a1_formula_check.jl", str(level), str(path), repo=repo),
            cwd=repo, env=ENV.scrub_source_blind(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def identity(spec, expected):
        kernel = IDENTITY.compute_complete_scalar_braided_identity_kernel(CI.canonical_bytes(spec))
        assert kernel["fusion_semantic_parent"] == expected["f_spine_identity"]
        assert kernel["semantic_subject"] == expected["r_spine_identity"]
        return kernel["semantic_subject"]

    with tempfile.TemporaryDirectory(prefix="autotqft-a1-formula-control-") as temporary:
        root = Path(temporary)
        for level, counts in enumerate(((4, 1, 1), (10, 14, 5), (20, 71, 13), (35, 238, 26)), 1):
            print("A1_COMPLETE_CONTROL START level=%d/4" % level, flush=True)
            spec = MATERIALIZER.generate_a1(level)
            specs.append(spec)
            for noncanonical in (
                    {"rat": [2, 2]},
                    {"coeffs": [2, 0, 2], "root_order": "real_imag_lex_exact@v1", "root_index": 1},
                    {"coeffs": [-1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 1}):
                bad = copy.deepcopy(spec)
                bad["R"][next(iter(bad["R"]))] = noncanonical
                _rejects(lambda: SPEC.validate_complete(bad), "noncanonical A1 coefficient")
            artifact = CI.loads_exact_json(originals[
                release / ("members/level-%04d/artifact.json" % level)].decode())
            recorded = artifact["construction_replay_identity"]["payload"]["candidate"]
            assert spec == recorded["spec"], level
            parameter = QUANTUM_GROUP.A1.build_parameter(level=level)
            constructed = _construct_output(QUANTUM_GROUP.A1, parameter, spec)
            assert constructed["body"] == dict(
                constructor_route=QUANTUM_GROUP.A1.CONSTRUCTOR_ROUTE, spec=spec)
            assert tuple(len(spec[k]) for k in ("N", "F", "R")) == counts
            checked = formula(level, spec, root)
            assert checked.returncode == 0, checked.stderr.decode()
            result = CI.loads_exact_json(checked.stdout.decode())
            assert result == dict(level=level, F_key_count=counts[1], R_key_count=counts[2],
                modular_class="MTC_pseudounitary", formula_reconstruction_passed=True,
                pentagon_passed=True, both_hexagons_passed=True, fresh_general_verifier_replay_passed=True)
            observed.append(result)
            member = family["members"][level - 1]
            identities.append(identity(spec, member["ordinary_spine_integration"]))
            match = member["released_l0_match"]
            matches = [(rank, ordinal) for rank, group in rings.items()
                       for ordinal, ring in enumerate(group, 1) if ring == recorded["based_ring_identity"]]
            assert matches == [(match["categorical_rank"], match["canon_position"])]
            rank, ordinal = matches[0]
            assert match["based_ring_identity"] == rings[rank][ordinal - 1]
            assert match["rank_file_sha256"] == ranks[rank]["sha256"]
            assert match["accepted_ring_sha256"] == hashlib.sha256(CI.canonical_bytes(
                documents[rank]["replay"]["rings"][ordinal - 1])).hexdigest()
            assert member["artifact_sha256"] == hashlib.sha256(CI.canonical_bytes(artifact)).hexdigest()
            print("A1_COMPLETE_CONTROL RETURN level=%d/4 full_NFR_formula_identity_L0=PASS" % level, flush=True)

        assert family["parameter_points"] == [{"level": k} for k in range(1, 5)]
        assert family["family_cover_grade"] == "FAMILY_PARAMETER_COVER_REPLAYED"
        for field, output_field in (("replayed_levels", "level"), ("F_key_counts", "F_key_count"),
                                   ("R_key_counts", "R_key_count"), ("modular_classes", "modular_class")):
            assert family["independent_replay"][field] == [r[output_field] for r in observed]
        assert len({CI.canonical_bytes(value) for value in identities}) == 4
        assert specs[0]["F"] == {"1|1|1|1|0|0": {"rat": [-1, 1]}}
        assert specs[0]["R"]["1|1|0"]["root_index"] == 2
        clean = ENV.scrub_source_blind()
        poisoned = {**clean, **{k: str(repo) for k in ENV.EXTERNAL_SOURCE_ENVIRONMENT | ENV.PRIOR_PRODUCT_ENVIRONMENT}}
        assert MATERIALIZER.generate_a1(2, environment=poisoned) == specs[1]
        assert len(MATERIALIZER.generate_a1(5)["F"]) == 633
        for field, reason in (("F", "A1 F table differs"), ("R", "A1 R table differs"),
                ("missing_F", "A1 F table differs"), ("N", "A1 fusion table differs")):
            bad = copy.deepcopy(specs[0])
            if field == "F":
                bad["F"]["1|1|1|1|0|0"] = {"rat": [1, 1]}
            elif field == "R":
                bad["R"]["1|1|0"]["root_index"] = 1
            elif field == "missing_F":
                bad["F"].clear()
            else:
                bad["N"].pop()
            rejected = formula(1, bad, root)
            error = rejected.stderr.decode()
            assert rejected.returncode != 0 and "ArgumentError" in error and reason in error, (field, error)
        # R conjugation fails the selected formula, not category existence.
        cross = CI.loads_exact_json(originals[cross_root / "crosspath_replay.json"].decode())
        assert len(cross["category_presentations"]) == 4
        cross_ids = []
        for ordinal, row in enumerate(cross["category_presentations"], 1):
            raw = originals[cross_root / row["spec"]]
            assert row["pair_ordinal"] == ordinal
            assert hashlib.sha256(raw).hexdigest() == row["spec_sha256"]
            execution = CLOSED.execute_closed_presentation(
                REFERENCE.build("a1-crosspath-%d" % ordinal, "spec@v3", raw), raw,
                "braided_fusion_category", scalar_only=True)
            assert execution.receipt["body"]["outcome"] == "PROVED"
            actual = identity(CI.loads_exact_json(raw.decode()), row["ordinary_spine_integration"])
            cross_ids.append(actual)
            assert actual["payload"]["based_ring_identity"] == identities[0]["payload"]["based_ring_identity"]
            assert (actual == identities[0]) == (ordinal == 4)
        assert len({CI.canonical_bytes(value) for value in cross_ids}) == 4
        assert cross["unique_exact_joint_f_r_match_pair_ordinal"] == 4
        assert cross["symmetry_phase"]["ordinary_spine_integration"] == family["members"][0]["ordinary_spine_integration"]
    assert all(p.read_bytes() == raw for p, raw in originals.items())
    print("A1_COMPLETE_CONTROL PASS four_full_NFR/formulas/twists/identities/L0 four_crosspath four_defects originals_unchanged=%d" % len(originals))


def main():
    parameter = METAPLECTIC.build_parameter()
    assert METAPLECTIC.validate_parameter(parameter) == parameter
    assert {name: parameter["body"][name]
            for name in ("p", "r", "kappa", "lambda")} == {
                "p": 2, "r": 1, "kappa": 1, "lambda": 1}
    assert METAPLECTIC.stratum_document()["body"]["parameter_count"] == 1
    for level in range(1, 5):
        selected = QUANTUM_GROUP.A1.build_parameter(level=level)
        assert QUANTUM_GROUP.A1.validate_parameter(selected) == selected
        assert selected["body"]["point_ordinal"] == level
    for level in (0, 5, -1, True, 1.0, "1"):
        _rejects(lambda: QUANTUM_GROUP.A1.build_parameter(level=level), "off-window A1 input")

    bad_parameter = copy.deepcopy(parameter)
    bad_parameter["body"]["p"] = 3
    bad_parameter = METAPLECTIC._document("parameter", bad_parameter["body"])
    _rejects(
        lambda: METAPLECTIC.validate_parameter(bad_parameter),
        "a parameter outside the fixed member")

    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "autotqft.search.quantum_group_test: PASS static declared-domain "
            "contracts; exact vertical UNRUN (Julia runtime unavailable)")
        return

    _a1_controls()
    construction = METAPLECTIC.construct(parameter)
    spec = construction["body"]["spec"]
    assert (len(spec["N"]), len(spec["F"]), len(spec["R"])) == (58, 725, 47)
    assert spec["F"]["phi1|phi1|phi1|phi1|1|1"] == {"rat": [1, 2]}
    assert spec["R"]["psi+|psi+|1"] == {"rat": [-1, 1]}

    bad_spec = copy.deepcopy(spec)
    bad_spec["R"]["psi+|psi+|1"] = {"rat": [1, 1]}
    # A constructor is not a verifier. The complete supplied proposal is
    # untrusted; the ordinary mathematical checker must catch this R defect.
    bad = _construct_output(METAPLECTIC, parameter, bad_spec)
    from autotqft.verification import closed_object as CLOSED
    raw = CI.canonical_bytes(bad["body"]["spec"])
    execution = CLOSED.execute_closed_presentation(
        REFERENCE.build("quantum-group-bad-R", "spec@v3", raw), raw,
        "braided_fusion_category", scalar_only=True)
    assert execution.receipt["body"]["outcome"] == "DISPROVED"
    missing = copy.deepcopy(spec)
    missing["F"].pop(next(iter(missing["F"])))
    _rejects(lambda: _construct_output(METAPLECTIC, parameter, missing), "missing admissible F")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-metaplectic-test-") as temporary:
        root = Path(temporary)
        candidate_file = _write_source(root, parameter)
        output = root / "retained"
        result = ARCHIVE.write_archive(
            candidate_file, source_root=root, output_directory=output,
            environment=os.environ.copy())
        assert EVIDENCE.reopen(output) == result
        retained = EVIDENCE.inspect_retained_result(output, result)
        assert retained["complete_spec_raw"] == CI.canonical_bytes(spec)
        assert result["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
        assert result["complete_exact_nfr_materialized"] is True
        assert result["public_durable_reopen_passed"] is True

    print(
        "autotqft.search.quantum_group_test: PASS fixed=(2,1,1,1) "
        "N/F/R=58/725/47 exact_verifier=PROVED identity=SP2 "
        "retained_reopen=true authority=false")


if __name__ == "__main__":
    main()
