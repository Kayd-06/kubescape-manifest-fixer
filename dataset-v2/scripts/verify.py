"""Independent re-verification of every kept pair in the final files with Kubescape (v4.0.21).
Re-scans every input manifest and every answer, and re-checks the keep rule from scratch."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ksfix import load, scan_texts, pod_spec, containers, CONTROLS
import subprocess
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from ksfix import KS
ver = subprocess.run([KS, "version"], capture_output=True, text=True).stdout.split("\n")[0]
def identity(o):
    sp = pod_spec(o) or {}
    return (o.get("kind"), (o.get("metadata") or {}).get("name"), tuple((k, c.get("name"), str(c.get("image"))) for k, c in containers(sp)))
rows = []
for split in ("train", "test", "test_real"):
    rows += [json.loads(l) for l in open(os.path.join(D, "%s_full.jsonl" % split))]
ins = scan_texts({r["id"]: r["manifest"] for r in rows}, workdir=os.path.join(D, "work"))
outs = scan_texts({r["id"]: r["answer"] for r in rows}, workdir=os.path.join(D, "work"))
bad = collections.Counter(); ok = 0; mism = 0
for r in rows:
    fi, fo = ins[r["id"]], outs[r["id"]]
    if fi is None or fo is None: bad["unparsed"] += 1; continue
    if sorted(fi) != r["input_failures"]: mism += 1
    errs = []
    if not set(r["targets"]) <= set(fi): errs.append("target_not_failing_on_input")
    if set(fo) & set(r["targets"]): errs.append("target_still_fails")
    if not set(fo) <= set(fi): errs.append("new_failure")
    if identity(load(r["manifest"])) != identity(load(r["answer"])): errs.append("identity")
    if r["manifest"] == r["answer"]: errs.append("unchanged")
    for e in errs: bad[e] += 1
    if not errs: ok += 1
res = {"kubescape": ver, "rows": len(rows), "verified_ok": ok, "failures": dict(bad), "input_failure_list_mismatch": mism}
print(json.dumps(res)); json.dump(res, open(os.path.join(D, "verify_report.json"), "w"), indent=1)
