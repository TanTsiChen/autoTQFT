. ../theory.env
queries=(
'abstract "string-net" and (abstract "gapped boundary" or abstract "domain walls" or abstract "bimodule")'
'(abstract "Haagerup" and (abstract "boundary" or abstract "lattice" or abstract "Morita" or abstract "algebra" or abstract "condensation"))'
'abstract "non-invertible" and (abstract "lattice model" or abstract "lattice models" or abstract "lattice Hamiltonian")'
'(abstract "two-body" or abstract "2-local" or abstract "two-local") and (abstract "string-net" or abstract "gapped boundary" or abstract "domain walls" or abstract "Levin-Wen" or abstract "quantum double")'
'abstract "condensation" and (abstract "tunneling matrix" or abstract "tunnelling matrix" or abstract "domain wall")'
'(abstract "history state" or abstract "frustration-free") and (abstract "upper bound" or abstract "lower bound") and abstract "gap"'
'abstract "string-net" and (abstract "defect" or abstract "domain wall" or abstract "boundaries")'
)
for i in {1..7}; do
    /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py inspire "$queries[$i]" --max 110 --abstracts >results/r4/lit$i.log 2>results/r4/lit$i.time
    head -1 results/r4/lit$i.time
    sleep 1.3
done
for i in 'string-net gapped boundary domain wall exactly solvable Levin-Wen lattice' 'two-body Hamiltonian string-net domain wall gapped boundary topological order' 'Haagerup Morita bimodule fusion category domain wall'; do
    j=$((${j:-7}+1))
    /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py crossref "$i" --max 45 >results/r4/lit$j.log 2>results/r4/lit$j.time
    head -1 results/r4/lit$j.time
    sleep 1.3
done
