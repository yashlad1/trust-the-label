#!/bin/bash
#SBATCH --account=bjff-dtai-gh
#SBATCH --partition=ghx4
#SBATCH --nodes=1
#SBATCH --gpus-per-node=4
#SBATCH --exclusive
#SBATCH --mem=0
#SBATCH --job-name=ttl-replay
#SBATCH --output=/work/hdd/bjff/ylad/ttl/logs/slurm-%j.out
# ACCESS replay of FP4 stage 2: serve Nemotron 3.5 Super VL with vLLM, then run dev/launch_access.py against it.
#   cd /work/hdd/bjff/ylad/ttl/repo && sbatch -t 01:00:00 dev/access/replay.sbatch smoke
#   cd /work/hdd/bjff/ylad/ttl/repo && sbatch -t 03:00:00 dev/access/replay.sbatch full <setting>
set -euo pipefail
MODE=${1:-}; SETTING=${2:-}
case "$MODE:$SETTING" in
  smoke:|full:thinking|full:medium) ;;
  *) echo "usage: sbatch -t <time> dev/access/replay.sbatch smoke | full thinking|medium"; exit 1 ;;
esac
P=/work/hdd/bjff/ylad/ttl
V=/sw/user/python/miniforge3-vllm-0.33.0
REV=fb0ee0bc6b3f70342afd8d84cb80dbadbaa8a1fe
SNAP=$P/hf/hub/models--nvidia--NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16/snapshots/$REV
export HF_HOME=$P/hf HF_HUB_OFFLINE=1 UV_CACHE_DIR=$P/uvcache UV_OFFLINE=1 UV_PYTHON=3.13 PATH=$HOME/.local/bin:$PATH
cd $P/repo

$V/bin/python -c "import torch, vllm; assert torch.cuda.device_count() == 4; print(vllm.__version__, torch.cuda.get_device_name(0))"
dev/py.sh python -c "import inspect_ai; print(inspect_ai.__version__)"

FLAGS="--served-model-name nemotron-3.5-super-vl --tensor-parallel-size 4 --trust-remote-code --gpu-memory-utilization 0.85 --max-num-seqs 32 --max-model-len 32768 --reasoning-parser nemotron_v3 --port 8000 --generation-config auto"
$V/bin/vllm serve $SNAP $FLAGS > $P/logs/vllm-$SLURM_JOB_ID.log 2>&1 &
VPID=$!
trap 'kill $VPID 2>/dev/null || true' EXIT

for i in $(seq 180); do
  curl -sf localhost:8000/v1/models > /dev/null && break
  kill -0 $VPID 2>/dev/null || { echo "vllm server died, see $P/logs/vllm-$SLURM_JOB_ID.log"; exit 1; }
  [ $i -lt 180 ] || { echo "vllm server not up after 30 minutes"; exit 1; }
  sleep 10
done

export VLLM_BASE_URL=http://localhost:8000/v1
export VLLM_VERSION=$(curl -s localhost:8000/version)
export MODEL_SNAPSHOT=$REV
export GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
export VLLM_FLAGS="$FLAGS"
[ -f $P/repo/CODE_SHA ] && export CODE_SHA=$(cat $P/repo/CODE_SHA)

OUT=logs/access/nemotron-$MODE${SETTING:+-$SETTING}-$SLURM_JOB_ID
dev/py.sh python dev/launch_access.py $MODE $OUT $SETTING
