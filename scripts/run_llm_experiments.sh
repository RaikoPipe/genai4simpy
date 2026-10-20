#!/bin/bash
# Run the pipeline on blocks in parallel against the vLLM server in logs/vllm_endpoint.env.
# Usage: scripts/run_llm_experiments.sh [llm|compiler] [blocks...]
#        RESUME_A=<run-name> ... resumes that block's run directory instead of starting a new one.
#        CONTEXT=user_context_semantics.md selects the context file per block (default user_context.md);
#        TAG=<label> is added to the log file name.
MODE=${1:-llm}; shift
BLOCKS=${@:-A B C}
cd "$(dirname "$0")/.."
# Cap BLAS/OpenMP threads: several clients per node otherwise exhaust OpenBLAS buffers.
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-2} OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} MKL_NUM_THREADS=${MKL_NUM_THREADS:-2}
mkdir -p logs/runs
for b in $BLOCKS; do
  var=RESUME_$b; extra=""; [ -n "${!var}" ] && extra="--resume-run ${!var}"
  # RUN_TIMEOUT (e.g. 5h): SIGTERM after this wall-clock time; run_info.json records 'interrupted'.
  CODEGEN_MODE=$MODE nohup timeout -s TERM ${RUN_TIMEOUT:-0} .venv/bin/python experiment.py \
      -d data/fischertechnik_lab_$b/block-$b.csv -n 1 \
      --context-file data/fischertechnik_lab_$b/${CONTEXT:-user_context.md} $extra \
      > logs/runs/${TAG:+${TAG}_}${MODE}_${b}_$(date +%H%M%S).log 2>&1 &
  echo "block $b ($MODE): pid $! $extra"
done

# Keep the Slurm step alive when launched via srun (WAIT=1).
[ "${WAIT:-0}" = "1" ] && wait
