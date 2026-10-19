#!/bin/bash
# SIMOD baseline: discovery + M pre-simulated logs per block (runs inside an allocation).
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
for b in C B A; do
  [ -f results/simod/$b/simulation.py ] && continue
  rm -rf results/simod/$b; M=${M:-200} .venv-simod/bin/python analysis/simod_baseline.py discover data/fischertechnik_lab_$b/block-$b.csv $b \
      > logs/simod_$b.log 2>&1 || echo "SIMOD $b failed"
done
for f in data/holdout/block-H*.csv; do h=$(basename $f .csv); h=${h#block-}
  [ -f results/simod/$h/simulation.py ] && continue
  rm -rf results/simod/$h; M=${M:-200} .venv-simod/bin/python analysis/simod_baseline.py discover $f $h > logs/simod_$h.log 2>&1 || echo "SIMOD $h failed"
done
