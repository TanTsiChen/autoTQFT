"""Scientific-contract regressions for numerical proposal -> exact-candidate recognition.

Recognition is not a proof about the decimal source. It may only propose
unambiguous exact metadata for the Julia checker; reducible near-relations and
roundoff imaginary parts must never change the proposed algebraic object.
"""
import db_numeric_categories as DNC
import db_anyonwiki as AW
import db_crosscheck as DX
import db_roundtrip_julia as RJ
import db_verify_julia as DVJ
import gen_kac_reference as GKR
import kac_peterson as KP
import st_intake as STI

import json
import contextlib
import io
import os
import tempfile
from unittest import mock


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
                    result = DVJ.export_spec.export("FR_1_1_0_1", output, "cat_1_1_1")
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
                result = DVJ.export_spec.export("FR_1_1_0_1", output, "cat_1_1_1")
                with open(output) as handle:
                    spec = json.load(handle)
                assert not spec["F"] and not spec["R"]
                assert spec["unrecognised"] == ["F[1|1|1|1|1|1]", "R[1|1|1]"]
                assert result["unrecognised"] == 2

    # A user-requested corpus cap is a diagnostic selection and is bound into
    # a source-enumeration manifest. Export failures are retained in that
    # manifest and fail the phase closed.
    with tempfile.TemporaryDirectory() as td:
        root = os.path.join(td, "source")
        nc = os.path.join(
            root, "data", "NumericCategories", "FR_1_1_0_1")
        os.makedirs(os.path.join(root, "data", "FusionRings"))
        os.makedirs(os.path.join(nc, "cat_1"))
        os.makedirs(os.path.join(nc, "cat_2"))
        original_root = DVJ.AW.corpus_dir
        original_export = DVJ.export_spec.export
        DVJ.AW.corpus_dir = lambda: root
        try:
            def fake_export(_ring, out, cat):
                with open(out, "w") as fh:
                    json.dump({"source_cat": cat}, fh)
                return {"unrecognised": 0}

            DVJ.export_spec.export = fake_export
            batch = os.path.join(td, "batch")
            manifest = DVJ.export_phase(1, 1, batch, cap_cats=1)
            assert manifest["counts"] == {
                "rings": 1,
                "source_categorifications": 2,
                "exported": 1,
                "not_selected": 1,
                "export_errors": 0,
            }
            assert manifest["selection"]["scope_complete"] is False
            with open(os.path.join(
                    batch, "source_enumeration.json")) as fh:
                assert json.load(fh) == manifest

            def fail_export(*_args, **_kwargs):
                raise ValueError("forced export failure")

            DVJ.export_spec.export = fail_export
            failed_batch = os.path.join(td, "failed")
            try:
                DVJ.export_phase(1, 1, failed_batch)
            except RuntimeError as exc:
                assert "failed export" in str(exc)
            else:
                raise AssertionError(
                    "source export failure did not fail closed")
            with open(os.path.join(
                    failed_batch, "source_enumeration.json")) as fh:
                failed = json.load(fh)
            assert failed["counts"]["export_errors"] == 2
            assert failed["selection"]["scope_complete"] is False
        finally:
            DVJ.AW.corpus_dir = original_root
            DVJ.export_spec.export = original_export

    # Equal cardinality is insufficient: a different occurrence cannot fill
    # the selected source position. This tests the actual report consumer.
    with tempfile.TemporaryDirectory() as td:
        selected = "FR_1_1_0_1/cat_1"
        manifest = {"selection": {"scope_complete": True},
            "counts": {"exported": 1},
            "rows": [{"source_id": selected, "status": "EXPORTED"}]}
        with open(os.path.join(td, "source_enumeration.json"), "w") as handle:
            json.dump(manifest, handle)
        verdicts = os.path.join(td, "verdicts.json")
        for filename, complete in ((selected.replace("/", "__") + ".json", True),
                ("foreign.json", False)):
            with open(verdicts, "w") as handle:
                json.dump({"schema": "verdicts@v1", "results": {filename:
                    {"verdict": "UNRESOLVED", "detail": "control", "time": 0}}}, handle)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                assert DVJ.aggregate(verdicts) == {"UNRESOLVED": 1}
            assert ("full selected-source capability envelope" in output.getvalue()) == complete

    # Source parse failure and source-row recognition failure are both
    # unresolved external comparisons.  Neither may be collapsed into the
    # scientifically stronger statement that the source contains no T data.
    with tempfile.TemporaryDirectory() as td:
        fr_root = os.path.join(td, "data", "FusionRings")
        os.makedirs(fr_root)

        def make_rank_one(name, twist=None):
            ring = os.path.join(fr_root, name)
            os.makedirs(ring)
            with open(os.path.join(ring, "qdims.csv"), "w") as fh:
                fh.write("1,1\n")
            with open(os.path.join(ring, "multtab.csv"), "w") as fh:
                fh.write("1,1,1,1\n")
            if twist is not None:
                with open(os.path.join(ring, "smat_1.csv"), "w") as fh:
                    fh.write("1\n")
                with open(
                        os.path.join(ring, "twistfactors_1.csv"), "w") as fh:
                    fh.write(twist + "\n")

        make_rank_one(
            "FR_1_UNADMITTED",
            "1.414213562373095048801688724209698")
        make_rank_one("FR_1_NO_T")
        os.makedirs(os.path.join(fr_root, "FR_1_BROKEN"))

        make_rank_one("FR_1_MATCH", "0")
        make_rank_one("FR_1_MISMATCH", "0.5")
        # Exercise the actual annex comparison consumer, not the deleted
        # matcher of a disabled KB writer. These rows test comparison routing;
        # they do not assert category validity or source-error authority.
        rings = ("FR_1_UNADMITTED", "FR_1_BROKEN", "FR_1_NO_T",
                 "FR_1_MATCH", "FR_1_MISMATCH")
        verdicts = {"schema": "verdicts@v1", "results": {
            ring + "__cat_1.json": {
                "verdict": "MTC_pseudounitary", "detail": "routing control",
                "time": 0.0, "rank": 1, "pseudo_unitary": True,
                "unitarizability": "UNRESOLVED", "twist_h_exact": ["0"],
                "twist_h_by_label_exact": {"1": "0"},
                "gauss_phase_exact": "0", "central_charge_mod_8_exact": "0",
            } for ring in rings}}
        verdicts["results"]["complete-category.json"] = dict(
            verdicts["results"]["FR_1_MATCH__cat_1.json"])
        verdicts["results"]["FR_1_MATCH__cat_legacy.json"] = {
            "verdict": "UMTC", "detail": "twist_h=[0.0]", "time": 0.0,
            "twist_h": [0.0]}
        verdict_path = os.path.join(td, "verdicts.json")
        with open(verdict_path, "w", encoding="utf-8") as target:
            json.dump(verdicts, target)
        compared = RJ.roundtrip(verdict_path, td)
        assert set(compared) == set(verdicts["results"])
        assert [compared[ring + "__cat_1.json"]["grade"] for ring in rings] == [
            RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED,
            RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED,
            RJ.VERIFIED_NO_EXTERNAL_TWIST_DATA,
            RJ.EXTERNAL_TWIST_CANDIDATE_MATCH,
            RJ.EXTERNAL_TWIST_CANDIDATE_MISMATCH,
        ]
        # Every valid classifier row survives. A non-source key cannot turn
        # into a missing occurrence, nor can a historical numeric display
        # acquire current exact modular comparison authority.
        assert compared["complete-category.json"]["grade"] == RJ.EXTERNAL_SOURCE_OCCURRENCE_UNRESOLVED
        assert compared["complete-category.json"]["classifier"] == "MTC_pseudounitary"
        assert compared["complete-category.json"]["twist_h_exact"] == ["0"]
        assert compared["FR_1_MATCH__cat_legacy.json"]["grade"] == "LEGACY_CLASSIFICATION_REVERIFY"
        report_path = os.path.join(td, "comparison.json")
        RJ.write_report(compared, report_path)
        with open(report_path, "rb") as handle:
            original_report = handle.read()
        assert json.loads(original_report)["results"] == compared
        alias = os.path.join(td, "comparison-link.json")
        os.symlink(report_path, alias)
        for existing in (report_path, alias):
            try:
                RJ.write_report({}, existing)
            except FileExistsError:
                pass
            else:
                raise AssertionError("completed comparison report was overwritten")
        with open(report_path, "rb") as handle:
            assert handle.read() == original_report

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

        validation_out = os.path.join(td, "st_validation.json")
        st_doc = STI.validate_aw(root=td, out=validation_out)
        assert st_doc["summary"] == {
            "source_rings": 3,
            "rings_without_s": 1,
            "s_blocks": 2,
            "exact_N_reproduction": 1,
            "rejected": 0,
            "mismatched": 1,
            "parse_errors": 1,
        }
        assert st_doc["source_projection_complete"] is False
        assert st_doc["scientific_pass"] is False
        assert st_doc["ok_blocks"] == [{
            "ring": "FR_1_1_0_1", "smatrix_block": 1}]
        with open(validation_out) as fh:
            assert json.load(fh) == st_doc

        crosscheck = DX.run_corpus(td)
        assert crosscheck["source_records"] == 3
        assert len(crosscheck["reports"]) == 2
        assert len(crosscheck["parse_errors"]) == 1
        assert not crosscheck["source_projection_complete"]
        assert not crosscheck["scientific_pass"]

        empty_root = os.path.join(td, "empty")
        os.makedirs(os.path.join(empty_root, "data", "FusionRings"))
        empty_st = STI.validate_aw(
            root=empty_root,
            out=os.path.join(td, "empty_st_validation.json"))
        assert not empty_st["source_projection_complete"]
        assert not empty_st["scientific_pass"]
        empty_crosscheck = DX.run_corpus(empty_root)
        assert empty_crosscheck["source_records"] == 0
        assert not empty_crosscheck["source_projection_complete"]
        assert not empty_crosscheck["scientific_pass"]

    # A nonfinite source or arithmetic overflow must keep its intake slot as a
    # typed nonresult, not crash the entire external-source projection.
    assert STI.verlinde_N([[1.0]]) == ({(0, 0, 0): 1}, 0)
    assert STI.verlinde_N([[1.0]], tol=0) == ({(0, 0, 0): 1}, 0)
    for bad_s in ([[float("nan")]], [[float("inf")]], [[1e308]],
                  [[0.5, 0.5], [0.5, complex(0, float("nan"))]]):
        result = STI.verlinde_N(bad_s)
        assert result[0] is None and "nonfinite" in result[1], result
    for bad_tol in (True, -1, float("nan"), float("inf"), "1e-6"):
        assert STI.verlinde_N([[1.0]], bad_tol)[0] is None
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "refused.json")
        assert STI.emit([[1e308]], out)["status"] == "INTAKE_REJECTED"
        assert os.listdir(td) == []

    # Declared numerical tolerances are absolute; NumPy's default relative
    # tolerance must not admit a residual thousands of times larger. Undefined
    # Verlinde division is a failed numerical check, never a NaN comparison pass.
    trivial = {"id": "trivial", "rank": 1, "dims": [1], "fpdim": 1,
        "dual": [0], "N": {(0, 0, 0): 1}, "twist_blocks": []}
    good = DX.selfcheck(dict(trivial, smatrices=[[[1.0]]]))
    assert good["ok"]
    perturbed = DX.selfcheck(dict(trivial, smatrices=[[[1.000002]]]))
    checks = {row["check"]: row["ok"] for row in perturbed["checks"]}
    assert not checks["S[0] unitary"] and not checks["S[0] S^2=C"]
    assert not checks["S[0] S_1i=d_i/D"]
    assert not DX.selfcheck(dict(trivial, smatrices=[[[1.0000002]]]))["ok"]
    for bad in (0.0, float("nan"), float("inf"), 1e308):
        with DX.np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            rejected = DX.selfcheck(dict(trivial, smatrices=[[[bad]]]))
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
        checked = DX.selfcheck(dict(modular, twist_blocks=[[[0, twist]]]))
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

    kac_derived = GKR._build_validation_derived(kac_source)
    assert kac_derived["schema"] == "KacValidationDerived@v1"
    assert kac_derived["artifact_layer"] == "validation_derived"
    assert len(kac_derived["entries"]) == 2
    assert [entry["source_record_id"] for entry in kac_derived["entries"]] == [
        "KAC:parameterized-nonproduction-query:A:1:1",
        "KAC:parameterized-nonproduction-query:A:1:2",
    ]
    assert kac_derived["twist_fingerprint_coincidences"][0][
        "source_record_ids"] == [
            "KAC:parameterized-nonproduction-query:A:1:1",
            "KAC:parameterized-nonproduction-query:A:1:2",
        ]
    compatible_decimal = GKR._printed_decimal_comparison(
        "13.090909090909092", GKR.Fraction(144, 11))
    assert compatible_decimal["status"] == (
        "SOURCE_DECIMAL_NUMERICALLY_COMPATIBLE")
    assert "error verdict" in compatible_decimal["claim_scope"]
    incompatible_decimal = GKR._printed_decimal_comparison(
        "13.3", GKR.Fraction(144, 11))
    assert incompatible_decimal["status"] == (
        "SOURCE_DERIVED_DISAGREEMENT_REQUIRES_REVIEW")

    leaked_source = json.loads(json.dumps(kac_source))
    leaked_source["records"][0]["central_charge_exact"] = "1"
    try:
        GKR._validate_source_capture(leaked_source)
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
    incomplete_derived = GKR._build_validation_derived(incomplete_source)
    assert incomplete_derived["entries"] == []
    assert incomplete_derived["unresolved_source_records"] == [{
        "source_record_id":
            "KAC:parameterized-nonproduction-query:A:1:1",
        "status": "SOURCE_METADATA_UNRESOLVED",
        "field_states": {
            "header": GKR.KAC.SOURCE_CALL_FAILED,
            "display": GKR.KAC.SOURCE_CALL_FAILED,
            "central_charge": GKR.KAC.SOURCE_CALL_FAILED,
        },
    }]

    historical_kac = {
        "schema": "KacReference@v0",
        "entries": [{
            "wzw": ["A", 1, 2],
            "central_charge": 1.5,
        }],
    }
    legacy_audit = GKR._audit_legacy_v0_document(historical_kac)
    assert legacy_audit["historical_artifact_class"] == (
        "MIXED_LAYER_NOT_SOURCE_CAPTURE")
    assert legacy_audit["mutation_performed"] is False
    assert legacy_audit["all_affine_formula_checks_agree"] is True
    assert historical_kac["entries"][0]["central_charge"] == 1.5
    wrong_kac = json.loads(json.dumps(historical_kac))
    wrong_kac["entries"][0]["central_charge"] = 1.6
    wrong_audit = GKR._audit_legacy_v0_document(wrong_kac)
    assert wrong_audit["all_affine_formula_checks_agree"] is False
    wrong_exact_kac = json.loads(json.dumps(historical_kac))
    wrong_exact_kac["entries"][0]["central_charge"] = "15000000001/10000000000"
    wrong_exact_audit = GKR._audit_legacy_v0_document(wrong_exact_kac)
    assert wrong_exact_audit["all_affine_formula_checks_agree"] is False

    with mock.patch.object(
            GKR.KAC, "available",
            side_effect=AssertionError("--help invoked Kac")):
        try:
            GKR.main(["--help"])
        except SystemExit as exc:
            assert exc.code == 0
        else:
            raise AssertionError("Kac writer --help did not terminate")
    # The second currently known external multiplicity row, GH:5fieldsx, is
    # independently reconstructed as the neutral rank-5 factor of A2 level 4.
    # Together with (G2)_3 it supplies provisional evidence for max N=2 in the
    # accepted rank<=6 external-reproduction policy. It neither freezes that cap
    # before the lossless pinned-source census nor makes it a permanent boundary.
    old_gh_dir = os.environ.pop("GANNONHOEHN_DIR", None)
    try:
        a2_factor = KP.a2_level4_factor_document()
        try:
            KP.main([])
        except RuntimeError as exc:
            assert "refusing fixture write" in str(exc)
        else:
            raise AssertionError(
                "Kac-Peterson fixture writer admitted unpinned source ids")
    finally:
        if old_gh_dir is not None:
            os.environ["GANNONHOEHN_DIR"] = old_gh_dir
    with open(os.path.join(
            os.path.dirname(__file__), "fixtures",
            "a2_level4_factor_mult.json")) as fh:
        assert a2_factor == json.load(fh)
    assert a2_factor["determination"]["max_multiplicity"] == 2
    assert a2_factor["object"]["id_status"] == (
        "CANDIDATE_PENDING_PINNED_SOURCE_CROSSCHECK")
    assert a2_factor["determination"]["multiplicity_triples"] == [
        [[1, 1], [1, 1], [1, 1], 2]]

    print("recognition_semantics_test: all exact-candidate proposal assertions pass")


if __name__ == "__main__":
    main()
