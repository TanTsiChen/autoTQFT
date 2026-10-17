"""Record evidence levels, input integrity, and basic deliverable consistency."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
literature = ROOT / 'results/literature'
sources = [
    dict(id='CD1996', title='Conjugacy class lengths of metanilpotent groups',
         evidence='full PDF read, including visual inspection of formula pages 126-128',
         files=['cd1996.pdf', 'cd1996.txt'],
         used=['Example 2 construction', 'Theorem 1 metanilpotent upper bound']),
    dict(id='ADP2021', title="On Huppert's Rho-Sigma Conjecture", evidence='full PDF read',
         files=['character_paper.pdf', 'character_paper.txt'],
         used=['Theorems A and B', 'Example 1.1', 'conditional asymptotic existence versus reported finite computation']),
    dict(id='NP2014', title='Graphs attached to simple Frobenius-Perron dimensions of an integral fusion category',
         evidence='full PDF read', files=['natale_pacheco.pdf', 'natale_pacheco.txt'],
         used=['Theorems 1.1 and 1.2 component bounds', 'Theorem 2.5 class-size graph bound', 'Proposition 8.3 untwisted prime-set identity']),
    dict(id='DN2017', evidence='abstract read only', files=['dong_natale_abs.html'],
         used=['related almost square-free modular category classification; not a rho-sigma bound']),
    dict(id='DNS2019', evidence='abstract read only', files=['dong_natale_sun_abs.html'],
         used=['tensor-prime N-Ising categories; not dimension prime graphs']),
    dict(id='Bettio2026', evidence='metadata verified; full mathematical text inaccessible',
         files=['class_crossref.html', 'bettio_elsevier.html', 'bettio_openalex.html'],
         doi='10.1016/j.jalgebra.2025.12.007', used=[]),
    dict(id='Bettio2026Corrigendum', evidence='metadata verified; full mathematical text inaccessible',
         files=['bettio_erratum.html', 'bettio_correction_elsevier.html', 'bettio_correction_openalex.html'],
         doi='10.1016/j.jalgebra.2026.04.019', used=[]),
]
for source in sources:
    source['file_sha256'] = {f: hashlib.sha256((literature / f).read_bytes()).hexdigest()
                             for f in source['files']}
metadata = [json.loads(p.read_text()) for p in sorted(literature.glob('*.metadata.json'))]
audit = dict(sources=sources, retrieval_records=metadata,
             novelty='No priority assertion. Failed searches are unresolved.',
             unverified=['Exact all-group scope and corrected statement of Bettio 2026.',
                         'No post-2021 best-known character bound certified.',
                         'Reported character ratio >2.999 not recomputed.'],
             proved_here=['Explicit double ratio 29/13.', 'Literal Casolo-Dolfi double ratio 289/114.',
                          'Dimension-set equality for diagonal coprime abelian semidirect products.',
                          'Unconditional double ratios tend to 3; coefficient 3 sharp for metanilpotent doubles.'])
(ROOT / 'results/literature_audit.json').write_text(json.dumps(audit, indent=2) + '\n')

tex = (ROOT / 'A619_DECISION.tex').read_text()
labels = set(re.findall(r'\\label\{([^}]+)\}', tex))
refs = set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}', tex))
assert refs <= labels
citations = set(re.findall(r'\\bibitem\{([^}]+)\}', tex))
uses = set(re.findall(r'\\cite(?:\[[^]]+\])?\{([^}]+)\}', tex))
assert uses <= citations
stack = []
for match in re.finditer(r'\\(begin|end)\{([^}]+)\}', tex):
    kind, env = match.groups()
    if kind == 'begin':
        stack.append(env)
    else:
        assert stack.pop() == env
assert not stack and tex.rstrip().endswith('\\end{document}')
assert 'Final verdict: KILLED.' in tex
message = (ROOT / 'final_message.txt').read_text()
assert len(message) < 3500
before = json.loads((ROOT / 'results/input_hashes_before.json').read_text())
after = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in (ROOT / 'inputs').rglob('*') if p.is_file()}
assert before == after
for result in ['verification', 'counterexample', 'cd_literal_n3', 'cd_asymptotic',
               'psl2_extremal', 'equality_checks']:
    json.loads((ROOT / 'results' / (result+'.json')).read_text())
record = dict(inputs_unchanged=True, input_file_count=len(before),
              latex_references_resolved=True, latex_environments_balanced=True,
              final_message_characters=len(message),
              script_files=sorted(p.name for p in (ROOT / 'scripts').glob('*.py')),
              status='artifact consistency checks passed')
(ROOT / 'results/artifact_audit.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
