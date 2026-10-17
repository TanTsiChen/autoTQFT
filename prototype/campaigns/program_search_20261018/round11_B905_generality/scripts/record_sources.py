"""Record inspected sources and read-only input hashes. No new research claims."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIT = ROOT / "results/literature"

# The list records inspection scope, not an assertion of cover-to-cover reading.
SOURCES = [
 ("DM","dong_mason","Theorems 1--2: low-charge holomorphic classification"),
 ("ADL","adl","Theorem 3.4, Proposition 6.1, Tables 1 and 3; provenance discussion"),
 ("Borel","borel_jstage","Theorems A--C, torsion primes, SU(5)^2/C5 and rank discussion"),
 ("Yu","yu","Introduction, Section 8: binary E8 subgroups; not an odd-prime anomaly source"),
 ("Chen","chen_ranks","Theorem 11.1, Remark 11.1 and reference 1 (Adams)"),
 ("BFM","bfm","Theorem 1.8.1, Section 1.10, Section 11 and E8 order-five table"),
 ("JFg","galois_anomaly","Introduction and p.12: level-one WZW anomaly is the basic H4 class"),
 ("GH","griess_hoehn","Section 3: E8 elementary binary groups and frames"),
 ("LS","lam_shimakura","Lemma 2.8, Theorems 2.9--2.10, Proposition 3.1 and Lemma 3.3"),
 ("Ward","ward_survey","Sections 2--3, especially Theorem 6; p-ary weight-spectrum bound"),
 ("Kurz","kurz","Section 13; survey assertion of dimension <= 5L/16"),
 ("LiuThesis","liu_thesis","Theorems 1.2--1.3, 1.8, 4.4, 4.8 and conditional general induction"),
 ("AYY","zk_codes","Introduction; simple-current weights; Lemma 7.1, Theorem 7.3, Section 8"),
 ("HGen","hoehn_genera","Definition 3.C, Problem 3.4 and following binary-seed paragraph, Section 4"),
 ("HMoon","hoehn_moonshine_genus","Introduction and genus/classification/glue-code discussion"),
 ("Ray","rayhaun","Introduction, small-genera scope, rank-two symmetry discussion, toric-code entries"),
 ("HR1","hoehn_rayhaun1","Example 3.19, Sections 5.1--5.3; generator-length discussion"),
 ("HR2","hoehn_rayhaun2","Introduction, Sections 4--6 on Witt/orbifold equivalence"),
 ("GRc1","rayhaun_c1","Introduction, Section 2.2, Theorem 2.18; author follow-up"),
 ("Hyper","rayhaun_hypergroup","Introduction and Section 2 symmetry framework; author follow-up"),
 ("WW","abelian_anyon","Introduction, Section 5.1.1, Sections 5--6 context: minimal genera and lattices"),
 ("HKL","hkl","Theorems 3.2--3.6: extension framework"),
 ("vEMS","vems","Section 5: cyclic orbifold types and fusion data"),
 ("vEMS0","vems_genus_zero","Introduction and Section 4: cyclic orbifold weight-one dimension formula"),
 ("MS","ms_deep_holes","Introduction and Sections 5--6: dimension bounds and generalized deep holes"),
 ("DNR","dnr","Orbifold minimal modular extension statements; reconstruction framework"),
 ("GR","pointed_orbifolds","Abstract, Sections 2--3: Dijkgraaf-Witten/orbifold framework"),
 ("Witten","witten_triples","Heterotic E8xE8, no-vector-structure and commuting-triple discussion"),
 ("Keur","ke_triples2","Introduction and exceptional SU(5) triple construction"),
 ("Triples","triples_fluxes_strings","Table 2, Sections 2.2--2.3: fifth-primary CS invariants and cancellation"),
 ("Heterotic","heterotic_orbifolds","Introduction, construction and gauge-embedding discussion"),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    records = []
    for key,stem,scope in SOURCES:
        p=LIT/(stem+".pdf")
        assert p.read_bytes().startswith(b"%PDF"), p
        assert (LIT/(stem+".txt")).exists()
        records.append({"bibkey":key,"file":str(p.relative_to(ROOT)),
                        "sha256":sha(p),"inspection_scope":scope,"access":"primary full text"})
    records += [
      {"bibkey":"Griess","access":"secondary theorem verified",
       "inspection_scope":"ADL Proposition 6.1 and Table 3; original repository blocked/challenge"},
      {"bibkey":"Adams","access":"secondary theorem verified",
       "inspection_scope":"Chen Remark 11.1 and reference 1; original full text not recovered"},
      {"bibkey":"BS","access":"historical attribution verified in later primary texts",
       "inspection_scope":"Borel 1961 and BFM Section 1.10; not an independent inspection of 1953 original"},
      {"bibkey":"Liu2010","access":"publisher abstract only",
       "file":"results/literature/liu_abstract.html","sha256":sha(LIT/"liu_abstract.html"),
       "inspection_scope":"Conditional weight-existence hypothesis; journal full text blocked"},
    ]
    (LIT/"inspection_manifest.json").write_text(json.dumps(records,indent=2)+"\n")
    hashes = {str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/"inputs").rglob("*")) if p.is_file()}
    target=ROOT/"results/input_hashes.json"
    if target.exists():
        assert json.loads(target.read_text()) == hashes, "Read-only inputs changed"
    else:
        target.write_text(json.dumps(hashes,indent=2)+"\n")
    print(json.dumps({"inspected_citations":len(records),"input_files_hashed":len(hashes)}))


if __name__=="__main__":
    main()
