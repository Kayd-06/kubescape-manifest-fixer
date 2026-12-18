#!/bin/bash
# Resumable driver: alternates tuned (LoRA) and base in 50-row chunks so partial results stay paired.
# Both use qwen3.5-4b-Q4_K_M.gguf, chat mode, thinking off, same decoding as the Gemma baseline. Safe to re-run.
cd /workspace/kubescape-fixer/qwen-eval
L=../baseline-run/llama/llama-b13304
P=../dataset-v2/baseline_pack
R=results; mkdir -p $R
CUR=""
start_server() { # $1 = tuned|base
  [ "$CUR" = "$1" ] && return 0
  pkill -f "llama-server -m qwen3.5-4b-Q4_K_M.gguf" ; sleep 3
  if [ "$1" = tuned ]; then LORA="--lora lora-a32e3352-f16.gguf"; else LORA=""; fi
  nohup $L/llama-server -m qwen3.5-4b-Q4_K_M.gguf $LORA -c 65536 --parallel 4 -t 8 --cache-ram 0 -ctxcp 0 --host 127.0.0.1 --port 8090 --jinja --no-webui > server_$1.log 2>&1 &
  for i in $(seq 120); do curl -sf 127.0.0.1:8090/health >/dev/null && { CUR=$1; return 0; }; sleep 2; done; echo "server $1 failed"; exit 1
}
cnt() { python3 -c "import json,sys; print(len({json.loads(l)['id'] for l in open(sys.argv[1])}))" $1 2>/dev/null || echo 0; }
for s in eval_set eval_real; do
  while true; do
    nt=$(cnt $R/tuned_preds_$s.jsonl); nb=$(cnt $R/base_preds_$s.jsonl)
    [ "$nt" -ge 300 ] && [ "$nb" -ge 300 ] && break
    if [ "$nt" -le "$nb" ] && [ "$nt" -lt 300 ]; then m=tuned; else m=base; fi
    start_server $m
    venv/bin/python run_preds_qwen.py $P/$s"_requests.jsonl" $R/$m"_preds_"$s.jsonl --mode chat --workers 4 --limit 50
    echo "CHUNK $m $s $(date -Is)"
  done
  for m in tuned base; do
    (cd ../dataset-v2 && python3 eval/score.py --eval eval/$s.jsonl --pred ../qwen-eval/$R/$m"_preds_"$s.jsonl --out ../qwen-eval/$R/$m"_"$s.json > ../qwen-eval/$R/$m"_"$s.stdout.txt 2>&1)
    echo "SCORED $m $s $(date -Is)"
  done
done
pkill -f "llama-server -m qwen3.5-4b-Q4_K_M.gguf"
echo ALLDONE
