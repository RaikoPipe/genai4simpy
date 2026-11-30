#!/bin/bash
# Replication batches for k >= 5 runs per block and context condition (identical configuration
# to the first isolation/ablation runs: Qwen3.6-27B BF16, T=0.2, compiler mode, in-run compiler
# v1). Tests run first (abort before using the GPU); vLLM is stopped as soon as the LLM work
# ends, and the job ends with it. CPU work (extraction, SIMOD, scoring) runs in separate jobs.
#   sbatch --export=ALL,BATCHES="r2 r3"|QUEUE_FILE=<file>,POOL_SIZE=4[,LLM_MODEL=Qwen/Qwen3.8-27b,LLM_NAME=qwen3.8-27b][,CONTEXTS=sem] scripts/batch_replicate.sbatch
#SBATCH -J g4s-replicate
#SBATCH -p gpu
#SBATCH -N 1
#SBATCH --ntasks-per-node 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 64G
#SBATCH --gres=gpu:a100:1
#SBATCH --exclude=gpu02,gpu03
#SBATCH --time 24:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/replicate-%j.out
#SBATCH -e /beegfs2/scratch/rreider/genai4simpy/logs/replicate-%j.err

REPO=/beegfs2/scratch/rreider/genai4simpy
cd "$REPO"
. /beegfs1/urz/utils/slurmProlog.sh
unset GOMP_CPU_AFFINITY OMP_PROC_BIND OMP_PLACES
if [[ -n "${MODULESHOME:-}" && -r "${MODULESHOME}/init/bash" ]]; then source "${MODULESHOME}/init/bash"; fi
module load charliecloud
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
log() { echo "[$(date '+%F %T')] $*"; }

log "tests"
.venv/bin/python -m pytest -q tests > logs/replicate-$SLURM_JOB_ID-tests.log 2>&1 || { log "tests failed - abort"; exit 1; }

SCRATCH=/beegfs2/scratch/rreider
PORT=41437
LLM_MODEL=${LLM_MODEL:-Qwen/Qwen3.6-27b}     # HF repo (BF16 checkpoints fit the A100)
LLM_NAME=${LLM_NAME:-qwen3.6-27b}
ENDPOINT_FILE=$REPO/logs/vllm_endpoint.env
ch-run --bind ${SCRATCH}:/mnt \
    --set-env=LD_LIBRARY_PATH=/usr/local/cuda-13.0/compat:/mnt/vllm/nvml \
    --set-env=HF_HOME=/mnt/vllm/hf --set-env=HF_HUB_OFFLINE=1 \
    --set-env=HOME=/mnt/vllm/chome --set-env=XDG_CACHE_HOME=/mnt/vllm/chome/.cache \
    --set-env=FLASHINFER_WORKSPACE_DIR=/mnt/vllm/chome/.cache/flashinfer \
    --set-env=FLASHINFER_DISABLE_VERSION_CHECK=1 \
    --set-env=VLLM_CACHE_ROOT=/mnt/vllm/chome/.cache/vllm \
    --set-env=TORCHINDUCTOR_CACHE_DIR=/mnt/vllm/chome/.cache/inductor \
    --set-env=TRITON_CACHE_DIR=/mnt/vllm/chome/.cache/triton \
    --set-env=OMP_NUM_THREADS=8 \
    --unset-env=GOMP_CPU_AFFINITY --unset-env=OMP_PROC_BIND --unset-env=OMP_PLACES \
    /beegfs2/scratch/rreider/vllm/vllm-img -- vllm serve "$LLM_MODEL" \
    --served-model-name "$LLM_NAME" --host 0.0.0.0 --port $PORT \
    --gpu-memory-utilization 0.92 --max-model-len 131072 --max-num-seqs 16 \
    --language-model-only --reasoning-parser qwen3 --tool-call-parser qwen3_coder \
    --enable-auto-tool-choice --enable-prefix-caching --safetensors-load-strategy=prefetch \
    --speculative-config '{"method": "mtp", "num_speculative_tokens": 3}' \
    > logs/replicate-vllm-$SLURM_JOB_ID.log 2>&1 &
VLLM_PID=$!
stop_vllm() { kill $VLLM_PID 2>/dev/null; rm -f "$ENDPOINT_FILE"; }
trap stop_vllm EXIT

for i in $(seq 1 720); do
    kill -0 $VLLM_PID 2>/dev/null || { log "vLLM died"; exit 1; }
    curl -s http://localhost:$PORT/health >/dev/null 2>&1 && break
    sleep 5
done
printf 'VLLM_BASE_URL=http://%s:%s/v1\nVLLM_MODEL=%s\nVLLM_MODEL_REPO=%s\nVLLM_JOB=%s\n' \
    "$(hostname)" "$PORT" "$LLM_NAME" "$LLM_MODEL" "$SLURM_JOB_ID" > "$ENDPOINT_FILE"
log "vLLM ready ($LLM_MODEL)"

export LLM_TEMPERATURE=0.2 CODEGEN_CONCURRENCY_JOIN=end RUN_TIMEOUT=${RUN_TIMEOUT:-7h} WAIT=1
# Rolling pool: every (batch, context, block) run is queued; POOL_SIZE run concurrently and a
# finished run's slot is refilled immediately (no batch barrier waiting for stragglers).
# QUEUE_FILE: explicit "<tag> <context file> <block>" lines (e.g. re-runs) instead of BATCHES.
if [[ -n "${QUEUE_FILE:-}" ]]; then cat "$QUEUE_FILE"; else
for batch in ${BATCHES:-r2}; do
    for b in A B C; do
        for c in ${CONTEXTS:-full sem}; do
            [[ $c == full ]] && echo "${batch}full user_context.md $b" || echo "${batch}sem user_context_semantics.md $b"
        done
    done
done; fi > logs/replicate-$SLURM_JOB_ID-queue.txt
log "queued $(wc -l < logs/replicate-$SLURM_JOB_ID-queue.txt) runs, pool size ${POOL_SIZE:-4}"
xargs -P ${POOL_SIZE:-4} -L 1 bash -c 'TAG=$0 CONTEXT=$1 scripts/run_llm_experiments.sh compiler $2' \
    < logs/replicate-$SLURM_JOB_ID-queue.txt
log "LLM work done; stopping vLLM"
stop_vllm

log "done"
. /beegfs1/urz/utils/slurmEpilog.sh
