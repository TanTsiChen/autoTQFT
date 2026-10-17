"""Archive selected primary texts with HTTP provenance; no code from papers is run."""
from concurrent.futures import ThreadPoolExecutor
from literature import fetch

SOURCES = [
    ("adl", "https://arxiv.org/pdf/2303.02364"),
    ("bfm", "https://arxiv.org/pdf/math/9907007"),
    ("witten_triples", "https://arxiv.org/pdf/hep-th/9712028"),
    ("ke_regroup", "https://arxiv.org/pdf/hep-th/9901154"),
    ("moonshine_anomaly", "https://arxiv.org/pdf/1707.08388"),
    ("galois_anomaly", "https://arxiv.org/pdf/1811.06495"),
    ("abelian_anyon", "https://arxiv.org/pdf/2004.12048"),
    ("rayhaun", "https://arxiv.org/pdf/2303.16921"),
    ("hoehn_rayhaun1", "https://arxiv.org/pdf/2408.07117"),
    ("hoehn_rayhaun2", "https://arxiv.org/pdf/2410.18166"),
    ("vems", "https://arxiv.org/pdf/1507.08142"),
    ("lam_shimakura", "https://arxiv.org/pdf/1010.5303"),
    ("kurz", "https://arxiv.org/pdf/2112.11763"),
    ("liu_thesis", "https://thesis.caltech.edu/2055/1/thesis.pdf"),
    ("dong_mason", "https://arxiv.org/pdf/math/0203005"),
    ("pointed_orbifolds", "https://arxiv.org/pdf/2410.00809"),
    ("yu", "https://arxiv.org/pdf/1108.2398"),
    ("griess_hoehn", "https://arxiv.org/pdf/math/0101054"),
    ("zk_codes", "https://arxiv.org/pdf/1907.10216"),
    ("hoehn_genera", "https://arxiv.org/pdf/math/0209333"),
    ("hoehn_moonshine_genus", "https://arxiv.org/pdf/1708.05990"),
    ("triples_fluxes_strings", "https://arxiv.org/pdf/hep-th/0103170"),
    ("heterotic_orbifolds", "https://arxiv.org/pdf/1304.7742"),
    ("ke_triples2", "https://arxiv.org/pdf/hep-th/9902186"),
    ("rayhaun_c1", "https://arxiv.org/pdf/2609.00122"),
    ("rayhaun_hypergroup", "https://arxiv.org/pdf/2606.05279"),
    ("ward_survey", "https://www.math.bas.bg/serdica/2001/2001-263-278.pdf"),
    ("borel_jstage", "https://www.jstage.jst.go.jp/article/tmj1949/13/2/13_2_216/_pdf"),
    ("chen_ranks", "https://arxiv.org/pdf/1307.1932"),
    ("serre_moursund", "https://arxiv.org/pdf/math/0305257"),
    ("ms_deep_holes", "https://arxiv.org/pdf/1910.04947"),
    ("vems_genus_zero", "https://arxiv.org/pdf/1704.00478"),
    ("hkl", "https://arxiv.org/pdf/1406.3420"),
    ("dnr", "https://arxiv.org/pdf/2108.05225"),
]

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        from pathlib import Path
        todo = [pair for pair in SOURCES if not (Path(__file__).resolve().parents[1] /
                "results" / "literature" / (pair[0]+".pdf")).exists()]
        for record in pool.map(lambda pair: fetch(*pair), todo):
            print(record, flush=True)
