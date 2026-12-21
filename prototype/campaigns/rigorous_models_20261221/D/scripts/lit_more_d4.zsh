. ../theory.env
queries=(
'inspire|title "Haagerup"'
'inspire|title "string-net"'
'inspire|title "gapped boundaries"'
'inspire|title "non-invertible" and title "lattice"'
'inspire|title "domain walls" and title "topological"'
'inspire|title "history states"'
'openalex|gapped boundary Levin-Wen domain wall topological string-net exactly solvable'
'openalex|noninvertible domain walls lattice models topological phases two-body string-net'
'openalex|Haagerup Morita Lagrangian algebra domain walls'
'openalex|two-body exact gadgets two-local gapped frustration-free Hamiltonian string-net'
'arxiv|all:"string-net" AND (all:"domain wall" OR all:"gapped boundary" OR all:"two-body")'
)
for i in {1..11}; do
    j=$((i+10))
    /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py "${queries[$i]%%|*}" "${queries[$i]#*|}" --max 80 --abstracts >results/r4/lit$j.log 2>results/r4/lit$j.time
    head -1 results/r4/lit$j.time
    sleep 1.3
done
