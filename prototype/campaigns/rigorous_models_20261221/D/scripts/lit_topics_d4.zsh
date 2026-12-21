. ../theory.env
queries=('Haagerup Izumi topological boundary condensation interface' 'Haagerup invertible domain wall bimodule category F symbols lattice' 'non-invertible defects Haagerup string-nets' 'two-local Hamiltonian clock gap upper bound history states' 'local Hamiltonian upper bound spectral gap correlations ground state' 'nonperturbative two-body gadgets exact topological order quantum doubles gapped boundaries' 'gapped domain walls Levin Wen exactly solvable Hamiltonian anyon condensation')
for i in {1..7}; do
  j=$((i+31))
  /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py crossref "$queries[$i]" --max 32 >results/r4/lit$j.log 2>results/r4/lit$j.time
  head -1 results/r4/lit$j.time
  sleep 1.3
done
