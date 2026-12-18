#!/usr/bin/env python3
"""Optional helper: send the eval prompts to any OpenAI-compatible chat endpoint and write predictions.
Not run by the dataset build. Usage:
  BASE_URL=https://api.example.com/v1 API_KEY=... MODEL=... \
  python3 run_baseline.py eval_set_requests.jsonl base_preds_eval_set.jsonl
Output lines: {"id": "...", "output": "<raw model text>"}  -> score with ../eval/score.py --pred <file>
"""
import json, os, sys, time, urllib.request
inp, out = sys.argv[1], sys.argv[2]
done = set()
if os.path.exists(out):
    done = {json.loads(l)["id"] for l in open(out)}
with open(out, "a") as f:
    for line in open(inp):
        r = json.loads(line)
        if r["id"] in done: continue
        body = json.dumps({"model": os.environ["MODEL"], "messages": r["messages"], "temperature": 0, "max_tokens": 4096}).encode()
        req = urllib.request.Request(os.environ["BASE_URL"].rstrip("/") + "/chat/completions", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["API_KEY"]})
        for attempt in range(5):
            try:
                txt = json.load(urllib.request.urlopen(req, timeout=300))["choices"][0]["message"]["content"]; break
            except Exception as e:
                print("retry", r["id"], e, file=sys.stderr); time.sleep(5 * (attempt + 1)); txt = ""
        f.write(json.dumps({"id": r["id"], "output": txt}) + "\n"); f.flush()
