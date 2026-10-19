#!/bin/bash
# Self-contained batch: vLLM server + resumed runs + SIMOD + scoring, all in ONE job.
# The server is stopped as soon as the LLM work is done, so the GPU is never held idle,
# and no work depends on an interactive session staying alive.
#SBATCH -J g4s-finish
#SBATCH -p gpu
#SBATCH -N 1
#SBATCH --ntasks-per-node 1
#SBATCH --cpus-per-task 16
#SBATCH --mem 64G
#SBATCH --gres=gpu:a100:1
#SBATCH --exclude=gpu02,gpu03
#SBATCH --time 24:00:00
#SBATCH -o /beegfs2/scratch/rreider/genai4simpy/logs/finish-%j.out
#SBATCH -e /beegfs2/scratch/rreider/genai4simpy/logs/finish-%j.err

REPO=/beegfs2/scratch/rreider/genai4simpy
cd "$REPO"
. /beegfs1/urz/utils/slurmProlog.sh
unset GOMP_CPU_AFFINITY OMP_PROC_BIND OMP_PLACES
if [[ -n "${MODULESHOME:-}" && -r "${MODULESHOME}/init/bash" ]]; then source "${MODULESHOME}/init/bash"; fi
module load charliecloud
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2

SCRATCH=/beegfs2/scratch/rreider
PORT=41437
LLM_MODEL=Qwen/Qwen3.6-27b
LLM_NAME=qwen3.6-27b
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
    > logs/finish-vllm-$SLURM_JOB_ID.log 2>&1 &
VLLM_PID=$!
cleanup() { kill $VLLM_PID 2>/dev/null; rm -f "$ENDPOINT_FILE"; }
trap cleanup EXIT

echo "[$(date)] SIMOD baseline (CPU, in parallel with the LLM work)"
scripts/run_simod_baseline.sh > logs/simod_all.log 2>&1 &
SIMOD_PID=$!

for i in $(seq 1 720); do
    kill -0 $VLLM_PID 2>/dev/null || { echo "vLLM died"; exit 1; }
    curl -s http://localhost:$PORT/health >/dev/null 2>&1 && break
    sleep 5
done
printf 'VLLM_BASE_URL=http://%s:%s/v1\nVLLM_MODEL=%s\nVLLM_MODEL_REPO=%s\nVLLM_JOB=%s\n' \
    "$(hostname)" "$PORT" "$LLM_NAME" "$LLM_MODEL" "$SLURM_JOB_ID" > "$ENDPOINT_FILE"
echo "[$(date)] vLLM ready ($LLM_NAME)"

# Resume the four runs killed on 2026-10-16 with their original settings (T=0.2, compiler mode).
WAIT=1 LLM_TEMPERATURE=0.2 TAG=isofull RESUME_A=interesting-delectable-nautilus \
    scripts/run_llm_experiments.sh compiler A &
WAIT=1 LLM_TEMPERATURE=0.2 TAG=isosem CONTEXT=user_context_semantics.md \
    RESUME_A=sceptical-chocolate-tamarin RESUME_B=prodigious-translucent-chupacabra RESUME_C=perky-sexy-owl \
    scripts/run_llm_experiments.sh compiler A B C &
wait $(jobs -p | grep -v "^$VLLM_PID$" | grep -v "^$SIMOD_PID$")
echo "[$(date)] LLM runs finished; stopping vLLM to free the GPU"
cleanup

wait $SIMOD_PID
echo "[$(date)] SIMOD finished; scoring"
M=200 WORKERS=14 .venv/bin/python analysis/score_all.py > results/score_all.log 2>&1
echo "[$(date)] done"
. /beegfs1/urz/utils/slurmEpilog.sh
