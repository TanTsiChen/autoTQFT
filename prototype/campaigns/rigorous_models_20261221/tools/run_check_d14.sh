#!/bin/bash
: "${PYTHON:=python}"  # use the local research environment
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
cd "$(dirname "$0")/.."
L=tools/logs
/usr/bin/time -l "$PYTHON" -u tools/check_d14_contacts.py --skip-h3 --nrand 300 --full 0 > $L/check_d14_main.log 2>&1
/usr/bin/time -l "$PYTHON" -u tools/check_d14_contacts.py --skip-h3 --adverse perturb --max-words 40 --full 0 > $L/check_d14_adv_perturb.log 2>&1
/usr/bin/time -l "$PYTHON" -u tools/check_d14_contacts.py --skip-h3 --adverse drop --max-words 40 --full 0 > $L/check_d14_adv_drop.log 2>&1
/usr/bin/time -l "$PYTHON" -u tools/check_d14_contacts.py --skip-h3 --no-dual --max-words 40 --full 0 > $L/check_d14_nodual.log 2>&1
/usr/bin/time -l "$PYTHON" -u tools/check_d14_contacts.py --skip-h3 --max-words 1 --full 1 > $L/check_d14_full.log 2>&1
echo ALLDONE >> $L/check_d14_main.log
