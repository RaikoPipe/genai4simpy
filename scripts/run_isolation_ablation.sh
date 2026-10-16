#!/bin/bash
# Model-isolation + context-ablation batch (assessment §4.3/§4.6) plus the SIMOD baseline, in ONE
# Slurm step (this cluster does not start a second step inside the allocation).
# The step must outlive the runs, so each launcher waits for its own runs (WAIT=1).
cd "$(dirname "$0")/.."
WAIT=1 LLM_TEMPERATURE=0.2 TAG=isofull scripts/run_llm_experiments.sh compiler A B C &
WAIT=1 LLM_TEMPERATURE=0.2 TAG=isosem CONTEXT=user_context_semantics.md scripts/run_llm_experiments.sh compiler A B C &
scripts/run_simod_baseline.sh > logs/simod_all.log 2>&1 &
wait
