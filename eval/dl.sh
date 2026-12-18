set -e
cd /workspace/kubescape-fixer/qwen-eval/hf
for f in config.json tokenizer.json tokenizer_config.json vocab.json merges.txt chat_template.jinja model.safetensors.index.json preprocessor_config.json video_preprocessor_config.json model.safetensors-00001-of-00002.safetensors model.safetensors-00002-of-00002.safetensors; do
  curl -sSL -C - -o $f https://huggingface.co/Qwen/Qwen3.5-4B/resolve/main/$f
done
echo DLDONE
