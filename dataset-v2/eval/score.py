#!/usr/bin/env python3
"""Score model outputs on the held-out eval set with Kubescape.

Usage:
  python3 score.py --pred predictions.jsonl            # lines: {"id": ..., "output": "<model text>"}
  python3 score.py --pred reference                    # sanity check: score the reference answers (expect 100%)
  python3 score.py --pred echo                         # baseline that returns the input unchanged (expect 0%)
Options: --eval eval/eval_set.jsonl  --out report.json

Metrics per row:
  yaml_valid      output parses as exactly one YAML mapping (code fences and <think> blocks are stripped first)
  workload_kept   same kind, metadata.name, container names and images as the input
  targets_pass    none of the targeted controls fail on the output
  no_new_failures every control failing on the output was already failing on the input
  strict          all four of the above
"""
import argparse, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from ksfix import load, scan_texts, pod_spec, containers

def identity(o):
    sp = pod_spec(o) or {}
    return (o.get("kind"), (o.get("metadata") or {}).get("name"),
            tuple((k, c.get("name"), str(c.get("image"))) for k, c in containers(sp)))

def clean(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    m = re.search(r"\x60\x60\x60(?:ya?ml)?\s*\n(.*?)\x60\x60\x60", text, flags=re.S)
    return (m.group(1) if m else text).strip() + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default=os.path.join(HERE, "eval_set.jsonl"))
    ap.add_argument("--pred", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    ev = [json.loads(l) for l in open(a.eval)]
    if a.pred == "reference": pred = {r["id"]: r["reference"] for r in ev}
    elif a.pred == "echo": pred = {r["id"]: r["manifest"] for r in ev}
    else: pred = {d["id"]: d.get("output", "") for d in map(json.loads, open(a.pred))}
    rows, texts = [], {}
    for r in ev:
        out = clean(pred.get(r["id"], ""))
        res = {"id": r["id"], "pair_type": r["pair_type"], "targets": r["targets"], "missing": r["id"] not in pred}
        try:
            o = load(out); res["yaml_valid"] = pod_spec(o) is not None
        except Exception:
            res["yaml_valid"] = False
        res["workload_kept"] = bool(res["yaml_valid"] and identity(o) == identity(load(r["manifest"])))
        if res["yaml_valid"]: texts[r["id"]] = out
        rows.append(res)
    scans = scan_texts(texts) if texts else {}
    for res, r in zip(rows, ev):
        f = scans.get(r["id"])
        if f is None:
            res.update(targets_pass=False, no_new_failures=False, output_failures=None, strict=False)
            continue
        res["output_failures"] = sorted(f)
        res["targets_pass"] = not (set(f) & set(r["targets"]))
        res["no_new_failures"] = set(f) <= set(r["input_failures"])
        res["strict"] = all(res[k] for k in ("yaml_valid", "workload_kept", "targets_pass", "no_new_failures"))
    n = len(rows)
    summ = {k: round(100 * sum(1 for x in rows if x.get(k)) / n, 2) for k in ("yaml_valid", "workload_kept", "targets_pass", "no_new_failures", "strict")}
    per_ctrl = collections.defaultdict(lambda: [0, 0])
    for x in rows:
        for t in x["targets"]:
            per_ctrl[t][1] += 1
            if x.get("output_failures") is not None and t not in x["output_failures"]: per_ctrl[t][0] += 1
    summ["per_control_fixed_pct"] = {k: round(100 * v[0] / v[1], 1) for k, v in sorted(per_ctrl.items())}
    summ["n"] = n; summ["missing_predictions"] = sum(1 for x in rows if x["missing"])
    print(json.dumps(summ, indent=2))
    if a.out: json.dump({"summary": summ, "rows": rows}, open(a.out, "w"), indent=1)

if __name__ == "__main__":
    main()
