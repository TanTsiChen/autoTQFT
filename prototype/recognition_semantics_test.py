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
import gen_sources_manifest as GSM
import kac_peterson as KP
import kb_ingest as KI
import st_intake as STI
import verified_local_db as VLD
import verify_db_roundtrip as RT

import json
import os
import tempfile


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

    # Numeric-category parsers retain malformed and duplicate/matrix rows as
    # explicit incomplete-input evidence. They never let dict overwrite choose
    # one displayed scalar and continue as a complete category.
    with tempfile.TemporaryDirectory() as td:
        ring = os.path.join(td, "FR_1_1_0_1")
        cat = os.path.join(ring, "cat_1_1_1")
        os.makedirs(cat)
        with open(os.path.join(
                ring, "FR_1_1_0_1_structconst.txt"), "w") as fh:
            fh.write("1 1 1\n")
        pent = os.path.join(cat, "1_1_1_pentsol.txt")
        with open(pent, "w") as fh:
            fh.write("1 1\n")
        _spec, unrec = DNC.parse_category(ring, cat)
        assert any(x.startswith("MALFORMED_F_ROW") for x in unrec)

        with open(pent, "w") as fh:
            fh.write("1 1 1 1 1 1 1 0\n")
            fh.write("1 1 1 1 1 1 1 0\n")
        spec, unrec = DNC.parse_category(ring, cat)
        assert any(
            x.startswith("DUPLICATE_OR_MATRIX_F") for x in unrec)
        assert "1|1|1|1|1|1" not in spec["f_symbols"]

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

    selected, complete = RT._select_categories(["a", "b", "c"], 2)
    assert selected == ["a", "b"] and complete is False
    selected, complete = RT._select_categories(["a", "b"], 0)
    assert selected == ["a", "b"] and complete is True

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

        old_aw_dir = os.environ.get("ANYONWIKI_DIR")
        os.environ["ANYONWIKI_DIR"] = td
        try:
            matcher = KI._make_twist_matcher()
            assert matcher is not None
            assert matcher(
                "FR_1_UNADMITTED", tw_exact=["0"]
            ) == RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
            assert matcher(
                "FR_1_BROKEN", tw_exact=["0"]
            ) == RJ.EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
            assert matcher(
                "FR_1_NO_T", tw_exact=["0"]
            ) == RJ.VERIFIED_NO_EXTERNAL_TWIST_DATA
        finally:
            if old_aw_dir is None:
                os.environ.pop("ANYONWIKI_DIR", None)
            else:
                os.environ["ANYONWIKI_DIR"] = old_aw_dir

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

    # A T fingerprint is not an object-identity key. The finite Kac sweep must
    # retain every source-local WZW object and only annotate signature
    # collisions. Any unparseable sweep point prevents artifact production.
    def two_coincident_kac_rows(_t, _r, level):
        c = 1.0 if level == 1 else 1.5
        return c, [GKR.sympy.Rational(0), GKR.sympy.Rational(1, 4)], [1.0, 1.0]

    kac_doc = GKR._build_reference(
        modular_data=two_coincident_kac_rows,
        types_ranks={"A": [1]}, levels=[1, 2], max_primaries=9)
    assert len(kac_doc["source_enumeration"]) == 2
    assert len(kac_doc["entries"]) == 2
    assert [entry["source_id"] for entry in kac_doc["entries"]] == [
        "KAC:SU(2)_1", "KAC:SU(2)_2"]
    assert kac_doc["sweep"]["counts"] == {"ADMITTED": 2}
    assert kac_doc["twist_fingerprint_coincidences"][0][
        "source_ids"] == ["KAC:SU(2)_1", "KAC:SU(2)_2"]

    def incomplete_kac_row(_t, _r, _level):
        return None, None, None

    try:
        GKR._build_reference(
            modular_data=incomplete_kac_row,
            types_ranks={"A": [1]}, levels=[1], max_primaries=9)
    except RuntimeError as exc:
        assert "artifact not written" in str(exc)
    else:
        raise AssertionError("incomplete Kac sweep was admitted")

    historical_kac = {
        "schema": "KacReference@v0",
        "entries": [{
            "wzw": ["A", 1, 2],
            "central_charge": 1.5,
        }],
    }
    upgraded_kac = GKR._upgrade_v0_document(historical_kac)
    assert upgraded_kac["entries"][0]["central_charge"] == "3/2"
    assert historical_kac["entries"][0]["central_charge"] == 1.5
    wrong_kac = json.loads(json.dumps(historical_kac))
    wrong_kac["entries"][0]["central_charge"] = 1.6
    try:
        GKR._upgrade_v0_document(wrong_kac)
    except ValueError as exc:
        assert "disagrees" in str(exc)
    else:
        raise AssertionError("incorrect historical central charge was upgraded")
    wrong_exact_kac = json.loads(json.dumps(historical_kac))
    wrong_exact_kac["entries"][0]["central_charge"] = "15000000001/10000000000"
    try:
        GKR._upgrade_v0_document(wrong_exact_kac)
    except ValueError as exc:
        assert "disagrees" in str(exc)
    else:
        raise AssertionError("incorrect exact central charge was upgraded")

    fp = (GKR.Fraction(0), GKR.Fraction(1, 4))
    coincident_kac_sources = {
        fp: [
            {
                "source_id": "KAC:first", "name": "first",
                "central_charge": "1", "quantum_dims": [1, 1],
            },
            {
                "source_id": "KAC:second", "name": "second",
                "central_charge": "2", "quantum_dims": [1, 2],
            },
        ],
    }
    closure = VLD._kac_product_closure(
        coincident_kac_sources, max_rank=2)
    assert len(closure[fp]) == 2
    assessed = VLD._assess_kac_candidates(
        coincident_kac_sources[fp], 2.0, (1.0, 2.0))
    assert assessed["compatible_source_ids"] == ["KAC:second"]

    # The validation-source manifest is an all-source pin. It binds actual
    # AnyonWiki bytes in addition to git HEAD and refuses partial regeneration
    # before touching the committed manifest.
    with tempfile.TemporaryDirectory() as td:
        aw = os.path.join(td, "aw")
        aw_ring = os.path.join(
            aw, "data", "FusionRings", "FR_1_1_0_1")
        gh = os.path.join(td, "gh")
        os.makedirs(aw_ring)
        os.makedirs(gh)
        with open(os.path.join(aw_ring, "qdims.csv"), "w") as fh:
            fh.write("1,1\n")
        with open(os.path.join(gh, "source.std"), "w") as fh:
            fh.write("source\n")
        kac_bin = os.path.join(td, "kac")
        with open(kac_bin, "wb") as fh:
            fh.write(b"kac-test-binary")

        source_manifest = GSM._build_manifest(
            aw, gh, kac_bin, git_head_reader=lambda _root: "a" * 40)
        assert source_manifest["source_set_complete"] is True
        assert set(source_manifest["sources"]) == {
            "anyonwiki", "gannon_hoehn", "kac"}
        assert source_manifest["sources"]["anyonwiki"][
            "n_fusion_ring_directories"] == 1
        assert source_manifest["sources"]["anyonwiki"][
            "n_hashed_files"] == 1
        assert td not in json.dumps(source_manifest)
        try:
            GSM._build_manifest(
                aw, os.path.join(td, "missing"), kac_bin,
                git_head_reader=lambda _root: "a" * 40)
        except RuntimeError as exc:
            assert "GANNONHOEHN_DIR" in str(exc)
        else:
            raise AssertionError("partial source manifest was admitted")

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
