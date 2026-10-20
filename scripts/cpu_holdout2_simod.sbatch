#!/bin/bash
# CPU-only: tier-2 hold-out extraction (rules frozen at tag holdout2-freeze) + SIMOD baselines.
#SBATCH -J g4s-simod
#SBATCH -p gpu
#SBATCH -w gpu01
#SBATCH -N 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 48G
#SBATCH --time 24:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/cpu-simod-%j.out
cd /beegfs2/scratch/rreider/genai4simpy
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
echo "[$(date)] tier-2 extraction"; TIER=2 .venv/bin/python analysis/extract_holdout_blocks.py
echo "[$(date)] SIMOD one-shot + optimised"; MODES="discover optimise" scripts/run_simod_baseline.sh
echo "[$(date)] done"
