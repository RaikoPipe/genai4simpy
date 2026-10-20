#!/bin/bash
# SIMOD baselines (one-shot and optimised) for blocks A/B/C and all hold-out blocks.
# MODES="discover optimise" selects the variants; finished models are skipped.
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
run() {  # mode csv name
  local out=results/simod/$3; [ "$1" = optimise ] && out=$out-opt
  [ -f $out/simulation.py ] && return
  rm -rf $out
  M=${M:-200} .venv-simod/bin/python analysis/simod_baseline.py $1 $2 $3 > logs/simod_$1_$3.log 2>&1 \
      || echo "SIMOD $1 $3 failed"
}
for mode in ${MODES:-discover}; do
  for b in A B C; do run $mode data/fischertechnik_lab_$b/block-$b.csv $b; done
  for f in data/holdout/block-H*.csv data/holdout2/block-G*.csv; do
    [ -f "$f" ] || continue
    h=$(basename $f .csv); run $mode $f ${h#block-}
  done
done
