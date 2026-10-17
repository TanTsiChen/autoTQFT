"""Save reproducible full-text query hits; a research index, not an exact test."""
from pathlib import Path
import json,re

base=Path('results/literature')
queries={
 'A901':('schopieray_norm.txt',r'Theorem 4\.13|square-free norm'),
 'A902':('ng_schauenburg_exponent.txt',r'Theorem 9\.2|cyclic subgroups'),
 'A902_classification':('jordan_larson.txt',r'Theorem 1\.1|anisotropic'),
 'A903':('morrison_snyder.txt',r'Theorem 1\.2|cyclotomic field'),
 'A903_update':('gannon_schopieray_yadav.txt',r'Theorem 7\.2|Conjecture 4\.5'),
 'A904':('rowell_tuba.txt',r'Theorem 2\.1|po\(A\) ≤ 5'),
 'A905':('nayak_review.txt',r'Fibonacci|golden ratio'),
 'A906':('rowell_tuba.txt',r'imprimitive|primitive'),
 'A907':('gannon_schopieray_yadav.txt',r'Remark 6\.4|stretched HI'),
 'A908':('schopieray_neargroup.txt',r'Lemma 2\.6|two-dimension fusion rings'),
 'A909':('eno_wgt.txt',r'Theorem 1\.6|Theorem 9\.2|Question 2'),
 'A909_census':('multfree_tables.txt',r'correctness|completeness|assumption'),
 'A910':('izumi_neargroup.txt',r'Theorem 10\.19|10\. The case'),
 'A911':('davydov_algebras.txt',r'Theorem 3\.5\.1|agh,f'),
 'A912':('eno_wgt.txt',r'Definition 1\.1|Question 2'),
}
records=[]
for card,(file,query) in queries.items():
    lines=(base/file).read_text().splitlines()
    hits=[]
    for i,line in enumerate(lines):
        if re.search(query,line,re.I):
            hits.append({'line':i+1,'excerpt':'\n'.join(lines[max(0,i-2):i+5])})
    records.append({'card':card,'file':file,'regex':query,'hits':hits})
(base/'fulltext_search_hits.json').write_text(json.dumps(records,indent=2,ensure_ascii=False))
(base/'excluded_retrievals.json').write_text(json.dumps([
 {'file':'fibonacci_quantum.pdf','arxiv':'1311.5452','status':'wrong identifier, unrelated polymer miscibility paper; NOT evidence; retained for retrieval transparency'},
 {'arxiv':'2608.14972','status':'search result explicitly marked withdrawn; NOT used for any mathematical assertion'},
 {'source':'probe_google.raw','status':'redirect shell, not a successful content search'},
 {'source':'probe_semantic.raw','status':'HTTP 429; not a successful search'},
 {'source':'initial arXiv HTML query','status':'timeout recorded in network_probe.json; later API and listing retrievals succeeded'}
],indent=2))
print('Indexed',len(records),'full-text query groups')
