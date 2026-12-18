"""Stage 1 (v2): normalise + de-duplicate both corpora (v1 fixtures and real-world), harden every source, scan originals and hardened versions."""
import glob, os, json, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ksfix import *
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(D, "work"), exist_ok=True)
src, origin = {}, {}
for pat, tag in ((os.path.join(D, "../corpus/*.yaml"), "fixture"), (os.path.join(D, "corpus_real/*.yaml"), "real")):
    for f in sorted(glob.glob(pat)):
        try: o = load(open(f).read())
        except Exception: continue
        if pod_spec(o) is None: continue
        t = dump(o)
        if t in src: continue
        name = os.path.basename(f) if tag == "fixture" else "real/" + os.path.basename(f)
        src[t] = name; origin[name] = tag
orig = {v: k for k, v in src.items()}
hard = {k: dump(harden(load(v), CONTROLS)) for k, v in orig.items()}
r_h = scan_texts(hard, workdir=os.path.join(D, "work")); r_o = scan_texts(orig, workdir=os.path.join(D, "work"))
print("unique sources", len(orig), collections.Counter(origin.values()))
for tag in ("fixture", "real"):
    ks = [k for k in orig if origin[k] == tag]
    print(tag, "hardened clean", sum(1 for k in ks if r_h[k] == {}), "unparsed", sum(1 for k in ks if r_h[k] is None or r_o[k] is None))
    print(tag, "original failures", sorted(collections.Counter(c for k in ks if r_o[k] for c in r_o[k]).items()))
    print(tag, "residual after hardening", sorted(collections.Counter(c for k in ks if r_h[k] for c in r_h[k]).items()))
json.dump({"orig": orig, "hard": hard, "r_h": r_h, "r_o": r_o, "origin": origin}, open(os.path.join(D, "work/stage1.json"), "w"))
