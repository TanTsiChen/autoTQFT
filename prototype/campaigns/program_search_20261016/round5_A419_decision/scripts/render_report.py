"""Build a standalone TeX deliverable from the editable sections and tables."""
from pathlib import Path
import re
from common import ROOT

template=ROOT/'scripts'/'report_template.tex'
if not template.exists():
    source=(ROOT/'A419_DECISION.tex').read_text()
    assert r'\input{sections/audit.tex}' in source
    template.write_text(source)

def expand(text):
    # The template uses IfFileExists only to wrap generated table inputs.
    text=re.sub(r'\\IfFileExists\{([^}]+)\}\{\\input\{([^}]+)\}\}\{\}',
                lambda m:expand((ROOT/m[2]).read_text()) if (ROOT/m[1]).exists() else '',text)
    text=re.sub(r'\\input\{([^}]+)\}',lambda m:expand((ROOT/m[1]).read_text()),text)
    return text

result=expand(template.read_text())
assert r'\input{' not in result and r'\IfFileExists' not in result
(ROOT/'A419_DECISION.tex').write_text(result)
print('Standalone report:',len(result),'characters')
