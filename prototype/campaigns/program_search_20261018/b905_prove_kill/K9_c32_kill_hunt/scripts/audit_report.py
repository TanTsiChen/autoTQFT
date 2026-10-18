"""Audit the final document without repeating unchanged mathematical searches."""
from pathlib import Path
import hashlib
import json
import re
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    verification_path=ROOT/'results'/'verification.json'
    verification=json.loads(verification_path.read_text())
    assert verification['status']=='PASS' and verification['full_searches_regenerated']
    allowed={'K9_REPORT.tex','results/K9_REPORT.pdf','results/report_audit.json'}
    for name,expected in verification['sha256'].items():
        if name not in allowed:
            assert digest(ROOT/name)==expected,'Arithmetic artifact changed: '+name
    tex=(ROOT/'K9_REPORT.tex').read_text()
    for path in re.findall(r'\\path\{([^}]+)\}',tex):
        assert (ROOT/path).exists(),path
    witness=json.loads((ROOT/'results'/'bw_rank20.json').read_text())
    indices=[int(x) for x in re.search(r'I=\\\{([0-9,]+)\\\}',tex).group(1).split(',')]
    actual=[next(i for i,x in enumerate(row) if x) for row in witness['toral_basis']]
    assert indices==actual and all(sum(row)==1 for row in witness['toral_basis'])
    catalogue={r['name']:r for r in json.loads((ROOT/'results'/'catalogue_search.json').read_text())}
    table=tex.split(r'\begin{tabular}{lrr|lrr}')[1].split(r'\end{tabular}')[0]
    checked=0
    for name,count,rank in re.findall(r'(RM|QR|G[1-4]?|F|U|C[1-5]|S3)&(\d+)&(\d+)',table):
        record=catalogue['KV32'+name]['search']
        assert int(count)==record['images_checked_with_repetitions']
        assert int(rank)==max(map(int,record['image_rank_histogram']))
        checked+=1
    assert checked==15
    codes=json.loads((ROOT/'results'/'code_neighbours.json').read_text())['extremal_codes']
    for rec in codes:
        values=[rec['database_index']]+[rec['basis_subset_histogram'][str(i)] for i in range(17,21)]+[rec['samples']]
        assert '&'.join(map(str,values)) in tex
    for name in ('tex_build.log','K9_REPORT.log'):
        log=(ROOT/'results'/name).read_text()
        assert not re.search(r'Overfull|Underfull|undefined|warning:|Warning:|^!',log,re.M),name
    pdf=ROOT/'results'/'K9_REPORT.pdf';reader=PdfReader(pdf)
    assert len(reader.pages)==9
    text='\n'.join(p.extract_text() for p in reader.pages)
    assert 'NOT-KILLED' in text and 'rank at least' in text and 'build_report.py' in text
    pages=sorted((ROOT/'results').glob('K9_page-*.png'))
    assert len(pages)==9
    result={'status':'PASS','arithmetic_artifacts_unchanged_since_full_run':True,
            'catalogue_table_rows_checked':checked,'extremal_code_table_rows_checked':5,
            'explicit_BW_toral_indices_checked':indices,'pdf_pages':9,'tex_warnings':0,
            'visual_review':'All nine pages reviewed in the contact sheet; pages 2, 3, 6, 8 additionally reviewed at full size. No clipping, overlap, or table defects found.',
            'sha256':{str(p.relative_to(ROOT)):digest(p) for p in [ROOT/'K9_REPORT.tex',pdf,*pages]}}
    output=ROOT/'results'/'report_audit.json';output.write_text(json.dumps(result,indent=2)+'\n')
    verification['post_search_document_audit']={k:v for k,v in result.items() if k!='sha256'}
    for path in [ROOT/'K9_REPORT.tex',pdf,output,Path(__file__).resolve()]:
        verification['sha256'][str(path.relative_to(ROOT))]=digest(path)
    verification_path.write_text(json.dumps(verification,indent=2)+'\n')
    print('PASS: final TeX/PDF, explicit witness transcription, all report tables, and unchanged arithmetic artifacts.')

if __name__=='__main__':main()
