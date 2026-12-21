"""Extra INSPIRE title/abstract queries. Cache successful replies in D."""
import budget,sys,pathlib,urllib.request as url,urllib.parse,time,json
qs=['title "string-net" and (title fluxon or title excitations or title degeneracies or title spectrum)',
    'abstract "near-group" and (abstract "lattice" or abstract "quantum group" or abstract "Hamiltonian")',
    'abstract "two-body" and (abstract "string-net" or abstract "Levin-Wen" or abstract "topological order")',
    'title "history state" or title "Feynman-Kitaev" or title "circuit-to-Hamiltonian"',
    'abstract "string-net" and (abstract multiplicity or abstract qudit or abstract "two-local" or abstract gadgets)',
    'title "near-group" or title "near group" or abstract "Izumi-Xu"']
for ix in map(int,sys.argv[1:]):
 q=qs[ix]
 print('QUERY',q,flush=True)
 path=pathlib.Path(f'litcache/r3/inspire{ix}.json')
 if not path.exists():
    loc='https://inspirehep.net/api/literature?'+urllib.parse.urlencode(dict(q=q,fields='titles,arxiv_eprints,dois',size=50))
    try:
        with url.urlopen(loc,timeout=15) as r:data=r.read(4000000)
        json.loads(data)
        path.write_bytes(data)
    except Exception as e:print('ERROR',str(e),flush=True)
    time.sleep(1)
 if not path.exists():continue
 data=json.loads(path.read_bytes())['hits']
 print('total',data['total'])
 for ent in data['hits']:
    f=ent['metadata']
    print((f.get('arxiv_eprints') or f.get('dois') or [{}])[0].get('value'),f['titles'][0]['title'])
