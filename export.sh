#!/usr/bin/env bash
# Turn tinytutor-hf/ into GGUF files. Usage: LLAMA=/path/to/llama.cpp uv run ./export.sh
# LLAMA is a llama.cpp source checkout (for the converter script). llama-quantize comes from
# $LLAMA/build/bin if you built it there, otherwise from PATH (for example Homebrew's llama.cpp).
set -euo pipefail
LLAMA="${LLAMA:-../llama.cpp}"
if [[ -x "$LLAMA/build/bin/llama-quantize" ]]; then
  QUANTIZE="$LLAMA/build/bin/llama-quantize"
elif command -v llama-quantize >/dev/null; then
  QUANTIZE="$(command -v llama-quantize)"
else
  echo "llama-quantize not found: build llama.cpp in $LLAMA/build or run: brew install llama.cpp" >&2
  exit 1
fi
PYTHONPATH="$LLAMA/gguf-py" python3 "$LLAMA/convert_hf_to_gguf.py" tinytutor-hf --outfile tinytutor-f16.gguf --outtype f16
"$QUANTIZE" tinytutor-f16.gguf tinytutor-q8_0.gguf Q8_0
"$QUANTIZE" tinytutor-f16.gguf tinytutor-q4_0.gguf Q4_0
ls -lh ./*.gguf
