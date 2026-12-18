"""Generate verified (broken manifest + Kubescape findings) -> fixed manifest pairs (v2: fixtures + real-world sources)."""
import json, os, random, hashlib, sys, copy, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ksfix import *

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = random.Random(20261215)
st = json.load(open(os.path.join(D, "work/stage1.json")))
orig, hard, r_o, r_h, origin = st["orig"], st["hard"], st["r_o"], st["r_h"], st["origin"]
prov = {"real/" + p["file"]: p for p in json.load(open(os.path.join(D, "sources/sources.json")))}

SYSTEM = ("You are a Kubernetes security engineer. You fix Kubescape findings in Kubernetes manifests. "
          "Reply with only the corrected manifest as YAML, with no explanation and no code fences.")

def findings_text(fails, targets):
    lines = []
    for cid in sorted(targets):
        f = fails[cid]
        lines.append("%s %s (severity: %s)" % (cid, f["name"], f["severity"] or "n/a"))
        for h in f["hints"][:6]:
            lines.append("  - " + h)
    return "\n".join(lines)

def user_prompt(manifest, fails, targets):
    return ("Fix these Kubescape findings in the Kubernetes manifest below. Change only what is needed to make the listed "
            "controls pass, and keep the workload's kind, names, images and other settings.\n\n"
            "Findings:\n" + findings_text(fails, targets) + "\n\nManifest:\n" + manifest)

def signature(o):
    def s(x):
        if isinstance(x, dict): return {k: s(v) for k, v in sorted(x.items()) if k not in ("name", "labels", "annotations", "namespace")}
        if isinstance(x, list): return [s(v) for v in x[:1]]
        return type(x).__name__
    return hashlib.md5(json.dumps(s(o), sort_keys=True).encode()).hexdigest()

def identity(o):
    sp = pod_spec(o) or {}
    return (o.get("kind"), (o.get("metadata") or {}).get("name"),
            tuple((k, c.get("name"), str(c.get("image"))) for k, c in containers(sp)))

# ---------- mutations (applied to a hardened manifest) ----------
HOSTPATHS = ["/var/log", "/var/run/docker.sock", "/run/containerd/containerd.sock", "/etc", "/proc", "/var/lib/kubelet", "/", "/dev", "/sys", "/home"]
def _pick(sp, init=False):
    cs = [c for k, c in containers(sp, include_init=init) if k != "ephemeralContainers"]
    return rng.choice(cs) if cs else None

def mut(o, cid):
    sp = pod_spec(o)
    c = _pick(sp)
    if c is None: return False
    s = sc(c)
    if cid in ("C-0004", "C-0050"):
        key = "memory" if cid == "C-0004" else "cpu"
        r = c.get("resources") or {}
        v = rng.random()
        if v < 0.4:
            for sect in ("requests", "limits"): (r.get(sect) or {}).pop(key, None)
        elif v < 0.7: (r.get("limits") or {}).pop(key, None)
        else: (r.get("requests") or {}).pop(key, None)
        for sect in ("requests", "limits"):
            if sect in r and not r[sect]: del r[sect]
        if not r: c.pop("resources", None)
    elif cid == "C-0013":
        v = rng.random()
        if v < 0.35: s["runAsNonRoot"] = False
        elif v < 0.7: s.pop("runAsNonRoot", None); s["runAsUser"] = 0
        else: s.pop("runAsNonRoot", None); s.pop("runAsGroup", None)
    elif cid == "C-0016":
        if rng.random() < 0.6: s["allowPrivilegeEscalation"] = True
        else: s.pop("allowPrivilegeEscalation", None)
    elif cid == "C-0017":
        if rng.random() < 0.6: s["readOnlyRootFilesystem"] = False
        else: s.pop("readOnlyRootFilesystem", None)
    elif cid == "C-0018": c.pop("readinessProbe", None)
    elif cid == "C-0056": c.pop("livenessProbe", None)
    elif cid == "C-0034":
        if rng.random() < 0.6: sp["automountServiceAccountToken"] = True
        else: sp.pop("automountServiceAccountToken", None)
    elif cid == "C-0038":
        v = rng.random()
        if v < 0.4: sp["hostPID"] = True
        elif v < 0.8: sp["hostIPC"] = True
        else: sp["hostPID"] = True; sp["hostIPC"] = True
    elif cid == "C-0041": sp["hostNetwork"] = True
    elif cid == "C-0044":
        ports = [p for p in c.get("ports") or [] if isinstance(p, dict) and isinstance(p.get("containerPort"), int)]
        if ports:
            p = rng.choice(ports); p["hostPort"] = p["containerPort"] if rng.random() < 0.7 else rng.choice([80, 443, 8080, 9100])
        else:
            port = rng.choice([80, 8080, 8443, 3000, 5000, 9090])
            c["ports"] = [{"containerPort": port, "hostPort": port}]
    elif cid in ("C-0045", "C-0048"):
        name = rng.choice(["host-data", "host-vol", "hostfs", "node-logs", "sock", "host-root"])
        if any(isinstance(v, dict) and v.get("name") == name for v in sp.get("volumes") or []) or any(isinstance(m, dict) and str(m.get("mountPath", "")).startswith("/host") for m in c.get("volumeMounts") or []): return False
        path = rng.choice(HOSTPATHS)
        (sp.__setitem__("volumes", sp.get("volumes") or []) or sp["volumes"]).append({"name": name, "hostPath": {"path": path}})
        m = {"name": name, "mountPath": "/host" + (path if path != "/" else "")}
        if cid == "C-0048": m["readOnly"] = True
        elif rng.random() < 0.3: m["readOnly"] = False
        c["volumeMounts"] = (c.get("volumeMounts") or []) + [m]
    elif cid == "C-0046":
        caps = s.setdefault("capabilities", {})
        if not isinstance(caps, dict): return False
        add = caps["add"] = caps.get("add") or []
        for x in rng.sample(INSECURE_CAPS[:-2] + ["NET_ADMIN", "SYS_ADMIN"], rng.choice([1, 1, 2])):
            if x not in add: add.append(x)
    elif cid == "C-0055":
        if rng.random() < 0.5: s.pop("seccompProfile", None)
        else: s["seccompProfile"] = {"type": "Unconfined"}
    elif cid == "C-0057": s["privileged"] = True
    elif cid == "C-0075":
        img = c.get("image")
        if not isinstance(img, str) or "@" in img: return False
        if not is_latest_like(img):
            base = img.rsplit(":", 1)[0] if ":" in img.rsplit("/", 1)[-1] else img
            c["image"] = base + ":latest" if rng.random() < 0.5 else base
        c["imagePullPolicy"] = rng.choice(["IfNotPresent", "IfNotPresent", "Never"])
    if not s and "securityContext" in c: del c["securityContext"]
    return True

MUT_IDS = ["C-0004", "C-0013", "C-0016", "C-0017", "C-0018", "C-0034", "C-0038", "C-0041", "C-0044",
           "C-0045", "C-0046", "C-0048", "C-0050", "C-0055", "C-0056", "C-0057", "C-0075"]
MUT_W = [1, 1.2, 1.2, 1.2, 0.8, 1, 1, 1, 0.9, 1, 1.2, 1, 1, 1.2, 0.8, 1.2, 0.9]


cands = []
N_PARTIAL, N_REGRESS = int(os.environ.get("N_PARTIAL", 4)), int(os.environ.get("N_REGRESS", 14))
skipped = collections.Counter()
for src in sorted(orig):
    if r_h[src] is None or r_o[src] is None: skipped["unparsed"] += 1; continue
    O = load(orig[src]); H = load(hard[src])
    resid = set(r_h[src])                      # controls the fixer cannot fix from the manifest (probes on portless containers)
    fo = {k: v for k, v in (r_o[src] or {}).items()}
    fixable = sorted(set(fo) - resid)
    if fixable:
        cands.append(dict(src=src, kind="full_fix", inp=orig[src], targets=fixable))
        seen = set()
        for _ in range(N_PARTIAL * 3):
            if len(seen) >= N_PARTIAL or len(fixable) < 2: break
            k = rng.choice([1, 1, 2, 2, 3])
            T = tuple(sorted(rng.sample(fixable, min(k, len(fixable) - 1))))
            if T in seen: continue
            seen.add(T); cands.append(dict(src=src, kind="partial_fix", inp=orig[src], targets=list(T)))
    seen = set()
    for _ in range(N_REGRESS * 3):
        if len(seen) >= N_REGRESS: break
        k = rng.choice([1, 1, 1, 2, 2, 3, 4])
        ids = set()
        while len(ids) < k: ids.add(rng.choices(MUT_IDS, MUT_W)[0])
        ids -= resid
        if not ids: continue
        B = copy.deepcopy(H)
        if not all(mut(B, cid) for cid in sorted(ids)): continue
        t = dump(B)
        if t in seen: continue
        seen.add(t); cands.append(dict(src=src, kind="regression", inp=t, targets=None, resid=sorted(resid)))
print("skipped", dict(skipped), "candidates", len(cands), collections.Counter(c["kind"] for c in cands))

need = {i: c["inp"] for i, c in enumerate(cands) if c["kind"] == "regression"}
rin = scan_texts(need, workdir=os.path.join(D, "work"))
for i, c in enumerate(cands):
    c["in_fail"] = rin[i] if c["kind"] == "regression" else (r_o[c["src"]] or {})
    if c["targets"] is None: c["targets"] = sorted(set(c["in_fail"] or {}) - set(r_h[c["src"]]))
    c["out"] = dump(harden(load(c["inp"]), c["targets"])) if c["targets"] else None
outs = {i: c["out"] for i, c in enumerate(cands) if c["out"]}
rout = scan_texts(outs, workdir=os.path.join(D, "work"))

stats = collections.Counter(); keep = []
for i, c in enumerate(cands):
    if not c["targets"] or c["in_fail"] is None: stats["no_fixable_failures_or_unparsed"] += 1; continue
    of = rout.get(i)
    if of is None: stats["output_unparsed"] += 1; continue
    if set(of) & set(c["targets"]): stats["targets_still_fail"] += 1; continue
    if not set(of) <= set(c["in_fail"]): stats["new_failure"] += 1; continue
    if identity(load(c["inp"])) != identity(load(c["out"])): stats["workload_changed"] += 1; continue
    if c["inp"] == c["out"]: stats["no_change"] += 1; continue
    stats["kept"] += 1
    c["out_fail"] = sorted(of); keep.append(c)
print(dict(stats))

# ---------- split ----------
# 1) fixture sources: exactly the v1 procedure (structural groups, seed 7, 10%) -> same held-out fixture sources as v1
fix_src = [s for s in orig if origin[s] == "fixture"]
groups = collections.defaultdict(list)
for s in fix_src: groups[signature(load(orig[s]))].append(s)
g = sorted(groups); random.Random(7).shuffle(g)
test_fix = set()
for k in g:
    if len(test_fix) >= 0.1 * len(fix_src): break
    test_fix.update(groups[k])
sig_test = {signature(load(orig[s])) for s in test_fix}
sig_train = {signature(load(orig[s])) for s in fix_src if s not in test_fix}

# 2) real sources: union-find over (structure signature, project, image repository) so the held-out slice is unseen software
real_src = [s for s in orig if origin[s] == "real"]
parent = {}
def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b): parent[find(a)] = find(b)
COMMON_IMG = {"busybox", "nginx", "alpine", "pause", "debian", "ubuntu", "curl", "bash", "python", "kubectl", "os-shell", "bitnami-shell"}
def project(s):
    p = prov[s]
    if p["collection"] == "helm": return "helm:" + p["origin"].split("#")[0]
    if p["collection"] == "release": return "release:" + p["origin"]
    return p["collection"] + ":" + os.path.dirname(p["origin"])
def img_repo(i):
    i = str(i).split("@")[0]
    return i.rsplit(":", 1)[0] if ":" in i.rsplit("/", 1)[-1] else i
for s in real_src:
    o = load(orig[s])
    keys = ["sig:" + signature(o), "proj:" + project(s)]
    for _, c in containers(pod_spec(o)):
        r = img_repo(c.get("image")).lower()
        if r.rsplit("/", 1)[-1] not in COMMON_IMG: keys.append("img:" + r)
    for k in keys: union("src:" + s, k)
comps = collections.defaultdict(list)
for s in real_src: comps[find("src:" + s)].append(s)
forced_test, forced_train, free = [], [], []
for root, ss in comps.items():
    sigs = {signature(load(orig[s])) for s in ss}
    if sigs & sig_train: forced_train.append(ss)
    elif sigs & sig_test: forced_test.append(ss)
    else: free.append(ss)
free.sort(key=lambda ss: sorted(ss)[0]); random.Random(11).shuffle(free)
test_real = set(s for ss in forced_test for s in ss)
for ss in free:
    if len(test_real) >= 0.15 * len(real_src): break
    if len(ss) > 40: continue
    test_real.update(ss)
print("real components", len(comps), "largest", max(len(v) for v in comps.values()),
      "forced_train", sum(map(len, forced_train)), "forced_test", sum(map(len, forced_test)), "test_real", len(test_real))

def split_of(src):
    if src in test_fix: return "test"
    if src in test_real: return "test_real"
    return "train"

seen_prompt = set(); rows = {"train": [], "test": [], "test_real": []}; too_long = 0
for c in keep:
    up = user_prompt(c["inp"], c["in_fail"], c["targets"])
    if up in seen_prompt: continue
    if len(up) + len(c["out"]) > 24000: too_long += 1; continue
    seen_prompt.add(up)
    split = split_of(c["src"])
    p = prov.get(c["src"], {})
    rows[split].append(dict(id="ksfix2-%s-%05d" % (split, len(rows[split])), origin=origin[c["src"]], source=c["src"],
                            source_project=p.get("source", "kubescape regolibrary test fixture"), source_url=p.get("url", "https://github.com/kubescape/regolibrary"),
                            source_license=p.get("license", "Apache-2.0"), source_group=signature(load(orig[c["src"]])),
                            pair_type=c["kind"], targets=c["targets"], input_failures=sorted(c["in_fail"]),
                            output_failures=c["out_fail"], system=SYSTEM, user=up, manifest=c["inp"], answer=c["out"]))
for s in rows: rng.shuffle(rows[s])
json.dump(rows, open(os.path.join(D, "work/rows.json"), "w"))
print({s: len(v) for s, v in rows.items()}, "too_long", too_long)
print({s: dict(collections.Counter(r["origin"] for r in v)) for s, v in rows.items()})
tr_g = {r["source_group"] for r in rows["train"]}
print("group overlap train/test", len(tr_g & {r["source_group"] for r in rows["test"]}), "train/test_real", len(tr_g & {r["source_group"] for r in rows["test_real"]}))
