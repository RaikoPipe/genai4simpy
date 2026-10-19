#!/bin/bash
# CPU-only post-hoc scoring of compiler v2 (no GPU requested).
#SBATCH -J g4s-score-v2
#SBATCH -p gpu
#SBATCH -w gpu01
#SBATCH -N 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 48G
#SBATCH --time 06:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/score-v2-%j.out
cd /beegfs2/scratch/rreider/genai4simpy
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
M=200 WORKERS=15 SCORE_OUT=results/score_all_v2 .venv/bin/python analysis/score_v2.py > results/score_all_v2.log 2>&1
