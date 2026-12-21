"""Follow particularly relevant citation hits from lit_round2.py."""
import budget, runpy,sys
cli=runpy.run_path('../tools/lit.py')['main']
queries=[
[('abs',q) for q in ['1804.11084','2306.13739','2506.05323','1810.06528','2607.16857','1110.6583','2308.13277','0710.5761','1106.6033']],
[('arxiv',q) for q in ['all:"gap-simulation" OR all:"gap simulation" OR all:"locality reduction"','all:"frustration free" AND (all:"exact simulation" OR all:"perturbative gadgets" OR all:"Hamiltonian simulation")','(all:"topological order" OR all:"string-net") AND (all:"nonperturbative" OR all:"non-perturbative") AND (all:"gadgets" OR all:"two-body" OR all:"2-local")','all:"fusion multiplicity" AND (all:"string net" OR all:"Levin-Wen" OR all:"string-net")','(all:"string-net" AND all:"recoupling") OR (all:"Hong" AND all:"string-net")']],
[('cites','1804.11084'),('cites','0907.2204'),('cites','2506.05323')]]
for action,q in queries[int(sys.argv[1])]:
    sys.argv=['../tools/lit.py',action,q,'--max','100']
    print('LOOKUP',action,q,flush=True)
    try: cli()
    except SystemExit as e: print('EXIT',e.code)
    except Exception as e: print('ERROR',str(e))
    sys.stdout.flush()
