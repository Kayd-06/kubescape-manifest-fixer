"""ksfix: hardening, mutation and Kubescape scan helpers for the Kubescape-fixer dataset."""
import copy, json, os, re, subprocess, tempfile, shutil
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KS = os.path.join(os.path.dirname(ROOT), "kubescape")

CONTROLS = {
    "C-0004": "Resources memory limit and request",
    "C-0013": "Non-root containers",
    "C-0016": "Allow privilege escalation",
    "C-0017": "Immutable container filesystem",
    "C-0018": "Configured readiness probe",
    "C-0034": "Automatic mapping of service account",
    "C-0038": "Host PID/IPC privileges",
    "C-0041": "HostNetwork access",
    "C-0044": "Container hostPort",
    "C-0045": "Writable hostPath mount",
    "C-0046": "Insecure capabilities",
    "C-0048": "HostPath mount",
    "C-0050": "Resources CPU limit and request",
    "C-0055": "Linux hardening",
    "C-0056": "Configured liveness probe",
    "C-0057": "Privileged container",
    "C-0075": "Image pull policy on latest tag",
}
INSECURE_CAPS = ['SETPCAP', 'NET_ADMIN', 'NET_RAW', 'SYS_MODULE', 'SYS_RAWIO', 'SYS_PTRACE', 'SYS_ADMIN', 'SYS_BOOT', 'MAC_OVERRIDE', 'MAC_ADMIN', 'PERFMON', 'ALL', 'BPF']

class _Dumper(yaml.SafeDumper):
    pass
def _str_rep(d, s):
    if "\n" in s:
        return d.represent_scalar("tag:yaml.org,2002:str", s, style="|")
    return d.represent_scalar("tag:yaml.org,2002:str", s)
_Dumper.add_representer(str, _str_rep)
def _indent_list(self, flow=False, indentless=False):
    return yaml.SafeDumper.increase_indent(self, flow, False)
_Dumper.increase_indent = _indent_list

def dump(obj):
    return yaml.dump(obj, Dumper=_Dumper, sort_keys=False, default_flow_style=False, width=4096, allow_unicode=True)

def load(text):
    docs = [d for d in yaml.safe_load_all(text) if d is not None]
    if len(docs) != 1 or not isinstance(docs[0], dict):
        raise ValueError("expected exactly one YAML mapping document")
    return docs[0]

def pod_spec(obj):
    k = obj.get("kind")
    try:
        if k == "Pod":
            return obj["spec"]
        if k == "CronJob":
            return obj["spec"]["jobTemplate"]["spec"]["template"]["spec"]
        if k in ("Deployment", "ReplicaSet", "DaemonSet", "StatefulSet", "Job"):
            return obj["spec"]["template"]["spec"]
    except (KeyError, TypeError):
        return None
    return None

def containers(spec, include_init=True):
    out = []
    for key in (["containers", "initContainers", "ephemeralContainers"] if include_init else ["containers"]):
        for c in spec.get(key) or []:
            if isinstance(c, dict):
                out.append((key, c))
    return out

def sc(c):
    if not isinstance(c.get("securityContext"), dict):
        c["securityContext"] = {}
    return c["securityContext"]

def is_latest_like(image):
    if not isinstance(image, str):
        return True
    if "@" in image:
        return False
    last = image.rsplit("/", 1)[-1]
    if ":" not in last:
        return True
    return last.rsplit(":", 1)[1] == "latest"

# ---------------- v2 fix policy: values derived from the manifest ----------------
# Resource profiles by image family: (regex on lower-cased image, (mem_req, mem_lim), (cpu_req, cpu_lim))
PROFILES = [
    (r"elasticsearch|opensearch|cassandra|clickhouse|neo4j|solr|kafka|zookeeper|jenkins|keycloak|spark|tomcat|sonarqube|openjdk|temurin|flink|nexus|jboss|wildfly|schema-registry", ("1Gi", "2Gi"), ("500m", "1")),
    (r"postgres|mysql|mariadb|mongo|influx|etcd|rabbitmq|consul|vault|minio|harbor|cockroach|prometheus(?!-|.*exporter)|thanos|loki|tempo|mimir|airflow|mastodon|discourse|odoo|moodle|wordpress|drupal|ghost|redmine|gitea", ("256Mi", "512Mi"), ("250m", "500m")),
    (r"exporter|kube-state-metrics|pushgateway|configmap-reload|config-reloader|reloader|kube-rbac-proxy|oauth2-proxy", ("32Mi", "64Mi"), ("10m", "100m")),
    (r"redis|valkey|memcached|nats", ("128Mi", "256Mi"), ("100m", "250m")),
    (r"envoy|proxyv2|istio/proxy|linkerd|haproxy|traefik|nginx|httpd|apache|caddy|contour|kong", ("64Mi", "128Mi"), ("50m", "250m")),
    (r"(^|/)(busybox|alpine|curl|curlimages|bash|ubuntu|debian|centos|fedora|perl|pause|bitnami-shell|os-shell|kubectl)([:@]|$)|/(busybox|alpine|curl|os-shell|kubectl)", ("16Mi", "32Mi"), ("10m", "50m")),
]
DEFAULT_PROFILE = (("128Mi", "256Mi"), ("100m", "500m"))
INIT_PROFILE = (("32Mi", "64Mi"), ("10m", "100m"))

def _img(c):
    return str(c.get("image") or "").lower()

def profile(c, key):
    img = _img(c)
    for rx, mem, cpu in PROFILES:
        if re.search(rx, img):
            return mem, cpu
    return INIT_PROFILE if key != "containers" else DEFAULT_PROFILE

_MEM = {"k": 1/1024, "m": 1, "g": 1024, "": 1/(1024*1024)}
def _xmx_mi(c):
    """-Xmx in command/args/env (JAVA_OPTS etc.) -> MiB, else None."""
    parts = [str(x) for x in (c.get("command") or []) + (c.get("args") or []) if x is not None]
    parts += [str(e.get("value")) for e in c.get("env") or [] if isinstance(e, dict) and e.get("value")]
    m = re.search(r"-Xmx(\d+)([kKmMgG]?)", " ".join(parts))
    if not m: return None
    return int(int(m.group(1)) * _MEM[m.group(2).lower()])

def _mi(v):
    return "%dGi" % (v // 1024) if v % 1024 == 0 else "%dMi" % v

def _cpu_m(q):
    s = str(q)
    try:
        return int(s[:-1]) if s.endswith("m") else int(round(float(s) * 1000))
    except ValueError:
        return None

def _cpu_q(m):
    return str(m // 1000) if m % 1000 == 0 else "%dm" % m

def _res(c, key, rkind, which):
    r = c.get("resources")
    if not isinstance(r, dict):
        r = c["resources"] = {}
    for sect in ("requests", "limits"):
        if not isinstance(r.get(sect), dict):
            r[sect] = {}
    req, lim = r["requests"].get(which), r["limits"].get(which)
    if req is None and lim is None:
        mem, cpu = profile(c, key)
        if which == "memory":
            x = _xmx_mi(c)
            mem = (_mi(-(-x * 5 // 4 // 64) * 64), _mi(-(-x * 3 // 2 // 64) * 64)) if x else mem
            r["requests"][which], r["limits"][which] = mem
        else:
            r["requests"][which], r["limits"][which] = cpu
    elif req is None:
        r["requests"][which] = lim          # what the API server defaults a missing request to
    elif lim is None:
        if which == "cpu" and _cpu_m(req):
            r["limits"][which] = _cpu_q(max(2 * _cpu_m(req), 100))   # CPU: burst to 2x the request
        else:
            r["limits"][which] = req        # memory: limit = request (no OOM surprises from overcommit)
    c["resources"] = {"requests": r["requests"], "limits": r["limits"], **{k: v for k, v in r.items() if k not in ("requests", "limits")}}

# HTTP health endpoints of well-known images: regex -> (readiness path, liveness path)
HTTP_PATHS = [
    (r"alertmanager", ("/-/ready", "/-/healthy")),
    (r"prometheus(?!-|.*exporter)|thanos", ("/-/ready", "/-/healthy")),
    (r"grafana(?!.*(loki|tempo|mimir|alloy|agent))", ("/api/health", "/api/health")),
    (r"podinfo", ("/readyz", "/healthz")),
    (r"consul", ("/v1/status/leader", "/v1/status/leader")),
    (r"minio", ("/minio/health/ready", "/minio/health/live")),
    (r"loki|tempo|mimir", ("/ready", "/ready")),
    (r"exporter", ("/", "/")),
    (r"(^|/)(nginx|httpd|caddy)(:|@|$)|nginxinc/|/nginx:", ("/", "/")),
]
EXEC_PROBES = [
    (r"redis|valkey", ["redis-cli", "ping"]),
    (r"postgres", ["pg_isready"]),
    (r"mariadb", ["mariadb-admin", "ping"]),
    (r"mysql", ["mysqladmin", "ping"]),
    (r"mongo", ["mongosh", "--quiet", "--eval", "db.adminCommand('ping')"]),
]
# Images that listen on a well-known port even when the manifest declares no ports:
# regex -> (port, scheme or None for tcpSocket, readiness path, liveness path)
DEFAULT_PORTS = [
    (r"kube-apiserver", (6443, "HTTPS", "/readyz", "/livez")),
    (r"kube-controller-manager", (10257, "HTTPS", "/healthz", "/healthz")),
    (r"kube-scheduler", (10259, "HTTPS", "/healthz", "/healthz")),
    (r"(^|/)(hardened-)?etcd(:|@|$)", (2381, "HTTP", "/health", "/health")),
    (r"test-webserver|windows/servercore/iis|(^|/)(nginx|httpd)(:|@|$)", (80, "HTTP", "/", "/")),
    (r"http-echo", (5678, "HTTP", "/", "/")),
    (r"podinfo", (9898, "HTTP", "/readyz", "/healthz")),
    (r"hello-app|node-hello", (8080, "HTTP", "/", "/")),
    (r"grafana/grafana", (3000, "HTTP", "/api/health", "/api/health")),
    (r"hashicorp/consul(:|@|$)", (8500, "HTTP", "/v1/status/leader", "/v1/status/leader")),
    (r"hashicorp/vault(:|@|$)", (8200, "HTTP", "/v1/sys/health?standbyok=true", "/v1/sys/health?standbyok=true")),
    (r"kubernetesui/dashboard", (8443, "HTTPS", "/", "/")),
]
SERVE_NAME = re.compile(r"^(https?|web|api|server|service|http-.*|.*-http|tcp.*|client|grpc.*|app|main|ui|dns.*)$")
NOT_SERVE = re.compile(r"metric|admin|debug|prof|monitor|health|probe|exporter|stats|pprof")
TIMING = {"readinessProbe": {"initialDelaySeconds": 5, "periodSeconds": 10},
          "livenessProbe": {"initialDelaySeconds": 15, "periodSeconds": 20}}
HANDLERS = ("httpGet", "tcpSocket", "exec", "grpc")

def _ports(c):
    return [p for p in c.get("ports") or [] if isinstance(p, dict) and isinstance(p.get("containerPort"), int)
            and str(p.get("protocol", "TCP")).upper() == "TCP"]

def probe_for(c, which):
    """Derive a probe from the container itself, or None if nothing in the manifest supports one."""
    for other in ("livenessProbe" if which == "readinessProbe" else "readinessProbe", "startupProbe"):
        p = c.get(other)
        if isinstance(p, dict):
            h = {k: copy.deepcopy(v) for k, v in p.items() if k in HANDLERS}
            if h: return {**h, **TIMING[which]}
    img = _img(c)
    for rx, cmd in EXEC_PROBES:
        if re.search(rx, img) and not re.search(r"exporter", img):
            return {"exec": {"command": list(cmd)}, **TIMING[which]}
    ports = _ports(c)
    if not ports and not c.get("ports"):
        for rx, (port, scheme, rpath, lpath) in DEFAULT_PORTS:
            if re.search(rx, img):
                g = {"path": rpath if which == "readinessProbe" else lpath, "port": port}
                if scheme == "HTTPS": g["scheme"] = "HTTPS"
                return {"httpGet": g, **TIMING[which]}
    if not ports: return None
    serve = [p for p in ports if SERVE_NAME.match(str(p.get("name", ""))) and not NOT_SERVE.search(str(p.get("name", "")))]
    other = [p for p in ports if not NOT_SERVE.search(str(p.get("name", "")))]
    p = (serve or other or ports)[0]
    ref = p["name"] if isinstance(p.get("name"), str) and p.get("name") else p["containerPort"]
    for rx, paths in HTTP_PATHS:
        if re.search(rx, img):
            path = paths[0] if which == "readinessProbe" else paths[1]
            if rx == "exporter":
                p = ports[0]; ref = p["name"] if p.get("name") else p["containerPort"]
            return {"httpGet": {"path": path, "port": ref}, **TIMING[which]}
    return {"tcpSocket": {"port": ref}, **TIMING[which]}

def image_uid(c):
    img = _img(c)
    if "bitnami" in img: return 1001
    if "distroless" in img or "chainguard" in img or img.startswith("cgr.dev"): return 65532
    if "nginx-unprivileged" in img: return 101
    return 1000

def writable_dirs(c):
    img = _img(c)
    dirs = ["/tmp"]
    if re.search(r"(^|/)nginx(:|@|$)|/nginx:", img) and "unprivileged" not in img and "bitnami" not in img:
        dirs += ["/var/cache/nginx", "/var/run"]
    return dirs

def _add_tmp_mounts(spec, c, multi):
    mounts = c.get("volumeMounts") if isinstance(c.get("volumeMounts"), list) else []
    have = {m.get("mountPath") for m in mounts if isinstance(m, dict)}
    vols = spec.get("volumes") if isinstance(spec.get("volumes"), list) else None
    names = {v.get("name") for v in vols or [] if isinstance(v, dict)}
    added = False
    for d in writable_dirs(c):
        if d in have: continue
        base = d.strip("/").split("/")[-1] or "tmp"
        base = {"run": "run", "nginx": "nginx-cache"}.get(base, base)
        name = ("%s-%s" % (c.get("name"), base)) if multi else base
        name = re.sub(r"[^a-z0-9-]", "-", str(name).lower())[:63].strip("-")
        if name in names:
            continue
        if vols is None:
            vols = spec["volumes"] = []
        vols.append({"name": name, "emptyDir": {}}); names.add(name)
        mounts.append({"name": name, "mountPath": d}); added = True
    if added: c["volumeMounts"] = mounts

def harden(obj, targets):
    """Return a copy of obj with the given control IDs fixed. Other fields are left alone."""
    o = copy.deepcopy(obj)
    spec = pod_spec(o)
    if spec is None:
        return o
    t = set(targets)
    cs = containers(spec)
    pod_sc = spec.get("securityContext") if isinstance(spec.get("securityContext"), dict) else {}
    multi = len([1 for k, _ in cs if k != "ephemeralContainers"]) > 1
    for key, c in cs:
        if "C-0004" in t: _res(c, key, "mem", "memory")
        if "C-0050" in t: _res(c, key, "cpu", "cpu")
        if "C-0057" in t and sc(c).get("privileged"):
            del c["securityContext"]["privileged"]
        if "C-0016" in t: sc(c)["allowPrivilegeEscalation"] = False
        if "C-0017" in t:
            if sc(c).get("readOnlyRootFilesystem") is not True and key != "ephemeralContainers":
                _add_tmp_mounts(spec, c, multi)
            sc(c)["readOnlyRootFilesystem"] = True
        if "C-0013" in t:
            s = sc(c)
            s["runAsNonRoot"] = True
            uid = s.get("runAsUser", pod_sc.get("runAsUser"))
            if not uid:
                uid = s["runAsUser"] = image_uid(c)
            if not s.get("runAsGroup", pod_sc.get("runAsGroup")):
                s["runAsGroup"] = uid if isinstance(uid, int) and uid > 0 else 1000
        if "C-0055" in t:
            sp = sc(c).get("seccompProfile")
            if not isinstance(sp, dict) or sp.get("type") in (None, "Unconfined"):
                sc(c)["seccompProfile"] = {"type": "RuntimeDefault"}
        if "C-0046" in t:
            caps = sc(c).get("capabilities")
            if isinstance(caps, dict) and caps.get("add"):
                keep = [x for x in caps["add"] if str(x).upper().removeprefix("CAP_") not in INSECURE_CAPS]
                if keep: caps["add"] = keep
                else: del caps["add"]
                if not caps: del c["securityContext"]["capabilities"]
        if "C-0044" in t:
            for p in c.get("ports") or []:
                if isinstance(p, dict): p.pop("hostPort", None)
        if "C-0075" in t and is_latest_like(c.get("image")):
            c["imagePullPolicy"] = "Always"
        if key == "containers":
            for cid, which in (("C-0018", "readinessProbe"), ("C-0056", "livenessProbe")):
                if cid in t and not c.get(which):
                    p = probe_for(c, which)
                    if p: c[which] = p
        if c.get("securityContext") == {}:
            del c["securityContext"]
    if "C-0034" in t: spec["automountServiceAccountToken"] = False
    if "C-0038" in t:
        spec.pop("hostPID", None); spec.pop("hostIPC", None)
    if "C-0041" in t: spec.pop("hostNetwork", None)
    hp = {v.get("name") for v in spec.get("volumes") or [] if isinstance(v, dict) and "hostPath" in v}
    if hp and "C-0048" in t:
        for v in spec["volumes"]:
            if isinstance(v, dict) and "hostPath" in v:
                del v["hostPath"]; v["emptyDir"] = {}
    elif hp and "C-0045" in t:
        for _, c in cs:
            for m in c.get("volumeMounts") or []:
                if isinstance(m, dict) and m.get("name") in hp: m["readOnly"] = True
    return o

# ---------------- Kubescape scanning ----------------
def _fmt_hints(p):
    out = []
    fp = p.get("fixPath") or {}
    if fp.get("path"):
        out.append("set %s = %s" % (fp["path"], fp.get("value", "")))
    if p.get("deletePath"): out.append("remove %s" % p["deletePath"])
    if p.get("failedPath"): out.append("offending field %s" % p["failedPath"])
    if p.get("reviewPath"): out.append("review %s" % p["reviewPath"])
    return out

def scan_dir(d, controls=None):
    """Scan every YAML in d. Returns {relative_file: {controlID: {name, severity, hints}}} (only failed controls)."""
    controls = controls or sorted(CONTROLS)
    out = os.path.join(tempfile.mkdtemp(prefix="ks_"), "r.json")
    subprocess.run([KS, "scan", "control", ",".join(controls), d, "--format", "json", "--output", out, "--keep-local"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    rep = json.load(open(out))
    shutil.rmtree(os.path.dirname(out), ignore_errors=True)
    rid2file = {}
    for r in rep.get("resources") or []:
        sp = (r.get("source") or {}).get("relativePath")
        if sp: rid2file[r["resourceID"]] = sp
    res = {f: {} for f in set(rid2file.values())}
    for r in rep.get("results") or []:
        f = rid2file.get(r["resourceID"])
        if f is None: continue
        for c in r.get("controls") or []:
            if c["status"]["status"] != "failed": continue
            hints = []
            for rule in c.get("rules") or []:
                for p in rule.get("paths") or []:
                    for h in _fmt_hints(p):
                        if h not in hints: hints.append(h)
            res[f][c["controlID"]] = {"name": c.get("name", CONTROLS.get(c["controlID"], "")), "severity": c.get("severity", ""), "hints": hints}
    return res

def scan_texts(texts, workdir=None, batch=3000):
    """texts: {id: yaml_text}. Returns {id: failed-controls dict or None if not parsed by kubescape}."""
    ids = list(texts)
    out = {}
    for i in range(0, len(ids), batch):
        d = tempfile.mkdtemp(prefix="ksb_", dir=workdir)
        names = {}
        for j, k in enumerate(ids[i:i+batch]):
            n = "m%06d.yaml" % j
            names[n] = k
            open(os.path.join(d, n), "w").write(texts[k])
        r = scan_dir(d)
        for n, k in names.items():
            out[k] = r.get(n)
        shutil.rmtree(d, ignore_errors=True)
    return out
