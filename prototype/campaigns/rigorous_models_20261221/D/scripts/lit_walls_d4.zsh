. ../theory.env
queries=('inspire|title "Brauer-Picard"' 'inspire|title "tunneling" and title "domain walls"' 'inspire|title "modular invariants" and title "Haagerup"' 'inspire|title "topological" and title "domain walls"' 'crossref|Brauer Picard ring domain walls Haagerup noninvertible bimodule composition' 'crossref|Haagerup modular invariants distinct gapped domain walls tunneling matrix' 'crossref|Haagerup subfactor fusion 2-category noninvertible defect')
for i in {1..7}; do
  j=$((38+i))
  /usr/bin/time -l "$AUTOTQFT_PYTHON" -B ../tools/lit.py "${queries[$i]%%|*}" "${queries[$i]#*|}" --max 50 --abstracts >results/r4/lit$j.log 2>results/r4/lit$j.time
  head -1 results/r4/lit$j.time
  sleep 1.3
done
