"""Archive provenance and hashes without claiming unavailable sources were read."""
import hashlib
import json
from pathlib import Path


def main():
    out=Path('results')
    records=[
      ('atlas_co1.html','https://brauer.maths.qmul.ac.uk/Atlas/v3/spor/Co1/','Read: order, multiplier, monomial subgroup, representation links'),
      ('monster_atlas.html','https://brauer.maths.qmul.ac.uk/Atlas/v3/spor/M/','Read: group order and 2B centralizer structure'),
      ('m24_atlas.html','https://brauer.maths.qmul.ac.uk/Atlas/v3/spor/M24/','Read: Mathieu order'),
      ('atlas_co0_z_generators.txt','https://brauer.maths.qmul.ac.uk/Atlas/spor/Co1/gap0/2Co1G1-Zr24B0.g','Parsed as data, not executed: full integer Co0 generators'),
      ('atlas_co1_f2_a.txt','https://brauer.maths.qmul.ac.uk/Atlas/spor/Co1/mtx/Co1G1-f2r24B0.m1','Parsed as data: full binary Co1 generator'),
      ('atlas_co1_f2_b.txt','https://brauer.maths.qmul.ac.uk/Atlas/spor/Co1/mtx/Co1G1-f2r24B0.m2','Parsed as data: full binary Co1 generator'),
      ('holmes_wilson_monp.pdf','https://webspace.maths.qmul.ac.uk/r.a.wilson/pubs_files/monp.pdf','Read Section 2.1: independent pre-mmgroup Leech-module identification and projective 4096 module'),
      ('1701.02095.pdf','https://arxiv.org/pdf/1701.02095','Wilson survey; relevant local analysis and citations inspected, no exact Monster 2-rank found'),
      ('2503.15857.pdf','https://arxiv.org/pdf/2503.15857','Pisani Remark 2.2 explicitly gives an elementary abelian 2^15 lower bound; no upper bound found'),
      ('2304.14646.pdf','https://arxiv.org/pdf/2304.14646','Recent maximal-subgroup classification; Section 2.4 confirms Leech module; no exact 2-rank assertion found'),
      ('2411.12230.pdf','https://arxiv.org/pdf/2411.12230','Recent subgroup constructions; elementary-subgroup passages searched, no exact 2-rank assertion found'),
      ('2412.12182.pdf','https://arxiv.org/pdf/2412.12182','Recent character table verification; no exact 2-rank assertion found'),
      ('math_0610671.pdf','https://arxiv.org/pdf/math/0610671','Shimakura VOA normalizer constructions; no exact Monster 2-rank found'),
      ('cambridge_ms.html','https://doi.org/10.1017/9781009338073.005','Metadata only: publication pp. 200-245, print 2023, online Jan 2024; full text unavailable'),
      ('maxmon_unavailable.html','https://users.math.msu.edu/users/meierfra/Preprints/2monster/maxmon.pdf','Unavailable: security HTML, not a PDF; Lemma 6.11 NOT reread'),
      ('2MNC_unavailable.html','https://users.math.msu.edu/users/meierfra/Preprints/2monster/2MNC.pdf','Unavailable: security HTML, not a PDF'),
      ('wilson_fsgs.html','https://webspace.maths.qmul.ac.uk/r.a.wilson/fsgs.html','Book landing page read; linked draft PDFs returned 404, full book NOT checked'),
    ]
    sources=[]
    for name,url,status in records:
        f=out/'sources'/name
        assert f.exists(),name
        sources.append(dict(file=str(f),url=url,status=status,
                            bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    literature=dict(date='2026-10-17',sources=sources,
      searches=['Monster "2-rank"','Monster "elementary abelian"',
                'all:Monster AND (all:"2-rank" OR all:"elementary abelian" OR all:"2-local")',
                'au:Meierfrankenfeld AND all:Monster','au:Wilson AND all:Monster',
                'ti:"maximal subgroups" AND ti:Monster'],
      search_services=['arXiv API','Crossref API','Google (script-only pages)',
                       'DuckDuckGo/Brave (challenge pages)','Bing (irrelevant results, not relied upon)'],
      finding='No published exact Monster 2-rank determination or conflicting value found in accessible inspected sources',
      limitations=['MSU preprints blocked','Cambridge chapter full text unavailable',
                   'Wilson book draft PDFs missing','GLS table supplied by task, not freshly authenticated',
                   'Search is bounded and does not establish novelty'])
    (out/'literature.json').write_text(json.dumps(literature,indent=2)+'\n')
    files=[Path('K4_AUDIT.tex'),Path('README.md'),Path('TODO.md'),Path('final_message.md')]
    files += [p for p in Path('scripts').iterdir() if p.suffix in ('.py','.cpp','.g','.sh')]
    files += [p for p in out.iterdir() if p.suffix in ('.json','.jsonl','.csv','.txt','.tex','.pdf') and p.name!='manifest.json']
    files += list(Path('inputs').iterdir())
    hashes={str(p):dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(files) if p.is_file()}
    (out/'manifest.json').write_text(json.dumps(dict(date='2026-10-17',files=hashes),indent=2)+'\n')
    print(f'Hashed {len(hashes)} code, evidence, input, and deliverable files; recorded {len(sources)} sources.')


if __name__=='__main__':main()
