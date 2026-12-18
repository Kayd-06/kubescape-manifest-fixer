#!/usr/bin/env python3
"""Resumable inference for Qwen3.5-4B base / LoRA against local llama-server.
Same decoding as the Gemma baseline (temperature 0, top_k 1, max_tokens 4096, seed 0).
--mode chat : OpenAI chat endpoint with the request's messages, thinking disabled (enable_thinking=false)
--mode raw  : /completion endpoint with the request's plain 'prompt' string (exact training-format prompt, no chat template)
Writes {"id","output"} lines to OUT; per-row meta to OUT.meta.jsonl."""
import json, time, argparse, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser()
ap.add_argument("req"); ap.add_argument("out")
ap.add_argument("--mode", choices=["chat", "raw"], required=True)
ap.add_argument("--limit", type=int, default=0); ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--port", type=int, default=8090)
ap.add_argument("--ids", default="")
a = ap.parse_args()
reqs = [json.loads(l) for l in open(a.req)]
if a.ids: keep=set(a.ids.split(",")); reqs=[r for r in reqs if r["id"] in keep]
done = set()
try:
    for l in open(a.out):
        try: done.add(json.loads(l)["id"])
        except Exception: pass
except FileNotFoundError: pass
todo = [r for r in reqs if r["id"] not in done]
if a.limit: todo = todo[:a.limit]
print(f"total={len(reqs)} done={len(done)} todo={len(todo)}", flush=True)
lock = threading.Lock()
base = f"http://127.0.0.1:{a.port}"
def run(r):
    if a.mode == "chat":
        url = base + "/v1/chat/completions"
        body = {"model": "qwen3.5-4b", "messages": r["messages"], "temperature": 0, "top_k": 1,
                "max_tokens": 4096, "seed": 0, "cache_prompt": False,
                "chat_template_kwargs": {"enable_thinking": False}}
    else:
        url = base + "/completion"
        body = {"prompt": r["prompt"], "temperature": 0, "top_k": 1, "n_predict": 4096, "seed": 0,
                "cache_prompt": False}
    t = time.time()
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(req, timeout=7200)); break
        except Exception as e:
            print("retry", r["id"], e, flush=True); time.sleep(5)
    else:
        return
    if a.mode == "chat":
        out = d["choices"][0]["message"]["content"] or ""
        fin = d["choices"][0].get("finish_reason"); u = d.get("usage") or {}
        pin, pout = u.get("prompt_tokens"), u.get("completion_tokens")
    else:
        out = d.get("content") or ""
        fin = d.get("stop_type"); pin, pout = d.get("tokens_evaluated"), d.get("tokens_predicted")
    tm = d.get("timings") or {}
    meta = {"id": r["id"], "secs": round(time.time() - t, 1), "finish": fin, "in": pin, "out": pout, "timings": tm}
    with lock:
        with open(a.out, "a") as f: f.write(json.dumps({"id": r["id"], "output": out}) + "\n")
        with open(a.out + ".meta.jsonl", "a") as f: f.write(json.dumps(meta) + "\n")
    print(f"{r['id']} {meta['secs']}s fin={fin} in={pin} out={pout} tg={tm.get('predicted_per_second',0):.1f}t/s", flush=True)
with ThreadPoolExecutor(a.workers) as ex: list(ex.map(run, todo))
print("finished", flush=True)
