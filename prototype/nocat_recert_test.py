"""Whole-set barrier regression for the two-phase C4 NOCAT re-certification campaign."""
import hashlib
import json
import os
import tempfile

import nocat_recert as NR
from db_schema_test import _ring_result_empty


def _write(path, doc):
    with open(path, "w") as fh:
        json.dump(doc, fh, sort_keys=True)


def main():
    with tempfile.TemporaryDirectory() as td:
        specdir = os.path.join(td, "specs")
        rundir = os.path.join(td, "run")
        ringdir = os.path.join(rundir, "R4_999")
        proofdir = os.path.join(ringdir, "nocat")
        for path in (specdir, proofdir):
            os.makedirs(path)

        spec = {
            "schema": "spec@v1", "ring": "R4_999", "cat": "candidate",
            "labels": ["1", "a", "b", "c"], "unit": "1", "N": [],
            "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
        }
        spec_name = "0001_R4_999.json"
        _write(os.path.join(specdir, spec_name), spec)
        payload_sha = NR._payload_sha(NR._n_object(spec))
        manifest = {
            "schema": NR.SCHEMA, "id": "test", "ruling": "test",
            "ruleset": "autotqft-rules@0.2",
            "execution": {
                "budget_seconds": 60, "jobs": 1,
                "mem_envelope_gb": 1, "ingest": False,
            },
            "rings": [{
                "ring": "R4_999", "spec": spec_name,
                "payload_sha256": payload_sha,
            }],
        }
        manifest_path = os.path.join(td, "manifest.json")
        _write(manifest_path, manifest)
        assert NR.resolve_specs(manifest_path, specdir) == [
            os.path.join(specdir, spec_name)
        ]

        witness_path = os.path.join(proofdir, "slice_empty.json")
        with open(witness_path, "wb") as fh:
            fh.write(b"whole-set replay witness\n")
        result = _ring_result_empty()
        result["pentagon"]["proof"]["slice"]["witness"]["sha256"] = hashlib.sha256(
            open(witness_path, "rb").read()).hexdigest()
        _write(os.path.join(ringdir, "ring_result.json"), result)
        summary = {
            "schema": "ring_pipeline_run@v1", "n_specs": 1,
            "counts": {"EMPTY": 1},
            "rows": [{"spec": spec_name, "status": "EMPTY"}],
        }
        _write(os.path.join(rundir, "run_summary.json"), summary)
        rows = NR.validate_run(manifest_path, rundir)
        assert len(rows) == 1 and rows[0][0] == "R4_999"

        summary["rows"].append({"spec": spec_name, "status": "EMPTY"})
        _write(os.path.join(rundir, "run_summary.json"), summary)
        try:
            NR.validate_run(manifest_path, rundir)
        except ValueError as exc:
            assert "exact spec partition" in str(exc)
        else:
            raise AssertionError("duplicate campaign summary row crossed the whole-set barrier")
    print("nocat_recert_test: exact manifest and whole-set harvest barrier pass")


if __name__ == "__main__":
    main()
