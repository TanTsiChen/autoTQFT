"""Validate the final source deliverables; does not claim a TeX compilation."""
from common import ROOT, OUT, save
from pathlib import Path
import hashlib
import json
import os
import re


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
    source = (ROOT / 'K8_AUDIT.tex').read_text()
    text = re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}', '', source, flags=re.S)
    text = re.sub(r'(?<!\\)%[^\n]*', '', text)
    # Scan TeX escapes as tokens, so escaped braces/dollars are not delimiters.
    tokens = re.findall(r'\\[A-Za-z]+|\\[^A-Za-z]|[{}$]|[^\\{}$]+', text)
    braces, math = [], []
    for token in tokens:
        if token == '{':
            braces.append(token)
        elif token == '}':
            assert braces, 'Unmatched closing brace'
            braces.pop()
        elif token in ('\\[', '\\('):
            assert not math, ('Nested math delimiter', token)
            math.append(token)
        elif token in ('\\]', '\\)'):
            assert math and math.pop() == {'\\]': '\\[', '\\)': '\\('}[token]
        elif token == '$':
            if math and math[-1] == '$':
                math.pop()
            else:
                assert not math, 'Dollar inside display math'
                math.append('$')
    assert not braces and not math
    envs, environment_count = [], 0
    for kind, name in re.findall(r'\\(begin|end)\{([^}]+)\}', source):
        if kind == 'begin':
            envs.append(name)
            environment_count += 1
        else:
            assert envs and envs.pop() == name, ('Environment mismatch', name)
    assert not envs
    labels = re.findall(r'\\label\{([^}]+)\}', text)
    assert len(labels) == len(set(labels))
    refs = re.findall(r'\\(?:eqref|ref|pageref)\{([^}]+)\}', text)
    assert set(refs) <= set(labels)
    bib = re.findall(r'\\bibitem(?:\[[^]]*\])?\{([^}]+)\}', text)
    cites = [key.strip() for group in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}', text)
             for key in group.split(',')]
    assert set(cites) <= set(bib) and len(bib) == len(set(bib))
    assert source.count('\\begin{document}') == source.count('\\end{document}') == 1
    assert not any(typo in source for typo in (',quad', ',+rather', '$+in'))
    final = (ROOT / 'final_message.md').read_text()
    assert len(final) < 2500 and 'Verdict: PARTIALLY CONFIRMED.' in final
    assert '[ ]' not in (ROOT / 'TODO.md').read_text()
    assert '71 known' in final and 'V_1 = 0' in final
    continuation = json.loads((OUT / 'continuation_run.json').read_text())
    for name, checksum in continuation['retained_result_sha256'].items():
        assert sha(ROOT / name) == checksum, ('Saved result changed', name)
    for name, checksum in continuation['new_results'].items():
        assert sha(OUT / name) == checksum, ('Continuation result changed', name)
    assert sha(ROOT / 'scripts/continuation_checks.py') == continuation['script_sha256']
    original = json.loads((OUT / 'run.json').read_text())
    for group in ('input_sha256', 'script_sha256'):
        for name, checksum in original[group].items():
            assert sha(ROOT / name) == checksum, ('Original evidence changed', name)
    build_log = (OUT / 'latex_build.log').read_text()
    assert 'Operation not permitted' in build_log
    paths = ['K8_AUDIT.tex', 'final_message.md', 'TODO.md', 'README.rst',
             'scripts/continuation_checks.py', 'scripts/verify_documents.py']
    save('document_validation.json', {
        'environment': os.environ['CONDA_DEFAULT_ENV'], 'source_checks_passed': True,
        'balanced_braces_and_math': True, 'matching_environments': environment_count,
        'labels_resolved': True, 'citation_keys_resolved': sorted(set(cites)),
        'final_message_characters': len(final), 'all_TODO_items_completed': True,
        'all_retained_evidence_hashes_unchanged': True,
        'artifact_sha256': {name: sha(ROOT / name) for name in paths},
        'tex_compilation': {'status': 'BLOCKED_BEFORE_TEX_EVALUATION',
                            'error': 'Sandbox filesystem permissions: Operation not permitted (os error 1)',
                            'log': 'results/latex_build.log', 'pdf_produced': False,
                            'rendered_layout_verified': False},
        'scope': 'Source validation is not a successful TeX compilation or visual layout check.'})
    print('PASS: TeX source structure, references, citations, final-message length, TODO and evidence hashes.')
    print('LIMITATION: optional TeX compilation/rendering blocked by sandbox filesystem permissions.')


if __name__ == '__main__':
    main()
