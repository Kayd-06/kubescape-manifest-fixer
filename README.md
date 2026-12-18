# Kubescape Manifest Fixer

A LoRA adapter for Qwen3.5-4B that fixes Kubescape security findings in Kubernetes workload manifests. The input is one misconfigured workload manifest plus its Kubescape findings. The output is the corrected manifest as raw YAML, with no explanation and no code fences.

- **Author:** Kunal Dadlani
- **Base model:** Qwen/Qwen3.5-4B. The adapter config records the base model as `togethercomputer/Qwen3.5-4B`.
- **Adapter:** LoRA, rank 16, alpha 32, 1 epoch, 272 steps
- **Scanner:** Kubescape v4.0.21

## Published artifacts

The adapter weights and the full dataset are not stored in this repository. They are published here:

- Hugging Face model: https://huggingface.co/kunald2506/kubescape-manifest-fixer-qwen3.5-4b
- Hugging Face dataset: https://huggingface.co/datasets/kunald2506/kubescape-manifest-fixer-dataset-v2
- Kaggle model: https://www.kaggle.com/models/kunald06/kubescape-manifest-fixer-qwen3-5-4b
- Kaggle dataset: https://www.kaggle.com/datasets/kunald06/kubescape-manifest-fixer-dataset-v2

## Results

Both models were run locally on CPU with llama.cpp, using the same Q4_K_M quantization and the same decoding: chat mode, thinking disabled, temperature 0, top_k 1, max_tokens 4096, seed 0. Each prediction was scored by re-running Kubescape v4.0.21. Each held-out set has 300 rows, with no missing predictions.

| Evaluation set | Metric | Trained Qwen3.5-4B (LoRA) | Untuned Qwen3.5-4B | Gain |
|---|---|---:|---:|---:|
| Held-out fixtures (`eval_set`) | Strict success | **97.0%** | 74.33% | **+22.67 pts** |
| Held-out fixtures (`eval_set`) | Targeted controls pass | 97.0% | 78.67% | +18.33 pts |
| Held-out real-world (`eval_real`) | Strict success | **97.0%** | 82.67% | **+14.33 pts** |
| Held-out real-world (`eval_real`) | Targeted controls pass | 97.0% | 85.33% | +11.67 pts |

Strict success requires valid YAML, preserved workload identity, all targeted controls passing, and no new failing controls.

The score files are in `results/`. The prediction files used for those scores are there too.

## What is in this repository

- `dataset-v2/scripts/`: dataset build, generation, export, and verification scripts.
- `dataset-v2/eval/`: the Kubescape scorer and the two 300-row held-out eval sets.
- `dataset-v2/baseline_pack/`: request files used for the evaluation runs.
- `dataset-v2/sources/`: upstream provenance.
- `dataset-v2/verify_report.json`: independent verification result, 29,486 rows and `verified_ok` 29,486.
- `eval/`: inference and evaluation scripts used for the Qwen comparison.
- `results/`: scores and predictions for the tuned adapter and the untuned base.
- `docs/`: model card, dataset card, reproducibility guide, submission description, and adapter config.
- `licenses-and-notices/`: attribution and upstream license texts for the dataset sources.

## Dataset

Dataset v2 has 29,486 Kubescape-verified pairs built from 1,640 usable source manifests: 788 Kubescape regolibrary fixtures and 852 openly licensed real-world workload manifests. The training file `train_prompt_completion.jsonl` has 25,729 rows. It was uploaded to Adaption in raw mode, and the downloaded prompt and completion pairs matched the local file.

No single combined license is declared for the dataset. Each part stays under the license of the upstream source it came from. See `licenses-and-notices/` and `docs/dataset-card.md`.

## Limits

Static Kubescape compliance and preserved workload identity do not guarantee that every workload will run unchanged in production. Outputs should be re-scanned with Kubescape and reviewed before deployment.
