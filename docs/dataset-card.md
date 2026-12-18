# Kubescape Manifest Fixer — Dataset v2

Dataset v2 is a Kubescape-verified training and evaluation dataset for repairing security misconfigurations in Kubernetes workload manifests. Each row pairs a single misconfigured Kubernetes workload manifest and its targeted Kubescape findings with a corrected manifest verified to pass those findings without introducing regressions or altering workload identity.

- **Author:** Kunal Dadlani
- **Built:** 15 Dec 2026
- **Scanner / verifier:** Kubescape `v4.0.21`
- **Primary training file:** `dataset-v2/train_prompt_completion.jsonl` (`25,729` rows, columns `prompt` and `completion`)
- **Training file SHA256:** `aff375d6443c4c898744de6b27ba9d6c2b6e941f544780821bb6aeeff17c5f6c` (`137,289,616` bytes)
- **Status:** Released with the upstream license and notice bundle in `licenses-and-notices/`.
- **Hugging Face dataset:** [kunald2506/kubescape-manifest-fixer-dataset-v2](https://huggingface.co/datasets/kunald2506/kubescape-manifest-fixer-dataset-v2)
- **Model trained on this dataset:** [Hugging Face](https://huggingface.co/kunald2506/kubescape-manifest-fixer-qwen3.5-4b) and [Kaggle](https://www.kaggle.com/models/kunald06/kubescape-manifest-fixer-qwen3-5-4b)

---

## 1. How This Dataset Was Used in Training (Adaption Raw Mode)

All manifests in Dataset v2 were collected, hardened, mutated, and verified **locally** with Kubescape `v4.0.21`.

The training file `dataset-v2/train_prompt_completion.jsonl` (`25,729` rows, two fields: `prompt` and `completion`) was uploaded to Adaption in **raw mode** under the dataset name `kubescape_manifest_fixes_raw`. When downloaded back from Adaption, all `prompt`/`completion` pairs matched the local file and the adapted columns were empty — Adaption did **not** rewrite or adapt the verified YAML. Training ran directly on these locally verified pairs.

---

## 2. Task Format

- **Input (`prompt`):** System instruction + task instruction + list of targeted Kubescape findings (control ID, control name, severity, and Kubescape's fix/delete/review paths) + the input Kubernetes workload manifest in YAML.
- **Output (`completion`):** The corrected Kubernetes workload manifest as raw YAML, with no explanation and no Markdown code fences.
- **System prompt:**
  > `You are a Kubernetes security engineer. You fix Kubescape findings in Kubernetes manifests. Reply with only the corrected manifest as YAML, with no explanation and no code fences.`

In `train_prompt_completion.jsonl`, `prompt` is `system + "\n\n" + user` and `completion` is the verified YAML answer. Combined `prompt` + `completion` length ranges from `790` to `24,041` characters (median `3,767`, 95th percentile `13,019`; `dataset-v2/README.md` notes 23 pairs exceeding the 24,000-character build cap were dropped).

---

## 3. Dataset Composition and Splits

Dataset v2 combines the v1 Kubescape `regolibrary` fixture corpus (`788` unique manifests) with `854` collected real-world, openly licensed workload manifests (`852` usable; `2` real-world documents were not parsed by Kubescape), totaling **`1,640` usable unique source manifests** and **`29,486` verified pairs**.

| Split / File | Rows | Unique Sources | Source Groups | Median Manifest Size | Description |
|---|---:|---:|---:|---:|---|
| `train` (`train_prompt_completion.jsonl` / `train_full.jsonl`) | 25,729 | 1,427 | 742 | 1,504 B | 13,101 fixture rows + 12,628 real-world rows |
| `test` (`test_prompt_completion.jsonl` / `test_full.jsonl`) | 1,463 | 79 | 32 | 1,227 B | Held-out regolibrary fixture sources (same 79 sources as v1) |
| `test_real` (`test_real_prompt_completion.jsonl` / `test_real_full.jsonl`) | 2,294 | 132 | 99 | 2,781 B | Held-out real-world sources from unseen projects/images/structures |
| `eval/eval_set.jsonl` | 300 | — | — | — | Stratified draw from `test` (`>= 12` rows per control; seed 42) |
| `eval/eval_real.jsonl` | 300 | — | — | — | Stratified draw from `test_real` (`>= 12` rows per control; seed 43) |
| **Total verified pairs (`train` + `test` + `test_real`)** | **29,486** | **1,638\*** | **873** | — | Independently re-verified (`verified_ok: 29486`) |

\* 1,640 usable source manifests were scanned in Stage 1; 1,638 contributed at least one kept pair across `train` (1,427), `test` (79), and `test_real` (132).

### Pair Types

| Pair Type | `train` | `test` (fixtures) | `test_real` | `eval_set` | `eval_real` |
|---|---:|---:|---:|---:|---:|
| `regression` (controlled misconfiguration injected into a hardened manifest) | 19,347 | 1,068 | 1,795 | 177 | 203 |
| `partial_fix` (subset of original manifest findings targeted) | 5,041 | 316 | 381 | 73 | 55 |
| `full_fix` (all fixable original manifest findings targeted) | 1,341 | 79 | 118 | 50 | 42 |
| **Total** | **25,729** | **1,463** | **2,294** | **300** | **300** |

### Workload Kinds

- **`train` (`25,729` rows):** Pod `12,061` · Deployment `8,785` · StatefulSet `1,763` · CronJob `1,566` · Job `845` · DaemonSet `596` · ReplicaSet `113`.
- **`test` (`1,463` rows):** Pod `982` · Deployment `258` · CronJob `169` · Job `19` · StatefulSet `18` · DaemonSet `17`.
- **`test_real` (`2,294` rows):** Deployment `1,094` · StatefulSet `407` · Pod `368` · DaemonSet `250` · Job `175`.

### Leakage Prevention

- **Fixture sources:** Grouped by structure signature (seed 7, 10% held out), preserving the exact 79 held-out fixture sources from v1.
- **Real-world sources:** Connected components computed via union-find over structure signature, project (chart, repo directory, or release file), and non-generic image repository. Any component sharing a structure signature with a fixture-train source is forced into `train`. Roughly 15% of real-world sources (whole components, `<= 40` sources each) are held out as `test_real`.
- **Verified overlap:** `train ∩ test` source groups = `0`; `train ∩ test_real` source groups = `0`.

---

## 4. Controls Covered (17 Kubescape Controls)

| Control ID | Kubescape Control Name | `train` Rows | `eval_set` Rows | `eval_real` Rows |
|---|---|---:|---:|---:|
| `C-0004` | Resources memory limit and request | 4,503 | 82 | 63 |
| `C-0013` | Non-root containers | 4,047 | 77 | 52 |
| `C-0016` | Allow privilege escalation | 4,921 | 78 | 56 |
| `C-0017` | Immutable container filesystem | 5,027 | 88 | 69 |
| `C-0018` | Configured readiness probe | 2,533 | 60 | 32 |
| `C-0034` | Automatic mapping of service account | 4,792 | 84 | 80 |
| `C-0038` | Host PID/IPC privileges | 2,427 | 27 | 19 |
| `C-0041` | HostNetwork access | 2,685 | 29 | 28 |
| `C-0044` | Container hostPort | 2,129 | 21 | 26 |
| `C-0045` | Writable hostPath mount | 2,334 | 27 | 29 |
| `C-0046` | Insecure capabilities | 2,896 | 26 | 36 |
| `C-0048` | HostPath mount | 4,608 | 47 | 49 |
| `C-0050` | Resources CPU limit and request | 4,414 | 89 | 69 |
| `C-0055` | Linux hardening | 3,271 | 79 | 58 |
| `C-0056` | Configured liveness probe | 2,448 | 61 | 36 |
| `C-0057` | Privileged container | 3,278 | 28 | 42 |
| `C-0075` | Image pull policy on latest tag | 2,214 | 32 | 28 |

---

## 5. Quality, Originality, and Verification

### Context-Aware Fix Policy (v2 vs v1)
To improve real-world applicability over placeholder remediations, Dataset v2 applies image- and manifest-aware fix rules (`dataset-v2/scripts/ksfix.py`):

- **Readiness / liveness probes (`C-0018`, `C-0056`):** Copies the handler of an existing sibling probe (`liveness` ↔ `readiness` or `startupProbe`); uses database exec checks by image (`redis-cli ping`, `pg_isready`, `mysqladmin ping`, `mariadb-admin ping`, `mongosh` ping); uses curated `httpGet` health paths (e.g., Prometheus `/-/ready`/`/-/healthy`, Grafana `/api/health`, podinfo `/readyz`/`/healthz`, MinIO, Consul, Loki/Tempo, nginx, exporters); falls back to `tcpSocket` on the serving port or well-known default ports; and leaves portless utility/batch containers untargeted rather than writing fake probes. Across all `29,486` rows, `cat /tmp/healthy` probes appear **`0` times** (down from `1,705` in v1 train alone); `httpGet` probes were added in `3,409` rows, `tcpSocket` in `933`, `exec` in `456`, and copied `grpc` in `77`.
- **Resource requests / limits (`C-0004`, `C-0050`):** Sized by image family (JVM/search/streaming, databases, caches, proxies/web servers, exporters/reloaders, shell utilities, init containers) and `-Xmx` heap flags when present; derives missing requests/limits from existing bounds. The generic `128Mi`/`256Mi` fallback appears in `1,604` of `29,486` rows.
- **Read-only root filesystem (`C-0017`):** Sets `readOnlyRootFilesystem: true` and mounts `emptyDir` volumes for writable paths (`/tmp`, plus `/var/cache/nginx` and `/var/run` for stock nginx) when not already mounted (`7,724` rows).
- **Non-root execution (`C-0013`):** Sets image-appropriate `runAsUser` and `runAsGroup` when unset or `0` (Bitnami `1001`, distroless/Chainguard `65532`, `nginx-unprivileged` `101`, otherwise `1000`).

### Independent Deterministic Verification
Every kept pair across `train`, `test`, and `test_real` was independently re-scanned with Kubescape `v4.0.21` by `dataset-v2/scripts/verify.py` (`dataset-v2/verify_report.json`):

- Output parses as a single YAML workload document.
- `kind`, `metadata.name`, container names, and container images match the input exactly.
- Zero targeted controls fail on the output.
- No control fails on the output that was not already failing on the input.
- Output differs from input.
- **Result:** `rows: 29486`, `verified_ok: 29486`, `failures: {}`, `input_failure_list_mismatch: 0`.
- **Scorer sanity (`dataset-v2/eval/score.py`):** `reference` scores `100%` strict and `echo` scores `0%` strict on both `eval_set` and `eval_real`.

---

## 6. Files in this dataset

- `train_prompt_completion.jsonl`, `test_prompt_completion.jsonl`, `test_real_prompt_completion.jsonl`: `{"prompt", "completion"}` JSONL files. `train_prompt_completion.jsonl` is the file used for training.
- `train_full.jsonl`, `test_full.jsonl`, `test_real_full.jsonl`: full records with provenance and scan metadata (`id`, `origin`, `source`, `source_project`, `source_url`, `source_license`, `source_group`, `pair_type`, `targets`, `input_failures`, `output_failures`, `system`, `user`, `manifest`, `answer`).
- `eval/eval_set.jsonl`, `eval/eval_real.jsonl`, `eval/score.py`: held-out 300-row eval sets and the Kubescape scorer.
- `sources/SOURCES.md`, `sources/sources.json`: upstream provenance.
- `licenses-and-notices/`: attribution and notice bundle, including the upstream license texts. It is not a new license for the dataset.
- `verify_report.json`: independent verification report.
- `README.md`: this dataset card.

---

## 7. Upstream Sources and Licenses

Every row in `*_full.jsonl` preserves its upstream provenance (`source`, `source_project`, `source_url`, `source_license`). Full per-source tables and per-document records are in `dataset-v2/sources/SOURCES.md` and `dataset-v2/sources/sources.json`.

### Source Document Breakdown by License

| Corpus | Upstream License | Source Docs | `train` Rows | `test` Rows | `test_real` Rows |
|---|---|---:|---:|---:|---:|
| Kubescape `regolibrary` fixtures (`github.com/kubescape/regolibrary`) | Apache-2.0 | 788 | 13,101 | 1,463 | 0 |
| Real-world repos, release manifests & rendered Helm charts | Apache-2.0 | 568 | 7,745 | 0 | 1,885 |
| Kubernetes website examples (`github.com/kubernetes/website`) | CC-BY-4.0 | 238 | 4,024 | 0 | 409 |
| Azure AKS Store demo & Gitea Helm chart | MIT | 29 | 522 | 0 | 0 |
| HashiCorp Vault / Consul Helm charts | MPL-2.0 | 12 | 206 | 0 | 0 |
| JupyterHub Helm chart (`zero-to-jupyterhub-k8s`) | BSD-3-Clause (upstream LICENSE also contains the Apache-2.0 text) | 7 | 131 | 0 | 0 |
| **Total** | **5 upstream licenses** | **1,642\*** | **25,729** | **1,463** | **2,294** |

\* `788` fixture docs + `854` collected real-world docs (`852` usable after Kubescape parsing). Total Apache-2.0 rows in `train`: `13,101 + 7,745 = 20,846`.

### Attribution and Licensing Notes
- **No single combined license is declared** for this dataset. Kaggle lists the license as Other (specified in description). Each part stays under the license of the upstream source it came from. The attribution and notice bundle is in `licenses-and-notices/`, and it covers all five upstream licenses:
  - **CC-BY-4.0** (Kubernetes website examples — The Kubernetes Authors): attribution required when redistributing.
  - **Apache-2.0** (regolibrary, Bitnami charts, Istio, Google Online Boutique, Prometheus/Grafana/Argo/etc.): preserve attribution and `NOTICE` files.
  - **MPL-2.0** (HashiCorp Vault/Consul charts): preserve license notices and MPL-2.0 file-level requirements.
  - **MIT** (Azure AKS Store demo, Gitea chart) and **BSD-3-Clause** (JupyterHub chart): preserve copyright and license notices.
- Rendered Helm documents were generated with `helm template` (Helm `v3.16.4`) from public chart repositories on 15 Dec 2026 and are derived works of those charts. Container images referenced in manifests were neither pulled nor redistributed.

---

## 8. Limitations

- **Static posture vs. runtime compatibility:** Verification guarantees that Kubescape `v4.0.21` passes and workload identity is preserved, not that every workload will run without adjustment in production. Some Kubescape remediations can break specialized workloads (e.g., replacing `hostPath` with `emptyDir` on node agents/log shippers, setting `automountServiceAccountToken: false` on API-calling controllers/operators, removing `hostNetwork` on CNI/ingress DaemonSets, or setting `imagePullPolicy: Always` instead of pinning an immutable tag).
- **Heuristic values:** Resource limits/requests are image-family heuristics rather than observed production metrics; health endpoints come from a curated table with `tcpSocket` fallback.
- **Single-document scope:** Multi-document YAML files were split; cross-document context (such as Services, RBAC, or ServiceAccounts) is not included.
- **Source skew:** Real-world sources lean toward Kubernetes documentation examples, Bitnami Helm charts, and demo applications. `test_real` includes distinct directories/structures from some upstream repos (such as Kubernetes docs and Istio samples) that also appear in `train`.
- **Synthetic regressions:** `regression` rows (`19,347` of `25,729` train rows) are created by intentionally introducing control failures into hardened manifests; `partial_fix` and `full_fix` rows use original manifests as-is.
