"""Collect real-world, openly licensed workload manifests into corpus_real/ with provenance (sources/sources.json)."""
import glob, os, json, sys, hashlib, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ksfix import dump, pod_spec
import yaml
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(D), "v2-src")
OUT = os.path.join(D, "corpus_real")
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(D, "sources"), exist_ok=True)

APACHE, MIT, CCBY, MPL, BSD3 = "Apache-2.0", "MIT", "CC-BY-4.0", "MPL-2.0", "BSD-3-Clause"
REPOS = {  # dir: (name, url, license)
    "k8s-website": ("Kubernetes website examples (content/en/examples)", "https://github.com/kubernetes/website", CCBY),
    "k8s-examples": ("kubernetes/examples", "https://github.com/kubernetes/examples", APACHE),
    "microservices-demo": ("Google Online Boutique", "https://github.com/GoogleCloudPlatform/microservices-demo", APACHE),
    "sock-shop": ("Weaveworks Sock Shop", "https://github.com/microservices-demo/microservices-demo", APACHE),
    "istio": ("Istio samples", "https://github.com/istio/istio", APACHE),
    "emojivoto": ("Buoyant emojivoto", "https://github.com/BuoyantIO/emojivoto", APACHE),
    "aks-store": ("Azure AKS Store demo", "https://github.com/Azure-Samples/aks-store-demo", MIT),
    "kube-state-metrics": ("kube-state-metrics examples", "https://github.com/kubernetes/kube-state-metrics", APACHE),
    "podinfo": ("podinfo kustomize/deploy", "https://github.com/stefanprodan/podinfo", APACHE),
    "dapr-quickstarts": ("Dapr quickstarts", "https://github.com/dapr/quickstarts", APACHE),
}
RELEASES = {  # file: (name, url, license)
    "argocd-install.yaml": ("Argo CD install.yaml", "https://github.com/argoproj/argo-cd", APACHE),
    "metrics-server.yaml": ("metrics-server components.yaml", "https://github.com/kubernetes-sigs/metrics-server", APACHE),
    "cert-manager.yaml": ("cert-manager v1.16.2 release", "https://github.com/cert-manager/cert-manager", APACHE),
    "ingress-nginx.yaml": ("ingress-nginx cloud deploy.yaml", "https://github.com/kubernetes/ingress-nginx", APACHE),
    "prometheus-operator-bundle.yaml": ("prometheus-operator bundle.yaml", "https://github.com/prometheus-operator/prometheus-operator", APACHE),
    "k8s-dashboard.yaml": ("Kubernetes Dashboard v2.7.0", "https://github.com/kubernetes/dashboard", APACHE),
    "kyverno-install.yaml": ("Kyverno v1.13.2 install.yaml", "https://github.com/kyverno/kyverno", APACHE),
    "sealed-secrets.yaml": ("sealed-secrets v0.27.3 controller.yaml", "https://github.com/bitnami-labs/sealed-secrets", APACHE),
    "local-path-provisioner.yaml": ("Rancher local-path-provisioner", "https://github.com/rancher/local-path-provisioner", APACHE),
    "metallb.yaml": ("MetalLB v0.14.9 native", "https://github.com/metallb/metallb", APACHE),
    "flannel.yaml": ("flannel kube-flannel.yml", "https://github.com/flannel-io/flannel", APACHE),
    "calico.yaml": ("Calico v3.29.1 manifest", "https://github.com/projectcalico/calico", APACHE),
    "tekton-pipelines.yaml": ("Tekton Pipelines release.yaml", "https://github.com/tektoncd/pipeline", APACHE),
    "knative-serving-core.yaml": ("Knative Serving v1.16.0 core", "https://github.com/knative/serving", APACHE),
    "keda.yaml": ("KEDA v2.16.0", "https://github.com/kedacore/keda", APACHE),
    "nfs-subdir.yaml": ("nfs-subdir-external-provisioner", "https://github.com/kubernetes-sigs/nfs-subdir-external-provisioner", APACHE),
    "node-problem-detector.yaml": ("node-problem-detector", "https://github.com/kubernetes/node-problem-detector", APACHE),
    "fluent-bit-ds.yaml": ("fluent-bit-kubernetes-logging", "https://github.com/fluent/fluent-bit-kubernetes-logging", APACHE),
}
HELM = {  # repo prefix: (url, license)
    "bitnami": ("https://github.com/bitnami/charts", APACHE),
    "prometheus-community": ("https://github.com/prometheus-community/helm-charts", APACHE),
    "grafana": ("https://github.com/grafana/helm-charts", APACHE),
    "ingress-nginx": ("https://github.com/kubernetes/ingress-nginx", APACHE),
    "jetstack": ("https://github.com/cert-manager/cert-manager", APACHE),
    "argo": ("https://github.com/argoproj/argo-helm", APACHE),
    "open-telemetry": ("https://github.com/open-telemetry/opentelemetry-helm-charts", APACHE),
    "podinfo": ("https://github.com/stefanprodan/podinfo", APACHE),
    "traefik": ("https://github.com/traefik/traefik-helm-chart", APACHE),
    "kedacore": ("https://github.com/kedacore/charts", APACHE),
    "fluent": ("https://github.com/fluent/helm-charts", APACHE),
    "jaegertracing": ("https://github.com/jaegertracing/helm-charts", APACHE),
    "vmware-tanzu": ("https://github.com/vmware-tanzu/helm-charts", APACHE),
    "kyverno": ("https://github.com/kyverno/kyverno", APACHE),
    "external-secrets": ("https://github.com/external-secrets/external-secrets", APACHE),
    "metrics-server": ("https://github.com/kubernetes-sigs/metrics-server", APACHE),
    "gitea": ("https://gitea.com/gitea/helm-gitea", MIT),
    "jupyterhub": ("https://github.com/jupyterhub/zero-to-jupyterhub-k8s", BSD3),
    "apache-airflow": ("https://github.com/apache/airflow", APACHE),
    "hashicorp": ("https://github.com/hashicorp/vault-helm / consul-k8s", MPL),
    "falcosecurity": ("https://github.com/falcosecurity/charts", APACHE),
}

v1 = set()
for f in glob.glob(os.path.join(D, "../corpus/*.yaml")):
    try:
        for d in yaml.safe_load_all(open(f)):
            if isinstance(d, dict) and pod_spec(d) is not None: v1.add(dump(d))
    except Exception: pass

def docs_of(path):
    try:
        txt = open(path, errors="replace").read()
        if "{{" in txt: return []
        return [d for d in yaml.safe_load_all(txt) if isinstance(d, dict)]
    except Exception:
        return []

def expand(d):
    if d.get("kind") == "List" and isinstance(d.get("items"), list):
        return [x for x in d["items"] if isinstance(x, dict)]
    return [d]

items = []  # (collection, name, url, license, origin)
for rd, meta in REPOS.items():
    for p in sorted(glob.glob(os.path.join(SRC, "repos", rd, "**", "*.y*ml"), recursive=True)):
        items.append((rd,) + meta + (os.path.relpath(p, os.path.join(SRC, "repos", rd)), p))
for fn, meta in RELEASES.items():
    p = os.path.join(SRC, "release", fn)
    if os.path.exists(p): items.append(("release",) + meta + (fn, p))
for p in sorted(glob.glob(os.path.join(SRC, "helm", "*.yaml"))):
    chart = os.path.basename(p)[:-5]; repo = chart.split("_", 1)[0]
    if repo not in HELM: continue
    variant = chart.split("__", 1)[1] if "__" in chart else None
    VAR = {"metrics": "--set metrics.enabled=true", "repl": "replication architecture", "rs": "--set architecture=replicaset",
           "dep": "--set mode=deployment", "ds": "--set mode=daemonset", "single": "single-binary mode"}
    how = "default values" if not variant else VAR.get(variant, variant)
    items.append(("helm", "Helm chart %s (helm template, %s)" % (chart.split("__")[0].replace("_", "/"), how), HELM[repo][0], HELM[repo][1], chart.replace("__", "#").replace("_", "/"), p))

seen, prov, stats = {}, [], collections.Counter()
for coll, name, url, lic, origin, p in items:
    for i, d in enumerate(x for d0 in docs_of(p) for x in expand(d0)):
        if pod_spec(d) is None: continue
        stats["workload_docs"] += 1
        # strip helm/argo noise that is not part of the workload spec
        t = dump(d)
        if t in v1: stats["dup_v1"] += 1; continue
        if t in seen: stats["dup"] += 1; continue
        if len(t) > 12000: stats["too_long"] += 1; continue
        h = hashlib.md5(t.encode()).hexdigest()[:10]
        fn = "r_%s_%s.yaml" % (coll if coll != "helm" else "helm-" + origin.split("/")[0], h)
        seen[t] = fn
        open(os.path.join(OUT, fn), "w").write(t)
        prov.append(dict(file=fn, collection=coll, source=name, url=url, license=lic, origin=origin, doc_index=i,
                         kind=d.get("kind"), name=(d.get("metadata") or {}).get("name")))
        stats["kept"] += 1
json.dump(prov, open(os.path.join(D, "sources", "sources.json"), "w"), indent=1)
print(dict(stats))
print(collections.Counter(x["collection"] if x["collection"] != "helm" else "helm:" + x["origin"].split("/")[0] for x in prov).most_common())
print(collections.Counter(x["license"] for x in prov), collections.Counter(x["kind"] for x in prov))
