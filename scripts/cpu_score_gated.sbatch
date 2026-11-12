#!/bin/bash
# CPU-only scoring of the gated step-5 replication (analysis/score_gated_runs.py).
#SBATCH -J g4s-score-gated
#SBATCH -p gpu
#SBATCH -w gpu01
#SBATCH -N 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 48G
#SBATCH --time 12:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/score-gated-%j.out
cd /beegfs2/scratch/rreider/genai4simpy
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GENAI_SKIP_DEFAULT_INIT=1
M=${M:-100} WORKERS=15 .venv/bin/python analysis/score_gated_runs.py
