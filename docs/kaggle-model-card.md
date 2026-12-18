# Kubescape Manifest Fixer: LoRA-trained Qwen3.5-4B

This is a LoRA adapter for Qwen3.5-4B that fixes Kubescape security findings in Kubernetes workload manifests. Given a misconfigured manifest plus its Kubescape findings, the model is asked to return the corrected manifest as raw YAML, with no explanation and no code fences.

- **Author / developed by:** Kunal Dadlani
- **Model type:** LoRA adapter (PEFT) on a causal language model, Qwen3_5ForConditionalGeneration
- **Library:** PEFT (the training export lists PEFT 0.15.1)
- **Base model of the adapter:** togethercomputer/Qwen3.5-4B (from adapter_config.json)
- **Training model name:** Qwen/Qwen3.5-4B. The local base-model files in qwen-eval/hf/ were downloaded from https://huggingface.co/Qwen/Qwen3.5-4B (qwen-eval/dl.sh).
- **Adapter files:** trained/extracted/adapter_model.safetensors and adapter_config.json, from the training export trained/autoscientist-a32e3352.tar.gz
- **License:** the training export does not record one. The public Hugging Face page for the base model [Qwen/Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) lists Apache-2.0. The adapter config names `togethercomputer/Qwen3.5-4B`, whose license could not be checked.
- **Status:** released as a LoRA adapter. Load it on top of Qwen/Qwen3.5-4B.

## Task

- **Input:** a Kubernetes workload manifest plus the Kubescape findings to fix. Each finding gives the control ID, name and severity, and Kubescape's fix, delete or review paths.
- **Output:** the corrected manifest as raw YAML.
- **System prompt used in training:** "You are a Kubernetes security engineer. You fix Kubescape findings in Kubernetes manifests. Reply with only the corrected manifest as YAML, with no explanation and no code fences."
- **Scanner:** Kubescape v4.0.21 was used to build and verify the dataset and to score outputs.
- **Controls (17):** C-0004, C-0013, C-0016, C-0017, C-0018, C-0034, C-0038, C-0041, C-0044, C-0045, C-0046, C-0048, C-0050, C-0055, C-0056, C-0057, C-0075.

## Uses

### Direct use
Suggesting a corrected Kubernetes workload manifest for the listed Kubescape findings, so that a person or a pipeline can review the change and re-scan it with Kubescape before applying it.

### Out-of-scope use
- Treating the output as a guarantee that the application still runs. The scorer checks that Kubescape passes and that the workload's kind, name, container names and images are kept. It does not check runtime behaviour.
- Applying fixes without review to workloads whose function depends on the settings Kubescape flags (see Limitations).
- Controls other than the 17 listed above, and multi-document manifests that rely on cross-document context.

## Training

### Training data
- **File:** dataset-v2/train_prompt_completion.jsonl (dataset v2, prompt/completion format)
- **Rows:** 25,729 (verified by line count)
- **SHA256:** aff375d6443c4c898744de6b27ba9d6c2b6e941f544780821bb6aeeff17c5f6c (verified)
- **Composition** (from dataset-v2/train_full.jsonl and dataset-v2/README.md): 13,101 rows from Kubescape regolibrary fixtures and 12,628 rows from real-world, openly licensed workload manifests. Pair types: regression 19,347, partial_fix 5,041, full_fix 1,341.
- **Verification:** every kept pair was checked with Kubescape v4.0.21. The output must parse as one YAML workload; kind, metadata.name, container names and images must be unchanged; none of the targeted controls may fail on the output; no control may fail on the output that was not failing on the input; and the output must differ from the input (dataset-v2/README.md, dataset-v2/verify_report.json).
- **Splits:** the held-out sources of the fixture and real-world eval sets do not overlap the training sources by structure group (dataset-v2/README.md).

### Training procedure and hyperparameters
From trained/extracted/adapter_config.json and trained/extracted/trainer_state.json:

| Setting | Value |
|---|---|
| Method | LoRA (peft_type: LORA, task_type: CAUSAL_LM) |
| LoRA rank r | 16 |
| LoRA alpha | 32 |
| LoRA dropout | 0.0 |
| Target modules | o_proj, up_proj, q_proj, gate_proj, down_proj, k_proj, v_proj |
| Bias | none |
| Epochs | 1 (num_train_epochs: 1, final epoch: 1.0) |
| Steps | 272 (global_step and max_steps) |
| Peak learning rate in log | 1e-05 |
| Train batch size | 1 |
| Eval interval | every 54 steps (eval_steps) |
| Final eval loss (step 272) | 0.0010381141910329461 |

Eval loss during training fell from 0.0054829916916787624 at step 56 to 0.002257744548842311 at step 110, 0.0014212727546691895 at step 164, 0.0011853774776682258 at step 218 and 0.0010381141910329461 at step 272.

The training export does not record the training hardware, training precision, run duration, or the Adaption run status and win-rate figures, so they are not stated here.

## Evaluation

### Setup
- **Runtime:** llama.cpp build 13304 (commit 2dbf557c4), llama-server, on CPU.
- **Trained model:** qwen3.5-4b-Q4_K_M.gguf with the LoRA lora-a32e3352-f16.gguf.
- **Untuned model:** the same qwen3.5-4b-Q4_K_M.gguf without the LoRA.
- **Decoding (both models):** chat mode with thinking disabled (enable_thinking: false), temperature 0, top_k 1, max_tokens 4096, seed 0, 4 workers (qwen-eval/drive2.sh, qwen-eval/run_preds_qwen.py).
- **Scorer:** dataset-v2/eval/score.py, which re-scans each output with Kubescape.
- The comparison that matters is the trained Qwen3.5-4B against its own untuned base, with the same quantization and decoding.

### Test data
- **eval_set (fixtures):** 300 rows from held-out Kubescape regolibrary fixture sources.
- **eval_real (real-world):** 300 rows from held-out real-world manifests.
- Both sets target all 17 controls.

### Metrics (percent of rows)
- **yaml_valid:** the output parses as exactly one YAML mapping. Code fences and <think> blocks are stripped first.
- **workload_kept:** same kind, metadata.name, container names and images as the input.
- **targets_pass:** none of the targeted controls fail on the output.
- **no_new_failures:** every control failing on the output was already failing on the input.
- **strict (headline):** all four of the above.

### Results: fixture set (eval_set)

| Metric | Trained | Untuned | Difference (pts) |
|---|---:|---:|---:|
| Valid YAML | 100.0 | 99.33 | +0.67 |
| Workload kept | 100.0 | 98.0 | +2.00 |
| Targeted controls pass | 97.0 | 78.67 | +18.33 |
| No new failures | 99.33 | 95.33 | +4.00 |
| **Strict success (headline)** | 97.0 | 74.33 | +22.67 |
| n | 300 | 300 | |
| missing predictions | 0 | 0 | |

Per-control fixed percentage, fixtures:

| Control | Trained fixed % | Untuned fixed % | Difference (pts) |
|---|---:|---:|---:|
| C-0004 | 97.6 | 97.6 | +0.0 |
| C-0013 | 93.5 | 98.7 | -5.2 |
| C-0016 | 97.4 | 97.4 | +0.0 |
| C-0017 | 96.6 | 100.0 | -3.4 |
| C-0018 | 96.7 | 100.0 | -3.3 |
| C-0034 | 95.2 | 58.3 | +36.9 |
| C-0038 | 100.0 | 100.0 | +0.0 |
| C-0041 | 100.0 | 100.0 | +0.0 |
| C-0044 | 100.0 | 100.0 | +0.0 |
| C-0045 | 96.3 | 92.6 | +3.7 |
| C-0046 | 100.0 | 100.0 | +0.0 |
| C-0048 | 100.0 | 93.6 | +6.4 |
| C-0050 | 97.8 | 97.8 | +0.0 |
| C-0055 | 97.5 | 96.2 | +1.3 |
| C-0056 | 96.7 | 100.0 | -3.3 |
| C-0057 | 100.0 | 100.0 | +0.0 |
| C-0075 | 93.8 | 40.6 | +53.2 |

### Results: real-world set (eval_real)

| Metric | Trained | Untuned | Difference (pts) |
|---|---:|---:|---:|
| Valid YAML | 99.33 | 99.0 | +0.33 |
| Workload kept | 99.33 | 96.0 | +3.33 |
| Targeted controls pass | 97.0 | 85.33 | +11.67 |
| No new failures | 99.33 | 98.0 | +1.33 |
| **Strict success (headline)** | 97.0 | 82.67 | +14.33 |
| n | 300 | 300 | |
| missing predictions | 0 | 0 | |

Per-control fixed percentage, real-world:

| Control | Trained fixed % | Untuned fixed % | Difference (pts) |
|---|---:|---:|---:|
| C-0004 | 98.4 | 92.1 | +6.3 |
| C-0013 | 94.2 | 96.2 | -2.0 |
| C-0016 | 98.2 | 92.9 | +5.3 |
| C-0017 | 95.7 | 92.8 | +2.9 |
| C-0018 | 96.9 | 87.5 | +9.4 |
| C-0034 | 98.8 | 86.2 | +12.6 |
| C-0038 | 94.7 | 100.0 | -5.3 |
| C-0041 | 100.0 | 96.4 | +3.6 |
| C-0044 | 100.0 | 92.3 | +7.7 |
| C-0045 | 96.6 | 96.6 | +0.0 |
| C-0046 | 94.4 | 100.0 | -5.6 |
| C-0048 | 98.0 | 91.8 | +6.2 |
| C-0050 | 98.6 | 94.2 | +4.4 |
| C-0055 | 98.3 | 91.4 | +6.9 |
| C-0056 | 100.0 | 91.7 | +8.3 |
| C-0057 | 95.2 | 97.6 | -2.4 |
| C-0075 | 100.0 | 46.4 | +53.6 |

### Summary
- **Headline metric, strict success:** trained 97.0 vs untuned 74.33 on fixtures, and trained 97.0 vs untuned 82.67 on real-world manifests.
- All four runs scored n=300 with 0 missing predictions. The fixture runs were scored on 16 Dec 2026 and the real-world runs on 18 Dec 2026.
- Not every control improved. On fixtures, the trained model scored lower than the untuned model on C-0013, C-0017, C-0018 and C-0056. On real-world manifests, it scored lower on C-0013, C-0038, C-0046 and C-0057. The largest gain is on C-0075: 93.8 vs 40.6 on fixtures, and 100.0 vs 46.4 on real-world.

### Context only: Gemma 3 4B IT baseline
Gemma 3 4B IT Q4_K_M (baseline-run/models/google_gemma-3-4b-it-Q4_K_M.gguf) was run on the same two eval sets, with the same decoding settings. It is a different model family, so it is context only and not the comparison that matters.

| Metric | Fixtures (eval_set) | Real-world (eval_real) |
|---|---:|---:|
| Valid YAML | 99.0 | 98.0 |
| Workload kept | 96.33 | 96.0 |
| Targeted controls pass | 55.67 | 44.67 |
| No new failures | 88.0 | 89.33 |
| Strict success | 50.0 | 40.33 |
| n | 300 | 300 |

## Bias, Risks, and Limitations

These limits come from dataset-v2/README.md:
- Correctness means Kubescape passes and the workload identity is kept, not that the app still works. Some fixes Kubescape requires would break real software, for example hostPath to emptyDir on node agents, automountServiceAccountToken: false on controllers that call the API, removing hostNetwork from CNI or ingress DaemonSets, and imagePullPolicy Always instead of pinning a tag.
- The resource values follow image-family heuristics, not measured usage. Health-check paths come from a curated table and fall back to tcpSocket.
- Only single workload documents are covered. Cross-document context such as Services or ServiceAccounts is not used.
- Real-world sources lean towards Kubernetes docs examples, Bitnami charts and demo apps.
- Evaluation covers 300 rows per set and the 17 listed controls, run locally with Q4_K_M quantization on CPU.

### Recommendations
Re-scan every model output with Kubescape and review it for runtime impact before applying it to a cluster.

## Environmental Impact
Not recorded. The training export does not include hardware, training hours, cloud provider or emissions.

## Model Card Authors
Kunal Dadlani.

## How to load this adapter

This repository contains a LoRA adapter, not the full base model. The same files are on Hugging Face at [kunald2506/kubescape-manifest-fixer-qwen3.5-4b](https://huggingface.co/kunald2506/kubescape-manifest-fixer-qwen3.5-4b). The training dataset is [kunald2506/kubescape-manifest-fixer-dataset-v2](https://huggingface.co/datasets/kunald2506/kubescape-manifest-fixer-dataset-v2).

Download this Kaggle model, then load the adapter from the downloaded folder:

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base = "Qwen/Qwen3.5-4B"
adapter = "kunald2506/kubescape-manifest-fixer-qwen3.5-4b"

tokenizer = AutoTokenizer.from_pretrained(adapter)
model = AutoModelForCausalLM.from_pretrained(base)
model = PeftModel.from_pretrained(model, adapter)
```

The adapter config records `base_model_name_or_path` as `togethercomputer/Qwen3.5-4B`. Training used `Qwen/Qwen3.5-4B`.

Input: a Kubernetes workload manifest plus its Kubescape findings. Output: the corrected manifest as raw YAML, with no explanation and no code fences.
