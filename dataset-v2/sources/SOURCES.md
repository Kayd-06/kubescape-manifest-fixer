# Sources and licenses (dataset v2)

Every pair keeps its provenance in `*_full.jsonl` (`origin`, `source`, `source_project`, `source_url`, `source_license`). Per-document provenance (repo path or chart, document index, kind, name) is in `sources/sources.json`; the normalised documents are in `corpus_real/`.

## Fixture corpus (v1, unchanged)
788 unique single-workload manifests from Kubescape regolibrary test fixtures - https://github.com/kubescape/regolibrary - Apache-2.0.

## Real-world corpus (new in v2): 854 unique workload documents

Collected 15 Dec 2026. Repos were shallow-cloned at their default branch; release manifests were downloaded from each project's release URLs; Helm charts were rendered with `helm template` (Helm v3.16.4) from each project's public chart repo (default values, plus a few value variants noted below). Multi-document files and `List` objects were split; only Pod / Deployment / ReplicaSet / DaemonSet / StatefulSet / Job / CronJob documents were kept (each scanned on its own). Documents with unrendered templating, more than 12,000 characters, or duplicates were dropped.

| source | license | upstream | docs kept | train rows | test_real rows |
|---|---|---|---|---|---|
| Kubernetes website examples (content/en/examples) | CC-BY-4.0 | https://github.com/kubernetes/website | 238 | 4024 | 409 |
| kubernetes/examples | Apache-2.0 | https://github.com/kubernetes/examples | 84 | 1303 | 225 |
| Istio samples | Apache-2.0 | https://github.com/istio/istio | 64 | 932 | 260 |
| Weaveworks Sock Shop | Apache-2.0 | https://github.com/microservices-demo/microservices-demo | 32 | 524 | 76 |
| Azure AKS Store demo | MIT | https://github.com/Azure-Samples/aks-store-demo | 24 | 446 | 0 |
| Google Online Boutique | Apache-2.0 | https://github.com/GoogleCloudPlatform/microservices-demo | 23 | 371 | 0 |
| podinfo kustomize/deploy | Apache-2.0 | https://github.com/stefanprodan/podinfo | 21 | 373 | 18 |
| Helm chart bitnami/mastodon | Apache-2.0 | https://github.com/bitnami/charts | 18 | 291 | 0 |
| Helm chart bitnami/harbor | Apache-2.0 | https://github.com/bitnami/charts | 17 | 232 | 0 |
| Dapr quickstarts | Apache-2.0 | https://github.com/dapr/quickstarts | 15 | 278 | 0 |
| Helm chart kyverno/kyverno | Apache-2.0 | https://github.com/kyverno/kyverno | 13 | 199 | 0 |
| Helm chart apache-airflow/airflow | Apache-2.0 | https://github.com/apache/airflow | 10 | 187 | 0 |
| Helm chart hashicorp/consul | MPL-2.0 | https://github.com/hashicorp/vault-helm / consul-k8s | 9 | 153 | 0 |
| kube-state-metrics examples | Apache-2.0 | https://github.com/kubernetes/kube-state-metrics | 8 | 151 | 0 |
| Helm chart bitnami/argo-cd | Apache-2.0 | https://github.com/bitnami/charts | 8 | 115 | 0 |
| Helm chart bitnami/opensearch | Apache-2.0 | https://github.com/bitnami/charts | 8 | 149 | 0 |
| Buoyant emojivoto | Apache-2.0 | https://github.com/BuoyantIO/emojivoto | 7 | 132 | 0 |
| Helm chart bitnami/airflow | Apache-2.0 | https://github.com/bitnami/charts | 7 | 95 | 0 |
| Helm chart jupyterhub/jupyterhub | BSD-3-Clause | https://github.com/jupyterhub/zero-to-jupyterhub-k8s | 7 | 131 | 0 |
| Helm chart bitnami/clickhouse | Apache-2.0 | https://github.com/bitnami/charts | 6 | 82 | 0 |
| Helm chart bitnami/contour | Apache-2.0 | https://github.com/bitnami/charts | 6 | 0 | 87 |
| Helm chart bitnami/discourse | Apache-2.0 | https://github.com/bitnami/charts | 6 | 89 | 0 |
| Helm chart bitnami/kong | Apache-2.0 | https://github.com/bitnami/charts | 6 | 88 | 0 |
| Helm chart bitnami/redis | Apache-2.0 | https://github.com/bitnami/charts | 6 | 87 | 0 |
| Helm chart bitnami/redmine | Apache-2.0 | https://github.com/bitnami/charts | 6 | 88 | 0 |
| Helm chart bitnami/solr | Apache-2.0 | https://github.com/bitnami/charts | 5 | 0 | 69 |
| Helm chart gitea/gitea | MIT | https://gitea.com/gitea/helm-gitea | 5 | 76 | 0 |
| Helm chart prometheus-community/prometheus | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 5 | 92 | 0 |
| Kyverno v1.13.2 install.yaml | Apache-2.0 | https://github.com/kyverno/kyverno | 4 | 0 | 71 |
| Tekton Pipelines release.yaml | Apache-2.0 | https://github.com/tektoncd/pipeline | 4 | 0 | 69 |
| Helm chart argo/argo-cd | Apache-2.0 | https://github.com/argoproj/argo-helm | 4 | 75 | 0 |
| Helm chart bitnami/drupal | Apache-2.0 | https://github.com/bitnami/charts | 4 | 61 | 0 |
| Helm chart bitnami/etcd | Apache-2.0 | https://github.com/bitnami/charts | 4 | 0 | 60 |
| Helm chart bitnami/fluentd | Apache-2.0 | https://github.com/bitnami/charts | 4 | 0 | 75 |
| Helm chart bitnami/keycloak | Apache-2.0 | https://github.com/bitnami/charts | 4 | 56 | 0 |
| Helm chart bitnami/metallb | Apache-2.0 | https://github.com/bitnami/charts | 4 | 0 | 65 |
| Helm chart bitnami/minio | Apache-2.0 | https://github.com/bitnami/charts | 4 | 55 | 0 |
| Helm chart bitnami/mongodb | Apache-2.0 | https://github.com/bitnami/charts | 4 | 57 | 0 |
| Helm chart bitnami/moodle | Apache-2.0 | https://github.com/bitnami/charts | 4 | 63 | 0 |
| Helm chart bitnami/odoo | Apache-2.0 | https://github.com/bitnami/charts | 4 | 60 | 0 |
| Helm chart bitnami/postgresql | Apache-2.0 | https://github.com/bitnami/charts | 4 | 0 | 59 |
| Helm chart bitnami/schema-registry | Apache-2.0 | https://github.com/bitnami/charts | 4 | 31 | 0 |
| Helm chart bitnami/spark | Apache-2.0 | https://github.com/bitnami/charts | 4 | 55 | 0 |
| Helm chart bitnami/thanos | Apache-2.0 | https://github.com/bitnami/charts | 4 | 57 | 0 |
| Helm chart bitnami/valkey | Apache-2.0 | https://github.com/bitnami/charts | 4 | 58 | 0 |
| Helm chart bitnami/wordpress | Apache-2.0 | https://github.com/bitnami/charts | 4 | 58 | 0 |
| Helm chart jetstack/cert-manager | Apache-2.0 | https://github.com/cert-manager/cert-manager | 4 | 72 | 0 |
| Helm chart open-telemetry/opentelemetry-operator | Apache-2.0 | https://github.com/open-telemetry/opentelemetry-helm-charts | 4 | 0 | 72 |
| Helm chart podinfo/podinfo | Apache-2.0 | https://github.com/stefanprodan/podinfo | 4 | 75 | 0 |
| Argo CD install.yaml | Apache-2.0 | https://github.com/argoproj/argo-cd | 3 | 56 | 0 |
| cert-manager v1.16.2 release | Apache-2.0 | https://github.com/cert-manager/cert-manager | 3 | 55 | 0 |
| ingress-nginx cloud deploy.yaml | Apache-2.0 | https://github.com/kubernetes/ingress-nginx | 3 | 0 | 57 |
| KEDA v2.16.0 | Apache-2.0 | https://github.com/kedacore/keda | 3 | 47 | 0 |
| Helm chart argo/argo-workflows | Apache-2.0 | https://github.com/argoproj/argo-helm | 3 | 0 | 56 |
| Helm chart external-secrets/external-secrets | Apache-2.0 | https://github.com/external-secrets/external-secrets | 3 | 55 | 0 |
| Helm chart hashicorp/vault | MPL-2.0 | https://github.com/hashicorp/vault-helm / consul-k8s | 3 | 53 | 0 |
| Helm chart ingress-nginx/ingress-nginx | Apache-2.0 | https://github.com/kubernetes/ingress-nginx | 3 | 0 | 56 |
| Helm chart kedacore/keda | Apache-2.0 | https://github.com/kedacore/charts | 3 | 47 | 0 |
| Kubernetes Dashboard v2.7.0 | Apache-2.0 | https://github.com/kubernetes/dashboard | 2 | 0 | 37 |
| MetalLB v0.14.9 native | Apache-2.0 | https://github.com/metallb/metallb | 2 | 0 | 38 |
| Calico v3.29.1 manifest | Apache-2.0 | https://github.com/projectcalico/calico | 2 | 37 | 0 |
| Helm chart bitnami/apache | Apache-2.0 | https://github.com/bitnami/charts | 2 | 29 | 0 |
| Helm chart bitnami/cassandra | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 33 |
| Helm chart bitnami/consul | Apache-2.0 | https://github.com/bitnami/charts | 2 | 27 | 0 |
| Helm chart bitnami/external-dns | Apache-2.0 | https://github.com/bitnami/charts | 2 | 30 | 0 |
| Helm chart bitnami/ghost | Apache-2.0 | https://github.com/bitnami/charts | 2 | 28 | 0 |
| Helm chart bitnami/grafana | Apache-2.0 | https://github.com/bitnami/charts | 2 | 28 | 0 |
| Helm chart bitnami/haproxy | Apache-2.0 | https://github.com/bitnami/charts | 2 | 29 | 0 |
| Helm chart bitnami/influxdb | Apache-2.0 | https://github.com/bitnami/charts | 2 | 30 | 0 |
| Helm chart bitnami/jenkins | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 29 |
| Helm chart bitnami/kube-state-metrics | Apache-2.0 | https://github.com/bitnami/charts | 2 | 30 | 0 |
| Helm chart bitnami/mariadb | Apache-2.0 | https://github.com/bitnami/charts | 2 | 30 | 0 |
| Helm chart bitnami/memcached | Apache-2.0 | https://github.com/bitnami/charts | 2 | 29 | 0 |
| Helm chart bitnami/mysql | Apache-2.0 | https://github.com/bitnami/charts | 2 | 26 | 0 |
| Helm chart bitnami/nats | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 28 |
| Helm chart bitnami/nginx | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 28 |
| Helm chart bitnami/node-exporter | Apache-2.0 | https://github.com/bitnami/charts | 2 | 38 | 0 |
| Helm chart bitnami/phpmyadmin | Apache-2.0 | https://github.com/bitnami/charts | 2 | 31 | 0 |
| Helm chart bitnami/rabbitmq | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 28 |
| Helm chart bitnami/sealed-secrets | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 30 |
| Helm chart bitnami/tomcat | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 30 |
| Helm chart bitnami/zookeeper | Apache-2.0 | https://github.com/bitnami/charts | 2 | 0 | 28 |
| Helm chart fluent/fluent-bit | Apache-2.0 | https://github.com/fluent/helm-charts | 2 | 37 | 0 |
| Helm chart grafana/grafana | Apache-2.0 | https://github.com/grafana/helm-charts | 2 | 0 | 36 |
| Helm chart open-telemetry/opentelemetry-collector | Apache-2.0 | https://github.com/open-telemetry/opentelemetry-helm-charts | 2 | 0 | 38 |
| Helm chart vmware-tanzu/velero | Apache-2.0 | https://github.com/vmware-tanzu/helm-charts | 2 | 38 | 0 |
| metrics-server components.yaml | Apache-2.0 | https://github.com/kubernetes-sigs/metrics-server | 1 | 19 | 0 |
| sealed-secrets v0.27.3 controller.yaml | Apache-2.0 | https://github.com/bitnami-labs/sealed-secrets | 1 | 0 | 16 |
| Rancher local-path-provisioner | Apache-2.0 | https://github.com/rancher/local-path-provisioner | 1 | 19 | 0 |
| flannel kube-flannel.yml | Apache-2.0 | https://github.com/flannel-io/flannel | 1 | 0 | 18 |
| nfs-subdir-external-provisioner | Apache-2.0 | https://github.com/kubernetes-sigs/nfs-subdir-external-provisioner | 1 | 0 | 19 |
| node-problem-detector | Apache-2.0 | https://github.com/kubernetes/node-problem-detector | 1 | 19 | 0 |
| fluent-bit-kubernetes-logging | Apache-2.0 | https://github.com/fluent/fluent-bit-kubernetes-logging | 1 | 19 | 0 |
| Helm chart argo/argo-events | Apache-2.0 | https://github.com/argoproj/argo-helm | 1 | 19 | 0 |
| Helm chart argo/argo-rollouts | Apache-2.0 | https://github.com/argoproj/argo-helm | 1 | 19 | 0 |
| Helm chart falcosecurity/falco | Apache-2.0 | https://github.com/falcosecurity/charts | 1 | 0 | 19 |
| Helm chart grafana/alloy | Apache-2.0 | https://github.com/grafana/helm-charts | 1 | 18 | 0 |
| Helm chart grafana/promtail | Apache-2.0 | https://github.com/grafana/helm-charts | 1 | 0 | 18 |
| Helm chart grafana/tempo | Apache-2.0 | https://github.com/grafana/helm-charts | 1 | 0 | 18 |
| Helm chart jaegertracing/jaeger | Apache-2.0 | https://github.com/jaegertracing/helm-charts | 1 | 18 | 0 |
| Helm chart metrics-server/metrics-server | Apache-2.0 | https://github.com/kubernetes-sigs/metrics-server | 1 | 19 | 0 |
| Helm chart prometheus-community/alertmanager | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 19 | 0 |
| Helm chart prometheus-community/kube-state-metrics | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 19 | 0 |
| Helm chart prometheus-community/prometheus-adapter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 17 | 0 |
| Helm chart prometheus-community/prometheus-mysql-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 19 | 0 |
| Helm chart prometheus-community/prometheus-node-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 17 | 0 |
| Helm chart prometheus-community/prometheus-pushgateway | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 18 | 0 |
| Helm chart prometheus-community/prometheus-redis-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | 1 | 0 | 19 |
| Helm chart traefik/traefik | Apache-2.0 | https://github.com/traefik/traefik-helm-chart | 1 | 19 | 0 |

Docs by license: Apache-2.0 568, CC-BY-4.0 238, MIT 29, MPL-2.0 12, BSD-3-Clause 7

Attribution notes: Kubernetes website examples are CC-BY-4.0 (The Kubernetes Authors) - attribution required when redistributing. MPL-2.0 (HashiCorp Vault/Consul charts), MIT (AKS Store demo, Gitea chart) and BSD-3-Clause (JupyterHub chart) require keeping their license notices; Apache-2.0 sources require keeping attribution/NOTICE. Rendered Helm documents are derived works of the charts. Helm variants: `--set metrics.enabled=true` for every Bitnami chart; redis/postgresql replication, mongodb replicaset; opentelemetry-collector deployment and daemonset modes. Chart versions were the latest in each public index on 15 Dec 2026. Container images referenced in manifests were not pulled or redistributed.
