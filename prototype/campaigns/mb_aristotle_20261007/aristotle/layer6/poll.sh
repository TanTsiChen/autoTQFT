#!/bin/zsh
<activate the local Python environment>
P=<aristotle-project-id>
T=$1; cont=0
cd $AUTOTQFT_WORK/multiplicity-budget/aristotle/layer6
while true; do
  s=$(timeout 120 aristotle tasks $P 2>&1 | grep "^$T" | awk '{print $NF}')
  echo "$(date +%m-%d\ %H:%M) $T $s" >> poll.log
  case "$s" in
    IN_PROGRESS|QUEUED|"") sleep 1200;;
    OUT_OF_BUDGET)
      timeout 600 aristotle download $P --destination result-$T.tar.gz >/dev/null 2>&1
      if [ $cont -ge 1000 ]; then echo "final: $s (continue cap)"; break; fi
      cont=$((cont+1))
      aristotle continue $P "continue: fill the remaining sorry budget_core_N_ge_five in Budget.lean under the same no-loophole rules as the budget task (only propext, Classical.choice, Quot.sound; no native_decide in the dependency chain); keep researching; resources are unlimited, keep building the needed theory (no statement or definition changes; no axioms, admit, opaque, implemented_by, native_decide or added hypotheses; everything builds)." >/dev/null 2>&1
      sleep 30
      T=$(timeout 120 aristotle tasks $P 2>&1 | grep -m1 -E '^[0-9a-f]{8}-' | awk '{print $1}')
      echo "$(date +%m-%d\ %H:%M) continued as $T" >> poll.log;;
    *) timeout 600 aristotle download $P --destination result-final.tar.gz 2>&1 | tail -1; echo "final: $s task $T"; break;;
  esac
done
