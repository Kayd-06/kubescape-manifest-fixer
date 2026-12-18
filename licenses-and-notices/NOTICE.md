# NOTICE — Kubescape Manifest Fixer Dataset v2

> **This is an attribution and notice bundle, not a license.** It does not grant any rights, and it does not replace, relicense, or override any upstream license. Each part of Dataset v2 stays under the license of the upstream source it came from, as recorded in `dataset-v2/sources/SOURCES.md`, `dataset-v2/sources/sources.json` and the `source_license` field of the `*_full.jsonl` files.
>
> Status: local and unpublished. Prepared 19 Dec 2026 (IST) on the local workspace only. Nothing here has been published or uploaded.

## 1. Summary

Dataset v2 contains **1,642 source documents**: 788 Kubescape regolibrary fixture manifests and 854 collected real-world workload documents. They come from **110 recorded sources**: the regolibrary fixture corpus plus 109 real-world sources, counting each Helm chart separately. The sources fall under **five upstream licenses**:

| Upstream license | Sources | Docs | train rows | test rows | test_real rows |
|---|---:|---:|---:|---:|---:|
| Apache-2.0 | 104 (regolibrary + 103 real-world) | 1,356 (788 + 568) | 20,846 | 1,463 | 1,885 |
| CC-BY-4.0 | 1 (Kubernetes website examples) | 238 | 4,024 | 0 | 409 |
| MIT | 2 (Azure AKS Store demo, Gitea Helm chart) | 29 | 522 | 0 | 0 |
| MPL-2.0 | 2 (HashiCorp Consul and Vault Helm charts) | 12 | 206 | 0 | 0 |
| BSD-3-Clause | 1 (JupyterHub Helm chart) | 7 | 131 | 0 | 0 |
| **Total** | **110** | **1,642** | **25,729** | **1,463** | **2,294** |

These counts were recomputed from `*_full.jsonl` and `sources.json` for this bundle. They match section 7 of `dataset-card/README.md` and the totals in `SOURCES.md`.

No single combined license has been declared for the dataset as a whole. This bundle does not declare one.

## 2. Modifications

The dataset rows are derived from the upstream manifests. The build did the following, based on `dataset-v2/README.md`, `SOURCES.md` and `scripts/collect.py`:

- Helm charts were rendered with `helm template` (Helm v3.16.4). Multi-document files and `List` objects were split into single workload documents.
- Documents were re-serialized as YAML. **YAML comments were dropped, including copyright and license header comments** that appear in some upstream files, for example Tekton `release.yaml` ("Copyright 2019 The Tekton Authors"), cert-manager ("Copyright 2022 The cert-manager Authors."), Kubernetes Dashboard ("Copyright 2017 The Kubernetes Authors.") and the HashiCorp Consul chart ("Copyright (c) HashiCorp, Inc." / "SPDX-License-Identifier: MPL-2.0"). None of the `*_full.jsonl` files contains a "copyright" string. This NOTICE keeps those attributions in their place.
- Manifests were hardened, and many rows were then deliberately broken (regression rows) and repaired by the rule-based fixer. The verified fixed manifest is the `completion`.
- Each row pairs a prompt, which holds the system instruction, the Kubescape findings and the input manifest, with a completion.

## 3. What redistribution requires

The points below summarize the license texts in `licenses/`. The license texts themselves control.

**All sources**
- Keep this NOTICE, the license texts and the per-row provenance (`source`, `source_project`, `source_url`, `source_license` in `*_full.jsonl`, plus `sources/`).
- Do not present the dataset as being under a single license that conflicts with an upstream license.

**Apache-2.0** (`licenses/Apache-2.0.txt`), section 4
- (a) Give recipients a copy of the Apache License 2.0.
- (b) Make sure modified files carry prominent notices stating that they were changed. Section 2 of this NOTICE describes the changes.
- (c) Keep all copyright, patent, trademark and attribution notices from the source form.
- (d) If the upstream work ships a NOTICE file, include a readable copy of its attribution notices. The upstream NOTICE files found are in `notices/` (see section 5).
- Apache-2.0 does not grant trademark rights (section 6).

**CC-BY-4.0** (`licenses/CC-BY-4.0.txt`), section 3(a): Kubernetes website examples, github.com/kubernetes/website
- When sharing the material, including in modified form, retain the creator identification, any copyright notice, a notice referring to CC-BY-4.0, a disclaimer notice, and a link to the material, where these were supplied by the licensor.
- Indicate whether you modified the material, and keep an indication of earlier modifications.
- Say that the material is licensed under CC-BY-4.0 and include the license text or a link to it.
- Suggested attribution line, using the attribution recorded in `SOURCES.md`: *"Kubernetes website examples (content/en/examples), © The Kubernetes Authors, https://github.com/kubernetes/website, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: split into single workload documents, re-serialized, and security-hardened or deliberately misconfigured to build Kubescape fix pairs."*
- Note: the upstream LICENSE file contains no separate copyright line. "The Kubernetes Authors" comes from the attribution note in `SOURCES.md`. No copyright line was added to any license file.

**MIT** (`licenses/MIT-Azure-AKS-Store-demo.txt`, `licenses/MIT-Gitea-helm-chart.txt`)
- Include the copyright notice and the permission notice in all copies or substantial portions.
- Azure AKS Store demo: "Copyright (c) Microsoft Corporation."
- Gitea Helm chart: "Copyright (c) 2020 The Gitea Authors", "Copyright (c) 2020 NOVUM-RGI", "Copyright (c) 2019 - 2020 Charlie Drage", "Copyright (c) 2018 John Felten".

**MPL-2.0** (`licenses/MPL-2.0.txt`), HashiCorp Consul and Vault Helm charts, "Copyright (c) 2018 HashiCorp, Inc."
- Section 3.1: distribution of MPL-covered material in source form must be under MPL-2.0, and recipients must be told how to get the source. The dataset rows are YAML source form.
- Section 3.2: if MPL-covered material is distributed in executable form, its source form must also be made available.
- Section 3.3: a Larger Work may be distributed under other terms, but the MPL-covered parts must still comply with MPL.
- Section 3.4: do not remove or alter license notices or copyright notices. The SPDX and copyright comments were dropped during re-serialization, so this NOTICE and the MPL text must accompany the dataset.
- MPL-2.0 is file-level copyleft. The MPL-covered rows can be identified by `source_license == "MPL-2.0"` in the `*_full.jsonl` files.

**BSD-3-Clause** (`licenses/BSD-3-Clause-and-Apache-2.0-JupyterHub-zero-to-jupyterhub-k8s-4.5.0.txt`), JupyterHub Helm chart, "Copyright (c) 2017, Project Jupyter Contributors"
- Redistributions of source code must retain the copyright notice, the conditions and the disclaimer. Redistributions in binary form must reproduce them in the documentation or other materials.
- Do not use the copyright holder's or contributors' names to endorse derived products without permission.
- **Licensing discrepancy, needs a decision before release:** the upstream `LICENSE` file of `jupyterhub/zero-to-jupyterhub-k8s` at tag `4.5.0` (the rendered chart version) holds **two** license texts. The first is the BSD 3-Clause License with "Copyright (c) 2017, Project Jupyter Contributors". The second is the Apache License 2.0, whose appendix lists "Copyright 2016 Allan Wu", "Derrick Mar", "Jeff Gong", "Peter Veerman", "Ryan Lovett", "Sam Lau" and "Yuvi Panda". The file does not say which part applies to which content. `SOURCES.md` records only BSD-3-Clause for this source. The safe approach is to meet both sets of conditions for the 7 JupyterHub documents (131 train rows). The dataset card was not changed. See section 7.

## 4. License texts in this bundle

| File | License | Origin |
|---|---|---|
| `licenses/Apache-2.0.txt` | Apache License 2.0 | Fetched from https://www.apache.org/licenses/LICENSE-2.0.txt |
| `licenses/CC-BY-4.0.txt` | Creative Commons Attribution 4.0 International | Local copy: `v2-src/repos/k8s-website/LICENSE`. Byte-identical to https://creativecommons.org/licenses/by/4.0/legalcode.txt |
| `licenses/MPL-2.0.txt` | Mozilla Public License 2.0 | Fetched from https://www.mozilla.org/media/MPL/2.0/index.txt. The HashiCorp chart LICENSE (`licenses/upstream-copies/helm-chart-vault-0.35.0.LICENSE`) is the same MPL 2.0 text with "Copyright (c) 2018 HashiCorp, Inc." at the top |
| `licenses/MIT-Azure-AKS-Store-demo.txt` | MIT | Local copy: `v2-src/repos/aks-store/LICENSE.md`, with its copyright line |
| `licenses/MIT-Gitea-helm-chart.txt` | MIT | Local Helm cache: `~/.cache/helm/repository/gitea-12.7.0.tgz` → `gitea/LICENSE`, with its copyright lines. It is identical to the LICENSE on gitea.com/gitea/helm-chart |
| `licenses/BSD-3-Clause-and-Apache-2.0-JupyterHub-zero-to-jupyterhub-k8s-4.5.0.txt` | BSD 3-Clause + Apache 2.0 | Not on disk locally. Fetched from https://raw.githubusercontent.com/jupyterhub/zero-to-jupyterhub-k8s/4.5.0/LICENSE |
| `licenses/upstream-copies/` | various | Unmodified copies of every upstream LICENSE file found on disk for sources used by v2: regolibrary, the cloned repos in `v2-src/repos/`, and chart packages in the local Helm cache |
| `licenses/upstream-fetched/` | various | Unmodified copies of upstream LICENSE files from the default branch of each upstream GitHub repository listed in `sources.json`, fetched 19 Dec 2026. Used to confirm the recorded license where no license file was kept locally, which is the case for release manifests and most charts. These are current default-branch files, not the exact revisions collected on 15 Dec 2026 |

Local repos that were cloned but **not** used by dataset v2, such as `v2-src/repos/otel-demo`, are left out.

## 5. Upstream NOTICE files

| File | Origin | Note |
|---|---|---|
| `notices/helm-chart-apache-airflow-1.22.0.NOTICE` | Local Helm cache: `airflow-1.22.0.tgz` → `airflow/NOTICE` | "Apache Airflow / Copyright 2016-2026 The Apache Software Foundation", plus a notice for the vendored Bitnami postgresql chart ("Copyright © 2022 Bitnami") |
| `notices/apache-airflow-repo.NOTICE` | Fetched from https://raw.githubusercontent.com/apache/airflow/HEAD/NOTICE | The repository NOTICE. It has the same ASF attribution without the vendored-chart section |
| `notices/kyverno-kyverno.NOTICE` | Fetched from https://raw.githubusercontent.com/kyverno/kyverno/HEAD/NOTICE | "Kyverno / Copyright The Kyverno Authors". Mostly about Go dependencies. Included for Apache-2.0 §4(d) |

No NOTICE file was found, locally or at the upstream default branch, for the other Apache-2.0 sources. That includes kubescape/regolibrary and bitnami/charts. bitnami/charts has a `LICENSE.md` that starts with the copyright notice "Copyright © 2025 Broadcom. The term "Broadcom" refers to Broadcom Inc. and/or its subsidiaries." and `SPDX-License-Identifier: APACHE-2.0`, followed by the Apache 2.0 text. It is kept at `licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md`.

## 6. Attribution list: every source used by dataset v2

Chart versions are the versions in the `helm.sh/chart` labels of the rendered files in `v2-src/helm/`. For hashicorp/consul, the rendered label is "consul-helm", and 2.1.1 is the version of the cached chart package `consul-2.1.1.tgz`. "Docs" are collected source documents, before the 2 real-world documents that Kubescape could not parse.

| # | Source (as recorded in dataset v2) | Recorded license | Upstream | Chart version rendered | Docs | train | test | test_real | License text on disk | Upstream license text fetched for this bundle |
|---:|---|---|---|---|---:|---:|---:|---:|---|---|
| 1 | Argo CD install.yaml | Apache-2.0 | https://github.com/argoproj/argo-cd | — | 3 | 56 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_argoproj_argo-cd.LICENSE |
| 2 | Buoyant emojivoto | Apache-2.0 | https://github.com/BuoyantIO/emojivoto | — | 7 | 132 | 0 | 0 | licenses/upstream-copies/emojivoto.LICENSE | licenses/upstream-fetched/gh_BuoyantIO_emojivoto.LICENSE |
| 3 | Calico v3.29.1 manifest | Apache-2.0 | https://github.com/projectcalico/calico | — | 2 | 37 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_projectcalico_calico.LICENSE.md |
| 4 | cert-manager v1.16.2 release | Apache-2.0 | https://github.com/cert-manager/cert-manager | — | 3 | 55 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_cert-manager_cert-manager.LICENSE |
| 5 | Dapr quickstarts | Apache-2.0 | https://github.com/dapr/quickstarts | — | 15 | 278 | 0 | 0 | licenses/upstream-copies/dapr-quickstarts.LICENSE | licenses/upstream-fetched/gh_dapr_quickstarts.LICENSE |
| 6 | flannel kube-flannel.yml | Apache-2.0 | https://github.com/flannel-io/flannel | — | 1 | 0 | 0 | 18 | none on disk | licenses/upstream-fetched/gh_flannel-io_flannel.LICENSE |
| 7 | fluent-bit-kubernetes-logging | Apache-2.0 | https://github.com/fluent/fluent-bit-kubernetes-logging | — | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_fluent_fluent-bit-kubernetes-logging.LICENSE |
| 8 | Google Online Boutique | Apache-2.0 | https://github.com/GoogleCloudPlatform/microservices-demo | — | 23 | 371 | 0 | 0 | licenses/upstream-copies/microservices-demo.LICENSE | licenses/upstream-fetched/gh_GoogleCloudPlatform_microservices-demo.LICENSE |
| 9 | Helm chart apache-airflow/airflow | Apache-2.0 | https://github.com/apache/airflow | airflow-1.22.0 | 10 | 187 | 0 | 0 | licenses/upstream-copies/helm-chart-airflow-1.22.0.LICENSE (+ NOTICE in notices/) | licenses/upstream-fetched/gh_apache_airflow.LICENSE |
| 10 | Helm chart argo/argo-cd | Apache-2.0 | https://github.com/argoproj/argo-helm | argo-cd-10.20.12 | 4 | 75 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_argoproj_argo-helm.LICENSE |
| 11 | Helm chart argo/argo-events | Apache-2.0 | https://github.com/argoproj/argo-helm | argo-events-2.4.29 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_argoproj_argo-helm.LICENSE |
| 12 | Helm chart argo/argo-rollouts | Apache-2.0 | https://github.com/argoproj/argo-helm | argo-rollouts-2.44.1 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_argoproj_argo-helm.LICENSE |
| 13 | Helm chart argo/argo-workflows | Apache-2.0 | https://github.com/argoproj/argo-helm | argo-workflows-2.0.22 | 3 | 0 | 0 | 56 | none on disk | licenses/upstream-fetched/gh_argoproj_argo-helm.LICENSE |
| 14 | Helm chart bitnami/airflow | Apache-2.0 | https://github.com/bitnami/charts | airflow-25.0.2 | 7 | 95 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 15 | Helm chart bitnami/apache | Apache-2.0 | https://github.com/bitnami/charts | apache-11.4.29 | 2 | 29 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 16 | Helm chart bitnami/argo-cd | Apache-2.0 | https://github.com/bitnami/charts | argo-cd-11.0.0 | 8 | 115 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 17 | Helm chart bitnami/cassandra | Apache-2.0 | https://github.com/bitnami/charts | cassandra-12.3.11 | 2 | 0 | 0 | 33 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 18 | Helm chart bitnami/clickhouse | Apache-2.0 | https://github.com/bitnami/charts | clickhouse-9.4.4 | 6 | 82 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 19 | Helm chart bitnami/consul | Apache-2.0 | https://github.com/bitnami/charts | consul-11.4.32 | 2 | 27 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 20 | Helm chart bitnami/contour | Apache-2.0 | https://github.com/bitnami/charts | contour-21.1.4 | 6 | 0 | 0 | 87 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 21 | Helm chart bitnami/discourse | Apache-2.0 | https://github.com/bitnami/charts | discourse-17.0.1 | 6 | 89 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 22 | Helm chart bitnami/drupal | Apache-2.0 | https://github.com/bitnami/charts | drupal-23.0.0 | 4 | 61 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 23 | Helm chart bitnami/etcd | Apache-2.0 | https://github.com/bitnami/charts | etcd-12.0.18 | 4 | 0 | 0 | 60 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 24 | Helm chart bitnami/external-dns | Apache-2.0 | https://github.com/bitnami/charts | external-dns-9.0.3 | 2 | 30 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 25 | Helm chart bitnami/fluentd | Apache-2.0 | https://github.com/bitnami/charts | fluentd-7.2.5 | 4 | 0 | 0 | 75 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 26 | Helm chart bitnami/ghost | Apache-2.0 | https://github.com/bitnami/charts | ghost-25.0.4 | 2 | 28 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 27 | Helm chart bitnami/grafana | Apache-2.0 | https://github.com/bitnami/charts | grafana-12.1.8 | 2 | 28 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 28 | Helm chart bitnami/haproxy | Apache-2.0 | https://github.com/bitnami/charts | haproxy-4.2.28 | 2 | 29 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 29 | Helm chart bitnami/harbor | Apache-2.0 | https://github.com/bitnami/charts | harbor-27.0.3 | 17 | 232 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 30 | Helm chart bitnami/influxdb | Apache-2.0 | https://github.com/bitnami/charts | influxdb-7.1.20 | 2 | 30 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 31 | Helm chart bitnami/jenkins | Apache-2.0 | https://github.com/bitnami/charts | jenkins-13.6.17 | 2 | 0 | 0 | 29 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 32 | Helm chart bitnami/keycloak | Apache-2.0 | https://github.com/bitnami/charts | keycloak-25.2.0 | 4 | 56 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 33 | Helm chart bitnami/kong | Apache-2.0 | https://github.com/bitnami/charts | kong-15.4.22 | 6 | 88 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 34 | Helm chart bitnami/kube-state-metrics | Apache-2.0 | https://github.com/bitnami/charts | kube-state-metrics-5.1.0 | 2 | 30 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 35 | Helm chart bitnami/mariadb | Apache-2.0 | https://github.com/bitnami/charts | mariadb-28.1.11 | 2 | 30 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 36 | Helm chart bitnami/mastodon | Apache-2.0 | https://github.com/bitnami/charts | mastodon-14.0.0 | 18 | 291 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 37 | Helm chart bitnami/memcached | Apache-2.0 | https://github.com/bitnami/charts | memcached-8.8.11 | 2 | 29 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 38 | Helm chart bitnami/metallb | Apache-2.0 | https://github.com/bitnami/charts | metallb-6.4.22 | 4 | 0 | 0 | 65 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 39 | Helm chart bitnami/minio | Apache-2.0 | https://github.com/bitnami/charts | minio-17.0.21 | 4 | 55 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 40 | Helm chart bitnami/mongodb | Apache-2.0 | https://github.com/bitnami/charts | mongodb-20.0.26 | 4 | 57 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 41 | Helm chart bitnami/moodle | Apache-2.0 | https://github.com/bitnami/charts | moodle-28.0.0 | 4 | 63 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 42 | Helm chart bitnami/mysql | Apache-2.0 | https://github.com/bitnami/charts | mysql-14.0.3 | 2 | 26 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 43 | Helm chart bitnami/nats | Apache-2.0 | https://github.com/bitnami/charts | nats-9.0.28 | 2 | 0 | 0 | 28 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 44 | Helm chart bitnami/nginx | Apache-2.0 | https://github.com/bitnami/charts | nginx-25.2.22 | 2 | 0 | 0 | 28 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 45 | Helm chart bitnami/node-exporter | Apache-2.0 | https://github.com/bitnami/charts | node-exporter-4.5.19 | 2 | 38 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 46 | Helm chart bitnami/odoo | Apache-2.0 | https://github.com/bitnami/charts | odoo-28.2.10 | 4 | 60 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 47 | Helm chart bitnami/opensearch | Apache-2.0 | https://github.com/bitnami/charts | opensearch-2.0.10 | 8 | 149 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 48 | Helm chart bitnami/phpmyadmin | Apache-2.0 | https://github.com/bitnami/charts | phpmyadmin-20.0.0 | 2 | 31 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 49 | Helm chart bitnami/postgresql | Apache-2.0 | https://github.com/bitnami/charts | postgresql-18.12.34 | 4 | 0 | 0 | 59 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 50 | Helm chart bitnami/rabbitmq | Apache-2.0 | https://github.com/bitnami/charts | rabbitmq-16.0.14 | 2 | 0 | 0 | 28 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 51 | Helm chart bitnami/redis | Apache-2.0 | https://github.com/bitnami/charts | redis-28.3.20 | 6 | 87 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 52 | Helm chart bitnami/redmine | Apache-2.0 | https://github.com/bitnami/charts | redmine-34.0.0 | 6 | 88 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 53 | Helm chart bitnami/schema-registry | Apache-2.0 | https://github.com/bitnami/charts | schema-registry-26.0.5 | 4 | 31 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 54 | Helm chart bitnami/sealed-secrets | Apache-2.0 | https://github.com/bitnami/charts | sealed-secrets-2.5.19 | 2 | 0 | 0 | 30 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 55 | Helm chart bitnami/solr | Apache-2.0 | https://github.com/bitnami/charts | solr-9.6.10 | 5 | 0 | 0 | 69 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 56 | Helm chart bitnami/spark | Apache-2.0 | https://github.com/bitnami/charts | spark-10.0.3 | 4 | 55 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 57 | Helm chart bitnami/thanos | Apache-2.0 | https://github.com/bitnami/charts | thanos-17.3.1 | 4 | 57 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 58 | Helm chart bitnami/tomcat | Apache-2.0 | https://github.com/bitnami/charts | tomcat-13.6.47 | 2 | 0 | 0 | 30 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 59 | Helm chart bitnami/valkey | Apache-2.0 | https://github.com/bitnami/charts | valkey-7.0.2 | 4 | 58 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 60 | Helm chart bitnami/wordpress | Apache-2.0 | https://github.com/bitnami/charts | wordpress-34.2.16 | 4 | 58 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 61 | Helm chart bitnami/zookeeper | Apache-2.0 | https://github.com/bitnami/charts | zookeeper-13.8.7 | 2 | 0 | 0 | 28 | none on disk | licenses/upstream-fetched/gh_bitnami_charts.LICENSE.md |
| 62 | Helm chart external-secrets/external-secrets | Apache-2.0 | https://github.com/external-secrets/external-secrets | external-secrets-2.15.0 | 3 | 55 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_external-secrets_external-secrets.LICENSE |
| 63 | Helm chart falcosecurity/falco | Apache-2.0 | https://github.com/falcosecurity/charts | falco-9.2.2 | 1 | 0 | 0 | 19 | none on disk | licenses/upstream-fetched/gh_falcosecurity_charts.LICENSE |
| 64 | Helm chart fluent/fluent-bit | Apache-2.0 | https://github.com/fluent/helm-charts | fluent-bit-0.59.0 | 2 | 37 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_fluent_helm-charts.LICENSE |
| 65 | Helm chart grafana/alloy | Apache-2.0 | https://github.com/grafana/helm-charts | alloy-1.17.0 | 1 | 18 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_grafana_helm-charts.LICENSE |
| 66 | Helm chart grafana/grafana | Apache-2.0 | https://github.com/grafana/helm-charts | grafana-10.5.15 | 2 | 0 | 0 | 36 | none on disk | licenses/upstream-fetched/gh_grafana_helm-charts.LICENSE |
| 67 | Helm chart grafana/promtail | Apache-2.0 | https://github.com/grafana/helm-charts | promtail-6.17.1 | 1 | 0 | 0 | 18 | none on disk | licenses/upstream-fetched/gh_grafana_helm-charts.LICENSE |
| 68 | Helm chart grafana/tempo | Apache-2.0 | https://github.com/grafana/helm-charts | tempo-1.24.4 | 1 | 0 | 0 | 18 | none on disk | licenses/upstream-fetched/gh_grafana_helm-charts.LICENSE |
| 69 | Helm chart ingress-nginx/ingress-nginx | Apache-2.0 | https://github.com/kubernetes/ingress-nginx | ingress-nginx-4.15.1 | 3 | 0 | 0 | 56 | none on disk | licenses/upstream-fetched/gh_kubernetes_ingress-nginx.LICENSE |
| 70 | Helm chart jaegertracing/jaeger | Apache-2.0 | https://github.com/jaegertracing/helm-charts | jaeger-4.21.0 | 1 | 18 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_jaegertracing_helm-charts.LICENSE |
| 71 | Helm chart jetstack/cert-manager | Apache-2.0 | https://github.com/cert-manager/cert-manager | cert-manager-v1.21.3 | 4 | 72 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_cert-manager_cert-manager.LICENSE |
| 72 | Helm chart kedacore/keda | Apache-2.0 | https://github.com/kedacore/charts | keda-2.21.1 | 3 | 47 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kedacore_charts.LICENSE |
| 73 | Helm chart kyverno/kyverno | Apache-2.0 | https://github.com/kyverno/kyverno | kyverno-3.10.0 | 13 | 199 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kyverno_kyverno.LICENSE |
| 74 | Helm chart metrics-server/metrics-server | Apache-2.0 | https://github.com/kubernetes-sigs/metrics-server | metrics-server-3.14.0 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kubernetes-sigs_metrics-server.LICENSE |
| 75 | Helm chart open-telemetry/opentelemetry-collector | Apache-2.0 | https://github.com/open-telemetry/opentelemetry-helm-charts | opentelemetry-collector-0.185.0 | 2 | 0 | 0 | 38 | none on disk | licenses/upstream-fetched/gh_open-telemetry_opentelemetry-helm-charts.LICENSE |
| 76 | Helm chart open-telemetry/opentelemetry-operator | Apache-2.0 | https://github.com/open-telemetry/opentelemetry-helm-charts | opentelemetry-operator-0.131.0 | 4 | 0 | 0 | 72 | none on disk | licenses/upstream-fetched/gh_open-telemetry_opentelemetry-helm-charts.LICENSE |
| 77 | Helm chart podinfo/podinfo | Apache-2.0 | https://github.com/stefanprodan/podinfo | podinfo-7.0.0 | 4 | 75 | 0 | 0 | licenses/upstream-copies/helm-chart-podinfo-7.0.0.LICENSE | licenses/upstream-fetched/gh_stefanprodan_podinfo.LICENSE |
| 78 | Helm chart prometheus-community/alertmanager | Apache-2.0 | https://github.com/prometheus-community/helm-charts | alertmanager-2.6.0 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 79 | Helm chart prometheus-community/kube-state-metrics | Apache-2.0 | https://github.com/prometheus-community/helm-charts | kube-state-metrics-9.2.0 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 80 | Helm chart prometheus-community/prometheus | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-31.2.0 | 5 | 92 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 81 | Helm chart prometheus-community/prometheus-adapter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-adapter-5.4.4 | 1 | 17 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 82 | Helm chart prometheus-community/prometheus-mysql-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-mysql-exporter-2.17.1 | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 83 | Helm chart prometheus-community/prometheus-node-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-node-exporter-6.0.0 | 1 | 17 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 84 | Helm chart prometheus-community/prometheus-pushgateway | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-pushgateway-3.11.2 | 1 | 18 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 85 | Helm chart prometheus-community/prometheus-redis-exporter | Apache-2.0 | https://github.com/prometheus-community/helm-charts | prometheus-redis-exporter-6.40.0 | 1 | 0 | 0 | 19 | none on disk | licenses/upstream-fetched/gh_prometheus-community_helm-charts.LICENSE |
| 86 | Helm chart traefik/traefik | Apache-2.0 | https://github.com/traefik/traefik-helm-chart | traefik-43.3.0 | 1 | 19 | 0 | 0 | licenses/upstream-copies/helm-chart-traefik-43.3.0.LICENSE | licenses/upstream-fetched/gh_traefik_traefik-helm-chart.LICENSE |
| 87 | Helm chart vmware-tanzu/velero | Apache-2.0 | https://github.com/vmware-tanzu/helm-charts | velero-12.2.5 | 2 | 38 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_vmware-tanzu_helm-charts.LICENSE |
| 88 | ingress-nginx cloud deploy.yaml | Apache-2.0 | https://github.com/kubernetes/ingress-nginx | — | 3 | 0 | 0 | 57 | none on disk | licenses/upstream-fetched/gh_kubernetes_ingress-nginx.LICENSE |
| 89 | Istio samples | Apache-2.0 | https://github.com/istio/istio | — | 64 | 932 | 0 | 260 | licenses/upstream-copies/istio.LICENSE | licenses/upstream-fetched/gh_istio_istio.LICENSE |
| 90 | KEDA v2.16.0 | Apache-2.0 | https://github.com/kedacore/keda | — | 3 | 47 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kedacore_keda.LICENSE |
| 91 | kube-state-metrics examples | Apache-2.0 | https://github.com/kubernetes/kube-state-metrics | — | 8 | 151 | 0 | 0 | licenses/upstream-copies/kube-state-metrics.LICENSE | licenses/upstream-fetched/gh_kubernetes_kube-state-metrics.LICENSE |
| 92 | Kubernetes Dashboard v2.7.0 | Apache-2.0 | https://github.com/kubernetes/dashboard | — | 2 | 0 | 0 | 37 | none on disk | licenses/upstream-fetched/gh_kubernetes_dashboard.LICENSE |
| 93 | kubernetes/examples | Apache-2.0 | https://github.com/kubernetes/examples | — | 84 | 1303 | 0 | 225 | licenses/upstream-copies/k8s-examples.LICENSE | licenses/upstream-fetched/gh_kubernetes_examples.LICENSE |
| 94 | Kyverno v1.13.2 install.yaml | Apache-2.0 | https://github.com/kyverno/kyverno | — | 4 | 0 | 0 | 71 | none on disk | licenses/upstream-fetched/gh_kyverno_kyverno.LICENSE |
| 95 | MetalLB v0.14.9 native | Apache-2.0 | https://github.com/metallb/metallb | — | 2 | 0 | 0 | 38 | none on disk | licenses/upstream-fetched/gh_metallb_metallb.LICENSE |
| 96 | metrics-server components.yaml | Apache-2.0 | https://github.com/kubernetes-sigs/metrics-server | — | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kubernetes-sigs_metrics-server.LICENSE |
| 97 | nfs-subdir-external-provisioner | Apache-2.0 | https://github.com/kubernetes-sigs/nfs-subdir-external-provisioner | — | 1 | 0 | 0 | 19 | none on disk | licenses/upstream-fetched/gh_kubernetes-sigs_nfs-subdir-external-provisioner.LICENSE |
| 98 | node-problem-detector | Apache-2.0 | https://github.com/kubernetes/node-problem-detector | — | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_kubernetes_node-problem-detector.LICENSE |
| 99 | podinfo kustomize/deploy | Apache-2.0 | https://github.com/stefanprodan/podinfo | — | 21 | 373 | 0 | 18 | licenses/upstream-copies/podinfo.LICENSE | licenses/upstream-fetched/gh_stefanprodan_podinfo.LICENSE |
| 100 | Rancher local-path-provisioner | Apache-2.0 | https://github.com/rancher/local-path-provisioner | — | 1 | 19 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_rancher_local-path-provisioner.LICENSE |
| 101 | sealed-secrets v0.27.3 controller.yaml | Apache-2.0 | https://github.com/bitnami-labs/sealed-secrets | — | 1 | 0 | 0 | 16 | none on disk | licenses/upstream-fetched/gh_bitnami-labs_sealed-secrets.LICENSE |
| 102 | Tekton Pipelines release.yaml | Apache-2.0 | https://github.com/tektoncd/pipeline | — | 4 | 0 | 0 | 69 | none on disk | licenses/upstream-fetched/gh_tektoncd_pipeline.LICENSE |
| 103 | Weaveworks Sock Shop | Apache-2.0 | https://github.com/microservices-demo/microservices-demo | — | 32 | 524 | 0 | 76 | licenses/upstream-copies/sock-shop.LICENSE | licenses/upstream-fetched/gh_microservices-demo_microservices-demo.LICENSE |
| 104 | Kubescape regolibrary test fixtures | Apache-2.0 | https://github.com/kubescape/regolibrary | — | 788 | 13101 | 1463 | 0 | licenses/upstream-copies/kubescape-regolibrary.LICENSE | same file as local copy (checked against github.com/kubescape/regolibrary) |
| 105 | Kubernetes website examples (content/en/examples) | CC-BY-4.0 | https://github.com/kubernetes/website | — | 238 | 4024 | 0 | 409 | licenses/upstream-copies/k8s-website.LICENSE | licenses/upstream-fetched/gh_kubernetes_website.LICENSE |
| 106 | Azure AKS Store demo | MIT | https://github.com/Azure-Samples/aks-store-demo | — | 24 | 446 | 0 | 0 | licenses/upstream-copies/aks-store.LICENSE.md | licenses/upstream-fetched/gh_Azure-Samples_aks-store-demo.LICENSE.md |
| 107 | Helm chart gitea/gitea | MIT | https://gitea.com/gitea/helm-gitea | gitea-12.7.0 | 5 | 76 | 0 | 0 | licenses/upstream-copies/helm-chart-gitea-12.7.0.LICENSE | licenses/upstream-copies/helm-chart-gitea-12.7.0.LICENSE (chart package in local Helm cache) |
| 108 | Helm chart hashicorp/consul | MPL-2.0 | https://github.com/hashicorp/vault-helm / consul-k8s | 2.1.1 | 9 | 153 | 0 | 0 | none on disk | licenses/upstream-fetched/gh_hashicorp_vault-helm.LICENSE; licenses/upstream-fetched/gh_hashicorp_consul-k8s.LICENSE |
| 109 | Helm chart hashicorp/vault | MPL-2.0 | https://github.com/hashicorp/vault-helm / consul-k8s | vault-0.35.0 | 3 | 53 | 0 | 0 | licenses/upstream-copies/helm-chart-vault-0.35.0.LICENSE | licenses/upstream-fetched/gh_hashicorp_vault-helm.LICENSE; licenses/upstream-fetched/gh_hashicorp_consul-k8s.LICENSE |
| 110 | Helm chart jupyterhub/jupyterhub | BSD-3-Clause | https://github.com/jupyterhub/zero-to-jupyterhub-k8s | jupyterhub-4.5.0 | 7 | 131 | 0 | 0 | none on disk | licenses/upstream-fetched/jupyterhub_zero-to-jupyterhub-k8s_tag-4.5.0.LICENSE |

## 7. Still open before redistribution

1. **JupyterHub license discrepancy.** The upstream LICENSE contains both BSD-3-Clause and Apache-2.0, but the catalog records BSD-3-Clause. Decide whether to record both. Proposed dataset-card wording, not applied: in section 7, change "JupyterHub Helm chart (`zero-to-jupyterhub-k8s`) | BSD-3-Clause" to "BSD-3-Clause (upstream LICENSE also contains the Apache-2.0 text)", and add a note that both sets of notice conditions are met.
2. **No combined dataset license has been chosen.** One option is to release the dataset as a collection, with each part under its upstream license and this NOTICE attached, and not to apply one license to the whole. That is Kunal's decision.
3. **Modification notice.** Apache-2.0 §4(b) asks for prominent notices that files were changed. Keeping section 2 of this NOTICE with the dataset covers this.
4. **Model license.** See `MODEL_LICENSE_NOTE.md`. This is separate from the dataset licenses.
