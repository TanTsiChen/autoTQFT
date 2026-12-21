"""Crossref title/bibliographic searches for model and comparator prior art."""
import budget,sys,pathlib,urllib.request as url,urllib.parse,time,json
qs=['near-group fusion categories Drinfeld center near-group categories rank 4 Izumi',
    'near-group fusion categories Klein four modular data quantum groups subfactors',
    'near-group fusion category string-net Hamiltonian anyons two-body lattice Izumi',
    'two-local Hamiltonian construction string-net history state gapped topological order',
    'history state Hamiltonians spectral gap upper bounds biased clocks circuit-to-Hamiltonian',
    'F-symbols recoupling quantum circuits fusion multiplicity near-group Cuntz',
    'two-body Hamiltonian topological order exact Levin Wen string-net gadgets']
for ix in map(int,sys.argv[1:]):
 q=qs[ix]
 print('QUERY',q,flush=True)
 path=pathlib.Path(f'litcache/r3/cross{ix}.json')
 if not path.exists():
    loc='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':q,'select':'title,DOI','rows':32})
    try:
        with url.urlopen(loc,timeout=18) as r:data=r.read(4000000)
        json.loads(data)
        path.write_bytes(data)
    except Exception as e:print('ERROR',str(e),flush=True)
    time.sleep(1.15)
 if not path.exists():continue
 for x in json.loads(path.read_bytes())['message']['items']:
    print(x.get('DOI'),*x.get('title',[]))
