#!/bin/bash
# Runs on the rented machine. Usage: bash gpu/remote.sh setup | smoke | run bf16 6 25 | run int4 4 9 12   (version, copies side by side, most minutes, only the first N families)
set -uo pipefail; cd "$(dirname "$0")/.."; export HF_HOME=/root/hf PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false; if [ $1 = setup ]; then HF_TOKEN=$(cat /root/hf_token); else export HF_HUB_OFFLINE=1; fi   # the key is used for the download only, then deleted; nothing after that goes online
PY=${PY:-$(for p in python3 /opt/venv/bin/python /opt/conda/bin/python; do $p -c 'import torch' 2>/dev/null && echo $p && break; done)}; [ -z "$PY" ] && { echo "no python with torch on the host; use the image's container"; docker ps -a 2>/dev/null; exit 1; }
mkdir -p logs results
case $1 in
 setup) $PY -c 'import torch;print(torch.__version__,torch.cuda.is_available(),torch.cuda.get_device_name(0))'
   $PY -m pip install -q --break-system-packages transformers==4.57.6 accelerate bitsandbytes einops timm sentencepiece pillow requests pandas pyarrow huggingface_hub hf_transfer 2>&1 | tail -3
   HF_TOKEN=$HF_TOKEN HF_HUB_ENABLE_HF_TRANSFER=1 $PY -c 'from huggingface_hub import snapshot_download as s;print(s("bharatgenai/Patram1.5-7B"))' & a=$!; $PY benchmark.py --fetch & b=$!
   wait $a && rm -f /root/hf_token && echo "Patram ready, key deleted"; wait $b ;;
 smoke) PATRAM_QUANT=${2:-bf16} $PY speed.py ;;
 run) q=$2; n=$3; m=${4:-25}; f=${5:-}; t=$(date +%s); export PATRAM_QUANT=$q PY   # answers are saved one by one, so running it again carries on from where it stopped
   for k in $(seq 0 $((n-1))); do timeout ${m}m bash -c "\$PY evaluate.py --run --shard $k/$n ${f:+--first $f --variants full}; ${f:+exit}
     [ $k = 0 ] && \$PY copies.py --read; \$PY benchmark.py --run --shard $k/$n" >logs/$q-$k.log 2>&1 & done; wait
   echo "$q shards=$n seconds=$(( $(date +%s)-t ))" | tee -a results/wall_times.txt; grep -h ERROR logs/$q-*.log; $PY evaluate.py ${f:+--first $f --variants full} | grep -A6 "=== patram15-"; [ -z "$f" ] && $PY benchmark.py; true ;;
 hard) for k in 0 1 2 3; do PATRAM_QUANT=${2:-bf16} timeout ${3:-14}m $PY evaluate.py --run --split hard --variants full --shard $k/4 >logs/hard-${2:-bf16}-$k.log 2>&1 & done; wait ;;   # the 12 families photographed badly
esac
