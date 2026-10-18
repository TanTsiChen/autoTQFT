"""Check evidence integrity and the stated scope of the finished deliverables."""
from pathlib import Path
import hashlib
import json
import re
import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    evidence = json.loads((ROOT / "results/lattice_checks.json").read_text())
    for name, expected in evidence["input_sha256"].items():
        assert digest(ROOT / name) == expected, f"Input changed: {name}"
    assert sum(v["cocycle_pairs_checked"] for v in evidence["lifts"].values()) == 131072
    assert sum(v["mixed_anomaly_checks"] for v in evidence["lifts"].values()) == 20480
    assert all(sum(v["counts"].values()) == 256 for v in evidence["lifts"].values())
    assert evidence["sharp_e8_seed"]["with_negation_rank"] == 5
    assert evidence["mu4_involution"]["anomaly"] == 0
    message = (ROOT / "final_message.md").read_text()
    assert len(message) < 2500
    assert "remains OPEN" in message and "inequality itself is unproved" in message
    core = (ROOT / "COMBINATORIAL_CORE.md").read_text()
    display = False
    for line in core.splitlines():
        if "\\[" in line:
            display = True
        if display:
            assert "$" not in line, "Nested Markdown math delimiters"
        if "\\]" in line:
            display = False
    assert not display
    tex = ROOT / "K10_REPORT.tex"
    raw = tex.read_bytes()
    assert not any(b < 32 and b not in (9, 10) for b in raw)
    assert "unproved here" in tex.read_text()
    log = (ROOT / "results/K10_REPORT.log").read_text()
    assert not re.search(r"Overfull|Underfull|Undefined control sequence|undefined references", log)
    build = json.loads((ROOT / "results/latex_build.json").read_text())
    assert build["exit_code"] == 0 and build["tex_sha256"] == digest(tex)
    pdf = ROOT / "results/K10_REPORT.pdf"
    assert build["pdf_sha256"] == digest(pdf)
    reader = PdfReader(pdf)
    assert len(reader.pages) == 12
    assert "all-lattice theorem remains unproved" in reader.pages[0].extract_text()
    for p in sorted((ROOT / "scripts").glob("*.py")):
        compile(p.read_text(), str(p), "exec")
    files = [tex, ROOT / "COMBINATORIAL_CORE.md", ROOT / "REPRODUCE.txt",
             ROOT / "final_message.md", ROOT / "TODO.md", pdf]
    result = {
        "status": "passed",
        "python": sys.executable,
        "input_files_unchanged": len(evidence["input_sha256"]),
        "final_message_characters": len(message),
        "pdf_pages": len(reader.pages),
        "latex_layout_or_reference_warnings": 0,
        "all_lattice_inequality_status": "open",
        "semispin_family_status": "proof in report, using supplied Liu and standard E8 involution classification",
        "lean_status": "supplied machine-checked core; not recompiled locally",
        "sha256": {str(p.relative_to(ROOT)): digest(p) for p in files},
        "scripts_sha256": {str(p.relative_to(ROOT)): digest(p) for p in sorted((ROOT / "scripts").glob("*.py"))},
    }
    (ROOT / "results/verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
