"""Complete independent Rep(A4)-ring replay, one-fault controls and internal progress."""

import copy
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from autotqft.backends.julia_process import configured_julia_command
from autotqft.evidence import exact_json as CI

ROOT = Path(__file__).resolve().parent.parent
REPLAYER = ROOT / "prototype/jl/a4_neargroup_certificate_replay.jl"
FIXTURE = ROOT / "prototype/fixtures/a4_neargroup_classification_certificate.json"
PREFIX = "AUTOTQFT_PROGRESS "


def _mutations(document):
    """Keep one mathematical/claim fault per input, including coherent rebindings."""
    def swap_identity(value):
        first, second = value["classes"]
        first["class_id"], second["class_id"] = second["class_id"], first["class_id"]

    def alter_parent(value):
        parent = value["classes"][0]["representative_spec"]
        parent["F"][sorted(parent["F"])[0]] = {"rat": [2, 1]}
        value["classes"][0]["representative_sha256"] = hashlib.sha256(CI.canonical_bytes(parent)).hexdigest()
        value["exactly_once"]["representative_sha256"] = sorted(
            row["representative_sha256"] for row in value["classes"])

    faults = (
        ("missing-class", lambda d: d["classes"].pop()),
        ("duplicate-class", lambda d: d["classes"].__setitem__(1, copy.deepcopy(d["classes"][0]))),
        ("identity-binding", swap_identity),
        ("theorem-version", lambda d: d["theorems"]["classification"].update(source_version="arXiv:math/0304194v1")),
        ("theorem-authority", lambda d: d["theorems"]["classification"].update(role="general product-GL quotient theorem")),
        ("automorphism-census", lambda d: d["fusion_ring"]["based_ring_automorphisms"].pop()),
        ("indicator-binding", lambda d: d["classes"][0]["separating_invariant"].update(
            value=-d["classes"][0]["separating_invariant"]["value"])),
        ("general-quotient-overclaim", lambda d: d["limitations"].update(general_product_gl_quotient_closed=True)),
        ("cohomology-restriction", lambda d: d["classes"][0]["cohomology"].update(
            restriction_value=-d["classes"][0]["cohomology"]["restriction_value"])),
        ("pentagon-tamper", alter_parent),
        ("exactly-once-accounting", lambda d: d["exactly_once"].update(verified_distinct_lower_bound=1)),
    )
    rows = []
    for name, fault in faults:
        changed = copy.deepcopy(document)
        fault(changed)
        rows.append((name, changed))
    return rows


def _replay(documents, *, capture_progress=False):
    with tempfile.TemporaryDirectory(prefix="autotqft-a4-certificate-") as temporary:
        inputs = []
        for name, document in documents:
            filename = Path(temporary, name + ".json")
            filename.write_bytes(CI.canonical_bytes(document) + b"\n")
            inputs.append(os.fspath(filename))
        result = subprocess.run(
            configured_julia_command(os.environ, os.fspath(REPLAYER), *inputs, repo=os.fspath(ROOT)),
            cwd=ROOT, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE if capture_progress else None, text=True)
    results = [CI.loads_exact_json(line) for line in result.stdout.splitlines() if line.strip()]
    assert len(results) == len(documents)
    assert [row["artifact"] for row in results] == [name + ".json" for name, _ in documents]
    return results, result.stderr


def _positive(result):
    assert result == dict(artifact="valid.json", outcome="CERTIFICATE_PROVED", class_count=2,
        indicator_values=[-1, 1], based_ring_automorphism_count=2,
        claim_scope="Rep(A4)-ring combined gauge-and-relabelling support only")


def _progress(raw):
    # One bounded positive replay exercises both complete parents. The ordinary
    # whole mutation batch above sends native progress directly to the terminal.
    events = [CI.loads_exact_json(line[len(PREFIX):]) for line in raw.splitlines()
              if line.startswith(PREFIX)]
    assert events
    grouped = {}
    phases = {"EXACT_SPEC_VALUE_RECONSTRUCTION", "MATRIX_ASSOCIATOR_INVERTIBILITY", "MATRIX_PENTAGON"}
    for event in events:
        assert event["schema"] == "scientific-operational-progress-event@v1-candidate"
        assert event["lane"] == "a4_neargroup_certificate_replay" and event["phase"] in phases
        assert event["context"] == "A4_NEARGROUP_REPLAY_REPRESENTATIVE_PARENT"
        assert event["unit_kind"] == ("EXACT_VALUE" if event["phase"] == "EXACT_SPEC_VALUE_RECONSTRUCTION"
                                     else "EQUATION_PREDICATE")
        assert all(event[key] is False for key in
                   ("scientific_authority", "execution_authority", "resume_authority", "standalone_authority"))
        grouped.setdefault(event["unit_id"], {}).setdefault(event["phase"], []).append(event)
    assert set(grouped) == {"A4_NEARGROUP__trivial_v4_h3", "A4_NEARGROUP__nontrivial_v4_h3"}
    for by_phase in grouped.values():
        assert {"MATRIX_ASSOCIATOR_INVERTIBILITY", "MATRIX_PENTAGON"} <= set(by_phase) <= phases
        for rows in by_phase.values():
            assert rows[0]["state"] == "STARTED" and rows[-1]["state"] == "RETURNED"
            assert rows[-1]["unit_ordinal"] == rows[-1]["unit_count"] > 0


def main():
    original = FIXTURE.read_bytes()
    document = CI.loads_exact_json(original.decode())
    mutations = _mutations(document)
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        print("a4 certificate: runtime unavailable; no mathematical verdict")
        return
    results, _ = _replay([("valid", document)] + mutations)
    _positive(results[0])
    for (name, _), result in zip(mutations, results[1:]):
        assert result["outcome"] == "CERTIFICATE_REJECTED", name
    positive, progress = _replay([("valid", document)], capture_progress=True)
    _positive(positive[0])
    _progress(progress)
    assert FIXTURE.read_bytes() == original
    print("A4_CERTIFICATE_PASS full exact replay; all 11 one-fault refusals; both parents' internal progress")


if __name__ == "__main__":
    main()
