"""Run the program's cached lit.py CLI in one process to respect its rate limit."""
import budget
import runpy, sys
args=sys.argv[:]
cli=runpy.run_path('../tools/lit.py')['main']
batches=[
[('inspire','find title Haagerup'),('inspire','find title "string-net" and abstract "two-body"'),
 ('crossref','Haagerup topological order string-net Hamiltonian'),
 ('crossref','exact two-body Hamiltonian string-net spectral gap')],
[('arxiv','all:Haagerup AND (all:Hamiltonian OR all:"string-net" OR all:"topological order")'),
 ('arxiv','all:"string-net" AND all:"two-body"'),('arxiv','all:"string-net" AND (all:"circuit-to-Hamiltonian" OR all:"history state" OR all:gadget)')],
[('inspire','find abstract "two-body" and abstract "topological order"'),
 ('inspire','find abstract "Haagerup" and (abstract "lattice" or abstract "topological")'),
 ('crossref','quantum circuit Hamiltonian two-local frustration-free string-net parent PEPS'),
 ('inspire','find title "string-net" and abstract "circuit"')],
[('cites','1107.2697'),('cites','1407.4829')],
[('abs','0901.1333'),('abs','1107.2697'),('abs','1407.4829'),('abs','2401.02368')]]
batches.extend([
[('arxiv','all:"string net" AND (all:"history state" OR all:"two-local" OR all:"2-local" OR all:"two body")'),
 ('arxiv','all:"circuit-to-Hamiltonian" AND (all:"topological order" OR all:"topological phase")'),
 ('arxiv','all:"pulse clock" AND (all:"domain wall" OR all:"Hamiltonian")'),
 ('arxiv','all:"Haagerup" AND (all:"Levin-Wen" OR all:"string net" OR all:"two-body")')],
[('abs',n) for n in ['2004.07045','2309.00343','2110.03532','2412.19657','2601.20012','2110.02020']],
[('abs',n) for n in ['0806.4583','1002.0420','1609.08571','2506.05323','2007.00670']],
[('arxiv','all:"topological order" AND (all:"non-perturbative gadget" OR all:"two-local Hamiltonian" OR all:"2-local Hamiltonian")'),
 ('arxiv','all:"string-net" AND (all:"parent Hamiltonian" OR all:"perturbative gadget")'),
 ('arxiv','all:"clock Hamiltonian" AND (all:"pulse" OR all:"domain wall")')],
[('arxiv','all:"frustration-free" AND (all:"two-local" OR all:"2-local" OR all:"two-body") AND (all:"topological" OR all:"string-net")'),
 ('arxiv','all:"quantum 2-SAT" AND (all:"clock" OR all:"qudit")'),
 ('abs','1712.07395'),('abs','2210.06796')]
])
for act,q in batches[int(args[1])]:
    print('LOOKUP',act,q,flush=True)
    sys.argv=['../tools/lit.py',act,q,'--max','50']
    try: cli()
    except SystemExit as e: print('EXIT',e.code)
    except Exception as e: print('ERROR',str(e))
    finally: sys.argv=args
    sys.stdout.flush()
