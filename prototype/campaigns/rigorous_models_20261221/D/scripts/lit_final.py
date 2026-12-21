"""Narrow priority probes and follow-up on candidate counterexamples via lit.py."""
import budget
import runpy,sys
cli=runpy.run_path('../tools/lit.py')['main']
queries=[
[('abs',s) for s in ['1004.1737','2305.14068','2511.21521','1811.00277','2112.11394']],
[('inspire',s) for s in ['find abstract "frustration-free" and abstract "simulation"','find abstract "two-body" and abstract "gadget"','find abstract "string-net" and abstract "multiplicity"','find title "string-net" and abstract "Hamiltonian"']],
[('arxiv',s) for s in ['all:"frustration-free" AND all:"gadgets"','all:"Hamiltonian" AND (all:"exact locality reduction" OR all:"locality-reducing gadgets" OR all:"perfect gadgets" OR all:"frustration-free gadgets")','all:"Hamiltonian" AND (all:"ground space" OR all:"groundspace") AND (all:"gap-simulation" OR all:"gap-simulations" OR all:"locality reduction")']],
[('arxiv',s) for s in ['all:"half E6" OR all:"E6 subfactor"','all:"Levin-Wen" AND (all:"multiplicities" OR all:"fusion multiplicity" OR all:"Hong")','all:"Hamiltonian" AND all:"ternary" AND (all:"propagation" OR all:"clock" OR all:"history state") AND all:"quantum"']]]
for action,q in queries[int(sys.argv[1])]:
    sys.argv=['../tools/lit.py',action,q,'--max','50']
    print('LOOKUP',action,q,flush=True)
    try:cli()
    except SystemExit as e:print('EXIT',e.code)
    except Exception as e:print('ERROR',str(e))
    sys.stdout.flush()
