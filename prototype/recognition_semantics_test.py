"""Scientific-contract regressions for numerical proposal -> exact-candidate recognition.

Recognition is not a proof about the decimal source. It may only propose
unambiguous exact metadata for the Julia checker; reducible near-relations and
roundoff imaginary parts must never change the proposed algebraic object.
"""
import db_numeric_categories as DNC
import db_anyonwiki as AW
import export_spec
import gen_kac_reference as GKR
import kac_peterson as KP

import json
import contextlib
import io
import os
from pathlib import Path
import tempfile
from unittest import TestCase, mock


def check_output_ownership(kac_source):
    """New observations/proposals cannot overwrite source or prior results."""
    check = TestCase()
    with tempfile.TemporaryDirectory(prefix="source-output-") as temporary:
        root = Path(temporary)
        retained = root / "retained.json"
        retained.write_bytes(b"original source or proposal")
        guarded = root / "prototype/fixtures"
        guarded.mkdir(parents=True)
        with mock.patch.object(export_spec, "_REPO", str(root)), \
             mock.patch.object(AW, "corpus_dir", side_effect=AssertionError("invalid output read source")):
            for category in (None, "cat_1"):
                with check.assertRaises(FileExistsError):
                    export_spec.export("ring", retained, category)
                with check.assertRaises(ValueError):
                    export_spec.export("ring", guarded / "new.json", category)
        assert retained.read_bytes() == b"original source or proposal"

        # The N-only branch uses the same single checked writer as recognized
        # F/R, preserving its incomplete-data and multiplicity declarations.
        parsed = {"rank": 1, "N": {(0, 0, 0): 1}}
        output = root / "n-only.json"
        with mock.patch.object(AW, "corpus_dir", return_value=str(root)), \
             mock.patch.object(AW, "parse_ring", return_value=parsed):
            result = export_spec.export("ring", output)
        spec = json.loads(output.read_bytes())
        assert result == {"ring": "ring", "cat": None, "nF": 0, "nR": 0,
                          "unrecognised": 0, "multiplicity_free": True, "lane": "N_ONLY"}
        assert spec["N"] == [["1", "1", "1", 1]] and not spec["F"] and not spec["R"]

        with mock.patch.object(GKR, "_REPO", str(root)), \
             mock.patch.object(GKR, "SOURCE_CAPTURE_PATH", None), \
             mock.patch.object(GKR.KAC, "_runnable", return_value=True) as runnable, \
             mock.patch.object(GKR, "_build_source_capture", return_value=kac_source) as capture, \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for action in ("--write-source-v1", "--check-source-v1"):
                with check.assertRaises(SystemExit) as missing:
                    GKR.main([action])
                assert missing.exception.code == 2
            with check.assertRaises(FileExistsError):
                GKR.main(["--write-source-v1", "--output", str(retained)])
            with check.assertRaises(ValueError):
                GKR.main(["--write-source-v1", "--output", str(guarded / "new.json")])
            runnable.assert_not_called()
            capture.assert_not_called()

            output = root / "capture/new.json"
            assert GKR.main(["--write-source-v1", "--output", str(output)]) == 0
            original = output.read_bytes()
            assert json.loads(original) == kac_source
            GKR.validate_source_capture(json.loads(original))
            with check.assertRaises(FileExistsError):
                GKR.main(["--write-source-v1", "--output", str(output)])
            assert capture.call_count == 1
            with mock.patch.object(GKR, "SOURCE_CAPTURE_PATH", str(output)):
                assert GKR.main(["--check-source-v1"]) == 0
            assert GKR.main(["--dry-run-source-v1"]) == 0
            assert output.read_bytes() == original
            configured = root / "configured.json"
            with mock.patch.object(GKR, "SOURCE_CAPTURE_PATH", str(configured)):
                assert GKR.main(["--write-source-v1"]) == 0
            assert configured.read_bytes() == original
            failed = root / "failed.json"
            capture.side_effect = RuntimeError("source capture failed")
            with check.assertRaises(RuntimeError):
                GKR.main(["--write-source-v1", "--output", str(failed)])
            assert not failed.exists()
        assert retained.read_bytes() == b"original source or proposal"


def main():
    # This is the exact near-real value emitted by the Rep(A4) multiplicity
    # control. The old M*Im encoding missed x^2-3 and returned a reducible
    # polynomial with a rational root only 2e-16 from sqrt(3).
    rec = DNC.recognize_minpoly_hp(
        "1.732050807568877293527446341505872366942805253810380628",
        "5.088905902057578265324352128497436356533227224463096181e-62")
    assert rec["coeffs"] == [-3, 0, 1], rec

    bad_multiple = [569251878, -328657725, -189750626, 109552575]
    old_dps = DNC.mpmath.mp.dps
    try:
        DNC.mpmath.mp.dps = 100
        z = DNC.mpmath.sqrt(3)
        factor = DNC._unique_irreducible_factor_near(
            bad_multiple, z, DNC.mpmath.mpf(10) ** -50)
        assert factor == [-3, 0, 1], factor
    finally:
        DNC.mpmath.mp.dps = old_dps

    rec_i = DNC.recognize_minpoly_hp("0", "1")
    assert rec_i["coeffs"] == [1, 0, 1], rec_i

    # The AnyonWiki twist parser must preserve source-token precision and must
    # admit only a unique bounded rational candidate.  The old 1e-9/den<=1e5
    # gate admitted essentially arbitrary reals by generic rational
    # approximation and first discarded the source digits through float().
    assert AW._rational_candidate("0.3333333333333333333333333333333333") == AW.sympy.Rational(1, 3)
    try:
        AW._rational_candidate("1.414213562373095048801688724209698")
    except ValueError:
        pass
    else:
        raise AssertionError("an irrational-looking token crossed the bounded rational-candidate gate")

    # Recognition failure is row-local.  It must preserve the raw source-row
    # cardinality and position instead of making the whole ring disappear.
    raw = [
        ["0", "0.3333333333333333333333333333333333"],
        ["0", "1.414213562373095048801688724209698"],
    ]
    candidates, errors = AW._candidate_block(raw, block_index=7, rank=2)
    assert len(candidates) == len(raw)
    assert candidates[0] == [AW.sympy.Rational(0), AW.sympy.Rational(1, 3)]
    assert candidates[1] is None
    assert len(errors) == 1
    assert errors[0]["block"] == 7 and errors[0]["row"] == 2
    assert errors[0]["source_h_tokens"] == raw[1]

    # The ring parser accounts for every structural and modular source row,
    # preserves S/qdims tokens, and rejects duplicate coefficients or unpaired
    # S/T blocks instead of overwriting/ignoring them.
    with tempfile.TemporaryDirectory() as td:
        ring = os.path.join(td, "FR_1_1_0_1")
        os.makedirs(ring)

        def put(name, body):
            with open(os.path.join(ring, name), "w") as fh:
                fh.write(body)

        put("qdims.csv", "1,1\n")
        put("multtab.csv", "1,1,1,1\n")
        put("smat_1.csv", "1\n")
        put("twistfactors_1.csv", "0\n")
        parsed = AW.parse_ring(ring)
        assert parsed["qdim_tokens"] == ["1"]
        assert parsed["fpdim_token"] == "1"
        assert parsed["smatrix_token_blocks"] == [[["1"]]]
        assert parsed["twist_token_blocks"] == [[["0"]]]

        put("multtab.csv", "1,1,1,1\n1,1,1,1\n")
        try:
            AW.parse_ring(ring)
        except ValueError as exc:
            assert "duplicate multtab coefficient" in str(exc)
        else:
            raise AssertionError(
                "duplicate multtab coefficient was overwritten")
        put("multtab.csv", "1,1,1,1\n")

        put("twistfactors_2.csv", "0\n")
        try:
            AW.parse_ring(ring)
        except ValueError as exc:
            assert "S/twist block ids differ" in str(exc)
        else:
            raise AssertionError(
                "unpaired twist block was silently ignored")

    # The current exact-candidate exporter retains malformed and duplicate
    # source rows, not just the retired lower-precision presentation parser.
    # A later repeated row may never restore a previously ambiguous entry.
    with tempfile.TemporaryDirectory() as td:
        ring = os.path.join(td, "data", "NumericCategories", "FR_1_1_0_1")
        cat = os.path.join(ring, "cat_1_1_1")
        os.makedirs(cat)
        with open(os.path.join(
                ring, "FR_1_1_0_1_structconst.txt"), "w") as fh:
            fh.write("1 1 1\n")
        filenames = {"F": "1_1_1_pentsol.txt", "R": "1_1_1_hexsol.txt"}
        valid_rows = {"F": "1 1 1 1 1 1 1 0\n", "R": "1 1 1 1 0\n"}
        with mock.patch.object(AW, "corpus_dir", return_value=td):
            for field in ("F", "R"):
                for kind in ("malformed", "duplicate", "repeated"):
                    for layer, filename in filenames.items():
                        text = valid_rows[layer]
                        if layer == field:
                            text = ("1 1\n" if kind == "malformed" else
                                    text * (2 if kind == "duplicate" else 3))
                        with open(os.path.join(cat, filename), "w") as handle:
                            handle.write(text)
                    output = os.path.join(td, field + "-" + kind + ".json")
                    result = export_spec.export("FR_1_1_0_1", output, "cat_1_1_1")
                    with open(output) as handle:
                        spec = json.load(handle)
                    prefix = ("MALFORMED_" + field + "_ROW" if kind == "malformed"
                              else "DUPLICATE_OR_MATRIX_" + field)
                    assert any(value.startswith(prefix) for value in spec["unrecognised"])
                    assert not spec[field] and result["unrecognised"] > 0
                    if kind != "malformed":
                        assert spec["multiplicity_free"] is False
            for layer, filename in filenames.items():
                with open(os.path.join(cat, filename), "w") as handle:
                    handle.write(valid_rows[layer])
            with mock.patch.object(DNC, "recognize_minpoly_hp", return_value=None):
                output = os.path.join(td, "unrecognised.json")
                result = export_spec.export("FR_1_1_0_1", output, "cat_1_1_1")
                with open(output) as handle:
                    spec = json.load(handle)
                assert not spec["F"] and not spec["R"]
                assert spec["unrecognised"] == ["F[1|1|1|1|1|1]", "R[1|1|1]"]
                assert result["unrecognised"] == 2
                original = Path(output).read_bytes()
                with TestCase().assertRaises(FileExistsError):
                    export_spec.export("FR_1_1_0_1", output, "cat_1_1_1")
                assert Path(output).read_bytes() == original

    # Corpus-wide S/T calibration accounts for every source ring and checks
    # every S block, not merely the first block of each successfully parsed
    # ring. Source parse errors and a later-block mismatch both fail closed.
    with tempfile.TemporaryDirectory() as td:
        fr_root = os.path.join(td, "data", "FusionRings")
        os.makedirs(fr_root)

        def make_s_ring(name, smatrices):
            ring = os.path.join(fr_root, name)
            os.makedirs(ring)
            with open(os.path.join(ring, "qdims.csv"), "w") as fh:
                fh.write("1,1\n")
            with open(os.path.join(ring, "multtab.csv"), "w") as fh:
                fh.write("1,1,1,1\n")
            for block_id, sval in enumerate(smatrices, 1):
                with open(os.path.join(
                        ring, "smat_%d.csv" % block_id), "w") as fh:
                    fh.write("%s\n" % sval)
                with open(os.path.join(
                        ring, "twistfactors_%d.csv" % block_id), "w") as fh:
                    fh.write("0\n")

        make_s_ring("FR_1_1_0_1", ["1", "2"])
        make_s_ring("FR_1_2_0_1", [])
        os.makedirs(os.path.join(fr_root, "FR_1_3_0_1"))

        crosscheck = DNC.run_corpus(td)
        assert crosscheck["source_records"] == 3
        assert len(crosscheck["reports"]) == 2
        assert len(crosscheck["parse_errors"]) == 1
        assert not crosscheck["source_projection_complete"]
        assert not crosscheck["scientific_pass"]

        by_id = {row["id"]: row for row in crosscheck["reports"]}
        s_checks = [row["ok"] for row in by_id["FR_1_1_0_1"]["checks"]
                    if row["check"].endswith("Verlinde reproduces N")]
        assert s_checks == [True, False]
        assert by_id["FR_1_2_0_1"]["ok"]
        assert not any(row["check"].startswith("S[")
                       for row in by_id["FR_1_2_0_1"]["checks"])

        # Execution failures retain the source slot and all other reports.
        original_check = DNC.selfcheck

        def fail_one(record):
            if record["id"] == "FR_1_1_0_1":
                raise ValueError("injected numerical diagnostic failure")
            return original_check(record)

        with mock.patch.object(DNC, "selfcheck", side_effect=fail_one):
            failed = DNC.run_corpus(td)
        assert failed["source_records"] == 3
        assert [row["id"] for row in failed["reports"]] == ["FR_1_2_0_1"]
        assert len(failed["parse_errors"]) == len(failed["check_errors"]) == 1
        assert failed["check_errors"][0]["id"] == "FR_1_1_0_1"
        assert not failed["source_projection_complete"]
        assert not failed["scientific_pass"]

        empty_root = os.path.join(td, "empty")
        os.makedirs(os.path.join(empty_root, "data", "FusionRings"))
        empty_crosscheck = DNC.run_corpus(empty_root)
        assert empty_crosscheck["source_records"] == 0
        assert not empty_crosscheck["source_projection_complete"]
        assert not empty_crosscheck["scientific_pass"]

    # A nonfinite source or arithmetic overflow must keep its intake slot as a
    # typed nonresult, not crash the entire external-source projection.
    assert DNC.verlinde_N([[1.0]]) == ({(0, 0, 0): 1}, 0)
    assert DNC.verlinde_N([[1.0]], tol=0) == ({(0, 0, 0): 1}, 0)
    for bad_s in ([[float("nan")]], [[float("inf")]], [[1e308]],
                  [[0.5, 0.5], [0.5, complex(0, float("nan"))]]):
        result = DNC.verlinde_N(bad_s)
        assert result[0] is None and "nonfinite" in result[1], result
    for bad_tol in (True, -1, float("nan"), float("inf"), "1e-6"):
        assert DNC.verlinde_N([[1.0]], bad_tol)[0] is None

    # Declared numerical tolerances are absolute; NumPy's default relative
    # tolerance must not admit a residual thousands of times larger. Undefined
    # Verlinde division is a failed numerical check, never a NaN comparison pass.
    trivial = {"id": "trivial", "rank": 1, "dims": [1], "fpdim": 1,
        "dual": [0], "N": {(0, 0, 0): 1}, "twist_blocks": []}
    good = DNC.selfcheck(dict(trivial, smatrices=[[[1.0]]]))
    assert good["ok"]
    perturbed = DNC.selfcheck(dict(trivial, smatrices=[[[1.000002]]]))
    checks = {row["check"]: row["ok"] for row in perturbed["checks"]}
    assert not checks["S[0] unitary"] and not checks["S[0] S^2=C"]
    assert not checks["S[0] S_1i=d_i/D"]
    assert not DNC.selfcheck(dict(trivial, smatrices=[[[1.0000002]]]))["ok"]
    for bad in (0.0, float("nan"), float("inf"), 1e308):
        with DNC.np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            rejected = DNC.selfcheck(dict(trivial, smatrices=[[[bad]]]))
        assert not rejected["ok"]
        assert not next(row["ok"] for row in rejected["checks"]
            if row["check"] == "S[0] Verlinde reproduces N")

    # Equal ratios on supp(S^2) do not prove the whole modular relation.
    # For this exact S and T=diag(1,-1), S^2=I but (ST)^3 has nonzero
    # off-diagonals despite equal diagonal entries. Both semion twists pass.
    S = AW.sympy.Matrix([[1, 1], [1, -1]]) / AW.sympy.sqrt(2)
    assert S*S == AW.sympy.eye(2)
    false_cube = (S * AW.sympy.diag(1, -1)) ** 3
    assert false_cube[0, 0] == false_cube[1, 1] and false_cube[0, 1] != 0
    modular = dict(id="complete-modular-relation", rank=2, dims=[1, 1], fpdim=2,
        dual=[0, 1], N={(a, b, a ^ b): 1 for a in range(2) for b in range(2)},
        smatrices=[[[complex(x) for x in row] for row in S.tolist()]])
    for twist, valid in ((AW.sympy.Rational(1, 2), False),
                         (AW.sympy.Rational(1, 4), True),
                         (AW.sympy.Rational(3, 4), True)):
        checked = DNC.selfcheck(dict(modular, twist_blocks=[[[0, twist]]]))
        relation = next(row for row in checked["checks"]
                        if row["check"] == "S[0] (ST)^3 scalar*S^2")
        assert relation["ok"] is valid
        if valid:
            assert checked["ok"]

    # A T fingerprint is not an object-identity key. Kac source capture retains
    # every query point and only what the source printed. Exact c/T and
    # fingerprint coincidences appear only in the separately linked
    # validation-derived artifact.
    def two_coincident_kac_rows(_kind, _rank, level, include_full_data):
        c_token = (
            "1.000000000000000"
            if level == 1 else "1.500000000000000")
        transcript = (
            "Algebra A 1 %d\r\n"
            "CFT A1 level %d; 2 primaries (2 simple currents)\r\n"
            "> Display\r\n"
            " L.  Grnd.  Weights     Wts. \r\n"
            "  0  (0,1)  0.0000000   0    \r\n"
            "  1  (1,0)  0.2500000   1/4  \r\n" %
            (level, level))
        if include_full_data:
            transcript += (
                "> S\r\n"
                "S(0,0) =      0.70710678 \r\n"
                "S(0,1) =      0.70710678 \r\n"
                "S(1,1) =     -0.70710678 \r\n"
                "> Fusion\r\n"
                "(0) x (0) =  (0) \r\n"
                "(0) x (1) =  (1) \r\n"
                "(1) x (1) =  (0) \r\n")
        transcript += (
            "> Browse Central charge\r\n"
            "Central charge              %s\r\n"
            "> Quit\r\n" % c_token)
        return GKR.KAC.parse_source_output(
            transcript, include_full_data=include_full_data)

    kac_source = GKR._build_source_capture(
        capture=two_coincident_kac_rows,
        types_ranks={"A": [1]}, levels=[1, 2], max_primaries=9)
    assert kac_source["schema"] == "KacSourceCapture@v1"
    assert kac_source["artifact_layer"] == "external_source_capture"
    assert len(kac_source["records"]) == 2
    assert kac_source["capture_summary"]["record_status_counts"] == {
        "SOURCE_CAPTURE_COMPLETE": 2}
    assert kac_source["query_contract"] == {
        "capability_boundary": False,
        "id": "parameterized-nonproduction-query",
        "manifest_sha256": None,
        "path": None,
        "schema": "kac-query-manifest@v1",
        "source_membership_boundary": False,
    }
    source_blob = json.dumps(kac_source)
    assert "central_charge_exact" not in source_blob
    assert "quantum_dimensions_from_printed_s" not in source_blob

    # Coincident source tokens retain distinct query occurrences; a former
    # twist-fingerprint cache was never category identity.
    assert [record["source_record_id"] for record in kac_source["records"]] == [
        "KAC:parameterized-nonproduction-query:A:1:1",
        "KAC:parameterized-nonproduction-query:A:1:2",
    ]
    check_output_ownership(kac_source)

    leaked_source = json.loads(json.dumps(kac_source))
    leaked_source["records"][0]["central_charge_exact"] = "1"
    try:
        GKR.validate_source_capture(leaked_source)
    except ValueError as exc:
        assert "leaked" in str(exc)
    else:
        raise AssertionError(
            "validation-derived exact value was admitted as a source field")
    assert GKR.QUERY_MANIFEST["capability_boundary"] is False
    assert GKR.QUERY_MANIFEST["schema"] == "kac-query-manifest@v2"
    assert len(GKR.QUERY_POINTS) == 426
    assert len(GKR.QUERY_POINTS) == len(set(GKR.QUERY_POINTS))
    assert list(GKR.QUERY_POINTS) == sorted(GKR.QUERY_POINTS)

    def incomplete_kac_row(_kind, _rank, _level, _include_full_data):
        return GKR.KAC.parse_source_output(
            None, include_full_data=False)

    # The closed manifest compiler is not needed to consume every retained
    # query. Failure accounting must still keep the whole declared denominator.
    full_failed_query = GKR._build_source_capture(capture=incomplete_kac_row)
    assert len(full_failed_query["records"]) == len(GKR.QUERY_POINTS)
    assert full_failed_query["capture_summary"]["capture_terminal"] is False
    assert full_failed_query["capture_summary"]["query_projection_complete"] is True
    assert all(row["record_status"] == GKR.KAC.SOURCE_CALL_FAILED
               for row in full_failed_query["records"])
    assert full_failed_query["query_contract"]["manifest_sha256"] == (
        GKR._sha_file(GKR.QUERY_MANIFEST_PATH))

    incomplete_source = GKR._build_source_capture(
        capture=incomplete_kac_row,
        types_ranks={"A": [1]}, levels=[1], max_primaries=9)
    assert incomplete_source["capture_summary"][
        "query_projection_complete"] is True
    assert incomplete_source["capture_summary"]["capture_terminal"] is False
    assert incomplete_source["records"][0]["record_status"] == (
        GKR.KAC.SOURCE_CALL_FAILED)
    with mock.patch.object(
            GKR.KAC, "available",
            side_effect=AssertionError("--help invoked Kac")):
        try:
            GKR.main(["--help"])
        except SystemExit as exc:
            assert exc.code == 0
        else:
            raise AssertionError("Kac writer --help did not terminate")
    # Retain both independent Weyl-sum/Verlinde controls, not the retired
    # fixture writer's source-identity labels. Numerical recognition supplies
    # neither exact category data nor a universal multiplicity ceiling.
    for fixture, calculate in (
            ("kac_peterson_mult.json", lambda: KP.g2_modular_data(3)),
            ("a2_level4_factor_mult.json", KP.a2_level4_factor_modular_data)):
        with open(os.path.join(os.path.dirname(__file__), "fixtures", fixture)) as fh:
            recorded = json.load(fh)
        weights, twists, matrix, unitarity_error = calculate()
        tensor, integer_error = KP.verlinde(matrix)
        assert [list(w) for w in weights] == recorded["weights"]
        assert [str(t) for t in twists] == recorded["twists"]
        assert len(tensor) == recorded["determination"]["nonzero_N"]
        assert max(tensor.values()) == recorded["determination"]["max_multiplicity"] == 2
        assert sorted(
            [list(weights[a]), list(weights[b]), list(weights[c]), n]
            for (a, b, c), n in tensor.items() if n > 1
        ) == recorded["determination"]["multiplicity_triples"]
        assert unitarity_error < KP.TOL and integer_error < KP.TOL
        corrupted = [list(row) for row in matrix]
        corrupted[0][0] += KP.mp.mpf("0.1")
        try:
            KP.verlinde(corrupted)
        except AssertionError:
            pass
        else:
            raise AssertionError("nonintegral Verlinde proposal was admitted")

    print("recognition_semantics_test: all exact-candidate proposal assertions pass")


if __name__ == "__main__":
    main()
