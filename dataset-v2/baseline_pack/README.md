# Baseline inference pack (Kubescape fixer v2)

Two eval sets, 300 prompts each. Run the **base model** on both before training, and the tuned model on both after.

| file | what |
|---|---|
| `eval_set_requests.jsonl` | held-out regolibrary-fixture eval (same 79 held-out source manifests as v1) |
| `eval_real_requests.jsonl` | held-out real-world eval (132 manifests from projects/structures/images never seen in train) |
| `*_prompts.txt` | the same prompts as plain text blocks (`===== ID: ... =====`) for copy-paste |
| `run_baseline.py` | optional sender for any OpenAI-compatible endpoint (not run during the build) |

Each request line: `{"id", "messages": [system, user], "prompt"}`. Use `messages` for chat models, or `prompt` (system text + task in one string) for completion-style / Adaption raw mode — this is exactly the `prompt` field the model is trained on.

Use the same decoding for base and tuned (temperature 0, max output ≥ 4096 tokens; real-world prompts are up to ~12k characters, so allow ≥ 8k context).

## Prediction format
One JSON object per line, one line per id:
```
{"id": "ksfix2-test-00123", "output": "<the model's raw reply>"}
```
`output` is the raw text; the scorer strips `<think>…</think>` blocks and one ```yaml fence. Missing ids score 0.

## Score
```
cd ../eval
python3 score.py --eval eval_set.jsonl  --pred base_preds_eval_set.jsonl  --out base_eval_set.json
python3 score.py --eval eval_real.jsonl --pred base_preds_eval_real.jsonl --out base_eval_real.json
```
Headline metric: `strict` (valid single YAML workload, same kind/name/containers/images, all targeted controls pass, no new failing control), plus per-control fix rates. Sanity: `--pred reference` = 100% strict, `--pred echo` = 0% strict on both sets.
