#!/bin/bash
# CPU-only scoring of the SIMOD arm (all source/target block pairs).
#SBATCH -J g4s-score-simod
#SBATCH -p gpu
#SBATCH -w gpu01
#SBATCH -N 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 32G
#SBATCH --time 04:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/score-simod-%j.out
cd /beegfs2/scratch/rreider/genai4simpy
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ONLY_ARMS=simod M=200 WORKERS=15 SCORE_OUT=results/score_simod .venv/bin/python analysis/score_all.py > results/score_simod.log 2>&1
