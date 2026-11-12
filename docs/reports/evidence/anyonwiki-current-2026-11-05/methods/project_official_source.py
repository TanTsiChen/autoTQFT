"""Literal data projection for staging; no scalar recognition or category calculation."""
from pathlib import Path
import gzip,hashlib,json,sys

raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='f77aa97e3c7984ad5617b10f6b6942b0d46f7cd0'
source=json.loads(raw);alphabet={}
for category in source['data'].values():
    assert category['base_field']=='QQBar'
    for table in ('f_symbols','r_symbols'):
        for key,identifier in category[table].items():
            number=category['numeric_'+table][key];token=(identifier,tuple(number))
            if token not in alphabet:
                alphabet[token]={'qqb_id':identifier,'numeric':number,'source':{
                    'uuid':category['uuid'],'anyonwiki_code':category['anyonwiki_code'],
                    'table':table,'coordinate':key}}
projection={'source_commit':'b106858d88b3ff29b01ebc859bafbd04ab736bc1',
            'source_git_blob':'f77aa97e3c7984ad5617b10f6b6942b0d46f7cd0',
            'source_sha256':hashlib.sha256(raw).hexdigest(),'entries':list(alphabet.values()),
            'scope':'Literal projection of published scalar identifiers, numeric displays and their source coordinates. Untrusted candidate alphabet; not verified categories or a source-equivalence claim.'}
encoded=json.dumps(projection,separators=(',',':')).encode()
assert hashlib.sha256(encoded).hexdigest()=='b7f550ed28fa976df19fee7b49d5a133f485c91324f322ecf6c7c0ef9f0a131f'
with Path(sys.argv[2]).open('xb') as stream:stream.write(gzip.compress(encoded,mtime=0))
print(json.dumps({'entries':len(alphabet),'uncompressed_sha256':hashlib.sha256(encoded).hexdigest()}))
