"""Check read-only inputs, source hashes, TeX structure, and final-message limits.

This is an artifact check, not a verifier of the mathematical proofs or of
the inaccessible corrigendum. Run with python in instrMCPdev.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import sys
import sympy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    before = json.loads((OUT/'input_hashes_before.json').read_text())
    after = {str(p.relative_to(ROOT)): digest(p)
             for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}
    assert before == after, 'Input tree changed'
    (OUT/'input_hashes_after.json').write_text(json.dumps(after,indent=2)+'\n')
    final = (ROOT/'final_message.txt').read_text()
    assert len(final) < 3000
    assert 'in progress' not in final.lower()
    tex = (ROOT/'A619P_DECISION.tex').read_text()
    envs = []
    for match in re.finditer(r'\\(begin|end)\{([^}]+)\}',tex):
        op, name = match.groups()
        if op == 'begin':
            envs.append(name)
        else:
            assert envs and envs.pop() == name, ('Unbalanced environment',name)
    assert not envs
    labels = re.findall(r'\\label\{([^}]+)\}',tex)
    assert len(labels) == len(set(labels))
    refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex)
    assert not set(refs)-set(labels)
    bib = set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    citations = {key.strip() for x in re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}',tex)
                 for key in x.split(',')}
    assert not citations-bib
    records = []
    for path in sorted((OUT/'literature').glob('*.metadata.json')):
        meta = json.loads(path.read_text())
        if 'file' in meta:
            assert digest(ROOT/meta['file']) == meta['sha256'], path
        records.append(meta)
    source_audit = {
        'as_of':'2026-10-17',
        'critical_status': {
            'Bettio_original': 'Original all-group claim confirmed by Turull zbMATH review; paper body not retrieved.',
            'Bettio_corrigendum': 'Bibliography verified; mathematical correction inaccessible. Corrected scope unresolved.',
            'all_nonabelian_group_double_case': 'Conditional in this audit, not asserted open in the literature.',
            'metanilpotent_double_case': 'Unconditional, including all twists, using Casolo-Dolfi 1996.'},
        'verified_fulltext_sources': [
            {'file':'inputs/results/literature/cd1996.pdf','use':'Nonabelian metanilpotent strict coefficient 3; Theorem 1.'},
            {'file':'inputs/results/literature/natale_pacheco.pdf','use':'Theorems 1.1-1.3; Lemma 8.2, Proposition 8.3, Proposition 10.4.'},
            {'file':'results/literature/gnn.pdf','use':'TY center dimensions, Proposition 4.1; modular crossed equivariantizations, Proposition 5.1 and Section 5.1.'},
            {'file':'results/literature/nikshych.pdf','use':'Non-group-theoretical Hopf examples of dimension 4p^2, Corollary 4.6.'},
            {'file':'results/literature/naidu_rowell.pdf','use':'Dimension <36 group-theoretical, Proposition 4.13; SU(3)_3 nongroup-theoretical, Example 4.14.'},
            {'file':'results/literature/etingof_gelaki.pdf','use':'Lemma 1.2 square divisibility; Theorem 1.4 double simple dimensions divide Hopf dimension.'},
            {'file':'results/literature/eno_weakly.pdf','use':'Theorem 2.11(i): FPdim(C)/FPdim(X)^2 integral.'},
            {'file':'results/literature/ng_schauenburg.pdf','use':'Theorem 8.4: exponent and global-dimension prime sets.'},
            {'file':'results/literature/dong_natale_vendramin.pdf','use':'Small-dimension Frobenius results; no support-count deduction used.'}],
        'secondary_sources': [
            {'file':'results/literature/bettio_original_zbl_record.html','use':'Original claim, reviewer Alexandre Turull, timestamp 2026-02-06 before corrigendum.'},
            {'file':'results/literature/bettio_corr_crossref.html','use':'Corrigendum title, DOI, volume, pages, correction relationship.'},
            {'file':'results/literature/bettio_paper_crossref.html','use':'Original title, DOI, volume, pages.'},
            {'file':'results/literature/class2007_zbl.html','use':'Historical all-group coefficient 5, not coefficient 3 minus 1.'},
            {'file':'results/literature/he_zb.html','use':'Restricted coefficient 3 results; not used for strict universal inequality.'}],
        'excluded_or_limited_sources': [
            {'file':'results/literature/ns.pdf','reason':'Mistargeted retrieval: Goff-Mason-Ng, not Ng-Schauenburg; not used as NS citation.'},
            {'file':'results/literature/eg.pdf','reason':'Mistargeted retrieval: Etingof-Varchenko; not used as EG citation.'},
            {'file':'results/literature/subclass2026.pdf','reason':'Sub-class sizes are different invariants despite similar rho-star notation; not used.'},
            {'file':'results/literature/rank_finiteness.pdf','reason':'Broader Cauchy theorem, redundant for the integral case; not needed.'}],
        'honesty_limits': [
            'Search challenges, unrelated results, empty citation sets and failed retrievals are not absence evidence.',
            'No full corrected Bettio theorem or corrected scope has been verified.',
            'The literal conjecture is killed by pointed categories; nonpointed repair is a separate question.',
            'No general product closure follows merely from the scalar bounds.',
            'No smallest open integral modular category has been identified.',
            'No full spectrum of Nikshych centers or general TY-action centers has been computed.'],
        'retrievals':records}
    for section in ('verified_fulltext_sources','secondary_sources','excluded_or_limited_sources'):
        for item in source_audit[section]:
            assert (ROOT/item['file']).is_file(), item
            item['sha256'] = digest(ROOT/item['file'])
    (OUT/'literature_audit.json').write_text(json.dumps(source_audit,indent=2)+'\n')
    checks = json.loads((OUT/'family_checks.json').read_text())
    assert not checks['pointed_counterexample']['literal_bound_holds']
    assert checks['pointed_counterexample']['repaired_bound_holds']
    assert checks['binary_abelian_twists']['cocycles_checked'] == 128
    assert checks['type_A']['exact_fundamental_scan']['pairs_checked'] == 225
    status = {'passed':True, 'time_utc':datetime.now(timezone.utc).isoformat(),
              'conda_environment':os.environ['CONDA_DEFAULT_ENV'],
              'python':sys.version, 'sympy':sympy.__version__,
              'inputs_unchanged':True, 'input_file_count':len(after),
              'final_message_characters':len(final),
              'tex_environments_balanced':True, 'tex_references_resolved':True,
              'tex_source_sha256':digest(ROOT/'A619P_DECISION.tex'),
              'family_results_sha256':digest(OUT/'family_checks.json'),
              'source_retrieval_count':len(records),
              'corrigendum_mathematics_verified':False}
    (OUT/'artifact_audit.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(status,indent=2))


if __name__ == '__main__':
    main()
