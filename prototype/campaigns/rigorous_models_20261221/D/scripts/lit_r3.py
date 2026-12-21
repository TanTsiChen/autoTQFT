"""Focused arXiv metadata checks. Store unedited Atom replies in D."""
import budget,sys,pathlib,urllib.request as url,urllib.parse,time,xml.etree.ElementTree as xml
batches=[
['ti:"near-group" OR ti:"near group" OR all:"Izumi-Xu"','all:"near-group" AND (all:"quantum group" OR all:"double" OR all:"modular")','all:"4442" AND (all:subfactor OR all:fusion)'],
['(all:"near-group" OR all:"Izumi-Xu" OR all:"2221" OR all:"4442") AND (all:"Hamiltonian" OR all:"string-net" OR all:"Levin-Wen")','(all:"string net" OR all:"topological order") AND (all:"two body" OR all:"two-local" OR all:"2-local" OR all:"history state")','(all:recoupling OR all:"F-symbols" OR all:"F-moves") AND (all:"quantum circuit" OR all:"quantum gates" OR all:"near-group")'],
['(all:"clock" OR all:"history state") AND (all:"spectral gap" OR all:"upper bound") AND (all:"circuit-to-Hamiltonian" OR all:"Feynman-Kitaev")','all:"history states" AND (all:"clock graph" OR all:"gapless" OR all:"spacetime" OR all:"spectral gap")','all:"string-net" AND (all:"two-body" OR all:"two-local" OR all:"gadget" OR all:"circuit-to-Hamiltonian")']]
for ix in map(int,sys.argv[1:]):
 for j,q in enumerate(batches[ix]):
    print('QUERY',ix,j,q,flush=True)
    path=pathlib.Path(f'litcache/r3/{ix}_{j}.xml')
    if not path.exists():
        loc='https://export.arxiv.org/api/query?'+urllib.parse.urlencode(dict(search_query=q,max_results=80))
        try:
            with url.urlopen(loc,timeout=27) as r:data=r.read(4000000)
            xml.fromstring(data)
            path.write_bytes(data)
        except Exception as e:print('ERROR',str(e),flush=True)
        time.sleep(3.25)
    if not path.exists():continue
    root=xml.fromstring(path.read_bytes())
    print('total',root.findtext('{*}totalResults'))
    for e in root.findall('{*}entry'):
        print(e.findtext('{*}id').split('/abs/')[-1],' '.join(e.findtext('{*}title').split()))
