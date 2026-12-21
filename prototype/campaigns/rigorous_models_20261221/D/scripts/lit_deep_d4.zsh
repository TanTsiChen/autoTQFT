. ../theory.env
queries=('title "condensation" and title "Levin-Wen"' 'title "noninvertible" and title "lattice"' 'title "history state" or title "circuit-to-Hamiltonian" or title "Feynman-Kitaev"' 'title "two-body" and title "topological"' 'title "lattice" and title "condensation"' 'title "gapped boundary" and title "Hamiltonian"' 'title "domain walls" and title "lattice model"' 'title "history-state" or title "clock Hamiltonian"' 'title "fusion categories" and title "Haagerup"' 'title "Haagerup" and title "wall"')
for i in {1..10}; do
  j=$((i+21))
  /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py inspire "$queries[$i]" --max 70 --abstracts >results/r4/lit$j.log 2>results/r4/lit$j.time
  head -1 results/r4/lit$j.time
  sleep 1.3
done
