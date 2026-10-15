"""Independent replay of saved outputs and generation of the evidence ledger."""
from pathlib import Path
from itertools import product
import json
import hashlib
import re
import numpy as np
import sympy as sp
from exact import su2_fusion, su3_fusion

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'


def read(name):return json.loads((OUT/name).read_text())


def unpack(entries,r):
    n=np.zeros((r,r,r),dtype=np.int64)
    for a,b,c,m in entries:n[a,b,c]=m
    return n


def scalar_associativity(n):
    # Scalar summation, independent of the builder's matrix-contraction checks.
    r=len(n)
    for a,b,c,d in product(range(r),repeat=4):
        assert sum(int(n[a,b,t])*int(n[t,c,d]) for t in range(r))==sum(
                   int(n[b,c,t])*int(n[a,t,d]) for t in range(r))


def evidence_row(name,parent,boundary,b,algebra,grade):
    assert np.array_equal(b@b.T,np.einsum('a,iaj->ij',algebra,parent))
    for i,j in product(range(len(parent)),repeat=2):
        assert np.array_equal(np.einsum('a,b,abc->c',b[i],b[j],boundary),parent[i,j]@b)
    M=int(parent.max());Mp=int(boundary.max());length=sum(algebra)
    gram=b@b.T
    hommax=int(np.einsum('ijl,lk->ijk',parent,gram).max())
    assert Mp<=hommax
    assert Mp<=M*length
    return {'name':name,'rank_parent':len(parent),'rank_boundary':len(boundary),
            'M_parent':M,'M_boundary':Mp,'algebra_length':length,'proposed_bound':M*length,
            'elementary_Hom_bound':hommax,'pass':True,'equality':Mp==M*length,
            'grade':grade}


def main():
    rows=[]
    for record in read('d_even_boundaries.json'):
        k=record['level'];r=record['rank_boundary']
        n=unpack(record['full_fusion'],r);b=np.array(record['induction'],dtype=np.int64)
        a=[int(i in (0,k)) for i in range(k+1)]
        rows.append(evidence_row(f'SU2_{k}:D',su2_fusion(k),n,b,a,'KNOWN_SIMPLE_CURRENT_FAMILY'))
    for record in read('ade_boundaries.json'):
        if record['type']=='D4':continue # Already counted above.
        w=record['witness'];k=record['level'];r=record['rank_boundary']
        n=unpack(w['boundary_fusion'],r);scalar_associativity(n)
        rows.append(evidence_row(f'SU2_{k}:{record["type"]}',su2_fusion(k),n,
                    np.array(w['induction'],dtype=np.int64),w['algebra_multiplicities'],
                    'EXCEPTIONAL_FULL_BOUNDARY_RING'))
    for record in read('exceptional_boundaries.json'):
        if 'boundary_M' not in record:continue
        b=np.array(record['induction'],dtype=np.int64)
        n=unpack(record['boundary_fusion'],b.shape[1]);scalar_associativity(n)
        if record['family']=='G2':parent=unpack(record['fusion'],len(record['labels']))
        else:parent=su3_fusion(record['level'])[1]
        rows.append(evidence_row(f'{record["family"]}_{record["level"]}',parent,n,b,
                                record['algebra'],'EXCEPTIONAL_FULL_BOUNDARY_RING'))
    assert len(rows)==15
    p=read('pointed_boundaries.json')
    assert [(r['lagrangian_count'],r['vacuum_vector_rank']) for r in p[:3]]==[(2,2),(6,5),(30,15)]
    assert p[3]['lagrangian_count']==270>p[3]['bulk_rank']==256
    su2=read('su2_modular_invariants.json')
    d4=next(x for x in su2 if x['level']==4 and x['type']=='D')
    assert (d4['rank_modules'],d4['rank_bimodules'])==(4,8)
    d5=next(x for x in su2 if x['level']==6 and x['type']=='D')
    assert d5['negative_quadratic_form']['value']==-2
    # Exact certificate for sharpness and for the stronger square-root guess's failure.
    sharp=next(x for x in rows if x['name']=='SU2_8:D')
    assert sharp['M_boundary']**2==4>2*sharp['M_parent']**2
    results={'survivor':'C15','distinct_condensations':len(rows),
             'rows':rows,'exceptional_full_boundary_rings':5,
             'simple_current_family_instances':10,
             'warning':'Simple-current instances are theorem-covered; no statistical independence is claimed.',
             'asserted_new':False,'universal_statement_proved':False,
             'scalar_associativity_audited':['SU2_10:E6','SU2_28:E8','G2_3','G2_4','SU3_5']}
    (OUT/'flagship_evidence.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    counts={'SU2_modular_invariants':len(su2),'WZW_invariant_fixtures':len(read('wzw.json')),
            'SU3_full_fusion_levels':list(range(1,10)),
            'SU3_21_scope':'dimensions, twists, conformal branching; no full fusion tensor',
            'conformal_SU3_embeddings':len(read('conformal_embeddings.json')),
            'TY_fixtures':len(read('tambara_yamagami.json')),
            'finite_groups':len(read('groups.json')),'full_double_fusion':['S3'],
            'pointed_binary_layers':[1,2,3,4],'canon_rings':read('canon_audit.json')['count'],
            'pentagons_recomputed':False,'generic_algebra_structures_solved':False,
            'generic_modular_invariant_classification_performed':False,
            'card_count':21}
    (OUT/'coverage.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')
    text=(ROOT/'CARDS.md').read_text()
    headings=re.findall(r'^## (C\d\d) .+ — (REFUTED|KNOWN|TRIVIAL|SURVIVES)$',text,re.M)
    assert [x[0] for x in headings]==[f'C{i:02d}' for i in range(1,22)]
    verdict_counts={key:sum(v==key for _,v in headings)
                    for key in ['REFUTED','KNOWN','TRIVIAL','SURVIVES']}
    assert verdict_counts=={'REFUTED':14,'KNOWN':3,'TRIVIAL':3,'SURVIVES':1}
    for section in re.split(r'^## C\d\d ',text,flags=re.M)[1:]:
        for field in ['**GUESS.**','**Smallest CASE','**Exact cheap test.**','**Verdict.**']:
            assert field in section
    message=(ROOT/'final_message.txt').read_text()
    assert len(message)<4000
    assert re.findall(r'^C\d\d ',message,re.M)==[f'C{i:02d} ' for i in range(1,22)]
    tex=(ROOT/'FLAGSHIP.tex').read_text()
    assert '\\begin{conjecture}' in tex and '\\end{document}' in tex
    bibliography=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    for group in re.findall(r'\\cite\{([^}]+)\}',tex):
        assert set(group.split(','))<=bibliography
    (OUT/'document_audit.json').write_text(json.dumps({
        'card_count':len(headings),'verdict_counts':verdict_counts,
        'four_required_fields_present':True,'final_message_characters':len(message),
        'final_message_has_one_line_per_card':True,'tex_citations_resolve_in_source':True,
        'not_a_TeX_compilation_check':True},indent=2)+'\n')
    sources={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((ROOT/'scripts').glob('*.py'))}
    (OUT/'source_hashes.json').write_text(json.dumps(sources,indent=2,sort_keys=True)+'\n')
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(OUT.glob('*.json')) if p.name!='manifest.json'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'passed':True,'condensations':15,'exceptional':5,
                      'C15_saturated_cases':sum(x['equality'] for x in rows),'coverage':counts},indent=2))


if __name__=='__main__':main()
