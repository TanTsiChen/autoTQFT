"""Catalogue/query controls, distinct from scientific reproduction of its papers."""
import copy
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("literature_assets", HERE / "literature_assets.py")
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)


class LiteratureAssetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = assets.read_catalogue(source_root=HERE.parents[2])

    def test_sql_retains_complete_records_and_exact_exclusion(self):
        with tempfile.TemporaryDirectory() as td:
            dbpath = Path(td) / "assets.sqlite"
            assets.build_database(self.data, dbpath)
            with sqlite3.connect(dbpath) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(db.execute("SELECT case_id FROM models WHERE initial_asset=0 ORDER BY case_id").fetchall(),
                                 [("case-105",), ("case-106",)])
                self.assertEqual(db.execute("SELECT count(*) FROM initial_assets").fetchone(), (20,))
                for table, key in (("sources", "source_id"), ("orders", "order_id"),
                                   ("models", "case_id"), ("studies", "study_id")):
                    received = {k: json.loads(v) for k, v in db.execute(f"SELECT {key},record_json FROM {table}")}
                    self.assertEqual(received, {x[key]: x for x in self.data[table]})

    def test_query_does_not_merge_parameter_points_or_methods(self):
        with tempfile.TemporaryDirectory() as td:
            dbpath = Path(td) / "assets.sqlite"
            assets.build_database(self.data, dbpath)
            with sqlite3.connect(dbpath) as db:
                s_cases = {x[0] for x in db.execute("SELECT DISTINCT case_id FROM literature_evidence WHERE observable='S'")}
                self.assertIn("case-210", s_cases)
                self.assertNotIn("case-502", s_cases)
                self.assertIn("case-208-A", s_cases)
                self.assertNotIn("case-503", s_cases)
                self.assertEqual(db.execute(
                    "SELECT set_id,release_scope FROM models WHERE case_id='case-503'"
                ).fetchone(), ("set-5", "post_first_release"))
                square = assets.select_asset(self.data, "case-503")
                self.assertIn("set-2/case-208-B", {
                    x["identifier"] for x in square["model"]["historical_identifiers"]})
                self.assertEqual(len(square["studies"]), 5)
                methods = {x[0] for x in db.execute("SELECT DISTINCT method FROM literature_evidence WHERE case_id='case-401' AND observable IN ('S','T')")}
                self.assertEqual(methods, {"iDMRG-derived overlap"})
                sizes = set(db.execute("SELECT DISTINCT sites,projected_orbitals FROM literature_evidence WHERE case_id='case-301' AND observable='low_energy_manifold'"))
                self.assertEqual(sizes, {(72,24),(90,30),(108,36)})
                self.assertEqual(db.execute("SELECT count(*) FROM literature_evidence WHERE case_id='case-102' AND projected_orbitals IS NOT NULL").fetchone(), (0,))
                chern = db.execute("SELECT summary FROM literature_evidence WHERE case_id='case-202' AND observable='Chern_number'").fetchone()[0]
                self.assertIn("C=1", chern)
                gap = json.loads(db.execute("SELECT record_json FROM instances WHERE study_id='case-501-study-02-gap'").fetchone()[0])
                self.assertIsNone(gap["sites"])
                self.assertEqual(gap["nominal_sites"], 192)
                self.assertEqual(db.execute("SELECT count(*) FROM literature_evidence WHERE case_id='case-501' AND observable='ES_parameter_evolution' AND method LIKE '%spin-1%'").fetchone(), (0,))

    def test_selected_asset_is_self_contained_and_preserves_caveats(self):
        selected = assets.select_asset(self.data, "case-302")
        self.assertEqual(selected["model"]["input"]["status"], "pending")
        ids = {x["source_id"] for x in selected["sources"]}
        self.assertTrue(all(x["source_id"] in ids for x in selected["studies"]))
        self.assertTrue(selected["model"]["limitations"])
        self.assertIsNone(selected["order"]["canonical_category_reference"])
        for control in ("case-105", "case-106"):
            with self.assertRaises(ValueError):
                assets.select_asset(self.data, control)

    def test_declared_snapshot_reopens_catalogue_and_exported_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            snapshot = Path(td)
            archive = snapshot / "inputs.tar"
            subprocess.run([
                "git", "archive", "--format=tar", "--output", str(archive),
                self.data["source_commit"], "harness/benchmarks/numerical",
            ], cwd=HERE.parents[2], check=True)
            subprocess.run(["tar", "-xf", str(archive), "-C", str(snapshot)], check=True)
            reopened = assets.read_catalogue(source_root=snapshot)
            self.assertEqual(reopened, self.data)
            for model in reopened["models"]:
                if not model["initial_asset"]:
                    continue
                with self.subTest(case=model["case_id"]):
                    exported = json.loads(assets.encoded(
                        assets.select_asset(reopened, model["case_id"])))
                    self.assertEqual(exported["source_commit"], self.data["source_commit"])
                    for name in ("model", "physical_conditions"):
                        binding = exported["model"]["input"][name]
                        if binding is not None:
                            self.assertEqual(assets.digest(snapshot / binding["path"]),
                                             binding["sha256"])

    def test_changed_bindings_and_broken_source_links_are_rejected(self):
        for change in ("input", "source", "coverage", "control"):
            data = copy.deepcopy(self.data)
            if change == "input":
                data["models"][0]["input"]["model"]["sha256"] = "0"*64
            elif change == "source":
                data["studies"][0]["source_id"] = "missing-source"
            elif change == "coverage":
                data["models"] = data["models"][1:]
            else:
                next(x for x in data["models"] if x["case_id"] == "case-105")["initial_asset"] = True
            with tempfile.TemporaryDirectory() as td:
                path = Path(td) / "catalogue.json"
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError, msg=change):
                    assets.read_catalogue(path, source_root=HERE.parents[2])


if __name__ == "__main__":
    unittest.main()
