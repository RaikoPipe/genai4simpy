#!/bin/bash
# CPU-only final scoring: frozen pipeline outputs (in-run compiler v1) and post-hoc compiler v2.
#SBATCH -J g4s-score-final
#SBATCH -p gpu
#SBATCH -w gpu01
#SBATCH -N 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 48G
#SBATCH --time 12:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/score-final-%j.out
cd /beegfs2/scratch/rreider/genai4simpy
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
echo "[$(date)] frozen scoring"
M=${M:-100} WORKERS=15 SCORE_OUT=results/final_v1 .venv/bin/python analysis/score_all.py > results/final_v1.log 2>&1
echo "[$(date)] post-hoc compiler v2"
M=${M:-100} WORKERS=15 SCORE_OUT=results/final_v2 .venv/bin/python analysis/score_v2.py > results/final_v2.log 2>&1
echo "[$(date)] done"
