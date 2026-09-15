"""Generation binds exact input bytes but never asserts an unexecuted Lean check."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
from unittest import mock

import gen_lean_cert as G


def main():
    fixtures = Path(__file__).resolve().parent / "fixtures"
    generated = skipped = 0
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        for source in sorted(fixtures.glob("*.json")):
            spec = json.loads(source.read_text())
            if spec.get("schema_version") != "BasedRingPresentationSpec@v1":
                continue
            output, captured = root / source.stem, io.StringIO()
            with contextlib.redirect_stdout(captured), mock.patch(
                    "subprocess.run", side_effect=AssertionError("no Lean invocation")):
                assert G.main([str(source), str(output)]) == 0
            record = json.loads(captured.getvalue())
            digest = "sha256:" + hashlib.sha256(json.dumps(
                spec, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False).encode("utf-8")).hexdigest()
            assert record["spec_ref"] == digest
            assert record["engine_outcome"] == G.V.check(spec)["outcome"]
            assert "epistemic_class" not in record
            if record["action"] == "SKIPPED":
                skipped += 1
                assert not output.exists()
                assert "assurance" not in record
                continue
            generated += 1
            assert record["action"] == "GENERATED"
            assert record["assurance"].startswith("NOT_CHECKED")
            certificate = Path(record["cert_file"])
            assert certificate == output.resolve() / (source.stem + ".lean")
            assert certificate.read_text() == G.cert_text(
                spec, G._ident(source.stem), record["engine_outcome"], digest)
    assert (generated, skipped) == (9, 2), (generated, skipped)
    print("gen_lean_cert_test: complete original generated/skipped controls PASS")


if __name__ == "__main__":
    main()
