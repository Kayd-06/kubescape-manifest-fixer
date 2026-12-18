# Kubescape Manifest Fixer — Reproducibility Guide

> Commands below use the original workspace layout under `/workspace/kubescape-fixer/`. In this repository, the dataset scripts are under `dataset-v2/scripts/`, the scorer is `dataset-v2/eval/score.py`, and the evaluation scripts are under `eval/`. The adapter weights and the full dataset are published separately; see the README.

This guide documents how Dataset v2 was built and verified, how the LoRA adapter was trained, and how the local evaluation was run.

---

## 1. Key Tool Versions and Artifact Checksums

Verified on disk:

- **Kubescape:** `v4.0.21` (`/workspace/kubescape-fixer/kubescape`)
- **Helm (used during source collection on 15 Dec 2026):** `v3.16.4` (per `dataset-v2/sources/SOURCES.md`)
- **PEFT (recorded in training export `trained/extracted/README.md`):** `0.15.1`
- **llama.cpp:** build `13304` (commit `2dbf557c4`, binaries in `baseline-run/llama/llama-b13304/`, source in `qwen-eval/llama.cpp-b13304/`)

| Artifact | Path | Size (bytes) | SHA256 |
|---|---|---:|---|
| Training JSONL | `dataset-v2/train_prompt_completion.jsonl` | 137,289,616 | `aff375d6443c4c898744de6b27ba9d6c2b6e941f544780821bb6aeeff17c5f6c` |
| Training export archive | `trained/autoscientist-a32e3352.tar.gz` | 82,587,650 | `8a01b84a46188ca99e110e5b43a5d44691fd8ab9cd647b3a611bf14cc93f761c` |
| PEFT LoRA weights | `trained/extracted/adapter_model.safetensors` | 84,972,248 | `cfdf9545b32aa52444a2a05037b7e62e0f5a6c024fda7189d740c987d1b6051e` |
| GGUF LoRA weights (F16) | `qwen-eval/lora-a32e3352-f16.gguf` | 42,485,280 | `d87ca80b8b5d77d5f72ed2760e6f11edd8c9714139e82836fd346f33f0c992b6` |

---

## 2. Rebuilding and Verifying Dataset v2

### Prerequisites on Disk
- Kubescape `v4.0.21` binary at `/workspace/kubescape-fixer/kubescape`
- v1 regolibrary fixture corpus at `/workspace/kubescape-fixer/corpus/*.yaml`
- Cloned repos, release manifests, and rendered Helm charts at `/workspace/kubescape-fixer/v2-src/` (`repos/`, `release/`, `helm/`), as cataloged in `dataset-v2/sources/SOURCES.md`
- Python 3 with `PyYAML`

### Build and Verification Commands
From `/workspace/kubescape-fixer/dataset-v2` (verified in `dataset-v2/README.md` and `dataset-v2/scripts/`):

```bash
cd /workspace/kubescape-fixer/dataset-v2
python3 scripts/collect.py \
  && python3 scripts/stage1.py \
  && python3 scripts/gen.py \
  && python3 scripts/export.py \
  && python3 scripts/verify.py
```

What each stage does:
1. `scripts/collect.py` — Extracts single-workload YAML documents from `../v2-src` into `corpus_real/` and writes provenance to `sources/sources.json`.
2. `scripts/stage1.py` — Normalizes and deduplicates `../corpus/*.yaml` and `corpus_real/*.yaml`, hardens every manifest across the 17 controls, scans originals and hardened outputs with Kubescape, and writes `work/stage1.json`.
3. `scripts/gen.py` — Generates `regression`, `partial_fix`, and `full_fix` pairs, applies leak-free structure-group splitting (`train`, `test`, `test_real`), and writes `work/rows.json`.
4. `scripts/export.py` — Writes `*_prompt_completion.jsonl`, `*_messages.jsonl`, `*_alpaca.jsonl`, `*_full.jsonl`, stratified 300-row eval sets (`eval/eval_set.jsonl` with seed 42, `eval/eval_real.jsonl` with seed 43), and `baseline_pack/` request files.
5. `scripts/verify.py` — Independently re-scans every input and answer across `train`, `test`, and `test_real` with Kubescape `v4.0.21` and writes `verify_report.json`.

Expected `verify_report.json`:
```json
{
 "kubescape": "Your current version is: v4.0.21",
 "rows": 29486,
 "verified_ok": 29486,
 "failures": {},
 "input_failure_list_mismatch": 0
}
```

### Scorer Sanity Checks
From `/workspace/kubescape-fixer/dataset-v2/eval` (verified in `dataset-v2/README.md` and `eval/score.py`):

```bash
cd /workspace/kubescape-fixer/dataset-v2/eval
python3 score.py --eval eval_set.jsonl  --pred reference   # expect 100.0% strict
python3 score.py --eval eval_set.jsonl  --pred echo        # expect 0.0% strict
python3 score.py --eval eval_real.jsonl --pred reference   # expect 100.0% strict
python3 score.py --eval eval_real.jsonl --pred echo        # expect 0.0% strict
```

---

## 3. Training Setup (Adaption Raw Mode)

Training was performed on Adaption using the locally verified file `dataset-v2/train_prompt_completion.jsonl` (`25,729` rows, columns `prompt` and `completion`, SHA256 `aff375d6443c4c898744de6b27ba9d6c2b6e941f544780821bb6aeeff17c5f6c`), uploaded in **raw mode** as `kubescape_manifest_fixes_raw` (no data adaptation / YAML rewriting by Adaption).

The resulting export archive is saved locally at `trained/autoscientist-a32e3352.tar.gz` and extracted in `trained/extracted/`.

### Verified Model and Hyperparameters
Directly from `trained/extracted/adapter_config.json`, `trained/extracted/trainer_state.json`, and `trained/extracted/README.md`:

- **Adapter base model (`base_model_name_or_path`):** `togethercomputer/Qwen3.5-4B`
- **Training / Hugging Face base model:** `Qwen/Qwen3.5-4B` (`Qwen3_5ForConditionalGeneration`)
- **PEFT version:** `0.15.1`
- **Method:** `LORA` (`task_type: CAUSAL_LM`)
- **Rank (`r`):** `16`
- **Alpha (`lora_alpha`):** `32`
- **Dropout (`lora_dropout`):** `0.0`
- **Bias:** `none`
- **Target modules:** `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` (vision encoder modules under `model.visual.*` excluded)
- **Epochs:** `1` (`num_train_epochs: 1`, final `epoch: 1.0`)
- **Steps:** `272` (`global_step: 272`, `max_steps: 272`)
- **Peak learning rate in log:** `1e-05`
- **Per-device train batch size (`train_batch_size`):** `1`
- **Eval interval (`eval_steps`):** `54`
- **Logged eval loss trajectory:** `0.005483` (step 56) → `0.002258` (step 110) → `0.001421` (step 164) → `0.001185` (step 218) → `0.001038` (step 272)

### Not Recorded in the Training Export
The exported archive does **not** record the Adaption training hardware/GPU type, numeric precision (`bf16`/`fp16`), gradient accumulation steps, wall-clock duration, random seed, or Adaption UI run status/win-rate figures. Re-running training on another platform requires setting those values explicitly.

---

## 4. Reproducing the Local Evaluation

All evaluation runs compared the **trained LoRA on Qwen3.5-4B** against the **untuned Qwen3.5-4B base** using identical `Q4_K_M` quantization and identical decoding parameters on CPU.

### Step 4.1: Download Base Model Weights
Verified in `qwen-eval/dl.sh`:
```bash
bash /workspace/kubescape-fixer/qwen-eval/dl.sh
```
This downloads `Qwen/Qwen3.5-4B` files from `https://huggingface.co/Qwen/Qwen3.5-4B/resolve/main/` into `/workspace/kubescape-fixer/qwen-eval/hf/`.

### Step 4.2: GGUF Base Model and LoRA Adapter
The local evaluation used:
- Base model GGUF: `/workspace/kubescape-fixer/qwen-eval/qwen3.5-4b-Q4_K_M.gguf` (quantized from `qwen3.5-4b-f16.gguf`)
- LoRA GGUF: `/workspace/kubescape-fixer/qwen-eval/lora-a32e3352-f16.gguf`

Conversion tools present on disk:
- `qwen-eval/llama.cpp-b13304/convert_hf_to_gguf.py`
- `qwen-eval/llama.cpp-b13304/convert_lora_to_gguf.py`
- `baseline-run/llama/llama-b13304/llama-quantize`

*(Note: the exact one-off shell invocation used to produce `qwen3.5-4b-f16.gguf`, `qwen3.5-4b-Q4_K_M.gguf`, and `lora-a32e3352-f16.gguf` was not saved in a script on disk, so only the verified binaries and resulting artifact hashes are listed here.)*

### Step 4.3: Run Paired Inference and Scoring
Verified in `qwen-eval/drive2.sh` and `qwen-eval/run_preds_qwen.py`:

```bash
bash /workspace/kubescape-fixer/qwen-eval/drive2.sh
```

`drive2.sh` alternates between `tuned` and `base` in 50-row resumable chunks across `eval_set` (300 rows) and `eval_real` (300 rows):
- **Server command (`tuned` adds `--lora lora-a32e3352-f16.gguf`):**
  ```bash
  ../baseline-run/llama/llama-b13304/llama-server \
    -m qwen3.5-4b-Q4_K_M.gguf [--lora lora-a32e3352-f16.gguf] \
    -c 65536 --parallel 4 -t 8 --cache-ram 0 -ctxcp 0 \
    --host 127.0.0.1 --port 8090 --jinja --no-webui
  ```
- **Client command (`run_preds_qwen.py`):**
  ```bash
  venv/bin/python run_preds_qwen.py \
    ../dataset-v2/baseline_pack/<split>_requests.jsonl \
    results/<model>_preds_<split>.jsonl \
    --mode chat --workers 4 --limit 50
  ```
- **Decoding settings (both models):** OpenAI chat endpoint (`/v1/chat/completions`), `chat_template_kwargs: {"enable_thinking": false}`, `temperature: 0`, `top_k: 1`, `max_tokens: 4096`, `seed: 0`, `cache_prompt: false`.
- **Scoring command (per model and split):**
  ```bash
  cd /workspace/kubescape-fixer/dataset-v2
  python3 eval/score.py \
    --eval eval/<split>.jsonl \
    --pred ../qwen-eval/results/<model>_preds_<split>.jsonl \
    --out ../qwen-eval/results/<model>_<split>.json
  ```

### Step 4.4: Expected Score Summary
Verified from `qwen-eval/results/{tuned,base}_eval_{set,real}.json`:

| Split (`n=300`, `0` missing) | Model | `yaml_valid` | `workload_kept` | `targets_pass` | `no_new_failures` | `strict` |
|---|---|---:|---:|---:|---:|---:|
| `eval_set` (fixtures) | Trained Qwen3.5-4B (LoRA) | 100.0 | 100.0 | 97.0 | 99.33 | **97.0** |
| `eval_set` (fixtures) | Untuned Qwen3.5-4B | 99.33 | 98.0 | 78.67 | 95.33 | **74.33** |
| `eval_real` (real-world) | Trained Qwen3.5-4B (LoRA) | 99.33 | 99.33 | 97.0 | 99.33 | **97.0** |
| `eval_real` (real-world) | Untuned Qwen3.5-4B | 99.0 | 96.0 | 85.33 | 98.0 | **82.67** |
