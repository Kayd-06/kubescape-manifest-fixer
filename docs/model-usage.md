# How to load this adapter

This repository contains a LoRA adapter, not the full base model.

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
