"""Archive cited input papers without modifying inputs; record inspection scope."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "results/literature"

# key, local PDF stem, statements/locations actually used in the report
SOURCES = [
    ("LS", "lam_shimakura", "Proposition 3.1, Lemma 3.3, Section 3, framed c=24 constructions"),
    ("DM", "dong_mason_smallc", "Theorems 1 and 2: holomorphic c=8 and c=16"),
    ("GH", "griess_hoehn_e8frames", "Propositions 3.2 and 3.5; involution spectra; centralizer-name transposition checked"),
    ("HKL", "huang_kirillov_lepowsky", "Extension equivalence, Theorems 3.2--3.6"),
    ("Gui", "gui_extensions", "Completely unitary extensions framework"),
    ("vEMS", "vems", "Cyclic orbifold type and twisted conformal weights, Sections 4--5"),
    ("DNR", "dnr_orbifolds", "Orbifold minimal modular extensions framework"),
    ("GR", "pointed_orbifolds", "Orbifolds of holomorphic and pointed VOAs, Sections 2--3"),
    ("GR26", "rayhaun_c1_2026", "Introduction, Theorem 2.18, Appendix C; no claim of exhaustive word-by-word inspection"),
    ("EG", "evans_gannon_reconstruction", "Reconstruction and group-double realization framework"),
    ("Yu", "yu_elementary", "Projective subgroup structure and E8 classification, Sections 2 and 8"),
    ("ADL", "elementary_modern", "Tables 1 and 3, E8 appendix"),
    ("Chen", "chen_2ranks", "Theorems 10.4 and 11.1"),
    ("BM", "betsumiya_munemasa", "Example 12, Remark 13, Theorems 29--30 and Table 2"),
    ("LiuThesis", "liu_thesis_alt", "Theorems 4.4, 4.8; conditional induction and Conjecture 4.7"),
    ("Kurz", "kurz_current", "Section 13; global coding bound is survey-sourced, primary citation chain not fully verified"),
    ("Ray", "rayhaun_small_genera", "Small-category classification, introduction and toric-code searches"),
    ("HR1", "hoehn_rayhaun_genus", "Example 3.19, Sections 5.1--5.3, especially Monster fixed algebras in 5.3.2"),
    ("HR2", "hoehn_rayhaun_witt", "Introduction and Witt/orbifold framework"),
    ("HM", "hoehn_moeller_super", "Classification scope and moonshine uniqueness qualification"),
    ("KLL", "kawasetsu_lam_lin", "Theorem 1.2, Sections 3--4: thirteen c=24 weight-one types"),
    ("LM", "kawasetsu_deep_holes", "Lam--Miyamoto, not Kawasetsu; filename is a discovery label. Introduction and Main Theorem 1"),
    ("TW", "extremal_tener", "Extremal characters scope, distinct from unbounded-rank central-charge minimization"),
    ("JF", "moonshine_anomaly", "Monster anomaly order 24 and cyclic restrictions"),
    ("MS", "monster_2local_ms_correct", "Lemma 6.8 and following paragraph pp.30--31: ark radical only, not global 2-rank"),
    ("Meier", "monster_2local_meier_correct", "Section 3: maximal 2-locals; no global elementary-rank theorem certified"),
    ("Wilson", "sporadic_wilson", "Two-local discussion and references 36--37"),
    ("CDH", "niemeier_umbral", "Section 2.4, Table 3: O(L)/W(Q) for all rooted Niemeier types"),
    ("ShAut", "niemeier_aut_orbifold", "Sections 2.1 and 3.1: lattice group preliminaries and generation of Aut(V_L); orbifold automorphism results not substituted for lattice VOA results"),
    ("LaMa", "sporadic_ranks", "Proposition 4.1 proof, p.9: 2.M12 has ordinary 2-rank at most four; GLS table remains unread"),
    ("DLP", "monster_maximals_2025", "Lemma 7.1, seven maximal 2-locals; references 26--27; not a global elementary rank theorem"),
]
COPIES = {
    "e8": "lam_shimakura",
    "smallc": "dong_mason_smallc",
    "e8frames": "griess_hoehn_e8frames",
    "hkl": "huang_kirillov_lepowsky",
    "reconstruction": "evans_gannon_reconstruction",
    "triply": "betsumiya_munemasa",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    copies = []
    for old, new in COPIES.items():
        for suffix, target_suffix in [(".pdf", ".pdf"), (".full.txt", ".txt")]:
            src = ROOT / "inputs/results/literature" / (old + suffix)
            dst = DEST / (new + target_suffix)
            shutil.copyfile(src, dst)
            assert sha(src) == sha(dst)
            copies.append({"source": str(src.relative_to(ROOT)),
                           "destination": str(dst.relative_to(ROOT)), "sha256": sha(dst)})
    citations = []
    for key, stem, scope in SOURCES:
        pdf = DEST / (stem + ".pdf")
        txt = DEST / (stem + ".txt")
        assert pdf.exists() and txt.exists(), (key, stem)
        assert pdf.read_bytes().startswith(b"%PDF")
        citations.append({"bibkey": key, "pdf": str(pdf.relative_to(ROOT)),
                          "text": str(txt.relative_to(ROOT)), "sha256": sha(pdf),
                          "inspection_scope": scope})
    citations.append({"bibkey": "Liu2010",
                      "doi": "10.1504/IJICOT.2010.032862",
                      "inspection_scope": "Publisher abstract and bibliographic metadata; journal PDF blocked, no full-text claim"})
    atlas_paths = [DEST / f"atlas_2m12_g{i}.html" for i in (1, 2)]
    citations.append({"bibkey": "AtlasM12",
                      "url": "https://brauer.maths.qmul.ac.uk/Atlas/v3/permrep/2M12G1-p24aB0",
                      "inspection_scope": "Degree-24 permutation representation and two standard generators; independently checked group and Sylow orders",
                      "generator_files": [{"file": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in atlas_paths]})
    data = {"input_copies": copies, "cited_sources": citations,
            "scope": "Inspection manifest, not a claim that every archived paper was read in full. HTTP provenance is in requests.jsonl."}
    (DEST / "inspection_manifest.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"archived_input_files": len(copies), "cited_sources": len(citations)}))


if __name__ == "__main__":
    main()
