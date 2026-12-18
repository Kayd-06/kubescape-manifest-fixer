"""Write upload-ready JSONL files, eval sets and the baseline inference pack from work/rows.json (v2)."""
import json, os, random, collections
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(os.path.join(D, "work/rows.json")))
os.makedirs(os.path.join(D, "eval"), exist_ok=True); os.makedirs(os.path.join(D, "baseline_pack"), exist_ok=True)

def w(path, items):
    with open(os.path.join(D, path), "w") as f:
        for it in items: f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(path, len(items))

def prompt(r): return r["system"] + "\n\n" + r["user"]
def write_split(name, R):
    w("%s_prompt_completion.jsonl" % name, [{"prompt": prompt(r), "completion": r["answer"]} for r in R])
    w("%s_messages.jsonl" % name, [{"messages": [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"]},
                                                 {"role": "assistant", "content": r["answer"]}]} for r in R])
    w("%s_alpaca.jsonl" % name, [{"instruction": r["system"] + " " + r["user"].split("\n\n", 1)[0], "input": r["user"].split("\n\n", 1)[1],
                                  "output": r["answer"]} for r in R])
    w("%s_full.jsonl" % name, R)
write_split("train", rows["train"])
write_split("test", rows["test"])
write_split("test_real", rows["test_real"])

def stratified(test, n, per_ctrl, seed):
    rng = random.Random(seed); test = list(test); rng.shuffle(test)
    # spread pair types: interleave so the fill step is not dominated by regressions
    chosen = []
    ids = set()
    for cid in sorted({t for r in test for t in r["targets"]}):
        for r in [r for r in test if cid in r["targets"] and r["id"] not in ids][:per_ctrl]:
            ids.add(r["id"]); chosen.append(r)
    by_type = collections.defaultdict(list)
    for r in test:
        if r["id"] not in ids: by_type[r["pair_type"]].append(r)
    order = ["full_fix", "partial_fix", "regression"]
    i = 0
    while len(ids) < n and any(by_type.values()):
        t = order[i % 3]; i += 1
        if by_type[t]:
            r = by_type[t].pop(); ids.add(r["id"]); chosen.append(r)
    return [r for r in test if r["id"] in ids]

def ev_rows(ev):
    return [{"id": r["id"], "origin": r["origin"], "pair_type": r["pair_type"], "targets": r["targets"], "input_failures": r["input_failures"],
             "system": r["system"], "user": r["user"], "prompt": prompt(r), "manifest": r["manifest"], "reference": r["answer"]} for r in ev]
ev = stratified(rows["test"], 300, 12, 42)
evr = stratified(rows["test_real"], 300, 12, 43)
w("eval/eval_set.jsonl", ev_rows(ev))
w("eval/eval_real.jsonl", ev_rows(evr))
for name, E in (("eval_set", ev), ("eval_real", evr)):
    print(name, "pair types", dict(collections.Counter(r["pair_type"] for r in E)))
    print(name, "targets", sorted(collections.Counter(t for r in E for t in r["targets"]).items()))
    # baseline inference pack: one request per line, chat format + flat prompt
    w("baseline_pack/%s_requests.jsonl" % name, [{"id": r["id"], "messages": [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"]}],
                                                 "prompt": prompt(r)} for r in E])
    with open(os.path.join(D, "baseline_pack/%s_prompts.txt" % name), "w") as f:
        for r in E:
            f.write("===== ID: %s =====\n%s\n\n" % (r["id"], prompt(r)))
