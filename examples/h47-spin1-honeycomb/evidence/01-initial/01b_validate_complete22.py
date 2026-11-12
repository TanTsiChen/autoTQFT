# Correct the reference interpreter's requirement for Python int state labels.
# Original failed before any solve. Preserve the frozen originals and failed command.
from pathlib import Path
p=Path('01_validate_complete22.py')
s=p.read_text().replace("p.open('xb').write(b)","(p.read_bytes()==b or (_ for _ in ()).throw(AssertionError('frozen input changed'))) if p.exists() else p.open('xb').write(b)")
s=s.replace("tuple(digits(rows[col:col+1],8)[0])","tuple(int(x) for x in digits(rows[col:col+1],8)[0])")
s=s.replace("'source_binding.json'","'source_binding_v2.json'")
exec(compile(s,str(p)+'[int-label revision]', 'exec'))
