# Model license note — Kubescape Manifest Fixer adapter

Local note, 19 Dec 2026 (IST). Nothing was published, and the model card was not changed.

## What the local files record

- `trained/extracted/adapter_config.json`: `base_model_name_or_path` = `togethercomputer/Qwen3.5-4B`.
- `trained/extracted/README.md`: the auto-generated export card. Its front matter says `base_model: togethercomputer/Qwen3.5-4B`, and its body says `**License:** [More Information Needed]`. **The adapter export does not record a license.**
- `model-card/README.md` (line 18): "License: not recorded in the training export; not stated here." It also says the training model name was `Qwen/Qwen3.5-4B`, and that the local base-model files in `qwen-eval/hf/` were downloaded from `https://huggingface.co/Qwen/Qwen3.5-4B` (`qwen-eval/dl.sh`).
- `qwen-eval/hf/` has no LICENSE file or README. It holds only config, tokenizer, processor and weight files.
- A search of `/workspace/kubescape-fixer` found no other local record of a license for Qwen/Qwen3.5-4B.

## What the public base-model page states (upstream base-model license)

- https://huggingface.co/Qwen/Qwen3.5-4B model card metadata: `license: apache-2.0`, `license_link: https://huggingface.co/Qwen/Qwen3.5-4B/blob/main/LICENSE`. The Hub API also reports `license: apache-2.0`.
- The repository LICENSE file (https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/LICENSE) is the Apache License 2.0, and its appendix reads "Copyright 2026 Alibaba Cloud".
- This is the license of the **upstream base model**. It is not a license recorded for the trained adapter.
- The adapter config names `togethercomputer/Qwen3.5-4B`. That Hugging Face repository returned HTTP 401 to an unauthenticated request on 19 Dec 2026, so its license could not be checked.

## Implication (not applied)

If the adapter is released, the base model's Apache-2.0 terms would normally carry over to derivative works. That would mean including the Apache-2.0 text and the notice "Copyright 2026 Alibaba Cloud", and stating changes. Whether to state Apache-2.0 on the model card is Kunal's decision. The model card still says the license is not recorded.
