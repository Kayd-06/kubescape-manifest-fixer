# Kubescape Manifest Fixer — HackCulture Submission Description

---

## Project Title
**Kubescape Manifest Fixer (LoRA-adapted Qwen3.5-4B)**

## Author
Kunal Dadlani

## Idea Description (Paste-Ready)

Kubernetes workload manifests from documentation, Helm charts, and application repositories routinely fail static security checks—missing memory/CPU bounds, running as root, writable root filesystems, missing readiness/liveness probes, or overly permissive Linux capabilities. Fixing these findings by hand is repetitive and error-prone, while naive automated fixes often break workload identity, introduce new security failures, or insert unusable placeholders.

**Kubescape Manifest Fixer** is a 4B-parameter LoRA-adapted language model (`Qwen/Qwen3.5-4B`, adapter base `togethercomputer/Qwen3.5-4B`) that takes a single misconfigured Kubernetes workload manifest alongside its Kubescape findings and outputs a corrected raw YAML manifest—with no commentary or code fences—ready to be re-scanned and reviewed in a CI/CD or security workflow.

### Training Dataset (Dataset v2)
To focus on real-world applicability rather than toy YAML snippets, I built and verified **Dataset v2** locally using **Kubescape v4.0.21**:
- **Sources:** `1,640` usable unique source manifests (`788` Kubescape `regolibrary` fixtures + `852` real-world, openly licensed manifests from Kubernetes docs, demo apps, release manifests, and rendered Helm charts).
- **Scale & verification:** `29,486` total pairs independently re-verified with Kubescape v4.0.21 (`29,486 / 29,486` passed: valid single YAML workload, unchanged kind/name/container names/images, all targeted controls pass, zero new failures).
- **Training split:** `25,729` rows (`13,101` fixture + `12,628` real-world; `19,347` regression, `5,041` partial fix, `1,341` full fix) covering **17 Kubescape controls** (`C-0004` through `C-0075`), with zero structure-group overlap against the held-out fixture and real-world test sets.
- **Context-aware fixes:** Probes use sibling probes, database exec checks, curated `httpGet` health paths, or serving-port `tcpSocket` checks (`0` placeholder `cat /tmp/healthy` probes); resource limits follow image-family and `-Xmx` heuristics; `readOnlyRootFilesystem` pairs with writable `emptyDir` mounts where needed; and non-root UIDs match common base images.
- **Adaption training workflow:** The locally verified training file (`train_prompt_completion.jsonl`, `25,729` rows) was uploaded to Adaption in **raw mode** (`kubescape_manifest_fixes_raw`) without rewriting the verified YAML, and trained as a rank-16 LoRA adapter (`r=16`, `alpha=32`, 1 epoch, 272 steps).

### Verified Results
Evaluated locally on CPU with `llama.cpp` (`Q4_K_M`, identical decoding: chat mode, thinking disabled, temperature `0`, `top_k=1`, `max_tokens=4096`, `seed=0`) and scored by re-running Kubescape `v4.0.21` on every prediction (`n=300` per held-out set, `0` missing predictions):

| Evaluation Set (`n=300`) | Metric | Trained Qwen3.5-4B (LoRA) | Untuned Qwen3.5-4B | Gain |
|---|---|---:|---:|---:|
| Held-out Fixtures (`eval_set`) | **Strict success** | **97.0%** | 74.33% | **+22.67 pts** |
| Held-out Fixtures (`eval_set`) | Targeted controls pass | 97.0% | 78.67% | +18.33 pts |
| Held-out Real-World (`eval_real`) | **Strict success** | **97.0%** | 82.67% | **+14.33 pts** |
| Held-out Real-World (`eval_real`) | Targeted controls pass | 97.0% | 85.33% | +11.67 pts |

Strict success requires valid YAML, preserved workload identity, all targeted controls passing, and zero new failing controls. For context, an untuned Gemma 3 4B IT (`Q4_K_M`) baseline scored `50.0%` strict on `eval_set` and `40.33%` strict on `eval_real`.

### Scope and Honest Limits
Static Kubescape compliance and workload identity do not guarantee runtime compatibility for privileged system workloads (such as CNI/ingress DaemonSets or API-calling controllers). Some individual controls dipped slightly compared to the untuned base (4 controls per eval set), while the largest gain came on `C-0075` (`+53.2` pts on fixtures, `+53.6` pts on real-world). Outputs should always be re-scanned with Kubescape and reviewed before cluster deployment.

---

## Links

- **Hugging Face Model (open weights + model card):** `https://huggingface.co/kunald2506/kubescape-manifest-fixer-qwen3.5-4b`
- **Hugging Face Dataset (Dataset v2 + dataset card):** `https://huggingface.co/datasets/kunald2506/kubescape-manifest-fixer-dataset-v2`
- **Kaggle Model (open weights + documentation):** `https://www.kaggle.com/models/kunald06/kubescape-manifest-fixer-qwen3-5-4b`
- **Kaggle Dataset (optional, if published separately):** `https://www.kaggle.com/datasets/kunald06/kubescape-manifest-fixer-dataset-v2`
- **Source / Reproducibility Repository:** https://github.com/Kayd-06/kubescape-manifest-fixer
